import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.ui import app, charts, components, theme


class TestUi(unittest.TestCase):
    def test_events_table_rows_returns_five_fields_and_empty_list(self) -> None:
        events = [
            {
                "tool": "mock_order_status",
                "arguments": {"order_id": "ORD-101"},
                "observation": "shipped",
                "round": 1,
                "error": None,
            },
            {
                "tool": "mock_refund_status",
                "arguments": {"refund_id": "RF-999"},
                "observation": None,
                "round": 2,
                "error": "error: tool call failed",
            },
        ]
        rows = app.events_table_rows({"tool_events": events})
        expected_fields = {"tool", "arguments", "observation", "round", "error"}

        self.assertEqual(len(rows), 2)
        for row in rows:
            self.assertEqual(set(row.keys()), expected_fields)
        self.assertEqual(rows[0]["tool"], "mock_order_status")
        self.assertEqual(rows[0]["arguments"], '{"order_id": "ORD-101"}')
        self.assertEqual(rows[0]["observation"], "shipped")
        self.assertEqual(rows[0]["round"], 1)
        self.assertEqual(rows[0]["error"], "")
        self.assertEqual(rows[1]["observation"], "")
        self.assertEqual(rows[1]["error"], "error: tool call failed")
        self.assertEqual(app.events_table_rows({"tool_events": []}), [])
        self.assertEqual(app.events_table_rows({}), [])

    def test_retrieval_caption_states_non_use_and_includes_score_and_floor(self) -> None:
        self.assertEqual(
            app.retrieval_caption({"retrieval_score": None, "retrieval_floor": None}),
            "retrieval not used",
        )
        self.assertEqual(
            app.retrieval_caption(
                {
                    "use_retrieval": False,
                    "retrieval_score": 0.9,
                    "retrieval_floor": 0.3,
                }
            ),
            "retrieval not used",
        )

        caption = app.retrieval_caption(
            {"retrieval_score": 0.6503890313265077, "retrieval_floor": 0.3}
        )
        self.assertIn("Retrieval score", caption)
        self.assertIn("0.6504", caption)
        self.assertIn("0.30", caption)

    def test_verdict_caption_handles_missing_and_not_judged(self) -> None:
        self.assertEqual(app.verdict_caption({}), "not judged")
        self.assertEqual(app.verdict_caption({"judge": None}), "not judged")
        self.assertEqual(
            app.verdict_caption({"judge": {"verdict": "not_judged", "score": None}}),
            "not judged",
        )

        caption = app.verdict_caption(
            {
                "judge": {
                    "verdict": "correct",
                    "score": 1.0,
                    "criteria_failed": [],
                    "reason": "The answer states the required fact.",
                }
            }
        )
        self.assertIn("correct", caption)
        self.assertIn("1.0", caption)
        self.assertIn("[]", caption)
        self.assertIn("The answer states the required fact.", caption)

    def test_load_runs_returns_empty_for_missing_and_malformed_json(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            missing_path = Path(directory) / "missing.json"
            with patch.object(app, "RESULTS_PATH", missing_path):
                self.assertEqual(app.load_runs(), [])

            malformed_path = Path(directory) / "malformed.json"
            malformed_path.write_text("{not json", encoding="utf-8")
            with patch.object(app, "RESULTS_PATH", malformed_path):
                self.assertEqual(app.load_runs(), [])

    def test_list_installed_models_falls_back_when_ollama_raises(self) -> None:
        with patch.object(
            app, "_run_ollama_list", side_effect=RuntimeError("ollama unavailable")
        ):
            self.assertEqual(app.list_installed_models(), [app.DEFAULT_MODEL])

        with patch.object(
            app,
            "_run_ollama_list",
            return_value="NAME ID SIZE MODIFIED\nllama3.2:latest abc 1.2GB now\n",
        ):
            self.assertEqual(app.list_installed_models(), ["llama3.2:latest"])

    def test_kpi_values_use_judged_denominator_and_dashes_for_zero_denominators(self) -> None:
        run = {
            "records": [
                {
                    "task_id": "T1",
                    "status": "completed",
                    "duration_seconds": 2.0,
                    "judge": {"verdict": "correct"},
                },
                {
                    "task_id": "T2",
                    "status": "completed",
                    "duration_seconds": 4.0,
                    "judge": {"verdict": "not_judged"},
                },
                {
                    "task_id": "T3",
                    "status": "failed",
                    "duration_seconds": 6.0,
                    "tool_events": [{"tool": "mock_order_status", "round": 1}],
                },
            ]
        }
        tiles = {tile["label"]: tile["value"] for tile in components.kpi_values(run)}
        self.assertEqual(len(tiles), 6)
        self.assertEqual(tiles["Total tasks"], "3")
        self.assertEqual(tiles["Completed"], "2")
        self.assertEqual(tiles["Failed"], "1")
        self.assertEqual(tiles["Correct rate"], "100.0%")
        self.assertEqual(tiles["Median duration"], "4.00s")
        self.assertEqual(tiles["Tool-event share"], "33.3%")

        empty_tiles = {
            tile["label"]: tile["value"] for tile in components.kpi_values({"records": []})
        }
        for label in ("Correct rate", "Median duration", "Tool-event share"):
            self.assertEqual(empty_tiles[label], "—")
        for label in ("Total tasks", "Completed", "Failed"):
            self.assertEqual(empty_tiles[label], "0")

    def test_chart_builders_have_titles_subtitles_and_honest_empty_states(self) -> None:
        meta = theme.CHART_META["verdict_distribution"]
        self.assertIn("Verdict distribution", meta["title"])
        self.assertTrue(meta["subtitle"])

        empty_figure = charts.verdict_distribution_chart([])
        self.assertEqual(len(empty_figure.data), 0)
        self.assertIn("No tasks in this run.", str(empty_figure.layout.annotations[0].text))
        self.assertIsNone(empty_figure.layout.title.text)
        self.assertFalse(empty_figure.layout.xaxis.visible)
        self.assertFalse(empty_figure.layout.yaxis.visible)

        figure = charts.verdict_distribution_chart(
            [
                {"judge": {"verdict": "correct"}},
                {"judge": {"verdict": "not_judged"}},
            ]
        )
        self.assertEqual(len(figure.data), 1)
        self.assertEqual(list(figure.data[0].x), [1, 0, 0, 1])
        self.assertEqual(list(figure.data[0].y), list(components.VERDICT_KEYS))

    def test_trace_nodes_only_show_steps_recorded_by_the_graph(self) -> None:
        state = {
            "question": "What is the status of ORD-101?",
            "answer": "Shipped.",
            "tool_events": [
                {
                    "tool": "mock_order_status",
                    "arguments": {"order_id": "ORD-101"},
                    "observation": "shipped",
                    "round": 1,
                    "error": None,
                }
            ],
        }
        labels = [node["label"] for node in components.trace_nodes(state)]
        self.assertEqual(
            labels,
            ["Question", "Model call", "Tool call · round 1", "Observation", "Final answer"],
        )

        minimal = {"retrieval_score": 0.7, "tool_error": "retrieval failed"}
        minimal_labels = [node["label"] for node in components.trace_nodes(minimal)]
        self.assertEqual(minimal_labels, ["Retrieval", "Tool error"])
        self.assertNotIn("Final answer", minimal_labels)
        self.assertEqual(components.trace_nodes({}), [])

    def test_upload_validation_accepts_supported_formats_but_never_claims_registration(self) -> None:
        gguf = components.validate_upload("candidate.gguf", 2048)
        safetensors = components.validate_upload("candidate.safetensors", 1024)
        binary = components.validate_upload("candidate.bin", 1024)

        self.assertTrue(gguf["accepted"])
        self.assertEqual(gguf["detected_format"], "GGUF")
        self.assertTrue(safetensors["accepted"])
        self.assertEqual(safetensors["detected_format"], "Safetensors")
        self.assertFalse(binary["accepted"])
        self.assertEqual(binary["detected_format"], "unknown")
        self.assertIn(".safetensors", binary["message"])

        for result in (gguf, safetensors, binary):
            stages = result["stages"]
            self.assertEqual(
                [stage["name"] for stage in stages],
                ["Received", "Format checked", "Validated", "Registered"],
            )
            self.assertEqual(stages[-1]["state"], "notimplemented")
            self.assertIn("not implemented", stages[-1]["detail"])
            combined = (result["message"] + " " + " ".join(stage["detail"] for stage in stages)).lower()
            self.assertNotIn("ready to run", combined)

    def test_compare_runs_excludes_not_judged_and_limits_claims_to_shared_tasks(self) -> None:
        run_a = {
            "run_id": "run-a",
            "model_name": "model-a",
            "records": [
                {
                    "task_id": "T1",
                    "status": "completed",
                    "judge": {"verdict": "correct"},
                },
                {
                    "task_id": "T2",
                    "status": "completed",
                    "judge": {"verdict": "correct"},
                },
                {
                    "task_id": "T3",
                    "status": "completed",
                    "tool_events": [{"tool": "mock_order_status", "round": 1}],
                    "judge": {"verdict": "not_judged"},
                },
            ],
        }
        run_b = {
            "run_id": "run-b",
            "model_name": "model-b",
            "records": [
                {
                    "task_id": "T1",
                    "status": "completed",
                    "judge": {"verdict": "incorrect"},
                },
                {
                    "task_id": "T2",
                    "status": "completed",
                    "judge": {"verdict": "not_judged"},
                },
                {
                    "task_id": "T3",
                    "status": "completed",
                    "retrieval_score": 0.8,
                    "judge": {"verdict": "not_judged"},
                },
            ],
        }
        comparison = components.compare_runs(run_a, run_b, "Run A (run-a)", "Run B (run-b)")
        self.assertEqual(comparison["judged_counts"], {"a": 2, "b": 1})
        self.assertEqual(comparison["common_judged"], ["T1"])
        self.assertEqual(comparison["common_completed"], ["T1", "T2", "T3"])
        self.assertEqual(comparison["rates"]["a"]["correct_rate"], 1.0)
        self.assertEqual(comparison["rates"]["b"]["correct_rate"], 0.0)
        self.assertLessEqual(len(comparison["conclusion"].split(". ")), 4)
        self.assertIn("judged 2 tasks", comparison["conclusion"])
        self.assertIn("judged 1", comparison["conclusion"])
        self.assertIn("higher correct rate", comparison["conclusion"])
        self.assertIn("tasks completed in both runs", comparison["conclusion"])
        self.assertIn("excludes tasks not judged", comparison["conclusion"])
        self.assertIn("Model model-a", comparison["conclusion"])
        self.assertIn("model model-b", comparison["conclusion"])
        self.assertIn("limited to the 1 tasks judged in both runs", comparison["conclusion"])

    def test_hosted_result_message_uses_backend_fields_and_no_key(self) -> None:
        ok_message = components.hosted_result_message(
            {"ok": True, "text": "pong"}
        )
        self.assertEqual(ok_message, "Connected; first-choice reply: pong")

        failure_message = components.hosted_result_message(
            {
                "ok": False,
                "error_type": "auth_error",
                "error_message": "Hosted authentication failed (HTTP 401).",
            }
        )
        self.assertIn("auth_error", failure_message)
        self.assertIn("HTTP 401", failure_message)
        self.assertNotIn("SECRET-KEY-DO-NOT-ECHO", failure_message)

    def test_import_stage_views_preserve_backend_statuses_and_messages(self) -> None:
        stages = [
            {
                "name": "Received",
                "status": "ok",
                "message": "Received candidate.gguf (8 bytes).",
            },
            {
                "name": "Validated",
                "status": "not_supported",
                "message": (
                    "Safetensors files require conversion to GGUF; "
                    "conversion is not supported in this version."
                ),
            },
            {
                "name": "Registered",
                "status": "failed",
                "message": "Ollama create failed (CalledProcessError).",
            },
        ]
        views = components.import_stage_views(stages)
        self.assertEqual(
            [view["state"] for view in views],
            ["ok", "not_supported", "failed"],
        )
        self.assertEqual(
            [view["name"] for view in views],
            ["Received", "Validated", "Registered"],
        )
        self.assertEqual(views[1]["detail"], stages[1]["message"])
        self.assertIn("not supported in this version", views[1]["detail"])
        self.assertEqual(views[2]["detail"], stages[2]["message"])

    def test_default_run_index_prefers_newest_full_run_and_falls_back_to_newest(self) -> None:
        def run(run_id: str, task_count: int) -> dict[str, object]:
            return {
                "run_id": run_id,
                "model_name": "model-a",
                "records": [
                    {"task_id": f"T{index}"} for index in range(task_count)
                ],
            }

        runs = [
            run("2026-11-30T10:00:00Z", 2),
            run("2026-11-30T09:00:00Z", 30),
            run("2026-11-30T08:00:00Z", 25),
        ]
        ordered = components.newest_first_runs(runs)
        index = components.default_run_index(runs)
        self.assertEqual(ordered[0]["run_id"], "2026-11-30T10:00:00Z")
        self.assertEqual(index, 1)
        self.assertEqual(ordered[index]["run_id"], "2026-11-30T09:00:00Z")

        small_runs = [
            run("2026-11-30T10:00:00Z", 2),
            run("2026-11-30T09:00:00Z", 10),
        ]
        small_ordered = components.newest_first_runs(small_runs)
        fallback_index = components.default_run_index(small_runs)
        self.assertEqual(fallback_index, 0)
        self.assertEqual(small_ordered[fallback_index]["run_id"], "2026-11-30T10:00:00Z")

    def test_verdict_category_counts_keeps_all_four_categories_with_zeros(self) -> None:
        counts = components.verdict_category_counts(
            [
                {"judge": {"verdict": "correct"}},
                {"judge": {"verdict": "not_judged"}},
            ]
        )
        self.assertEqual(list(counts), list(components.VERDICT_KEYS))
        self.assertEqual(
            counts,
            {"correct": 1, "incorrect": 0, "inconclusive": 0, "not_judged": 1},
        )

    def test_failure_buckets_ignore_records_without_error_type_and_total_zero_for_clean_run(self) -> None:
        clean_records = [
            {"task_id": "T1", "status": "completed", "error_type": None},
            {"task_id": "T2", "status": "completed", "error_type": ""},
            {"task_id": "T3", "status": "completed"},
        ]

        self.assertEqual(
            components.failure_category_counts(clean_records),
            {key: 0 for key in components.FAILURE_KEYS},
        )
        self.assertEqual(components.failure_bucket_total(clean_records), 0)
        figure = charts.failure_breakdown_chart(clean_records)
        self.assertEqual(len(figure.data), 0)
        self.assertIn(
            "No failed tasks in this run.",
            str(figure.layout.annotations[0].text),
        )

    def test_comparison_radar_uses_four_unique_axes_when_ungrounded_tasks_exist(self) -> None:
        records_a = [
            {
                "task_id": "T1",
                "status": "completed",
                "tool_events": [{"tool": "mock_order_status", "round": 1}],
                "judge": {"verdict": "correct", "score": 1.0},
            },
            {
                "task_id": "T2",
                "status": "completed",
                "tool_events": [],
                "judge": {"verdict": "incorrect", "score": 0.0},
            },
        ]
        records_b = [
            {
                "task_id": "T1",
                "status": "completed",
                "tool_events": [{"tool": "mock_order_status", "round": 1}],
                "judge": {"verdict": "incorrect", "score": 0.0},
            },
            {
                "task_id": "T2",
                "status": "completed",
                "tool_events": [],
                "judge": {"verdict": "correct", "score": 1.0},
            },
        ]

        figure = charts.comparison_radar_chart(records_a, records_b)
        self.assertEqual(len(figure.data), 2)
        for trace in figure.data:
            self.assertEqual(len(trace.theta), 4)
            self.assertEqual(len(set(trace.theta)), 4)
            self.assertEqual(len(trace.r), 4)
        sections = components.comparison_radar_data(records_a, records_b)
        self.assertEqual([axis["label"] for axis in sections["axes"]], [
            "Correct rate",
            "Tool-event share",
            "Correct rate on grounded tasks",
            "Correct rate on ungrounded tasks",
        ])
        self.assertEqual(sections["notes"], [])


if __name__ == "__main__":
    unittest.main()
