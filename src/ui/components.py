"""Pure display helpers for the NARADA Streamlit dashboard.

No Streamlit, model, retrieval or evaluator backend is imported here. Reading
the results file and calling the Ollama CLI happen only inside functions.
"""

from __future__ import annotations

import json
import subprocess
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from statistics import median
from typing import Any

DEFAULT_MODEL = "llama3.2:latest"
RESULTS_PATH = Path(__file__).resolve().parents[2] / "data" / "results_log.json"

MIN_FULL_RUN_TASKS = 25
VERDICT_KEYS = ("correct", "incorrect", "inconclusive", "not_judged")
FAILURE_KEYS = ("MissingAnswerError", "FileNotFoundError", "TimeoutError", "Other")
DIFFICULTY_KEYS = ("easy", "medium", "hard")
NO_SCORE_BUCKET = "decided by rule — no judge score"
JUDGED_VERDICTS = frozenset({"correct", "incorrect", "inconclusive"})
STATUS_COLORS = {
    "completed": "#6ee7f9",
    "failed": "#fb7185",
}
UNKNOWN_STATUS_COLOR = "#94a3b8"
UPLOAD_FORMATS = {
    ".gguf": "GGUF",
    ".safetensors": "Safetensors",
}
STAGE_VIEW_STATES = {"ok", "failed", "not_supported", "notimplemented"}
COMPARISON_DIMENSIONS = (
    ("Correct rate", "correct_rate"),
    ("Tool-event share", "tool_event_share"),
    ("Correct rate on grounded tasks", "grounded_correct_rate"),
    ("Correct rate on ungrounded tasks", "ungrounded_correct_rate"),
)
NO_UNGROUNDED_TASKS_NOTE = "no ungrounded tasks in this run"
HOSTED_NOT_IMPLEMENTED_CAPTION = "not implemented — no hosted client exists"
UPLOAD_NOT_IMPLEMENTED_CAPTION = "not implemented — no import backend exists"
MODEL_LAB_CONTROLS = {
    "Refresh models": False,
    "Provider": True,
    "Base URL": True,
    "Model name": True,
    "API key": True,
    "Test connection": True,
    "Choose a model file": True,
    "Ollama model name": True,
    "Import model": True,
}


def _text(value: Any) -> str:
    """Return a safe display string without interpreting None as a value."""
    return "" if value is None else str(value)


def _json(value: Any) -> str:
    """Render structured arguments for a table or timeline cell."""
    return json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)


def _run_ollama_list() -> str:
    """Call the installed Ollama CLI once and return its stdout."""
    completed = subprocess.run(
        ["ollama", "list"],
        capture_output=True,
        text=True,
        timeout=5,
        check=True,
    )
    return completed.stdout or ""


def list_installed_models(runner: Callable[[], str] = _run_ollama_list) -> list[str]:
    """Return installed Ollama model names, or the default when Ollama is unavailable."""
    try:
        output = runner()
        lines = [line.strip() for line in output.splitlines() if line.strip()]
        names: list[str] = []
        for line in lines[1:]:
            parts = line.split()
            if not parts:
                continue
            name = parts[0].strip()
            if name and name.lower() != "name" and name not in names:
                names.append(name)
        return names or [DEFAULT_MODEL]
    except Exception:
        return [DEFAULT_MODEL]


def installed_model_rows(runner: Callable[[], str] = _run_ollama_list) -> list[dict[str, str]]:
    """Parse Ollama's table into name, size and modified-date display rows."""
    try:
        output = runner()
    except Exception:
        return []

    lines = [line.strip() for line in output.splitlines() if line.strip()]
    rows: list[dict[str, str]] = []
    for line in lines[1:]:
        parts = line.split()
        if len(parts) < 2 or parts[0].lower() == "name":
            continue
        tail = parts[2:]
        if len(tail) >= 3:
            size = " ".join(tail[:-3])
            modified = " ".join(tail[-3:])
        else:
            size = " ".join(tail)
            modified = "unavailable"
        rows.append(
            {
                "name": parts[0],
                "size": size or "unavailable",
                "modified": modified or "unavailable",
            }
        )
    return rows


def events_table_rows(record: Mapping[str, Any] | Any) -> list[dict[str, Any]]:
    """Return one display row per recorded tool event."""
    if not isinstance(record, Mapping):
        return []
    events = record.get("tool_events")
    if not isinstance(events, (list, tuple)):
        return []

    rows: list[dict[str, Any]] = []
    for event in events:
        evidence = event if isinstance(event, Mapping) else {}
        arguments = evidence.get("arguments")
        rows.append(
            {
                "tool": _text(evidence.get("tool")),
                "arguments": (
                    _json(arguments)
                    if isinstance(arguments, (dict, list))
                    else _text(arguments)
                ),
                "observation": _text(evidence.get("observation")),
                "round": evidence.get("round"),
                "error": _text(evidence.get("error")),
            }
        )
    return rows


def retrieval_caption(record: Mapping[str, Any] | Any) -> str:
    """Describe retrieval evidence, or say explicitly that retrieval was not used."""
    if not isinstance(record, Mapping):
        return "retrieval not used"
    if record.get("use_retrieval") is False:
        return "retrieval not used"

    score = record.get("retrieval_score")
    floor = record.get("retrieval_floor")
    if score is None and floor is None:
        return "retrieval not used"

    def number(value: Any, places: int) -> str:
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return f"{float(value):.{places}f}"
        return _text(value) or "unavailable"

    return f"Retrieval score {number(score, 4)}, floor {number(floor, 2)}."


def verdict_caption(record: Mapping[str, Any] | Any) -> str:
    """Describe a judge verdict, or say explicitly that no verdict exists."""
    judge = record.get("judge") if isinstance(record, Mapping) else None
    if not isinstance(judge, Mapping):
        return "not judged"

    verdict = _text(judge.get("verdict"))
    if not verdict or verdict == "not_judged":
        return "not judged"

    score = judge.get("score")
    score_text = "unavailable" if score is None else _text(score)
    criteria = judge.get("criteria_failed")
    if isinstance(criteria, (list, tuple)):
        criteria_text = ", ".join(_text(item) for item in criteria)
    else:
        criteria_text = _text(criteria)
    reason = _text(judge.get("reason")) or "no reason recorded"
    return (
        f"Verdict {verdict}; score {score_text}; "
        f"criteria_failed [{criteria_text}]; reason {reason}"
    )


def load_runs(path: Path | str = RESULTS_PATH) -> list[dict[str, Any]]:
    """Load saved runs, returning an empty list for any missing or malformed file."""
    try:
        source = Path(path)
        text = source.read_text(encoding="utf-8")
        if not text.strip():
            return []
        payload = json.loads(text)
    except Exception:
        return []

    if isinstance(payload, list):
        return [run for run in payload if isinstance(run, dict)]
    if isinstance(payload, dict) and isinstance(payload.get("runs"), list):
        return [run for run in payload["runs"] if isinstance(run, dict)]
    return []


def _records(run: Mapping[str, Any] | Any) -> list[Mapping[str, Any]]:
    if not isinstance(run, Mapping):
        return []
    raw = run.get("records")
    if not isinstance(raw, (list, tuple)):
        return []
    return [record if isinstance(record, Mapping) else {} for record in raw]


def _judge(record: Mapping[str, Any]) -> Mapping[str, Any]:
    judge = record.get("judge")
    return judge if isinstance(judge, Mapping) else {}


def _verdict(record: Mapping[str, Any]) -> str:
    return _text(_judge(record).get("verdict"))


def _is_judged(record: Mapping[str, Any]) -> bool:
    return _verdict(record) in JUDGED_VERDICTS


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def summarize_run(run: Mapping[str, Any] | Any) -> dict[str, Any]:
    """Return the stored summary, or compute honest counts from the records."""
    if isinstance(run, Mapping) and isinstance(run.get("summary"), Mapping):
        return dict(run["summary"])

    records = _records(run)
    counts = {key: 0 for key in VERDICT_KEYS}
    for record in records:
        verdict = _verdict(record)
        if verdict in counts:
            counts[verdict] += 1

    judged = sum(counts[key] for key in ("correct", "incorrect", "inconclusive"))
    return {
        "total_tasks": len(records),
        "correct": counts["correct"],
        "incorrect": counts["incorrect"],
        "inconclusive": counts["inconclusive"],
        "not_judged": counts["not_judged"],
        "judged": judged,
        "rubric_version": "unknown",
        "judge_model": "unknown",
        "judge_enabled": True if judged else None,
    }


def judging_label(run: Mapping[str, Any] | Any) -> str:
    """Describe the recorded judging state without guessing when it is absent."""
    value = summarize_run(run).get("judge_enabled")
    if value is True:
        return "judging enabled"
    if value is False:
        return "judging disabled for this run"
    return "judging status unknown"


def run_label(run: Mapping[str, Any] | Any) -> str:
    """Label a run by id, model, task count and recorded judging state."""
    if not isinstance(run, Mapping):
        return "unknown run | unknown model | 0 tasks | judging status unknown"
    task_count = len(_records(run))
    return (
        f"{_text(run.get('run_id')) or 'unknown run'} | "
        f"{_text(run.get('model_name')) or 'unknown model'} | "
        f"{task_count} tasks | {judging_label(run)}"
    )


def run_task_count(run: Mapping[str, Any] | Any) -> int:
    """Count stored records without trusting a possibly stale summary field."""
    return len(_records(run))


def run_selector_label(run: Mapping[str, Any] | Any) -> str:
    """Label a selector option with only id, model and stored task count."""
    if not isinstance(run, Mapping):
        return "unknown run | unknown model | 0 tasks"
    return (
        f"{_text(run.get('run_id')) or 'unknown run'} | "
        f"{_text(run.get('model_name')) or 'unknown model'} | "
        f"{run_task_count(run)} tasks"
    )


def run_size_label(run: Mapping[str, Any] | Any) -> str:
    """Name short runs honestly instead of presenting them as full benchmarks."""
    if run_task_count(run) < MIN_FULL_RUN_TASKS:
        return "verification run"
    return "full run"


def newest_first_runs(runs: Any) -> list[dict[str, Any]]:
    """Return mapping runs in descending run_id order without mutating input."""
    if not isinstance(runs, (list, tuple)):
        return []
    indexed = [(index, run) for index, run in enumerate(runs) if isinstance(run, Mapping)]
    indexed.sort(
        key=lambda item: (_text(item[1].get("run_id")), item[0]),
        reverse=True,
    )
    return [run for _, run in indexed]


def default_run_index(runs: Any) -> int:
    """Find the newest run with enough tasks, or the newest run if none qualify."""
    ordered = newest_first_runs(runs)
    for index, run in enumerate(ordered):
        if run_task_count(run) >= MIN_FULL_RUN_TASKS:
            return index
    return 0 if ordered else -1


def fixed_category_counts(
    records: Any,
    categories: tuple[str, ...],
    value_for: Callable[[Mapping[str, Any]], str],
) -> dict[str, int]:
    """Count fixed display categories, preserving zeros for absent categories."""
    counts = Counter(
        value_for(record)
        for record in (records if isinstance(records, (list, tuple)) else [])
        if isinstance(record, Mapping)
    )
    return {category: counts.get(category, 0) for category in categories}


def verdict_category_counts(records: Any) -> dict[str, int]:
    """Return all verdict categories with honest counts, including zeros."""
    return fixed_category_counts(records, VERDICT_KEYS, _verdict)


def failure_category_counts(records: Any) -> dict[str, int]:
    """Count only records with a non-null error_type, mapping unknown types to Other."""
    def error_type(record: Mapping[str, Any]) -> str:
        value = _text(record.get("error_type"))
        return value if value in FAILURE_KEYS else "Other"

    with_error = [
        record
        for record in (records if isinstance(records, (list, tuple)) else [])
        if isinstance(record, Mapping) and _text(record.get("error_type"))
    ]
    return fixed_category_counts(with_error, FAILURE_KEYS, error_type)


def failure_bucket_total(records: Any) -> int:
    """Return the number of records counted by the failure buckets."""
    return sum(failure_category_counts(records).values())


def difficulty_counts(records: Any) -> dict[str, int]:
    """Return fixed difficulty categories, including zero counts."""
    return fixed_category_counts(
        records,
        DIFFICULTY_KEYS,
        lambda record: _text(record.get("difficulty")),
    )


def kpi_values(run: Mapping[str, Any] | Any) -> list[dict[str, str]]:
    """Build the six KPI tiles strictly from records in the selected run."""
    records = _records(run)
    total = len(records)
    completed = sum(1 for record in records if _text(record.get("status")) == "completed")
    failed = sum(1 for record in records if _text(record.get("status")) == "failed")

    judged_records = [record for record in records if _is_judged(record)]
    judged = len(judged_records)
    correct = sum(1 for record in judged_records if _verdict(record) == "correct")
    correct_rate = "—" if judged == 0 else f"{correct / judged:.1%}"

    durations = [
        value
        for record in records
        if (value := _number(record.get("duration_seconds"))) is not None
    ]
    median_duration = "—" if not durations else f"{median(durations):.2f}s"

    tool_tasks = sum(
        1
        for record in records
        if isinstance(record.get("tool_events"), (list, tuple))
        and len(record["tool_events"]) > 0
    )
    tool_share = "—" if total == 0 else f"{tool_tasks / total:.1%}"

    return [
        {
            "label": "Total tasks",
            "value": str(total),
            "context": "in the selected run",
        },
        {
            "label": "Completed",
            "value": str(completed),
            "context": f"of {total} tasks",
        },
        {
            "label": "Failed",
            "value": str(failed),
            "context": f"of {total} tasks",
        },
        {
            "label": "Correct rate",
            "value": correct_rate,
            "context": f"of {judged} judged",
        },
        {
            "label": "Median duration",
            "value": median_duration,
            "context": f"from {len(durations)} timed tasks",
        },
        {
            "label": "Tool-event share",
            "value": tool_share,
            "context": f"{tool_tasks} of {total} tasks",
        },
    ]


def tool_usage_counts(records: list[Mapping[str, Any]] | tuple[Any, ...]) -> list[dict[str, Any]]:
    """Count every tool event across records, including duplicate tool names."""
    names: list[str] = []
    for record in records:
        if not isinstance(record, Mapping):
            continue
        events = record.get("tool_events")
        if not isinstance(events, (list, tuple)):
            continue
        for event in events:
            if not isinstance(event, Mapping):
                continue
            name = _text(event.get("tool"))
            if name:
                names.append(name)

    counts = Counter(names)
    return [
        {"tool": name, "count": count}
        for name, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    ]


def tool_round_counts(records: list[Mapping[str, Any]] | tuple[Any, ...]) -> dict[int, int]:
    """Count tasks by their highest recorded tool round, bucketed from 0 to 3."""
    counts = {round_number: 0 for round_number in range(4)}
    for record in records:
        if not isinstance(record, Mapping):
            continue
        events = record.get("tool_events")
        highest = 0
        if isinstance(events, (list, tuple)):
            for event in events:
                if not isinstance(event, Mapping):
                    continue
                raw_round = _number(event.get("round"))
                if raw_round is not None:
                    highest = max(highest, min(3, max(0, int(raw_round))))
        counts[highest] += 1
    return counts


def judge_scores(records: list[Mapping[str, Any]] | tuple[Any, ...]) -> list[float]:
    """Return numeric scores for judged tasks only."""
    scores: list[float] = []
    for record in records:
        if not isinstance(record, Mapping) or not _is_judged(record):
            continue
        score = _number(_judge(record).get("score"))
        if score is not None:
            scores.append(score)
    return scores


def judge_score_buckets(records: Any) -> list[dict[str, Any]]:
    """Bucket every record by score, with one explicit no-score bucket."""
    counts: Counter[str] = Counter()
    no_score = 0
    for record in (records if isinstance(records, (list, tuple)) else []):
        score = (
            _number(_judge(record).get("score"))
            if isinstance(record, Mapping)
            else None
        )
        if score is None:
            no_score += 1
        else:
            counts[f"{score:.1f}"] += 1

    buckets = [
        {"label": label, "count": counts[label]}
        for label in sorted(counts, key=float)
    ]
    buckets.append({"label": NO_SCORE_BUCKET, "count": no_score})
    return buckets


def judge_score_bucket_total(buckets: Any) -> int:
    """Return the task count accounted for by the judge-score buckets."""
    if not isinstance(buckets, (list, tuple)):
        return 0
    return sum(int(bucket.get("count", 0)) for bucket in buckets if isinstance(bucket, Mapping))


def error_type_counts(records: list[Mapping[str, Any]] | tuple[Any, ...]) -> list[dict[str, Any]]:
    """Count non-empty error types across the supplied records."""
    types = [
        _text(record.get("error_type"))
        for record in records
        if isinstance(record, Mapping) and _text(record.get("error_type"))
    ]
    counts = Counter(types)
    return [
        {"error_type": name, "count": count}
        for name, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    ]


def retrieval_points(
    records: list[Mapping[str, Any]] | tuple[Any, ...],
) -> list[dict[str, Any]]:
    """Return retrieval score and verdict pairs for tasks where retrieval ran."""
    points: list[dict[str, Any]] = []
    for record in records:
        if not isinstance(record, Mapping):
            continue
        score = _number(record.get("retrieval_score"))
        if score is None:
            continue
        verdict = _verdict(record) or "not_judged"
        points.append({"verdict": verdict, "score": score})
    return points


def timeline_points(records: list[Mapping[str, Any]] | tuple[Any, ...]) -> list[dict[str, str]]:
    """Return task id and status pairs in task_id order."""
    points = [
        {
            "task_id": _text(record.get("task_id")) or "unknown",
            "status": _text(record.get("status")) or "unknown",
        }
        for record in records
        if isinstance(record, Mapping)
    ]
    return sorted(points, key=lambda point: point["task_id"])


def trace_nodes(state: Mapping[str, Any] | Any) -> list[dict[str, str]]:
    """Build a horizontal trace from steps the live graph actually recorded."""
    if not isinstance(state, Mapping):
        return []
    nodes: list[dict[str, str]] = []

    question = _text(state.get("question"))
    if question:
        nodes.append({"label": "Question", "detail": question, "tone": "question"})

    if state.get("retrieval_score") is not None or state.get("retrieved_text") is not None:
        nodes.append(
            {
                "label": "Retrieval",
                "detail": retrieval_caption(state),
                "tone": "tool",
            }
        )

    events = state.get("tool_events")
    has_events = isinstance(events, (list, tuple)) and len(events) > 0
    answer = _text(state.get("answer"))
    if answer or has_events:
        nodes.append(
            {
                "label": "Model call",
                "detail": f"Model {_text(state.get('model_name')) or 'unknown'}",
                "tone": "model",
            }
        )

    if isinstance(events, (list, tuple)):
        for event in events:
            evidence = event if isinstance(event, Mapping) else {}
            arguments = evidence.get("arguments")
            arguments_text = (
                _json(arguments)
                if isinstance(arguments, (dict, list))
                else _text(arguments) or "{}"
            )
            nodes.append(
                {
                    "label": f"Tool call · round {_text(evidence.get('round')) or '?'}",
                    "detail": f"{_text(evidence.get('tool')) or 'unknown tool'} {arguments_text}",
                    "tone": "tool",
                }
            )
            observation = _text(evidence.get("observation"))
            error = _text(evidence.get("error"))
            if observation or error:
                nodes.append(
                    {
                        "label": "Observation",
                        "detail": observation or error,
                        "tone": "error" if error and not observation else "observation",
                    }
                )

    if state.get("tool_error"):
        nodes.append(
            {
                "label": "Tool error",
                "detail": _text(state.get("tool_error")),
                "tone": "error",
            }
        )

    if answer:
        nodes.append({"label": "Final answer", "detail": answer, "tone": "final"})

    return nodes


def task_table_rows(run: Mapping[str, Any] | Any) -> list[dict[str, str]]:
    """Build the shared per-task table without inventing verdicts or answers."""
    records = _records(run)
    judging_disabled = summarize_run(run).get("judge_enabled") is False
    rows: list[dict[str, str]] = []

    for record in records:
        error_type = _text(record.get("error_type"))
        error_message = _text(record.get("error_message"))
        answer = _text(record.get("answer"))
        if _text(record.get("status")) == "failed":
            answer = (
                f"FAILED: {error_type or 'unknown error'}: "
                f"{error_message or 'no message'}"
            )

        judge = _judge(record)
        if judging_disabled:
            verdict = ""
            score_text = ""
            reason = ""
        else:
            verdict = _text(judge.get("verdict"))
            score = judge.get("score")
            score_text = "" if score is None else _text(score)
            reason = _text(judge.get("reason"))

        rows.append(
            {
                "task_id": _text(record.get("task_id")),
                "category": _text(record.get("category")),
                "status": _text(record.get("status")),
                "verdict": verdict,
                "score": score_text,
                "reason": reason,
                "answer": answer or "(empty answer recorded)",
                "error_type": error_type,
                "error_message": error_message,
            }
        )
    return rows


def validate_upload(filename: str, size_bytes: int) -> dict[str, Any]:
    """Validate an uploaded model file by extension and non-empty size only."""
    name = _text(filename)
    suffix = Path(name).suffix.lower()
    format_name = UPLOAD_FORMATS.get(suffix)
    size = max(0, int(size_bytes))

    if format_name is None:
        accepted = {".gguf", ".safetensors"}
        return {
            "accepted": False,
            "filename": name,
            "size_bytes": size,
            "detected_format": "unknown",
            "message": (
                f"Unsupported format '{suffix or 'none'}'. "
                f"Accepted formats: {', '.join(sorted(accepted))}."
            ),
            "stages": [
                {
                    "name": "Received",
                    "detail": f"{name or 'unnamed file'} ({size} bytes)",
                    "state": "ok",
                },
                {
                    "name": "Format checked",
                    "detail": f"Unsupported format '{suffix or 'none'}'.",
                    "state": "error",
                },
                {
                    "name": "Validated",
                    "detail": "Validation did not run because the format was rejected.",
                    "state": "error",
                },
                {
                    "name": "Registered",
                    "detail": "not implemented — no model registration backend exists.",
                    "state": "notimplemented",
                },
            ],
        }

    valid_size = size > 0
    return {
        "accepted": valid_size,
        "filename": name,
        "size_bytes": size,
        "detected_format": format_name,
        "message": (
            f"{format_name} file accepted for metadata display. "
            "No binary validation or registration backend exists."
        )
        if valid_size
        else "The uploaded file is empty and was rejected.",
        "stages": [
            {
                "name": "Received",
                "detail": f"{name} ({size} bytes)",
                "state": "ok",
            },
            {
                "name": "Format checked",
                "detail": f"Detected {format_name} from the '{suffix}' extension.",
                "state": "ok" if valid_size else "error",
            },
            {
                "name": "Validated",
                "detail": (
                    "Filename extension and non-empty payload checked; "
                    "no binary format validator exists."
                )
                if valid_size
                else "Empty file rejected.",
                "state": "ok" if valid_size else "error",
            },
            {
                "name": "Registered",
                "detail": (
                    "not implemented — metadata registration only; "
                    "the model is unavailable for execution."
                ),
                "state": "notimplemented",
            },
        ],
    }


def hosted_result_message(result: Mapping[str, Any] | Any) -> str:
    """Describe a hosted client result without ever handling an API key."""
    if not isinstance(result, Mapping):
        return "The hosted client returned no result."
    if result.get("ok") is True:
        text = _text(result.get("text")) or "(empty reply recorded)"
        return f"Connected; first-choice reply: {text}"
    error_type = _text(result.get("error_type")) or "unknown_error"
    message = _text(result.get("error_message")) or "no error message recorded"
    return f"Connection failed: {error_type}: {message}"


def import_stage_views(stages: list[Any] | tuple[Any, ...]) -> list[dict[str, str]]:
    """Map importer stage dicts to theme state/detail fields verbatim."""
    views: list[dict[str, str]] = []
    for stage in stages:
        if not isinstance(stage, Mapping):
            continue
        status = _text(stage.get("status"))
        views.append(
            {
                "name": _text(stage.get("name")) or "Stage",
                "state": status if status in STAGE_VIEW_STATES else "failed",
                "detail": _text(stage.get("message")),
            }
        )
    return views


def model_lab_control_states() -> dict[str, bool]:
    """Return every model-lab control and its disabled state."""
    return dict(MODEL_LAB_CONTROLS)


def registered_file_rows() -> list[dict[str, str]]:
    """Return three representative file rows, all with an unimplemented registration."""
    samples = (
        ("candidate.gguf", 2048),
        ("candidate.safetensors", 1024),
        ("candidate.bin", 1024),
    )
    rows: list[dict[str, str]] = []
    for filename, size in samples:
        stages = validate_upload(filename, size)["stages"]
        registered = next(
            stage for stage in stages if stage.get("name") == "Registered"
        )
        rows.append(
            {
                "Filename": filename,
                "Format": validate_upload(filename, size)["detected_format"],
                "Registered state": registered["state"],
                "Detail": registered["detail"],
            }
        )
    return rows


def compare_runs(
    run_a: Mapping[str, Any] | Any,
    run_b: Mapping[str, Any] | Any,
    label_a: str = "Run A",
    label_b: str = "Run B",
) -> dict[str, Any]:
    """Compare two runs on tasks judged in both and completed in both."""
    records_a = _records(run_a)
    records_b = _records(run_b)
    model_a = (
        _text(run_a.get("model_name")) or "unknown model"
        if isinstance(run_a, Mapping)
        else "unknown model"
    )
    model_b = (
        _text(run_b.get("model_name")) or "unknown model"
        if isinstance(run_b, Mapping)
        else "unknown model"
    )

    judged_a = {
        _text(record.get("task_id")): record for record in records_a if _is_judged(record)
    }
    judged_b = {
        _text(record.get("task_id")): record for record in records_b if _is_judged(record)
    }
    common_judged = sorted(set(judged_a) & set(judged_b))

    completed_a = {
        _text(record.get("task_id"))
        for record in records_a
        if _text(record.get("status")) == "completed"
    }
    completed_b = {
        _text(record.get("task_id"))
        for record in records_b
        if _text(record.get("status")) == "completed"
    }
    common_completed = sorted(completed_a & completed_b)

    def rate(numerator_records: list[Mapping[str, Any]], denominator: int) -> float | None:
        return None if denominator == 0 else len(numerator_records) / denominator

    correct_a = [
        judged_a[task_id]
        for task_id in common_judged
        if _verdict(judged_a[task_id]) == "correct"
    ]
    correct_b = [
        judged_b[task_id]
        for task_id in common_judged
        if _verdict(judged_b[task_id]) == "correct"
    ]

    shared_a = [
        record for record in records_a if _text(record.get("task_id")) in completed_a & completed_b
    ]
    shared_b = [
        record for record in records_b if _text(record.get("task_id")) in completed_a & completed_b
    ]

    def task_rate(predicate: Callable[[Mapping[str, Any]], bool], records: list[Mapping[str, Any]]) -> float | None:
        return rate([record for record in records if predicate(record)], len(records))

    def has_events(record: Mapping[str, Any]) -> bool:
        events = record.get("tool_events")
        return isinstance(events, (list, tuple)) and len(events) > 0

    def has_retrieval(record: Mapping[str, Any]) -> bool:
        return _number(record.get("retrieval_score")) is not None

    def is_failed(record: Mapping[str, Any]) -> bool:
        return _text(record.get("status")) == "failed"

    grounded_a = [judged_a[task_id] for task_id in common_judged if has_events(judged_a[task_id])]
    grounded_b = [judged_b[task_id] for task_id in common_judged if has_events(judged_b[task_id])]
    ungrounded_a = [judged_a[task_id] for task_id in common_judged if not has_events(judged_a[task_id])]
    ungrounded_b = [judged_b[task_id] for task_id in common_judged if not has_events(judged_b[task_id])]

    rates = {
        "a": {
            "correct_rate": rate(correct_a, len(common_judged)),
            "tool_use_rate": task_rate(has_events, shared_a),
            "grounded_rate": task_rate(has_retrieval, shared_a),
            "failure_rate": task_rate(is_failed, shared_a),
            "tool_event_share": task_rate(has_events, shared_a),
            "grounded_correct_rate": rate(
                [record for record in grounded_a if _verdict(record) == "correct"],
                len(grounded_a),
            ),
            "ungrounded_correct_rate": rate(
                [record for record in ungrounded_a if _verdict(record) == "correct"],
                len(ungrounded_a),
            ),
        },
        "b": {
            "correct_rate": rate(correct_b, len(common_judged)),
            "tool_use_rate": task_rate(has_events, shared_b),
            "grounded_rate": task_rate(has_retrieval, shared_b),
            "failure_rate": task_rate(is_failed, shared_b),
            "tool_event_share": task_rate(has_events, shared_b),
            "grounded_correct_rate": rate(
                [record for record in grounded_b if _verdict(record) == "correct"],
                len(grounded_b),
            ),
            "ungrounded_correct_rate": rate(
                [record for record in ungrounded_b if _verdict(record) == "correct"],
                len(ungrounded_b),
            ),
        },
    }

    judged_count_a = len(judged_a)
    judged_count_b = len(judged_b)
    shared_count = len(common_judged)
    shared_word = "task" if shared_count == 1 else "tasks"
    shared_verb = "was" if shared_count == 1 else "were"
    shared_phrase = f"{shared_count} {shared_word} shared and judged in both runs"
    shared_clause = f"{shared_count} {shared_word} {shared_verb} shared and judged in both runs"
    if judged_count_a > judged_count_b:
        judged_sentence = (
            f"Model {model_a} ({label_a}) judged {judged_count_a} tasks and "
            f"model {model_b} ({label_b}) judged {judged_count_b}; {shared_clause}."
        )
    elif judged_count_b > judged_count_a:
        judged_sentence = (
            f"Model {model_b} ({label_b}) judged {judged_count_b} tasks and "
            f"model {model_a} ({label_a}) judged {judged_count_a}; {shared_clause}."
        )
    else:
        judged_sentence = (
            f"Model {model_a} ({label_a}) and model {model_b} ({label_b}) "
            f"each judged {judged_count_a} tasks; {shared_clause}."
        )

    rate_a = rates["a"]["correct_rate"]
    rate_b = rates["b"]["correct_rate"]
    if rate_a is None or rate_b is None:
        correct_sentence = (
            f"Of the {shared_count} {shared_word} shared and judged in both runs, "
            "no correct rate can be produced."
        )
    elif rate_a > rate_b:
        correct_sentence = (
            f"On the {shared_count} {shared_word} shared and judged in both runs, "
            f"{label_a} had the higher correct rate ({rate_a:.1%} versus {rate_b:.1%})."
        )
    elif rate_b > rate_a:
        correct_sentence = (
            f"On the {shared_count} {shared_word} shared and judged in both runs, "
            f"{label_b} had the higher correct rate ({rate_b:.1%} versus {rate_a:.1%})."
        )
    else:
        correct_sentence = (
            f"On the {shared_count} {shared_word} shared and judged in both runs, "
            f"both runs had the same correct rate ({rate_a:.1%})."
        )

    conclusion = " ".join(
        [
            judged_sentence,
            correct_sentence,
            (
                f"Tool-event share and grounded/ungrounded correct rates use the "
                f"{len(common_completed)} tasks completed in both runs; "
                f"they are limited to {shared_phrase}."
            ),
            (
                f"The comparison is limited to the {shared_count} tasks "
                f"judged in both runs, meaning {shared_phrase}, and excludes "
                "tasks not judged on either side."
            ),
        ]
    )

    return {
        "label_a": label_a,
        "label_b": label_b,
        "model_a": model_a,
        "model_b": model_b,
        "judged_counts": {"a": judged_count_a, "b": judged_count_b},
        "common_judged": common_judged,
        "common_completed": common_completed,
        "rates": rates,
        "conclusion": conclusion,
    }


def radar_sections(comparison: Mapping[str, Any]) -> dict[str, Any]:
    """Return unique radar axes whose denominators exist in both runs."""
    rates = comparison.get("rates") if isinstance(comparison, Mapping) else {}
    axes: list[dict[str, Any]] = []
    notes: list[str] = []
    for label, key in COMPARISON_DIMENSIONS:
        side_rates = rates.get("a", {}) if isinstance(rates, Mapping) else {}
        other_rates = rates.get("b", {}) if isinstance(rates, Mapping) else {}
        value_a = side_rates.get(key) if isinstance(side_rates, Mapping) else None
        value_b = other_rates.get(key) if isinstance(other_rates, Mapping) else None
        if value_a is None or value_b is None:
            if key == "ungrounded_correct_rate":
                notes.append(NO_UNGROUNDED_TASKS_NOTE)
            else:
                notes.append(f"{label} unavailable for a selected run")
            continue
        axes.append({"label": label, "key": key, "a": value_a, "b": value_b})
    return {"axes": axes, "notes": notes}


def comparison_radar_data(
    records_a: Sequence[Any] = (),
    records_b: Sequence[Any] = (),
    label_a: str = "Run A",
    label_b: str = "Run B",
) -> dict[str, Any]:
    """Compute radar axes and notes from the supplied run records."""
    comparison = compare_runs(
        {"records": list(records_a)},
        {"records": list(records_b)},
        label_a=label_a,
        label_b=label_b,
    )
    sections = radar_sections(comparison)
    sections["comparison"] = comparison
    return sections
