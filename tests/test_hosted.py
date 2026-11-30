import json
import unittest
from unittest.mock import patch

import httpx

from src.models import hosted


class TestHosted(unittest.TestCase):
    def _client(self, handler) -> httpx.Client:
        return httpx.Client(transport=httpx.MockTransport(handler))

    def test_chat_posts_to_completions_and_returns_first_choice_text(self) -> None:
        seen: dict[str, object] = {}

        def handler(request: httpx.Request) -> httpx.Response:
            seen["url"] = str(request.url)
            seen["authorization"] = request.headers.get("authorization")
            seen["payload"] = json.loads(request.content)
            return httpx.Response(
                200,
                json={"choices": [{"message": {"content": "pong"}}]},
            )

        client = self._client(handler)
        with patch.object(hosted.httpx, "Client", return_value=client):
            result = hosted.chat(
                base_url="https://api.example.com/v1/",
                model="chat-model",
                api_key="SECRET-KEY-DO-NOT-ECHO",
                messages=[{"role": "user", "content": "ping"}],
            )

        self.assertEqual(result, {"ok": True, "text": "pong"})
        self.assertTrue(str(seen["url"]).endswith("/v1/chat/completions"))
        self.assertEqual(seen["authorization"], "Bearer SECRET-KEY-DO-NOT-ECHO")
        self.assertEqual(
            seen["payload"],
            {
                "model": "chat-model",
                "messages": [{"role": "user", "content": "ping"}],
            },
        )
        self.assertNotIn("SECRET-KEY-DO-NOT-ECHO", str(result))

    def test_http_error_taxonomy_uses_returned_values(self) -> None:
        cases = [
            (401, "auth_error"),
            (403, "auth_error"),
            (404, "not_found"),
            (500, "http_error"),
        ]
        for status, expected_type in cases:
            with self.subTest(status=status):
                client = self._client(lambda request: httpx.Response(status, json={}))
                with patch.object(hosted.httpx, "Client", return_value=client):
                    result = hosted.chat(
                        "https://api.example.com/v1",
                        "chat-model",
                        "SECRET-KEY-DO-NOT-ECHO",
                        [{"role": "user", "content": "ping"}],
                    )
                self.assertFalse(result["ok"])
                self.assertEqual(result["error_type"], expected_type)
                self.assertTrue(result["error_message"])
                self.assertNotIn("SECRET-KEY-DO-NOT-ECHO", str(result))

    def test_timeout_returns_timeout_value(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            raise httpx.ReadTimeout("timed out")

        client = self._client(handler)
        with patch.object(hosted.httpx, "Client", return_value=client):
            result = hosted.chat(
                "https://api.example.com/v1",
                "chat-model",
                None,
                [{"role": "user", "content": "ping"}],
                timeout_seconds=0.01,
            )

        self.assertFalse(result["ok"])
        self.assertEqual(result["error_type"], "timeout")
        self.assertEqual(result["error_message"], "The hosted request timed out.")

    def test_missing_choices_returns_bad_response(self) -> None:
        client = self._client(lambda request: httpx.Response(200, json={"data": []}))
        with patch.object(hosted.httpx, "Client", return_value=client):
            result = hosted.chat(
                "https://api.example.com/v1",
                "chat-model",
                None,
                [{"role": "user", "content": "ping"}],
            )

        self.assertFalse(result["ok"])
        self.assertEqual(result["error_type"], "bad_response")
        self.assertIn("no choices", result["error_message"])

    def test_malformed_bodies_are_bad_responses(self) -> None:
        bodies = [
            httpx.Response(200, text="not json"),
            httpx.Response(
                200,
                json={"choices": [{"message": {"content": None}}]},
            ),
            httpx.Response(200, json={"choices": []}),
        ]
        for body in bodies:
            with self.subTest(body=body.status_code):
                client = self._client(lambda request, body=body: body)
                with patch.object(hosted.httpx, "Client", return_value=client):
                    result = hosted.chat(
                        "https://api.example.com/v1",
                        "chat-model",
                        None,
                        [{"role": "user", "content": "ping"}],
                    )
                self.assertFalse(result["ok"])
                self.assertEqual(result["error_type"], "bad_response")

    def test_connection_uses_one_word_prompt(self) -> None:
        seen: dict[str, object] = {}

        def handler(request: httpx.Request) -> httpx.Response:
            seen["payload"] = json.loads(request.content)
            seen["authorization"] = request.headers.get("authorization")
            return httpx.Response(
                200,
                json={"choices": [{"message": {"content": "pong"}}]},
            )

        client = self._client(handler)
        with patch.object(hosted.httpx, "Client", return_value=client):
            result = hosted.test_connection(
                "https://api.example.com/v1",
                "chat-model",
                None,
            )

        self.assertEqual(result, {"ok": True, "text": "pong"})
        self.assertEqual(
            seen["payload"],
            {"model": "chat-model", "messages": [{"role": "user", "content": "ping"}]},
        )
        self.assertIsNone(seen["authorization"])


if __name__ == "__main__":
    unittest.main()
