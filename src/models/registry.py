"""Fresh Ollama model inventory and per-session model source registry."""

from __future__ import annotations

import subprocess
from typing import Any


_imported_names: set[str] = set()
_hosted_names: set[str] = set()


def _run_ollama_list() -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["ollama", "list"],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
        shell=False,
    )
    if result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip() or f"ollama list exited {result.returncode}"
        raise RuntimeError(message)
    return result


def _parse_list_output(output: str) -> list[dict[str, str]]:
    models: list[dict[str, str]] = []
    size_units = {"B", "KB", "MB", "GB", "TB", "PB"}
    lines = output.splitlines()
    for line in lines:
        parts = line.split(maxsplit=3)
        if not parts or parts[0].upper() == "NAME":
            continue
        columns = line.split()
        if len(columns) >= 5 and columns[3].upper() in size_units:
            models.append(
                {
                    "name": columns[0],
                    "size": f"{columns[2]} {columns[3]}",
                    "modified": " ".join(columns[4:]),
                }
            )
        elif len(parts) >= 4:
            models.append({"name": parts[0], "size": parts[2], "modified": parts[3]})
        elif len(parts) == 3:
            models.append({"name": parts[0], "size": parts[1], "modified": parts[2]})
        elif len(parts) == 1:
            models.append({"name": parts[0], "size": "", "modified": ""})
    return models


def list_installed_models() -> list[dict[str, str]]:
    """Run `ollama list` every time and return its current name/size/modified rows."""
    return _parse_list_output(_run_ollama_list().stdout)


def list_models() -> dict[str, Any]:
    """Return current inventory and an error field for callers that render the lab."""
    try:
        return {"ok": True, "models": list_installed_models()}
    except Exception as exc:
        return {"ok": False, "models": [], "error": f"{type(exc).__name__}: {exc}"}


def register_imported(name: str) -> None:
    _imported_names.add(name)


def register_hosted(name: str) -> None:
    _hosted_names.add(name)


def resolve(name: str) -> dict[str, Any]:
    """Resolve a model and identify whether it came from Ollama, import, or hosted."""
    if name in _imported_names:
        return {"name": name, "status": "imported", "installed": True, "source": "imported"}
    if name in _hosted_names:
        return {"name": name, "status": "hosted", "installed": False, "source": "hosted"}
    try:
        installed_names = {model["name"] for model in list_installed_models()}
    except Exception as exc:
        return {
            "name": name,
            "status": "unknown",
            "installed": False,
            "source": "unknown",
            "detail": str(exc),
        }
    if name in installed_names or (":" not in name and f"{name}:latest" in installed_names):
        return {"name": name, "status": "installed", "installed": True, "source": "ollama"}
    return {"name": name, "status": "unknown", "installed": False, "source": "unknown"}
