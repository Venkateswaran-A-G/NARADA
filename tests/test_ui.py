import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.ui import app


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


if __name__ == "__main__":
    unittest.main()
