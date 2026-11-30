"""CSS and layout constants for the NARADA dashboard.

This module is intentionally free of Streamlit imports so it can be imported
without starting a Streamlit runtime.
"""

from __future__ import annotations

CSS = """
<style>
:root {
  --narada-bg: #080d18;
  --narada-surface: #111a2e;
  --narada-surface-2: #0d1425;
  --narada-text: #e8edf5;
  --narada-muted: #a9b6cc;
  --narada-cyan: #6ee7f9;
  --narada-violet: #a78bfa;
  --narada-rose: #fb7185;
  --narada-amber: #fbbf24;
  --narada-teal: #5eead4;
  --narada-mono: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
  --narada-sans: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}

html, body, [data-testid="stAppViewContainer"] {
  background: var(--narada-bg);
  color: var(--narada-text);
  font-family: var(--narada-sans);
}

[data-testid="stAppViewContainer"] h1,
[data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3 {
  color: var(--narada-text);
}

.narada-brand {
  font-size: 1.45rem;
  font-weight: 750;
  letter-spacing: 0.14em;
  color: var(--narada-cyan);
  text-shadow: 0 0 18px rgba(110, 231, 249, 0.28);
  padding-bottom: 0.35rem;
}

.narada-status-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.45rem 0.8rem;
  border-radius: 999px;
  background: linear-gradient(135deg, rgba(110, 231, 249, 0.16), rgba(167, 139, 250, 0.16));
  border: 1px solid rgba(110, 231, 249, 0.42);
  color: var(--narada-text);
  font-size: 0.82rem;
  white-space: nowrap;
}

.narada-pulse {
  width: 0.55rem;
  height: 0.55rem;
  border-radius: 50%;
  background: var(--narada-cyan);
  box-shadow: 0 0 10px rgba(110, 231, 249, 0.8);
  animation: narada-pulse 2.2s ease-in-out infinite;
}

@keyframes narada-pulse {
  0%, 100% { opacity: 0.55; transform: scale(0.85); }
  50% { opacity: 1; transform: scale(1.15); }
}

.narada-kpi-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 1rem;
  margin: 1.1rem 0 1.5rem;
}

.narada-kpi,
.narada-panel,
.narada-stage,
.narada-trace-node,
.narada-answer-panel {
  background: linear-gradient(var(--narada-surface), var(--narada-surface)) padding-box,
              linear-gradient(135deg, rgba(110, 231, 249, 0.68), rgba(167, 139, 250, 0.68)) border-box;
  border: 1px solid transparent;
  border-radius: 16px;
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.24);
  transition: box-shadow 160ms ease, transform 160ms ease;
}

.narada-kpi:hover,
.narada-panel:hover,
.narada-stage:hover,
.narada-trace-node:hover,
.narada-answer-panel:hover {
  box-shadow: 0 0 0 1px rgba(110, 231, 249, 0.24),
              0 14px 36px rgba(110, 231, 249, 0.13),
              0 14px 36px rgba(167, 139, 250, 0.10);
  transform: translateY(-1px);
}

.narada-kpi {
  padding: 1.15rem 1.25rem;
  min-height: 7.4rem;
}

.narada-kpi-label {
  text-transform: uppercase;
  letter-spacing: 0.14em;
  font-size: 0.68rem;
  font-weight: 700;
  color: var(--narada-muted);
}

.narada-kpi-value {
  font-family: var(--narada-mono);
  font-variant-numeric: tabular-nums;
  font-size: 1.9rem;
  font-weight: 700;
  line-height: 1.25;
  margin: 0.55rem 0 0.3rem;
  color: var(--narada-text);
}

.narada-kpi-context {
  font-size: 0.8rem;
  color: var(--narada-muted);
}

.narada-answer-panel {
  padding: 1.2rem 1.35rem;
  margin: 0.6rem 0 1rem;
}

.narada-answer-text {
  white-space: pre-wrap;
  line-height: 1.6;
  margin-top: 0.6rem;
  color: var(--narada-text);
}

.narada-trace {
  display: flex;
  flex-wrap: wrap;
  align-items: stretch;
  gap: 0.65rem;
  margin: 0.8rem 0 1rem;
}

.narada-trace-node {
  flex: 1 1 10.5rem;
  min-width: 9rem;
  padding: 0.9rem 1rem;
  background: linear-gradient(var(--narada-surface-2), var(--narada-surface-2)) padding-box,
              linear-gradient(135deg, rgba(110, 231, 249, 0.5), rgba(167, 139, 250, 0.5)) border-box;
  border-radius: 13px;
}

.narada-trace-label {
  font-size: 0.82rem;
  font-weight: 700;
  color: var(--narada-cyan);
  margin-bottom: 0.35rem;
}

.narada-trace-detail {
  font-size: 0.78rem;
  line-height: 1.45;
  color: var(--narada-text);
  overflow-wrap: anywhere;
}

.narada-tone-error .narada-trace-label { color: var(--narada-rose); }
.narada-tone-final .narada-trace-label { color: var(--narada-teal); }
.narada-tone-tool .narada-trace-label { color: var(--narada-violet); }

.narada-stage-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0.75rem;
  margin-top: 0.8rem;
}

.narada-stage {
  padding: 0.95rem 1rem;
  min-height: 7rem;
  background: linear-gradient(var(--narada-surface-2), var(--narada-surface-2)) padding-box,
              linear-gradient(135deg, rgba(110, 231, 249, 0.45), rgba(167, 139, 250, 0.45)) border-box;
  border-radius: 13px;
}

.narada-stage-error,
.narada-stage-failed { border-image: linear-gradient(135deg, var(--narada-rose), var(--narada-amber)) 1; }
.narada-stage-not_supported,
.narada-stage-notimplemented { border-image: linear-gradient(135deg, var(--narada-amber), var(--narada-violet)) 1; }

.narada-panel {
  padding: 1rem 1.15rem;
  margin-bottom: 0.9rem;
  background: linear-gradient(var(--narada-surface-2), var(--narada-surface-2)) padding-box,
              linear-gradient(135deg, rgba(110, 231, 249, 0.42), rgba(167, 139, 250, 0.42)) border-box;
}

@media (max-width: 900px) {
  .narada-kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .narada-stage-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
</style>
"""

BRAND_TEMPLATE = '<div class="narada-brand">NARADA</div>'

STATUS_PILL_TEMPLATE = (
    '<span class="narada-status-pill">'
    '<span class="narada-pulse"></span>{label}'
    '</span>'
)

KPI_TILE_TEMPLATE = (
    '<div class="narada-kpi">'
    '<div class="narada-kpi-label">{label}</div>'
    '<div class="narada-kpi-value">{value}</div>'
    '<div class="narada-kpi-context">{context}</div>'
    '</div>'
)

KPI_GRID_TEMPLATE = '<div class="narada-kpi-grid">{tiles}</div>'

ANSWER_PANEL_TEMPLATE = (
    '<div class="narada-answer-panel">'
    '<div class="narada-kpi-label">Answer</div>'
    '<div class="narada-answer-text">{answer}</div>'
    '</div>'
)

TRACE_TEMPLATE = '<div class="narada-trace">{nodes}</div>'

TRACE_NODE_TEMPLATE = (
    '<div class="narada-trace-node narada-tone-{tone}">'
    '<div class="narada-trace-label">{label}</div>'
    '<div class="narada-trace-detail">{detail}</div>'
    '</div>'
)

STAGE_TEMPLATE = (
    '<div class="narada-stage narada-stage-{state}">'
    '<div class="narada-kpi-label">{name}</div>'
    '<div>{detail}</div>'
    '</div>'
)

PANEL_TEMPLATE = '<div class="narada-panel">{body}</div>'

CHART_META = {
    "verdict_distribution": {
        "title": "Verdict distribution",
        "subtitle": "Judge verdict counts recorded for this run, including not judged.",
        "alt": "Horizontal bar chart of verdict counts for the selected run",
    },
    "duration_by_category": {
        "title": "Duration by category",
        "subtitle": "Per-task model duration in seconds, grouped by benchmark category.",
        "alt": "Box chart of task durations grouped by category",
    },
    "tool_usage": {
        "title": "Tool usage",
        "subtitle": "Count of every tool name found in tool_events across all tasks.",
        "alt": "Bar chart of tool-event counts by tool name",
    },
    "tool_rounds": {
        "title": "Tool rounds",
        "subtitle": "Number of tasks that needed zero, one, two or three tool rounds.",
        "alt": "Bar chart of tasks by tool rounds",
    },
    "judge_scores": {
        "title": "Judge score distribution",
        "subtitle": "Every task in one score bucket, with missing scores shown explicitly.",
        "alt": "Bar chart of judge-score buckets for every task in the selected run",
    },
    "failure_breakdown": {
        "title": "Failure breakdown",
        "subtitle": "Count of recorded error types; records with no error type are excluded.",
        "alt": "Bar chart of failure counts by non-null error type",
    },
    "retrieval_scatter": {
        "title": "Retrieval score by verdict",
        "subtitle": "Retrieval scores plotted against verdict for tasks where retrieval ran.",
        "alt": "Scatter chart of retrieval scores by verdict",
    },
    "run_timeline": {
        "title": "Run timeline",
        "subtitle": "One mark per task in task_id order, coloured by recorded status.",
        "alt": "Timeline strip of task statuses in task order",
    },
    "comparison_verdicts": {
        "title": "Verdict counts by run",
        "subtitle": "Grouped verdict counts taken from the two selected runs.",
        "alt": "Grouped bar chart comparing verdict counts across two runs",
    },
    "comparison_radar": {
        "title": "Run profile comparison",
        "subtitle": "Four distinct rates with non-zero denominators in both runs.",
        "alt": "Radar chart comparing four distinct rates across two runs",
    },
}
