"""GGUF header inspection and staged Ollama model import."""

from __future__ import annotations

import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import tempfile
from typing import Any

from src.models.registry import register_imported


_MODEL_NAME = re.compile(r"^[a-z0-9._-]+$")
_GGUF_HEADER_SIZE = 24


def inspect_gguf(path: str | os.PathLike[str]) -> dict[str, Any]:
    """Inspect only the GGUF header; never start a process or access the network."""
    try:
        file_path = Path(path).expanduser().resolve()
    except (OSError, RuntimeError, TypeError) as exc:
        return {
            "exists": False,
            "absolute_path": str(path),
            "size_bytes": None,
            "magic": None,
            "magic_hex": None,
            "version": None,
            "tensor_count": None,
            "metadata_key_value_count": None,
            "valid": False,
            "error": f"cannot resolve file path: {exc}",
        }
    result: dict[str, Any] = {
        "exists": file_path.exists(),
        "absolute_path": str(file_path),
        "size_bytes": None,
        "magic": None,
        "magic_hex": None,
        "version": None,
        "tensor_count": None,
        "metadata_key_value_count": None,
        "valid": False,
        "error": None,
    }
    if not result["exists"]:
        result["error"] = "file does not exist"
        return result
    if not file_path.is_file():
        result["error"] = "path is not a file"
        return result

    try:
        size = file_path.stat().st_size
    except OSError as exc:
        result["error"] = f"cannot read file size: {exc}"
        return result
    result["size_bytes"] = size
    if size == 0:
        result["error"] = "GGUF file is empty"
        return result
    if size < 4:
        result["error"] = f"GGUF file is under 4 bytes ({size} bytes)"
        return result

    try:
        with file_path.open("rb") as handle:
            header = handle.read(min(size, _GGUF_HEADER_SIZE))
    except OSError as exc:
        result["error"] = f"cannot read GGUF header: {exc}"
        return result
    result["magic"] = header[:4].decode("ascii", errors="backslashreplace")
    result["magic_hex"] = header[:4].hex()
    if header[:4] != b"GGUF":
        result["error"] = f"wrong GGUF magic: {header[:4]!r}"
        return result
    if len(header) < 8:
        result["error"] = "truncated GGUF header: missing version"
        return result

    version = struct.unpack_from("<i", header, 4)[0]
    result["version"] = version
    if version not in (1, 2, 3):
        result["error"] = f"unsupported GGUF version {version}; supported versions are 1 to 3"
        return result
    if len(header) < _GGUF_HEADER_SIZE:
        result["error"] = (
            f"truncated GGUF header: expected {_GGUF_HEADER_SIZE} bytes, got {len(header)}"
        )
        return result

    result["tensor_count"] = struct.unpack_from("<q", header, 8)[0]
    result["metadata_key_value_count"] = struct.unpack_from("<q", header, 16)[0]
    result["valid"] = True
    return result


def _stage(stage: str, status: str, detail: Any, **evidence: Any) -> dict[str, Any]:
    return {"stage": stage, "status": status, "detail": detail, **evidence}


def _skipped_stages(reason: str, start: int) -> list[dict[str, Any]]:
    names = ("validate", "prepare", "create", "verify")
    return [_stage(name, "skipped", reason) for name in names[start:]]


def _tail(value: str | bytes | None) -> str:
    if value is None:
        return ""
    if isinstance(value, bytes):
        value = value.decode("utf-8", errors="replace")
    return value[-400:]


def _existing_name_check(name: str) -> dict[str, Any]:
    if shutil.which("ollama") is None:
        return {
            "available": False,
            "detail": "ollama executable not found; create stage will report the executable error",
        }
    result = subprocess.run(
        ["ollama", "list"],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
        shell=False,
    )
    if result.returncode != 0:
        raise RuntimeError(
            result.stderr.strip() or result.stdout.strip() or f"ollama list exited {result.returncode}"
        )
    names = {row["name"] for row in _parse_ollama_list(result.stdout)}
    return {
        "available": True,
        "name_exists": _name_is_present(name, names),
        "stdout": _tail(result.stdout),
        "stderr": _tail(result.stderr),
        "returncode": result.returncode,
    }


def _name_is_present(name: str, names: set[str]) -> bool:
    return name in names or (":" not in name and f"{name}:latest" in names)


def _parse_ollama_list(output: str) -> list[dict[str, str]]:
    models: list[dict[str, str]] = []
    size_units = {"B", "KB", "MB", "GB", "TB", "PB"}
    for line in output.splitlines():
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
        elif len(parts) >= 1:
            models.append({"name": parts[0], "size": "", "modified": ""})
    return models


def import_model(path: str | os.PathLike[str], name: str, overwrite: bool = False) -> list[dict[str, Any]]:
    stages: list[dict[str, Any]] = []
    inspection = inspect_gguf(path)
    name_valid = isinstance(name, str) and _MODEL_NAME.fullmatch(name) is not None
    name_check: dict[str, Any] = {"valid": name_valid, "name": name}
    validation_error = inspection.get("error")
    if not validation_error and not name_valid:
        validation_error = "model name must contain lowercase letters, digits, dot, dash, or underscore only"
    if not validation_error and not overwrite:
        try:
            name_check.update(_existing_name_check(name))
            if name_check.get("name_exists"):
                validation_error = f"model name already exists in ollama list: {name}"
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
            validation_error = f"could not check existing Ollama models: {exc}"
    elif not overwrite:
        name_check["checked"] = False
    else:
        name_check["overwrite"] = True

    validate_detail = {"inspection": inspection, "name_check": name_check}
    if validation_error:
        stages.append(_stage("validate", "failed", {**validate_detail, "error": validation_error}))
        stages.extend(_skipped_stages(validation_error, 1))
        return stages
    stages.append(_stage("validate", "passed", validate_detail))

    absolute_model_path = Path(path).expanduser().resolve()
    modelfile_contents = f'FROM "{absolute_model_path}"\n'
    modelfile_path: Path | None = None
    try:
        modelfile_dir = Path(tempfile.gettempdir()) / "narada-gguf-import"
        modelfile_dir.mkdir(parents=True, exist_ok=True)
        modelfile_path = modelfile_dir / f"{name}.Modelfile"
        modelfile_path.write_text(modelfile_contents, encoding="utf-8")
        if modelfile_path.read_text(encoding="utf-8") != modelfile_contents:
            raise OSError("Modelfile read-back did not match written contents")
    except OSError as exc:
        detail = {"error": str(exc), "path": str(modelfile_path) if modelfile_path else None}
        stages.append(_stage("prepare", "failed", detail))
        stages.extend(_skipped_stages(f"prepare failed: {exc}", 2))
        return stages
    prepare_detail = {"path": str(modelfile_path.resolve()), "contents": modelfile_contents}
    stages.append(_stage("prepare", "passed", prepare_detail))

    command = ["ollama", "create", name, "-f", str(modelfile_path.resolve())]
    try:
        created = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=600,
            check=False,
            shell=False,
        )
        create_stdout = _tail(created.stdout)
        create_stderr = _tail(created.stderr)
        create_evidence = {
            "command": command,
            "returncode": created.returncode,
            "stdout": create_stdout,
            "stderr": create_stderr,
        }
        if created.returncode != 0:
            reason = f"ollama create exited with return code {created.returncode}"
            stages.append(_stage("create", "failed", reason, **create_evidence))
            stages.extend(_skipped_stages(reason, 3))
            return stages
    except subprocess.TimeoutExpired as exc:
        create_evidence = {
            "command": command,
            "returncode": None,
            "stdout": _tail(exc.stdout),
            "stderr": _tail(exc.stderr),
        }
        reason = "ollama create timed out after 600 seconds"
        stages.append(_stage("create", "failed", f"{reason}: {exc}", **create_evidence))
        stages.extend(_skipped_stages(reason, 3))
        return stages
    except OSError as exc:
        create_evidence = {
            "command": command,
            "returncode": None,
            "stdout": "",
            "stderr": str(exc),
        }
        stages.append(_stage("create", "failed", str(exc), **create_evidence))
        stages.extend(_skipped_stages(f"create failed: {exc}", 3))
        return stages

    stages.append(_stage("create", "passed", "ollama create returned zero", **create_evidence))

    try:
        verified = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
            shell=False,
        )
        verify_evidence = {
            "command": ["ollama", "list"],
            "returncode": verified.returncode,
            "stdout": _tail(verified.stdout),
            "stderr": _tail(verified.stderr),
        }
        if verified.returncode != 0:
            reason = verified.stderr.strip() or verified.stdout.strip() or f"ollama list exited {verified.returncode}"
            stages.append(_stage("verify", "failed", reason, **verify_evidence))
            return stages
        names = {model["name"] for model in _parse_ollama_list(verified.stdout)}
        present = _name_is_present(name, names)
        if not present:
            stages.append(
                _stage("verify", "failed", f"model name not present in ollama list: {name}", **verify_evidence)
            )
            return stages
    except (OSError, subprocess.TimeoutExpired) as exc:
        verify_evidence = {
            "command": ["ollama", "list"],
            "returncode": None,
            "stdout": _tail(getattr(exc, "stdout", None)),
            "stderr": _tail(getattr(exc, "stderr", None)) or str(exc),
        }
        stages.append(_stage("verify", "failed", str(exc), **verify_evidence))
        return stages

    stages.append(_stage("verify", "passed", f"model {name} is present in ollama list", **verify_evidence))
    register_imported(name)
    return stages


def main() -> None:
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Import a GGUF model through Ollama with four-stage evidence.")
    parser.add_argument("path")
    parser.add_argument("name")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    for stage in import_model(args.path, args.name, overwrite=args.overwrite):
        print(json.dumps(stage, ensure_ascii=False))


if __name__ == "__main__":
    main()
