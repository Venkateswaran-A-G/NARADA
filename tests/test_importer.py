import struct
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from src.models import importer, registry
from src.models.importer import import_model
from src.models.registry import OLLAMA_CLI

def _valid_header(version=3, tensors=2, metadata=1):
    return (
        b"GGUF"
        + struct.pack("<i", version)
        + struct.pack("<q", tensors)
        + struct.pack("<q", metadata)
    )


class TestGgufInspector(unittest.TestCase):
    def test_real_header_bytes_are_accepted_without_subprocess(self):
        with tempfile.TemporaryDirectory() as directory:
            model_path = Path(directory) / "valid.gguf"
            header = bytearray()
            header.extend(b"GGUF")
            header.extend((3).to_bytes(4, "little", signed=True))
            header.extend((7).to_bytes(8, "little", signed=True))
            header.extend((4).to_bytes(8, "little", signed=True))
            model_path.write_bytes(header)
            with patch("src.models.importer.subprocess.run", side_effect=AssertionError("subprocess called")):
                result = importer.inspect_gguf(model_path)
        self.assertTrue(result["exists"])
        self.assertTrue(result["valid"])
        self.assertEqual(result["absolute_path"], str(model_path.resolve()))
        self.assertEqual(result["size_bytes"], 24)
        self.assertEqual(result["magic"], "GGUF")
        self.assertEqual(result["version"], 3)
        self.assertEqual(result["tensor_count"], 7)
        self.assertEqual(result["metadata_key_value_count"], 4)

    def test_wrong_magic_is_rejected_with_its_own_message(self):
        with tempfile.TemporaryDirectory() as directory:
            model_path = Path(directory) / "wrong.gguf"
            model_path.write_bytes(b"NOPE" + _valid_header()[4:])
            result = importer.inspect_gguf(model_path)
        self.assertFalse(result["valid"])
        self.assertIn("wrong GGUF magic", result["error"])

    def test_truncated_header_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            model_path = Path(directory) / "truncated.gguf"
            model_path.write_bytes(b"GGUF" + struct.pack("<i", 3))
            result = importer.inspect_gguf(model_path)
        self.assertFalse(result["valid"])
        self.assertIn("truncated GGUF header", result["error"])

    def test_unsupported_version_reports_the_version_found(self):
        with tempfile.TemporaryDirectory() as directory:
            model_path = Path(directory) / "version.gguf"
            model_path.write_bytes(b"GGUF" + struct.pack("<i", 4) + b"\x00" * 16)
            result = importer.inspect_gguf(model_path)
        self.assertFalse(result["valid"])
        self.assertEqual(result["version"], 4)
        self.assertIn("unsupported GGUF version 4", result["error"])

    def test_empty_and_under_four_byte_files_have_distinct_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            empty_path = Path(directory) / "empty.gguf"
            short_path = Path(directory) / "short.gguf"
            empty_path.write_bytes(b"")
            short_path.write_bytes(b"GGU")
            empty = importer.inspect_gguf(empty_path)
            short = importer.inspect_gguf(short_path)
        self.assertEqual(empty["error"], "GGUF file is empty")
        self.assertIn("under 4 bytes", short["error"])


class TestImportStages(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.model_path = Path(self.directory.name) / "model.gguf"
        self.model_path.write_bytes(_valid_header())

    def tearDown(self):
        self.directory.cleanup()

    def test_nonzero_create_fails_stage_three_and_skips_verify_with_real_output(self):
        create_result = SimpleNamespace(returncode=2, stdout="create output", stderr="decoder rejected GGUF")
        with patch("src.models.importer.shutil.which", return_value=None), patch(
            "src.models.importer.subprocess.run", return_value=create_result
        ) as run:
            stages = importer.import_model(self.model_path, "demo-model")
        self.assertEqual([stage["status"] for stage in stages], ["passed", "passed", "failed", "skipped"])
        self.assertEqual(stages[2]["stage"], "create")
        self.assertEqual(stages[2]["returncode"], 2)
        self.assertEqual(stages[2]["stdout"], "create output")
        self.assertEqual(stages[2]["stderr"], "decoder rejected GGUF")
        self.assertEqual(stages[3]["stage"], "verify")
        self.assertEqual(run.call_args.args[0][:4], ["ollama", "create", "demo-model", "-f"])
        self.assertEqual(run.call_args.kwargs["timeout"], 600)

    def test_create_success_without_name_in_list_fails_verify(self):
        create_result = SimpleNamespace(returncode=0, stdout="model created", stderr="")
        list_result = SimpleNamespace(returncode=0, stdout="NAME ID SIZE MODIFIED\nother:latest id 1 GB 1 hour ago\n", stderr="")
        with patch("src.models.importer.shutil.which", return_value=None), patch(
            "src.models.importer.subprocess.run", side_effect=[create_result, list_result]
        ):
            stages = importer.import_model(self.model_path, "demo-model")
        self.assertEqual([stage["status"] for stage in stages], ["passed", "passed", "passed", "failed"])
        self.assertIn("not present in ollama list", stages[3]["detail"])
        self.assertEqual(stages[3]["stdout"], list_result.stdout[-400:])

    def test_missing_executable_is_a_failed_create_not_a_skipped_create(self):
        with patch("src.models.importer.shutil.which", return_value=None), patch(
            "src.models.importer.subprocess.run", side_effect=FileNotFoundError("ollama executable missing")
        ):
            stages = importer.import_model(self.model_path, "demo-model")
        self.assertEqual(stages[2]["status"], "failed")
        self.assertEqual(stages[2]["stderr"], "ollama executable missing")
        self.assertEqual(stages[3]["status"], "skipped")

    def test_validate_rejects_duplicate_name_and_skips_later_stages(self):
        list_result = SimpleNamespace(
            returncode=0,
            stdout="NAME ID SIZE MODIFIED\ndemo-model id 1 GB 1 hour ago\n",
            stderr="",
        )
        with patch("src.models.importer.shutil.which", return_value="ollama.exe"), patch(
            "src.models.importer.subprocess.run", return_value=list_result
        ):
            stages = importer.import_model(self.model_path, "demo-model")
        self.assertEqual([stage["status"] for stage in stages], ["failed", "skipped", "skipped", "skipped"])
        self.assertIn("already exists", stages[0]["detail"]["error"])

    def test_prepare_reports_modelfile_path_and_contents(self):
        create_result = SimpleNamespace(returncode=1, stdout="", stderr="stop after prepare")
        with patch("src.models.importer.shutil.which", return_value=None), patch(
            "src.models.importer.subprocess.run", return_value=create_result
        ):
            stages = importer.import_model(self.model_path, "prepared-model")
        prepare = stages[1]["detail"]
        self.assertTrue(Path(prepare["path"]).is_absolute())
        self.assertIn(str(self.model_path.resolve()), prepare["contents"])
        self.assertFalse(prepare["retained"])
        self.assertFalse(Path(prepare["path"]).exists())
        self.assertFalse(Path(prepare["path"]).parent.exists())


class TestModelRegistry(unittest.TestCase):
    def test_registry_lists_current_ollama_models_without_stale_cache(self):
        first = SimpleNamespace(
            returncode=0,
            stdout="NAME ID SIZE MODIFIED\na:latest id-a 2 GB 3 days ago\n",
            stderr="",
        )
        second = SimpleNamespace(
            returncode=0,
            stdout="NAME ID SIZE MODIFIED\nb:latest id-b 5 GB 1 hour ago\n",
            stderr="",
        )
        with patch("src.models.registry.subprocess.run", side_effect=[first, second]) as run:
            first_models = registry.list_installed_models()
            second_models = registry.list_installed_models()
        self.assertEqual(first_models, [{"name": "a:latest", "size": "2 GB", "modified": "3 days ago"}])
        self.assertEqual(second_models, [{"name": "b:latest", "size": "5 GB", "modified": "1 hour ago"}])
        self.assertEqual(run.call_count, 2)

    def test_registry_reports_unknown_name_as_unknown(self):
        with patch("src.models.registry.list_installed_models", return_value=[]):
            result = registry.resolve("not-installed")
        self.assertEqual(result["status"], "unknown")
        self.assertEqual(result["source"], "unknown")
        self.assertFalse(result["installed"])
        
class TestImportWorkspace(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.model_path = Path(self.directory.name) / "model.gguf"
        self.model_path.write_bytes(_valid_header())

    def _import(self, name, create_result=None, list_stdout=None):
        create_result = create_result or SimpleNamespace(
            returncode=0, stdout="model created", stderr=""
        )
        list_result = SimpleNamespace(
            returncode=0,
            stdout=list_stdout or f"NAME ID SIZE MODIFIED\n{name}:latest id 1 GB now\n",
            stderr="",
        )
        with patch("src.models.importer.shutil.which", return_value=None), patch(
            "src.models.importer.subprocess.run", side_effect=[create_result, list_result]
        ):
            return importer.import_model(self.model_path, name)

    def _prepare_paths(self, stages):
        return [
            stage["detail"]["path"]
            for stage in stages
            if stage["stage"] == "prepare" and stage["status"] == "passed"
        ]

    def test_two_imports_same_name_get_different_modelfile_paths(self):
        first = self._prepare_paths(self._import("samename"))
        second = self._prepare_paths(self._import("samename"))
        self.assertEqual(len(first), 1)
        self.assertEqual(len(second), 1)
        self.assertNotEqual(first[0], second[0])

    def test_slash_in_name_fails_at_validate(self):
        stages = importer.import_model(self.model_path, "../escape")
        self.assertEqual(stages[0]["stage"], "validate")
        self.assertEqual(stages[0]["status"], "failed")
        self.assertEqual({stage["status"] for stage in stages[1:]}, {"skipped"})

    def test_dot_only_name_fails_at_validate(self):
        stages = importer.import_model(self.model_path, "..")
        self.assertEqual(stages[0]["stage"], "validate")
        self.assertEqual(stages[0]["status"], "failed")

    def test_workspace_is_removed_after_success(self):
        stages = self._import("goodname")
        self.assertEqual([stage["status"] for stage in stages], ["passed"] * 4)
        path = Path(self._prepare_paths(stages)[0])
        self.assertFalse(path.exists())
        self.assertFalse(path.parent.exists())

    def test_workspace_is_removed_after_create_failure(self):
        stages = self._import(
            "goodname", create_result=SimpleNamespace(returncode=1, stdout="", stderr="boom")
        )
        path = Path(self._prepare_paths(stages)[0])
        self.assertFalse(path.exists())
        self.assertFalse(path.parent.exists())
if __name__ == "__main__":
    unittest.main()
