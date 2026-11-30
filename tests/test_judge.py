import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from src.evaluator import judge
from src.evaluator.judge import RUBRIC_VERSION, VERDICT_KEYS, judge_task


def _judge_response(
    verdict="correct",
    score=0.92,
    reason="The answer matches the expected answer.",
    criteria_failed=None,
):
    return json.dumps(
        {
            "task_id": "T-TEST",
            "verdict": verdict,
            "score": score,
            "reason": reason,
            "criteria_failed": [] if criteria_failed is None else criteria_failed,
            "judge_model": "llama3.2:latest",
            "rubric_version": RUBRIC_VERSION,
        }
    )


def _record(**overrides):
    record = {
        "task_id": "T-TEST",
        "question": "What is the capital of France?",
        "expected": "Paris",
        "answer": "The capital of France is Paris.",
        "status": "completed",
        "retrieved_text": None,
        "error_type": None,
        "error_message": None,
    }
    record.update(overrides)
    return record


class TestJudge(unittest.TestCase):
    def test_valid_correct_json_yields_correct_with_parsed_score(self) -> None:
        fake_model = Mock()
        fake_model.invoke.return_value = SimpleNamespace(content=_judge_response())

        with patch.object(judge, "create_judge_model", return_value=fake_model) as factory:
            result = judge_task(_record())

        factory.assert_called_once_with("llama3.2:latest")
        self.assertEqual(RUBRIC_VERSION, "1.3.0")
        self.assertTrue(set(VERDICT_KEYS).issubset(result))
        self.assertEqual(len(result), len(VERDICT_KEYS) + 2)
        self.assertEqual(result["decided_by"], "judge")
        self.assertIsNone(result["decided_by_rule"])
        self.assertEqual(result["task_id"], "T-TEST")
        self.assertEqual(result["verdict"], "correct")
        self.assertEqual(result["score"], 0.92)
        self.assertEqual(result["criteria_failed"], [])
        self.assertEqual(result["judge_model"], "llama3.2:latest")
        self.assertEqual(result["rubric_version"], RUBRIC_VERSION)

    def test_valid_wrong_answer_yields_incorrect_with_criteria_failed(self) -> None:
        fake_model = Mock()
        fake_model.invoke.return_value = SimpleNamespace(
            content=_judge_response(
                verdict="incorrect",
                score=0.1,
                reason="The answer names the wrong city.",
                criteria_failed=["answers_the_question_asked", "no_invention"],
            )
        )

        with patch.object(judge, "create_judge_model", return_value=fake_model):
            result = judge_task(_record(answer="The capital of France is Lyon."))

        self.assertEqual(result["verdict"], "incorrect")
        self.assertEqual(result["score"], 0.1)
        self.assertTrue(len(result["criteria_failed"]) > 0)
        self.assertIn("answers_the_question_asked", result["criteria_failed"])

    def test_malformed_json_yields_inconclusive_null_score_and_parse_error(self) -> None:
        fake_model = Mock()
        fake_model.invoke.return_value = SimpleNamespace(content="{this is not json")

        with patch.object(judge, "create_judge_model", return_value=fake_model):
            result = judge_task(_record())

        self.assertEqual(result["verdict"], "inconclusive")
        self.assertIsNone(result["score"])
        self.assertIn("parse", result["reason"].lower())
        self.assertEqual(result["criteria_failed"], [])
        self.assertEqual(result["rubric_version"], RUBRIC_VERSION)

    def test_verdict_outside_allowed_values_yields_inconclusive(self) -> None:
        fake_model = Mock()
        fake_model.invoke.return_value = SimpleNamespace(
            content=_judge_response(verdict="maybe", score=None)
        )

        with patch.object(judge, "create_judge_model", return_value=fake_model):
            result = judge_task(_record())

        self.assertEqual(result["verdict"], "inconclusive")
        self.assertIsNone(result["score"])
        self.assertIn("verdict must be one of", result["reason"])

    def test_failed_task_yields_not_judged_and_model_is_never_called(self) -> None:
        record = _record(
            status="failed",
            answer=None,
            error_type="FileNotFoundError",
            error_message="cannot find data/docs/missing.txt",
        )

        with patch.object(judge, "create_judge_model") as factory:
            result = judge_task(record)

        factory.assert_not_called()
        self.assertEqual(result["verdict"], "not_judged")
        self.assertIsNone(result["score"])
        self.assertIn("FileNotFoundError", result["reason"])
        self.assertIn("data/docs/missing.txt", result["reason"])
        self.assertEqual(result["rubric_version"], RUBRIC_VERSION)

    def test_prompt_contains_question_expected_answer_and_retrieved_text(self) -> None:
        retrieved_text = "Qdrant stores vectors and finds similar information."
        record = _record(retrieved_text=retrieved_text)
        seen_prompts = []

        def call_through(prompt):
            seen_prompts.append(prompt)
            return SimpleNamespace(content=_judge_response())

        fake_model = Mock()
        fake_model.invoke.side_effect = call_through

        with patch.object(judge, "create_judge_model", return_value=fake_model):
            result = judge_task(record)

        self.assertEqual(result["verdict"], "correct")
        self.assertEqual(len(seen_prompts), 1)
        prompt = seen_prompts[0]
        for expected_part in (
            record["question"],
            record["expected"],
            record["answer"],
            retrieved_text,
        ):
            self.assertIn(expected_part, prompt)
        for criterion in judge.RUBRIC_CRITERIA:
            self.assertIn(criterion, prompt)
        for rule in judge.RUBRIC_GUIDANCE:
            self.assertIn(rule, prompt)

    def test_prompt_contains_tool_event_observations(self) -> None:
        record = _record(
            tool_events=[
                {
                    "tool": "mock_order_status",
                    "arguments": {"order_id": "ORD-999"},
                    "observation": "not found: order ORD-999",
                    "round": 1,
                    "error": None,
                },
                {
                    "tool": "mock_refund_status",
                    "arguments": {"refund_id": "RF-999"},
                    "observation": "not found: refund RF-999",
                    "round": 2,
                    "error": None,
                },
            ]
        )
        seen_prompts = []

        def call_through(prompt):
            seen_prompts.append(prompt)
            return SimpleNamespace(content=_judge_response())

        fake_model = Mock()
        fake_model.invoke.side_effect = call_through

        with patch.object(judge, "create_judge_model", return_value=fake_model):
            result = judge_task(record)

        self.assertEqual(result["verdict"], "correct")
        self.assertEqual(RUBRIC_VERSION, "1.3.0")
        self.assertEqual(len(seen_prompts), 1)
        prompt = seen_prompts[0]
        for expected_part in (
            "Tool events:",
            "mock_order_status",
            '{"order_id": "ORD-999"}',
            "not found: order ORD-999",
            "mock_refund_status",
            '{"refund_id": "RF-999"}',
            "not found: refund RF-999",
        ):
            self.assertIn(expected_part, prompt)


if __name__ == "__main__":
    unittest.main()
