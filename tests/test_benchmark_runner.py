import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.evaluator import benchmark_runner


def _write_tasks_csv(
    csv_path: Path,
    rows: list[tuple[str, str, str, str, str, str]],
) -> None:
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["task_id", "question", "expected", "category", "tool_required", "difficulty"])
        for row in rows:
            writer.writerow(row)


class TestBenchmarkRunner(unittest.TestCase):
    def test_three_fake_tasks_completed_with_durations(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            csv_path = tmp_path / "benchmark.csv"
            results_path = tmp_path / "results_log.json"
            _write_tasks_csv(
                csv_path,
                [
                    ("task_1", "What is 2 + 2?", "4", "math", "none", "easy"),
                    ("task_2", "Capital of France?", "Paris", "geography", "none", "easy"),
                    ("task_3", "Boiling point of water?", "100C", "science", "none", "medium"),
                ],
            )

            def fake_invoke(payload: dict) -> dict:
                return {
                    "answer": f"Answer to: {payload['question']}",
                    "model_name": "gemini-test-model",
                }

            with patch.object(benchmark_runner.compiled_graph, "invoke", side_effect=fake_invoke) as mock_invoke:
                run_entry = benchmark_runner.run_benchmark(
                    csv_path=csv_path,
                    results_path=results_path,
                )

            self.assertEqual(mock_invoke.call_count, 3)
            self.assertEqual(len(run_entry["records"]), 3)
            self.assertEqual(run_entry["model_name"], "gemini-test-model")

            for record in run_entry["records"]:
                self.assertEqual(record["status"], "completed")
                self.assertIsNone(record["error_type"])
                self.assertIsNone(record["error_message"])
                self.assertIsInstance(record["duration_seconds"], float)
                self.assertGreaterEqual(record["duration_seconds"], 0.0)
                self.assertEqual(record["model_name"], "gemini-test-model")
                self.assertIsInstance(record["answer"], str)
                self.assertTrue(len(record["answer"]) > 0)

    def test_failed_task_records_verbatim_error_and_allows_remaining_tasks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            csv_path = tmp_path / "benchmark.csv"
            results_path = tmp_path / "results_log.json"
            _write_tasks_csv(
                csv_path,
                [
                    ("task_6", "Task six succeeds", "exp6", "cat6", "yes", "easy"),
                    ("task_7", "Task seven fails retrieval", "exp7", "cat7", "yes", "hard"),
                    ("task_8", "Task eight succeeds", "exp8", "cat8", "no", "medium"),
                ],
            )

            verbatim_error = "Retriever timeout: index shard #3 unreachable [ERR_504]"

            def fake_invoke(payload: dict) -> dict:
                question = payload["question"]
                if "seven" in question:
                    raise RuntimeError(verbatim_error)
                return {"answer": f"OK: {question}", "model_name": "model-alpha"}

            with patch.object(benchmark_runner.compiled_graph, "invoke", side_effect=fake_invoke):
                run_entry = benchmark_runner.run_benchmark(
                    csv_path=csv_path,
                    results_path=results_path,
                )

            records_by_id = {r["task_id"]: r for r in run_entry["records"]}
            self.assertEqual(set(records_by_id.keys()), {"task_6", "task_7", "task_8"})

            self.assertEqual(records_by_id["task_6"]["status"], "completed")
            self.assertEqual(records_by_id["task_6"]["answer"], "OK: Task six succeeds")
            self.assertEqual(records_by_id["task_6"]["expected"], "exp6")
            self.assertEqual(records_by_id["task_6"]["category"], "cat6")
            self.assertEqual(records_by_id["task_6"]["tool_required"], "yes")
            self.assertEqual(records_by_id["task_6"]["difficulty"], "easy")

            failed = records_by_id["task_7"]
            self.assertEqual(failed["status"], "failed")
            self.assertEqual(failed["error_type"], "RuntimeError")
            self.assertEqual(failed["error_message"], verbatim_error)
            self.assertEqual(failed["model_name"], "unknown")

            self.assertEqual(records_by_id["task_8"]["status"], "completed")
            self.assertEqual(records_by_id["task_8"]["answer"], "OK: Task eight succeeds")

    def test_failed_record_has_no_answer_and_missing_answer_key_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            csv_path = tmp_path / "benchmark.csv"
            results_path = tmp_path / "results_log.json"
            _write_tasks_csv(
                csv_path,
                [
                    ("task_err", "Trigger exception", "exp", "cat", "no", "easy"),
                    ("task_no_ans", "State without answer key", "exp2", "cat", "no", "easy"),
                ],
            )

            with patch.object(
                benchmark_runner.compiled_graph,
                "invoke",
                side_effect=[
                    ValueError("Invalid context window"),
                    {"model_name": "model-beta", "raw_state": {"foo": "bar"}},
                ],
            ):
                run_entry = benchmark_runner.run_benchmark(
                    csv_path=csv_path,
                    results_path=results_path,
                )

            rec_err, rec_no_ans = run_entry["records"]
            self.assertEqual(rec_err["status"], "failed")
            self.assertIsNone(rec_err["answer"])
            self.assertEqual(rec_err["error_message"], "Invalid context window")

            self.assertEqual(rec_no_ans["status"], "failed")
            self.assertIsNone(rec_no_ans["answer"])
            self.assertEqual(rec_no_ans["error_message"], "graph returned no answer field")
            self.assertEqual(rec_no_ans["model_name"], "model-beta")

    def test_two_runs_append_with_distinct_run_ids(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            csv_path = tmp_path / "benchmark.csv"
            results_path = tmp_path / "results_log.json"
            _write_tasks_csv(
                csv_path,
                [("t1", "Hello?", "Hi", "greeting", "no", "easy")],
            )

            with patch.object(
                benchmark_runner.compiled_graph,
                "invoke",
                side_effect=[
                    {"answer": "Run 1 response", "model_name": "model-run-1"},
                    {"answer": "Run 2 response", "model_name": "model-run-2"},
                ],
            ):
                first_run = benchmark_runner.run_benchmark(
                    csv_path=csv_path,
                    results_path=results_path,
                )
                second_run = benchmark_runner.run_benchmark(
                    csv_path=csv_path,
                    results_path=results_path,
                )

            saved_runs = json.loads(results_path.read_text(encoding="utf-8"))
            self.assertIsInstance(saved_runs, list)
            self.assertEqual(len(saved_runs), 2)

            self.assertEqual(saved_runs[0]["run_id"], first_run["run_id"])
            self.assertEqual(saved_runs[1]["run_id"], second_run["run_id"])
            self.assertNotEqual(saved_runs[0]["run_id"], saved_runs[1]["run_id"])

            self.assertEqual(saved_runs[0]["model_name"], "model-run-1")
            self.assertEqual(saved_runs[0]["records"][0]["answer"], "Run 1 response")

            self.assertEqual(saved_runs[1]["model_name"], "model-run-2")
            self.assertEqual(saved_runs[1]["records"][0]["answer"], "Run 2 response")


if __name__ == "__main__":
    unittest.main()