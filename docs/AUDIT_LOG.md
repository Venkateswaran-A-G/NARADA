# NARADA — Audit Log

Purpose: this file is the evidence record for NARADA work. Each entry states what was asked, what was read or run, what passed or failed with counts, and what remains unproven. Claims without a command and output in this file are not evidence.

## Entry standard

Each entry uses these fields, in this order:

| Field | Content |
|---|---|
| Entry ID | `AUD-000`, `AUD-001`, … |
| Date and time | Asia/Kolkata |
| Task name | Short name |
| Prompt summary | What was requested |
| Branch and commit | `git branch --show-current` and `git rev-parse --short HEAD` |
| Files created | Full relative paths |
| Files modified | Full relative paths |
| Files deleted | Full relative paths |
| Commands run | Exact commands, in order |
| Test results | Suite, count, pass/fail, warnings |
| Files and their state | path, purpose, state, justification |
| What works | With test counts |
| What is missing | Placeholders and absent files |
| What is unverified | Suspicious or unread claims |
| Risks found | Blocking risks |
| Decisions taken | Choices made this task |
| Known gaps | Deliberately not done |
| Unproven claims | What a reader must not conclude |
| Next step | Next task |
| Commit message | Exact text, or "No files changed" |

---

## AUD-000 — Baseline audit

| Field | Content |
|---|---|
| Entry ID | AUD-000 |
| Date and time | 2026-11-30 13:03:48 +05:30 (Asia/Kolkata) |
| Task name | Baseline audit |
| Prompt summary | Read-only inventory of src/, tests/, data/ and named root files; run four unittest suites; report records; write this log; stop. |
| Branch and commit | `main` / `e45ac5c` |
| Files created | `docs/AUDIT_LOG.md` |
| Files modified | none |
| Files deleted | none |

**Commands run**

1. `git branch --show-current; git rev-parse --short HEAD` → `main` / `e45ac5c`
2. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_model_selection.py -v`
3. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_agent_retrieval.py -v`
4. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_retriever.py -v`
5. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_benchmark_runner.py -v`
6. `Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"`

Note: first `git branch --show-current && git rev-parse --short HEAD` failed in PowerShell (`The token '&&' is not a valid statement separator`). Re-ran with `;`.

**Test results**

| Suite | Tests | Status | Warnings / notes |
|---|---|---|---|
| `test_model_selection.py` | 3 | OK (`Ran 3 tests in 9.508s` / `OK`) | `ResourceWarning: unclosed <socket.socket ... raddr=('127.0.0.1', 11434)>` during `test_selected_model` |
| `test_agent_retrieval.py` | 2 | OK (`Ran 2 tests in 8.549s` / `OK`) | Hugging Face: `Warning: You are sending unauthenticated requests to the HF Hub.` |
| `test_retriever.py` | 7 | OK (`Ran 7 tests in 6.601s` / `OK`) | Same HF Hub unauthenticated warning |
| `test_benchmark_runner.py` | 4 | OK (`Ran 4 tests in 0.068s` / `OK`) | none |

**Files and their state**

| Path | Purpose | State | Justification |
|---|---|---|---|
| `requirements.txt` | Pinned Python dependencies | implemented | Lists `langgraph==1.2.20`, `langchain-ollama==1.1.0`, `qdrant-client==1.20.0`, `sentence-transformers==6.2.0` |
| `.gitignore` | Ignore env, cache, venv | implemented | Contains `.env`, `__pycache__/`, `*.pyc`, `.venv/` |
| `README.md` | Project description and claimed architecture | partial | Describes 150-task set, 25 mock tools, Streamlit, FastAPI, judge, interceptor; those modules are empty or absent |
| `main.py` | Claimed entry point | placeholder | Body is `#Write your code` |
| `graph_demo.py` (repo root) | Named in audit prompt | unused | File is not at repo root; demo lives at `src/agent/graph_demo.py` |
| `src/agent/__init__.py` | Agent package init | placeholder | `# Write your Code` |
| `src/agent/state.py` | Graph state schema | implemented | `class State` |
| `src/agent/graph.py` | Compile single-node LangGraph | implemented | `build_graph` |
| `src/agent/nodes.py` | LLM node with optional retrieval | implemented | `ask_llm` |
| `src/agent/model_factory.py` | Build ChatOllama candidate | implemented | `create_candidate_model` |
| `src/agent/graph_demo.py` | Manual graph invoke demo | implemented | Calls `build_graph()` then `graph.invoke`; not imported by tests |
| `src/agent/llm_test.py` | Manual Ollama smoke script | implemented | Calls `llm.invoke`; not imported by tests |
| `src/tools/__init__.py` | Tools package init | placeholder | `#Write your code` |
| `src/tools/mock_tools.py` | Mock tools | placeholder | `#Write your code` |
| `src/tools/real_apis.py` | Live API wrappers | placeholder | `#Write your code` |
| `src/middleware/__init__.py` | Middleware package init | placeholder | `#Write your code` |
| `src/middleware/interceptor.py` | Noise interceptor | placeholder | `#Write your code` |
| `src/retrieval/__init__.py` | Retrieval package init | placeholder | `#Write your code` |
| `src/retrieval/vector_db.py` | In-memory Qdrant + encoder | implemented | `create_memory` |
| `src/retrieval/retriever.py` | Index, retrieve text and score with floor | implemented | `prepare_index`, `retrieve_text_with_score`, `retrieve_text` |
| `src/retrieval/rag_demo.py` | Manual RAG+LLM demo | implemented | Indexes `sample.txt` and prints an LLM answer; not imported by tests |
| `src/retrieval/search_test.py` | Manual search demo | implemented | Prints retrieved text and score; not imported by tests |
| `src/retrieval/memory_test.py` | Manual memory/collection demo | implemented | Calls `create_memory`; not imported by tests |
| `src/evaluator/__init__.py` | Evaluator package init | placeholder | `#Write your code` |
| `src/evaluator/benchmark_runner.py` | CSV load, run tasks, append JSON log | implemented | `load_benchmark_tasks`, `run_single_task`, `run_benchmark`, `append_run_to_log` |
| `src/evaluator/judge.py` | LLM-as-a-judge | placeholder | `#Write your code` |
| `src/utils/__init__.py` | Utils package init | placeholder | `#Write your code` |
| `src/utils/logger.py` | Logger | placeholder | `#Write your code` |
| `src/ui/__init__.py` | UI package init | placeholder | `#Write your code` |
| `src/ui/app.py` | Streamlit dashboard | placeholder | `#Write your code` |
| `tests/test_model_selection.py` | Model name / default / missing model | implemented | `TestModelSelection` (`test_selected_model`, `test_default_model`, `test_unavailable_model`) |
| `tests/test_agent_retrieval.py` | Retrieval reaches model; empty doc error | implemented | `TestAgentRetrieval` |
| `tests/test_retriever.py` | Search, cache, floor, score, agent failure | implemented | `TestRetriever` (7 tests) |
| `tests/test_benchmark_runner.py` | Mocked run, fail, append | implemented | `TestBenchmarkRunner` (4 tests) |
| `data/benchmark.csv` | Benchmark task table | partial | Header only: `task_id,question,expected,category,tool_required,difficulty,notes` — no task rows |
| `data/docs/sample.txt` | Sample RAG corpus | implemented | Three lines including `Qdrant stores vectors and finds similar information.` used by retriever tests |
| `data/docs/NARADA_AUDIT_LOG.md` | Earlier audit-log draft under data/ | partial | Template AUD-000 with unfilled date/commit; not `docs/AUDIT_LOG.md` |
| `data/results_log.json` | Results log named in README and runner | unused | File does not exist |

**What works**

- Model selection against live Ollama: 3 tests OK (`Ran 3 tests in 9.508s` / `OK`).
- Agent retrieval path: 2 tests OK (`Ran 2 tests in 8.549s` / `OK`).
- Retriever + score floor: 7 tests OK (`Ran 7 tests in 6.601s` / `OK`).
- Benchmark runner with a mocked graph: 4 tests OK (`Ran 4 tests in 0.068s` / `OK`).
- `run_single_task` / `run_benchmark` can emit a run entry and append JSON when given tasks and a graph that returns `answer`.

**What is missing**

- Root `graph_demo.py`; `data/results_log.json`.
- Placeholders: `main.py`, tools, interceptor, judge, logger, UI, several `__init__.py`.
- `data/benchmark.csv` has no task rows (not the claimed 150).
- Result records do not store retrieval score or floor. `run_single_task` invokes `{"question": question}` only (no `use_retrieval`).

**What is unverified**

- README sample results (Llama/Mistral/Gemini tables), Streamlit, FastAPI, 5 live APIs, Gemini/GPT factory, hybrid Qdrant, noise injection.
- Live (non-mocked) `run_benchmark` against Ollama was not run.
- `graph_demo.py` / `llm_test.py` / `rag_demo.py` were not executed this audit.
- `ResourceWarning` unclosed Ollama socket; HF Hub unauthenticated downloads.

**Risks found**

1. Most of the advertised product (tools, interceptor, judge, UI, 150 tasks) is still placeholder with two days left.
2. Agent and retrieval tests depend on local Ollama (`127.0.0.1:11434`) and Sentence-Transformers/HF Hub; a missing model or hub outage fails CI-style runs.
3. Benchmark CSV is empty and retrieval metrics are not persisted, so a “full run” cannot yet produce a scored, retrievable leaderboard record.

**Decisions taken**

- Read-only except creating `docs/AUDIT_LOG.md`.
- Treat “Ran 0 tests” as failure (did not occur).
- Record PowerShell `&&` failure instead of hiding it.
- Do not start feature work.

**Known gaps**

- Did not execute demos or `run_benchmark()` against live models.
- Did not score `data/benchmark.csv` (no rows).
- Did not inspect `.env` or `.venv`.

**Unproven claims**

- That the runner has produced a real `data/results_log.json` on this machine.
- That retrieval score/floor appear in saved records.
- README feature list, metric targets, and sample accuracy table.

**Next step**

Wait for the next assigned task. No feature work from this entry.

**Commit message**

docs: add baseline audit log

---

## AUD-001 — Retrieval evidence on records

| Field | Content |
|---|---|
| Entry ID | AUD-001 |
| Date and time | 2026-11-30 13:12:38 +05:30 (Asia/Kolkata) |
| Task name | Record retrieval evidence and seed pilot tasks |
| Prompt summary | Tasks can use retrieval; every stored record carries score/floor evidence; seed T-001/T-002/T-003; one live run; do not commit. |
| Branch and commit | `main` / `e45ac5c` |
| Files created | `data/results_log.json` (written by the live runner) |
| Files modified | `data/benchmark.csv`, `src/agent/state.py`, `src/agent/nodes.py`, `src/retrieval/retriever.py`, `src/evaluator/benchmark_runner.py`, `tests/test_benchmark_runner.py`, `tests/test_retriever.py`, `docs/AUDIT_LOG.md` |
| Files deleted | none |

**Commands run**

1. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_benchmark_runner.py -v`
2. `.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner`
3. `.\.venv\Scripts\python.exe -c "import json; d=json.load(open('data/results_log.json',encoding='utf-8')); [print(r['task_id'], r['status'], r['error_type'], r.get('retrieval_score'), r.get('retrieval_floor'), (r.get('answer') or '')[:60]) for r in d[-1]['records']]"`
4. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_retriever.py -v`
5. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_agent_retrieval.py -v`
6. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_model_selection.py -v`
7. `git branch --show-current; git rev-parse --short HEAD; Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"`

**Test results**

| Suite | Tests | Status | Warnings / notes |
|---|---|---|---|
| `test_benchmark_runner.py` | 7 | OK (`Ran 7 tests in 0.103s` / `OK`) | none |
| `test_retriever.py` | 7 | OK (`Ran 7 tests in 4.588s` / `OK`) | HF Hub unauthenticated warning |
| `test_agent_retrieval.py` | 2 | OK (`Ran 2 tests in 2.864s` / `OK`) | HF Hub unauthenticated warning; floor 0.30 did not reject the relevant match |
| `test_model_selection.py` | 3 | OK (`Ran 3 tests in 1.328s` / `OK`) | none this run |

**Evidence** (live run print of `d[-1]['records']`)

```
T-001 completed None None None The capital of France is Paris.
T-002 completed None 0.6503890313265077 0.3 Qdrant.
T-003 failed FileNotFoundError None None
```

T-003 `error_message` from the log: `[WinError 2] The system cannot find the file specified: 'D:\\NARADA\\data\\docs\\missing.txt'`. Run did not stop.

**Files and their state**

| Path | Purpose | State | Justification |
|---|---|---|---|
| `data/benchmark.csv` | Pilot task table | implemented | Header plus T-001, T-002, T-003 |
| `src/agent/state.py` | Graph state | implemented | `State` now includes `retrieval_score`, `retrieval_floor` |
| `src/agent/nodes.py` | LLM node | implemented | `ask_llm` uses `retrieve_text_with_score` and returns score/floor when retrieval runs |
| `src/retrieval/retriever.py` | Retriever + floor | implemented | `RELEVANCE_SCORE_THRESHOLD = 0.30` with measured-evidence comment |
| `src/evaluator/benchmark_runner.py` | Benchmark runner | implemented | `load_benchmark_tasks`, `run_single_task` pass `use_retrieval`/`document_path`; records store `retrieval_score`/`retrieval_floor` |
| `tests/test_benchmark_runner.py` | Runner tests | implemented | 7 tests including null score, float score+floor, T-003 isolation |
| `tests/test_retriever.py` | Retriever tests | implemented | 7 tests; patch target updated to `retrieve_text_with_score` |
| `data/results_log.json` | Saved runs | implemented | One run, three records, `run_id` `2026-11-30T07:41:43.852845Z` |
| Untouched packages (ui, middleware, tools, judge, README) | as AUD-000 | placeholder / unchanged | Not edited this task |

**What works**

- Runner tests: 7 OK. Retriever 7 OK. Agent retrieval 2 OK. Model selection 3 OK.
- Live: T-001 completed, scores null; T-002 completed, score 0.6503890313265077, floor 0.3; T-003 failed FileNotFoundError without stopping the run.

**What is missing**

- Judge, UI, tools, interceptor still placeholder.
- No evaluation of answer correctness.

**What is unverified**

- Whether T-002's answer "Qdrant." is judged correct against the expected sentence.
- Floor values 0.569 / 0.102 were cited as given measured evidence, not re-measured this task.

**Risks found**

- JSON writes floor as `0.3` not `0.30` (same float).
- Live run depends on Ollama and local embeddings.
- `tool_required` stored as empty string `""` from CSV blanks, not JSON null.

**Decisions taken**

- Set floor to 0.30 citing measured lowest relevant 0.569 and highest irrelevant 0.102.
- Return score/floor from `ask_llm` only when `use_retrieval` is true; runner writes nulls when retrieval did not run or failed before a graph state existed.
- `document_path` omitted from invoke when empty.
- `model_name` taken only from graph state; no environment-variable guessing (none was present).
- Patch `tests/test_retriever.py` to mock `retrieve_text_with_score` so the existing 7 tests still run after `ask_llm` stopped calling `retrieve_text`.
- Did not lower the floor; agent_retrieval still passed.

**Known gaps**

- Did not start judge, UI, or tools.
- Did not commit.

**Unproven claims**

these three tasks prove the runner records success, retrieval evidence and failure; they do not prove any answer is correct or that a tool was used

**Next step**

Wait for Task 2. Do not start the judge, the UI or the tools.

**Commit message**

feat(benchmark): record retrieval evidence and seed pilot tasks
