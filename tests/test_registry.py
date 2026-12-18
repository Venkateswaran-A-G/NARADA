import subprocess
import struct
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from src.models import importer, registry
from src.ui import components


class TestRegistry(unittest.TestCase):
    def test_registry_importer_and_ui_share_the_ollama_wrapper(self) -> None:
        def completed(command, stdout, returncode=0, stderr=""):
            return subprocess.CompletedProcess(
                args=command,
                returncode=returncode,
                stdout=stdout,
                stderr=stderr,
            )

        list_existing = "NAME ID SIZE MODIFIED\nexisting:latest id 2 GB 1 day ago\n"
        list_created = "NAME ID SIZE MODIFIED\nnew-model:latest id 3 GB 1 hour ago\n"
        ui_list = "NAME ID SIZE MODIFIED\nui-model:latest id 4 GB 2 hours ago\n"
        results = [
            completed(["ollama", "list"], list_existing),
            completed(["ollama", "list"], list_existing),
            completed(["ollama", "create", "new-model", "-f", "unused"], "created"),
            completed(["ollama", "list"], list_created),
            completed(["ollama", "list"], ui_list),
        ]

        with tempfile.TemporaryDirectory() as directory:
            model_path = Path(directory) / "model.gguf"
            model_path.write_bytes(
                b"GGUF"
                + struct.pack("<i", 3)
                + struct.pack("<q", 1)
                + struct.pack("<q", 1)
            )
            with patch(
                "src.models.registry.subprocess.run", side_effect=results
            ) as subprocess_run, patch.object(
                registry.OLLAMA_CLI,
                "run_command",
                wraps=registry.OLLAMA_CLI.run_command,
            ) as wrapper_run, patch(
                "src.models.importer.shutil.which", return_value="ollama"
            ):
                registered_models = registry.list_installed_models()
                import_stages = importer.import_model(model_path, "new-model")
                ui_output = components._run_ollama_list()

        self.assertEqual(registered_models[0]["name"], "existing:latest")
        self.assertEqual([stage["status"] for stage in import_stages], [
            "passed", "passed", "passed", "passed"
        ])
        self.assertIn("ui-model:latest", ui_output)
        self.assertEqual(subprocess_run.call_count, 5)
        self.assertEqual(wrapper_run.call_count, subprocess_run.call_count)

    def test_list_models_parses_name_size_and_modified(self) -> None:
        output = (
            "NAME ID SIZE MODIFIED\n"
            "llama3.2:latest a80c4f17acd5 2.0 GB 3 weeks ago\n"
            "qwen2.5:0.5b c5396e06af29 397 MB 1 day ago\n"
        )
        with patch.object(
            registry.subprocess,
            "run",
            return_value=subprocess.CompletedProcess(
                args=["ollama", "list"],
                returncode=0,
                stdout=output,
                stderr="",
            ),
        ) as mock_run:
            result = registry.list_models()

        self.assertTrue(result["ok"])
        self.assertEqual(
            result["models"],
            [
                {
                    "name": "llama3.2:latest",
                    "size": "2.0 GB",
                    "modified": "3 weeks ago",
                },
                {
                    "name": "qwen2.5:0.5b",
                    "size": "397 MB",
                    "modified": "1 day ago",
                },
            ],
        )
        self.assertEqual(mock_run.call_args.args[0], ["ollama", "list"])
        self.assertNotIn("error", result)

    def test_unreachable_ollama_returns_empty_list_and_error(self) -> None:
        with patch.object(
            registry.subprocess,
            "run",
            side_effect=FileNotFoundError("ollama not found"),
        ):
            result = registry.list_models()

        self.assertFalse(result["ok"])
        self.assertEqual(result["models"], [])
        self.assertIn("FileNotFoundError", result["error"])


if __name__ == "__main__":
    unittest.main()
