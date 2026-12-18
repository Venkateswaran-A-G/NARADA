"""Streamlit wiring for the NARADA evidence dashboard.

Pure display logic lives in ``components.py`` and ``charts.py``. This module
only renders widgets, injects the theme and calls the existing compiled graph.
"""

from __future__ import annotations

import html
import json
from collections.abc import Mapping
from typing import Any

import streamlit as st

from src.evaluator.comparison import (
    compare_runs_by_id,
    compute_verdict_churn,
    two_column_rows,
    verify_shared_verdict_counts,
)
from src.ui import charts, components, theme
from src.ui.components import events_table_rows, retrieval_caption, verdict_caption

DEFAULT_MODEL = components.DEFAULT_MODEL
RESULTS_PATH = components.RESULTS_PATH
FULL_COMPARISON_TASKS = 150


def _run_ollama_list() -> str:
    """Expose the Ollama runner in this module so tests can patch it."""
    return components._run_ollama_list()


def list_installed_models() -> list[str]:
    """Return installed models using the patchable runner in this module."""
    return components.list_installed_models(runner=_run_ollama_list)


def load_runs() -> list[dict[str, Any]]:
    """Load saved runs using the patchable results path in this module."""
    return components.load_runs(path=RESULTS_PATH)


def summarize_run(run: Mapping[str, Any] | Any) -> dict[str, Any]:
    """Re-export the pure summary helper for compatibility."""
    return components.summarize_run(run)


def _list_registered_models() -> dict[str, Any]:
    """Expose the registry backend so tests can patch it."""
    from src.models import registry

    return registry.list_models()


def _test_hosted_connection(base_url: str, model: str, api_key: str | None) -> dict[str, Any]:
    """Expose the hosted backend so tests can patch it."""
    from src.models import hosted

    return hosted.test_connection(base_url, model, api_key)


def _import_model(
    file_bytes: bytes,
    filename: str,
    model_name: str,
) -> list[dict[str, str]]:
    """Expose the importer backend so tests can patch it."""
    from src.models import importer

    return importer.import_model(file_bytes, filename, model_name)


def _escape(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def _render_theme() -> None:
    st.html(theme.CSS)


def _render_header(runs: list[dict[str, Any]]) -> Mapping[str, Any] | None:
    labels = [components.run_selector_label(run) for run in runs] or ["No saved runs"]
    default_index = max(0, components.default_run_index(runs)) if runs else 0
    remembered = st.session_state.get("run_selector")
    if remembered not in labels:
        st.session_state["run_selector"] = labels[default_index]

    with st.container(horizontal=True, vertical_alignment="bottom"):
        st.html(theme.BRAND_TEMPLATE)
        selected_label = st.selectbox("Run", options=labels, key="run_selector")
        selected_index = labels.index(selected_label)
        selected_run = runs[selected_index] if runs and selected_index < len(runs) else None

        if selected_run is None:
            pill = "no run selected | judging status unknown"
        else:
            pill = (
                f"{components._text(selected_run.get('run_id')) or 'unknown run'} | "
                f"{components.run_size_label(selected_run)} | "
                f"{components.judging_label(selected_run)}"
            )
        st.html(theme.STATUS_PILL_TEMPLATE.format(label=_escape(pill)))
    return selected_run


def _render_kpis(run: Mapping[str, Any] | Any) -> None:
    tiles = "".join(
        theme.KPI_TILE_TEMPLATE.format(
            label=_escape(kpi["label"]),
            value=_escape(kpi["value"]),
            context=_escape(kpi["context"]),
        )
        for kpi in components.kpi_values(run)
    )
    st.html(theme.KPI_GRID_TEMPLATE.format(tiles=tiles))


def _show_chart(key: str, figure: Any, subtitle: str | None = None) -> None:
    meta = theme.CHART_META[key]
    st.subheader(meta["title"])
    st.caption(subtitle if subtitle is not None else meta["subtitle"])
    st.plotly_chart(
        figure,
        theme=None,
        width="stretch",
        config={"displaylogo": False},
        alt=meta["alt"],
    )


def _render_run_details_tab(run: Mapping[str, Any] | Any) -> None:
    if not isinstance(run, Mapping):
        st.info("No saved run is selected.")
        return

    records = run.get("records") if isinstance(run.get("records"), list) else []
    failure_total = components.failure_bucket_total(records)
    judge_buckets = components.judge_score_buckets(records)
    judge_total = components.judge_score_bucket_total(judge_buckets)
    task_total = len(records)
    chart_specs = [
        ("verdict_distribution", lambda: charts.verdict_distribution_chart(records), None),
        ("duration_by_category", lambda: charts.duration_by_category_chart(records), None),
        ("tool_usage", lambda: charts.tool_usage_chart(records), None),
        ("tool_rounds", lambda: charts.tool_rounds_chart(records), None),
        (
            "judge_scores",
            lambda: charts.judge_score_distribution_chart(records),
            f"Judge-score bucket total: {judge_total}/{task_total} tasks.",
        ),
        (
            "failure_breakdown",
            lambda: charts.failure_breakdown_chart(records),
            f"Failure bucket total: {failure_total}; records with an error_type, of {task_total} tasks.",
        ),
        ("retrieval_scatter", lambda: charts.retrieval_score_chart(records), None),
        ("run_timeline", lambda: charts.run_timeline_chart(records), None),
    ]

    for start in range(0, len(chart_specs), 2):
        left, right = st.columns(2)
        with left:
            key, builder, subtitle = chart_specs[start]
            _show_chart(key, builder(), subtitle)
        if start + 1 < len(chart_specs):
            with right:
                key, builder, subtitle = chart_specs[start + 1]
                _show_chart(key, builder(), subtitle)

    st.subheader("Tasks")
    st.dataframe(
        components.task_table_rows(run),
        width="stretch",
        alt="Per-task verdicts, durations, answers and recorded errors",
    )


def _render_ask_tab() -> None:
    st.header("Ask the agent", icon=":material/smart_toy:")
    st.session_state.setdefault("last_live_state", None)

    question = st.text_area(
        "Question",
        value="What is the status of order ORD-101?",
        key="ask_question",
        height=85,
    )
    models = list_installed_models()
    if DEFAULT_MODEL not in models:
        models.insert(0, DEFAULT_MODEL)
    model_name = st.selectbox(
        "Model",
        options=models,
        index=models.index(DEFAULT_MODEL),
        key="ask_model",
    )
    use_tools = st.toggle("Use tools", value=False, key="ask_use_tools")
    use_retrieval = st.toggle("Use retrieval", value=False, key="ask_use_retrieval")
    document_path = st.text_input(
        "Document path (optional)",
        value="",
        disabled=not use_retrieval,
        key="ask_document_path",
    )

    if st.button("Run", type="primary", key="ask_run"):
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
        st.session_state["last_live_state"] = state

    state = st.session_state.get("last_live_state")
    if not isinstance(state, Mapping):
        st.caption("Run a question to see the live answer, evidence and trace.")
        return

    st.subheader("Answer")
    answer = components._text(state.get("answer")) or "(no answer returned)"
    st.html(theme.ANSWER_PANEL_TEMPLATE.format(answer=_escape(answer)))
    st.badge(f"Model: {components._text(state.get('model_name')) or 'unknown'}")

    st.subheader("Retrieval evidence")
    st.caption(components.retrieval_caption(state))
    st.text_area(
        "Retrieved text",
        value=components._text(state.get("retrieved_text")) or "retrieval not used",
        height=120,
        disabled=True,
    )

    st.subheader("Agent trace")
    nodes = components.trace_nodes(state)
    if nodes:
        rendered = "".join(
            theme.TRACE_NODE_TEMPLATE.format(
                tone=_escape(node["tone"]),
                label=_escape(node["label"]),
                detail=_escape(node["detail"]),
            )
            for node in nodes
        )
        st.html(theme.TRACE_TEMPLATE.format(nodes=rendered))
    else:
        st.caption("No trace steps were recorded for this run.")

    with st.expander("Raw event JSON"):
        st.code(
            json.dumps(
                state.get("tool_events") or [],
                indent=2,
                ensure_ascii=False,
                default=str,
            ),
            language="json",
        )

    st.subheader("Judge verdict")
    st.caption("An ad hoc question has no expected fact, so the benchmark judge is not called.")
    st.code(components.verdict_caption(state))


def _render_model_lab_tab() -> None:
    st.header("Model lab", icon=":material/tune:")
    import os
    import tempfile
    from pathlib import Path

    from src.models.hosted import HostedClient
    from src.models.importer import import_model
    from src.models.registry import list_installed_models, register_hosted

    def refresh_models() -> None:
        try:
            st.session_state["installed_models_result"] = {
                "models": list_installed_models()
            }
        except Exception as exc:
            st.session_state["installed_models_result"] = {"error": str(exc)}

    if "installed_models_result" not in st.session_state:
        refresh_models()

    model_col, hosted_col = st.columns(2)
    with model_col:
        st.subheader("Installed models")
        st.button("Refresh models", on_click=refresh_models, key="refresh_models")
        result = st.session_state.get("installed_models_result") or {}
        rows = result.get("models") if isinstance(result, Mapping) else []
        if rows:
            st.dataframe(
                rows,
                width="stretch",
                alt="Installed Ollama models with name, size and modified date",
            )
        elif isinstance(result, Mapping) and result.get("error"):
            st.error(str(result["error"]))
        else:
            st.info("No Ollama models are installed.")

    with hosted_col:
        st.subheader("Hosted connection")
        st.caption("OpenAI-compatible hosted chat; tool calling is unsupported.")
        st.text("Provider: OpenAI-compatible hosted")
        st.text_input(
            "Base URL",
            value="",
            placeholder="https://api.example.com/v1",
            key="hosted_base_url",
        )
        st.text_input("Model name", value="", key="hosted_model_name")
        if "NARADA_HOSTED_API_KEY" not in st.session_state:
            st.session_state["NARADA_HOSTED_API_KEY"] = os.environ.get(
                "NARADA_HOSTED_API_KEY", ""
            )
        st.text_input(
            "API key",
            type="password",
            key="NARADA_HOSTED_API_KEY",
        )
        if st.button("Test connection", key="test_hosted_connection"):
            api_key = st.session_state.get("NARADA_HOSTED_API_KEY", "")
            if not api_key:
                st.error("no API key set: export NARADA_HOSTED_API_KEY")
            else:
                try:
                    hosted_client = HostedClient(
                        base_url=st.session_state.get("hosted_base_url", ""),
                        model_name=st.session_state.get("hosted_model_name", ""),
                        api_key=api_key,
                    )
                    connection_text = hosted_client.chat(
                        "Reply with a short connection confirmation."
                    )
                    register_hosted(st.session_state["hosted_model_name"])
                    st.success(connection_text)
                except Exception as exc:
                    st.error(str(exc))

    st.subheader("GGUF model import")
    uploaded_file = st.file_uploader(
        "Choose a GGUF model file",
        type=["gguf"],
        key="model_file_upload",
    )
    import_name = st.text_input(
        "Ollama model name",
        value="",
        placeholder="candidate-latest",
        key="import_model_name",
    )
    if st.button(
        "Import model",
        disabled=uploaded_file is None,
        help="Choose a GGUF file before importing." if uploaded_file is None else None,
        key="import_model_button",
    ):
        if uploaded_file is not None:
            suffix = Path(uploaded_file.name).suffix or ".gguf"
            temporary_path: str | None = None
            try:
                with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as handle:
                    handle.write(uploaded_file.getvalue())
                    temporary_path = handle.name
                stages = import_model(temporary_path, import_name)
                st.subheader("Import stages")
                for stage in stages:
                    stage_name = stage["stage"]
                    status = stage["status"]
                    label = f"{stage_name}: {status}"
                    if status == "passed":
                        st.success(label)
                    elif status == "failed":
                        st.error(label)
                    else:
                        st.warning(label)
                    detail = stage.get("detail")
                    if isinstance(detail, (dict, list)):
                        st.json(detail)
                    elif detail:
                        st.write(detail)
                    if stage.get("stdout"):
                        st.text("stdout")
                        st.code(stage["stdout"])
                    if stage.get("stderr"):
                        st.text("stderr")
                        st.code(stage["stderr"])
            finally:
                if temporary_path and os.path.exists(temporary_path):
                    os.unlink(temporary_path)


def _default_comparison_indices(runs: list[dict[str, Any]]) -> tuple[int, int]:
    """Prefer the newest full run of each distinct model."""
    selected: list[int] = []
    seen_models: set[str] = set()
    for index, run in enumerate(runs):
        if components.run_task_count(run) < FULL_COMPARISON_TASKS:
            continue
        model = components._text(run.get("model_name")) or "unknown model"
        if model in seen_models:
            continue
        seen_models.add(model)
        selected.append(index)
        if len(selected) == 2:
            return selected[0], selected[1]

    full_indices = [
        index
        for index, run in enumerate(runs)
        if components.run_task_count(run) >= components.MIN_FULL_RUN_TASKS
    ]
    if len(full_indices) >= 2:
        return full_indices[0], full_indices[1]
    if len(runs) < 2:
        return 0, 0
    return 0, 1


def _render_comparison_tab(runs: list[dict[str, Any]]) -> None:
    st.header("Comparison", icon=":material/compare_arrows:")
    if len(runs) < 2:
        st.info("At least two saved runs are required for comparison; the panel is disabled.")
        return

    labels = [components.run_selector_label(run) for run in runs]
    default_a, default_b = _default_comparison_indices(runs)
    for key, default_index in (("compare_first", default_a), ("compare_second", default_b)):
        remembered = st.session_state.get(key)
        if remembered not in labels:
            st.session_state[key] = labels[default_index]

    label_a = st.selectbox("First run", options=labels, key="compare_first")
    label_b = st.selectbox("Second run", options=labels, key="compare_second")
    run_a = runs[labels.index(label_a)]
    run_b = runs[labels.index(label_b)]
    run_id_a = components._text(run_a.get("run_id"))
    run_id_b = components._text(run_b.get("run_id"))
    if not run_id_a or not run_id_b:
        st.info("Both runs need a stored run id; the panel is disabled.")
        return

    comparison = compare_runs_by_id(run_id_a, run_id_b, results_path=RESULTS_PATH)
    if not comparison["shared_judged_ids"]:
        st.info("No tasks were judged in both selected runs; comparison panels are disabled.")
        return

    records_a = run_a.get("records") if isinstance(run_a.get("records"), list) else []
    records_b = run_b.get("records") if isinstance(run_b.get("records"), list) else []
    first = comparison["a"]
    second = comparison["b"]
    short_a = f"{first['model_name']} ({run_id_a})"
    short_b = f"{second['model_name']} ({run_id_b})"
    shared_count = comparison["shared_judged_count"]
    shared_word = "task" if shared_count == 1 else "tasks"
    shared_text = f"{shared_count} {shared_word} shared and judged in both runs"
    verified_sums = verify_shared_verdict_counts(comparison)
    radar_data = components.comparison_radar_data(records_a, records_b, short_a, short_b)
    radar_axes = radar_data["axes"]
    radar_notes = radar_data["notes"]
    radar_caption = "; ".join(
        f"{axis['label']} {short_a}={axis['a']:.1%}, {short_b}={axis['b']:.1%}"
        for axis in radar_axes
    )

    st.caption(f"Shared judged task count: {shared_count}.")
    st.caption(
        f"VERIFY shared verdict sum: first {first['correct']}+{first['incorrect']}+"
        f"{first['inconclusive']}={verified_sums['a']}/{shared_count}; "
        f"second {second['correct']}+{second['incorrect']}+"
        f"{second['inconclusive']}={verified_sums['b']}/{shared_count}."
    )
    st.caption(
        f"Radar axes ({len(radar_axes)} unique, no repeated first axis): {radar_caption}."
        + (f" {' '.join(radar_notes)}" if radar_notes else "")
    )
    st.caption(
        f"Decision split on shared tasks: first run {first['decided_by_rule']} rule / "
        f"{first['decided_by_judge']} judge; second run {second['decided_by_rule']} rule / "
        f"{second['decided_by_judge']} judge."
    )
    with st.container(border=True):
        st.subheader("Two-model report")
        st.dataframe(
            two_column_rows(comparison),
            hide_index=True,
            alt="Two-model comparison of shared judged tasks and decision provenance",
        )

    _show_chart(
        "comparison_verdicts",
        charts.comparison_verdict_chart(records_a, records_b, short_a, short_b),
        subtitle=f"All four verdict categories; {shared_text}.",
    )
    _show_chart(
        "comparison_radar",
        charts.comparison_radar_chart(records_a, records_b, short_a, short_b),
        subtitle=(
            f"Four distinct rates with non-zero denominators; {shared_text}."
            if not radar_notes
            else f"{' '.join(radar_notes)}; {shared_text}."
        ),
    )

    st.subheader("Written conclusion")
    for sentence in comparison["conclusion_sentences"]:
        st.markdown(sentence)
    churn_base_id = components._text(run_a.get("rejudged_from")) or run_id_a
    churn = compute_verdict_churn(churn_base_id, results_path=RESULTS_PATH)
    if churn["available"]:
        transition_counts = "; ".join(
            f"{transition['from_version']}→{transition['to_version']}: "
            f"{transition['moved_count']} tasks"
            for transition in churn["transitions"]
        )
        st.markdown(
            f"Across rubric versions {', '.join(churn['rubric_versions'])} "
            f"(runs {', '.join(churn['run_ids'])}), "
            f"adjacent transition counts were {transition_counts}; "
            f"{churn['moved_at_least_once']} task verdicts moved at least once; "
            f"{churn['moved_more_than_once']} moved in more than one transition."
        )
    else:
        st.markdown(f"Verdict churn is not available: {churn['reason']}.")
    st.caption("Rule-based from stored records; no model was called for this comparison.")


def main() -> None:
    st.set_page_config(page_title="NARADA — evidence dashboard", layout="wide")
    _render_theme()

    runs = components.newest_first_runs(load_runs())
    selected_run = _render_header(runs)
    _render_kpis(selected_run if selected_run is not None else {})

    ask_tab, details_tab, model_tab, comparison_tab = st.tabs(
        ["Ask the agent", "Run details", "Model lab", "Comparison"]
    )
    with ask_tab:
        _render_ask_tab()
    with details_tab:
        _render_run_details_tab(selected_run)
    with model_tab:
        _render_model_lab_tab()
    with comparison_tab:
        _render_comparison_tab(runs)


if __name__ == "__main__":
    main()
