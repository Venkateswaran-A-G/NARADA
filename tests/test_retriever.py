import csv
import importlib
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from src.agent import nodes
from src.evaluator import benchmark_runner
from src.retrieval import retriever
from src.retrieval.retriever import (
    RELEVANCE_SCORE_THRESHOLD,
    retrieve_text,
    retrieve_text_with_score,
)


class TestRetriever(unittest.TestCase):

    def test_one_embedding_constructor_for_two_mtimes(self):
        class FakeVector:
            def tolist(self):
                return [0.1, 0.2]

        class FakeEncoder:
            def encode(self, values):
                return [FakeVector() for _ in values] if isinstance(values, list) else FakeVector()

            def get_embedding_dimension(self):
                return 2

        class FakeClient:
            def create_collection(self, **kwargs):
                return None

            def upsert(self, **kwargs):
                return None

            def query_points(self, **kwargs):
                return SimpleNamespace(points=[])

            def close(self):
                return None

        previous_encoder = retriever.embedding_model
        previous_constructor = retriever.SentenceTransformer
        for cache_key in list(retriever._index_cache):
            retriever._close_index(cache_key)

        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                doc_path = Path(temp_dir) / "mtime.txt"
                with patch(
                    "sentence_transformers.SentenceTransformer",
                    return_value=FakeEncoder(),
                ) as model_constructor:
                    importlib.reload(retriever)
                    with patch.object(
                        retriever,
                        "QdrantClient",
                        side_effect=lambda *args, **kwargs: FakeClient(),
                    ):
                        for content, mtime_ns in (
                            ("first indexed text", 1_700_000_000_000_000_001),
                            ("second indexed text", 1_700_000_000_000_000_002),
                        ):
                            doc_path.write_text(content, encoding="utf-8")
                            os.utime(doc_path, ns=(mtime_ns, mtime_ns))
                            retriever.retrieve_text_with_score(
                                "query", document_path=doc_path, score_threshold=0.0
                            )
                    constructor_count = model_constructor.call_count
                    print(f"MEASURED_EMBEDDING_CONSTRUCTORS {constructor_count}")
                    self.assertEqual(constructor_count, 1)
        finally:
            for cache_key in list(retriever._index_cache):
                retriever._close_index(cache_key)
            retriever.embedding_model = previous_encoder
            retriever.SentenceTransformer = previous_constructor

    def test_three_mtimes_keep_index_cache_at_two_instances(self):
        class FakeVector:
            def tolist(self):
                return [0.1, 0.2]

        class FakeEncoder:
            def encode(self, values):
                return [FakeVector() for _ in values] if isinstance(values, list) else FakeVector()

            def get_embedding_dimension(self):
                return 2

        class FakeClient:
            def create_collection(self, **kwargs):
                return None

            def upsert(self, **kwargs):
                return None

            def query_points(self, **kwargs):
                return SimpleNamespace(points=[])

            def close(self):
                return None

        tracked_paths = []
        peak_instances = 0
        for cache_key in list(retriever._index_cache):
            retriever._close_index(cache_key)

        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                with patch.object(retriever, "embedding_model", FakeEncoder()), patch.object(
                    retriever,
                    "QdrantClient",
                    side_effect=lambda *args, **kwargs: FakeClient(),
                ):
                    for index in range(3):
                        doc_path = Path(temp_dir) / f"doc-{index}.txt"
                        doc_path.write_text(f"indexed text {index}", encoding="utf-8")
                        os.utime(doc_path, ns=(1_700_000_000_000_000_010 + index,) * 2)
                        tracked_paths.append(doc_path.resolve())
                        retriever.retrieve_text_with_score(
                            "query", document_path=doc_path, score_threshold=0.0
                        )
                        peak_instances = max(
                            peak_instances, retriever.index_instance_count()
                        )
                    print(f"MEASURED_MAX_INDEX_INSTANCES {peak_instances}")
                    self.assertLessEqual(peak_instances, 2)
                    self.assertEqual(peak_instances, 2)
        finally:
            for cache_key in list(retriever._index_cache):
                if cache_key[0] in tracked_paths:
                    retriever._close_index(cache_key)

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

    def test_below_floor_retrieval_completes_with_flag_and_no_exception(self):
        question = "Which tool stores vectors and finds similar information?"
        mock_model = unittest.mock.MagicMock()
        mock_model.invoke.return_value.content = "I cannot find the answer in the provided context."

        with unittest.mock.patch.object(nodes, "retrieve_text_with_score", return_value=("", None)) as mock_retrieve, \
             unittest.mock.patch.object(nodes, "create_candidate_model", return_value=mock_model):
            result = nodes.ask_llm({"question": question, "use_retrieval": True})

            self.assertEqual(result["answer"], "I cannot find the answer in the provided context.")
            self.assertTrue(result["retrieval_below_floor"])
            self.assertIsNone(result["retrieval_score"])
            self.assertEqual(result["retrieved_text"], "")
            self.assertEqual(mock_model.invoke.call_count, 1)
            self.assertEqual(mock_retrieve.call_count, 1)

    def test_retrieval_store_failure_remains_a_failed_task(self):
        task = {
            "task_id": "R-FAULT",
            "question": "Question?",
            "use_retrieval": True,
        }

        class FailingGraph:
            def invoke(self, payload):
                raise ConnectionError("vector store unreachable")

        record = benchmark_runner.run_single_task(task, graph_obj=FailingGraph())
        self.assertEqual(record["status"], "failed")
        self.assertEqual(record["error_type"], "ConnectionError")
        self.assertEqual(record["error_message"], "vector store unreachable")

    def test_retrieval_evidence_extraction_defaults_below_floor_false(self):
        self.assertEqual(
            benchmark_runner._extract_retrieval_evidence({"answer": "ok"}, True),
            (None, None, False, None),
        )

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
