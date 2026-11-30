import csv
import tempfile
import unittest
from collections.abc import Mapping
from pathlib import Path
from typing import Any

HUMAN_LABELS_PATH = Path(__file__).resolve().parents[1] / "data" / "human_labels.csv"
DECIDED_VERDICTS = frozenset({"correct", "incorrect"})
UNCERTAIN_VERDICT = "uncertain"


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
    """Compare stored verdicts with decided human labels; report uncertain rows apart."""
    labels = load_human_labels(path)
    verdicts = {
        str(record.get("task_id")): (record.get("judge") or {}).get("verdict")
        for record in run.get("records", [])
        if isinstance(record, Mapping)
    }
    decided_cases: list[dict[str, Any]] = []
    uncertain_cases: list[dict[str, Any]] = []
    disagreements: list[dict[str, Any]] = []
    for task_id, label in labels.items():
        judge_verdict = verdicts.get(task_id)
        human_verdict = label["human_verdict"]
        case = {
            "task_id": task_id,
            "judge_verdict": judge_verdict,
            "human_verdict": human_verdict,
            "human_note": label["human_note"],
        }
        if human_verdict == UNCERTAIN_VERDICT:
            case["status"] = "uncertain"
            case["agrees"] = None
            uncertain_cases.append(case)
            continue
        case["status"] = "decided"
        agrees = judge_verdict == human_verdict
        case["agrees"] = agrees
        decided_cases.append(case)
        if not agrees:
            disagreements.append(case)
    return {
        "labelled": len(labels),
        "compared": len(decided_cases),
        "decided_count": len(decided_cases),
        "uncertain_count": len(uncertain_cases),
        "agreement_count": len(decided_cases) - len(disagreements),
        "cases": decided_cases,
        "uncertain_cases": uncertain_cases,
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

    def _label_file(self, rows: str) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "labels.csv"
        path.write_text(rows, encoding="utf-8")
        return path

    def test_finds_three_labelled_cases(self) -> None:
        path = self._label_file(
            "task_id,human_verdict,human_note\n"
            "M-003,correct,decided case\n"
            "M-012,incorrect,decided case\n"
            "L-008,correct,decided case\n"
        )
        run = self._run(
            {"M-003": "correct", "M-012": "incorrect", "L-008": "correct"}
        )

        result = compare_human_labels(run, path)

        self.assertEqual(result["compared"], 3)
        self.assertEqual(result["agreement_count"], 3)
        self.assertEqual(result["disagreements"], [])
        self.assertEqual(
            [case["task_id"] for case in result["cases"]],
            ["M-003", "M-012", "L-008"],
        )

    def test_reports_disagreement_when_verdict_differs(self) -> None:
        path = self._label_file(
            "task_id,human_verdict,human_note\n"
            "M-003,correct,decided case\n"
            "M-012,incorrect,decided case\n"
            "L-008,correct,decided case\n"
        )
        run = self._run(
            {"M-003": "correct", "M-012": "correct", "L-008": "incorrect"}
        )

        result = compare_human_labels(run, path)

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

    def test_uncertain_rows_are_separate_and_never_count_as_agreement(self) -> None:
        path = self._label_file(
            "task_id,human_verdict,human_note\n"
            "M-003,correct,decided case\n"
            "M-055,uncertain,uncertain case\n"
        )
        run = self._run({"M-003": "correct", "M-055": "correct"})

        result = compare_human_labels(run, path)

        self.assertEqual(result["labelled"], 2)
        self.assertEqual(result["compared"], 1)
        self.assertEqual(result["agreement_count"], 1)
        self.assertEqual(result["uncertain_count"], 1)
        self.assertEqual(
            [case["task_id"] for case in result["uncertain_cases"]], ["M-055"]
        )
        self.assertEqual(result["uncertain_cases"][0]["agrees"], None)
        self.assertEqual([case["task_id"] for case in result["cases"]], ["M-003"])
        self.assertEqual(result["disagreements"], [])


if __name__ == "__main__":
    unittest.main()
