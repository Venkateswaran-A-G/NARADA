"""Small OpenAI-compatible chat client used by the optional hosted provider."""

from __future__ import annotations

from dataclasses import dataclass
import ipaddress
import os
import socket
from typing import Any
from urllib.parse import urlsplit

import httpx


def validate_base_url(base_url: str) -> bool:
    """Validate a hosted URL and report whether loopback used the explicit bypass."""
    try:
        parsed = urlsplit(base_url)
    except (TypeError, ValueError):
        raise ValueError("base_url must be a valid URL") from None
    scheme = parsed.scheme.lower()
    if scheme not in {"http", "https"}:
        raise ValueError("base_url scheme must be http or https")
    host = parsed.hostname
    if not host:
        raise ValueError("base_url must include a host")
    try:
        port = parsed.port
    except ValueError:
        raise ValueError("base_url contains an invalid port") from None

    try:
        literal_address = ipaddress.ip_address(host)
        addresses = [literal_address]
    except ValueError:
        try:
            resolved = socket.getaddrinfo(
                host,
                port or (443 if scheme == "https" else 80),
                type=socket.SOCK_STREAM,
            )
        except OSError:
            raise ValueError("base_url hostname could not be resolved") from None
        addresses = []
        for entry in resolved:
            try:
                addresses.append(ipaddress.ip_address(entry[4][0]))
            except (IndexError, TypeError, ValueError):
                continue
        if not addresses:
            raise ValueError("base_url hostname resolved to no usable addresses")

    metadata_addresses = {
        ipaddress.ip_address("169.254.169.254"),
        ipaddress.ip_address("fd00:ec2::254"),
    }
    allow_loopback = os.environ.get("NARADA_ALLOW_LOCAL_BASE_URL") == "1"
    loopback_bypass_used = False
    rejections: list[str] = []
    for address in addresses:
        if address in metadata_addresses:
            rejections.append("base_url resolves to a cloud metadata address")
        elif address.is_loopback:
            if allow_loopback:
                loopback_bypass_used = True
            else:
                rejections.append(
                    "base_url resolves to a loopback address; "
                    "set NARADA_ALLOW_LOCAL_BASE_URL=1 to allow it"
                )
        elif address.is_link_local:
            rejections.append("base_url resolves to a link-local address")
        elif address.version == 6 and address in ipaddress.ip_network("fc00::/7"):
            rejections.append("base_url resolves to a unique-local IPv6 address")
        elif address.is_private:
            rejections.append("base_url resolves to a private address")
        elif not address.is_global:
            rejections.append("base_url resolves to a non-public address")
    if rejections:
        raise ValueError(rejections[0])
    return loopback_bypass_used


class HostedClient:
    def __init__(
        self,
        base_url: str,
        model_name: str,
        api_key: str,
        timeout_seconds: float = 30,
        *,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.base_url = base_url
        self.model_name = model_name
        self.api_key = api_key
        self.timeout_seconds = timeout_seconds
        self._transport = transport
        self._validate_config()

    def _validate_config(self) -> None:
        self.local_base_url_bypass_used = validate_base_url(self.base_url)
        if not isinstance(self.model_name, str) or not self.model_name.strip():
            raise ValueError("model_name must be non-empty")
        if not isinstance(self.api_key, str) or not self.api_key.strip():
            raise ValueError("api_key must be non-empty")
        if not isinstance(self.timeout_seconds, (int, float)) or self.timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")

    @property
    def endpoint(self) -> str:
        return f"{self.base_url.rstrip('/')}/chat/completions"

    def __repr__(self) -> str:
        return (
            f"HostedClient(base_url={self.base_url!r}, model_name={self.model_name!r}, "
            f"api_key='[REDACTED]', timeout_seconds={self.timeout_seconds!r})"
        )

    def chat(self, messages: str | list[Any]) -> str:
        if isinstance(messages, str):
            payload_messages: list[dict[str, Any]] = [{"role": "user", "content": messages}]
        elif isinstance(messages, list):
            payload_messages = [self._message_payload(message) for message in messages]
        else:
            raise ValueError("messages must be a string or a list")

        self.local_base_url_bypass_used = validate_base_url(self.base_url)
        try:
            with httpx.Client(
                timeout=self.timeout_seconds,
                transport=self._transport,
                follow_redirects=False,
            ) as client:
                response = client.post(
                    self.endpoint,
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    json={"model": self.model_name, "messages": payload_messages},
                )
        except httpx.TimeoutException as exc:
            raise RuntimeError(f"timed out after {self.timeout_seconds:g}s") from None
        except httpx.ConnectError as exc:
            raise RuntimeError(f"cannot reach host: {type(exc).__name__}") from None

        status = response.status_code
        if status in (401, 403):
            raise RuntimeError("unauthorized: the API key was rejected")
        if status == 404:
            raise RuntimeError("not found: check the base URL path and the model name")
        if status == 429:
            raise RuntimeError("rate limited by the host")
        if 500 <= status <= 599:
            raise RuntimeError(f"host error {status}")
        if status < 200 or status >= 300:
            body = response.text[:200].replace(self.api_key, "[REDACTED]")
            raise RuntimeError(f"unexpected status {status}: {body}")

        try:
            data = response.json()
            content = data["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError):
            raise RuntimeError("invalid chat completion response") from None
        if not isinstance(content, str):
            raise RuntimeError("invalid chat completion response: message content is not text")
        return content

    @staticmethod
    def _message_payload(message: Any) -> dict[str, Any]:
        if isinstance(message, dict):
            role = message.get("role")
            content = message.get("content")
        else:
            role = getattr(message, "type", None)
            content = getattr(message, "content", None)
            role = {"human": "user", "ai": "assistant"}.get(role, role)
        if role not in {"system", "user", "assistant"}:
            raise ValueError("messages must contain system, user, or assistant roles")
        return {"role": role, "content": content}


@dataclass
class HostedMessage:
    content: str

    @property
    def text(self) -> str:
        return self.content


class HostedAdapter:
    def __init__(self, client: HostedClient) -> None:
        self._client = client

    def invoke(self, messages: str | list[Any]) -> HostedMessage:
        return HostedMessage(content=self._client.chat(messages))

    def __getattr__(self, name: str) -> Any:
        if name == "bind_tools":
            raise NotImplementedError("tool calling is unsupported by the hosted client")
        raise AttributeError(name)


def create_hosted_adapter(
    base_url: str,
    model_name: str,
    api_key: str,
    timeout_seconds: float = 30,
) -> HostedAdapter:
    return HostedAdapter(
        HostedClient(base_url, model_name, api_key, timeout_seconds=timeout_seconds)
    )
