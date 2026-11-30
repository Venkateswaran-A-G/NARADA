"""Pure Plotly chart builders for the NARADA dashboard.

Each builder returns a new figure. Empty inputs return a titled figure with no
traces and a designed annotation instead of an invented chart.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from typing import Any

import plotly.graph_objects as go

from src.ui import components

PAPER = "#0e1526"
PLOT = "#111a2e"
TEXT = "#e8edf5"
MUTED = "#a9b6cc"
GRID = "rgba(169,182,204,0.14)"
CYAN = "#6ee7f9"
VIOLET = "#a78bfa"
ROSE = "#fb7185"
AMBER = "#fbbf24"
TEAL = "#5eead4"
SLATE = "#94a3b8"

VERDICT_COLORS = {
    "correct": TEAL,
    "incorrect": ROSE,
    "inconclusive": AMBER,
    "not_judged": SLATE,
}
CATEGORY_COLORS = (CYAN, VIOLET, TEAL, AMBER, ROSE, SLATE)
FONT = "system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif"


def _new_figure(title: str, subtitle: str, height: int = 310) -> go.Figure:
    fig = go.Figure()
    fig.update_layout(
        title=dict(
            text=f"{title}<br>{subtitle}",
            x=0.02,
            xanchor="left",
            y=0.97,
            font=dict(size=15, color=TEXT, family=FONT),
        ),
        paper_bgcolor=PAPER,
        plot_bgcolor=PLOT,
        font=dict(color=TEXT, family=FONT, size=12),
        height=height,
        margin=dict(l=55, r=25, t=82, b=55),
        hoverlabel=dict(bgcolor=PLOT, font_color=TEXT),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=GRID, color=MUTED)
    fig.update_yaxes(
        showgrid=True,
        gridcolor=GRID,
        zeroline=False,
        linecolor=GRID,
        color=MUTED,
        automargin=True,
    )
    return fig


def _empty(fig: go.Figure, message: str) -> go.Figure:
    fig.add_annotation(
        text=message,
        x=0.5,
        y=0.48,
        xref="paper",
        yref="paper",
        showarrow=False,
        font=dict(color=MUTED, size=13, family=FONT),
        align="center",
    )
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return fig


def _color(index: int) -> str:
    return CATEGORY_COLORS[index % len(CATEGORY_COLORS)]


def verdict_distribution_chart(records: Sequence[Any] = ()) -> go.Figure:
    """Horizontal bar of correct, incorrect, inconclusive and not_judged counts."""
    records = list(records)
    fig = _new_figure(
        "Verdict distribution",
        "Judge verdict counts in the selected run, including not judged.",
    )
    if not records:
        return _empty(fig, "No tasks in this run.")

    counts = Counter(components._verdict(record) for record in records if isinstance(record, dict))
    labels = list(components.VERDICT_KEYS)
    values = [counts[label] for label in labels]
    fig.add_trace(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            marker_color=[VERDICT_COLORS[label] for label in labels],
            text=values,
            textposition="auto",
            hovertemplate="%{y}: %{x}<extra></extra>",
            name="verdicts",
        )
    )
    fig.update_xaxes(title_text="Tasks")
    fig.update_yaxes(autorange="reversed")
    return fig


def duration_by_category_chart(records: Sequence[Any] = ()) -> go.Figure:
    """Box plot of per-task durations in seconds, grouped by category."""
    records = list(records)
    fig = _new_figure(
        "Duration by category",
        "Per-task model duration in seconds, grouped by benchmark category.",
    )
    grouped: dict[str, list[float]] = {}
    for record in records:
        if not isinstance(record, dict):
            continue
        duration = components._number(record.get("duration_seconds"))
        if duration is None:
            continue
        category = components._text(record.get("category")) or "uncategorized"
        grouped.setdefault(category, []).append(duration)

    if not grouped:
        return _empty(fig, "No timed tasks in this run.")

    for index, (category, durations) in enumerate(sorted(grouped.items())):
        fig.add_trace(
            go.Box(
                y=durations,
                name=category,
                boxpoints="all",
                jitter=0.3,
                pointpos=0,
                marker_color=_color(index),
                line_color=_color(index),
                hovertemplate=f"{category}<br>%{{y:.2f}}s<extra></extra>",
            )
        )
    fig.update_yaxes(title_text="Seconds")
    return fig


def tool_usage_chart(records: Sequence[Any] = ()) -> go.Figure:
    """Bar chart of tool names counted from every tool event in the run."""
    records = list(records)
    fig = _new_figure(
        "Tool usage",
        "Count of every tool name found in tool_events across all tasks.",
    )
    counts = components.tool_usage_counts(records)
    if not counts:
        return _empty(fig, "No tool events were recorded in this run.")

    names = [row["tool"] for row in counts]
    values = [row["count"] for row in counts]
    fig.add_trace(
        go.Bar(
            x=values,
            y=names,
            orientation="h",
            marker_color=CYAN,
            text=values,
            textposition="auto",
            hovertemplate="%{y}: %{x} events<extra></extra>",
            name="tool events",
        )
    )
    fig.update_xaxes(title_text="Events")
    fig.update_yaxes(autorange="reversed")
    return fig


def tool_rounds_chart(records: Sequence[Any] = ()) -> go.Figure:
    """Bar chart of task counts by highest tool round, bucketed 0 through 3."""
    records = list(records)
    fig = _new_figure(
        "Tool rounds",
        "Number of tasks that needed zero, one, two or three tool rounds.",
    )
    if not records:
        return _empty(fig, "No tasks in this run.")

    counts = components.tool_round_counts(records)
    fig.add_trace(
        go.Bar(
            x=[str(round_number) for round_number in range(4)],
            y=[counts[round_number] for round_number in range(4)],
            marker_color=[SLATE, CYAN, VIOLET, AMBER],
            text=[counts[round_number] for round_number in range(4)],
            textposition="auto",
            hovertemplate="Round %{x}: %{y} tasks<extra></extra>",
            name="tasks",
        )
    )
    fig.update_xaxes(title_text="Tool rounds")
    fig.update_yaxes(title_text="Tasks")
    return fig


def judge_score_distribution_chart(records: Sequence[Any] = ()) -> go.Figure:
    """Histogram of numeric judge scores from judged tasks only."""
    records = list(records)
    fig = _new_figure(
        "Judge score distribution",
        "Judge scores from judged tasks only, in 0.1 buckets.",
    )
    scores = components.judge_scores(records)
    if not scores:
        return _empty(fig, "No judged tasks with scores in this run.")

    fig.add_trace(
        go.Histogram(
            x=scores,
            xbins=dict(size=0.1),
            marker_color=VIOLET,
            hovertemplate="Score %{x:.1f}: %{y} tasks<extra></extra>",
            name="judged tasks",
        )
    )
    fig.update_xaxes(title_text="Judge score", range=[-0.05, 1.05], dtick=0.1)
    fig.update_yaxes(title_text="Tasks")
    return fig


def failure_breakdown_chart(records: Sequence[Any] = ()) -> go.Figure:
    """Bar chart of error_type counts recorded on failed tasks."""
    records = list(records)
    fig = _new_figure(
        "Failure breakdown",
        "Count of recorded error types for failed tasks in this run.",
    )
    counts = components.error_type_counts(records)
    if not counts:
        return _empty(fig, "No failures were recorded in this run.")

    names = [row["error_type"] for row in counts]
    values = [row["count"] for row in counts]
    fig.add_trace(
        go.Bar(
            x=values,
            y=names,
            orientation="h",
            marker_color=ROSE,
            text=values,
            textposition="auto",
            hovertemplate="%{y}: %{x}<extra></extra>",
            name="failures",
        )
    )
    fig.update_xaxes(title_text="Failures")
    fig.update_yaxes(autorange="reversed")
    return fig


def retrieval_score_chart(records: Sequence[Any] = ()) -> go.Figure:
    """Scatter of retrieval score against verdict for tasks where retrieval ran."""
    records = list(records)
    fig = _new_figure(
        "Retrieval score by verdict",
        "Retrieval scores plotted against verdict for tasks where retrieval ran.",
    )
    points = components.retrieval_points(records)
    if not points:
        return _empty(fig, "No records in this run used retrieval.")

    verdicts = list(components.VERDICT_KEYS) + ["unknown"]
    seen = {point["verdict"] for point in points}
    for verdict in verdicts:
        subset = [point for point in points if point["verdict"] == verdict]
        if not subset:
            continue
        fig.add_trace(
            go.Scatter(
                x=[point["verdict"] for point in subset],
                y=[point["score"] for point in subset],
                mode="markers",
                marker=dict(
                    color=VERDICT_COLORS.get(verdict, SLATE),
                    size=10,
                    opacity=0.78,
                    line=dict(color=PAPER, width=1),
                ),
                name=verdict,
                hovertemplate="%{x}<br>score %{y:.4f}<extra></extra>",
            )
        )
    fig.update_xaxes(
        title_text="Verdict",
        categoryorder="array",
        categoryarray=[verdict for verdict in verdicts if verdict in seen],
    )
    fig.update_yaxes(title_text="Retrieval score")
    return fig


def run_timeline_chart(records: Sequence[Any] = ()) -> go.Figure:
    """Thin per-task marks in task_id order, coloured by recorded status."""
    records = list(records)
    fig = _new_figure(
        "Run timeline",
        "One mark per task in task_id order, coloured by recorded status.",
        height=260,
    )
    points = components.timeline_points(records)
    if not points:
        return _empty(fig, "No tasks in this run.")

    task_ids = [point["task_id"] for point in points]
    statuses = sorted({point["status"] for point in points})
    for status in statuses:
        indices = [index for index, point in enumerate(points) if point["status"] == status]
        fig.add_trace(
            go.Scatter(
                x=[task_ids[index] for index in indices],
                y=[0] * len(indices),
                mode="markers",
                marker=dict(
                    symbol="line-ew",
                    size=14,
                    color=components.STATUS_COLORS.get(status, components.UNKNOWN_STATUS_COLOR),
                    line=dict(width=4),
                ),
                name=status,
                customdata=[status] * len(indices),
                hovertemplate="%{x}<br>%{customdata}<extra></extra>",
            )
        )
    fig.update_xaxes(title_text="Task", tickangle=-45, tickfont=dict(size=9))
    fig.update_yaxes(visible=False)
    fig.update_layout(margin=dict(l=35, r=20, t=82, b=95))
    return fig


def comparison_verdict_chart(
    records_a: Sequence[Any] = (),
    records_b: Sequence[Any] = (),
    label_a: str = "Run A",
    label_b: str = "Run B",
) -> go.Figure:
    """Grouped bar of verdict counts from two selected runs."""
    records_a = list(records_a)
    records_b = list(records_b)
    fig = _new_figure(
        "Verdict counts by run",
        "Grouped verdict counts taken from the two selected runs.",
    )
    if not records_a and not records_b:
        return _empty(fig, "Select two saved runs to compare.")

    def counts(records: list[Any]) -> Counter[str]:
        return Counter(
            components._verdict(record)
            for record in records
            if isinstance(record, dict)
        )

    count_a = counts(records_a)
    count_b = counts(records_b)
    labels = list(components.VERDICT_KEYS)
    fig.add_trace(
        go.Bar(
            x=labels,
            y=[count_a[label] for label in labels],
            name=label_a,
            marker_color=CYAN,
            hovertemplate=f"{label_a}<br>%{{x}}: %{{y}}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            x=labels,
            y=[count_b[label] for label in labels],
            name=label_b,
            marker_color=VIOLET,
            hovertemplate=f"{label_b}<br>%{{x}}: %{{y}}<extra></extra>",
        )
    )
    fig.update_layout(barmode="group")
    fig.update_yaxes(title_text="Tasks")
    return fig


def comparison_radar_chart(
    records_a: Sequence[Any] = (),
    records_b: Sequence[Any] = (),
    label_a: str = "Run A",
    label_b: str = "Run B",
) -> go.Figure:
    """Radar of correct, tool-use, grounded and failure rates for shared tasks."""
    records_a = list(records_a)
    records_b = list(records_b)
    fig = _new_figure(
        "Run profile comparison",
        "Correct, tool-use, grounded and failure rates for shared tasks.",
        height=380,
    )
    comparison = components.compare_runs(
        {"records": records_a},
        {"records": records_b},
        label_a=label_a,
        label_b=label_b,
    )
    if not comparison["common_judged"] and not comparison["common_completed"]:
        return _empty(fig, "The two runs have no shared completed tasks.")

    dimensions = list(components.COMPARISON_DIMENSIONS)
    theta = [name for name, _ in dimensions] + [dimensions[0][0]]
    for side, color in (("a", CYAN), ("b", VIOLET)):
        values = [comparison["rates"][side][key] for _, key in dimensions]
        if all(value is None for value in values):
            continue
        fig.add_trace(
            go.Scatterpolar(
                r=values + [values[0]],
                theta=theta,
                fill="toself",
                line=dict(color=color, width=2),
                marker=dict(color=color, size=5),
                name=comparison[f"label_{side}"],
                hovertemplate="%{theta}: %{r:.1%}<extra></extra>",
            )
        )

    if not fig.data:
        return _empty(fig, "No comparable rates were recorded in both runs.")

    fig.update_layout(
        polar=dict(
            bgcolor=PLOT,
            radialaxis=dict(visible=True, range=[0, 1], tickfont=dict(size=10, color=MUTED)),
            angularaxis=dict(tickfont=dict(size=11, color=TEXT)),
        )
    )
    return fig
