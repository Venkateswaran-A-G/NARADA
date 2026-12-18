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
                "started_at": "2026-01-01T00:00:00Z",
                "records": [
                    {
                        "task_id": "T1",
                        "judge": {"verdict": "correct", "rubric_version": "1.0.0"},
                    }
                ],
            }
        ]
        path = self._results_path(runs)

        result = compute_verdict_churn("base", path)

        self.assertFalse(result["available"])
        self.assertEqual(result["marker"], "not-available")
        self.assertEqual(result["reason"], "fewer than two transitions in the full chain")
        self.assertEqual(result["run_ids"], ["base"])
        self.assertEqual(result["version_sets"], [{"run_id": "base", "versions": ["1.0.0"]}])
        self.assertEqual(result["transitions"], [])

    def test_verdict_churn_counts_adjacent_transitions_and_repeated_task(self) -> None:
        runs = [
            {
                "run_id": "base",
                "started_at": "2026-01-01T00:00:00Z",
                "records": [
                    {"task_id": "T1", "judge": {"verdict": "correct", "rubric_version": "1.0.0"}},
                    {"task_id": "T2", "judge": {"verdict": "correct", "rubric_version": "1.0.0"}},
                    {"task_id": "T3", "judge": {"verdict": "incorrect", "rubric_version": "1.0.0"}},
                ],
            },
            {
                "run_id": "revision-2",
                "rejudged_from": "base",
                "started_at": "2026-01-02T00:00:00Z",
                "records": [
                    {"task_id": "T1", "judge": {"verdict": "incorrect", "rubric_version": "1.1.0"}},
                    {"task_id": "T2", "judge": {"verdict": "incorrect", "rubric_version": "1.1.0"}},
                    {"task_id": "T3", "judge": {"verdict": "incorrect", "rubric_version": "1.1.0"}},
                ],
            },
            {
                "run_id": "revision-3",
                "rejudged_from": "base",
                "started_at": "2026-01-03T00:00:00Z",
                "records": [
                    {"task_id": "T1", "judge": {"verdict": "correct", "rubric_version": "1.2.0"}},
                    {"task_id": "T2", "judge": {"verdict": "incorrect", "rubric_version": "1.2.0"}},
                    {"task_id": "T3", "judge": {"verdict": "correct", "rubric_version": "1.2.0"}},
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
                    "from_run_id": "base",
                    "to_run_id": "revision-2",
                    "from_version_set": ["1.0.0"],
                    "to_version_set": ["1.1.0"],
                    "kind": "RUBRIC CHANGE",
                    "moved_task_ids": ["T1", "T2"],
                },
                {
                    "from_run_id": "revision-2",
                    "to_run_id": "revision-3",
                    "from_version_set": ["1.1.0"],
                    "to_version_set": ["1.2.0"],
                    "kind": "RUBRIC CHANGE",
                    "moved_task_ids": ["T1", "T3"],
                },
            ],
        )
        self.assertEqual(result["run_ids"], ["base", "revision-2", "revision-3"])

    def test_single_run_log_returns_not_available_marker(self) -> None:
        runs = [
            {
                "run_id": "base",
                "started_at": "2026-01-01T00:00:00Z",
                "records": [
                    {"task_id": "T1", "judge": {"verdict": "correct", "rubric_version": "1.0"}}
                ],
            }
        ]
        path = self._results_path(runs)

        result = compute_verdict_churn("base", path)

        self.assertFalse(result["available"])
        self.assertEqual(result["marker"], "not-available")
        self.assertEqual(result["reason"], "fewer than two transitions in the full chain")

    def test_same_version_set_with_verdict_change_is_decision_change(self) -> None:
        runs = [
            {
                "run_id": "base",
                "started_at": "2026-01-01T00:00:00Z",
                "records": [
                    {"task_id": "T1", "judge": {"verdict": "correct", "rubric_version": "1.0"}}
                ],
            },
            {
                "run_id": "revision",
                "started_at": "2026-01-02T00:00:00Z",
                "rejudged_from": "base",
                "records": [
                    {"task_id": "T1", "judge": {"verdict": "incorrect", "rubric_version": "1.0"}}
                ],
            },
        ]
        path = self._results_path(runs)

        result = compute_verdict_churn("base", path, chain_mode="full")

        self.assertEqual(len(result["transitions"]), 1)
        self.assertEqual(result["transitions"][0]["kind"], "DECISION CHANGE")
        self.assertEqual(result["transitions"][0]["from_version_set"], ["1.0"])
        self.assertEqual(result["transitions"][0]["to_version_set"], ["1.0"])
        self.assertFalse(result["available"])

    def test_same_version_runs_order_deterministically_by_started_at(self) -> None:
        runs = [
            {
                "run_id": "base",
                "started_at": "2026-01-01T00:00:00Z",
                "records": [
                    {"task_id": "T1", "judge": {"verdict": "correct", "rubric_version": "same"}}
                ],
            },
            {
                "run_id": "revision",
                "started_at": "2026-01-02T00:00:00Z",
                "rejudged_from": "base",
                "records": [
                    {"task_id": "T1", "judge": {"verdict": "correct", "rubric_version": "same"}}
                ],
            },
        ]
        path = self._results_path(runs)

        first = compute_verdict_churn("base", path)
        second = compute_verdict_churn("base", path)

        self.assertEqual(first["run_ids"], ["base", "revision"])
        self.assertEqual(second["run_ids"], ["base", "revision"])
        self.assertEqual(first["transitions"], second["transitions"])

    def test_rubric_only_and_full_chain_counts_include_repeated_movement(self) -> None:
        def record(task_id: str, verdict: str, rubric: str) -> dict[str, object]:
            return {
                "task_id": task_id,
                "judge": {"verdict": verdict, "rubric_version": rubric},
            }

        runs = [
            {
                "run_id": "base",
                "started_at": "2026-01-01T00:00:00Z",
                "records": [
                    record("A", "correct", "1.0"),
                    record("B", "correct", "1.0"),
                    record("C", "correct", "1.0"),
                    record("D", "correct", "1.0"),
                ],
            },
            {
                "run_id": "r1",
                "started_at": "2026-01-02T00:00:00Z",
                "rejudged_from": "base",
                "records": [
                    record("A", "incorrect", "1.1"),
                    record("B", "incorrect", "1.1"),
                    record("C", "correct", "1.1"),
                    record("D", "correct", "1.1"),
                ],
            },
            {
                "run_id": "r2",
                "started_at": "2026-01-03T00:00:00Z",
                "rejudged_from": "base",
                "records": [
                    record("A", "correct", "1.1"),
                    record("B", "incorrect", "1.1"),
                    record("C", "incorrect", "1.1"),
                    record("D", "correct", "1.1"),
                ],
            },
            {
                "run_id": "r3",
                "started_at": "2026-01-04T00:00:00Z",
                "rejudged_from": "base",
                "records": [
                    record("A", "incorrect", "1.2"),
                    record("B", "incorrect", "1.2"),
                    record("C", "incorrect", "1.2"),
                    record("D", "incorrect", "1.2"),
                ],
            },
        ]
        path = self._results_path(runs)

        rubric_only = compute_verdict_churn("base", path, chain_mode="rubric_only")
        full = compute_verdict_churn("base", path, chain_mode="full")

        self.assertEqual([item["kind"] for item in rubric_only["transitions"]], [
            "RUBRIC CHANGE", "RUBRIC CHANGE"
        ])
        self.assertEqual(rubric_only["run_ids"], ["base", "r1", "r2", "r3"])
        self.assertEqual(rubric_only["moved_at_least_once"], 3)
        self.assertEqual(rubric_only["moved_more_than_once"], 1)
        self.assertEqual(rubric_only["moved_task_ids"], ["A", "B", "D"])
        self.assertEqual(rubric_only["moved_more_than_once_ids"], ["A"])
        self.assertEqual(full["run_ids"], ["base", "r1", "r2", "r3"])
        self.assertEqual(full["moved_at_least_once"], 4)
        self.assertEqual(full["moved_more_than_once"], 1)
        self.assertEqual(full["rubric_churn"]["moved_at_least_once"], 3)
        self.assertEqual(full["rubric_churn"]["moved_more_than_once"], 1)
        self.assertEqual(full["rubric_churn"]["run_ids"], ["base", "r1", "r2", "r3"])
        self.assertEqual(full["decision_churn"]["moved_at_least_once"], 2)
        self.assertEqual(full["decision_churn"]["moved_more_than_once"], 0)
        self.assertEqual(full["decision_churn"]["moved_task_ids"], ["A", "C"])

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
