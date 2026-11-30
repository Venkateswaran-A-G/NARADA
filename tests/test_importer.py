import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.models import importer


def _completed(stdout: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(args=[], returncode=0, stdout=stdout, stderr="")


class TestImporter(unittest.TestCase):
    def test_valid_gguf_is_created_and_verified(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            models_dir = Path(tmp_dir) / "models"
            calls: list[list[str]] = []

            def fake_run(args: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
                calls.append(list(args))
                self.assertEqual(kwargs["timeout"], 300 if args[1] == "create" else 10)
                self.assertTrue(kwargs["check"])
                if args[1] == "create":
                    return _completed()
                return _completed(
                    "NAME ID SIZE MODIFIED\n"
                    "imported:test abc 1.2 MB 3 weeks ago\n"
                )

            with patch.object(importer, "MODELS_DIR", models_dir), patch.object(
                importer.subprocess, "run", side_effect=fake_run
            ):
                stages = importer.import_model(
                    b"GGUF-fake-model-bytes",
                    "candidate.gguf",
                    "imported:test",
                )

            self.assertEqual(
                [stage["status"] for stage in stages],
                ["ok", "ok", "ok", "ok"],
            )
            self.assertEqual(
                [stage["name"] for stage in stages],
                ["Received", "Format checked", "Validated", "Registered"],
            )
            self.assertEqual(
                stages[2]["message"],
                "GGUF magic bytes verified.",
            )
            self.assertEqual(
                stages[3]["message"],
                "Ollama created and listed imported:test.",
            )
            self.assertEqual(calls[0][:3], ["ollama", "create", "imported:test"])
            self.assertEqual(calls[1], ["ollama", "list"])

            files = sorted(models_dir.iterdir(), key=lambda path: path.name)
            self.assertEqual(len(files), 2)
            modelfiles = [path for path in files if path.name.startswith("Modelfile_")]
            self.assertEqual(len(modelfiles), 1)
            self.assertTrue(modelfiles[0].read_text(encoding="utf-8").startswith("FROM "))

    def test_unsupported_extension_fails_before_writing_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            models_dir = Path(tmp_dir) / "models"
            with patch.object(importer, "MODELS_DIR", models_dir):
                stages = importer.import_model(b"GGUF", "candidate.bin", "imported:test")

            self.assertEqual(
                [stage["status"] for stage in stages],
                ["ok", "failed", "failed", "failed"],
            )
            self.assertEqual(
                stages[1]["message"],
                "Unsupported format '.bin'; only .gguf and .safetensors are accepted.",
            )
            self.assertFalse(models_dir.exists())

    def test_bad_gguf_magic_fails_before_writing_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            models_dir = Path(tmp_dir) / "models"
            with patch.object(importer, "MODELS_DIR", models_dir):
                stages = importer.import_model(b"NOTGGUF", "candidate.gguf", "imported:test")

            self.assertEqual(
                [stage["status"] for stage in stages],
                ["ok", "ok", "failed", "failed"],
            )
            self.assertEqual(
                stages[2]["message"],
                "GGUF magic bytes are missing; the file is not a valid GGUF file.",
            )
            self.assertFalse(models_dir.exists())

    def test_safetensors_is_explicitly_not_supported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            models_dir = Path(tmp_dir) / "models"
            with patch.object(importer, "MODELS_DIR", models_dir):
                stages = importer.import_model(
                    b"safetensors bytes",
                    "candidate.safetensors",
                    "imported:test",
                )

            self.assertEqual(
                [stage["status"] for stage in stages],
                ["ok", "ok", "not_supported", "not_supported"],
            )
            self.assertEqual(
                stages[2]["message"],
                "Safetensors files require conversion to GGUF; "
                "conversion is not supported in this version.",
            )
            self.assertFalse(models_dir.exists())

    def test_create_failure_removes_all_staged_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            models_dir = Path(tmp_dir) / "models"
            failure = subprocess.CalledProcessError(
                1,
                ["ollama", "create"],
                output="create failed",
                stderr="create failed",
            )

            def fake_run(args: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
                raise failure

            with patch.object(importer, "MODELS_DIR", models_dir), patch.object(
                importer.subprocess, "run", side_effect=fake_run
            ):
                stages = importer.import_model(
                    b"GGUF-fake-model-bytes",
                    "candidate.gguf",
                    "imported:test",
                )

            self.assertEqual(stages[3]["status"], "failed")
            self.assertEqual(
                stages[3]["message"],
                "Ollama create failed (CalledProcessError).",
            )
            if models_dir.exists():
                self.assertEqual(list(models_dir.iterdir()), [])
            else:
                self.assertFalse(models_dir.exists())

    def test_missing_name_after_create_fails_verification_and_cleans_up(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            models_dir = Path(tmp_dir) / "models"

            def fake_run(args: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
                if args[1] == "create":
                    return _completed()
                return _completed("NAME ID SIZE MODIFIED\nother:model abc 1.2 MB now\n")

            with patch.object(importer, "MODELS_DIR", models_dir), patch.object(
                importer.subprocess, "run", side_effect=fake_run
            ):
                stages = importer.import_model(
                    b"GGUF-fake-model-bytes",
                    "candidate.gguf",
                    "imported:test",
                )

            self.assertEqual(stages[3]["status"], "failed")
            self.assertEqual(
                stages[3]["message"],
                "Ollama list did not show 'imported:test' after create.",
            )
            if models_dir.exists():
                self.assertEqual(list(models_dir.iterdir()), [])
            else:
                self.assertFalse(models_dir.exists())


if __name__ == "__main__":
    unittest.main()
