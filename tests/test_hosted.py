import json
import os
import socket
import unittest
from types import SimpleNamespace
from unittest import mock
from unittest import mock
from unittest.mock import patch

import httpx

from src.models.hosted import HostedAdapter, HostedClient, validate_base_url
from src.agent.model_factory import candidate_model_config, create_candidate_model

class TestHostedClient(unittest.TestCase):
    def _patch_public_dns(self):
        dns_patcher = patch(
            "src.models.hosted.socket.getaddrinfo",
            return_value=[
                (socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", ("8.8.8.8", 0))
            ],
        )
        dns_patcher.start()
        self.addCleanup(dns_patcher.stop)

    def make_client(self, handler, base_url="https://example.invalid/v1"):
        self._patch_public_dns()
        transport = httpx.MockTransport(handler)
        return HostedClient(
            base_url=base_url,
            model_name="demo-model",
            api_key="secret-test-key",
            transport=transport,
        )

    def test_200_returns_message_text_and_posts_openai_payload_offline(self):
        requests = []

        def handler(request):
            requests.append(request)
            return httpx.Response(
                200,
                json={"choices": [{"message": {"content": "hello from mock"}}]},
            )

        client = self.make_client(handler, "https://example.invalid/v1/")
        self.assertEqual(client.chat("Say hello"), "hello from mock")
        self.assertEqual(len(requests), 1)
        self.assertEqual(str(requests[0].url), "https://example.invalid/v1/chat/completions")
        self.assertEqual(requests[0].headers["Authorization"], "Bearer secret-test-key")
        self.assertEqual(
            json.loads(requests[0].content),
            {"model": "demo-model", "messages": [{"role": "user", "content": "Say hello"}]},
        )

    def test_401_maps_to_unauthorized_message(self):
        client = self.make_client(lambda request: httpx.Response(401, text="denied"))
        with self.assertRaisesRegex(RuntimeError, "^unauthorized: the API key was rejected$"):
            client.chat("hello")

    def test_403_maps_to_unauthorized_message(self):
        client = self.make_client(lambda request: httpx.Response(403, text="denied"))
        with self.assertRaisesRegex(RuntimeError, "^unauthorized: the API key was rejected$"):
            client.chat("hello")

    def test_404_maps_to_not_found_message(self):
        client = self.make_client(lambda request: httpx.Response(404, text="missing"))
        with self.assertRaisesRegex(
            RuntimeError,
            "^not found: check the base URL path and the model name$",
        ):
            client.chat("hello")

    def test_429_maps_to_rate_limit_message(self):
        client = self.make_client(lambda request: httpx.Response(429, text="slow down"))
        with self.assertRaisesRegex(RuntimeError, "^rate limited by the host$"):
            client.chat("hello")

    def test_timeout_maps_to_configured_duration(self):
        def timeout(request):
            raise httpx.ReadTimeout("transport timeout", request=request)

        client = self.make_client(timeout)
        with self.assertRaisesRegex(RuntimeError, "^timed out after 30s$"):
            client.chat("hello")

    def test_connection_error_reports_exception_class_without_details(self):
        def fail_to_connect(request):
            raise httpx.ConnectError("contains private transport detail", request=request)

        client = self.make_client(fail_to_connect)
        with self.assertRaisesRegex(RuntimeError, "^cannot reach host: ConnectError$") as caught:
            client.chat("hello")
        self.assertNotIn("private transport detail", str(caught.exception))

    def test_invalid_base_url_is_rejected_before_transport_request(self):
        request_count = 0

        def handler(request):
            nonlocal request_count
            request_count += 1
            return httpx.Response(200, json={})

        transport = httpx.MockTransport(handler)
        with self.assertRaisesRegex(ValueError, "base_url"):
            HostedClient("file:///tmp", "demo", "secret-test-key", transport=transport)
        self.assertEqual(request_count, 0)

    def test_cloud_metadata_ipv4_is_rejected_with_specific_reason(self):
        with self.assertRaisesRegex(ValueError, "cloud metadata address"):
            self.make_client(lambda request: httpx.Response(200), "http://169.254.169.254")

    def test_private_ipv4_is_rejected_with_specific_reason(self):
        with self.assertRaisesRegex(ValueError, "private address"):
            self.make_client(lambda request: httpx.Response(200), "http://10.0.0.1")

    def test_loopback_is_rejected_without_the_environment_flag(self):
        with patch.dict(os.environ, {"NARADA_ALLOW_LOCAL_BASE_URL": ""}):
            with self.assertRaisesRegex(ValueError, "loopback address"):
                self.make_client(lambda request: httpx.Response(200), "http://127.0.0.1")

    def test_hostname_resolving_to_loopback_is_rejected(self):
        with patch(
            "src.models.hosted.socket.getaddrinfo",
            return_value=[
                (socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", ("8.8.8.8", 80)),
                (socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", ("127.0.0.1", 80))
            ],
        ) as resolver:
            with self.assertRaisesRegex(ValueError, "loopback address"):
                HostedClient(
                    "http://internal.example",
                    "demo-model",
                    "secret-test-key",
                    transport=httpx.MockTransport(lambda request: httpx.Response(200)),
                )
        resolver.assert_called_once()

    def test_non_http_scheme_is_rejected_with_specific_reason(self):
        with self.assertRaisesRegex(ValueError, "scheme must be http or https"):
            self.make_client(lambda request: httpx.Response(200), "file:///tmp/model")

    def test_loopback_is_allowed_and_recorded_when_flag_is_set(self):
        with patch.dict(os.environ, {"NARADA_ALLOW_LOCAL_BASE_URL": "1"}), patch(
            "src.models.hosted.socket.getaddrinfo",
            return_value=[
                (socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", ("127.0.0.1", 80))
            ],
        ):
            client = HostedClient(
                "http://localhost",
                "demo-model",
                "secret-test-key",
                transport=httpx.MockTransport(
                    lambda request: httpx.Response(
                        200,
                        json={"choices": [{"message": {"content": "local reply"}}]},
                    )
                ),
            )
            reply = client.chat("hello")
        self.assertTrue(client.local_base_url_bypass_used)
        self.assertEqual(reply, "local reply")

    def test_redirect_response_is_not_followed(self):
        requests = []

        def redirect(request):
            requests.append(request)
            return httpx.Response(
                302,
                headers={"Location": "https://redirected.example/path"},
                request=request,
            )

        client = self.make_client(redirect)
        with self.assertRaisesRegex(RuntimeError, "unexpected status 302"):
            client.chat("hello")
        self.assertEqual(len(requests), 1)

    def test_base_url_validation_error_never_contains_api_key(self):
        api_key = "secret-key-in-error-check"
        with self.assertRaises(ValueError) as caught:
            HostedClient("ftp://secret-key-in-error-check.example", "demo", api_key)
        self.assertNotIn(api_key, str(caught.exception))

    def test_repr_redacts_api_key(self):
        client = self.make_client(lambda request: httpx.Response(200, json={}))
        representation = repr(client)
        self.assertIn("[REDACTED]", representation)
        self.assertNotIn("secret-test-key", representation)

    def test_5xx_and_other_statuses_have_explicit_messages(self):
        server_error = self.make_client(lambda request: httpx.Response(503, text="private body"))
        with self.assertRaisesRegex(RuntimeError, "^host error 503$"):
            server_error.chat("hello")
        other_error = self.make_client(lambda request: httpx.Response(418, text="teapot body"))
        with self.assertRaisesRegex(RuntimeError, "^unexpected status 418: teapot body$"):
            other_error.chat("hello")

    def test_adapter_exposes_content_and_text_and_rejects_tool_binding(self):
        client = self.make_client(
            lambda request: httpx.Response(
                200,
                json={"choices": [{"message": {"content": "adapter result"}}]},
            )
        )
        adapter = HostedAdapter(client)
        result = adapter.invoke("hello")
        self.assertEqual(result.content, "adapter result")
        self.assertEqual(result.text, "adapter result")
        with self.assertRaisesRegex(NotImplementedError, "tool calling is unsupported"):
            adapter.bind_tools([])

    def test_message_list_maps_langchain_roles(self):
        requests = []

        def handler(request):
            requests.append(request)
            return httpx.Response(200, json={"choices": [{"message": {"content": "ok"}}]})

        client = self.make_client(handler)

        class Message:
            type = "human"
            content = "prompt"

        self.assertEqual(client.chat([Message()]), "ok")
        self.assertEqual(
            json.loads(requests[0].content)["messages"],
            [{"role": "user", "content": "prompt"}],
        )

    def test_hosted_model_factory_reads_key_from_environment(self):
        self._patch_public_dns()
        with patch.dict(os.environ, {"NARADA_HOSTED_API_KEY": "factory-test-key"}):
            with candidate_model_config(provider="hosted", base_url="https://example.invalid/v1"):
                model = create_candidate_model("demo-model")
        self.assertIsInstance(model, HostedAdapter)
        self.assertNotIn("factory-test-key", repr(model._client))

    def test_hosted_model_factory_refuses_missing_key(self):
        self._patch_public_dns()
        with patch.dict(os.environ, {}, clear=True):
            with patch.dict("sys.modules", {"streamlit": SimpleNamespace(session_state={})}):
                with candidate_model_config(provider="hosted", base_url="https://example.invalid/v1"):
                    with self.assertRaisesRegex(
                        ValueError,
                        "^no API key set: export NARADA_HOSTED_API_KEY$",
                    ):
                        create_candidate_model("demo-model")


class TestHostileBaseUrls(unittest.TestCase):
    # Literals: no DNS, no network, instant.
    HOSTILE_LITERALS = [
        "http://169.254.169.254/latest/meta-data/",
        "http://[fd00:ec2::254]/",
        "http://127.0.0.1:11434",
        "http://[::1]/",
        "http://[::ffff:127.0.0.1]/",
        "http://10.0.0.1/",
        "http://192.168.1.1/",
        "http://172.16.0.1/",
        "http://0.0.0.0/",
        "http://100.64.0.1/",
        "http://example.com@169.254.169.254/",
        "file:///etc/passwd",
        "http:///nohost",
    ]

    def test_every_hostile_literal_is_rejected(self):
        for url in self.HOSTILE_LITERALS:
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    validate_base_url(url)

    def test_unresolvable_names_are_rejected(self):
        with mock.patch("socket.getaddrinfo", side_effect=OSError("no dns")):
            for url in ["http://2130706433/", "http://0x7f000001/", "http://169.254.169.254./"]:
                with self.subTest(url=url):
                    with self.assertRaises(ValueError):
                        validate_base_url(url)

    def test_name_resolving_to_loopback_is_rejected(self):
        resolved = [(2, 1, 6, "", ("127.0.0.1", 80))]
        with mock.patch("socket.getaddrinfo", return_value=resolved):
            with self.assertRaises(ValueError) as ctx:
                validate_base_url("http://evil.example/")
        self.assertIn("loopback", str(ctx.exception))

    def test_transport_is_never_opened_for_a_hostile_url(self):
        with mock.patch("httpx.Client") as transport:
            with self.assertRaises(ValueError):
                HostedClient("http://169.254.169.254/", "m", "sk-test")
        transport.assert_not_called()