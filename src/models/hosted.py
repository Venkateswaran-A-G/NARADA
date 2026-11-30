"""Minimal OpenAI-compatible hosted chat client.

Every expected failure is returned as a value. Error messages are deliberately
generic: response bodies and exception text are never copied into the result,
so an API key cannot be echoed back to the UI or a log.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import httpx

CHAT_COMPLETIONS_SUFFIX = "/chat/completions"
DEFAULT_TIMEOUT_SECONDS = 60
CONNECTION_TEST_TIMEOUT_SECONDS = 15


def _failure(error_type: str, error_message: str) -> dict[str, Any]:
    return {
        "ok": False,
        "error_type": error_type,
        "error_message": error_message,
    }


def _endpoint(base_url: Any) -> str | None:
    """Normalise a base URL to the OpenAI-compatible chat completions URL."""
    if not isinstance(base_url, str):
        return None
    text = base_url.strip().rstrip("/")
    if not text.startswith(("http://", "https://")):
        return None
    if not text.endswith(CHAT_COMPLETIONS_SUFFIX):
        text += CHAT_COMPLETIONS_SUFFIX
    return text


def _messages(messages: Any) -> list[dict[str, str]] | None:
    """Copy only role/content string pairs accepted by a chat completions API."""
    if isinstance(messages, (str, bytes)) or not isinstance(messages, Sequence):
        return None
    copied: list[dict[str, str]] = []
    for item in messages:
        if not isinstance(item, Mapping):
            return None
        role = item.get("role")
        content = item.get("content")
        if not isinstance(role, str) or not isinstance(content, str):
            return None
        copied.append({"role": role, "content": content})
    return copied or None


def chat(
    base_url: str,
    model: str,
    api_key: str | None,
    messages: Sequence[Mapping[str, str]],
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
) -> dict[str, Any]:
    """POST a chat request and return the first choice's message content."""
    endpoint = _endpoint(base_url)
    if endpoint is None:
        return _failure("bad_response", "A valid http:// or https:// Base URL is required.")

    model_text = model.strip() if isinstance(model, str) else ""
    if not model_text:
        return _failure("bad_response", "A model name is required.")

    payload_messages = _messages(messages)
    if payload_messages is None:
        return _failure("bad_response", "At least one role/content chat message is required.")

    try:
        timeout_value = float(timeout_seconds)
    except (TypeError, ValueError):
        return _failure("bad_response", "The timeout value is invalid.")
    if timeout_value <= 0:
        return _failure("bad_response", "The timeout value must be positive.")

    headers = {"Content-Type": "application/json"}
    key_text = api_key.strip() if isinstance(api_key, str) else ""
    if key_text:
        headers["Authorization"] = f"Bearer {key_text}"

    try:
        with httpx.Client(timeout=httpx.Timeout(timeout_value)) as client:
            response = client.post(
                endpoint,
                json={"model": model_text, "messages": payload_messages},
                headers=headers,
            )
    except httpx.TimeoutException:
        return _failure("timeout", "The hosted request timed out.")
    except Exception as exc:
        return _failure("http_error", f"The hosted request failed ({type(exc).__name__}).")

    status = response.status_code
    if status in (401, 403):
        return _failure("auth_error", f"Hosted authentication failed (HTTP {status}).")
    if status == 404:
        return _failure("not_found", "The hosted endpoint or model was not found (HTTP 404).")
    if not 200 <= status < 300:
        return _failure("http_error", f"The hosted endpoint returned HTTP {status}.")

    try:
        payload = response.json()
    except Exception:
        return _failure("bad_response", "The hosted response was not valid JSON.")

    if not isinstance(payload, Mapping):
        return _failure("bad_response", "The hosted response was not a JSON object.")

    choices = payload.get("choices")
    if not isinstance(choices, Sequence) or isinstance(choices, (str, bytes)) or not choices:
        return _failure("bad_response", "The hosted response contained no choices.")

    first = choices[0]
    if not isinstance(first, Mapping):
        return _failure("bad_response", "The first hosted choice was not an object.")

    message = first.get("message")
    if not isinstance(message, Mapping):
        return _failure("bad_response", "The first hosted choice had no message object.")

    content = message.get("content")
    if not isinstance(content, str):
        return _failure("bad_response", "The first hosted message had no text content.")

    return {"ok": True, "text": content}


def test_connection(base_url: str, model: str, api_key: str | None) -> dict[str, Any]:
    """Send a one-word prompt to verify that the hosted endpoint can reply."""
    return chat(
        base_url=base_url,
        model=model,
        api_key=api_key,
        messages=[{"role": "user", "content": "ping"}],
        timeout_seconds=CONNECTION_TEST_TIMEOUT_SECONDS,
    )
