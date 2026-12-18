from __future__ import annotations

from collections import OrderedDict
from pathlib import Path
from threading import RLock
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from sentence_transformers import SentenceTransformer

# Floor 0.30: measured lowest relevant 0.569, highest irrelevant 0.102.
RELEVANCE_SCORE_THRESHOLD: float = 0.30
INDEX_CACHE_MAXSIZE = 2
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
_index_cache: OrderedDict[tuple[Path, int], QdrantClient] = OrderedDict()
_index_cache_lock = RLock()


def prepare_index(path: Path, mtime_ns: int):
    """Return the process embedding model and cached index for path and mtime."""
    cache_key = (Path(path), int(mtime_ns))
    with _index_cache_lock:
        if cache_key in _index_cache:
            client = _index_cache.pop(cache_key)
            _index_cache[cache_key] = client
            return embedding_model, client

        # A changed version of the same file replaces its prior index first.
        for old_key in list(_index_cache):
            if old_key[0] == cache_key[0]:
                _close_index(old_key)

        # Free the least recently used client before allocating the replacement.
        while len(_index_cache) >= INDEX_CACHE_MAXSIZE:
            _close_index(next(iter(_index_cache)))

        client = QdrantClient(":memory:")
        try:
            client.create_collection(
                collection_name="narada_docs",
                vectors_config=VectorParams(
                    size=embedding_model.get_embedding_dimension(),
                    distance=Distance.COSINE,
                ),
            )
            lines = [
                line
                for line in cache_key[0].read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            if lines:
                embedding = embedding_model.encode(lines)
                for index, line in enumerate(lines):
                    client.upsert(
                        collection_name="narada_docs",
                        points=[
                            PointStruct(
                                id=index,
                                vector=embedding[index].tolist(),
                                payload={"text": line},
                            )
                        ],
                    )
        except Exception:
            client.close()
            raise
        _index_cache[cache_key] = client
        return embedding_model, client


def _close_index(cache_key: tuple[Path, int]) -> None:
    """Remove and close one cached Qdrant client."""
    client = _index_cache.pop(cache_key)
    client.close()


def index_instance_count() -> int:
    """Return the number of cached document index instances."""
    with _index_cache_lock:
        return len(_index_cache)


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
