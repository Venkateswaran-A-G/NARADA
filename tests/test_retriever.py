import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.agent import nodes
from src.retrieval.retriever import (
    RELEVANCE_SCORE_THRESHOLD,
    retrieve_text,
    retrieve_text_with_score,
)


class TestRetriever(unittest.TestCase):

    def test_search_sample_question(self):
        """Test searching for the known fact in the sample document."""
        question = "Which tool stores vectors and finds similar information?"
        result = retrieve_text(question, score_threshold=0.0)
        self.assertEqual(result, "Qdrant stores vectors and finds similar information.")

    def test_blank_document_handling(self):
        """Test passing a temporary document with only whitespace lines."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_file = Path(temp_dir) / "blank.txt"
            temp_file.write_text("   \n\t\n   ")

            result = retrieve_text("Some question", document_path=temp_file, score_threshold=0.0)
            self.assertEqual(result, "")

    def test_cache_invalidates_when_file_is_rewritten(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            doc_path = Path(tmp_dir) / "sample.txt"
            doc_path.write_text("Initial unique text alpha.", encoding="utf-8")

            first_result = retrieve_text("What does the document say?", document_path=doc_path, score_threshold=0.0)
            self.assertEqual(first_result, "Initial unique text alpha.")

            doc_path.write_text("Updated replacement text beta.", encoding="utf-8")

            second_result = retrieve_text("What does the document say?", document_path=doc_path, score_threshold=0.0)
            self.assertEqual(second_result, "Updated replacement text beta.")

    def test_floor_zero_returns_matching_text(self):
        question = "Which tool stores vectors and finds similar information?"
        result = retrieve_text(question, score_threshold=0.0)
        self.assertEqual(result, "Qdrant stores vectors and finds similar information.")

    def test_floor_one_rejects_matching_text(self):
        question = "Which tool stores vectors and finds similar information?"
        result = retrieve_text(question, score_threshold=1.0)
        self.assertEqual(result, "")

    def test_score_returned_between_zero_and_one(self):
        question = "Which tool stores vectors and finds similar information?"
        text, score = retrieve_text_with_score(question, score_threshold=0.0)
        self.assertEqual(text, "Qdrant stores vectors and finds similar information.")
        self.assertIsNotNone(score)
        self.assertIsInstance(score, float)
        self.assertGreaterEqual(score, 0.0)
        self.assertLessEqual(score, 1.0)

    def test_below_floor_in_agent_raises_retrieval_failure_without_invoking_model(self):
        question = "Which tool stores vectors and finds similar information?"
        mock_model = unittest.mock.MagicMock()

        with unittest.mock.patch.object(nodes, "retrieve_text_with_score", return_value=("", None)) as mock_retrieve, \
             unittest.mock.patch.object(nodes, "create_candidate_model", return_value=mock_model):
            with self.assertRaises(ValueError) as ctx:
                nodes.ask_llm({"question": question, "use_retrieval": True})

            self.assertIn("No text was retrieved", str(ctx.exception))
            self.assertEqual(mock_model.invoke.call_count, 0)
            self.assertEqual(mock_retrieve.call_count, 1)

    def test_below_floor_off_corpus_tasks_have_no_retrieved_text(self):
        retrieval_csv = Path(__file__).resolve().parents[1] / "data" / "benchmark_retrieval.csv"
        with retrieval_csv.open("r", encoding="utf-8", newline="") as handle:
            rows = {row["task_id"]: row for row in csv.DictReader(handle)}

        for task_id in ("R-011", "R-012"):
            question = rows[task_id]["question"]
            text, score = retrieve_text_with_score(question)
            with self.subTest(task_id=task_id):
                self.assertIsNotNone(score)
                self.assertLess(score, RELEVANCE_SCORE_THRESHOLD)
                self.assertEqual(text, "")


if __name__ == "__main__":
    unittest.main()