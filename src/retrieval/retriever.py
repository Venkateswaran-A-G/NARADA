from __future__ import annotations

from functools import cache
from pathlib import Path
from qdrant_client.models import PointStruct
from src.retrieval.vector_db import create_memory

# Floor 0.30: measured lowest relevant 0.569, highest irrelevant 0.102.
RELEVANCE_SCORE_THRESHOLD: float = 0.30


@cache
def prepare_index(path: Path, mtime_ns: int):
    encoder, client = create_memory()
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not lines:
        return encoder, client
    embedding = encoder.encode(lines)
    for i, line in enumerate(lines):
        client.upsert(
            collection_name="narada_docs",
            points=[
                PointStruct(
                    id=i,
                    vector=embedding[i].tolist(),
                    payload={
                        "text": line
                    }
                )
            ]
        )
    return encoder, client


def _resolve_document_path(document_path: Path | str | None) -> Path:
    root = Path(__file__).resolve().parents[2]
    if document_path is None:
        chosen_path = root / "data" / "docs" / "sample.txt"
    else:
        doc_path = Path(document_path)
        if not doc_path.is_absolute():
            chosen_path = root / doc_path
        else:
            chosen_path = doc_path
    return chosen_path.resolve()


def retrieve_text_with_score(
    question: str,
    document_path: Path | str | None = None,
    score_threshold: float = RELEVANCE_SCORE_THRESHOLD,
) -> tuple[str, float | None]:
    """Retrieve matching text and similarity score, returning empty text below floor."""
    resolved_path = _resolve_document_path(document_path)
    mtime_ns = resolved_path.stat().st_mtime_ns
    encoder, client = prepare_index(resolved_path, mtime_ns)
    query = encoder.encode(question).tolist()
    result = client.query_points(
        collection_name="narada_docs",
        query=query,
        limit=1,
        with_payload=True,
    )
    if not result.points:
        return "", None

    point = result.points[0]
    score: float | None = float(point.score) if point.score is not None else None

    if point.payload is None:
        return "", score

    text = point.payload.get("text", "")
    if text is None or not isinstance(text, str):
        text = "" if text is None else str(text)

    if score is None or score < score_threshold:
        return "", score

    return text, score


def retrieve_text(
    question: str,
    document_path: Path | str | None = None,
    score_threshold: float = RELEVANCE_SCORE_THRESHOLD,
) -> str:
    """Retrieve matching text above the relevance floor."""
    text, _ = retrieve_text_with_score(
        question=question,
        document_path=document_path,
        score_threshold=score_threshold,
    )
    return text