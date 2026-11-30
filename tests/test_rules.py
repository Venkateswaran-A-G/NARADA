import unittest

from src.evaluator.rules import RULE_NO_ANSWER_PRODUCED, RULE_NOT_FOUND_REPORTED, decide


class TestRules(unittest.TestCase):
    def test_not_found_record_is_decided_correct_by_rule(self) -> None:
        record = {
            "task_id": "R-001",
            "status": "completed",
            "answer": "I couldn't find any information for SKU-999.",
            "tool_events": [
                {"observation": "not found: sku SKU-999", "error": None},
            ],
        }

        decision = decide(record)

        self.assertIsNotNone(decision)
        self.assertEqual(decision["verdict"], "correct")
        self.assertEqual(decision["rule"], RULE_NOT_FOUND_REPORTED)
        self.assertIn("not found", decision["reason"].lower())

    def test_error_string_record_is_decided_incorrect_by_rule(self) -> None:
        record = {
            "task_id": "R-002",
            "status": "completed",
            "answer": "error: tool unavailable",
            "tool_events": [],
        }

        decision = decide(record)

        self.assertIsNotNone(decision)
        self.assertEqual(decision["verdict"], "incorrect")
        self.assertEqual(decision["rule"], RULE_NO_ANSWER_PRODUCED)
        self.assertIn("no_answer_produced", decision["reason"])

    def test_ordinary_record_returns_none(self) -> None:
        record = {
            "task_id": "R-003",
            "status": "completed",
            "answer": "The capital of France is Paris.",
            "tool_events": [],
        }

        decision = decide(record)

        self.assertIsNone(decision)


if __name__ == "__main__":
    unittest.main()
