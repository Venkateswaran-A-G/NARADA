from __future__ import annotations

import argparse
import csv
import json
import time
from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.agent.graph import build_graph
from src.evaluator.judge import (
    DEFAULT_JUDGE_MODEL,
    build_summary,
    judge_task,
    skip_judge_verdict,
)

compiled_graph = build_graph()

DEFAULT_CSV_PATH = Path("data/benchmark.csv")
DEFAULT_RESULTS_PATH = Path("data/results_log.json")

EXTRA_TASK_COLUMNS = ("expected", "category", "tool_required", "difficulty", "notes")
RETRIEVED_TEXT_MAX_CHARS = 500


def _parse_use_retrieval(value: Any) -> bool:
    """Convert a CSV flag to a boolean; only yes/true/1 count as true."""
    if isinstance(value, bool):
        return value
    if not isinstance(value, str):
        return False
    return value.strip().lower() in {"yes", "true", "1"}


def _parse_document_path(value: Any) -> str | None:
    """Return a non-empty document path, or None when the cell is blank."""
    if not isinstance(value, str):
        return None
    stripped = value.strip()
    return stripped if stripped else None


def load_benchmark_tasks(csv_path: Path | str = DEFAULT_CSV_PATH) -> list[dict[str, Any]]:
    """Read benchmark tasks and metadata columns from a CSV file."""
    path = Path(csv_path)
    tasks: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for index, row in enumerate(reader, start=1):
            raw_task_id = (row.get("task_id") or "").strip()
            question = (row.get("question") or "").strip()
            task_id = raw_task_id if raw_task_id else str(index)

            task: dict[str, Any] = {
                "task_id": task_id,
                "question": question,
                "use_retrieval": _parse_use_retrieval(row.get("use_retrieval")),
                "document_path": _parse_document_path(row.get("document_path")),
            }
            for col in EXTRA_TASK_COLUMNS:
                val = row.get(col)
                task[col] = val.strip() if isinstance(val, str) else None
            tasks.append(task)
    return tasks


def _slice_tasks(
    tasks: list[dict[str, Any]],
    offset: int = 0,
    limit: int | None = None,
) -> list[dict[str, Any]]:
    """Slice tasks by offset first and optional limit second."""
    if isinstance(offset, bool) or not isinstance(offset, int):
        raise ValueError("offset must be an integer")
    if offset < 0:
        raise ValueError("offset must be non-negative")
    if limit is not None:
        if isinstance(limit, bool) or not isinstance(limit, int):
            raise ValueError("limit must be an integer or None")
        if limit < 0:
            raise ValueError("limit must be non-negative")
        return tasks[offset : offset + limit]
    return tasks[offset:]


def _extract_answer(state: Any) -> tuple[bool, str | None]:
    """Extract answer strictly from state['answer']; never stringify the full state."""
    if not isinstance(state, Mapping):
        return False, None
    if "answer" not in state or state["answer"] is None:
        return False, None
    return True, str(state["answer"])


def _extract_model_name(state: Any) -> str:
    """Extract model_name from the returned graph state, defaulting to 'unknown'."""
    if isinstance(state, Mapping):
        raw_model = state.get("model_name")
        if isinstance(raw_model, str) and raw_model.strip():
            return raw_model.strip()
    return "unknown"


def _as_optional_float(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    return None


def _extract_retrieval_evidence(
    state: Any,
    use_retrieval: bool,
) -> tuple[float | None, float | None]:
    """Return score and floor from graph state when retrieval ran; otherwise nulls."""
    if not use_retrieval or not isinstance(state, Mapping):
        return None, None
    return (
        _as_optional_float(state.get("retrieval_score")),
        _as_optional_float(state.get("retrieval_floor")),
    )


def _extract_retrieved_text(
    state: Any,
    use_retrieval: bool,
) -> tuple[str | None, bool]:
    """Return truncated retrieved text and its truncation flag, or nulls."""
    if not use_retrieval or not isinstance(state, Mapping):
        return None, False
    raw_text = state.get("retrieved_text")
    if raw_text is None:
        return None, False
    text = str(raw_text)
    if len(text) > RETRIEVED_TEXT_MAX_CHARS:
        return text[:RETRIEVED_TEXT_MAX_CHARS], True
    return text, False


def _extract_tool_evidence(state: Any) -> tuple[list[Any], str | None]:
    """Copy tool events and tool error from graph state, using empty defaults."""
    if not isinstance(state, Mapping):
        return [], None
    raw_events = state.get("tool_events")
    events = list(raw_events) if isinstance(raw_events, list) else []
    raw_error = state.get("tool_error")
    error = raw_error if isinstance(raw_error, str) else None
    return events, error


def _derive_use_tools(task: dict[str, Any]) -> bool:
    """Opt into tools only when the existing tool_required column is non-empty."""
    raw_tool_required = task.get("tool_required")
    if raw_tool_required is None:
        return False
    return bool(str(raw_tool_required).strip())


def _resolve_run_model_name(records: list[dict[str, Any]]) -> str:
    """Derive run-level model_name strictly from records without guessing from env vars."""
    distinct_models = {
        r["model_name"]
        for r in records
        if r.get("status") == "completed" and r.get("model_name") and r.get("model_name") != "unknown"
    }
    if len(distinct_models) == 1:
        return next(iter(distinct_models))
    return "unknown"


def run_single_task(
    task: dict[str, Any],
    graph_obj: Any = compiled_graph,
    model_name: str | None = None,
) -> dict[str, Any]:
    """Execute a single benchmark task against the compiled graph and time it."""
    task_id = str(task["task_id"])
    question = str(task["question"])
    use_retrieval = bool(task.get("use_retrieval", False))
    use_tools = _derive_use_tools(task)
    document_path = task.get("document_path")
    requested_model = (
        model_name.strip()
        if isinstance(model_name, str) and model_name.strip()
        else None
    )

    invoke_payload: dict[str, Any] = {
        "question": question,
        "use_retrieval": use_retrieval,
        "use_tools": use_tools,
    }
    if requested_model:
        invoke_payload["model_name"] = requested_model
    if document_path:
        invoke_payload["document_path"] = document_path

    start_time = time.perf_counter()
    try:
        state = graph_obj.invoke(invoke_payload)
        duration_seconds = time.perf_counter() - start_time
        model_name = _extract_model_name(state)
        has_answer, answer = _extract_answer(state)
        retrieval_score, retrieval_floor = _extract_retrieval_evidence(
            state, use_retrieval
        )
        retrieved_text, retrieved_text_truncated = _extract_retrieved_text(
            state, use_retrieval
        )
        tool_events, tool_error = _extract_tool_evidence(state)

        if not has_answer:
            return {
                "task_id": task_id,
                "question": question,
                "expected": task.get("expected"),
                "category": task.get("category"),
                "tool_required": task.get("tool_required"),
                "difficulty": task.get("difficulty"),
                "status": "failed",
                "answer": None,
                "model_name": model_name,
                "error_type": "MissingAnswerError",
                "error_message": "graph returned no answer field",
                "duration_seconds": duration_seconds,
                "retrieval_score": retrieval_score,
                "retrieval_floor": retrieval_floor,
                "retrieved_text": retrieved_text,
                "retrieved_text_truncated": retrieved_text_truncated,
                "tool_events": tool_events,
                "tool_error": tool_error,
                "use_tools": use_tools,
            }

        return {
            "task_id": task_id,
            "question": question,
            "expected": task.get("expected"),
            "category": task.get("category"),
            "tool_required": task.get("tool_required"),
            "difficulty": task.get("difficulty"),
            "status": "completed",
            "answer": answer,
            "model_name": model_name,
            "error_type": None,
            "error_message": None,
            "duration_seconds": duration_seconds,
            "retrieval_score": retrieval_score,
            "retrieval_floor": retrieval_floor,
            "retrieved_text": retrieved_text,
            "retrieved_text_truncated": retrieved_text_truncated,
            "tool_events": tool_events,
            "tool_error": tool_error,
            "use_tools": use_tools,
        }
    except Exception as exc:
        duration_seconds = time.perf_counter() - start_time
        return {
            "task_id": task_id,
            "question": question,
            "expected": task.get("expected"),
            "category": task.get("category"),
            "tool_required": task.get("tool_required"),
            "difficulty": task.get("difficulty"),
            "status": "failed",
            "answer": None,
            "model_name": requested_model or "unknown",
            "error_type": type(exc).__name__,
            "error_message": str(exc),
            "duration_seconds": duration_seconds,
            "retrieval_score": None,
            "retrieval_floor": None,
            "retrieved_text": None,
            "retrieved_text_truncated": False,
            "tool_events": [],
            "tool_error": None,
            "use_tools": use_tools,
        }


def append_run_to_log(
    run_entry: dict[str, Any],
    results_path: Path | str = DEFAULT_RESULTS_PATH,
) -> list[dict[str, Any]]:
    """Append a run entry to the JSON results file without removing prior runs."""
    path = Path(results_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    existing_runs: list[dict[str, Any]] = []
    if path.exists():
        content = path.read_text(encoding="utf-8").strip()
        if content:
            loaded = json.loads(content)
            if isinstance(loaded, list):
                existing_runs = loaded
            elif isinstance(loaded, dict) and isinstance(loaded.get("runs"), list):
                existing_runs = loaded["runs"]

    existing_runs.append(run_entry)
    path.write_text(json.dumps(existing_runs, indent=2), encoding="utf-8")
    return existing_runs


def run_benchmark(
    csv_path: Path | str = DEFAULT_CSV_PATH,
    results_path: Path | str = DEFAULT_RESULTS_PATH,
    graph_obj: Any = compiled_graph,
    judge_enabled: bool = True,
    judge_model_name: str = DEFAULT_JUDGE_MODEL,
    judge_model_obj: Any | None = None,
    limit: int | None = None,
    offset: int = 0,
    model_name: str | None = None,
) -> dict[str, Any]:
    """Run tasks in the benchmark CSV, optionally from an offset with one requested model."""
    tasks = _slice_tasks(load_benchmark_tasks(csv_path), offset=offset, limit=limit)
    records = [
        run_single_task(task=task, graph_obj=graph_obj, model_name=model_name)
        for task in tasks
    ]

    for record in records:
        if judge_enabled:
            record["judge"] = judge_task(
                record,
                model=judge_model_obj,
                judge_model_name=judge_model_name,
            )
        else:
            record["judge"] = skip_judge_verdict(
                record,
                "Not judged: judging was not enabled for this runner call.",
                judge_model_name,
            )

    summary = build_summary(records, judge_model_name)
    summary["judge_enabled"] = judge_enabled
    if not judge_enabled:
        for key in ("correct", "incorrect", "inconclusive", "not_judged", "judged"):
            summary[key] = None
        summary["reason"] = "judging disabled for this run"

    run_model_name = _resolve_run_model_name(records)
    run_id = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    run_entry: dict[str, Any] = {
        "run_id": run_id,
        "model_name": run_model_name,
        "records": records,
        "summary": summary,
    }
    append_run_to_log(run_entry=run_entry, results_path=results_path)
    return run_entry


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the NARADA benchmark.")
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Run only the first N tasks; omit to run every row.",
    )
    parser.add_argument(
        "--offset",
        type=int,
        default=0,
        help="Skip the first N tasks; use with --limit for a slice. Default is 0.",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="Model name to place in graph state; omit to keep the graph default.",
    )
    args = parser.parse_args()
    run_benchmark(
        judge_enabled=True,
        limit=args.limit,
        offset=args.offset,
        model_name=args.model,
    )


if __name__ == "__main__":
    main()