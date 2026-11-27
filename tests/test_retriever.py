import unittest
import tempfile
from pathlib import Path
from src.retrieval.retriever import retrieve_text


class TestRetriever(unittest.TestCase):

    def test_search_sample_question(self):
        """Test searching for the known fact in the sample document."""
        question = "Which tool stores vectors and finds similar information?"
        result = retrieve_text(question)
        self.assertEqual(result, "Qdrant stores vectors and finds similar information.")

    def test_blank_document_handling(self):
        """Test passing a temporary document with only whitespace lines."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_file = Path(temp_dir) / "blank.txt"
            temp_file.write_text("   \n\t\n   ")
            
            result = retrieve_text("Some question", document_path=temp_file)
            self.assertEqual(result, "")
    def test_cache_invalidates_when_file_is_rewritten(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            doc_path = Path(tmp_dir) / "sample.txt"
            doc_path.write_text("Initial unique text alpha.", encoding="utf-8")

            first_result = retrieve_text("What does the document say?", document_path=doc_path)
            self.assertEqual(first_result, "Initial unique text alpha.")

            doc_path.write_text("Updated replacement text beta.", encoding="utf-8")

            second_result = retrieve_text("What does the document say?", document_path=doc_path)
            self.assertEqual(second_result, "Updated replacement text beta.")


if __name__ == "__main__":
    unittest.main()