# NARADA — Audit Log

Purpose: every change made to this project is recorded here, in order, with evidence. If a claim is not in this file with a command and its output, it did not happen.

Rules for this file:

1. One entry per task, appended in order. Never rewrite an old entry.
2. Every entry records: what was asked, what changed, what was run, what the output was, what is still unproven.
3. Test counts are required. The word "OK" without a count is not evidence.
4. Failed commands are recorded with their error text, not hidden.
5. No secrets, no `.env` values, no virtual-environment paths in this file.
6. If no tracked file changed, write "No files changed".

---

## Entry standard

Each entry must contain these fields, in this order:

| Field | Content |
|---|---|
| Entry ID | `AUD-000`, `AUD-001`, … |
| Date and time | Asia/Kolkata |
| Task name | Short, in plain words |
| Prompt summary | One line describing what was requested |
| Files created | Full relative paths |
| Files modified | Full relative paths |
| Files deleted | Full relative paths |
| Commands run | Exact commands, in order |
| Test results | Suite name, test count, pass or fail |
| Evidence | One real output sample (a record, a score, a log line) |
| Decisions taken | Design choices and the reason |
| Known gaps | What this task deliberately did not do |
| Unproven claims | What a reader must not conclude |
| Next step | The next task |
| Commit message | Exact text, or "No files changed" |

---

## AUD-000 — Baseline audit

**Date and time:** (to be filled)
**Task name:** Understand the repository before changing it
**Prompt summary:** Read the current code, run the existing tests, report the true state.
**Branch and commit:** (to be filled)
**Files created:** `docs/AUDIT_LOG.md`
**Files modified:** none
**Files deleted:** none

**Commands run:**

1.
2.
3.

**Test results:**

| Suite | Tests run | Result |
|---|---|---|
| `test_model_selection.py` | | |
| `test_agent_retrieval.py` | | |
| `test_retriever.py` | | |
| `test_benchmark_runner.py` | | |

**Files and their state:**

| Path | Purpose | State | Evidence |
|---|---|---|---|
| | | | |

**What works:**
-

**What is missing or a placeholder:**
-

**What is unverified:**
-

**Risks found:**
-

**Decisions taken:** none — no code was changed in this entry.

**Known gaps:** none.

**Unproven claims:** this entry proves only that the files exist and what the tests currently report. It does not prove correctness, relevance, grounding, or tool use.

**Next step:** Task 1.

**Commit message:** `docs: add baseline audit log`

---

## AUD-001 — (next task)

**Date and time:**
**Task name:**
**Prompt summary:**
**Branch and commit:**
**Files created:**
**Files modified:**
**Files deleted:**

**Commands run:**

1.

**Test results:**

| Suite | Tests run | Result |
|---|---|---|
| | | |

**Evidence:**

**Decisions taken:**

**Known gaps:**

**Unproven claims:**

**Next step:**

**Commit message:**
