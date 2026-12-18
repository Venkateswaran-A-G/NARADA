import json
import tempfile
import unittest
from pathlib import Path

from src.evaluator.comparison import (
    compare_runs_by_id,
    compute_verdict_churn,
    format_two_column_report,
)


class TestComparison(unittest.TestCase):
    def _results_path(self, runs: list[dict[str, object]]) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "results.json"
        path.write_text(json.dumps(runs), encoding="utf-8")
        return path

    def _runs(self) -> list[dict[str, object]]:
        return [
            {
                "run_id": "run-a",
                "model_name": "model-a",
                "records": [
                    {
                        "task_id": "T1",
                        "status": "completed",
                        "duration_seconds": 2.0,
                        "tool_events": [{"tool": "mock_order_status"}],
                        "decided_by": "rule",
                        "judge": {"verdict": "correct"},
                    },
                    {
                        "task_id": "T2",
                        "status": "failed",
                        "duration_seconds": 4.0,
                        "tool_events": [],
                        "decided_by": "judge",
                        "judge": {"verdict": "incorrect"},
                    },
                    {
                        "task_id": "T3",
                        "status": "completed",
                        "duration_seconds": 6.0,
                        "tool_events": [],
                        "decided_by": "judge",
                        "judge": {"verdict": "correct"},
                    },
                ],
            },
            {
                "run_id": "run-b",
                "model_name": "model-b",
                "records": [
                    {
                        "task_id": "T1",
                        "status": "completed",
                        "duration_seconds": 3.0,
                        "tool_events": [{"tool": "mock_order_status"}],
                        "decided_by": "judge",
                        "judge": {"verdict": "incorrect"},
                    },
                    {
                        "task_id": "T2",
                        "status": "completed",
                        "duration_seconds": 5.0,
                        "tool_events": [],
                        "decided_by": "judge",
                        "judge": {"verdict": "correct"},
                    },
                    {
                        "task_id": "T3",
                        "status": "completed",
                        "duration_seconds": 7.0,
                        "tool_events": [],
                        "decided_by": "judge",
                        "judge": {"verdict": "not_judged"},
                    },
                    {
                        "task_id": "T4",
                        "status": "completed",
                        "duration_seconds": 8.0,
                        "tool_events": [],
                        "decided_by": "judge",
                        "judge": {"verdict": "correct"},
                    },
                ],
            },
        ]

    def test_verdict_churn_is_unavailable_with_one_rubric_version(self) -> None:
        runs = [
            {
                "run_id": "base",
                "summary": {"rubric_version": "1.0.0"},
                "records": [{"task_id": "T1", "judge": {"verdict": "correct"}}],
            }
        ]
        path = self._results_path(runs)

        result = compute_verdict_churn("base", path)

        self.assertFalse(result["available"])
        self.assertEqual(result["reason"], "fewer than two rubric versions are stored for this base run")
        self.assertEqual(result["rubric_versions"], ["1.0.0"])
        self.assertEqual(result["run_ids"], ["base"])

    def test_verdict_churn_counts_adjacent_transitions_and_repeated_task(self) -> None:
        runs = [
            {
                "run_id": "base",
                "summary": {"rubric_version": "1.0.0"},
                "records": [
                    {"task_id": "T1", "judge": {"verdict": "correct"}},
                    {"task_id": "T2", "judge": {"verdict": "correct"}},
                    {"task_id": "T3", "judge": {"verdict": "incorrect"}},
                ],
            },
            {
                "run_id": "revision-2",
                "rejudged_from": "base",
                "summary": {"rubric_version": "1.1.0"},
                "records": [
                    {"task_id": "T1", "judge": {"verdict": "incorrect"}},
                    {"task_id": "T2", "judge": {"verdict": "incorrect"}},
                    {"task_id": "T3", "judge": {"verdict": "incorrect"}},
                ],
            },
            {
                "run_id": "revision-3",
                "rejudged_from": "base",
                "summary": {"rubric_version": "1.2.0"},
                "records": [
                    {"task_id": "T1", "judge": {"verdict": "correct"}},
                    {"task_id": "T2", "judge": {"verdict": "incorrect"}},
                    {"task_id": "T3", "judge": {"verdict": "correct"}},
                ],
            },
        ]
        path = self._results_path(runs)

        result = compute_verdict_churn("base", path)

        self.assertTrue(result["available"])
        self.assertEqual(result["moved_at_least_once"], 3)
        self.assertEqual(result["moved_more_than_once"], 1)
        self.assertEqual(result["moved_task_ids"], ["T1", "T2", "T3"])
        self.assertEqual(result["moved_more_than_once_ids"], ["T1"])
        self.assertEqual(
            result["transitions"],
            [
                {
                    "from_version": "1.0.0",
                    "to_version": "1.1.0",
                    "moved_count": 2,
                    "moved_task_ids": ["T1", "T2"],
                },
                {
                    "from_version": "1.1.0",
                    "to_version": "1.2.0",
                    "moved_count": 2,
                    "moved_task_ids": ["T1", "T3"],
                },
            ],
        )
        self.assertEqual(result["rubric_versions"], ["1.0.0", "1.1.0", "1.2.0"])
        self.assertEqual(result["run_ids"], ["base", "revision-2", "revision-3"])

    def test_comparison_restricts_metrics_to_tasks_judged_in_both_runs(self) -> None:
        path = self._results_path(self._runs())

        comparison = compare_runs_by_id("run-a", "run-b", path)

        self.assertEqual(comparison["shared_judged_ids"], ["T1", "T2"])
        self.assertEqual(comparison["a"]["total_tasks"], 3)
        self.assertEqual(comparison["b"]["total_tasks"], 4)
        self.assertEqual(comparison["a"]["judged_tasks"], 3)
        self.assertEqual(comparison["b"]["judged_tasks"], 3)
        self.assertEqual(comparison["a"]["correct"], 1)
        self.assertEqual(comparison["a"]["incorrect"], 1)
        self.assertEqual(comparison["b"]["correct"], 1)
        self.assertEqual(comparison["b"]["incorrect"], 1)
        self.assertEqual(comparison["a"]["correct_rate"], 0.5)
        self.assertEqual(comparison["b"]["correct_rate"], 0.5)
        self.assertEqual(comparison["a"]["tool_event_share"], 0.5)
        self.assertEqual(comparison["b"]["tool_event_share"], 0.5)
        self.assertEqual(comparison["a"]["median_duration_seconds"], 3.0)
        self.assertEqual(comparison["b"]["median_duration_seconds"], 4.0)

    def test_comparison_reports_shared_count_and_rule_judge_split(self) -> None:
        path = self._results_path(self._runs())

        comparison = compare_runs_by_id("run-a", "run-b", path)
        report = format_two_column_report(comparison)

        self.assertEqual(comparison["shared_judged_count"], 2)
        self.assertFalse(comparison["shared_set_is_150"])
        self.assertEqual(comparison["a"]["failure_count"], 1)
        self.assertEqual(comparison["b"]["failure_count"], 0)
        self.assertEqual(comparison["a"]["decided_by_rule"], 1)
        self.assertEqual(comparison["a"]["decided_by_judge"], 1)
        self.assertEqual(comparison["b"]["decided_by_rule"], 0)
        self.assertEqual(comparison["b"]["decided_by_judge"], 2)
        self.assertIn("SHARED_JUDGED_COUNT 2", report)
        self.assertIn("Shared judged set is smaller than 150: 2 task(s).", report)
        self.assertIn("decided_by_rule (shared)", report)
        self.assertIn("decided_by_judge (shared)", report)

    def test_comparison_reports_grounded_and_ungrounded_counts(self) -> None:
        path = self._results_path(self._runs())

        comparison = compare_runs_by_id("run-a", "run-b", path)

        first = comparison["a"]
        second = comparison["b"]
        self.assertEqual(first["tool_event_tasks"], 1)
        self.assertEqual(first["tool_event_correct"], 1)
        self.assertEqual(first["tool_event_correct_fraction"], "1/1")
        self.assertEqual(first["no_tool_event_tasks"], 1)
        self.assertEqual(first["no_tool_event_correct"], 0)
        self.assertEqual(first["no_tool_event_correct_fraction"], "0/1")
        self.assertEqual(first["judge_decided_correct"], 0)
        self.assertEqual(first["judge_decided_incorrect"], 1)
        self.assertEqual(first["judge_decided_correct_fraction"], "0/1")
        self.assertEqual(first["rule_decided_correct"], 1)
        self.assertEqual(first["rule_decided_incorrect"], 0)
        self.assertEqual(first["rule_decided_correct_fraction"], "1/1")
        self.assertEqual(second["tool_event_tasks"], 1)
        self.assertEqual(second["tool_event_correct"], 0)
        self.assertEqual(second["tool_event_correct_fraction"], "0/1")
        self.assertEqual(second["no_tool_event_tasks"], 1)
        self.assertEqual(second["no_tool_event_correct"], 1)
        self.assertEqual(second["no_tool_event_correct_fraction"], "1/1")
        self.assertEqual(second["judge_decided_correct"], 1)
        self.assertEqual(second["judge_decided_incorrect"], 1)
        self.assertEqual(second["judge_decided_correct_fraction"], "1/2")
        self.assertEqual(second["rule_decided_tasks"], 0)
        self.assertEqual(second["rule_decided_correct"], 0)
        self.assertEqual(second["rule_decided_incorrect"], 0)
        self.assertEqual(second["rule_decided_correct_fraction"], "unavailable")

    def test_all_tool_event_run_returns_zero_ungrounded_count_without_dividing_by_zero(
        self,
    ) -> None:
        runs = [
            {
                "run_id": "run-c",
                "model_name": "model-c",
                "records": [
                    {
                        "task_id": "T1",
                        "status": "completed",
                        "duration_seconds": 1.0,
                        "tool_events": [{"tool": "mock_order_status"}],
                        "decided_by": "judge",
                        "judge": {"verdict": "correct"},
                    }
                ],
            },
            {
                "run_id": "run-d",
                "model_name": "model-d",
                "records": [
                    {
                        "task_id": "T1",
                        "status": "completed",
                        "duration_seconds": 1.0,
                        "tool_events": [{"tool": "mock_order_status"}],
                        "decided_by": "judge",
                        "judge": {"verdict": "correct"},
                    }
                ],
            },
        ]
        path = self._results_path(runs)

        comparison = compare_runs_by_id("run-c", "run-d", path)

        for key in ("a", "b"):
            metrics = comparison[key]
            self.assertEqual(metrics["tool_event_tasks"], 1)
            self.assertEqual(metrics["no_tool_event_tasks"], 0)
            self.assertEqual(metrics["no_tool_event_correct"], 0)
            self.assertIsNone(metrics["no_tool_event_correct_rate"])
            self.assertEqual(metrics["no_tool_event_correct_fraction"], "unavailable")


if __name__ == "__main__":
    unittest.main()
