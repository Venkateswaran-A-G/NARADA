"""Deterministic verdict rules applied before the judge model.

The functions here are pure: they read a record, make no model or network
calls, use no randomness, and return either ``None`` or a rule decision.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

RULE_NO_ANSWER_PRODUCED = "no_answer_produced"
RULE_NOT_FOUND_REPORTED = "not_found_reported"

NO_ANSWER_ANSWER_MARKERS: tuple[str, ...] = ("error:", "limit reached")
NOT_FOUND_TOOL_MARKERS: tuple[str, ...] = (
    "not found",
    "no record",
    "does not exist",
    "unknown",
    "unsupported",
)
NOT_FOUND_ANSWER_MARKERS: tuple[str, ...] = (
    "not found",
    "not available",
    "could not find",
    "couldn't find",
    "no information",
    "unable to find",
    "does not exist",
)


def _text(value: Any) -> str:
    return "" if value is None else str(value)


def _contains_marker(text: str, markers: tuple[str, ...]) -> bool:
    lowered = text.lower()
    return any(marker in lowered for marker in markers)


def _observations(record: Mapping[str, Any]) -> list[str]:
    events = record.get("tool_events")
    if not isinstance(events, (list, tuple)):
        return []
    return [
        _text(event.get("observation"))
        for event in events
        if isinstance(event, Mapping) and event.get("observation") is not None
    ]


def decide(record: Mapping[str, Any]) -> dict[str, str] | None:
    """Return a deterministic rule decision, or ``None`` for model judging."""
    answer = _text(record.get("answer"))
    tool_error = _text(record.get("tool_error"))

    if not answer.strip():
        return {
            "verdict": "incorrect",
            "rule": RULE_NO_ANSWER_PRODUCED,
            "reason": "no_answer_produced: the answer is empty.",
        }
    if tool_error.strip():
        return {
            "verdict": "incorrect",
            "rule": RULE_NO_ANSWER_PRODUCED,
            "reason": "no_answer_produced: the tool error string was returned.",
        }
    if _contains_marker(answer, NO_ANSWER_ANSWER_MARKERS):
        return {
            "verdict": "incorrect",
            "rule": RULE_NO_ANSWER_PRODUCED,
            "reason": "no_answer_produced: the answer contains an error or limit marker.",
        }
    if bool(record.get("answer_malformed", False)):
        return {
            "verdict": "incorrect",
            "rule": RULE_NO_ANSWER_PRODUCED,
            "reason": "no_answer_produced: the answer serialises a tool call.",
        }

    observations = _observations(record)
    tool_reported_not_found = any(
        _contains_marker(observation, NOT_FOUND_TOOL_MARKERS)
        for observation in observations
    )
    answer_reported_not_found = _contains_marker(answer, NOT_FOUND_ANSWER_MARKERS)
    if tool_reported_not_found and answer_reported_not_found:
        return {
            "verdict": "correct",
            "rule": RULE_NOT_FOUND_REPORTED,
            "reason": "not_found_reported: the tool reported not found and the answer reported it.",
        }
    return None
