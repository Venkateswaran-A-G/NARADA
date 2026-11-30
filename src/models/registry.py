"""Safe wrapper around ``ollama list`` for installed-model evidence."""

from __future__ import annotations

import subprocess
from typing import Any

LIST_TIMEOUT_SECONDS = 5


def _split_size_and_modified(tail: list[str]) -> tuple[str, str]:
    """Split Ollama's SIZE/MODIFIED tail into two display strings."""
    if not tail:
        return "unavailable", "unavailable"
    if tail[-1] == "ago" and len(tail) >= 4:
        return " ".join(tail[:-3]) or "unavailable", " ".join(tail[-3:])
    if len(tail) >= 3 and "-" in tail[-2] and ":" in tail[-1]:
        return " ".join(tail[:-2]) or "unavailable", " ".join(tail[-2:])
    if len(tail) >= 2:
        return " ".join(tail[:-1]) or "unavailable", tail[-1]
    return tail[0], "unavailable"


def _parse_rows(output: str) -> list[dict[str, str]]:
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    rows: list[dict[str, str]] = []
    seen: set[str] = set()
    for line in lines[1:]:
        parts = line.split()
        if len(parts) < 2 or parts[0].lower() == "name":
            continue
        name = parts[0]
        if name in seen:
            continue
        size, modified = _split_size_and_modified(parts[2:])
        seen.add(name)
        rows.append(
            {
                "name": name,
                "size": size,
                "modified": modified,
            }
        )
    return rows


def list_models() -> dict[str, Any]:
    """Return listed Ollama models, or an empty list with an error string."""
    try:
        completed = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            timeout=LIST_TIMEOUT_SECONDS,
            check=True,
        )
        return {
            "ok": True,
            "models": _parse_rows(completed.stdout or ""),
        }
    except Exception as exc:
        return {
            "ok": False,
            "models": [],
            "error": f"Ollama unavailable ({type(exc).__name__}): {exc}",
        }
