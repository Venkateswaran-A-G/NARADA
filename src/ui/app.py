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

from src.evaluator.comparison import compare_runs_by_id, two_column_rows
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
    chart_specs = [
        ("verdict_distribution", lambda: charts.verdict_distribution_chart(records)),
        ("duration_by_category", lambda: charts.duration_by_category_chart(records)),
        ("tool_usage", lambda: charts.tool_usage_chart(records)),
        ("tool_rounds", lambda: charts.tool_rounds_chart(records)),
        ("judge_scores", lambda: charts.judge_score_distribution_chart(records)),
        ("failure_breakdown", lambda: charts.failure_breakdown_chart(records)),
        ("retrieval_scatter", lambda: charts.retrieval_score_chart(records)),
        ("run_timeline", lambda: charts.run_timeline_chart(records)),
    ]

    for start in range(0, len(chart_specs), 2):
        left, right = st.columns(2)
        with left:
            key, builder = chart_specs[start]
            _show_chart(key, builder())
        if start + 1 < len(chart_specs):
            with right:
                key, builder = chart_specs[start + 1]
                _show_chart(key, builder())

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

    def refresh_models() -> None:
        st.session_state["installed_models_result"] = _list_registered_models()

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
            st.caption("No Ollama models were listed.")

    with hosted_col:
        st.subheader("Hosted connection")
        st.caption(
            "OpenAI-compatible endpoint. The API key is masked and is only passed "
            "in memory to the request."
        )
        st.text_input(
            "Provider",
            value="OpenAI-compatible",
            key="hosted_provider",
        )
        base_url = st.text_input(
            "Base URL",
            value="",
            placeholder="https://api.example.com/v1",
            key="hosted_base_url",
        )
        hosted_model = st.text_input("Model name", value="", key="hosted_model_name")
        api_key = st.text_input("API key", value="", type="password")

        if st.button("Test connection", key="test_hosted_connection"):
            try:
                hosted_result = _test_hosted_connection(base_url, hosted_model, api_key)
            except Exception as exc:
                hosted_result = {
                    "ok": False,
                    "error_type": "unexpected_error",
                    "error_message": f"Hosted test failed ({type(exc).__name__}).",
                }
            st.session_state["hosted_result"] = hosted_result

        saved_result = st.session_state.get("hosted_result")
        if saved_result is not None:
            message = components.hosted_result_message(saved_result)
            if isinstance(saved_result, Mapping) and saved_result.get("ok") is True:
                st.success(message)
            else:
                st.error(message)

    st.subheader("Model file upload")
    st.caption(
        "Accepted extensions: .gguf and .safetensors. A .gguf file must begin with "
        "GGUF magic bytes. Safetensors files require conversion to GGUF; conversion "
        "is not supported in this version."
    )
    uploaded = st.file_uploader("Choose a model file", type=None, key="model_file_upload")
    if uploaded is None:
        st.caption("No file selected.")
        return

    payload = uploaded.getvalue()
    import_name = st.text_input(
        "Ollama model name",
        value="",
        placeholder="candidate:latest",
        key="import_model_name",
    )
    st.write(f"Filename: {uploaded.name}")
    st.write(f"Size: {len(payload):,} bytes")

    if st.button("Import model", key="import_model_button"):
        if not import_name.strip():
            st.error("Enter an Ollama model name before importing.")
        else:
            with st.spinner("Importing model..."):
                stages = _import_model(payload, uploaded.name, import_name.strip())
            st.session_state["import_result"] = {
                "filename": uploaded.name,
                "size_bytes": len(payload),
                "model_name": import_name.strip(),
                "stages": stages,
            }

    saved_import = st.session_state.get("import_result")
    if not isinstance(saved_import, Mapping) or not saved_import.get("stages"):
        return

    stage_views = components.import_stage_views(saved_import["stages"])
    stages_html = "".join(
        theme.STAGE_TEMPLATE.format(
            name=_escape(stage["name"]),
            detail=_escape(stage["detail"]),
            state=_escape(stage["state"]),
        )
        for stage in stage_views
    )
    st.html(f'<div class="narada-stage-grid">{stages_html}</div>')

    statuses = [stage["state"] for stage in stage_views]
    if "failed" in statuses:
        st.error("Import failed; no partial files were kept.")
    elif "not_supported" in statuses:
        st.warning("This format cannot be registered in this version.")
    else:
        st.success(
            f"Imported {saved_import.get('model_name')} and verified it with ollama list."
        )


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

    st.caption(f"Shared judged task count: {shared_count}.")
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
        subtitle=f"Correct, tool-use, grounded and failure rates; {shared_text}.",
    )

    st.subheader("Written conclusion")
    for sentence in comparison["conclusion_sentences"]:
        st.markdown(sentence)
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
