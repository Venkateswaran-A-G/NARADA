import subprocess
import unittest
from unittest.mock import patch

from src.models import registry


class TestRegistry(unittest.TestCase):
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
