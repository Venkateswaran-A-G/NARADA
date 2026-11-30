from __future__ import annotations

import argparse
import ast
import copy
import csv
import json
import re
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
from src.tools.mock_tools import MOCK_TOOLS
from src.tools.real_apis import LIVE_TOOLS

compiled_graph = build_graph()

DEFAULT_CSV_PATH = Path("data/benchmark.csv")
DEFAULT_RESULTS_PATH = Path("data/results_log.json")

EXTRA_TASK_COLUMNS = ("expected", "category", "tool_required", "difficulty", "notes")
RETRIEVED_TEXT_MAX_CHARS = 500

TOOL_REGISTRY_NAMES = frozenset(
    [tool.name for tool in (*MOCK_TOOLS, *LIVE_TOOLS)]
)
_TOOL_NAME_PATTERNS = (
    re.compile(r"(?i)\b(?:functions?\.)?([a-z_][a-z0-9_]*)\s*\(\s*[\"']?\{"),
    re.compile(
        r"(?i)\b(?:functions?\.)?([a-z_][a-z0-9_]*)\s*\(\s*"
        r"[\"'][^\"'\n]+[\"']\s*\)"
    ),
    re.compile(
        r"(?i)\b(?:tool|function)(?:_call)?\s*(?:name)?\s*[:=]\s*"
        r"[\"']?([a-z_][a-z0-9_]*)[\"']?"
    ),
    re.compile(
        r"(?i)\bname\s*[:=]\s*[\"']([a-z_][a-z0-9_]*)[\"']\s*,?\s*"
        r"parameters\s*[:=]"
    ),
)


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


def _utc_now() -> datetime:
    """Return the current time as an aware UTC datetime."""
    return datetime.now(timezone.utc)


def _iso_utc(value: datetime) -> str:
    """Render an aware datetime as an ISO-8601 UTC string ending in Z."""
    return value.astimezone(timezone.utc).isoformat(timespec="microseconds").replace(
        "+00:00", "Z"
    )


def _normalise_answer_text(text: str) -> str:
    """Undo common escaping so mojibake function calls can still be detected."""
    return text.replace('\\"', '"').replace("\\'", "'").replace("&quot;", '"')


def _parsed_call_mapping(text: str) -> Mapping[str, Any] | None:
    """Parse a JSON or Python-literal serialised call with name and parameters."""
    candidates = [text]
    normalised = _normalise_answer_text(text)
    if normalised != text:
        candidates.append(normalised)
    for candidate in candidates:
        for parser in (json.loads, ast.literal_eval):
            try:
                parsed = parser(candidate)
            except (TypeError, ValueError, SyntaxError):
                continue
            if (
                isinstance(parsed, Mapping)
                and "name" in parsed
                and "parameters" in parsed
            ):
                return parsed
    return None


def _named_tool_candidates(text: str, parsed: Mapping[str, Any] | None) -> list[str]:
    """Collect tool-like names from a serialised call or call-shaped text."""
    candidates: list[str] = []
    if parsed is not None:
        raw_name = parsed.get("name")
        if isinstance(raw_name, str) and raw_name.strip():
            candidates.append(raw_name.strip())
    for pattern in _TOOL_NAME_PATTERNS:
        candidates.extend(match.group(1) for match in pattern.finditer(text))
    distinct: list[str] = []
    for candidate in candidates:
        if candidate not in distinct:
            distinct.append(candidate)
    return distinct


def detect_answer_malformed(
    answer: Any,
    tool_events: Any = None,
) -> tuple[bool, str]:
    """Return whether an answer is a serialised call rather than an answer."""
    if answer is None:
        return False, ""
    text = str(answer).strip()
    if not text:
        return False, ""
    normalised = _normalise_answer_text(text)
    parsed = _parsed_call_mapping(text)
    if not isinstance(tool_events, (list, tuple)):
        tool_events = []
    if parsed is not None and not tool_events:
        return True, "answer serialises a call with name and parameters and no tool_events"
    for name in _named_tool_candidates(normalised, parsed):
        if name not in TOOL_REGISTRY_NAMES:
            return True, f"answer names tool {name}, which is not in the registry"
    return False, ""


def annotate_answer_malformed(record: dict[str, Any]) -> dict[str, Any]:
    """Attach malformed-answer fields without changing the stored answer."""
    malformed, reason = detect_answer_malformed(
        record.get("answer"), record.get("tool_events")
    )
    record["answer_malformed"] = bool(malformed)
    record["answer_malformed_reason"] = reason
    return record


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
) -> tuple[float | None, float | None, bool, float | None]:
    """Return score, floor, below-floor flag and top score from graph state."""
    if not use_retrieval or not isinstance(state, Mapping):
        return None, None, False, None
    return (
        _as_optional_float(state.get("retrieval_score")),
        _as_optional_float(state.get("retrieval_floor")),
        bool(state.get("retrieval_below_floor", False)),
        _as_optional_float(state.get("retrieval_top_score")),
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
    """Opt into tools only for an explicit tool name, not for 'none' or a blank cell."""
    raw_tool_required = task.get("tool_required")
    if raw_tool_required is None:
        return False
    normalized = str(raw_tool_required).strip().lower()
    if normalized in {"", "none", "no", "false"}:
        return False
    return True


def _attach_judge_result(
    record: dict[str, Any],
    verdict: dict[str, Any],
) -> dict[str, Any]:
    """Attach a verdict and its provenance to one stored record."""
    record["judge"] = verdict
    record["decided_by"] = verdict.get("decided_by")
    record["decided_by_rule"] = verdict.get("decided_by_rule")
    return record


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


def _run_single_task_raw(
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
        retrieval_score, retrieval_floor, retrieval_below_floor, retrieval_top_score = (
            _extract_retrieval_evidence(state, use_retrieval)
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
                "retrieval_below_floor": retrieval_below_floor,
                "retrieval_top_score": retrieval_top_score,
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
            "retrieval_below_floor": retrieval_below_floor,
            "retrieval_top_score": retrieval_top_score,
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


def run_single_task(
    task: dict[str, Any],
    graph_obj: Any = compiled_graph,
    model_name: str | None = None,
) -> dict[str, Any]:
    """Run one task and annotate whether its answer is malformed."""
    return annotate_answer_malformed(
        _run_single_task_raw(task=task, graph_obj=graph_obj, model_name=model_name)
    )


def _read_runs(results_path: Path | str) -> list[dict[str, Any]]:
    """Read run entries from the JSON log, tolerating an empty or malformed file."""
    path = Path(results_path)
    if not path.exists():
        return []
    content = path.read_text(encoding="utf-8").strip()
    if not content:
        return []
    loaded = json.loads(content)
    if isinstance(loaded, list):
        return loaded
    if isinstance(loaded, dict) and isinstance(loaded.get("runs"), list):
        return loaded["runs"]
    return []


def append_run_to_log(
    run_entry: dict[str, Any],
    results_path: Path | str = DEFAULT_RESULTS_PATH,
) -> list[dict[str, Any]]:
    """Append a run entry to the JSON results file without removing prior runs."""
    path = Path(results_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    existing_runs = _read_runs(results_path)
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
    provider: str = "ollama",
    base_url: str | None = None,
) -> dict[str, Any]:
    """Run tasks in the benchmark CSV, optionally from an offset with one requested model."""
    started_dt = _utc_now()
    started_clock = time.perf_counter()
    tasks = _slice_tasks(load_benchmark_tasks(csv_path), offset=offset, limit=limit)
    from src.agent.model_factory import candidate_model_config

    with candidate_model_config(provider=provider, base_url=base_url):
        records = [
            run_single_task(task=task, graph_obj=graph_obj, model_name=model_name)
            for task in tasks
        ]

    for record in records:
        if judge_enabled:
            verdict = judge_task(
                record,
                model=judge_model_obj,
                judge_model_name=judge_model_name,
            )
        else:
            verdict = skip_judge_verdict(
                record,
                "Not judged: judging was not enabled for this runner call.",
                judge_model_name,
            )
        _attach_judge_result(record, verdict)

    summary = build_summary(records, judge_model_name)
    summary["judge_enabled"] = judge_enabled
    if not judge_enabled:
        for key in ("correct", "incorrect", "inconclusive", "not_judged", "judged"):
            summary[key] = None
        summary["reason"] = "judging disabled for this run"

    finished_dt = _utc_now()
    duration_seconds = time.perf_counter() - started_clock
    run_model_name = _resolve_run_model_name(records)
    run_id = finished_dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    run_entry: dict[str, Any] = {
        "run_id": run_id,
        "model_name": run_model_name,
        "records": records,
        "summary": summary,
        "started_at": _iso_utc(started_dt),
        "finished_at": _iso_utc(finished_dt),
        "duration_seconds": duration_seconds,
    }
    append_run_to_log(run_entry=run_entry, results_path=results_path)
    return run_entry


def rejudge_run(
    run_id: str,
    results_path: Path | str = DEFAULT_RESULTS_PATH,
    judge_enabled: bool = True,
    judge_model_name: str = DEFAULT_JUDGE_MODEL,
    judge_model_obj: Any | None = None,
) -> dict[str, Any]:
    """Re-judge stored answers from one run and append a new, separately identified run."""
    source_runs = _read_runs(results_path)
    source = next(
        (run for run in source_runs if isinstance(run, dict) and run.get("run_id") == run_id),
        None,
    )
    if source is None:
        raise ValueError(f"run_id not found: {run_id}")

    started_dt = _utc_now()
    started_clock = time.perf_counter()
    records = [
        annotate_answer_malformed(copy.deepcopy(record))
        for record in source.get("records", [])
        if isinstance(record, dict)
    ]

    for record in records:
        if judge_enabled:
            verdict = judge_task(
                record,
                model=judge_model_obj,
                judge_model_name=judge_model_name,
            )
        else:
            verdict = skip_judge_verdict(
                record,
                "Not judged: judging was not enabled for this re-judgement.",
                judge_model_name,
            )
        _attach_judge_result(record, verdict)

    summary = build_summary(records, judge_model_name)
    summary["judge_enabled"] = judge_enabled
    if not judge_enabled:
        for key in ("correct", "incorrect", "inconclusive", "not_judged", "judged"):
            summary[key] = None
        summary["reason"] = "judging disabled for this re-judgement"

    finished_dt = _utc_now()
    duration_seconds = time.perf_counter() - started_clock
    new_run_id = finished_dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    run_entry: dict[str, Any] = {
        "run_id": new_run_id,
        "model_name": source.get("model_name", _resolve_run_model_name(records)),
        "records": records,
        "summary": summary,
        "rejudged_from": run_id,
        "started_at": _iso_utc(started_dt),
        "finished_at": _iso_utc(finished_dt),
        "duration_seconds": duration_seconds,
    }
    append_run_to_log(run_entry=run_entry, results_path=results_path)
    return run_entry


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the NARADA benchmark.")
    parser.add_argument(
        "--dataset",
        type=Path,
        default=DEFAULT_CSV_PATH,
        help="Task CSV to run; defaults to data/benchmark.csv.",
    )
    parser.add_argument(
        "--dataset-info",
        action="store_true",
        help="Print the resolved dataset path and row count, then exit without running tasks.",
    )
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
    parser.add_argument(
        "--provider",
        choices=("ollama", "hosted"),
        default="ollama",
        help="Candidate model provider. Defaults to local Ollama.",
    )
    parser.add_argument(
        "--base-url",
        type=str,
        default=None,
        help="Base URL for an OpenAI-compatible hosted provider.",
    )
    parser.add_argument(
        "--rejudge",
        type=str,
        default=None,
        metavar="RUN_ID",
        help="Re-judge the stored answers of an existing run without calling the answer model.",
    )
    args = parser.parse_args()
    if args.dataset_info:
        tasks = load_benchmark_tasks(args.dataset)
        print(f"DATASET {args.dataset} ROWS {len(tasks)}")
        return
    if args.rejudge:
        rejudge_run(run_id=args.rejudge)
        return
    if args.provider == "hosted":
        print("Judge provider: local llama3.2:latest")
    run_benchmark(
        csv_path=args.dataset,
        judge_enabled=True,
        limit=args.limit,
        offset=args.offset,
        model_name=args.model,
        provider=args.provider,
        base_url=args.base_url,
    )


if __name__ == "__main__":
    main()
