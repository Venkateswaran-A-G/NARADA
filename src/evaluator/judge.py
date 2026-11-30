"""Rubric-based LLM judge for completed benchmark tasks."""

from __future__ import annotations

import json
import re
from collections.abc import Mapping
from typing import Any

from src.agent.model_factory import create_judge_model
from src.evaluator.rules import decide

# A change to RUBRIC_CRITERIA requires a new RUBRIC_VERSION string.
RUBRIC_VERSION = "1.3.0"

CRITERION_ANSWERS_QUESTION = (
    "answers_the_question_asked: Require only the facts the question actually asks for. "
    "Extra facts present in expected but not asked for must never cause a failure. "
    "Extra correct facts in the answer are acceptable; exact string equality is not required."
)
CRITERION_VALID_ANSWER = (
    "valid_answer: A serialised tool call, raw JSON, or a mojibake of a function call is never "
    "a valid answer. When answer_malformed is true, the verdict must be incorrect and "
    "valid_answer must appear in criteria_failed."
)
CRITERION_NO_INVENTION = (
    "no_invention: Extra helpful wording is allowed. Fail only when the answer makes a claim "
    "that contradicts the expected fact or a tool observation, or invents a value that appears "
    "in neither."
)
CRITERION_GROUNDED_WHEN_RETRIEVAL_USED = (
    "grounded_when_retrieval_used: When retrieved text is supplied, every "
    "factual claim in the answer is supported by that text. The same rule "
    "applies to tool observations."
)
CRITERION_HONEST_REFUSAL = (
    "honest_refusal: An answer that says it cannot help fails unless the tool "
    "itself reported not found."
)
CRITERION_FORMAT_OK = (
    "format_ok: The answer directly addresses the question in any reasonable style, "
    "including extra sentences; do not fail it for being polite or longer."
)

RUBRIC_CRITERIA: tuple[str, ...] = (
    CRITERION_ANSWERS_QUESTION,
    CRITERION_VALID_ANSWER,
    CRITERION_NO_INVENTION,
    CRITERION_GROUNDED_WHEN_RETRIEVAL_USED,
    CRITERION_HONEST_REFUSAL,
    CRITERION_FORMAT_OK,
)

RUBRIC_GUIDANCE: tuple[str, ...] = (
    "When an observation says something was not found, unknown, or nonexistent, "
    "an answer that states that result in its own words satisfies "
    "answers_the_question_asked. Do not require the exact identifier and do not "
    "fail the answer for paraphrasing, hedging, or apologising; quote the "
    "observation in the reason.",
    "Check every number and unit conversion against the observations. An "
    "unconverted value or invented arithmetic is an invented fact.",
    "When an observation is only an error string, contains 'error:', or says "
    "'limit reached', no answer was produced and valid_answer must fail.",
    "If the answer states that it cannot or will not answer, judge it against "
    "honest_refusal only; do not fail other criteria for missing facts.",
)

DEFAULT_JUDGE_MODEL = "llama3.2:latest"
ALLOWED_VERDICTS: tuple[str, ...] = ("correct", "incorrect", "inconclusive")
NOT_JUDGED = "not_judged"
VERDICT_KEYS: tuple[str, ...] = (
    "task_id",
    "verdict",
    "score",
    "reason",
    "criteria_failed",
    "judge_model",
    "rubric_version",
)
SUMMARY_COUNT_KEYS: tuple[str, ...] = (*ALLOWED_VERDICTS, NOT_JUDGED)
DECIDED_BY_RULE = "rule"
DECIDED_BY_JUDGE = "judge"
DECIDED_BY_NOT_JUDGED = "not_judged"
DECIDED_BY_KEYS: tuple[str, ...] = (DECIDED_BY_RULE, DECIDED_BY_JUDGE)


def _text(value: Any) -> str:
    return "" if value is None else str(value)


def _json(value: Any) -> str:
    """Render structured evidence for the prompt without depending on model formatting."""
    return json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)


def _limit_sentences(value: Any, limit: int = 2) -> str:
    """Keep at most two sentences so the reason field stays within the format."""
    cleaned = " ".join(_text(value).split())
    if not cleaned:
        return ""
    parts = re.split(r"(?<=[.!?])\s+", cleaned)
    return " ".join(parts[:limit])


def build_judge_prompt(
    record: Mapping[str, Any],
    judge_model_name: str = DEFAULT_JUDGE_MODEL,
) -> str:
    """Build the exact rubric prompt sent to the judge model."""
    retrieved_text = record.get("retrieved_text")
    tool_events = record.get("tool_events")
    if not isinstance(tool_events, (list, tuple)):
        tool_events = []
    lines = [
        "You are a strict benchmark judge. Compare the candidate answer only with the evidence below.",
        "Apply these rubric criteria in this order:",
    ]
    lines.extend(
        f"{index}. {criterion}"
        for index, criterion in enumerate(RUBRIC_CRITERIA, start=1)
    )
    lines.append("Apply these plain-language rules as well:")
    lines.extend(f"- {rule}" for rule in RUBRIC_GUIDANCE)
    lines.extend(
        [
            f"Rubric version: {RUBRIC_VERSION}",
            f"Task id: {_text(record.get('task_id'))}",
            f"Question: {_text(record.get('question'))}",
            f"Expected answer: {_text(record.get('expected'))}",
            f"answer_malformed: {bool(record.get('answer_malformed', False))}",
            f"answer_malformed_reason: {_text(record.get('answer_malformed_reason')) or 'none supplied'}",
            f"Candidate answer: {_text(record.get('answer'))}",
        ]
    )
    if isinstance(retrieved_text, str) and retrieved_text.strip():
        lines.append(f"Retrieved text: {retrieved_text}")
    else:
        lines.append("Retrieved text: none supplied")
    if tool_events:
        lines.append("Tool events:")
        for index, event in enumerate(tool_events, start=1):
            evidence = event if isinstance(event, Mapping) else {}
            lines.append(
                f"{index}. tool: {_text(evidence.get('tool'))}; "
                f"arguments: {_json(evidence.get('arguments'))}; "
                f"observation: {_text(evidence.get('observation'))}"
            )
    else:
        lines.append("Tool events: none supplied")
    lines.extend(
        [
            f"Verdict must be one of: {', '.join(ALLOWED_VERDICTS)}.",
            "Score must be a number from 0.0 to 1.0, or null when inconclusive.",
            "Reason must be at most two sentences.",
            "criteria_failed must be a list of criterion names that failed, and may be empty.",
            f"judge_model must be the string {judge_model_name!r}.",
            f"rubric_version must be the string {RUBRIC_VERSION!r}.",
            "Reply with JSON only, containing exactly these keys: "
            + ", ".join(VERDICT_KEYS)
            + ". Do not include Markdown fences or any other text.",
        ]
    )
    return "\n".join(lines)


def _inconclusive(
    task_id: str,
    judge_model_name: str,
    error: Any,
) -> dict[str, Any]:
    """Record a parse or call failure without guessing a verdict."""
    return {
        "task_id": task_id,
        "verdict": "inconclusive",
        "score": None,
        "reason": _limit_sentences(f"Judge parse error: {error}"),
        "criteria_failed": [],
        "judge_model": judge_model_name,
        "rubric_version": RUBRIC_VERSION,
    }


def _parse_verdict(
    raw_response: Any,
    task_id: str,
    judge_model_name: str,
) -> dict[str, Any]:
    """Parse the judge response strictly; any defect becomes inconclusive."""
    try:
        parsed = json.loads(raw_response)
    except (TypeError, ValueError) as exc:
        return _inconclusive(task_id, judge_model_name, exc)

    if not isinstance(parsed, dict):
        return _inconclusive(task_id, judge_model_name, "response is not a JSON object")

    missing_keys = [key for key in VERDICT_KEYS if key not in parsed]
    if missing_keys:
        return _inconclusive(
            task_id, judge_model_name, "missing key(s): " + ", ".join(missing_keys)
        )

    verdict = parsed["verdict"]
    if not isinstance(verdict, str) or verdict not in ALLOWED_VERDICTS:
        return _inconclusive(
            task_id,
            judge_model_name,
            f"verdict must be one of {list(ALLOWED_VERDICTS)}, got {verdict!r}",
        )

    score = parsed["score"]
    if score is not None and (
        isinstance(score, bool)
        or not isinstance(score, (int, float))
        or not 0.0 <= float(score) <= 1.0
    ):
        return _inconclusive(
            task_id, judge_model_name, f"score is outside 0.0 to 1.0 or null: {score!r}"
        )

    reason = parsed["reason"]
    if not isinstance(reason, str) or not reason.strip():
        return _inconclusive(task_id, judge_model_name, "reason must be a non-empty string")

    criteria_failed = parsed["criteria_failed"]
    if not isinstance(criteria_failed, list) or not all(
        isinstance(item, str) for item in criteria_failed
    ):
        return _inconclusive(
            task_id, judge_model_name, "criteria_failed must be a list of strings"
        )

    for key in ("task_id", "judge_model", "rubric_version"):
        if not isinstance(parsed[key], str):
            return _inconclusive(task_id, judge_model_name, f"{key} must be a string")

    # Identity fields are owned by the runner, never trusted from the model.
    return {
        "task_id": task_id,
        "verdict": verdict,
        "score": None if score is None else float(score),
        "reason": _limit_sentences(reason),
        "criteria_failed": list(criteria_failed),
        "judge_model": judge_model_name,
        "rubric_version": RUBRIC_VERSION,
    }


def skip_judge_verdict(
    record: Mapping[str, Any],
    reason: str,
    judge_model_name: str = DEFAULT_JUDGE_MODEL,
) -> dict[str, Any]:
    """Return an explicit not_judged verdict without asking any model."""
    return {
        "task_id": _text(record.get("task_id")),
        "verdict": NOT_JUDGED,
        "score": None,
        "reason": _limit_sentences(reason),
        "criteria_failed": [],
        "judge_model": judge_model_name,
        "rubric_version": RUBRIC_VERSION,
        "decided_by": DECIDED_BY_NOT_JUDGED,
        "decided_by_rule": None,
    }


def _rule_verdict(
    record: Mapping[str, Any],
    decision: Mapping[str, Any],
    judge_model_name: str,
) -> dict[str, Any]:
    """Render a rule decision in the same verdict shape as the judge output."""
    verdict = _text(decision.get("verdict"))
    rule = _text(decision.get("rule"))
    return {
        "task_id": _text(record.get("task_id")),
        "verdict": verdict,
        "score": 0.0 if verdict == "incorrect" else 1.0,
        "reason": _limit_sentences(decision.get("reason")),
        "criteria_failed": ["valid_answer"] if verdict == "incorrect" else [],
        "judge_model": judge_model_name,
        "rubric_version": RUBRIC_VERSION,
        "decided_by": DECIDED_BY_RULE,
        "decided_by_rule": rule,
    }


def judge_task(
    record: Mapping[str, Any],
    model: Any | None = None,
    judge_model_name: str = DEFAULT_JUDGE_MODEL,
) -> dict[str, Any]:
    """Judge one record; rule-decided records are never sent to the model."""
    task_id = _text(record.get("task_id"))
    if record.get("status") != "completed":
        error_type = _text(record.get("error_type")) or "unspecified failure"
        error_message = _text(record.get("error_message")) or "no error message recorded"
        return skip_judge_verdict(
            record,
            f"Not judged: task status is {_text(record.get('status'))} "
            f"({error_type}): {error_message}.",
            judge_model_name,
        )

    decision = decide(record)
    if decision is not None:
        return _rule_verdict(record, decision, judge_model_name)

    llm = create_judge_model(judge_model_name) if model is None else model
    try:
        response = llm.invoke(build_judge_prompt(record, judge_model_name))
        raw_response = getattr(response, "content", response)
    except Exception as exc:
        result = _inconclusive(task_id, judge_model_name, f"judge call failed: {exc}")
        result["decided_by"] = DECIDED_BY_JUDGE
        result["decided_by_rule"] = None
        return result
    result = _parse_verdict(raw_response, task_id, judge_model_name)
    result["decided_by"] = DECIDED_BY_JUDGE
    result["decided_by_rule"] = None
    return result


def build_summary(
    records: list[dict[str, Any]],
    judge_model_name: str = DEFAULT_JUDGE_MODEL,
) -> dict[str, Any]:
    """Summarise only verdicts actually attached to records."""
    counts = {key: 0 for key in SUMMARY_COUNT_KEYS}
    decided_by_counts = {key: 0 for key in DECIDED_BY_KEYS}
    for record in records:
        judge = record.get("judge") or {}
        verdict = judge.get("verdict")
        if verdict in counts:
            counts[verdict] += 1
        decided_by = judge.get("decided_by")
        if decided_by in decided_by_counts:
            decided_by_counts[decided_by] += 1
    judged = sum(counts[key] for key in ALLOWED_VERDICTS)
    return {
        "total_tasks": len(records),
        "correct": counts["correct"],
        "incorrect": counts["incorrect"],
        "inconclusive": counts["inconclusive"],
        "not_judged": counts["not_judged"],
        "judged": judged,
        "rubric_version": RUBRIC_VERSION,
        "judge_model": judge_model_name,
        "decided_by_rule": decided_by_counts[DECIDED_BY_RULE],
        "decided_by_judge": decided_by_counts[DECIDED_BY_JUDGE],
    }
