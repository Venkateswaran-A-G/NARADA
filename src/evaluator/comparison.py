"""Pure helpers for comparing two stored benchmark runs.

No model is called here. Every value comes from ``results_log.json`` or from
arithmetic over the stored records.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from typing import Any

DEFAULT_RESULTS_PATH = Path("data/results_log.json")
JUDGED_VERDICTS = frozenset({"correct", "incorrect", "inconclusive"})
MIN_SHARED_TASKS = 150


def _text(value: Any) -> str:
    """Return a plain string without treating None as a value."""
    return "" if value is None else str(value)


def _number(value: Any) -> float | None:
    """Return a finite-looking numeric value, or None for unusable input."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def load_runs(results_path: Path | str = DEFAULT_RESULTS_PATH) -> list[dict[str, Any]]:
    """Load run mappings from the JSON results log without calling a model."""
    payload = json.loads(Path(results_path).read_text(encoding="utf-8"))
    if isinstance(payload, list):
        return [run for run in payload if isinstance(run, Mapping)]
    if isinstance(payload, Mapping) and isinstance(payload.get("runs"), list):
        return [run for run in payload["runs"] if isinstance(run, Mapping)]
    return []


def _find_run(runs: list[dict[str, Any]], run_id: str) -> dict[str, Any]:
    """Find one run by id, failing loudly when the id is absent."""
    matches = [run for run in runs if _text(run.get("run_id")) == run_id]
    if not matches:
        raise ValueError(f"run_id not found: {run_id}")
    return matches[-1]


def _records(run: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    """Return the stored records of one run."""
    raw = run.get("records")
    if not isinstance(raw, (list, tuple)):
        return []
    return [record if isinstance(record, Mapping) else {} for record in raw]


def _judge(record: Mapping[str, Any]) -> Mapping[str, Any]:
    """Return the judge mapping of one record."""
    value = record.get("judge")
    return value if isinstance(value, Mapping) else {}


def _verdict(record: Mapping[str, Any]) -> str:
    return _text(_judge(record).get("verdict"))


def _decided_by(record: Mapping[str, Any]) -> str:
    """Read decision provenance from the record, then from its judge verdict."""
    return _text(record.get("decided_by")) or _text(_judge(record).get("decided_by"))


def _judge_model(run: Mapping[str, Any]) -> str:
    """Read the stored judge model from one run's summary."""
    summary = run.get("summary")
    return _text(summary.get("judge_model")) if isinstance(summary, Mapping) else ""


def _has_tool_event(record: Mapping[str, Any]) -> bool:
    """Return whether a record stored at least one tool event."""
    events = record.get("tool_events")
    return isinstance(events, (list, tuple)) and len(events) > 0


def _rate(correct: int, total: int) -> float | None:
    """Return a correct-rate fraction, or None when there are no tasks."""
    return correct / total if total else None


def _fraction(correct: int, total: int) -> str:
    """Return an exact correct-rate fraction for display."""
    return f"{correct}/{total}" if total else "unavailable"


def _judged_ids(records: list[Mapping[str, Any]]) -> set[str]:
    """Collect task ids with a real verdict, excluding not_judged records."""
    return {
        _text(record.get("task_id"))
        for record in records
        if _verdict(record) in JUDGED_VERDICTS
    }


def compute_verdict_churn(
    base_run_id: str,
    results_path: Path | str = DEFAULT_RESULTS_PATH,
    chain_mode: str = "full",
) -> dict[str, Any]:
    """Classify time-ordered transitions and count verdict churn by transition kind."""
    if chain_mode not in {"rubric_only", "full"}:
        raise ValueError("chain_mode must be 'rubric_only' or 'full'")
    runs = load_runs(results_path)
    base = _find_run(runs, base_run_id)
    related = [base] + [
        run for run in runs if _text(run.get("rejudged_from")) == base_run_id
    ]

    def version_set(run: Mapping[str, Any]) -> list[str]:
        versions = {
            _text(_judge(record).get("rubric_version"))
            for record in _records(run)
            if _text(_judge(record).get("rubric_version"))
        }
        return sorted(versions)

    def started_at_key(run: Mapping[str, Any]) -> tuple[Any, ...]:
        value = _text(run.get("started_at"))
        run_id = _text(run.get("run_id"))
        if not value:
            return (0, "", run_id)
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            return (1, parsed.timestamp(), run_id)
        except ValueError:
            return (2, value, run_id)

    ordered_runs = sorted(related, key=started_at_key)
    version_sets = [version_set(run) for run in ordered_runs]
    all_transitions: list[dict[str, Any]] = []
    for earlier, later, earlier_versions, later_versions in zip(
        ordered_runs,
        ordered_runs[1:],
        version_sets,
        version_sets[1:],
    ):
        earlier_verdicts = {
            _text(record.get("task_id")): _verdict(record)
            for record in _records(earlier)
            if _text(record.get("task_id"))
        }
        later_verdicts = {
            _text(record.get("task_id")): _verdict(record)
            for record in _records(later)
            if _text(record.get("task_id"))
        }
        changed_ids = sorted(
            task_id
            for task_id in earlier_verdicts.keys() & later_verdicts.keys()
            if earlier_verdicts[task_id] != later_verdicts[task_id]
        )
        if earlier_versions != later_versions:
            kind = "RUBRIC CHANGE"
        elif changed_ids:
            kind = "DECISION CHANGE"
        else:
            kind = "NO CHANGE"
        all_transitions.append(
            {
                "from_run_id": _text(earlier.get("run_id")),
                "to_run_id": _text(later.get("run_id")),
                "from_version_set": earlier_versions,
                "to_version_set": later_versions,
                "kind": kind,
                "moved_task_ids": changed_ids,
            }
        )

    transitions = (
        all_transitions
        if chain_mode == "full"
        else [
            transition
            for transition in all_transitions
            if transition["kind"] == "RUBRIC CHANGE"
        ]
    )
    selected_run_id_set = {
        run_id
        for transition in transitions
        for run_id in (transition["from_run_id"], transition["to_run_id"])
    }
    used_run_ids = [
        _text(run.get("run_id"))
        for run in ordered_runs
        if _text(run.get("run_id")) in selected_run_id_set
    ]
    if not used_run_ids:
        used_run_ids = [_text(run.get("run_id")) for run in ordered_runs]
    runs_by_id = {_text(run.get("run_id")): run for run in ordered_runs}
    used_version_sets = [
        {"run_id": run_id, "versions": version_set(runs_by_id[run_id])}
        for run_id in used_run_ids
    ]
    if len(transitions) < 2:
        reason = f"fewer than two transitions in the {chain_mode} chain"
        return {
            "available": False,
            "marker": "not-available",
            "reason": reason,
            "chain_mode": chain_mode,
            "transitions": transitions,
            "run_ids": used_run_ids,
            "version_sets": used_version_sets,
        }

    def counts_for(kind_transitions: list[dict[str, Any]]) -> dict[str, Any]:
        task_ids_by_transition = [set(item["moved_task_ids"]) for item in kind_transitions]
        moved_at_least_once = set().union(*task_ids_by_transition) if task_ids_by_transition else set()
        moved_more_than_once = {
            task_id
            for task_id in moved_at_least_once
            if sum(task_id in ids for ids in task_ids_by_transition) > 1
        }
        category_run_id_set = {
            run_id
            for item in kind_transitions
            for run_id in (item["from_run_id"], item["to_run_id"])
        }
        category_run_ids = [
            run_id for run_id in used_run_ids if run_id in category_run_id_set
        ]
        return {
            "moved_at_least_once": len(moved_at_least_once),
            "moved_more_than_once": len(moved_more_than_once),
            "moved_task_ids": sorted(moved_at_least_once),
            "moved_more_than_once_ids": sorted(moved_more_than_once),
            "run_ids": category_run_ids,
            "version_sets": [
                {"run_id": run_id, "versions": version_set(runs_by_id[run_id])}
                for run_id in category_run_ids
            ],
            "transitions": kind_transitions,
        }

    rubric_transitions = [item for item in transitions if item["kind"] == "RUBRIC CHANGE"]
    decision_transitions = [item for item in transitions if item["kind"] == "DECISION CHANGE"]
    moved_task_ids = set().union(*(set(item["moved_task_ids"]) for item in transitions))
    moved_more_than_once = {
        task_id
        for task_id in moved_task_ids
        if sum(task_id in item["moved_task_ids"] for item in transitions) > 1
    }
    return {
        "available": True,
        "chain_mode": chain_mode,
        "transitions": transitions,
        "run_ids": used_run_ids,
        "version_sets": used_version_sets,
        "moved_at_least_once": len(moved_task_ids),
        "moved_more_than_once": len(moved_more_than_once),
        "moved_task_ids": sorted(moved_task_ids),
        "moved_more_than_once_ids": sorted(moved_more_than_once),
        "rubric_churn": counts_for(rubric_transitions),
        "decision_churn": counts_for(decision_transitions),
    }


def _run_metrics(
    run: Mapping[str, Any],
    shared_ids: set[str],
) -> dict[str, Any]:
    """Compute one run's metrics over the shared judged task ids only."""
    records = [
        record
        for record in _records(run)
        if _text(record.get("task_id")) in shared_ids
    ]
    denominator = len(records)
    durations = [
        duration
        for duration in (_number(record.get("duration_seconds")) for record in records)
        if duration is not None
    ]
    correct = sum(1 for record in records if _verdict(record) == "correct")
    incorrect = sum(1 for record in records if _verdict(record) == "incorrect")
    inconclusive = sum(1 for record in records if _verdict(record) == "inconclusive")
    with_tool = [record for record in records if _has_tool_event(record)]
    without_tool = [record for record in records if not _has_tool_event(record)]
    by_judge = [record for record in records if _decided_by(record) == "judge"]
    by_rule = [record for record in records if _decided_by(record) == "rule"]
    tool_correct = sum(1 for record in with_tool if _verdict(record) == "correct")
    no_tool_correct = sum(1 for record in without_tool if _verdict(record) == "correct")
    judge_correct = sum(1 for record in by_judge if _verdict(record) == "correct")
    rule_correct = sum(1 for record in by_rule if _verdict(record) == "correct")
    return {
        "run_id": _text(run.get("run_id")),
        "model_name": _text(run.get("model_name")) or "unknown model",
        "judge_model": _judge_model(run),
        "total_tasks": len(_records(run)),
        "judged_tasks": len(_judged_ids(_records(run))),
        "correct": correct,
        "incorrect": incorrect,
        "inconclusive": inconclusive,
        "correct_rate": correct / denominator if denominator else None,
        "tool_event_share": len(with_tool) / denominator if denominator else None,
        "median_duration_seconds": median(durations) if durations else None,
        "failure_count": sum(
            1 for record in records if _text(record.get("status")) == "failed"
        ),
        "decided_by_rule": len(by_rule),
        "decided_by_judge": len(by_judge),
        "tool_event_tasks": len(with_tool),
        "tool_event_correct": tool_correct,
        "tool_event_incorrect": sum(
            1 for record in with_tool if _verdict(record) == "incorrect"
        ),
        "tool_event_correct_rate": _rate(tool_correct, len(with_tool)),
        "tool_event_correct_fraction": _fraction(tool_correct, len(with_tool)),
        "no_tool_event_tasks": len(without_tool),
        "no_tool_event_correct": no_tool_correct,
        "no_tool_event_incorrect": sum(
            1 for record in without_tool if _verdict(record) == "incorrect"
        ),
        "no_tool_event_correct_rate": _rate(no_tool_correct, len(without_tool)),
        "no_tool_event_correct_fraction": _fraction(no_tool_correct, len(without_tool)),
        "judge_decided_tasks": len(by_judge),
        "judge_decided_correct": judge_correct,
        "judge_decided_incorrect": sum(
            1 for record in by_judge if _verdict(record) == "incorrect"
        ),
        "judge_decided_correct_rate": _rate(judge_correct, len(by_judge)),
        "judge_decided_correct_fraction": _fraction(judge_correct, len(by_judge)),
        "rule_decided_tasks": len(by_rule),
        "rule_decided_correct": rule_correct,
        "rule_decided_incorrect": sum(
            1 for record in by_rule if _verdict(record) == "incorrect"
        ),
        "rule_decided_correct_rate": _rate(rule_correct, len(by_rule)),
        "rule_decided_correct_fraction": _fraction(rule_correct, len(by_rule)),
    }


def build_conclusion_sentences(comparison: Mapping[str, Any]) -> list[str]:
    """Render four deterministic conclusion sentences from comparison metrics."""
    a = comparison["a"]
    b = comparison["b"]
    shared_count = int(comparison["shared_judged_count"])
    total_equal = a["total_tasks"] == b["total_tasks"]
    judged_equal = a["judged_tasks"] == b["judged_tasks"]
    size_word = "the same size" if total_equal and judged_equal else "not the same size"
    task_word = "task" if shared_count == 1 else "tasks"
    first_sentence = (
        f"Model {a['model_name']} had {a['total_tasks']} total tasks and "
        f"{a['judged_tasks']} judged tasks; model {b['model_name']} had "
        f"{b['total_tasks']} total tasks and {b['judged_tasks']} judged tasks, "
        f"so the compared runs were {size_word} and the shared judged set was "
        f"{shared_count} {task_word}."
    )

    rate_a = a["correct_rate"]
    rate_b = b["correct_rate"]
    if rate_a is None or rate_b is None:
        second_sentence = (
            f"On the {shared_count} shared judged tasks, no correct-rate fraction "
            "can be produced."
        )
    else:
        second_sentence = (
            f"On the {shared_count} shared judged tasks, the correct rate was "
            f"{a['correct']}/{shared_count} for {a['model_name']} and "
            f"{b['correct']}/{shared_count} for {b['model_name']}, so "
            + (
                f"{a['model_name']} was higher."
                if rate_a > rate_b
                else f"{b['model_name']} was higher."
                if rate_b > rate_a
                else "neither was higher."
            )
        )

    third_sentence = (
        "Judge verdict churn is computed from stored rubric revisions and is "
        "reported separately below."
    )
    fourth_sentence = (
        "The limit: designed tasks, one rubric, one judge, one machine, "
        "one run per model."
    )
    return [first_sentence, second_sentence, third_sentence, fourth_sentence]


def build_grounding_sentences(comparison: Mapping[str, Any]) -> list[str]:
    """Render three deterministic tool-event split sentences from comparison metrics."""
    a = comparison["a"]
    b = comparison["b"]
    split_sentence = (
        f"On tasks with at least one tool event, the correct rate was "
        f"{a['tool_event_correct_fraction']} for {a['model_name']} and "
        f"{b['tool_event_correct_fraction']} for {b['model_name']}; on tasks with "
        f"no tool event, the correct rate was "
        f"{a['no_tool_event_correct_fraction']} for {a['model_name']} and "
        f"{b['no_tool_event_correct_fraction']} for {b['model_name']}."
    )
    guessability_sentence = (
        "the correct rate on tasks with no tool event is an upper bound on how much "
        "a model can score on this dataset without any grounding, and it is quoted "
        "for each model."
    )
    judge_a = a.get("judge_model")
    judge_b = b.get("judge_model")
    if judge_a and judge_a == judge_b and judge_a == a["model_name"]:
        judge_sentence = (
            f"both runs were graded by {judge_a}, which is also the answering model "
            "for the first run."
        )
    elif judge_a and judge_a == judge_b:
        judge_sentence = f"both runs were graded by {judge_a}."
    else:
        judge_sentence = "the judge identity could not be read from both runs."
    return [split_sentence, guessability_sentence, judge_sentence]


def compare_runs_by_id(
    run_id_a: str,
    run_id_b: str,
    results_path: Path | str = DEFAULT_RESULTS_PATH,
) -> dict[str, Any]:
    """Compare two run ids using only the tasks judged in both runs."""
    runs = load_runs(results_path)
    run_a = _find_run(runs, run_id_a)
    run_b = _find_run(runs, run_id_b)
    shared_ids = sorted(_judged_ids(_records(run_a)) & _judged_ids(_records(run_b)))
    comparison: dict[str, Any] = {
        "run_id_a": run_id_a,
        "run_id_b": run_id_b,
        "shared_judged_ids": shared_ids,
        "shared_judged_count": len(shared_ids),
        "shared_set_is_150": len(shared_ids) == MIN_SHARED_TASKS,
        "a": _run_metrics(run_a, set(shared_ids)),
        "b": _run_metrics(run_b, set(shared_ids)),
    }
    comparison["conclusion_sentences"] = build_conclusion_sentences(comparison)
    comparison["conclusion"] = " ".join(comparison["conclusion_sentences"])
    return comparison


def _display(value: Any) -> str:
    """Render one report cell without inventing a value for missing data."""
    if value is None:
        return "unavailable"
    if isinstance(value, float):
        return f"{value:.6f}"
    return str(value)


def verify_shared_verdict_counts(comparison: Mapping[str, Any]) -> dict[str, int]:
    """Assert both runs' verdict split equals the shared judged count."""
    shared_count = int(comparison["shared_judged_count"])
    totals: dict[str, int] = {}
    for side in ("a", "b"):
        run = comparison[side]
        correct = int(run["correct"])
        incorrect = int(run["incorrect"])
        inconclusive = int(run["inconclusive"])
        total = correct + incorrect + inconclusive
        totals[side] = total
        if total != shared_count:
            print(
                f"VERIFY FAIL shared verdicts side={side}: "
                f"correct={correct} incorrect={incorrect} inconclusive={inconclusive} "
                f"sum={total} expected={shared_count}"
            )
        assert total == shared_count, (
            f"side {side}: correct={correct} incorrect={incorrect} "
            f"inconclusive={inconclusive} sum={total} expected={shared_count}"
        )
    return totals


def two_column_rows(comparison: Mapping[str, Any]) -> list[dict[str, str]]:
    """Build the display rows for a two-model comparison panel."""
    a = comparison["a"]
    b = comparison["b"]
    shared_count = comparison["shared_judged_count"]
    verify_shared_verdict_counts(comparison)
    rows = [
        ("Run id", a["run_id"], b["run_id"]),
        ("Model", a["model_name"], b["model_name"]),
        ("Total tasks", a["total_tasks"], b["total_tasks"]),
        ("Judged tasks", a["judged_tasks"], b["judged_tasks"]),
        ("Shared judged tasks", shared_count, shared_count),
        ("Correct (shared)", a["correct"], b["correct"]),
        ("Incorrect (shared)", a["incorrect"], b["incorrect"]),
        ("Inconclusive (shared)", a["inconclusive"], b["inconclusive"]),
        ("Correct rate (shared)", a["correct_rate"], b["correct_rate"]),
        ("Tool-event tasks (shared)", a["tool_event_tasks"], b["tool_event_tasks"]),
        (
            "Correct rate with tool events (shared)",
            a["tool_event_correct_fraction"],
            b["tool_event_correct_fraction"],
        ),
        ("No-tool-event tasks (shared)", a["no_tool_event_tasks"], b["no_tool_event_tasks"]),
        (
            "Correct rate with no tool events (shared)",
            a["no_tool_event_correct_fraction"],
            b["no_tool_event_correct_fraction"],
        ),
        ("Tool-event share (shared)", a["tool_event_share"], b["tool_event_share"]),
        ("Median duration s (shared)", a["median_duration_seconds"], b["median_duration_seconds"]),
        ("Failure count (shared)", a["failure_count"], b["failure_count"]),
        ("decided_by_rule (shared)", a["decided_by_rule"], b["decided_by_rule"]),
        ("decided_by_judge (shared)", a["decided_by_judge"], b["decided_by_judge"]),
    ]
    return [
        {
            "Measure": label,
            "First": _display(first),
            "Second": _display(second),
        }
        for label, first, second in rows
    ]


def format_two_column_report(comparison: Mapping[str, Any]) -> str:
    """Render a plain-text two-column report plus the explicit shared count."""
    rows = two_column_rows(comparison)
    label_width = max(len(row["Measure"]) for row in rows)
    first_width = max(len(row["First"]) for row in rows)
    second_width = max(len(row["Second"]) for row in rows)
    lines = [
        f"{'Measure':<{label_width}} | {'First':<{first_width}} | {'Second':<{second_width}}",
        f"{'-' * label_width}-+-{'-' * first_width}-+-{'-' * second_width}",
    ]
    for row in rows:
        lines.append(
            f"{row['Measure']:<{label_width}} | "
            f"{row['First']:<{first_width}} | {row['Second']:<{second_width}}"
        )
    shared_count = int(comparison["shared_judged_count"])
    lines.append(f"SHARED_JUDGED_COUNT {shared_count}")
    if shared_count < MIN_SHARED_TASKS:
        lines.append(
            f"Shared judged set is smaller than {MIN_SHARED_TASKS}: "
            f"{shared_count} task(s)."
        )
    return "\n".join(lines)
