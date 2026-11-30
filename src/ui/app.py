"""Streamlit dashboard for asking the agent and inspecting saved benchmark runs."""

from __future__ import annotations

import json
import subprocess
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import streamlit as st

DEFAULT_MODEL = "llama3.2:latest"
RESULTS_PATH = Path(__file__).resolve().parents[2] / "data" / "results_log.json"
COUNT_KEYS = (
    "correct",
    "incorrect",
    "inconclusive",
    "not_judged",
    "judged",
)


def _text(value: Any) -> str:
    """Return a safe display string without interpreting None as a value."""
    return "" if value is None else str(value)


def _json(value: Any) -> str:
    """Render structured arguments for a table cell."""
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


def list_installed_models() -> list[str]:
    """Return installed Ollama model names, or the default when Ollama is unavailable."""
    try:
        output = _run_ollama_list()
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
                "arguments": _json(arguments) if isinstance(arguments, (dict, list)) else _text(arguments),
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


def load_runs() -> list[dict[str, Any]]:
    """Load saved runs, returning an empty list for any missing or malformed file."""
    try:
        text = RESULTS_PATH.read_text(encoding="utf-8")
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


def summarize_run(run: Mapping[str, Any] | Any) -> dict[str, Any]:
    """Return the stored summary, or compute honest verdict counts from records."""
    if isinstance(run, Mapping) and isinstance(run.get("summary"), Mapping):
        return dict(run["summary"])

    records = run.get("records") if isinstance(run, Mapping) else None
    if not isinstance(records, (list, tuple)):
        records = []

    counts = {key: 0 for key in COUNT_KEYS}
    for record in records:
        judge = record.get("judge") if isinstance(record, Mapping) else None
        verdict = judge.get("verdict") if isinstance(judge, Mapping) else None
        if verdict in counts:
            counts[verdict] += 1
        else:
            counts["not_judged"] += 1

    judged = counts["correct"] + counts["incorrect"] + counts["inconclusive"]
    return {
        "total_tasks": len(records),
        "correct": counts["correct"],
        "incorrect": counts["incorrect"],
        "inconclusive": counts["inconclusive"],
        "not_judged": counts["not_judged"],
        "judged": judged,
        "rubric_version": "unknown",
        "judge_model": "unknown",
        "judge_enabled": judged > 0,
    }


def _task_table_rows(run: Mapping[str, Any] | Any) -> list[dict[str, Any]]:
    """Build the shared task table without inventing verdicts or answers."""
    if not isinstance(run, Mapping):
        return []
    summary = summarize_run(run)
    judging_enabled = summary.get("judge_enabled") is not False
    records = run.get("records")
    if not isinstance(records, (list, tuple)):
        return []

    rows: list[dict[str, Any]] = []
    for record in records:
        if not isinstance(record, Mapping):
            record = {}
        error_type = _text(record.get("error_type"))
        error_message = _text(record.get("error_message"))
        answer = _text(record.get("answer"))
        if record.get("status") == "failed":
            answer = f"FAILED: {error_type or 'unknown error'}: {error_message or 'no message'}"

        judge = record.get("judge") if isinstance(record.get("judge"), Mapping) else {}
        if judging_enabled:
            verdict = _text(judge.get("verdict"))
            score = judge.get("score")
            score_text = "" if score is None else _text(score)
            reason = _text(judge.get("reason"))
        else:
            verdict = ""
            score_text = ""
            reason = ""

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


def _run_label(run: Mapping[str, Any]) -> str:
    """Label a saved run by id, model and summary."""
    summary = summarize_run(run)
    if summary.get("judge_enabled") is False:
        detail = "judging disabled for this run"
    else:
        detail = (
            f"total {summary.get('total_tasks', '?')}, "
            f"correct {summary.get('correct', '?')}, "
            f"incorrect {summary.get('incorrect', '?')}, "
            f"inconclusive {summary.get('inconclusive', '?')}, "
            f"not_judged {summary.get('not_judged', '?')}"
        )
    return f"{_text(run.get('run_id')) or 'unknown run'} | {_text(run.get('model_name')) or 'unknown model'} | {detail}"


def _metric(value: Any) -> str:
    """Render a count without turning an unavailable value into zero."""
    return "—" if value is None else _text(value)


def _render_summary(summary: Mapping[str, Any], heading: str) -> None:
    """Show verdict counts only; no aggregate score is computed or displayed."""
    st.subheader(heading)
    if summary.get("judge_enabled") is False:
        st.caption(summary.get("reason") or "judging disabled for this run")
        st.caption("Verdict counts are unavailable for this run; no zeros are shown.")
        return
    columns = st.columns(len(COUNT_KEYS))
    for column, key in zip(columns, COUNT_KEYS):
        column.metric(key.replace("_", " "), _metric(summary.get(key)))


def _render_ask_tab() -> None:
    """Ask one question through the existing compiled graph."""
    st.header("Ask the agent")
    question = st.text_area(
        "Question",
        value="What is the status of order ORD-101?",
        height=80,
    )
    models = list_installed_models()
    if DEFAULT_MODEL not in models:
        models.insert(0, DEFAULT_MODEL)
    model_name = st.selectbox(
        "Model",
        options=models,
        index=models.index(DEFAULT_MODEL),
    )
    use_tools = st.checkbox("Use tools", value=False)
    use_retrieval = st.checkbox("Use retrieval", value=False)
    document_path = st.text_input("Document path (optional)", value="")

    if not st.button("Run", key="ask_run"):
        return

    payload: dict[str, Any] = {
        "question": question,
        "model_name": model_name,
        "use_tools": use_tools,
        "use_retrieval": use_retrieval,
    }
    if use_retrieval and document_path.strip():
        payload["document_path"] = document_path.strip()

    with st.spinner("Asking the agent..."):
        try:
            from src.agent.graph import build_graph

            state = build_graph().invoke(payload)
        except Exception as exc:
            st.error(f"Agent failed: {type(exc).__name__}: {exc}")
            return

    if not isinstance(state, Mapping):
        st.error(f"Agent returned {type(state).__name__}, not a state mapping.")
        return

    st.subheader("Answer")
    st.write(_text(state.get("answer")) or "(no answer returned)")
    st.caption(f"Model: {_text(state.get('model_name')) or 'unknown'}")

    st.subheader("Retrieval evidence")
    st.caption(retrieval_caption(state))
    st.text_area(
        "Retrieved text",
        value=_text(state.get("retrieved_text")) or "retrieval not used",
        height=120,
        disabled=True,
    )

    st.subheader("Tool events")
    rows = events_table_rows(state)
    if rows:
        st.dataframe(rows, use_container_width=True)
    else:
        st.caption("No tool events were recorded.")
    if state.get("tool_error"):
        st.error(f"Tool error: {_text(state.get('tool_error'))}")

    st.subheader("Judge verdict")
    st.caption("No judge verdict is produced for an ad hoc question; run the benchmark to see verdicts.")
    st.code(verdict_caption(state))


def _render_benchmark_tab() -> None:
    """Run the existing benchmark runner for a bounded number of tasks."""
    st.header("Benchmark")
    limit = st.number_input(
        "Tasks to run",
        min_value=1,
        max_value=150,
        value=10,
        step=1,
    )
    st.warning("A real model run takes time. The benchmark calls the model once per task and then judges each completed task.")

    if not st.button("Run benchmark", key="benchmark_run"):
        return

    with st.spinner(f"Running {int(limit)} benchmark tasks..."):
        from src.evaluator.benchmark_runner import run_benchmark

        run_entry = run_benchmark(limit=int(limit), judge_enabled=True)

    st.session_state["active_run"] = run_entry
    st.session_state["past_run_index"] = len(load_runs()) - 1
    st.success(f"Completed run {run_entry.get('run_id', 'unknown')}.")
    _render_summary(summarize_run(run_entry), "This run")
    st.subheader("Tasks")
    st.dataframe(_task_table_rows(run_entry), use_container_width=True)


def _render_past_runs_tab() -> None:
    """Show every saved run and the selected run's task table."""
    st.header("Past runs")
    runs = load_runs()
    if not runs:
        st.info("No saved runs were found in data/results_log.json.")
        return

    labels = [_run_label(run) for run in runs]
    saved_index = st.session_state.get("past_run_index", len(runs) - 1)
    if not isinstance(saved_index, int) or not 0 <= saved_index < len(runs):
        saved_index = len(runs) - 1

    selected_label = st.selectbox("Run", options=labels, index=saved_index)
    selected_index = labels.index(selected_label)
    if selected_index != st.session_state.get("past_run_index"):
        st.session_state["past_run_index"] = selected_index
        st.session_state["active_run"] = runs[selected_index]
        st.rerun()

    selected_run = runs[selected_index]
    st.caption(_run_label(selected_run))
    _render_summary(summarize_run(selected_run), "Selected run summary")
    st.subheader("Tasks")
    st.dataframe(_task_table_rows(selected_run), use_container_width=True)


def main() -> None:
    """Render the dashboard with current run metrics above the tabs."""
    st.set_page_config(page_title="NARADA", layout="wide")
    st.title("NARADA — agent and benchmark evidence")

    runs = load_runs()
    active_run = st.session_state.get("active_run")
    if not isinstance(active_run, dict):
        active_run = runs[-1] if runs else None
        if active_run is not None:
            st.session_state["active_run"] = active_run

    if active_run is None:
        st.caption("No benchmark run loaded yet.")
    else:
        _render_summary(summarize_run(active_run), "Current run summary")

    ask_tab, benchmark_tab, past_tab = st.tabs(
        ["Ask the agent", "Benchmark", "Past runs"]
    )
    with ask_tab:
        _render_ask_tab()
    with benchmark_tab:
        _render_benchmark_tab()
    with past_tab:
        _render_past_runs_tab()


if __name__ == "__main__":
    main()
