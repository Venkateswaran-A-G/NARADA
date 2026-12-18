"""Fresh Ollama model inventory and per-session model source registry."""

from __future__ import annotations

import subprocess
from typing import Any


_imported_names: set[str] = set()
_hosted_names: set[str] = set()


class OllamaCLI:
    """Own Ollama process execution, timeouts, and model-list parsing."""

    TIMEOUT_SECONDS = {"ui_list": 5, "list": 30, "create": 600}
    SIZE_UNITS = {"B", "KB", "MB", "GB", "TB", "PB"}

    @staticmethod
    def _text(value: str | bytes | None) -> str:
        if value is None:
            return ""
        if isinstance(value, bytes):
            return value.decode("utf-8", errors="replace")
        return value

    @classmethod
    def parse_list_output(
        cls,
        output: str,
        profile: str = "registry",
    ) -> list[dict[str, str]]:
        """Parse Ollama's model table using one of the legacy consumer shapes."""
        models: list[dict[str, str]] = []
        if profile == "ui_names":
            lines = [line.strip() for line in output.splitlines() if line.strip()]
            for line in lines[1:]:
                parts = line.split()
                if parts:
                    models.append({"name": parts[0].strip(), "size": "", "modified": ""})
            return models
        if profile == "ui_rows":
            lines = [line.strip() for line in output.splitlines() if line.strip()]
            for line in lines[1:]:
                parts = line.split()
                if len(parts) < 2 or parts[0].lower() == "name":
                    continue
                tail = parts[2:]
                if len(tail) >= 3:
                    size = " ".join(tail[:-3])
                    modified = " ".join(tail[-3:])
                else:
                    size = " ".join(tail)
                    modified = "unavailable"
                models.append(
                    {
                        "name": parts[0],
                        "size": size or "unavailable",
                        "modified": modified or "unavailable",
                    }
                )
            return models
        for line in output.splitlines():
            parts = line.split(maxsplit=3)
            if not parts or parts[0].upper() == "NAME":
                continue
            columns = line.split()
            if len(columns) >= 5 and columns[3].upper() in cls.SIZE_UNITS:
                models.append(
                    {
                        "name": columns[0],
                        "size": f"{columns[2]} {columns[3]}",
                        "modified": " ".join(columns[4:]),
                    }
                )
            elif len(parts) >= 4:
                models.append({"name": parts[0], "size": parts[2], "modified": parts[3]})
            elif profile == "importer" and parts:
                models.append({"name": parts[0], "size": "", "modified": ""})
            elif len(parts) == 3 and profile == "registry":
                models.append({"name": parts[0], "size": parts[1], "modified": parts[2]})
            elif len(parts) == 1:
                models.append({"name": parts[0], "size": "", "modified": ""})
        return models

    def run_command(
        self,
        command: list[str],
        timeout_profile: str = "list",
    ) -> dict[str, Any]:
        """Run an Ollama command and always return structured process evidence."""
        try:
            completed = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=self.TIMEOUT_SECONDS[timeout_profile],
                check=False,
                shell=False,
            )
            return {
                "command": list(command),
                "returncode": completed.returncode,
                "stdout": self._text(completed.stdout),
                "stderr": self._text(completed.stderr),
                "error": None,
            }
        except subprocess.TimeoutExpired as exc:
            return {
                "command": list(command),
                "returncode": None,
                "stdout": self._text(exc.stdout),
                "stderr": self._text(exc.stderr),
                "error": exc,
            }
        except OSError as exc:
            return {
                "command": list(command),
                "returncode": None,
                "stdout": "",
                "stderr": str(exc),
                "error": exc,
            }

    def list_models(
        self,
        timeout_profile: str = "list",
        parse_profile: str = "registry",
    ) -> dict[str, Any]:
        """Run `ollama list` and include the centrally parsed rows."""
        result = self.run_command(["ollama", "list"], timeout_profile)
        result["models"] = (
            self.parse_list_output(result["stdout"], parse_profile)
            if result["returncode"] == 0
            else []
        )
        return result

    def create_model(self, name: str, config_path: str) -> dict[str, Any]:
        """Run `ollama create` using a model name and configuration file."""
        return self.run_command(
            ["ollama", "create", name, "-f", config_path], "create"
        )


OLLAMA_CLI = OllamaCLI()


def list_installed_models() -> list[dict[str, str]]:
    """Run `ollama list` every time and return its current name/size/modified rows."""
    result = OLLAMA_CLI.list_models()
    if result["error"] is not None:
        raise result["error"]
    if result["returncode"] != 0:
        message = result["stderr"].strip() or result["stdout"].strip() or f"ollama list exited {result['returncode']}"
        raise RuntimeError(message)
    return result["models"]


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
