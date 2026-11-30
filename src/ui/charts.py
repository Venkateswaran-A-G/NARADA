"""Pure Plotly chart builders for the NARADA dashboard.

Each builder returns a new figure. Titles and subtitles belong to the
Streamlit panel; figures hold data marks only. Empty inputs return a figure
with no traces, no axes and a single centred message.
"""

from __future__ import annotations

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
FAILURE_COLORS = {
    "MissingAnswerError": ROSE,
    "FileNotFoundError": AMBER,
    "TimeoutError": VIOLET,
    "Other": SLATE,
}
CATEGORY_COLORS = (CYAN, VIOLET, TEAL, AMBER, ROSE, SLATE)
FONT = "system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif"


def _new_figure(height: int = 310) -> go.Figure:
    """Create a themed figure without a chart title or duplicate annotation."""
    fig = go.Figure()
    fig.update_layout(
        paper_bgcolor=PAPER,
        plot_bgcolor=PLOT,
        font=dict(color=TEXT, family=FONT, size=12),
        height=height,
        margin=dict(l=55, r=25, t=24, b=55),
        hoverlabel=dict(bgcolor=PLOT, font_color=TEXT),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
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
    """Show only a centred message: no traces, axes, grid lines or legend."""
    fig.data = []
    fig.add_annotation(
        text=message,
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        font=dict(color=MUTED, size=13, family=FONT),
        align="center",
    )
    fig.update_xaxes(
        visible=False,
        showgrid=False,
        zeroline=False,
        showticklabels=False,
        title_text=None,
    )
    fig.update_yaxes(
        visible=False,
        showgrid=False,
        zeroline=False,
        showticklabels=False,
        title_text=None,
    )
    fig.update_layout(
        height=220,
        margin=dict(l=20, r=20, t=20, b=20),
        showlegend=False,
    )
    return fig


def _color(index: int) -> str:
    return CATEGORY_COLORS[index % len(CATEGORY_COLORS)]


def verdict_distribution_chart(records: Sequence[Any] = ()) -> go.Figure:
    """Horizontal bar of correct, incorrect, inconclusive and not_judged counts."""
    records = list(records)
    fig = _new_figure()
    if not any(isinstance(record, dict) for record in records):
        return _empty(fig, "No tasks in this run.")

    counts = components.verdict_category_counts(records)
    labels = list(counts)
    values = [counts[label] for label in labels]
    fig.add_trace(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            marker=dict(
                color=[VERDICT_COLORS[label] for label in labels],
                line=dict(color=[VERDICT_COLORS[label] for label in labels], width=1),
            ),
            text=[str(value) for value in values],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{y}: %{x}<extra></extra>",
            name="verdicts",
        )
    )
    fig.update_xaxes(title_text="Tasks", rangemode="tozero")
    fig.update_yaxes(autorange="reversed", tickfont=dict(size=11))
    return fig


def duration_by_category_chart(records: Sequence[Any] = ()) -> go.Figure:
    """Box plot of per-task durations in seconds, grouped by category."""
    records = list(records)
    fig = _new_figure()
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
    fig = _new_figure()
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
    fig = _new_figure()
    if not any(isinstance(record, dict) for record in records):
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
    """Bar of score buckets for every task, with one explicit no-score bucket."""
    records = list(records)
    fig = _new_figure()
    buckets = components.judge_score_buckets(records)
    if not records or not buckets:
        return _empty(fig, "No tasks in this run.")

    labels = [bucket["label"] for bucket in buckets]
    values = [bucket["count"] for bucket in buckets]
    colors = [
        AMBER if label == components.NO_SCORE_BUCKET else VIOLET for label in labels
    ]
    fig.add_trace(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            marker=dict(color=colors, line=dict(color=colors, width=1)),
            text=[str(value) for value in values],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{y}: %{x} tasks<extra></extra>",
            name="score buckets",
        )
    )
    fig.update_xaxes(title_text="Tasks", rangemode="tozero")
    fig.update_yaxes(
        type="category",
        categoryorder="array",
        categoryarray=labels,
        autorange="reversed",
        tickfont=dict(size=9),
    )
    fig.update_layout(margin=dict(l=230, r=25, t=24, b=55))
    return fig


def failure_breakdown_chart(records: Sequence[Any] = ()) -> go.Figure:
    """Horizontal bar of failure categories, empty when no error_type is stored."""
    records = list(records)
    fig = _new_figure()
    counts = components.failure_category_counts(records)
    if components.failure_bucket_total(records) == 0:
        return _empty(fig, "No failed tasks in this run.")

    names = list(counts)
    values = [counts[name] for name in names]
    fig.add_trace(
        go.Bar(
            x=values,
            y=names,
            orientation="h",
            marker=dict(
                color=[FAILURE_COLORS[name] for name in names],
                line=dict(color=[FAILURE_COLORS[name] for name in names], width=1),
            ),
            text=[str(value) for value in values],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{y}: %{x}<extra></extra>",
            name="failures",
        )
    )
    fig.update_xaxes(title_text="Failures", rangemode="tozero")
    fig.update_yaxes(autorange="reversed", tickfont=dict(size=11))
    return fig


def retrieval_score_chart(records: Sequence[Any] = ()) -> go.Figure:
    """Scatter of retrieval score against verdict for tasks where retrieval ran."""
    records = list(records)
    fig = _new_figure()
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
    """One mark per stored task in task_id order, coloured by recorded status."""
    records = list(records)
    fig = _new_figure(height=260)
    points = components.timeline_points(records)
    if not points:
        return _empty(fig, "No tasks in this run.")

    task_ids = [point["task_id"] for point in points]
    positions = list(range(len(points)))
    statuses = sorted({point["status"] for point in points})
    for status in statuses:
        indices = [index for index, point in enumerate(points) if point["status"] == status]
        fig.add_trace(
            go.Scatter(
                x=[positions[index] for index in indices],
                y=[0] * len(indices),
                mode="markers",
                marker=dict(
                    symbol="line-ew",
                    size=14,
                    color=components.STATUS_COLORS.get(status, components.UNKNOWN_STATUS_COLOR),
                    line=dict(width=4),
                ),
                name=status,
                customdata=[[task_ids[index], status] for index in indices],
                hovertemplate="%{customdata[0]}<br>%{customdata[1]}<extra></extra>",
            )
        )

    tick_step = max(1, (len(points) + 11) // 12)
    tick_positions = list(range(0, len(points), tick_step))
    if tick_positions[-1] != positions[-1]:
        tick_positions.append(positions[-1])
    fig.update_xaxes(
        title_text="Task (task_id order)",
        tickmode="array",
        tickvals=tick_positions,
        ticktext=[task_ids[index] for index in tick_positions],
        tickangle=-45,
        tickfont=dict(size=9),
    )
    fig.update_yaxes(visible=False, showgrid=False)
    fig.update_layout(margin=dict(l=35, r=20, t=34, b=95), showlegend=True)
    return fig


def comparison_verdict_chart(
    records_a: Sequence[Any] = (),
    records_b: Sequence[Any] = (),
    label_a: str = "Run A",
    label_b: str = "Run B",
) -> go.Figure:
    """Grouped horizontal bars of all fixed verdict counts from two runs."""
    records_a = list(records_a)
    records_b = list(records_b)
    fig = _new_figure()
    if not records_a and not records_b:
        return _empty(fig, "Select two saved runs to compare.")

    count_a = components.verdict_category_counts(records_a)
    count_b = components.verdict_category_counts(records_b)
    labels = list(count_a)
    for index, (label, counts, color) in enumerate(
        ((label_a, count_a, CYAN), (label_b, count_b, VIOLET))
    ):
        values = [counts[name] for name in labels]
        fig.add_trace(
            go.Bar(
                x=values,
                y=labels,
                orientation="h",
                name=label,
                marker=dict(color=color, line=dict(color=color, width=1)),
                text=[str(value) for value in values],
                textposition="outside",
                cliponaxis=False,
                hovertemplate=f"{label}<br>%{{y}}: %{{x}}<extra></extra>",
                offsetgroup=index,
            )
        )
    fig.update_layout(barmode="group")
    fig.update_xaxes(title_text="Tasks", rangemode="tozero")
    fig.update_yaxes(autorange="reversed", tickfont=dict(size=11))
    return fig


def comparison_radar_chart(
    records_a: Sequence[Any] = (),
    records_b: Sequence[Any] = (),
    label_a: str = "Run A",
    label_b: str = "Run B",
) -> go.Figure:
    """Radar of four distinct rates with non-zero denominators in both runs."""
    records_a = list(records_a)
    records_b = list(records_b)
    fig = _new_figure(height=380)
    comparison = components.compare_runs(
        {"records": records_a},
        {"records": records_b},
        label_a=label_a,
        label_b=label_b,
    )
    if not comparison["common_judged"] and not comparison["common_completed"]:
        return _empty(fig, "No tasks were shared and judged in both runs.")

    sections = components.radar_sections(comparison)
    axes = sections["axes"]
    if not axes:
        return _empty(fig, "No comparable rates were recorded in both runs.")

    theta = [axis["label"] for axis in axes]
    for side, color in (("a", CYAN), ("b", VIOLET)):
        values = [axis[side] for axis in axes]
        fig.add_trace(
            go.Scatterpolar(
                r=values,
                theta=theta,
                fill="toself",
                line=dict(color=color, width=2),
                marker=dict(color=color, size=5),
                name=comparison[f"label_{side}"],
                hovertemplate="%{theta}: %{r:.1%}<extra></extra>",
            )
        )

    fig.update_layout(
        polar=dict(
            bgcolor=PLOT,
            radialaxis=dict(visible=True, range=[0, 1], tickfont=dict(size=10, color=MUTED)),
            angularaxis=dict(tickfont=dict(size=11, color=TEXT)),
        )
    )
    return fig
