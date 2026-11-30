import json
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import httpx

from src.models.hosted import HostedAdapter, HostedClient
from src.agent.model_factory import candidate_model_config, create_candidate_model


class TestHostedClient(unittest.TestCase):
    def make_client(self, handler, base_url="https://example.invalid/v1"):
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
        with patch.dict(os.environ, {"NARADA_HOSTED_API_KEY": "factory-test-key"}):
            with candidate_model_config(provider="hosted", base_url="https://example.invalid/v1"):
                model = create_candidate_model("demo-model")
        self.assertIsInstance(model, HostedAdapter)
        self.assertNotIn("factory-test-key", repr(model._client))

    def test_hosted_model_factory_refuses_missing_key(self):
        with patch.dict(os.environ, {}, clear=True):
            with patch.dict("sys.modules", {"streamlit": SimpleNamespace(session_state={})}):
                with candidate_model_config(provider="hosted", base_url="https://example.invalid/v1"):
                    with self.assertRaisesRegex(
                        ValueError,
                        "^no API key set: export NARADA_HOSTED_API_KEY$",
                    ):
                        create_candidate_model("demo-model")


if __name__ == "__main__":
    unittest.main()
