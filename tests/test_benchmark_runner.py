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


def _write_pilot_csv(
    csv_path: Path,
    rows: list[tuple[str, str, str, str, str, str, str, str, str]],
) -> None:
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "task_id",
                "question",
                "expected",
                "category",
                "tool_required",
                "use_retrieval",
                "document_path",
                "difficulty",
                "notes",
            ]
        )
        for row in rows:
            writer.writerow(row)


class TestBenchmarkRunner(unittest.TestCase):
    def test_exception_record_matches_successful_record_schema(self) -> None:
        task = {
            "task_id": "schema_task",
            "question": "Use retrieval and preserve record keys.",
            "expected": "expected",
            "category": "retrieval",
            "tool_required": "none",
            "difficulty": "easy",
            "use_retrieval": True,
        }
        successful_state = {
            "answer": "successful answer",
            "model_name": "schema-model",
            "retrieval_score": 0.8,
            "retrieval_floor": 0.3,
            "retrieval_below_floor": False,
            "retrieval_top_score": 0.8,
            "retrieved_text": "retrieved content",
            "tool_events": [],
            "tool_error": None,
        }

        with patch.object(
            benchmark_runner.compiled_graph,
            "invoke",
            side_effect=[successful_state, RuntimeError("forced task failure")],
        ):
            successful = benchmark_runner.run_single_task(task)
            failed = benchmark_runner.run_single_task(task)

        self.assertEqual(set(failed), set(successful))
        self.assertFalse(failed["retrieval_below_floor"])
        self.assertIsNone(failed["retrieval_top_score"])
        self.assertEqual(failed["status"], "failed")
        print(f"FAILURE_RECORD {failed}")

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
                self.assertEqual(payload["model_name"], "cli-model")
                return {
                    "answer": f"Answer to: {payload['question']}",
                    "model_name": payload["model_name"],
                }

            with patch.object(benchmark_runner.compiled_graph, "invoke", side_effect=fake_invoke) as mock_invoke:
                run_entry = benchmark_runner.run_benchmark(
                    csv_path=csv_path,
                    results_path=results_path,
                    judge_enabled=False,
                    model_name="cli-model",
                )

            self.assertEqual(mock_invoke.call_count, 3)
            self.assertEqual(len(run_entry["records"]), 3)
            self.assertEqual(run_entry["model_name"], "cli-model")

            for record in run_entry["records"]:
                self.assertEqual(record["status"], "completed")
                self.assertIsNone(record["error_type"])
                self.assertIsNone(record["error_message"])
                self.assertIsInstance(record["duration_seconds"], float)
                self.assertGreaterEqual(record["duration_seconds"], 0.0)
                self.assertEqual(record["model_name"], "cli-model")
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
                    judge_enabled=False,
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
                    judge_enabled=False,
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
                    judge_enabled=False,
                )
                second_run = benchmark_runner.run_benchmark(
                    csv_path=csv_path,
                    results_path=results_path,
                    judge_enabled=False,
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

    def test_no_retrieval_records_null_score_not_zero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            csv_path = tmp_path / "benchmark.csv"
            results_path = tmp_path / "results_log.json"
            _write_pilot_csv(
                csv_path,
                [
                    (
                        "T-001",
                        "What is the capital of France?",
                        "Paris",
                        "plain_answer",
                        "",
                        "no",
                        "",
                        "easy",
                        "runner smoke test",
                    ),
                ],
            )

            def fake_invoke(payload: dict) -> dict:
                self.assertIs(payload["use_retrieval"], False)
                self.assertNotIn("document_path", payload)
                self.assertNotIn("model_name", payload)
                return {
                    "answer": "Paris",
                    "model_name": "llama3.2:latest",
                    "retrieval_score": 0.0,
                    "retrieval_floor": 0.30,
                }

            with patch.object(benchmark_runner.compiled_graph, "invoke", side_effect=fake_invoke):
                run_entry = benchmark_runner.run_benchmark(
                    csv_path=csv_path,
                    results_path=results_path,
                    judge_enabled=False,
                )

            record = run_entry["records"][0]
            self.assertEqual(record["status"], "completed")
            self.assertIsNone(record["retrieval_score"])
            self.assertNotEqual(record["retrieval_score"], 0.0)
            self.assertIsNone(record["retrieval_floor"])
            self.assertFalse(record["retrieval_below_floor"])
            self.assertIsNone(record["retrieval_top_score"])
            self.assertEqual(record["answer"], "Paris")
            self.assertIsNone(record["error_type"])

    def test_retrieval_records_float_score_and_floor(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            csv_path = tmp_path / "benchmark.csv"
            results_path = tmp_path / "results_log.json"
            _write_pilot_csv(
                csv_path,
                [
                    (
                        "T-002",
                        "Which tool stores vectors and finds similar information?",
                        "Qdrant stores vectors and finds similar information.",
                        "retrieval",
                        "",
                        "yes",
                        "",
                        "easy",
                        "relevant match expected",
                    ),
                ],
            )

            def fake_invoke(payload: dict) -> dict:
                self.assertIs(payload["use_retrieval"], True)
                return {
                    "answer": "Qdrant stores vectors and finds similar information.",
                    "model_name": "llama3.2:latest",
                    "retrieval_score": 0.651,
                    "retrieval_floor": 0.30,
                }

            with patch.object(benchmark_runner.compiled_graph, "invoke", side_effect=fake_invoke):
                run_entry = benchmark_runner.run_benchmark(
                    csv_path=csv_path,
                    results_path=results_path,
                    judge_enabled=False,
                )

            record = run_entry["records"][0]
            self.assertEqual(record["status"], "completed")
            self.assertIsInstance(record["retrieval_score"], float)
            self.assertEqual(record["retrieval_floor"], 0.30)

    def test_t003_failure_does_not_stop_other_tasks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            csv_path = tmp_path / "benchmark.csv"
            results_path = tmp_path / "results_log.json"
            _write_pilot_csv(
                csv_path,
                [
                    (
                        "T-001",
                        "What is the capital of France?",
                        "Paris",
                        "plain_answer",
                        "",
                        "no",
                        "",
                        "easy",
                        "runner smoke test",
                    ),
                    (
                        "T-002",
                        "Which tool stores vectors and finds similar information?",
                        "Qdrant stores vectors and finds similar information.",
                        "retrieval",
                        "",
                        "yes",
                        "",
                        "easy",
                        "relevant match expected",
                    ),
                    (
                        "T-003",
                        "Which tool stores vectors in a missing document?",
                        "retrieval failure recorded",
                        "error_path",
                        "",
                        "yes",
                        "data/docs/missing.txt",
                        "easy",
                        "must fail and must not stop the run",
                    ),
                ],
            )

            verbatim_error = "[Errno 2] No such file or directory: 'data/docs/missing.txt'"

            def fake_invoke(payload: dict) -> dict:
                if payload.get("document_path") == "data/docs/missing.txt":
                    raise FileNotFoundError(verbatim_error)
                if payload["use_retrieval"]:
                    return {
                        "answer": "Qdrant",
                        "model_name": "llama3.2:latest",
                        "retrieval_score": 0.65,
                        "retrieval_floor": 0.30,
                    }
                return {"answer": "Paris", "model_name": "llama3.2:latest"}

            with patch.object(benchmark_runner.compiled_graph, "invoke", side_effect=fake_invoke):
                run_entry = benchmark_runner.run_benchmark(
                    csv_path=csv_path,
                    results_path=results_path,
                    judge_enabled=False,
                )

            records_by_id = {r["task_id"]: r for r in run_entry["records"]}
            self.assertEqual(set(records_by_id.keys()), {"T-001", "T-002", "T-003"})

            self.assertEqual(records_by_id["T-001"]["status"], "completed")
            self.assertEqual(records_by_id["T-002"]["status"], "completed")

            failed = records_by_id["T-003"]
            self.assertEqual(failed["status"], "failed")
            self.assertEqual(failed["error_type"], "FileNotFoundError")
            self.assertEqual(failed["error_message"], verbatim_error)
            self.assertIsNone(failed["retrieval_score"])
            self.assertIsNone(failed["retrieval_floor"])

    def test_default_dataset_resolves_to_150_rows_without_retrieval(self) -> None:
        self.assertEqual(benchmark_runner.DEFAULT_CSV_PATH, Path("data/benchmark.csv"))

        tasks = benchmark_runner.load_benchmark_tasks()
        self.assertEqual(len(tasks), 150)
        self.assertFalse(any(task["use_retrieval"] for task in tasks))

        with benchmark_runner.DEFAULT_CSV_PATH.open(
            "r", encoding="utf-8", newline=""
        ) as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 150)
        self.assertNotIn(
            "yes", {row["use_retrieval"].strip().lower() for row in rows}
        )


if __name__ == "__main__":
    unittest.main()
