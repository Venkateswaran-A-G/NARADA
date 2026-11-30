import csv
import re
import unittest
from collections import Counter
from pathlib import Path

from src.tools.mock_tools import MOCK_TOOLS
from src.tools.real_apis import LIVE_TOOLS

CSV_PATH = Path(__file__).resolve().parents[1] / "data" / "benchmark.csv"
RETRIEVAL_CSV_PATH = Path(__file__).resolve().parents[1] / "data" / "benchmark_retrieval.csv"
EXPECTED_HEADER = [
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
MOCK_TOOL_NAMES = [tool.name for tool in MOCK_TOOLS]
ALLOWED_TOOL_NAMES = set(MOCK_TOOL_NAMES) | {tool.name for tool in LIVE_TOOLS}


def _load_rows():
    with CSV_PATH.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        header = reader.fieldnames
        rows = list(reader)
    return header, rows


def _normalize_question(question):
    without_punctuation = re.sub(r"[^\w\s]", "", question.lower())
    return re.sub(r"\s+", " ", without_punctuation).strip()


class TestDataset(unittest.TestCase):
    def test_header_and_row_count(self):
        header, rows = _load_rows()
        self.assertEqual(header, EXPECTED_HEADER)
        self.assertEqual(len(rows), 150)

    def test_task_ids_unique_and_prefixed(self):
        _header, rows = _load_rows()
        task_ids = [row["task_id"] for row in rows]
        self.assertEqual(len(task_ids), len(set(task_ids)))
        self.assertEqual(sum(task_id.startswith("M-") for task_id in task_ids), 100)
        self.assertEqual(sum(task_id.startswith("L-") for task_id in task_ids), 50)

    def test_each_mock_tool_appears_four_times(self):
        _header, rows = _load_rows()
        counts = Counter(row["tool_required"] for row in rows)
        for name in MOCK_TOOL_NAMES:
            with self.subTest(tool=name):
                self.assertEqual(counts[name], 4)

    def test_tool_required_values_are_allowed(self):
        _header, rows = _load_rows()
        for row in rows:
            with self.subTest(task_id=row["task_id"]):
                self.assertIn(row["tool_required"], ALLOWED_TOOL_NAMES)

    def test_required_text_fields_are_non_empty(self):
        _header, rows = _load_rows()
        for row in rows:
            for field in ("question", "expected", "category", "difficulty"):
                with self.subTest(task_id=row["task_id"], field=field):
                    self.assertTrue(row[field].strip())

    def test_questions_unique_after_normalization(self):
        _header, rows = _load_rows()
        normalized = [_normalize_question(row["question"]) for row in rows]
        self.assertEqual(len(normalized), len(set(normalized)))

    def test_live_and_mock_tool_mapping(self):
        _header, rows = _load_rows()
        for row in rows:
            with self.subTest(task_id=row["task_id"]):
                if row["task_id"].startswith("L-"):
                    self.assertEqual(row["tool_required"], "get_current_weather")
                else:
                    self.assertIn(row["tool_required"], MOCK_TOOL_NAMES)
                    self.assertNotEqual(row["tool_required"], "get_current_weather")

    def test_retrieval_dataset_has_at_least_ten_rows_and_sequential_ids(self):
        with RETRIEVAL_CSV_PATH.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            header = reader.fieldnames
            rows = list(reader)

        self.assertEqual(header, EXPECTED_HEADER)
        self.assertGreaterEqual(len(rows), 10)
        self.assertEqual(
            [row["task_id"] for row in rows],
            [f"R-{index:03d}" for index in range(1, len(rows) + 1)],
        )
        categories = Counter(row["category"] for row in rows)
        for category, minimum in (
            ("happy_path", 4),
            ("boundary_case", 3),
            ("unknown_input", 2),
            ("combined_facts", 1),
        ):
            self.assertGreaterEqual(categories[category], minimum)
        difficulties = Counter(row["difficulty"] for row in rows)
        for difficulty, minimum in (("easy", 4), ("medium", 4), ("hard", 2)):
            self.assertGreaterEqual(difficulties[difficulty], minimum)
        self.assertEqual(
            {row["use_retrieval"] for row in rows},
            {"yes"},
        )
        self.assertEqual(
            {row["tool_required"] for row in rows},
            {"none"},
        )
        self.assertTrue(
            all(row["category"] == "unknown_input" for row in rows[10:]),
            "rows after R-010 must be off-corpus unknown_input probes",
        )


if __name__ == "__main__":
    unittest.main()
