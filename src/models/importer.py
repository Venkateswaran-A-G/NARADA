"""Staged GGUF import into Ollama.

The importer writes the accepted file and its Modelfile under ``data/models``,
runs ``ollama create`` and only reports success after ``ollama list`` shows the
requested name. Files created by a failed import are removed before returning.
"""

from __future__ import annotations

import re
import subprocess
import uuid
from pathlib import Path
from typing import Any

MODELS_DIR = Path(__file__).resolve().parents[2] / "data" / "models"
GGUF_MAGIC = b"GGUF"
ALLOWED_SUFFIXES = {".gguf", ".safetensors"}
FORMAT_NAMES = {".gguf": "GGUF", ".safetensors": "Safetensors"}
MODEL_NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]*$")
CREATE_TIMEOUT_SECONDS = 300
LIST_TIMEOUT_SECONDS = 10

STAGE_NAMES = ("Received", "Format checked", "Validated", "Registered")


def _stage(name: str, status: str, message: str) -> dict[str, str]:
    return {"name": name, "status": status, "message": message}


def _fail_from(index: int, message: str, stages: list[dict[str, str]]) -> list[dict[str, str]]:
    """Fill stages from ``index`` onward with the same failure message."""
    for position in range(index, len(STAGE_NAMES)):
        stages[position] = _stage(STAGE_NAMES[position], "failed", message)
    return stages


def _cleanup(
    created_paths: list[Path],
    models_dir: Path,
    created_dir: bool,
) -> None:
    """Remove every file created by this import attempt."""
    for path in reversed(created_paths):
        try:
            path.unlink()
        except OSError:
            pass
    if created_dir:
        try:
            models_dir.rmdir()
        except OSError:
            pass


def _safe_model_token(model_name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]", "_", model_name)


def import_model(
    file_bytes: bytes,
    filename: str,
    model_name: str,
) -> list[dict[str, str]]:
    """Validate, stage and register a model file, always returning stage values."""
    if not isinstance(file_bytes, (bytes, bytearray)):
        stages = [_stage(STAGE_NAMES[0], "failed", "The uploaded payload was not bytes.")]
        return _fail_from(1, "Validation did not run because no bytes were received.", stages)

    name = Path(filename).name if isinstance(filename, str) else ""
    size = len(file_bytes)
    if not name:
        stages = [_stage(STAGE_NAMES[0], "failed", "No filename was supplied.")]
        return _fail_from(1, "Validation did not run because no filename was supplied.", stages)

    stages = [
        _stage(STAGE_NAMES[0], "ok", f"Received {name} ({size} bytes)."),
        _stage(STAGE_NAMES[1], "failed", "Format check did not run."),
        _stage(STAGE_NAMES[2], "failed", "Validation did not run."),
        _stage(STAGE_NAMES[3], "failed", "Registration did not run."),
    ]

    suffix = Path(name).suffix.lower()
    format_name = FORMAT_NAMES.get(suffix)
    if format_name is None:
        suffix_text = suffix or "none"
        stages[1] = _stage(
            STAGE_NAMES[1],
            "failed",
            f"Unsupported format '{suffix_text}'; only .gguf and .safetensors are accepted.",
        )
        return _fail_from(
            2,
            "Validation did not run because the format was rejected.",
            stages,
        )
    stages[1] = _stage(
        STAGE_NAMES[1],
        "ok",
        f"Detected {format_name} from the '{suffix}' extension.",
    )

    if size == 0:
        stages[2] = _stage(STAGE_NAMES[2], "failed", "The uploaded file is empty.")
        return _fail_from(3, "Registration did not run because the file was empty.", stages)

    if suffix == ".safetensors":
        stages[2] = _stage(
            STAGE_NAMES[2],
            "not_supported",
            "Safetensors files require conversion to GGUF; conversion is not supported in this version.",
        )
        stages[3] = _stage(
            STAGE_NAMES[3],
            "not_supported",
            "Registration did not run because conversion to GGUF is not supported in this version.",
        )
        return stages

    if not bytes(file_bytes[: len(GGUF_MAGIC)]) == GGUF_MAGIC:
        stages[2] = _stage(
            STAGE_NAMES[2],
            "failed",
            "GGUF magic bytes are missing; the file is not a valid GGUF file.",
        )
        return _fail_from(
            3,
            "Registration did not run because GGUF validation failed.",
            stages,
        )
    stages[2] = _stage(STAGE_NAMES[2], "ok", "GGUF magic bytes verified.")

    requested_model = model_name.strip() if isinstance(model_name, str) else ""
    if (
        not requested_model
        or ".." in requested_model
        or MODEL_NAME_PATTERN.fullmatch(requested_model) is None
    ):
        stages[3] = _stage(
            STAGE_NAMES[3],
            "failed",
            f"Model name '{requested_model or 'none'}' is not a valid Ollama name.",
        )
        return stages

    models_dir = MODELS_DIR
    created_dir = not models_dir.exists()
    created_paths: list[Path] = []
    try:
        models_dir.mkdir(parents=True, exist_ok=True)
        token = uuid.uuid4().hex[:10]
        stem = Path(name).stem or "model"
        safe_stem = re.sub(r"[^A-Za-z0-9_-]", "_", stem)
        model_file = models_dir / f"{safe_stem}_{token}{suffix}"
        modelfile = models_dir / f"Modelfile_{_safe_model_token(requested_model)}_{token}"

        created_paths.append(model_file)
        model_file.write_bytes(bytes(file_bytes))
        created_paths.append(modelfile)
        modelfile.write_text(
            f"FROM {model_file.resolve().as_posix()}\n",
            encoding="utf-8",
        )

        try:
            subprocess.run(
                [
                    "ollama",
                    "create",
                    requested_model,
                    "-f",
                    str(modelfile),
                ],
                capture_output=True,
                text=True,
                timeout=CREATE_TIMEOUT_SECONDS,
                check=True,
            )
        except subprocess.TimeoutExpired:
            _cleanup(created_paths, models_dir, created_dir)
            stages[3] = _stage(
                STAGE_NAMES[3],
                "failed",
                "Ollama create timed out after 300 seconds.",
            )
            return stages
        except Exception as exc:
            _cleanup(created_paths, models_dir, created_dir)
            stages[3] = _stage(
                STAGE_NAMES[3],
                "failed",
                f"Ollama create failed ({type(exc).__name__}).",
            )
            return stages

        try:
            listing = subprocess.run(
                ["ollama", "list"],
                capture_output=True,
                text=True,
                timeout=LIST_TIMEOUT_SECONDS,
                check=True,
            )
        except Exception as exc:
            _cleanup(created_paths, models_dir, created_dir)
            stages[3] = _stage(
                STAGE_NAMES[3],
                "failed",
                f"Ollama list failed during verification ({type(exc).__name__}).",
            )
            return stages

        listed_names = {
            parts[0]
            for line in (listing.stdout or "").splitlines()
            if (parts := line.split()) and parts[0].lower() != "name"
        }
        if requested_model not in listed_names:
            _cleanup(created_paths, models_dir, created_dir)
            stages[3] = _stage(
                STAGE_NAMES[3],
                "failed",
                f"Ollama list did not show '{requested_model}' after create.",
            )
            return stages
    except Exception as exc:
        _cleanup(created_paths, models_dir, created_dir)
        stages[3] = _stage(
            STAGE_NAMES[3],
            "failed",
            f"Local file staging failed ({type(exc).__name__}).",
        )
        return stages

    stages[3] = _stage(
        STAGE_NAMES[3],
        "ok",
        f"Ollama created and listed {requested_model}.",
    )
    return stages
