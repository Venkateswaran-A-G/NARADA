import csv
import unittest
from collections.abc import Mapping
from pathlib import Path
from typing import Any

HUMAN_LABELS_PATH = Path(__file__).resolve().parents[1] / "data" / "human_labels.csv"


def load_human_labels(path: Path | str = HUMAN_LABELS_PATH) -> dict[str, dict[str, str]]:
    """Read human verdicts keyed by task id; no model or network call is made."""
    labels: dict[str, dict[str, str]] = {}
    with Path(path).open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            task_id = (row.get("task_id") or "").strip()
            if task_id:
                labels[task_id] = {
                    "human_verdict": (row.get("human_verdict") or "").strip(),
                    "human_note": (row.get("human_note") or "").strip(),
                }
    return labels


def compare_human_labels(
    run: Mapping[str, Any],
    path: Path | str = HUMAN_LABELS_PATH,
) -> dict[str, Any]:
    """Compare stored verdicts with human labels and report each disagreement."""
    labels = load_human_labels(path)
    verdicts = {
        str(record.get("task_id")): (record.get("judge") or {}).get("verdict")
        for record in run.get("records", [])
        if isinstance(record, Mapping)
    }
    cases: list[dict[str, Any]] = []
    disagreements: list[dict[str, Any]] = []
    for task_id, label in labels.items():
        judge_verdict = verdicts.get(task_id)
        agrees = judge_verdict == label["human_verdict"]
        case = {
            "task_id": task_id,
            "judge_verdict": judge_verdict,
            "human_verdict": label["human_verdict"],
            "human_note": label["human_note"],
            "agrees": agrees,
        }
        cases.append(case)
        if not agrees:
            disagreements.append(case)
    return {
        "compared": len(labels),
        "agreement_count": len(labels) - len(disagreements),
        "cases": cases,
        "disagreements": disagreements,
    }


class TestHumanAgreement(unittest.TestCase):
    def _run(self, verdicts: dict[str, str]) -> dict[str, Any]:
        return {
            "records": [
                {"task_id": task_id, "judge": {"verdict": verdict}}
                for task_id, verdict in verdicts.items()
            ]
        }

    def test_finds_three_labelled_cases(self) -> None:
        run = self._run(
            {"M-003": "correct", "M-012": "incorrect", "L-008": "correct"}
        )

        result = compare_human_labels(run)

        self.assertEqual(result["compared"], 3)
        self.assertEqual(result["agreement_count"], 3)
        self.assertEqual(result["disagreements"], [])
        self.assertEqual(
            [case["task_id"] for case in result["cases"]],
            ["M-003", "M-012", "L-008"],
        )

    def test_reports_disagreement_when_verdict_differs(self) -> None:
        run = self._run(
            {"M-003": "correct", "M-012": "correct", "L-008": "incorrect"}
        )

        result = compare_human_labels(run)

        self.assertEqual(result["compared"], 3)
        self.assertEqual(result["agreement_count"], 1)
        self.assertEqual(
            [case["task_id"] for case in result["disagreements"]],
            ["M-012", "L-008"],
        )
        self.assertEqual(
            result["disagreements"][0]["human_verdict"], "incorrect"
        )
        self.assertEqual(
            result["disagreements"][1]["judge_verdict"], "incorrect"
        )


if __name__ == "__main__":
    unittest.main()
