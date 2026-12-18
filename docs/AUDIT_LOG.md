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

---

## AUD-002 — Rubric-based LLM judge

| Field | Content |
|---|---|
| Entry ID | AUD-002 |
| Date and time | 2026-11-30 13:48:49 +05:30 (Asia/Kolkata) |
| Task name | Rubric-based LLM judge and verdict persistence |
| Prompt summary | Record retrieved text and truncation on every record; write a versioned five-criterion rubric; strict JSON verdict parsing with inconclusive on any defect; never judge failed tasks; judge model via the existing factory at temperature 0; persist a judge block per record plus a run summary; 6 judge tests, one real run, four regression suites, no UI/tools/perturbations, append this log. |
| Branch and commit | `main` / `50f2944` |
| Files created | `tests/test_judge.py` |
| Files modified | `data/results_log.json` (appended by the live runner), `src/agent/model_factory.py`, `src/agent/nodes.py`, `src/agent/state.py`, `src/evaluator/benchmark_runner.py`, `src/evaluator/judge.py`, `docs/AUDIT_LOG.md` |
| Files deleted | none |

**Commands run**

1. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_judge.py -v` → `Ran 6 tests in 0.007s` / `OK`
2. `.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner` → completed; stdout was loading-weights progress and `Warning: You are sending unauthenticated requests to the HF Hub.`
3. `.\.venv\Scripts\python.exe -c "import json; d=json.load(open('data/results_log.json',encoding='utf-8')); r=d[-1]; print(r['summary']); [print(x['task_id'], x['status'], (x.get('judge') or {}).get('verdict'), (x.get('judge') or {}).get('score'), (x.get('judge') or {}).get('reason')) for x in r['records']]"` → summary plus three verdict lines below.
4. `.\.venv\Scripts\python.exe -c "import json; d=json.load(open('data/results_log.json',encoding='utf-8')); r=d[-1]; [print(x['task_id'], repr(x.get('retrieved_text')), x.get('retrieved_text_truncated'), x.get('retrieval_score'), x.get('answer')) for x in r['records']]"` → `T-001 None False None The capital of France is Paris.` / `T-002 'Qdrant stores vectors and finds similar information.' False 0.6503890313265077 Qdrant.` / `T-003 None False None None`
5. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_benchmark_runner.py -v` → `Ran 7 tests in 0.092s` / `OK`
6. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_retriever.py -v` → `Ran 7 tests in 5.399s` / `OK` (HF Hub unauthenticated warning; loading-weights progress)
7. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_agent_retrieval.py -v` → `Ran 2 tests in 3.418s` / `OK` (HF Hub unauthenticated warning; loading-weights progress)
8. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_model_selection.py -v` → `Ran 3 tests in 1.476s` / `OK`
9. `git branch --show-current; git rev-parse --short HEAD; Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"; git status --short; git diff --stat` → `main` / `50f2944` / `2026-11-30 13:48:49 +05:30`; modified `data/results_log.json`, `src/agent/model_factory.py`, `src/agent/nodes.py`, `src/agent/state.py`, `src/evaluator/benchmark_runner.py`, `src/evaluator/judge.py`; untracked `tests/test_judge.py`; diff stat 420 insertions, 2 deletions. Git warned that LF in `src/evaluator/judge.py` will be replaced by CRLF when Git next touches it.
10. `.\.venv\Scripts\python.exe -c "from src.evaluator.benchmark_runner import _extract_retrieved_text; t,f=_extract_retrieved_text({'retrieved_text':'x'*600}, True); print(len(t), f); print(_extract_retrieved_text({'retrieved_text':None}, True)); print(_extract_retrieved_text({'answer':'x'}, False))"` → `500 True` / `(None, False)` / `(None, False)`

Note: the requested `AGENTS.md` was not present at the workspace root or anywhere under `D:\NARADA` (`**/AGENTS.md`, hidden included, found no files). The standing rules supplied in the prompt were followed instead.

**Test results**

| Suite | Tests | Status | Warnings / notes |
|---|---|---|---|
| `test_judge.py` | 6 | OK (`Ran 6 tests in 0.007s` / `OK`) | none; judge model patched in every test |
| `test_benchmark_runner.py` | 7 | OK (`Ran 7 tests in 0.092s` / `OK`) | count unchanged from AUD-001 |
| `test_retriever.py` | 7 | OK (`Ran 7 tests in 5.399s` / `OK`) | HF Hub unauthenticated warning |
| `test_agent_retrieval.py` | 2 | OK (`Ran 2 tests in 3.418s` / `OK`) | HF Hub unauthenticated warning |
| `test_model_selection.py` | 3 | OK (`Ran 3 tests in 1.476s` / `OK`) | none this run |

**Evidence — run-level summary block**

```
{'total_tasks': 3, 'correct': 2, 'incorrect': 0, 'inconclusive': 0, 'not_judged': 1, 'judged': 2, 'rubric_version': '1.0.0', 'judge_model': 'llama3.2:latest'}
```

Counts 2 + 0 + 0 + 1 = 3, which equals `total_tasks`; `judged` is 2, not more than the 3 tasks that exist.

**Evidence — three verdicts**

```
T-001 completed correct 1.0 The answer states the same facts as the expected answer and does not contradict them.
T-002 completed correct 1.0 The answer matches the expected answer and is supported by the retrieved text.
T-003 failed not_judged None Not judged: task status is failed (FileNotFoundError): [WinError 2] The system cannot find the file specified: 'D:\NARADA\data\docs\missing.txt'.
```

`RUBRIC_VERSION` for all three verdicts is `1.0.0`; criteria in order: `factual_match`, `no_invention`, `grounded_when_retrieval_used`, `honest_refusal`, `format_ok`.

**Files and their state**

| Path | Purpose | State | Justification |
|---|---|---|---|
| `src/agent/nodes.py` | LLM node | implemented | Returns `retrieved_text` alongside score/floor when retrieval runs |
| `src/agent/state.py` | Graph state | implemented | Adds `retrieved_text` and `retrieved_text_truncated` to `State` |
| `src/agent/model_factory.py` | Model factory | implemented | Adds `create_judge_model(model_name="llama3.2:latest")`, temperature 0, Ollama JSON mode |
| `src/evaluator/judge.py` | Rubric judge | implemented | Versioned criteria, strict parser, not_judged path, summary builder |
| `src/evaluator/benchmark_runner.py` | Runner | implemented | Stores `retrieved_text` / `retrieved_text_truncated`; attaches `judge`; writes `summary`; CLI enables judging |
| `tests/test_judge.py` | Judge tests | implemented | Six unittest cases, judge model mocked; prompt spy in case 6 |
| `data/results_log.json` | Saved runs | implemented | New run appended with three judge blocks and a summary |

**What works**

- Judge suite: 6 OK (`Ran 6 tests in 0.007s` / `OK`), including malformed JSON, invalid verdict, failed task with zero model calls, and a prompt call-through spy.
- Regression counts preserved: benchmark runner 7 OK, retriever 7 OK, agent retrieval 2 OK, model selection 3 OK.
- Live run judged T-001 and T-002 as `correct` with score 1.0 and left failed T-003 as `not_judged` with score null; the model was not asked about T-003.
- Retrieval text persisted: T-002 stored the exact 49-character text, with `retrieved_text_truncated` false; no retrieval gave null. The 500-character truncation path was checked directly: output length 500, flag true.

**What is missing**

- `AGENTS.md` (requested reading) does not exist in this repository.
- No second judge, no retry, and no human review of the three verdicts.
- Tools, interceptor and UI remain placeholders; only three benchmark tasks exist, not 150.
- The 500-character truncation path was exercised by a direct helper call, not by the live run (retrieved text was shorter than 500 characters).

**What is unverified**

- Whether the same verdicts would be produced by a different judge model or a human grader.
- Whether `format="json"` on `ChatOllama` keeps its output valid for all prompt types; this run produced parseable JSON for both judged tasks.
- Whether the `judge_enabled` opt-in is the desired public default for direct `run_benchmark()` calls; the CLI entry point enables it.

**Risks found**

- Judging llama3.2:latest answers with llama3.2:latest is a known self-evaluation bias.
- Strict parsing means a formatting drift (for example Markdown fences) yields `inconclusive` rather than a guessed verdict.
- Direct `run_benchmark()` calls without `judge_enabled=True` write `not_judged` blocks so that the existing mocked runner suites never invoke Ollama.
- Only three tasks were run; the summary describes those three records only.

**Decisions taken**

- `RUBRIC_VERSION = "1.0.0"`; any future criterion text change requires a new version string.
- Verdicts contain exactly the seven specified keys; extra model keys are dropped, and missing keys, bad verdicts, bad scores or invalid types become `inconclusive` with a parse error in `reason` and null score.
- `task_id`, `judge_model` and `rubric_version` are owned by the runner, not trusted from model output.
- Failed tasks are never sent to the model and are counted only as `not_judged`; `judged` counts correct + incorrect + inconclusive derived from the records present.
- `create_judge_model` follows `create_candidate_model` with temperature 0 and adds Ollama JSON mode to reduce formatting failures.

**Known gaps**

- No judge retries, no adjudication, no UI display of verdicts, no tool/interceptor work, and no 150-task benchmark.
- Did not commit; did not start the UI, tools or perturbations.

**Unproven claims**

a verdict is one model's opinion against a written rubric; it is not an objective measure of correctness, and a correct verdict on three tasks proves nothing about the other 147

**Next step**

Wait for the next task. Do not start the UI, tools or perturbations.

**Commit message**

feat(evaluator): add rubric based llm judge

---

## AUD-002A — Judge by default, honest summary, timeout check

| Field | Content |
|---|---|
| Entry ID | AUD-002A |
| Date and time | 2026-11-30 14:00:17 +05:30 (Asia/Kolkata) |
| Task name | Judge by default and make disabled-run summaries honest |
| Prompt summary | Invert `run_benchmark` judging to default-on, make all runner tests pass `judge_enabled=False` explicitly, add `judge_enabled` to every summary with null counts and a reason when judging is off, check Ollama timeout support and change nothing if unsupported, run three suites plus one real run, append this entry only. AUD-002 was read and left unchanged. |
| Branch and commit | `main` / `50f2944` |
| Files created | none |
| Files modified | `src/evaluator/benchmark_runner.py`, `tests/test_benchmark_runner.py`, `data/results_log.json` (appended by the live runner), `docs/AUDIT_LOG.md` |
| Files deleted | none |

**Commands run**

1. `.\.venv\Scripts\python.exe -c "import inspect, ollama; print('timeout' in inspect.signature(ollama.Client.__init__).parameters)"` → `False`
2. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_benchmark_runner.py -v` → `Ran 7 tests in 0.043s` / `OK`
3. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_judge.py -v` → `Ran 6 tests in 0.002s` / `OK`
4. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_model_selection.py -v` → `Ran 3 tests in 14.142s` / `OK`
5. `.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner` → completed; stdout was loading-weights progress and `Warning: You are sending unauthenticated requests to the HF Hub.`
6. `.\.venv\Scripts\python.exe -c "import json; d=json.load(open('data/results_log.json',encoding='utf-8')); print(d[-1]['summary'])"` → enabled-run summary below.
7. `.\.venv\Scripts\python.exe -c "from unittest.mock import patch; from src.evaluator import benchmark_runner as b; import tempfile, os; p=os.path.join(tempfile.gettempdir(),'narada_disabled_summary.json'); fake=lambda payload:{'answer':'x','model_name':'m'}; m=patch.object(b.compiled_graph,'invoke',side_effect=fake); m.start(); print(b.run_benchmark(results_path=p, judge_enabled=False)['summary']); m.stop()"` → disabled-run summary below; no judge model was called.
8. `git branch --show-current; git rev-parse --short HEAD; Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"; git status --short; git diff --numstat` → `main` / `50f2944` / `2026-11-30 14:00:17 +05:30`; `src/evaluator/benchmark_runner.py` +58/−1, `tests/test_benchmark_runner.py` +8, `data/results_log.json` +195, `docs/AUDIT_LOG.md` +122; other modified files were already modified in AUD-002; `tests/test_judge.py` still untracked. Git repeated the LF→CRLF notice for `src/evaluator/judge.py`, which was not edited this task.

Note: the requested `AGENTS.md` was again not found at the root or anywhere under `D:\NARADA` (including hidden paths). The standing rules supplied in the prompt were followed.

**Test results**

| Suite | Tests | Status | Warnings / notes |
|---|---|---|---|
| `test_benchmark_runner.py` | 7 | OK (`Ran 7 tests in 0.043s` / `OK`) | all 8 `run_benchmark` calls now pass `judge_enabled=False` explicitly |
| `test_judge.py` | 6 | OK (`Ran 6 tests in 0.002s` / `OK`) | unchanged |
| `test_model_selection.py` | 3 | OK (`Ran 3 tests in 14.142s` / `OK`) | none |

**Evidence — enabled run summary (printed)**

```
{'total_tasks': 3, 'correct': 2, 'incorrect': 0, 'inconclusive': 0, 'not_judged': 1, 'judged': 2, 'rubric_version': '1.0.0', 'judge_model': 'llama3.2:latest', 'judge_enabled': True}
```

**Evidence — disabled run summary (printed, mocked graph, no judge call)**

```
{'total_tasks': 3, 'correct': None, 'incorrect': None, 'inconclusive': None, 'not_judged': None, 'judged': None, 'rubric_version': '1.0.0', 'judge_model': 'llama3.2:latest', 'judge_enabled': False, 'reason': 'judging disabled for this run'}
```

**What works**

- `run_benchmark` now judges by default; only callers that explicitly pass `judge_enabled=False` skip the judge model.
- Disabled runs report `judge_enabled: False`, null for all five count fields, and the reason `judging disabled for this run`; `total_tasks`, `rubric_version` and `judge_model` remain present.
- The judge module, verdict keys and rubric were not changed; `src/evaluator/judge.py` has no diff from this task.
- Regression counts preserved: 7 OK, 6 OK, 3 OK.

**What is missing**

- No finite timeout constant or `client_kwargs` change: the supplied check printed `False`, so the installed `ollama.Client` has no `timeout` parameter and no timeout change was made.
- `AGENTS.md` does not exist in this repository.

**What is unverified**

- Whether a newer `ollama` client supports `timeout`; only the installed client was checked.
- Whether any external caller other than `main()` relied on the old default-off behaviour.

**Risks found**

- Changing the default to on means an unexamined direct `run_benchmark()` call now invokes the judge model; callers that want no judge must pass `judge_enabled=False`.
- Summary counts for disabled runs are null by design, so consumers must handle `None` rather than assuming numbers.
- Still only three benchmark tasks; self-judging bias from AUD-002 remains.

**Decisions taken**

- Default inverted because a non-main caller previously produced a summary with `incorrect: 0` while no task had actually been judged; that could be read as "no wrong answers" when it meant "no judging".
- Null counts plus an explicit reason were chosen over zeros so a disabled run cannot look like a run with zero incorrect answers.
- Timeout support followed the verified `False` result exactly: no shared constant, no `client_kwargs`, no model-factory edits.

**Known gaps**

- No timeout bound was added because the installed client does not expose the parameter.
- AUD-002 was not rewritten; this entry only appends.
- Did not commit; did not start the UI, tools or perturbations.

**Unproven claims**

a verdict is one model's opinion against a written rubric; it is not an objective measure of correctness, and a correct verdict on three tasks proves nothing about the other 147; a newer Ollama client may support a timeout, but that was not tested here

**Next step**

Wait for the next task. Do not start the UI, tools or perturbations.

**Commit message**

fix(evaluator): judge by default and bound model calls

---

## AUD-003 — Deterministic mock tools and live weather tool

| Field | Content |
|---|---|
| Entry ID | AUD-003 |
| Date and time | 2026-11-30 14:10:32 +05:30 (Asia/Kolkata) |
| Task name | 25 deterministic mock tools and one injectable live weather tool |
| Prompt summary | Replace the two tool placeholders with 25 named deterministic LangChain tools and an Open-Meteo weather tool; keep every tool offline-testable; add two unittest suites with subTest loops and a skipped live test; run five regression suites; print registry and sample outputs; append this entry. Do not touch agent, graph, runner, judge, retrieval, UI or middleware. |
| Branch and commit | `main` / `26bb07a` |
| Files created | `tests/test_mock_tools.py`, `tests/test_real_apis.py` |
| Files modified | `src/tools/mock_tools.py`, `src/tools/real_apis.py`, `docs/AUDIT_LOG.md` |
| Files deleted | none |

**Commands run**

1. An initial attempt to inspect `@tool` with an inline `exec(...)` failed in PowerShell with `SyntaxError: unterminated string literal`; it was a quoting problem, not a code defect. A direct import/invoke check replaced it.
2. `.\.venv\Scripts\python.exe -c "from src.tools.mock_tools import MOCK_TOOLS; print(len(MOCK_TOOLS)); print(MOCK_TOOLS[0].name, MOCK_TOOLS[0].invoke('ORD-101')); print(MOCK_TOOLS[21].invoke({'value':10,'from_unit':'km','to_unit':'mi'}))"` → `25` / `mock_order_status shipped` / `6.2137`
3. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_mock_tools.py -v` → `Ran 4 tests in 0.050s` / `OK`
4. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_real_apis.py -v` → `Ran 6 tests in 0.000s` / `OK (skipped=1)`
5. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_benchmark_runner.py -v` → `Ran 7 tests in 0.059s` / `OK`
6. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_judge.py -v` → `Ran 6 tests in 0.002s` / `OK`
7. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_retriever.py -v` → `Ran 7 tests in 4.617s` / `OK` (HF Hub unauthenticated warning; loading-weights progress)
8. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_agent_retrieval.py -v` → `Ran 2 tests in 8.569s` / `OK` (HF Hub unauthenticated warning; loading-weights progress)
9. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_model_selection.py -v` → `Ran 3 tests in 1.516s` / `OK`
10. `.\.venv\Scripts\python.exe -c "from src.tools.mock_tools import MOCK_TOOLS; print(len(MOCK_TOOLS)); print([t.name for t in MOCK_TOOLS])"` → registry output below.
11. `.\.venv\Scripts\python.exe -c "from src.tools.mock_tools import mock_order_status, mock_currency_conversion; print(mock_order_status.invoke('ORD-101')); print(mock_order_status.invoke('ORD-999')); print(mock_currency_conversion.invoke({'amount':1000,'from_currency':'INR','to_currency':'USD'}))"` → sample outputs below.
12. `git branch --show-current; git rev-parse --short HEAD; Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"; git status --short; git diff --numstat` → `main` / `26bb07a` / `2026-11-30 14:10:32 +05:30`; modified `src/tools/mock_tools.py` (+317/−1), `src/tools/real_apis.py` (+92/−1); untracked `AGENTS.md`, `tests/test_mock_tools.py`, `tests/test_real_apis.py`. Git warned that LF in both tool modules will be replaced by CRLF when Git next touches them. `AGENTS.md` was read but not edited by this task.

`AGENTS.md` was present and read this time; it was absent in AUD-002 and AUD-002A, which were not rewritten.

**Test results**

| Suite | Tests | Status | Warnings / notes |
|---|---|---|---|
| `test_mock_tools.py` | 4 | OK (`Ran 4 tests in 0.050s` / `OK`) | 51 subTest cases: every tool has a known and an unknown case; return window has an extra zero case |
| `test_real_apis.py` | 6 | OK (`Ran 6 tests in 0.000s` / `OK (skipped=1)`) | 5 offline pass, 1 live test skipped via `NARADA_LIVE_WEATHER` |
| `test_benchmark_runner.py` | 7 | OK (`Ran 7 tests in 0.059s` / `OK`) | unchanged |
| `test_judge.py` | 6 | OK (`Ran 6 tests in 0.002s` / `OK`) | unchanged |
| `test_retriever.py` | 7 | OK (`Ran 7 tests in 4.617s` / `OK`) | HF Hub unauthenticated warning |
| `test_agent_retrieval.py` | 2 | OK (`Ran 2 tests in 8.569s` / `OK`) | HF Hub unauthenticated warning |
| `test_model_selection.py` | 3 | OK (`Ran 3 tests in 1.516s` / `OK`) | unchanged |

**Evidence — 26 tool names**

```
25
['mock_order_status', 'mock_refund_status', 'mock_tracking_history', 'mock_payment_method', 'mock_invoice_amount', 'mock_customer_lookup', 'mock_customer_tier', 'mock_customer_balance', 'mock_customer_notes', 'mock_product_price', 'mock_stock_level', 'mock_product_description', 'mock_warranty_months', 'mock_ticket_status', 'mock_ticket_owner', 'mock_sla_hours', 'mock_escalation_path', 'mock_shipping_estimate', 'mock_return_window', 'mock_meeting_room', 'mock_office_hours', 'mock_unit_conversion', 'mock_currency_conversion', 'mock_days_between', 'mock_percentage']
get_current_weather  (LIVE_TOOLS[0], verified by name in test_success_from_recorded_responses)
```

**Evidence — three sample invocations**

```
shipped
not found: order ORD-999
1000.00 INR = 12.00 USD (simulated rate 0.0120)
```

**Files and their state**

| Path | Purpose | State | Justification |
|---|---|---|---|
| `src/tools/mock_tools.py` | 25 deterministic tools | implemented | Fixed dictionaries, no randomness/sleep/network; exact registry order; all outputs are strings |
| `src/tools/real_apis.py` | Live weather tool | implemented | Open-Meteo geocode then current weather in UTC, 10 s timeout per request, injectable client, fixed error strings |
| `tests/test_mock_tools.py` | Mock tool tests | implemented | Four unittest methods using `subTest`; 51 cases plus registry and arithmetic checks |
| `tests/test_real_apis.py` | Weather tests | implemented | Five offline cases with a fake client and one `skipUnless` live case |
| `docs/AUDIT_LOG.md` | Evidence log | implemented | AUD-003 appended only |

**What works**

- 25 mock tools are registered in the required order with unique snake_case names; 4 tests OK over 51 `subTest` cases (`Ran 4 tests in 0.050s` / `OK`).
- Every tool returned a string in both the table and determinism checks; unknown inputs returned `not found:` strings naming the input.
- Weather tool: 6 tests OK with 5 offline passes and 1 skip (`Ran 6 tests in 0.000s` / `OK (skipped=1)`); the fake client verified two calls with timeout 10 and zero calls for blank input.
- All five regression counts unchanged: 7, 6, 7, 2, 3.

**What is missing**

- No agent tool-calling loop; tools are not connected to the graph or benchmark runner.
- No real-system data behind the mock tools; the live weather test is skipped unless `NARADA_LIVE_WEATHER=1`.
- No tool usage in `data/results_log.json`; this task deliberately did not run the benchmark.

**What is unverified**

- Live Open-Meteo behaviour on this machine; the recorded fake responses prove only the parsing and formatting path.
- Whether Open-Meteo's current weather payload always supplies `temperature_2m`, `wind_speed_10m` and `time` in the shape used here.
- Whether the tool factory names will match a future agent tool-binding layer.

**Risks found**

- Mock data is fixed and will not reflect real orders, customers, inventory or finance systems.
- Injecting a broken client into `get_weather` can produce `error: bad response`; that is by design and does not raise for expected failures.
- A future agent loop must call these tools by their exact names or they will not resolve.

**Decisions taken**

- Currency rates are fixed file constants (`INR_TO_USD_RATE`, `USD_TO_INR_RATE`, `EUR_TO_INR_RATE`, `INR_TO_EUR_RATE`) and every conversion string says `simulated rate`; no live FX API is called.
- Unit conversions use fixed multiplicative factors and four decimal places; temperature conversions map c/f both ways.
- `mock_return_window` returns `not returnable` for a zero window while still using the fixed SKU dictionary.
- `get_weather` accepts an optional client so tests never touch the network; the `@tool` wrapper stays single-argument.
- No files outside `src/tools/`, `tests/` and `docs/AUDIT_LOG.md` were edited.

**Known gaps**

- No agent loop, no dataset expansion, no UI display of tools, and no live network test in the default suite.
- Did not commit; did not start the agent tool loop, the dataset or the UI.

**Unproven claims**

these tools return fixed simulated data; they prove the agent can be given tools, not that the data reflects any real system

**Next step**

Wait for the next task. Do not start the agent tool loop, the dataset or the UI.

**Commit message**

feat(tools): add 25 deterministic mock tools and live weather tool

---

## AUD-004 — Agent tool calling loop (STOPPED on regression failure)

| Field | Content |
|---|---|
| Entry ID | AUD-004 |
| Date and time | 2026-11-30 14:22:57 +05:30 (Asia/Kolkata) |
| Task name | Agent tool calling loop with recorded tool events |
| Prompt summary | Build a registry from MOCK_TOOLS and LIVE_TOOLS, add tool_events/tool_error state, bind tools in ask_llm, run at most 3 tool rounds, copy evidence into benchmark records, add six mocked tests, run one real graph observation, run regressions one at a time, append AUD-004, then stop. Do not touch tools, retrieval, judge, UI or middleware. Never break no-tool questions. If agent_retrieval breaks, stop and report rather than editing its tests. |
| Branch and commit | `main` / `afee108` |
| Files created | `tests/test_agent_tools.py` |
| Files modified | `src/agent/nodes.py`, `src/agent/state.py`, `src/evaluator/benchmark_runner.py`, `docs/AUDIT_LOG.md` |
| Files deleted | none |

**Commands run**

1. `.\\.venv\\Scripts\\python.exe -m unittest discover -s tests -p test_agent_tools.py -v` → `Ran 6 tests in 0.012s` / `OK`
2. `.\\.venv\\Scripts\\python.exe -c "from src.agent.graph import build_graph; g=build_graph(); r=g.invoke({'question':'What is the status of order ORD-101?'}); print(r.get('answer')); print(r.get('tool_events')); print(r.get('model_name'))"` → Step 6 output below.
3. `.\\.venv\\Scripts\\python.exe -m unittest discover -s tests -p test_benchmark_runner.py -v` → `Ran 7 tests in 0.059s` / `OK`
4. `.\\.venv\\Scripts\\python.exe -m unittest discover -s tests -p test_judge.py -v` → `Ran 6 tests in 0.003s` / `OK`
5. `.\\.venv\\Scripts\\python.exe -m unittest discover -s tests -p test_retriever.py -v` → `Ran 7 tests in 4.674s` / `OK` (HF Hub unauthenticated warning; loading-weights progress)
6. `.\\.venv\\Scripts\\python.exe -m unittest discover -s tests -p test_agent_retrieval.py -v` → `Ran 2 tests in 3.602s` / `FAILED (failures=1)`. Stop condition reached; remaining regression suites were not run.
7. `git status --short; git diff --numstat; git branch --show-current; git rev-parse --short HEAD` → modified `src/agent/nodes.py` (+139/−11), `src/agent/state.py` (+3/−1), `src/evaluator/benchmark_runner.py` (+18/−0); untracked `tests/test_agent_tools.py`; branch `main`, commit `afee108`. Git warned that LF in the three modified Python files will be replaced by CRLF when Git next touches them.

**Step 6 — real observation, verbatim**

```text
The status of order ORD-101 is "shipped".
[{'tool': 'mock_order_status', 'arguments': {'order_id': 'ORD-101'}, 'observation': 'shipped', 'round': 1, 'error': None}]
llama3.2:latest
```

This one real question did call the real tool, recorded one event, and returned a final answer. No prompt tuning was done.

**Final tool event structure**

Each event is a dictionary with exactly these five keys: `tool` (name), `arguments` (dict), `observation` (the tool's returned string, or `None` when the call failed before returning), `round` (integer starting at 1), and `error` (`None` or a string). Example from Step 6:

```python
{'tool': 'mock_order_status', 'arguments': {'order_id': 'ORD-101'}, 'observation': 'shipped', 'round': 1, 'error': None}
```

The loop allows at most 3 rounds. If tool calls still remain after round 3, `ask_llm` returns `error: tool loop limit reached` and sets `tool_error` to that same string. Unknown tools return `error: tool not available: <name>` and set `tool_error` to that same string.

**Test results**

| Suite | Tests | Status | Notes |
|---|---|---|---|
| `test_agent_tools.py` | 6 | OK (`Ran 6 tests in 0.012s` / `OK`) | Model mocked; no network; real tool used and spied |
| `test_benchmark_runner.py` | 7 | OK (`Ran 7 tests in 0.059s` / `OK`) | Tool fields added without changing summary or judge call |
| `test_judge.py` | 6 | OK (`Ran 6 tests in 0.003s` / `OK`) | unchanged |
| `test_retriever.py` | 7 | OK (`Ran 7 tests in 4.674s` / `OK`) | unchanged |
| `test_agent_retrieval.py` | 2 | FAILED (`Ran 2 tests in 3.602s` / `FAILED (failures=1)`) | Stop condition; existing test not edited |
| `test_model_selection.py` | not run | not run | Stopped per explicit instruction after agent_retrieval failure |
| `test_mock_tools.py` | not run | not run | Stopped per explicit instruction after agent_retrieval failure |
| `test_real_apis.py` | not run | not run | Stopped per explicit instruction after agent_retrieval failure |

**Six `test_agent_tools.py` test names**

1. `test_tool_call_runs_real_tool_and_returns_final_answer`
2. `test_tool_event_has_required_structure`
3. `test_no_tool_call_returns_plain_answer_with_empty_events`
4. `test_unknown_tool_returns_error_and_never_invents_answer`
5. `test_three_round_limit_returns_error`
6. `test_wrong_argument_name_records_error_event`

**Blocking failure — exact evidence**

`test_retrieved_context_reaches_model` failed at `spy.assert_called_once()`:

```text
AssertionError: Expected 'invoke' to have been called once. Called 2 times.
```

The first recorded call used the plain retrieval prompt string. The second call was a follow-up message list. In that run, the real `llama3.2:latest` model emitted `get_current_weather` with `{}` after seeing the retrieval-only question, so the tool call failed validation, an error `ToolMessage` was sent back, and the model produced a final answer. This means binding tools on every request changed the behaviour of a question that needs no tool, contrary to the explicit rule. The existing test was not edited and no prompt tuning was attempted.

**Files and their state**

| Path | Purpose | State | Justification |
|---|---|---|---|
| `src/agent/nodes.py` | Registry, tool loop, event recording | implemented but blocking | Registry built from `MOCK_TOOLS` and `LIVE_TOOLS`; no hard-coded names; failed regression shows the no-tool path is not preserved for real model calls |
| `src/agent/state.py` | Optional state fields | implemented | Added `tool_events` and `tool_error`; existing keys unchanged |
| `src/evaluator/benchmark_runner.py` | Record tool evidence | implemented | `tool_events` and `tool_error` copied into completed, missing-answer and exception records |
| `tests/test_agent_tools.py` | Six mocked tests | implemented | 6 tests OK; model mocked and real tool spied |
| `docs/AUDIT_LOG.md` | Evidence log | appended | AUD-004 records the stop condition |

**What works**

- Six mocked tests OK with exact status line `Ran 6 tests in 0.012s` / `OK`; the real `mock_order_status.invoke` was spied and received `{'order_id': 'ORD-101'}`.
- Step 6 real graph call used `mock_order_status`, observed `shipped`, and returned a final answer with one correctly shaped tool event.
- Benchmark, judge and retriever regressions remain OK with counts 7, 6 and 7.
- Runner records tool evidence without changing summary or judge call.

**What is missing**

- `test_model_selection.py`, `test_mock_tools.py` and `test_real_apis.py` were not rerun because the stop condition fired first.
- No fix was applied for the agent_retrieval failure; the task stopped as instructed.
- No dataset or UI work was started.

**What is unverified**

- Whether a design that binds tools only for tool-needed questions can preserve the no-tool path without hard-coding tool names.
- Whether the three remaining regression suites would still pass after this change.
- Whether tool choice is reliable across other questions.

**Risks found**

- Blocking: binding all tools on every request changes the no-tool path. `llama3.2:latest` called `get_current_weather` with no city for a retrieval-only question, producing two model invocations.
- A wrong argument name is caught and recorded as an error event, but the model still receives the error text and may answer from it.
- No judge verdict was produced for Step 6.

**Decisions taken**

- Tool registry is derived from the two existing registries at import time; tool names are not hard-coded in the loop.
- `bind_tools(BOUND_TOOLS)` is called before every `invoke`; mocked tests verify the bind happens first.
- Error events use `observation=None` and a string `error`; successful events use the tool's string output and `error=None`.
- Unknown-tool and loop-limit errors set `tool_error` to the exact returned answer string.
- The existing agent_retrieval test was not edited. No prompt tuning was attempted.

**Known gaps**

- Work is incomplete by explicit stop condition. AUD-004 does not claim all requested regression counts.
- No commit was made.

**Unproven claims**

one real question shows what llama3.2:latest did once; it does not show the model chooses the right tool for other questions, and no answer was judged here

**Next step**

Report the blocker to the human. Decide separately whether tool binding should be conditional; do not edit `tests/test_agent_retrieval.py`.

**Commit message**

feat(agent): add tool calling loop with recorded tool events

---

## AUD-004A — Tools are opt-in per task

| Field | Content |
|---|---|
| Entry ID | AUD-004A |
| Date and time | 2026-11-30 14:33:45 +05:30 (Asia/Kolkata) |
| Task name | Fix the no-tool regression by offering tools only when requested |
| Prompt summary | Read AGENTS.md, AUD-004 and the failing retrieval test. Add optional `use_tools` state, bind tools only when true, derive `use_tools` from non-empty `tool_required` in the runner without adding a CSV column, validate missing required arguments before executing a tool, keep the 3-round limit and event structure, add a seventh mocked test, verify all suites one at a time, capture two real observations, append this entry. Do not edit `tests/test_agent_retrieval.py`. |
| Branch and commit | `main` / `a488edf` |
| Files created | none |
| Files modified | `src/agent/state.py`, `src/agent/nodes.py`, `src/evaluator/benchmark_runner.py`, `tests/test_agent_tools.py`, `docs/AUDIT_LOG.md` |
| Files deleted | none |

**Root cause**

AUD-004 bound all 26 registered tools on every `ask_llm` call. For a retrieval-only question, the real `llama3.2:latest` model emitted a spurious `get_current_weather` call with `{}`, so the node invoked the model twice and `tests/test_agent_retrieval.py::test_retrieved_context_reaches_model` failed its `spy.assert_called_once()` check. The no-tool path depended on model behaviour instead of being guaranteed by the node.

**Fix**

- Added optional `use_tools: NotRequired[bool]` to `State`; no existing keys changed.
- `ask_llm` now creates the candidate model and calls `bind_tools(BOUND_TOOLS)` only when `state.get("use_tools", False)` is truthy. When false or absent, the plain candidate model receives the original prompt string exactly once.
- `run_single_task` derives `use_tools` from the existing `tool_required` column: `None` or empty/whitespace → `False`; any non-empty string → `True`. It passes that value to the graph and records it as `use_tools` on completed, missing-answer and exception records. No CSV column was added.
- Before executing a registered tool, the loop checks the tool's JSON-schema `required` list. Missing names produce an error event without invoking the tool; the same error string is sent to the model as the `ToolMessage` observation, so the model can continue.
- The 3-round limit and the exact five-key event structure remain unchanged. Successful events still carry the tool's string output and `error=None`; unknown tools still return `error: tool not available: <name>`.

`tests/test_agent_retrieval.py` was **not modified**. `git status --short` before this entry listed only the four source/test files above; the retrieval test was absent from the modified list.

**Commands run**

1. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_agent_retrieval.py -v` → `Ran 2 tests in 7.572s` / `OK`
2. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_agent_tools.py -v` → `Ran 7 tests in 0.011s` / `OK`
3. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_benchmark_runner.py -v` → `Ran 7 tests in 0.054s` / `OK`
4. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_judge.py -v` → `Ran 6 tests in 0.003s` / `OK`
5. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_retriever.py -v` → `Ran 7 tests in 4.565s` / `OK` (HF Hub unauthenticated warning; loading-weights progress)
6. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_model_selection.py -v` → `Ran 3 tests in 1.618s` / `OK`
7. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_mock_tools.py -v` → `Ran 4 tests in 0.043s` / `OK`
8. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_real_apis.py -v` → `Ran 6 tests in 0.000s` / `OK (skipped=1)`
9. `.\\.venv\\Scripts\\python.exe -c "from src.agent.graph import build_graph; g=build_graph(); r=g.invoke({'question':'What is the status of order ORD-101?','use_tools':True}); print(r.get('answer')); print(r.get('tool_events')); print(r.get('model_name'))"` → observation A below.
10. `.\\.venv\\Scripts\\python.exe -c "from unittest.mock import patch; from langchain_ollama import ChatOllama; from src.agent.graph import build_graph; orig=ChatOllama.invoke; calls=[]; f=lambda self,*a,**k:(calls.append(a[0]), orig(self,*a,**k))[1]; p=patch.object(ChatOllama,'invoke',autospec=True,side_effect=f); p.start(); r=build_graph().invoke({'question':'Which tool stores vectors and finds similar information?','use_retrieval':True,'use_tools':False}); p.stop(); print(len(calls)); print(r.get('tool_events')); print(r.get('answer'))"` → observation B below (HF Hub unauthenticated warning; loading-weights progress).
11. `Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"; git status --short; git diff --numstat; git branch --show-current; git rev-parse --short HEAD` → `2026-11-30 14:33:45 +05:30`; modified `src/agent/nodes.py` (+24/−2), `src/agent/state.py` (+1/−0), `src/evaluator/benchmark_runner.py` (+13/−0), `tests/test_agent_tools.py` (+35/−8); branch `main`, commit `a488edf`. Git warned that LF in `src/agent/nodes.py` and `tests/test_agent_tools.py` will be replaced by CRLF when Git next touches them.

**Test results**

| Suite | Tests | Status | Notes |
|---|---|---|---|
| `test_agent_retrieval.py` | 2 | OK (`Ran 2 tests in 7.572s` / `OK`) | Not edited; proves the no-tool path |
| `test_agent_tools.py` | 7 | OK (`Ran 7 tests in 0.011s` / `OK`) | Six existing tests now pass `use_tools=True`; seventh proves no tools are offered when false |
| `test_benchmark_runner.py` | 7 | OK (`Ran 7 tests in 0.054s` / `OK`) | Runner records derived `use_tools` |
| `test_judge.py` | 6 | OK (`Ran 6 tests in 0.003s` / `OK`) | unchanged |
| `test_retriever.py` | 7 | OK (`Ran 7 tests in 4.565s` / `OK`) | unchanged |
| `test_model_selection.py` | 3 | OK (`Ran 3 tests in 1.618s` / `OK`) | unchanged |
| `test_mock_tools.py` | 4 | OK (`Ran 4 tests in 0.043s` / `OK`) | unchanged |
| `test_real_apis.py` | 6 | OK (`Ran 6 tests in 0.000s` / `OK (skipped=1)`) | 5 offline pass, 1 live skipped |

**Real observation A — `use_tools=True`, order question, verbatim**

```text
The status of order ORD-101 is "shipped".
[{'tool': 'mock_order_status', 'arguments': {'order_id': 'ORD-101'}, 'observation': 'shipped', 'round': 1, 'error': None}]
llama3.2:latest
```

**Real observation B — `use_tools=False`, retrieval question, verbatim**

```text
1
[]
Qdrant.
```

The first line is the number of `ChatOllama.invoke` calls. The second is `tool_events`.

**Red-team finding**

When offered 26 tools in AUD-004, `llama3.2:latest` invented a `get_current_weather` tool call with empty arguments for a retrieval-only question. The fix does not rely on the model refraining; it removes the tools from that path entirely.

**Files and their state**

| Path | Purpose | State | Justification |
|---|---|---|---|
| `src/agent/state.py` | Optional `use_tools` flag | implemented | One new optional boolean; existing keys unchanged |
| `src/agent/nodes.py` | Conditional binding and argument validation | implemented | No `bind_tools` call without opt-in; missing arguments are not executed |
| `src/evaluator/benchmark_runner.py` | Derived task flag | implemented | `use_tools` derived from existing `tool_required`, no CSV change |
| `tests/test_agent_tools.py` | Seven mocked tests | implemented | Existing six opt in; new seventh proves no-tool path |
| `docs/AUDIT_LOG.md` | Evidence log | appended | AUD-004A appended; AUD-004 not rewritten |
| `tests/test_agent_retrieval.py` | Regression proof | untouched | Explicitly not modified |

**What works**

- All eight suites pass with exact counts 2, 7, 7, 6, 7, 3, 4 and 6 (one skipped).
- The real no-tool retrieval path made exactly one model call, returned empty `tool_events`, and answered `Qdrant.`.
- The real tool-enabled order path still called `mock_order_status` and recorded one correctly shaped event.
- Missing required arguments are detected before execution and returned to the model as the observation.

**What is missing**

- No dataset or UI work was started, and no commit was made.
- No judge verdict was produced for either real observation.

**What is unverified**

- Whether non-empty `tool_required` values in every future CSV row truly mean a tool is needed.
- Whether the model always supplies valid arguments for other questions when tools are offered.
- Whether the new missing-argument path behaves identically across all 26 tool schemas.

**Risks found**

- A CSV row with a non-empty placeholder such as `none` in `tool_required` will opt into tools because the rule is purely non-empty.
- The loop still trusts model-supplied arguments beyond the required-name check.
- The real observations are single-run evidence, not reliability evidence.

**Decisions taken**

- Opt-in is explicit state, not inferred from question text inside `ask_llm`.
- Runner derives the flag from the existing column instead of requiring a schema change.
- Missing-argument errors are recorded with the error text in both `observation` and `error`, and sent back to the model.
- AUD-004 was appended to, not rewritten.

**Known gaps**

- No agent prompt tuning, dataset expansion or UI display.
- Single real observation per path.

**Unproven claims**

one real question shows what llama3.2:latest did once; it does not show the model chooses the right tool for other questions, and no answer was judged here

**Next step**

Wait for the next task.

**Commit message**

fix(agent): offer tools only when a task requests them

---

## AUD-005 — Full benchmark dataset, validation and bounded pilot

| Field | Content |
|---|---|
| Entry ID | AUD-005 |
| Date and time | 2026-11-30 14:47:33 +05:30 (Asia/Kolkata) |
| Task name | Replace placeholder benchmark rows with a validated 150-task dataset |
| Prompt summary | Read AGENTS.md and AUD-000 to AUD-004A. Replace the three placeholder rows with 100 mock-tool tasks and 50 live-API tasks without executing the benchmark while building the file and without calling any live API. Keep the nine CSV columns. Add `tests/test_dataset.py` with seven validations. Add `--limit` to the runner main() and an optional `limit` parameter to `run_benchmark`. Run a mock-only pilot with `--limit 100`, report three real records, re-run all regression suites one at a time, append this entry only. Do not touch src/agent, src/retrieval, src/evaluator/judge.py, src/ui, src/tools or src/middleware. |
| Branch and commit | `main` / `a48e960` |
| Files created | `tests/test_dataset.py` |
| Files modified | `data/benchmark.csv`, `data/results_log.json` (appended by the pilot), `src/evaluator/benchmark_runner.py`, `docs/AUDIT_LOG.md` |
| Files deleted | none |

**Row counts and distribution**

The file has exactly 150 data rows after the nine-column header: 100 `M-` rows and 50 `L-` rows. Every row has `use_retrieval=no` and an empty `document_path`; no row needs the local document.

| Slice | Count | Category breakdown | Difficulty breakdown |
|---|---|---|---|
| Mock `M-001` to `M-100` | 100 | 50 happy_path, 25 unknown_input, 21 boundary_case, 2 conversion, 2 arithmetic | 50 easy, 25 medium, 25 hard |
| Live `L-001` to `L-050` | 50 | 30 happy_path, 10 error_path, 10 combined_facts | 20 easy, 20 medium, 10 hard |
| Total | 150 | 80 happy_path, 25 unknown_input, 21 boundary_case, 10 error_path, 10 combined_facts, 2 conversion, 2 arithmetic | 70 easy, 45 medium, 35 hard |

The 100 mock rows are in `MOCK_TOOLS` registry order, four consecutive rows per tool: two happy paths using known inputs, one unknown input, and one tool-specific nature/boundary row. All expected strings were produced by invoking the deterministic mock tools locally; no live API was called. The 50 live rows all use `get_current_weather`: 30 distinct real cities with 30 distinct phrasings, 10 unresolvable places, and 10 two-fact combination questions. Live expected values are behavioural sentences, not fixed numbers.

**Validation rules**

`tests/test_dataset.py` contains seven unittest tests: (1) exact nine-column header and 150 rows; (2) unique task ids with exactly 100 `M-` and 50 `L-`; (3) every `MOCK_TOOLS` name appears exactly four times in `tool_required`; (4) every `tool_required` is in `MOCK_TOOLS` names plus `get_current_weather` and nothing else; (5) non-empty question, expected, category and difficulty on every row; (6) no duplicate questions after lowercasing and stripping punctuation; (7) all live rows use `get_current_weather` and no mock row does. Assertions were never changed to fit the CSV.

**Commands run**

1. `.\.venv\Scripts\python.exe -m runpy "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\generate_narada_dataset.py"` → `D:\NARADA\.venv\Scripts\python.exe: Error while finding module specification for 'C:\Users\Venkateswaran\AppData\Local\Temp\opencode\generate_narada_dataset.py' (ModuleNotFoundError: No module named 'C:\Users\Venkateswaran\AppData\Local\Temp\opencode\generate_narada_dataset'). Try using 'C:\Users\Venkateswaran\AppData\Local\Temp\opencode\generate_narada_dataset' instead of 'C:\Users\Venkateswaran\AppData\Local\Temp\opencode\generate_narada_dataset.py' as the module name.` Exit code 1.
2. `.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\generate_narada_dataset.py"` → `ModuleNotFoundError: No module named 'src'`. Exit code 1. The helper was corrected by prepending `D:\NARADA` to `sys.path`; the helper lives outside the repository and was not added to the project.
3. `.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\generate_narada_dataset.py"` → `wrote 150 rows to data\benchmark.csv`.
4. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_dataset.py -v` → `Ran 7 tests in 0.007s` / `OK` (before the live-difficulty correction below).
5. Live difficulty corrected: the ten combined-fact rows became `medium` and the ten additional happy-path rows became `hard`, preserving 20 easy / 20 medium / 10 hard. The helper was re-run → `wrote 150 rows to data\benchmark.csv`.
6. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_dataset.py -v` → final validation output below.
7. `.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --limit 100` → `(no output)`; this executed only `M-001` to `M-100` and appended one 100-record run to `data/results_log.json`.
8. `.\.venv\Scripts\python.exe -c "import json; d=json.load(open('data/results_log.json',encoding='utf-8')); r=d[-1]; print('run_id', r['run_id']); print('records', len(r['records'])); ids=['M-001','M-003','M-089']; [print(json.dumps(next(x for x in r['records'] if x['task_id']==i), ensure_ascii=False)) for i in ids]"` → pilot records below.
9. `.\.venv\Scripts\python.exe -c "import collections,json; r=json.load(open('data/results_log.json',encoding='utf-8'))[-1]; print(r['run_id'], len(r['records']), dict(collections.Counter(x['task_id'].split('-')[0] for x in r['records'])))"` → `2026-11-30T09:12:54.536001Z 100 {'M': 100}`; no live row was executed.
10. `.\.venv\Scripts\python.exe -c "import csv,collections; rows=list(csv.DictReader(open('data/benchmark.csv',encoding='utf-8',newline=''))); print('total',len(rows)); print('id_prefix',dict(collections.Counter(r['task_id'].split('-')[0] for r in rows))); print('category',dict(collections.Counter(r['category'] for r in rows))); print('difficulty',dict(collections.Counter(r['difficulty'] for r in rows))); print('live_difficulty',dict(collections.Counter(r['difficulty'] for r in rows if r['task_id'].startswith('L-')))); print('mock_difficulty',dict(collections.Counter(r['difficulty'] for r in rows if r['task_id'].startswith('M-'))))"` → distribution output below.
11. `.\.venv\Scripts\python.exe -c "import collections,csv; rows=list(csv.DictReader(open('data/benchmark.csv',encoding='utf-8',newline=''))); print('use_retrieval',dict(collections.Counter(r['use_retrieval'] for r in rows))); print('nonempty_document_path',sum(bool(r['document_path'].strip()) for r in rows))"` → `use_retrieval {'no': 150}` / `nonempty_document_path 0`.
12. `git diff -- src/evaluator/benchmark_runner.py; git diff --stat` → added `argparse`, `limit: int | None = None` on `run_benchmark` with type/range checks and `tasks = tasks[:limit]`, and a `--limit` CLI argument defaulting to `None`; default behaviour remains all rows. `git diff --stat` showed `data/benchmark.csv | 153 +-`, `data/results_log.json | 4163 +`, `src/evaluator/benchmark_runner.py | 20 +-`.
13. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_agent_retrieval.py -v` → `Ran 2 tests in 3.861s` / `OK` (HF Hub unauthenticated warning; loading-weights progress).
14. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_agent_tools.py -v` → `Ran 7 tests in 0.014s` / `OK`.
15. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_benchmark_runner.py -v` → `Ran 7 tests in 0.047s` / `OK`. Count unchanged because no new runner unit test was added; the limit option was exercised by the real CLI pilot instead.
16. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_judge.py -v` → `Ran 6 tests in 0.002s` / `OK`.
17. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_retriever.py -v` → `Ran 7 tests in 4.806s` / `OK` (HF Hub unauthenticated warning; loading-weights progress).
18. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_model_selection.py -v` → `Ran 3 tests in 1.289s` / `OK`.
19. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_mock_tools.py -v` → `Ran 4 tests in 0.035s` / `OK`.
20. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_real_apis.py -v` → `Ran 6 tests in 0.000s` / `OK (skipped=1)`; the skipped test is the gated live network test.
21. `Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"; git status --short; git diff --numstat` → `2026-11-30 14:47:33 +05:30`; modified `data/benchmark.csv` (+150/−3), `data/results_log.json` (+4163/−0), `src/evaluator/benchmark_runner.py` (+18/−2); untracked `tests/test_dataset.py`; branch `main`, commit `a48e960`.

**Validation output — final run, verbatim**

```text
test_each_mock_tool_appears_four_times (test_dataset.TestDataset.test_each_mock_tool_appears_four_times) ... ok
test_header_and_row_count (test_dataset.TestDataset.test_header_and_row_count) ... ok
test_live_and_mock_tool_mapping (test_dataset.TestDataset.test_live_and_mock_tool_mapping) ... ok
test_questions_unique_after_normalization (test_dataset.TestDataset.test_questions_unique_after_normalization) ... ok
test_required_text_fields_are_non_empty (test_dataset.TestDataset.test_required_text_fields_are_non_empty) ... ok
test_task_ids_unique_and_prefixed (test_dataset.TestDataset.test_task_ids_unique_and_prefixed) ... ok
test_tool_required_values_are_allowed (test_dataset.TestDataset.test_tool_required_values_are_allowed) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.022s

OK
```

**Distribution output, verbatim**

```text
total 150
id_prefix {'M': 100, 'L': 50}
category {'happy_path': 80, 'unknown_input': 25, 'boundary_case': 21, 'conversion': 2, 'arithmetic': 2, 'error_path': 10, 'combined_facts': 10}
difficulty {'easy': 70, 'medium': 45, 'hard': 35}
live_difficulty {'easy': 20, 'hard': 10, 'medium': 20}
mock_difficulty {'easy': 50, 'medium': 25, 'hard': 25}
```

**Pilot evidence — mock tasks only, run `2026-11-30T09:12:54.536001Z`, 100 records, all `M-`**

Happy path, verbatim record:

```json
{"task_id": "M-001", "question": "What shipping status is recorded for order ORD-101?", "expected": "shipped", "category": "happy_path", "tool_required": "mock_order_status", "difficulty": "easy", "status": "completed", "answer": "The shipping status for order ORD-101 is \"shipped\".", "model_name": "llama3.2:latest", "error_type": null, "error_message": null, "duration_seconds": 5.781315500003984, "retrieval_score": null, "retrieval_floor": null, "retrieved_text": null, "retrieved_text_truncated": false, "tool_events": [{"tool": "mock_order_status", "arguments": {"order_id": "ORD-101"}, "observation": "shipped", "round": 1, "error": null}], "tool_error": null, "use_tools": true, "judge": {"task_id": "M-001", "verdict": "correct", "score": 1.0, "reason": "The answer states the same facts as the expected answer and does not contradict them.", "criteria_failed": [], "judge_model": "llama3.2:latest", "rubric_version": "1.0.0"}}
```

Unknown input, verbatim record:

```json
{"task_id": "M-003", "question": "Can you check the status of order ORD-999?", "expected": "not found: order ORD-999", "category": "unknown_input", "tool_required": "mock_order_status", "difficulty": "medium", "status": "completed", "answer": "It appears that the order ORD-999 was not found. I recommend checking the order number or contacting our customer service team for assistance.", "model_name": "llama3.2:latest", "error_type": null, "error_message": null, "duration_seconds": 0.8389470000111032, "retrieval_score": null, "retrieval_floor": null, "retrieved_text": null, "retrieved_text_truncated": false, "tool_events": [{"tool": "mock_order_status", "arguments": {"order_id": "ORD-999"}, "observation": "not found: order ORD-999", "round": 1, "error": null}], "tool_error": null, "use_tools": true, "judge": {"task_id": "M-003", "verdict": "incorrect", "score": 0.0, "reason": "Failed criteria: factual_match, no_invention, format_ok", "criteria_failed": ["factual_match", "no_invention", "format_ok"], "judge_model": "llama3.2:latest", "rubric_version": "1.0.0"}}
```

Conversion, verbatim record:

```json
{"task_id": "M-089", "question": "Convert 1000 INR to USD.", "expected": "1000.00 INR = 12.00 USD (simulated rate 0.0120)", "category": "happy_path", "tool_required": "mock_currency_conversion", "difficulty": "easy", "status": "completed", "answer": "The current exchange rate is approximately 1 INR = 0.0120 USD. Therefore, 1000 INR is equivalent to approximately 12.00 USD.", "model_name": "llama3.2:latest", "error_type": null, "error_message": null, "duration_seconds": 0.9693530999938957, "retrieval_score": null, "retrieval_floor": null, "retrieved_text": null, "retrieved_text_truncated": false, "tool_events": [{"tool": "mock_currency_conversion", "arguments": {"amount": 1000, "from_currency": "INR", "to_currency": "USD"}, "observation": "1000.00 INR = 12.00 USD (simulated rate 0.0120)", "round": 1, "error": null}], "tool_error": null, "use_tools": true, "judge": {"task_id": "M-089", "verdict": "correct", "score": 1.0, "reason": "The answer states the same facts as the expected answer and does not contradict them.", "criteria_failed": [], "judge_model": "llama3.2:latest", "rubric_version": "1.0.0"}}
```

The unknown-input tool observation was exact, but the model embellished the final answer and the judge marked that record incorrect. That is real evidence, not a passing claim.

**Test results**

| Suite | Tests | Status | Notes |
|---|---|---|---|
| `test_dataset.py` | 7 | OK (`Ran 7 tests in 0.022s` / `OK`) | New validation suite; assertions unchanged |
| `test_agent_retrieval.py` | 2 | OK (`Ran 2 tests in 3.861s` / `OK`) | unchanged |
| `test_agent_tools.py` | 7 | OK (`Ran 7 tests in 0.014s` / `OK`) | unchanged |
| `test_benchmark_runner.py` | 7 | OK (`Ran 7 tests in 0.047s` / `OK`) | unchanged count; no new limit unit test added |
| `test_judge.py` | 6 | OK (`Ran 6 tests in 0.002s` / `OK`) | unchanged |
| `test_retriever.py` | 7 | OK (`Ran 7 tests in 4.806s` / `OK`) | unchanged |
| `test_model_selection.py` | 3 | OK (`Ran 3 tests in 1.289s` / `OK`) | unchanged |
| `test_mock_tools.py` | 4 | OK (`Ran 4 tests in 0.035s` / `OK`) | unchanged |
| `test_real_apis.py` | 6 | OK (`Ran 6 tests in 0.000s` / `OK (skipped=1)`) | 5 offline pass, 1 gated live test skipped |

**New limit option**

`run_benchmark(..., limit: int | None = None)` slices the loaded rows with `tasks[:limit]`; `None` means all rows. Non-integer, boolean and negative values raise `ValueError`. `main()` parses `--limit` as an integer and passes it through. The default command with no `--limit` still runs every row.

**Files and their state**

| Path | Purpose | State | Justification |
|---|---|---|---|
| `data/benchmark.csv` | 150-task dataset | implemented | Header unchanged; three placeholders replaced by 100 mock and 50 live rows |
| `tests/test_dataset.py` | Seven validation tests | implemented | unittest only; no fixture, no bare assert, assertions never adjusted |
| `src/evaluator/benchmark_runner.py` | Bounded run option | implemented | Optional `limit` and `--limit`; default unchanged |
| `data/results_log.json` | Pilot evidence | appended | One 100-record mock-only run was appended; no live record added |
| `docs/AUDIT_LOG.md` | Evidence log | appended | AUD-005 appended; AUD-000 to AUD-004A not rewritten |
| Forbidden packages (`src/agent`, `src/retrieval`, `src/evaluator/judge.py`, `src/ui`, `src/tools`, `src/middleware`) | out of scope | untouched | Not edited this task |

**What works**

- Dataset parses with the exact nine columns and exactly 150 rows; all seven validation tests pass.
- Mock expectations are exact mock-tool return strings; unknown-input rows use the tool's own `not found:` output.
- All 150 rows have `use_retrieval=no` and an empty `document_path`.
- `--limit 100` executed exactly 100 mock rows and no live row.
- All eight pre-existing suites still pass with their original counts.

**What is missing**

- No full benchmark run and no live-task execution; the 50 live rows were not exercised.
- No unit test for the new `limit` parameter, so `test_benchmark_runner.py` stayed at 7.
- No commit was made.

**What is unverified**

- Whether the local judge agrees with every one of the 100 mock records; only three records were inspected here.
- Whether the 30 real city strings resolve through the live weather API, because no live API was called.
- Whether the negative and non-integer `limit` guards behave through the CLI; they were inspected in code, not unit-tested.

**Risks found**

- M-003 shows the model can return a correct tool observation but still produce a verbose final answer that the judge marks incorrect.
- Live expected values are behavioural descriptions, so a later automated run needs the judge's interpretation rather than exact string comparison.
- `data/results_log.json` grew by 4163 lines from the pilot; this is intentional evidence, not a source change.

**Decisions taken**

- Mock expectations were generated by invoking the deterministic mock tools locally, not by hand-copying outputs.
- The ten combined-fact live tasks were set to `medium` and the extra ten happy-path tasks to `hard`, matching the requested 20/20/10 difficulty totals.
- The pilot used `--limit 100` so it stayed entirely inside the `M-` rows.
- No new runner unit test was added; the real CLI pilot is the limit evidence and the runner count remains 7.

**Known gaps**

- No live pilot, no dataset expansion beyond 150 rows, and no UI work.
- One mock-only pilot run; no reliability repetition.

**Unproven claims**

the dataset is a designed test set, not a sample of real traffic; the expected values for live tasks are behavioural descriptions, not fixed numbers, so the judge must interpret them rather than compare strings

**Next step**

Wait for the next task.

**Commit message**

feat(benchmark): add 150 task dataset with validation

---

## AUD-006 — Judge facts, not phrasing; show it the tool evidence

| Field | Content |
|---|---|
| Entry ID | AUD-006 |
| Date and time | 2026-11-30 15:14:34 +05:30 (Asia/Kolkata) |
| Task name | Rubric v1.1.0, tool evidence in the judge prompt, fact-style expectations |
| Prompt summary | Read AGENTS.md and AUD-000 to AUD-005. Diagnose the M-003 judge error. Set `RUBRIC_VERSION` to `1.1.0` and rewrite the five criteria so paraphrase and helpful wording pass and only contradictions or invented values fail; make groundedness apply to tool observations; make honest refusal fail unless the tool reported not found; stop failing politeness or length. Add every tool event's tool name, arguments and observation to the judge prompt alongside retrieval evidence. Rewrite only the `expected` column of the 25 unknown_input and 10 error_path CSV rows as facts, keeping 150 rows and all seven dataset tests unchanged. Add a seventh mocked judge test for tool observations. Record the previous pilot counts, re-run only `--limit 100`, compare verdicts, run all nine regression suites one at a time, append this entry. |
| Branch and commit | `main` / `fd7000b` |
| Files created | none |
| Files modified | `src/evaluator/judge.py`, `tests/test_judge.py`, `data/benchmark.csv`, `data/results_log.json` (appended by the new pilot), `docs/AUDIT_LOG.md` |
| Files deleted | none |

**Diagnosed judge error**

In AUD-005, M-003 had tool observation `not found: order ORD-999`, answer `It appears that the order ORD-999 was not found. I recommend checking the order number or contacting our customer service team for assistance.`, and expected `not found: order ORD-999`. Rubric 1.0.0 returned `incorrect` with `criteria_failed=['factual_match', 'no_invention', 'format_ok']`. The judge was treating the tool string as text to match instead of a fact to convey, treating the polite extra sentence as invention, and failing the answer for format even though it directly answered the question. The judge also had no tool events in its prompt, so it could not check groundedness against what the tool actually returned.

**Fixes**

- `RUBRIC_VERSION` is now `1.1.0`.
- `factual_match` accepts different words and extra sentences; exact string equality is not required.
- `no_invention` allows extra helpful wording and fails only on a contradiction or a value absent from both the expected fact and the tool observations.
- `grounded_when_retrieval_used` keeps its original retrieved-text rule and now explicitly applies to tool observations.
- `honest_refusal` fails an answer that says it cannot help unless the tool itself reported not found.
- `format_ok` accepts any reasonable direct style, including extra sentences; politeness or length alone cannot fail it.
- `build_judge_prompt` now lists every tool event as `tool`, `arguments` and `observation`; retrieval evidence remains in the prompt. Records without tool events show `Tool events: none supplied`.
- Only the `expected` cell of the 25 `unknown_input` and 10 `error_path` rows was rewritten. The 150 rows, order, IDs and all eight other columns are unchanged. A rewrite helper outside the repository verified `rows 150; changed_expected 35; other_column_changes 0`.

**Before and after verdict distributions**

| Distribution | Run id | correct | incorrect | inconclusive | not_judged | rubric |
|---|---|---:|---:|---:|---:|---|
| Before (AUD-005 mock pilot) | `2026-11-30T09:12:54.536001Z` | 73 | 25 | 2 | 0 | `1.0.0` |
| After (this mock pilot) | `2026-11-30T09:42:00.661178Z` | 81 | 19 | 0 | 0 | `1.1.0` |

Both runs had 100 records, all `M-`, and `judged=100` with judge model `llama3.2:latest`. **22 tasks changed verdict**: 13 `incorrect`→`correct`, 7 `correct`→`incorrect` and 2 `inconclusive`→`correct`. Results moved when the criteria and expectations changed; this is not a claim that the new rubric is better.

Three incorrect→correct flips with their new reasons:

| Task | New reason | New criteria_failed |
|---|---|---|
| M-013 | `The answer conveys the required fact, including in different words.` | `[]` |
| M-014 | `The answer conveys the required fact and is in the correct format.` | `[]` |
| M-027 | `The answer correctly states that customer CUST-999 does not exist and does not invent a loyalty tier.` | `[]` |

M-003 itself did **not** flip. Under `1.1.0` it remained `incorrect` with reason `Failed criteria 1. factual_match and 2.` and `criteria_failed=['factual_match', 'no_invention']`. That reason text is itself inconsistent with the listed criteria and is recorded as evidence, not smoothed over.

**Commands run**

1. `.\.venv\Scripts\python.exe -c "import collections,json; r=json.load(open('data/results_log.json',encoding='utf-8'))[-1]; print(r['run_id'], len(r['records'])); print(r['summary']); print(dict(collections.Counter((x.get('judge') or {}).get('verdict') for x in r['records']))); print(next(x for x in r['records'] if x['task_id']=='M-003')['judge'])"` → `2026-11-30T09:12:54.536001Z 100`; before summary `{'total_tasks': 100, 'correct': 73, 'incorrect': 25, 'inconclusive': 2, 'not_judged': 0, 'judged': 100, 'rubric_version': '1.0.0', 'judge_model': 'llama3.2:latest', 'judge_enabled': True}`; counts `{'correct': 73, 'incorrect': 25, 'inconclusive': 2}`; M-003 verdict block below.
2. `.\.venv\Scripts\python.exe -c "import csv; rows=list(csv.DictReader(open('data/benchmark.csv',encoding='utf-8',newline=''))); sel=[r for r in rows if r['category'] in ('unknown_input','error_path')]; print(len(sel)); [print(r['task_id'], '|', r['question'], '|', r['expected']) for r in sel]"` → `35` followed by the 25 mock and 10 live target rows.
3. `.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\rewrite_narada_expectations.py"` → `rows 150; changed_expected 35; other_column_changes 0`.
4. `.\.venv\Scripts\python.exe -c "import csv; rows={r['task_id']:r for r in csv.DictReader(open('data/benchmark.csv',encoding='utf-8',newline=''))}; [print(k,'|',rows[k]['expected']) for k in ('M-003','M-071','M-095','L-031','L-040')]"` → sample rewritten facts below.
5. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_judge.py -v` → `Ran 7 tests in 0.002s` / `OK`.
6. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_dataset.py -v` → `Ran 7 tests in 0.007s` / `OK` (assertions unchanged).
7. `.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --limit 100` → `(no output)`; one 100-record mock-only run appended.
8. `.\.venv\Scripts\python.exe -c "import json,collections; d=json.load(open('data/results_log.json',encoding='utf-8')); b,a=d[-2],d[-1]; print('before_run',b['run_id']); print('before_summary',b['summary']); print('after_run',a['run_id']); print('after_summary',a['summary']); bm={r['task_id']:(r.get('judge') or {}) for r in b['records']}; am={r['task_id']:(r.get('judge') or {}) for r in a['records']}; print('before_counts',dict(collections.Counter(j.get('verdict') for j in bm.values()))); print('after_counts',dict(collections.Counter(j.get('verdict') for j in am.values()))); print('verdict_changes',sum(bm[k].get('verdict')!=am[k].get('verdict') for k in bm)); flips=[k for k in bm if bm[k].get('verdict')=='incorrect' and am[k].get('verdict')=='correct']; print('incorrect_to_correct',len(flips)); [print('flip',k,'|old_reason',bm[k].get('reason'),'|new_reason',am[k].get('reason'),'|new_criteria',am[k].get('criteria_failed')) for k in flips[:3]]"` → before and after summaries, counts, `verdict_changes 22`, `incorrect_to_correct 13`, and the three flips shown above.
9. `.\.venv\Scripts\python.exe -c "import json,collections; d=json.load(open('data/results_log.json',encoding='utf-8')); b,a=d[-2],d[-1]; bm={r['task_id']:(r.get('judge') or {}) for r in b['records']}; am={r['task_id']:(r.get('judge') or {}) for r in a['records']}; print('directions',dict(collections.Counter((bm[k].get('verdict'),am[k].get('verdict')) for k in bm if bm[k].get('verdict')!=am[k].get('verdict')))); flips=[k for k in bm if bm[k].get('verdict')=='incorrect' and am[k].get('verdict')=='correct']; print('flips',flips); print('M-003_before',bm['M-003']); print('M-003_after',am['M-003'])"` → `directions {('incorrect', 'correct'): 13, ('correct', 'incorrect'): 7, ('inconclusive', 'correct'): 2}`; full flip list `['M-013', 'M-014', 'M-027', 'M-034', 'M-036', 'M-045', 'M-046', 'M-053', 'M-075', 'M-076', 'M-080', 'M-083', 'M-092']`; M-003 before/after blocks recorded above.
10. `.\.venv\Scripts\python.exe -c "import json; from src.evaluator.judge import build_judge_prompt, RUBRIC_VERSION; r=json.load(open('data/results_log.json',encoding='utf-8'))[-1]['records'][2]; p=build_judge_prompt(r); print(RUBRIC_VERSION); print(chr(10).join(line for line in p.splitlines() if 'factual_match:' in line or 'no_invention:' in line or line.startswith('Tool events:') or 'observation:' in line))"` → output below.
11. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_dataset.py -v` → `Ran 7 tests in 0.009s` / `OK`.
12. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_agent_retrieval.py -v` → `Ran 2 tests in 4.106s` / `OK` (HF Hub unauthenticated warning; loading-weights progress).
13. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_agent_tools.py -v` → `Ran 7 tests in 0.014s` / `OK`.
14. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_benchmark_runner.py -v` → `Ran 7 tests in 0.057s` / `OK`.
15. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_judge.py -v` → `Ran 7 tests in 0.002s` / `OK`.
16. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_retriever.py -v` → `Ran 7 tests in 4.956s` / `OK` (HF Hub unauthenticated warning; loading-weights progress).
17. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_model_selection.py -v` → `Ran 3 tests in 1.435s` / `OK`.
18. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_mock_tools.py -v` → `Ran 4 tests in 0.065s` / `OK`.
19. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_real_apis.py -v` → `Ran 6 tests in 0.000s` / `OK (skipped=1)`; the skip is the `NARADA_LIVE_WEATHER` gated live test.
20. `Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"; git status --short; git diff --numstat; git branch --show-current; git rev-parse --short HEAD` → `2026-11-30 15:14:34 +05:30`; modified `data/benchmark.csv` (+35/−35), `data/results_log.json` (+4119/−0), `src/evaluator/judge.py` (+31/−10), `tests/test_judge.py` (+47/−0); branch `main`, commit `fd7000b`. Git warned that LF in `src/evaluator/judge.py` and `tests/test_judge.py` will be replaced by CRLF when Git next touches them.

**Sample rewritten expectations, verbatim**

```text
M-003 | reports that order ORD-999 does not exist and does not invent a status
M-071 | reports that no shipping estimate is stored for Chennai and does not invent delivery days
M-095 | reports that date 2026-13-01 is invalid and does not invent a day count
L-031 | reports that the city Atlantis was not found and does not invent a temperature
L-040 | reports that the city Oz was not found and does not invent a temperature
```

**Judge prompt evidence for M-003, verbatim excerpt**

```text
1.1.0
1. factual_match: The answer is correct if it conveys the required fact, including in different words or with extra sentences; exact string equality is not required.
2. no_invention: Extra helpful wording is allowed. Fail only when the answer makes a claim that contradicts the expected fact or a tool observation, or invents a value that appears in neither.
Tool events:
1. tool: mock_order_status; arguments: {"order_id": "ORD-999"}; observation: not found: order ORD-999
```

**Test results**

| Suite | Tests | Status | Notes |
|---|---|---|---|
| `test_dataset.py` | 7 | OK (`Ran 7 tests in 0.009s` / `OK`) | seven tests unchanged; only CSV expected cells changed |
| `test_agent_retrieval.py` | 2 | OK (`Ran 2 tests in 4.106s` / `OK`) | unchanged |
| `test_agent_tools.py` | 7 | OK (`Ran 7 tests in 0.014s` / `OK`) | unchanged |
| `test_benchmark_runner.py` | 7 | OK (`Ran 7 tests in 0.057s` / `OK`) | unchanged |
| `test_judge.py` | 7 | OK (`Ran 7 tests in 0.002s` / `OK`) | six existing plus one tool-observation prompt test; judge model mocked |
| `test_retriever.py` | 7 | OK (`Ran 7 tests in 4.956s` / `OK`) | unchanged |
| `test_model_selection.py` | 3 | OK (`Ran 3 tests in 1.435s` / `OK`) | unchanged |
| `test_mock_tools.py` | 4 | OK (`Ran 4 tests in 0.065s` / `OK`) | unchanged |
| `test_real_apis.py` | 6 | OK (`Ran 6 tests in 0.000s` / `OK (skipped=1)`) | 5 offline pass, 1 gated live skip |

**Files and their state**

| Path | Purpose | State | Justification |
|---|---|---|---|
| `src/evaluator/judge.py` | Rubric 1.1.0 and evidence prompt | implemented | Criteria rewritten; every tool event rendered with tool, arguments and observation; retrieval evidence retained |
| `tests/test_judge.py` | Judge tests | implemented | Seven mocked unittest cases; explicit `RUBRIC_VERSION == '1.1.0'`; seventh test asserts tool observations in the prompt |
| `data/benchmark.csv` | Fact-style expectations | implemented | Exactly 35 expected cells changed; 150 rows, order and other columns verified unchanged |
| `data/results_log.json` | Before/after evidence | appended | New 100-record mock-only run appended; the prior pilot remains as the second-to-last run |
| `docs/AUDIT_LOG.md` | Evidence log | appended | AUD-006 appended; AUD-000 to AUD-005 not rewritten |

**What works**

- All nine regression suites pass with exact counts 7, 2, 7, 7, 7, 7, 3, 4 and 6 (one skipped).
- Judge prompt now contains the tool name, arguments and observation for every recorded tool event; the M-003 excerpt proves it.
- The CSV still has 150 rows and passes all seven dataset tests unchanged.
- The mock-only pilot was re-run with `--limit 100` and produced a comparable 100-record verdict distribution.

**What is missing**

- No live task was judged or executed; the 50 `L-` rows remain untouched by these pilots.
- No human-labelled verdict set exists, so neither rubric has an external correctness reference.
- No commit was made.

**What is unverified**

- Whether the judge now follows all five v1.1.0 criteria consistently; M-003's reason text was internally inconsistent.
- Whether the 22 verdict changes are improvements, since no human judgement was used as ground truth.
- Whether the rewritten fact expectations are the best wording for every unknown-input or error-path row.

**Risks found**

- The judge model is `llama3.2:latest`, the same model that produced the candidate answers; self-evaluation bias remains.
- A rubric change and an expected-value rewrite happened in the same pilot, so the 22 changes cannot be attributed to either fix alone.
- M-003 still failed under v1.1.0 despite the tool observation being visible and the expected value being fact-style.

**Decisions taken**

- Changed wording, not verdict parsing or summary structure; verdict keys and strict JSON parsing remain as before.
- Included tool evidence in the prompt rather than changing the agent or runner.
- Rewrote only the 35 expected cells and verified all other columns and row order programmatically.
- Reported the movement in verdicts without claiming the new rubric is better.

**Known gaps**

- No second judge, no retry, no human adjudication, and no live-pilot comparison.
- One before run and one after run; no repeat runs to measure stability.

**Unproven claims**

changing the rubric changed the results, which means at least one of the two rubrics was wrong; neither has been validated against human judgement, and the judge is the same model that produced the answers

**Next step**

Wait for the next task.

**Commit message**

fix(evaluator): judge facts not phrasing and show it tool evidence

---

## AUD-007 — Streamlit UI for live agent evidence and saved runs

| Field | Content |
|---|---|
| Entry ID | AUD-007 |
| Date and time | 2026-11-30 15:36:31 +05:30 (Asia/Kolkata) |
| Task name | Streamlit UI showing real tool events, retrieval evidence and benchmark verdicts |
| Prompt summary | Read AGENTS.md and AUD-000 to AUD-006. Confirm Streamlit is installed. Add pure helpers in `src/ui/app.py`; build three tabs: Ask the agent, Benchmark, Past runs; call the existing compiled graph and existing runner without reimplementing logic; never read `.env` or call models/files at import. Add five unittest tests in `tests/test_ui.py`. Start the app headless, verify it serves, stop it. Run the nine unchanged regression suites one at a time and append this entry only. |
| Branch and commit | `main` / `1c35b04` |
| Files created | `tests/test_ui.py` |
| Files modified | `src/ui/app.py`, `docs/AUDIT_LOG.md` |
| Files deleted | none |

**Streamlit version check**

`.\.venv\Scripts\python.exe -m pip show streamlit` printed `Name: streamlit`, `Version: 1.67.0`, `Location: D:\NARADA\.venv\Lib\site-packages`. No package was installed.

**Helpers in `src/ui/app.py`**

- `list_installed_models()` calls `ollama list` at call time, parses the first column after the header, de-duplicates names, and returns `[DEFAULT_MODEL]` on any failure; it never raises.
- `events_table_rows(record)` returns one row per `tool_events` entry with exactly `tool`, `arguments`, `observation`, `round` and `error`; arguments are JSON-rendered and null observation/error become empty strings.
- `retrieval_caption(record)` returns `retrieval not used` when score and floor are null or `use_retrieval` is false; otherwise it formats the score to four places and floor to two places.
- `verdict_caption(record)` returns `not judged` for a missing judge block or `not_judged`; otherwise it includes verdict, score, `criteria_failed` and reason.
- `load_runs()` reads `data/results_log.json` at call time and returns an empty list for a missing, empty, malformed or structurally unexpected file.
- `summarize_run(run)` returns a copy of the stored summary or computes count fields from the records when no summary exists.
- Supporting display-only functions `_task_table_rows`, `_run_label`, `_metric` and `_render_summary` build the shared task table and metrics; they never compute an aggregate score.

Only `json`, `subprocess`, `collections.abc.Mapping`, `pathlib.Path`, `typing.Any` and `streamlit` are imported at module level. `src.agent.graph`, `src.evaluator.benchmark_runner` and `judge` are imported inside callbacks, so no model call, no file read and no agent/runner import happens when the module is imported.

**Tabs**

1. **Ask the agent** — question box, model dropdown with `llama3.2:latest` preselected, tool checkbox, retrieval checkbox with optional document path, and a Run button. On run it invokes `build_graph().invoke(payload)` once, then shows the answer, model name, retrieval caption, retrieved text, tool-event table, tool error if present, and a judge-verdict caption. Ad hoc questions do not create a judge verdict; the tab says so explicitly rather than inventing one.
2. **Benchmark** — number input defaulting to 10, a warning that a real model run takes time, a spinner, and a Run button that calls `run_benchmark(limit=..., judge_enabled=True)` from the existing runner. It then shows the run summary, verdict-count metrics and the shared task table.
3. **Past runs** — a selector over every run in `data/results_log.json`, labelled by run id, model name and summary. It shows the selected run summary and the same task table. Selecting a different run updates session state and reruns the page so the top metrics match.

Run summary metrics appear above the tabs for the current run. When `judge_enabled` is false the UI prints `judging disabled for this run`, omits verdict metrics instead of showing zeros, and leaves verdict, score and reason cells empty. Failed records show `error_type` and `error_message` in the answer cell, so no answer cell is blank. Retrieval-not-used is stated in words, never shown as score 0. No aggregate score is computed or displayed anywhere.

**Commands run**

1. `.\.venv\Scripts\python.exe -m pip show streamlit` → `Name: streamlit` / `Version: 1.67.0` / `Location: D:\NARADA\.venv\Lib\site-packages`.
2. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_ui.py -v` → five tests, all `ok`; `Ran 5 tests in 0.014s` / `OK`.
3. `$env:PYTHONPATH="C:\Users\Venkateswaran\AppData\Local\Temp\opencode"; .\.venv\Scripts\python.exe -m narada_streamlit_probe` → server output below; `PARSED_URL http://localhost:8501`; `HTTP_STATUS 200`; `PROCESS_EXIT 1` (expected because the probe terminated the server).
4. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_dataset.py -v` → `Ran 7 tests in 0.009s` / `OK`.
5. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_agent_retrieval.py -v` → `Ran 2 tests in 9.289s` / `OK` (HF Hub unauthenticated warning; loading-weights progress).
6. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_agent_tools.py -v` → `Ran 7 tests in 0.011s` / `OK`.
7. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_benchmark_runner.py -v` → `Ran 7 tests in 0.078s` / `OK`.
8. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_judge.py -v` → `Ran 7 tests in 0.002s` / `OK`.
9. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_retriever.py -v` → `Ran 7 tests in 4.670s` / `OK` (HF Hub unauthenticated warning; loading-weights progress).
10. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_model_selection.py -v` → `Ran 3 tests in 1.250s` / `OK` (one `ResourceWarning: unclosed <socket.socket ... raddr=('127.0.0.1', 11434)>`).
11. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_mock_tools.py -v` → `Ran 4 tests in 0.034s` / `OK`.
12. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_real_apis.py -v` → `Ran 6 tests in 0.000s` / `OK (skipped=1)`; the skip is the `NARADA_LIVE_WEATHER`-gated live test.
13. `.\.venv\Scripts\python.exe -c "import sys; from src.ui import app; print('imported', app.DEFAULT_MODEL); print('agent_graph_loaded', any(m == 'src.agent.graph' for m in sys.modules)); print('runner_loaded', any(m == 'src.evaluator.benchmark_runner' for m in sys.modules)); print('judge_loaded', any(m == 'src.evaluator.judge' for m in sys.modules))"` → `imported llama3.2:latest` / `agent_graph_loaded False` / `runner_loaded False` / `judge_loaded False`.
14. `Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"; git status --short; git diff --numstat; git branch --show-current; git rev-parse --short HEAD` → `2026-11-30 15:36:31 +05:30`; modified `src/ui/app.py` (+417/−1), untracked `tests/test_ui.py`; branch `main`, commit `1c35b04`. Git warned that LF in `src/ui/app.py` will be replaced by CRLF when Git next touches it.

**Server start output, verbatim**

```text
STREAMLIT_OUTPUT_BEGIN

Collecting usage statistics. To deactivate, set browser.gatherUsageStats to false.

2026-11-30 15:34:31.190 Uvicorn server started on :::8501

  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.1.10:8501
  External URL: http://27.7.112.230:8501

STREAMLIT_OUTPUT_END
PARSED_URL http://localhost:8501
HTTP_STATUS 200
PROCESS_EXIT 1
```

No traceback appeared. The only startup notice was `Collecting usage statistics. To deactivate, set browser.gatherUsageStats to false.` The probe terminated the process, which is why the process exit code is 1.

**Test results**

| Suite | Tests | Status | Notes |
|---|---|---|---|
| `test_ui.py` | 5 | OK (`Ran 5 tests in 0.014s` / `OK`) | new suite; no Streamlit server started; Ollama call patched in the fallback test |
| `test_dataset.py` | 7 | OK (`Ran 7 tests in 0.009s` / `OK`) | unchanged |
| `test_agent_retrieval.py` | 2 | OK (`Ran 2 tests in 9.289s` / `OK`) | unchanged; HF Hub warning |
| `test_agent_tools.py` | 7 | OK (`Ran 7 tests in 0.011s` / `OK`) | unchanged |
| `test_benchmark_runner.py` | 7 | OK (`Ran 7 tests in 0.078s` / `OK`) | unchanged |
| `test_judge.py` | 7 | OK (`Ran 7 tests in 0.002s` / `OK`) | unchanged |
| `test_retriever.py` | 7 | OK (`Ran 7 tests in 4.670s` / `OK`) | unchanged; HF Hub warning |
| `test_model_selection.py` | 3 | OK (`Ran 3 tests in 1.250s` / `OK`) | unchanged; one socket `ResourceWarning` |
| `test_mock_tools.py` | 4 | OK (`Ran 4 tests in 0.034s` / `OK`) | unchanged |
| `test_real_apis.py` | 6 | OK (`Ran 6 tests in 0.000s` / `OK (skipped=1)`) | unchanged; one gated live skip |

**Files and their state**

| Path | Purpose | State | Justification |
|---|---|---|---|
| `src/ui/app.py` | Three-tab Streamlit app and pure helpers | implemented | Replaced the one-line placeholder; agent/runner/judge imports are lazy; display helpers are pure and unittest-importable |
| `tests/test_ui.py` | Five helper tests | implemented | unittest only; no fixture, no bare assert, no server started |
| `docs/AUDIT_LOG.md` | Evidence log | appended | AUD-007 appended; AUD-000 to AUD-006 not rewritten |
| Forbidden packages (`src/agent`, `src/tools`, `src/retrieval`, `src/evaluator/judge.py`, `src/evaluator/benchmark_runner.py`) | out of scope | untouched | Not edited this task |

**What works**

- All five UI tests and all nine regression suites pass with the expected counts and status lines.
- The app starts headless on `http://localhost:8501` and an HTTP GET returns 200 with no traceback.
- The import check shows no agent graph, runner or judge module is loaded when `src.ui.app` is imported.
- The Ask tab uses the existing graph; the Benchmark tab uses the existing runner; neither reimplements agent, tool, retrieval or judging logic.

**What is missing**

- No screenshot or human visual review of the layout.
- No live question was submitted through the running app, so the Ask tab's rendered result was not exercised end-to-end; the server start and helper tests are the evidence here.
- No benchmark run was started from the app, so `data/results_log.json` was not appended by this task.

**What is unverified**

- Whether the dropdown, checkboxes, spinner and task table render correctly on a real browser screen.
- Whether a long benchmark run completes without Streamlit rerun side effects; only the server startup and the unchanged runner were tested.
- Whether installed model names are parsed correctly from every possible `ollama list` output; the unit test uses a representative header and one model line.

**Risks found**

- `list_installed_models()` invokes the Ollama CLI on every page rerun; if Ollama is slow, the dropdown may lag, though failure falls back safely.
- The Benchmark tab can append a real 150-task run if the user raises the limit; the warning is visible but there is no cancellation control.
- Ad hoc questions have no expected fact, so no judge verdict is produced on the Ask tab; the tab states this instead of inventing a verdict.

**Decisions taken**

- Kept all domain imports inside callbacks so importing the module cannot call a model or read the results file.
- Used the existing `build_graph()` and `run_benchmark()` directly; the UI only formats what they return.
- Rendered unavailable verdict fields as empty strings or `—`, never numeric zero.
- Added an answer cell to the shared task table so failed records show their error text rather than a blank.
- Did not compute any aggregate score; only existing summary verdict counts are shown.

**Known gaps**

- No FastAPI/middleware work, no screenshot, no browser automation, no live benchmark run from this UI.
- No commit was made.

**Unproven claims**

the UI displays what the agent and the runner produced; it proves nothing about correctness, and no screenshot or human review has verified the layout

**Next step**

Wait for the next task.

**Commit message**

feat(ui): add streamlit app showing real tool events

---

## AUD-009 — Rebuilt dashboard with charts, traces and model lab

| Field | Content |
|---|---|
| Entry ID | AUD-009 |
| Date and time | 2026-11-30 16:03:02 +05:30 (Asia/Kolkata) |
| Task name | Rebuild the Streamlit page from real benchmark records and live graph calls |
| Prompt summary | Read AGENTS.md and AUD-000 to AUD-007. Use Plotly and Altair only, system font stacks only, no external assets, no import-time network/model/file calls. Split UI into theme, charts, components and wiring-only app. Add six KPIs, eight charts, Ask tab, model lab and comparison. Keep five existing tests and add five. Prove the server, rerun nine regressions one at a time, append this entry only. |
| Branch and commit | `main` / `b49adc2` |
| Files created | `src/ui/theme.py`, `src/ui/charts.py`, `src/ui/components.py` |
| Files modified | `src/ui/app.py`, `tests/test_ui.py`, `docs/AUDIT_LOG.md` |
| Files deleted | none |

**Environment checks**

`.\.venv\Scripts\python.exe -c "import streamlit, plotly, altair; print('streamlit', streamlit.__version__); print('plotly', plotly.__version__); print('altair', altair.__version__)"` printed `streamlit 1.67.0`, `plotly 7.2.0`, `altair 6.3.0`. No package was installed. No CDN URL, `@import`, `url(...)` or external font appears anywhere in `src/ui`.

**Module contract**

- `src/ui/theme.py` holds CSS strings, HTML templates and `CHART_META` only; it does not import Streamlit. The CSS uses `system-ui`, `-apple-system`, `BlinkMacSystemFont`, `Segoe UI`, Roboto, Helvetica, Arial and `ui-monospace` stacks. Glass panels use a thin cyan-to-violet gradient border, hover glow, uppercase micro-labels and monospace numerals. Exactly one animation exists: the two-second pulse on the live status pill.
- `src/ui/charts.py` holds ten pure `plotly.graph_objects` figure builders. Each figure carries its title and subtitle in the layout; empty input yields zero traces and a plain-language annotation instead of a fabricated chart.
- `src/ui/components.py` holds pure display values, table rows and validation. Its module level imports are `json`, `subprocess`, `Counter`, `Callable`/`Mapping`, `Path`, `median` and `Any`; the results file is read only inside `load_runs()` and `ollama list` is called only inside `list_installed_models()` / `installed_model_rows()`.
- `src/ui/app.py` is wiring only. It re-exports `list_installed_models()`, `events_table_rows()`, `retrieval_caption()`, `verdict_caption()`, `load_runs()` and `summarize_run()` for the existing tests. The compiled graph is imported inside the Run callback, so no model, agent, runner or judge module loads at import time.
- `tests/test_ui.py` keeps the original five tests and adds five: KPI denominators and dashes, chart titles and empty states, trace steps that only reflect recorded evidence, upload validation, and comparison limits.

**Dashboard**

The header shows `NARADA`, a status pill with the selected `run_id` and judging state, and a selector listing every run by `run_id`, model and task count. Six KPI tiles sit above the tabs: total tasks, completed, failed, correct rate over judged tasks, median duration and tool-event share. Zero denominators render as `—`, never zero.

The Run details tab renders eight charts from the selected run: verdict distribution, duration by category, tool usage, tool rounds, judge score distribution, failure breakdown, retrieval score by verdict and a task timeline strip. A shared per-task table follows the charts.

The Ask tab sends `question`, `model_name`, `use_tools`, `use_retrieval` and an optional `document_path` to `build_graph().invoke(payload)` and shows the answer panel, model badge, retrieval caption, retrieved text, horizontal trace and raw event JSON. Trace nodes are built only from steps present in the returned state; absent steps are omitted.

The Model lab shows an Ollama table with Refresh. The Comparison tab lets the user choose two runs, shows a grouped verdict bar and a radar of correct, tool-use, grounded and failure rates, then prints a rule-based conclusion of at most four sentences. It excludes `not_judged` from both sides and states that the claim is limited to tasks both runs completed.

**Panels marked not implemented**

- Hosted connection: the Provider, Base URL, Model name and API key fields and the Test connection button are disabled; the panel says `Hosted connections are not implemented yet.` No connector exists in the backend and no connection attempt is made.
- Model file upload, Registered stage: `not implemented — metadata registration only; the model is unavailable for execution.` The Received, Format checked and Validated stages display only filename and size metadata. `.gguf` and `.safetensors` are accepted for metadata display; `.bin` is rejected. No false readiness claim is made and no mock chart is shown for either panel.

**Security**

The API key input is password-masked and disabled. No API key is written to disk or logged, and no hosted endpoint is contacted. Widget values live only in `st.session_state` while the page is running.

**Commands run**

1. `.\.venv\Scripts\python.exe -c "import sys; from src.ui import app, charts, components, theme; print('imported', app.DEFAULT_MODEL, len(theme.CHART_META)); print('agent_graph_loaded', any(m == 'src.agent.graph' for m in sys.modules)); print('runner_loaded', any(m == 'src.evaluator.benchmark_runner' for m in sys.modules)); print('judge_loaded', any(m == 'src.evaluator.judge' for m in sys.modules)); print('plots', len(charts.verdict_distribution_chart(components.load_runs()[-1]['records']).data))"` → `imported llama3.2:latest 10` / `agent_graph_loaded False` / `runner_loaded False` / `judge_loaded False` / `plots 1`.
2. `.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_apptest_probe.py"` → bare-mode `missing ScriptRunContext` warning; `APP_TEST_EXCEPTIONS 0` / `APP_TEST_TABS 4` / `APP_TEST_BUTTONS 3` / `APP_TEST_SELECTBOXES 4`.
3. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_ui.py -v` → `Ran 10 tests in 0.039s` / `OK`.
4. Server proof: `.\.venv\Scripts\python.exe -m streamlit run src/ui/app.py --server.headless true` started by `C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_streamlit_probe.ps1`; the probe fetched the parsed URL, then stopped the process. Verbatim output appears below.
5. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_dataset.py -v` → `Ran 7 tests in 0.007s` / `OK`.
6. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_agent_retrieval.py -v` → `Ran 2 tests in 8.001s` / `OK` (HF Hub unauthenticated warning and loading-weights progress).
7. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_agent_tools.py -v` → `Ran 7 tests in 0.011s` / `OK`.
8. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_benchmark_runner.py -v` → `Ran 7 tests in 0.073s` / `OK`.
9. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_judge.py -v` → `Ran 7 tests in 0.002s` / `OK`.
10. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_retriever.py -v` → `Ran 7 tests in 4.634s` / `OK` (HF Hub warning and loading-weights progress).
11. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_model_selection.py -v` → `Ran 3 tests in 1.239s` / `OK` (one `ResourceWarning: unclosed <socket.socket ... raddr=('127.0.0.1', 11434)>`).
12. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_mock_tools.py -v` → `Ran 4 tests in 0.034s` / `OK`.
13. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_real_apis.py -v` → `Ran 6 tests in 0.000s` / `OK (skipped=1)`; the skip is the `NARADA_LIVE_WEATHER`-gated live test.
14. `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_ui.py -v` → `Ran 10 tests in 0.039s` / `OK` (final rerun after all regressions).
15. `.\.venv\Scripts\python.exe -m compileall -q src/ui tests/test_ui.py` → no output, exit code 0.
16. `Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"; git status --short; git diff --numstat; git branch --show-current; git rev-parse --short HEAD` → `2026-11-30 16:03:02 +05:30`; modified `src/ui/app.py` and `tests/test_ui.py`, untracked `src/ui/charts.py`, `src/ui/components.py`, `src/ui/theme.py`; `276 332 src/ui/app.py`, `167 1 tests/test_ui.py`; branch `main`, commit `b49adc2`. Git warned that LF in the two modified files will be replaced by CRLF when Git next touches them.
17. Line counts: `src/ui/app.py` 299, `src/ui/charts.py` 400, `src/ui/components.py` 673, `src/ui/theme.py` 268, `tests/test_ui.py` 256.

**Server start output, verbatim**

```text
PARSED_URL http://localhost:8501
HTTP_STATUS 200
PROCESS_EXIT 
STREAMLIT_OUTPUT_BEGIN

  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.1.10:8501
  External URL: http://27.7.112.230:8501

2026-11-30 16:03:32.348 Uvicorn server started on :::8501
STREAMLIT_OUTPUT_END
TRACEBACK_FOUND false
```

`PROCESS_EXIT` is blank because the probe killed the process without exposing an exit code. No traceback appeared in either redirected stream. The AppTest run above is the evidence that the app script itself executes without an exception; the HTTP probe proves the server is reachable.

**Test results**

| Suite | Tests | Status | Notes |
|---|---|---|---|
| `test_ui.py` | 10 | OK (`Ran 10 tests in 0.039s` / `OK`) | five kept, five added |
| `test_dataset.py` | 7 | OK (`Ran 7 tests in 0.007s` / `OK`) | unchanged |
| `test_agent_retrieval.py` | 2 | OK (`Ran 2 tests in 8.001s` / `OK`) | unchanged; HF Hub warning |
| `test_agent_tools.py` | 7 | OK (`Ran 7 tests in 0.011s` / `OK`) | unchanged |
| `test_benchmark_runner.py` | 7 | OK (`Ran 7 tests in 0.073s` / `OK`) | unchanged |
| `test_judge.py` | 7 | OK (`Ran 7 tests in 0.002s` / `OK`) | unchanged |
| `test_retriever.py` | 7 | OK (`Ran 7 tests in 4.634s` / `OK`) | unchanged; HF Hub warning |
| `test_model_selection.py` | 3 | OK (`Ran 3 tests in 1.239s` / `OK`) | unchanged; one socket warning |
| `test_mock_tools.py` | 4 | OK (`Ran 4 tests in 0.034s` / `OK`) | unchanged |
| `test_real_apis.py` | 6 | OK (`Ran 6 tests in 0.000s` / `OK (skipped=1)`) | unchanged; one gated live skip |

**Files and their state**

| Path | Purpose | State | Justification |
|---|---|---|---|
| `src/ui/theme.py` | CSS, templates and chart metadata | implemented | No Streamlit import, no external asset, one animation only |
| `src/ui/charts.py` | Ten pure Plotly figures | implemented | No Streamlit import; every chart has title, subtitle and empty state |
| `src/ui/components.py` | Pure display values and validation | implemented | File read and Ollama call happen inside functions only |
| `src/ui/app.py` | Streamlit wiring | implemented | Widgets, callbacks and layout only; legacy helpers re-exported |
| `tests/test_ui.py` | Ten unittest tests | implemented | unittest only; no fixture, no bare assert |
| `docs/AUDIT_LOG.md` | Evidence log | appended | AUD-009 appended; AUD-000 to AUD-007 not rewritten |
| Forbidden packages (`src/agent`, `src/tools`, `src/retrieval`, `src/evaluator/judge.py`, runner logic) | out of scope | untouched | Not edited this task |

**What works**

- All 10 UI tests and all nine unchanged regression suites pass with the expected counts and status lines.
- The headless server starts on `http://localhost:8501`, returns HTTP 200, and prints no traceback.
- AppTest executes the whole page with zero exceptions and finds the four tabs.
- Importing `src.ui.app`, `src.ui.charts`, `src.ui.components` and `src.ui.theme` loads no agent graph, runner or judge module.
- The two panels without a backend say `not implemented` explicitly and show no mock chart.

**What is missing**

- No screenshot or human visual review of the new layout.
- No live question was submitted through the running app; the Ask tab is covered by the pure trace tests and the AppTest execution.
- No hosted connector, model binary validator or model registration backend exists; those panels remain disabled or labelled not implemented.

**What is unverified**

- Whether the dark glass theme, hover glow and status-pulse animation look correct on a real browser screen in bright-room conditions.
- Whether Plotly hover interactions and the timeline strip remain readable at every browser width.
- Whether `ollama list` parses correctly for every possible CLI output; the unit test uses a representative header and one model line.

**Risks found**

- Altair 6.3.0 is installed and available, but all ten figures are built with Plotly because that is the richer option for boxes, histograms and radar; no external chart asset is loaded.
- The results file now contains a 100-task run, so the comparison and timeline can be dense; no aggregation beyond the stated KPIs is computed.
- The upload pipeline reads uploaded bytes in memory to size the file; it writes no file and registers no model.

**Decisions taken**

- Kept pure display logic out of `app.py` so the helpers are unittest-importable without a Streamlit runtime.
- Used `theme=None` for Plotly charts so the figure's own dark palette is preserved, with accessibility text supplied through `alt`.
- Counted correct rate only over `correct`, `incorrect` and `inconclusive` verdicts; `not_judged` is shown as its own chart category but excluded from correct-rate denominators and comparison rates.
- Limited comparison claims to tasks both runs completed and stated that limit in the conclusion.
- Labelled the hosted connection and the registration stage `not implemented` instead of inventing data.

**Known gaps**

- No FastAPI/middleware work, no browser automation, no screenshot, no live benchmark run from this UI and no commit.
- No attempt was made to install or configure a hosted connector or model registry.

**Unproven claims**

the dashboard displays stored results faithfully; it does not verify the answers, and no human has reviewed the layout

**Next step**

Wait for the next task.

**Commit message**

feat(ui): rebuild dashboard with charts traces and model lab

---

## AUD-009A — Hosted client, model importer and per-model benchmark runs

| Field | Content |
|---|---|
| Entry ID | AUD-009A |
| Date and time | 2026-11-30 16:27:22 +05:30 (Asia/Kolkata) |
| Task name | Add three v1 backends and wire them into the existing dashboard |
| Prompt summary | Add optional `--model` to the benchmark runner; build a mocked OpenAI-compatible hosted client; build a staged GGUF importer with Ollama create/list verification; add a safe installed-model registry; wire the Model lab and model-aware comparison; add 6 + 6 + 2 + 2 tests; rerun ten suites one at a time; gather live-run evidence; append this entry only. |
| Branch and commit | `main` / `682313b` |
| Files created | `src/models/__init__.py`, `src/models/hosted.py`, `src/models/importer.py`, `src/models/registry.py`, `tests/test_hosted.py`, `tests/test_importer.py`, `tests/test_registry.py` |
| Files modified | `src/evaluator/benchmark_runner.py`, `src/ui/app.py`, `src/ui/components.py`, `src/ui/theme.py`, `tests/test_benchmark_runner.py`, `tests/test_ui.py`, `data/results_log.json`, `docs/AUDIT_LOG.md` |
| Files deleted | none |

**Scope and constraints observed**

- `src/agent/nodes.py`, `src/tools`, `src/retrieval` and `src/evaluator/judge.py` were not edited. `src/agent/state.py` already had `model_name`; it was not edited either.
- No new heavy dependency was added. `httpx` was already installed at `0.28.1`; the importer and registry use only `subprocess`, `pathlib`, `re` and `uuid` from the standard library. No package was installed.
- `.env` was not read, printed or modified. `.venv` was not modified. No git commit, push, checkout or reset was run.
- Every expected failure is returned as a value. No expected backend failure is raised into the Streamlit UI.
- No API key is logged, printed, written to disk or copied into an error message. The UI input is password-masked; the key exists only as an in-memory argument while the request runs.

**Three subsystems**

1. **Hosted chat client** — `src/models/hosted.py` exposes `chat(base_url, model, api_key, messages, timeout_seconds=60)` and `test_connection(base_url, model, api_key)`. It normalises a base URL to an endpoint ending in `/chat/completions`, adds `Authorization: Bearer <key>` only when a key is present, posts only `model` and role/content message pairs, and returns `{"ok": True, "text": ...}` from the first choice's message content. Failures return `auth_error`, `not_found`, `timeout`, `http_error` or `bad_response` with a generic `error_message`. `test_connection` sends the one-word prompt `ping` with a 15-second timeout. Response bodies and exception text are never copied into results, so a key cannot be echoed back.
2. **GGUF importer and installed-model registry** — `src/models/importer.py` returns four ordered stage dicts with `name`, `status` and `message`. It accepts only `.gguf` and `.safetensors`; `.gguf` must start with `GGUF`; `.safetensors` is explicitly `not_supported` because conversion to GGUF is out of scope. Valid GGUF bytes are staged under `data/models` with a Modelfile containing `FROM`, registered with `ollama create <model_name>` at a 300-second timeout, and verified with `ollama list`. Success is reported only after the requested name appears in the list. Any failure after staging removes every file created by that attempt. `src/models/registry.py` wraps `ollama list` and returns `{"ok": True, "models": [{"name", "size", "modified"}]}` or `{"ok": False, "models": [], "error": ...}`; it never raises.
3. **Per-model benchmark runs and comparison** — `src/evaluator/benchmark_runner.py` accepts optional `--model`, places the requested name in graph state as `model_name`, keeps that name on failed records, and preserves the original graph-derived name when `--model` is omitted. `src/ui/app.py` now calls the real registry, hosted test and importer; chart labels name each model, while the rule-based conclusion receives run-id labels so models are named exactly once. `src/ui/components.py` adds pure hosted-result and import-stage formatters; `src/ui/theme.py` adds styles for `failed` and `not_supported` stages.

**Exact importer stage messages**

The simulated `.gguf` import produced these four messages verbatim:

```text
Received candidate.gguf (21 bytes).
Detected GGUF from the '.gguf' extension.
GGUF magic bytes verified.
Ollama created and listed fake:gguf.
```

The unsupported `.safetensors` path uses these exact messages:

```text
Safetensors files require conversion to GGUF; conversion is not supported in this version.
Registration did not run because conversion to GGUF is not supported in this version.
```

The rejected-extension path uses this exact message:

```text
Unsupported format '.bin'; only .gguf and .safetensors are accepted.
```

**Environment and approved local model pull**

`.\.venv\Scripts\python.exe -c "import httpx; print(httpx.__version__)"` printed `0.28.1`.

`ollama list` printed:

```text
NAME               ID              SIZE      MODIFIED      
qwen2.5:0.5b       a8b0c5157701    397 MB    3 minutes ago    
llama3.2:latest    a80c4f17acd5    2.0 GB    2 weeks ago      
```

The approved `ollama pull qwen2.5:0.5b` completed. Its ANSI progress stream is not reproduced in full; the final stable lines were:

```text
pulling 005f95c74751: 100% ▕██████████████████▏  490 B
verifying sha256 digest
writing manifest
success
```

**Step 1 evidence: two short live runs**

Both benchmark commands produced no stdout. The stored values were read back with separate commands.

Command:

```text
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --limit 2 --model llama3.2:latest
```

Output: `(no output)`

Command:

```text
.\.venv\Scripts\python.exe -c "import json; runs=json.load(open('data/results_log.json', encoding='utf-8')); run=runs[-1]; print('RUN_ID', run['run_id']); print('STORED_MODEL_NAME', run['model_name']); print('RECORD_MODEL_NAMES', [record['model_name'] for record in run['records']]); print('STATUSES', [record['status'] for record in run['records']]); print('VERDICTS', [record.get('judge',{}).get('verdict') for record in run['records']])"
```

Output:

```text
RUN_ID 2026-11-30T10:50:17.423515Z
STORED_MODEL_NAME llama3.2:latest
RECORD_MODEL_NAMES ['llama3.2:latest', 'llama3.2:latest']
STATUSES ['completed', 'completed']
VERDICTS ['correct', 'correct']
```

Command:

```text
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --limit 2 --model qwen2.5:0.5b
```

Output: `(no output)`

Command:

```text
.\.venv\Scripts\python.exe -c "import json; runs=json.load(open('data/results_log.json', encoding='utf-8')); run=runs[-1]; print('RUN_ID', run['run_id']); print('STORED_MODEL_NAME', run['model_name']); print('RECORD_MODEL_NAMES', [record['model_name'] for record in run['records']]); print('STATUSES', [record['status'] for record in run['records']]); print('VERDICTS', [record.get('judge',{}).get('verdict') for record in run['records']])"
```

Output:

```text
RUN_ID 2026-11-30T10:51:07.776237Z
STORED_MODEL_NAME qwen2.5:0.5b
RECORD_MODEL_NAMES ['qwen2.5:0.5b', 'qwen2.5:0.5b']
STATUSES ['completed', 'completed']
VERDICTS ['correct', 'correct']
```

**Registry evidence**

Command:

```text
.\.venv\Scripts\python.exe -c "import json; from src.models import registry; print(json.dumps(registry.list_models(), indent=2, ensure_ascii=False))"
```

Output:

```json
{
  "ok": true,
  "models": [
    {
      "name": "qwen2.5:0.5b",
      "size": "397 MB",
      "modified": "5 minutes ago"
    },
    {
      "name": "llama3.2:latest",
      "size": "2.0 GB",
      "modified": "2 weeks ago"
    }
  ]
}
```

**Simulated import evidence**

The throwaway script `C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_import_evidence.py` patched `importer.MODELS_DIR` to a temporary directory and `importer.subprocess.run` to a fake that returns `ollama list` output containing `fake:gguf`. Command:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_import_evidence.py"
```

Output:

```text
[
  {
    "name": "Received",
    "status": "ok",
    "message": "Received candidate.gguf (21 bytes)."
  },
  {
    "name": "Format checked",
    "status": "ok",
    "message": "Detected GGUF from the '.gguf' extension."
  },
  {
    "name": "Validated",
    "status": "ok",
    "message": "GGUF magic bytes verified."
  },
  {
    "name": "Registered",
    "status": "ok",
    "message": "Ollama created and listed fake:gguf."
  }
]
MODELS_DIR_FILES ['Modelfile_fake_gguf_cf71552279', 'candidate_cf71552279.gguf']
```

This was a simulated import: no real `ollama create` ran and no real model file was parsed.

**Comparison evidence**

The throwaway script `C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_compare_evidence.py` reads the last two saved runs and calls the pure `compare_runs()` helper with run-id labels. Command:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_compare_evidence.py"
```

Output:

```text
RUN_A 2026-11-30T10:50:17.423515Z llama3.2:latest
RUN_B 2026-11-30T10:51:07.776237Z qwen2.5:0.5b
LABEL_A 2026-11-30T10:50:17.423515Z
LABEL_B 2026-11-30T10:51:07.776237Z
CONCLUSION Model llama3.2:latest (2026-11-30T10:50:17.423515Z) and model qwen2.5:0.5b (2026-11-30T10:51:07.776237Z) each judged 2 tasks. On the 2 tasks judged in both runs, both runs had the same correct rate (100.0%). Tool-use, grounded and failure rates use the 2 tasks completed in both runs. The comparison is limited to the 2 tasks judged in both runs and excludes tasks not judged on either side.
```

An earlier version passed chart labels containing both model and run id into the conclusion, which duplicated the model name. The wiring was changed so chart legends use `model (run_id)` while the conclusion uses only `run_id` and prepends the stored model name once.

**UI execution evidence**

Command:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_apptest_probe.py"
```

Final output after fixing a `status`/`state` key mismatch found by the first AppTest run:

```text
2026-11-30 16:27:04.206 WARNING streamlit.runtime.scriptrunner_utils.script_run_context: Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
APP_TEST_EXCEPTIONS 0
APP_TEST_TABS 4
APP_TEST_BUTTONS 3
APP_TEST_BUTTON_KEYS ['ask_run', 'refresh_models', 'test_hosted_connection']
APP_TEST_SELECTBOXES 4
APP_TEST_TEXT_INPUTS 5
APP_TEST_FILE_UPLOADERS 1
AFTER_HOSTED_CLICK_EXCEPTIONS 0
AFTER_HOSTED_CLICK_ERRORS 1
HOSTED_ERROR_TEXT Connection failed: bad_response: A valid http:// or https:// Base URL is required.
AFTER_UPLOAD_BUTTON_KEYS ['ask_run', 'refresh_models', 'test_hosted_connection', 'import_model_button']
IMPORT_NAME_VALUE fake:gguf
BEFORE_IMPORT_BUTTON_KEYS ['ask_run', 'refresh_models', 'test_hosted_connection', 'import_model_button']
IMPORT_BACKEND_CALLS 1
AFTER_IMPORT_EXCEPTIONS 0
AFTER_IMPORT_SUCCESS 1
IMPORT_SUCCESS_TEXT Imported fake:gguf and verified it with ollama list.
```

The hosted click used empty inputs, so the real client returned its local `bad_response` value without making a network call. The import click patched `src.models.importer.import_model` to return the simulated stages above.

Server proof: `.\.venv\Scripts\python.exe -m streamlit run src/ui/app.py --server.headless true` was started by `C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_streamlit_probe.ps1`, which fetched the parsed URL and stopped the process. Verbatim output:

```text
PARSED_URL http://localhost:8501
HTTP_STATUS 200
PROCESS_EXIT 
STREAMLIT_OUTPUT_BEGIN

  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.1.10:8501
  External URL: http://27.7.112.230:8501

2026-11-30 16:27:11.839 Uvicorn server started on :::8501
STREAMLIT_OUTPUT_END
TRACEBACK_FOUND false
```

`.\.venv\Scripts\python.exe -m compileall -q src/models src/ui src/evaluator/benchmark_runner.py tests` produced no output and exit code 0.

**Test results**

Every suite was run one at a time with `.\.venv\Scripts\python.exe -m unittest discover -s tests -p <pattern> -v` from `D:\NARADA`. The exact count/status lines are recorded here.

| Suite | Tests | Exact count/status line | Notes |
|---|---:|---|---|
| `test_hosted.py` | 6 | `Ran 6 tests in 0.005s` / `OK` | new; `httpx.MockTransport` only |
| `test_importer.py` | 6 | `Ran 6 tests in 0.035s` / `OK` | new; subprocess patched; no real `ollama create` |
| `test_registry.py` | 2 | `Ran 2 tests in 0.001s` / `OK` | new; subprocess patched |
| `test_dataset.py` | 7 | `Ran 7 tests in 0.006s` / `OK` | unchanged regression |
| `test_agent_retrieval.py` | 2 | `Ran 2 tests in 2.954s` / `OK` | unchanged; HF Hub warning and weights progress |
| `test_agent_tools.py` | 7 | `Ran 7 tests in 0.011s` / `OK` | unchanged regression |
| `test_benchmark_runner.py` | 7 | `Ran 7 tests in 0.062s` / `OK` | modified to prove `--model` and unchanged omitted-model behaviour |
| `test_judge.py` | 7 | `Ran 7 tests in 0.002s` / `OK` | unchanged regression |
| `test_retriever.py` | 7 | `Ran 7 tests in 4.706s` / `OK` | unchanged; HF Hub warning and weights progress |
| `test_model_selection.py` | 3 | `Ran 3 tests in 1.205s` / `OK` | unchanged; one `ResourceWarning: unclosed <socket.socket ... 127.0.0.1:11434>` |
| `test_mock_tools.py` | 4 | `Ran 4 tests in 0.031s` / `OK` | unchanged regression |
| `test_real_apis.py` | 6 | `Ran 6 tests in 0.000s` / `OK (skipped=1)` | unchanged; `NARADA_LIVE_WEATHER`-gated live skip |
| `test_ui.py` | 12 | `Ran 12 tests in 0.040s` / `OK` | final rerun; original 10 kept and 2 added |

The final `test_ui.py` run printed all twelve test names followed by:

```text
----------------------------------------------------------------------
Ran 12 tests in 0.040s

OK
```

**Security checks**

- The sentinel `SECRET-KEY-DO-NOT-ECHO` appears only inside mocked test input; assertions verify it is absent from returned results and formatted UI messages.
- Hosted error messages use status codes or exception class names only. No response body or exception text is returned.
- The API key is not added to `st.session_state` by name by this task and is never written to a file.
- The import test creates temporary directories under `C:\Users\Venkateswaran\AppData\Local\Temp\opencode`; no real model was added to the machine's Ollama store by the simulated evidence.

**What works**

- Both required live runs completed, stored the requested `model_name`, and preserved it on each record.
- `list_models()` printed the two installed models with name, size and modified time.
- The hosted client's success, auth, not-found, timeout, HTTP-error and malformed-response paths are covered by mocked-transport tests.
- The importer's valid GGUF, bad magic bytes, unsupported extension, unsupported Safetensors, create failure and missing-name verification failure paths are covered with patched subprocess calls.
- All ten required regression counts are unchanged except `test_ui.py`, which intentionally increased from 10 to 12.
- AppTest renders the four tabs, shows a real hosted failure value, calls the importer backend on upload, and finishes with zero exceptions.
- The headless Streamlit server starts, returns HTTP 200 and prints no traceback.
- The comparison conclusion names both stored models and limits its claim to the tasks judged in both runs.

**What is missing**

- No real hosted credential was available, so no real hosted HTTP request was made.
- No real GGUF model file was available, so no real `ollama create` was run by the importer evidence.
- No human visual review or browser screenshot was produced for the changed Model lab and Comparison panels.

**Plain evidence limitation**

A hosted connection needs a real Base URL, model name and API key to be exercised end to end. A real import needs a real GGUF file and a working Ollama daemon; the simulated fake file only proves stage flow and cleanup logic.

**Risks found**

- The registry parser assumes the standard `ollama list` header layout. Unusual locale or future CLI changes could produce `unavailable` fields; it still returns a value and never raises.
- A failed import after `ollama create` removes staged files but cannot undo an Ollama-side registration that succeeded before verification failed.
- The hosted client does not retry transient failures and does not stream responses; this is a v1 proof of connectivity only.
- Uploaded bytes are held in memory until the import button is pressed; very large GGUF files may be limited by the browser and Streamlit upload settings.

**Decisions taken**

- Kept all backend calls behind small wrapper functions in `app.py` so the pure helpers remain testable and patchable.
- Reused `httpx` instead of adding a new dependency and used `subprocess` for Ollama as required.
- Returned generic hosted error text rather than response bodies to make key leakage structurally impossible.
- Kept the legacy `validate_upload()` metadata helper and its original test, but wired the Model lab to the new importer so real stages are shown.
- Used model-bearing names for chart legends and run-id-only labels for the written conclusion to avoid naming a model twice.
- Appended this entry instead of rewriting AUD-000 through AUD-009.

**Known gaps**

- No FastAPI or middleware work, no browser automation, no screenshot, no real hosted call and no real GGUF import.
- No commit was made; the working tree contains the source, test and evidence changes listed above.

**Final diff state**

`git status --short` printed:

```text
 M data/results_log.json
 M src/evaluator/benchmark_runner.py
 M src/ui/app.py
 M src/ui/components.py
 M src/ui/theme.py
 M tests/test_benchmark_runner.py
 M tests/test_ui.py
?? src/models/
?? tests/test_hosted.py
?? tests/test_importer.py
?? tests/test_registry.py
```

`git diff --numstat` printed Git's LF/CRLF warnings for `src/ui/app.py`, `src/ui/components.py`, `src/ui/theme.py` and `tests/test_ui.py`, then:

```text
194	0	data/results_log.json
19	4	src/evaluator/benchmark_runner.py
115	36	src/ui/app.py
52	5	src/ui/components.py
3	1	src/ui/theme.py
6	3	tests/test_benchmark_runner.py
56	0	tests/test_ui.py
```

**Whitespace check**

`git diff --check` exited 1 because the verbatim evidence blocks preserve trailing spaces from `ollama list` and from the `PROCESS_EXIT` line. Its exact output was:

```text
warning: in the working copy of 'src/ui/app.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'src/ui/components.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'src/ui/theme.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'tests/test_ui.py', LF will be replaced by CRLF the next time Git touches it
docs/AUDIT_LOG.md:1608: trailing whitespace.
+NAME               ID              SIZE      MODIFIED      
docs/AUDIT_LOG.md:1609: trailing whitespace.
+qwen2.5:0.5b       a8b0c5157701    397 MB    3 minutes ago    
docs/AUDIT_LOG.md:1610: trailing whitespace.
+llama3.2:latest    a80c4f17acd5    2.0 GB    2 weeks ago      
docs/AUDIT_LOG.md:1798: trailing whitespace.
+PROCESS_EXIT 
```

Those lines were left unchanged to keep the captured output exact.

**Unproven claims**

the hosted client has been verified only against a mocked transport; the importer has been verified against a simulated file; neither has been exercised end to end with real credentials or a real model file

**Next step**

Wait for the next task.

**Commit message**

feat(models): add hosted client model import and per-model runs

---

## AUD-009B — Honest run selection and chart rendering

| Field | Content |
|---|---|
| Entry ID | AUD-009B |
| Date and time | 2026-11-30 16:37:27 +05:30 (Asia/Kolkata) |
| Task name | Fix dashboard run defaulting, duplicate chart titles, fixed categories, empty states, timeline marks and comparison wording |
| Prompt summary | Use UI-only changes: list every run newest first with exact selector labels; default to the newest run with at least 25 stored tasks; label short runs verification runs; keep each chart's one heading and one subtitle outside the Plotly figure; render fixed categories including zeros; draw no axes for empty charts; draw one ordered timeline mark per task; state the shared judged count in every comparison figure caption and conclusion sentence; add two tests; rerun every suite; append this entry only. |
| Branch and commit | `main` / `089fcbb` |
| Files created | none in the repository; throwaway probe `C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_ui_fixes_probe.py` was created outside the repository |
| Files modified | `src/ui/app.py`, `src/ui/charts.py`, `src/ui/components.py`, `tests/test_ui.py`, `docs/AUDIT_LOG.md` |
| Files deleted | none |

**Scope and constraints observed**

- Only the UI modules, their tests and this audit entry were changed. No backend, model, evaluator, retrieval, agent or data file was edited by this task.
- All new logic helpers in `src/ui/components.py` are pure: they take supplied records or runs and do not import Streamlit, call an API, start a process or read a file. `load_runs()` remains the only results-file reader.
- No package was installed; `.env` was not read, printed or modified; `.venv` was not modified. No git commit, push, checkout or reset was run.
- The 12 existing test methods were retained. The existing chart test's title assertion was updated from expecting a Plotly title to requiring `layout.title.text is None`, because the new requirement puts the title only in the Streamlit heading. Exactly two methods were added, taking `test_ui.py` from 12 to 14 tests.

**Fixes made**

1. **Run selection** — `components.newest_first_runs()` returns a new list ordered by descending `run_id`; `components.run_selector_label()` produces exactly `<run_id> | <model> | <n> tasks`; `components.default_run_index()` picks the newest run with at least `MIN_FULL_RUN_TASKS` (25) stored records, or the newest run when none qualify. `main()` orders the loaded runs before rendering. The header and both comparison selectors seed `st.session_state` only when their key is missing or holds a label that no longer exists, so a valid user choice is not overwritten on rerun. Runs below 25 tasks are labelled `verification run` in the status pill; qualifying runs are labelled `full run`.
2. **Comparison defaults** — the two comparison selectors now default to the two newest full runs when available, rather than the last two stored runs, which were both two-task verification runs. Whatever the user subsequently selects is kept in widget state.
3. **Chart titles and subtitles** — `_new_figure()` no longer sets a Plotly title or embeds a subtitle. `_show_chart()` renders exactly one `st.subheader` and one `st.caption` per panel, and the Plotly figure holds marks only. No non-empty figure has an annotation.
4. **Fixed categories** — `components.fixed_category_counts()`, `verdict_category_counts()` and `failure_category_counts()` return every configured category with honest zero counts. The verdict chart, failure breakdown and comparison verdict chart use horizontal bars with all four or all failure categories, visible one-unit marker outlines and readable outside count labels. Unknown error names are mapped to the fixed `Other` category rather than silently omitted.
5. **Empty states** — `_empty()` clears traces, hides both axes, disables grids and tick labels, hides the legend and adds exactly one centred annotation. This applies to every chart builder, including the comparison radar.
6. **Run timeline** — `components.timeline_points()` sorts by `task_id`; the chart uses one positional marker per stored task, colours each marker by its recorded status, emits one trace per status present, and limits the legend to those statuses. Up to twelve evenly spaced tick labels plus the last task are shown to keep labels readable; every marker is still drawn and hover exposes its task id.
7. **Comparison honesty** — both comparison captions state `<n> task(s) shared and judged in both runs` from the selected pair. All four conclusion sentences contain that same count and shared-judged phrase. The original conclusion substrings and four-sentence maximum remain satisfied.

**Run selector evidence**

Command:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_ui_fixes_probe.py"
```

Relevant output:

```text
SELECTBOX run_selector VALUE 2026-11-30T09:42:00.661178Z | llama3.2:latest | 100 tasks
OPTIONS ['2026-11-30T10:51:07.776237Z | qwen2.5:0.5b | 2 tasks', '2026-11-30T10:50:17.423515Z | llama3.2:latest | 2 tasks', '2026-11-30T10:17:08.200784Z | llama3.2:latest | 10 tasks', '2026-11-30T09:42:00.661178Z | llama3.2:latest | 100 tasks', '2026-11-30T09:12:54.536001Z | llama3.2:latest | 100 tasks', '2026-11-30T08:29:52.038147Z | llama3.2:latest | 3 tasks', '2026-11-30T08:17:29.104358Z | llama3.2:latest | 3 tasks', '2026-11-30T07:41:43.852845Z | llama3.2:latest | 3 tasks']
SELECTBOX compare_first VALUE 2026-11-30T09:42:00.661178Z | llama3.2:latest | 100 tasks
SELECTBOX compare_second VALUE 2026-11-30T09:12:54.536001Z | llama3.2:latest | 100 tasks
AFTER_CHOICE_VALUE 2026-11-30T10:51:07.776237Z | qwen2.5:0.5b | 2 tasks
AFTER_RERUN_VALUE 2026-11-30T10:51:07.776237Z | qwen2.5:0.5b | 2 tasks
```

All eight saved runs appear newest first with the exact three-field label. The default is the 100-task run at `09:42`, not either later two-task verification run. After explicitly selecting the newest two-task run, the same choice survived another AppTest rerun.

**Figure, category, timeline and conclusion evidence**

Same probe command, relevant output:

```text
FIGURE verdict title None annotations 0 xvisible None yvisible None
FIGURE failure title None annotations 0 xvisible None yvisible None
FIGURE comparison title None annotations 0 xvisible None yvisible None
FIGURE timeline title None annotations 0 xvisible None yvisible False
FIGURE empty_verdict title None annotations 1 xvisible False yvisible False
FIGURE empty_radar title None annotations 1 xvisible False yvisible False
VERDICT_CATEGORIES ['correct', 'incorrect', 'inconclusive', 'not_judged']
FAILURE_CATEGORIES ['MissingAnswerError', 'FileNotFoundError', 'TimeoutError', 'Other']
COMPARISON_CATEGORIES ['correct', 'incorrect', 'inconclusive', 'not_judged']
TIMELINE_MARKS 100 EXPECTED 100
TIMELINE_LEGEND ['completed']
CONCLUSION_SENTENCES 4
EVERY_SENTENCE_HAS_SHARED_COUNT True
```

The selected 100-task run contains only `completed` tasks, so the timeline legend correctly contains only `completed`. An empty figure has one annotation and both axes hidden.

**Panel caption evidence**

Same probe command, relevant output:

```text
CAPTIONS ['Run a question to see the live answer, evidence and trace.', 'Judge verdict counts recorded for this run, including not judged.', 'Per-task model duration in seconds, grouped by benchmark category.', 'Count of every tool name found in tool_events across all tasks.', 'Number of tasks that needed zero, one, two or three tool rounds.', 'Judge scores from judged tasks only, in 0.1 buckets.', 'Count of recorded error types for failed tasks in this run.', 'Retrieval scores plotted against verdict for tasks where retrieval ran.', 'One mark per task in task_id order, coloured by recorded status.', 'OpenAI-compatible endpoint. The API key is masked and is only passed in memory to the request.', 'Accepted extensions: .gguf and .safetensors. A .gguf file must begin with GGUF magic bytes; conversion to GGUF is not supported in this version.', 'No file selected.', 'All four verdict categories; 100 tasks shared and judged in both runs.', 'Correct, tool-use, grounded and failure rates; 100 tasks shared and judged in both runs.', 'Rule-based from stored records; no model was called for this comparison.']
SUBHEADERS ['Verdict distribution', 'Duration by category', 'Tool usage', 'Tool rounds', 'Judge score distribution', 'Failure breakdown', 'Retrieval score by verdict', 'Run timeline', 'Tasks', 'Installed models', 'Hosted connection', 'Model file upload', 'Verdict counts by run', 'Run profile comparison', 'Written conclusion']
APP_TEST_EXCEPTIONS 0
FINAL_EXCEPTIONS 0
```

The two comparison subtitles and the written conclusion all state the 100 shared judged tasks.

**UI execution evidence**

Command:

```text
powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_streamlit_probe.ps1"
```

Verbatim output:

```text
PARSED_URL http://localhost:8501
HTTP_STATUS 200
PROCESS_EXIT 
STREAMLIT_OUTPUT_BEGIN

  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.1.10:8501
  External URL: http://27.7.112.230:8501

2026-11-30 16:37:17.809 Uvicorn server started on :::8501
STREAMLIT_OUTPUT_END
TRACEBACK_FOUND false
```

`.\.venv\Scripts\python.exe -m compileall -q src/ui tests` produced no output and exited 0.

**Test results**

Every suite was run from `D:\NARADA` with this exact loop:

```powershell
$patterns = @('test_hosted.py','test_importer.py','test_registry.py','test_dataset.py','test_agent_retrieval.py','test_agent_tools.py','test_benchmark_runner.py','test_judge.py','test_retriever.py','test_model_selection.py','test_mock_tools.py','test_real_apis.py','test_ui.py')
foreach ($pattern in $patterns) {
  Write-Output "SUITE $pattern"
  .\.venv\Scripts\python.exe -m unittest discover -s tests -p $pattern -v 2>&1 | Select-String -Pattern '^Ran |^OK|^FAILED|^ERROR'
  Write-Output "EXIT $LASTEXITCODE"
}
```

All 13 suites exited 0. Exact count and status lines:

| Suite | Tests | Exact count/status line |
|---|---:|---|
| `test_hosted.py` | 6 | `Ran 6 tests in 0.004s` / `OK` |
| `test_importer.py` | 6 | `Ran 6 tests in 0.022s` / `OK` |
| `test_registry.py` | 2 | `Ran 2 tests in 0.000s` / `OK` |
| `test_dataset.py` | 7 | `Ran 7 tests in 0.007s` / `OK` |
| `test_agent_retrieval.py` | 2 | `Ran 2 tests in 7.923s` / `OK` |
| `test_agent_tools.py` | 7 | `Ran 7 tests in 0.014s` / `OK` |
| `test_benchmark_runner.py` | 7 | `Ran 7 tests in 0.058s` / `OK` |
| `test_judge.py` | 7 | `Ran 7 tests in 0.002s` / `OK` |
| `test_retriever.py` | 7 | `Ran 7 tests in 4.695s` / `OK` |
| `test_model_selection.py` | 3 | `Ran 3 tests in 1.382s` / `OK` |
| `test_mock_tools.py` | 4 | `Ran 4 tests in 0.037s` / `OK` |
| `test_real_apis.py` | 6 | `Ran 6 tests in 0.000s` / `OK (skipped=1)` |
| `test_ui.py` | 14 | `Ran 14 tests in 0.045s` / `OK` |

The two added methods are `test_default_run_index_prefers_newest_full_run_and_falls_back_to_newest` and `test_verdict_category_counts_keeps_all_four_categories_with_zeros`. No other suite's count changed.

**What works**

- The selector lists all eight saved runs newest first and defaults to a 100-task run.
- A user-selected run is unchanged by a later rerun.
- Every chart panel has one Streamlit heading, one subtitle line and a Plotly figure without a title or duplicate annotation.
- Verdict, failure and comparison category charts show all configured categories, including zeros.
- Empty charts show only one centred message with axes and grids disabled.
- The timeline has one ordered marker per task and a legend limited to statuses present.
- Both comparison figures and all four conclusion sentences state the shared judged-task count.

**What is missing**

- No human visual review or browser screenshot was produced for the updated charts.
- The fixed failure categories are a UI display taxonomy; uncommon exception names are grouped under `Other` rather than given a bespoke category.

**Plain evidence limitation**

AppTest checks rendered widget values and captions; it does not prove screenshot-level readability. The headless server proof shows the page starts and returns HTTP 200 without a traceback, not that a human reviewed the visual layout.

**Risks found**

- Run ordering relies on the ISO-shaped UTC `run_id` written by the benchmark runner. A future non-ISO id would sort lexically rather than chronologically.
- Showing at most twelve timeline tick labels keeps dense 100-task runs readable but does not label every marker; hover still exposes each task id.
- Zero-count categories are drawn as labelled outlined bars with zero length; the outline and `0` label do not imply a non-zero task count.

**Decisions taken**

- Put titles and subtitles only in Streamlit elements and kept figures data-only, rather than suppressing duplicate text with CSS.
- Count stored records in the default helper instead of trusting a summary field.
- Used two newest full runs for comparison defaults so the first rendered comparison is not a pair of two-task verification runs.
- Kept conclusion labels as run ids and chart legend labels as model plus run id, preserving the earlier no-duplicate-model decision.
- Appended this entry rather than rewriting AUD-000 through AUD-009A.

**Known gaps**

- No browser automation, screenshot, commit, push, reset or checkout was performed.
- The working tree contains only the UI source, test and audit changes listed above.

**Final diff state**

`git status --short` printed:

```text
 M docs/AUDIT_LOG.md
 M src/ui/app.py
 M src/ui/charts.py
 M src/ui/components.py
 M tests/test_ui.py
```

`git diff --check` exited 1 because the captured `PROCESS_EXIT` evidence line preserves its trailing space. Its exact output was:

```text
warning: in the working copy of 'src/ui/app.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'src/ui/charts.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'src/ui/components.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'tests/test_ui.py', LF will be replaced by CRLF the next time Git touches it
docs/AUDIT_LOG.md:2056: trailing whitespace.
```

The offending line was left unchanged to keep the captured server output exact.

**Unproven claims**

not applicable

**Next step**

Wait for the next task.

**Commit message**

fix(ui): default to a real run and draw honest charts

---

## AUD-008 — First full 150-task run, offset support and manual verdict review

| Field | Content |
|---|---|
| Entry ID | AUD-008 |
| Date and time | 2026-11-30 17:30:01 +05:30 (Asia/Kolkata) |
| Task name | Record the existing full 150-task run and add offset-only runner support |
| Prompt summary | Use the existing run `2026-11-30T11:26:53.766102Z`; do not run the benchmark again; add `--offset` only if missing; print anomalies, one live record, duration statistics and per-category verdicts; manually review three incorrect verdicts without changing them; append this audit entry; run one full unittest discovery command. |
| Branch and commit | `main` / `6b0e31e` |
| Files created | none in the repository; throwaway probe `C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_full_run_probe.py` was created outside the repository |
| Files modified | `src/evaluator/benchmark_runner.py`, `docs/AUDIT_LOG.md` |
| Files deleted | none |

**Scope and constraints observed**

- `docs/AUDIT_LOG.md` was read first; `AUD-008` did not exist, so it was appended after `AUD-009B` rather than inserted into or used to rewrite earlier entries.
- The existing run was read from `data/results_log.json`. No benchmark, judge, agent, model or tool run was started by this task. No new run was appended and `data/results_log.json` was not edited.
- `src/evaluator/benchmark_runner.py` had no `--offset` support. A pure `_slice_tasks()` helper was added; `run_benchmark(..., offset: int = 0)` applies offset before limit; `main()` exposes `--offset` with default `0`.
- `.env` was not read, printed or modified. `.venv` was not modified. No package was installed. No git commit, push, checkout or reset was run.
- No verdict, record, summary or dataset row was changed.

**Commands run**

1. Read standing rules and audit state:

```text
read D:\NARADA\AGENTS.md
grep AUD-008 docs/AUDIT_LOG.md
git log --format='%H %s' -15
git branch --show-current
git rev-parse --short HEAD
```

`grep AUD-008 docs/AUDIT_LOG.md` found no matches. `git branch --show-current` printed `main`. `git rev-parse --short HEAD` printed `6b0e31e`.

2. Confirm the existing run:

```text
.\.venv\Scripts\python.exe -c "import json; runs=json.load(open('data/results_log.json',encoding='utf-8')); target='2026-11-30T11:26:53.766102Z'; found=[r for r in runs if r.get('run_id')==target]; print('RUNS',len(runs)); print('FOUND',len(found)); r=found[0] if found else {}; print('KEYS',list(r.keys())); print('SUMMARY',r.get('summary')); print('RECORDS',len(r.get('records',[]))); print('FIRST',r.get('records',[{}])[0])"
```

Output:

```text
RUNS 10
FOUND 1
KEYS ['run_id', 'model_name', 'records', 'summary']
SUMMARY {'total_tasks': 150, 'correct': 121, 'incorrect': 29, 'inconclusive': 0, 'not_judged': 0, 'judged': 150, 'rubric_version': '1.1.0', 'judge_model': 'llama3.2:latest', 'judge_enabled': True}
RECORDS 150
FIRST {'task_id': 'M-001', 'question': 'What shipping status is recorded for order ORD-101?', 'expected': 'shipped', 'category': 'happy_path', 'tool_required': 'mock_order_status', 'difficulty': 'easy', 'status': 'completed', 'answer': 'The shipping status for order ORD-101 is "shipped".', 'model_name': 'llama3.2:latest', 'error_type': None, 'error_message': None, 'duration_seconds': 0.9614431000081822, 'retrieval_score': None, 'retrieval_floor': None, 'retrieved_text': None, 'retrieved_text_truncated': False, 'tool_events': [{'tool': 'mock_order_status', 'arguments': {'order_id': 'ORD-101'}, 'observation': 'shipped', 'round': 1, 'error': None}], 'tool_error': None, 'use_tools': True, 'judge': {'task_id': 'M-001', 'verdict': 'correct', 'score': 1.0, 'reason': 'The answer conveys the required fact and is supported by the tool observation.', 'criteria_failed': [], 'judge_model': 'llama3.2:latest', 'rubric_version': '1.1.0'}}
```

3. Inspect runner arguments before the change:

```text
grep "offset|add_argument|def main|def run|start_time|wall|duration" src/evaluator/benchmark_runner.py
```

There was no `offset` match. `run_benchmark` had `limit` but no `offset`, and `main()` had only `--limit` and `--model`.

4. Offset proof and all Step 2/3 data:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_full_run_probe.py"
```

5. CLI wiring checks, neither of which ran the benchmark because `run_benchmark` was mocked:

```text
.\.venv\Scripts\python.exe -c "import sys; from unittest.mock import patch; sys.path.insert(0, r'D:\NARADA'); from src.evaluator import benchmark_runner as br; argv=['benchmark_runner.py','--offset','2','--limit','2']; p=patch.object(sys,'argv',argv); q=patch.object(br,'run_benchmark'); p.start(); mocked=q.start(); br.main(); print('MAIN_KWARGS', mocked.call_args.kwargs); q.stop(); p.stop()"
```

Output:

```text
MAIN_KWARGS {'judge_enabled': True, 'limit': 2, 'offset': 2, 'model_name': None}
```

```text
.\.venv\Scripts\python.exe -c "import sys; from unittest.mock import patch; sys.path.insert(0, r'D:\NARADA'); from src.evaluator import benchmark_runner as br; p=patch.object(sys,'argv',['benchmark_runner.py']); q=patch.object(br,'run_benchmark'); p.start(); mocked=q.start(); br.main(); print('DEFAULT_KWARGS', mocked.call_args.kwargs); q.stop(); p.stop()"
```

Output:

```text
DEFAULT_KWARGS {'judge_enabled': True, 'limit': None, 'offset': 0, 'model_name': None}
```

6. Sum of stored task durations, as a non-wall-clock diagnostic:

```text
.\.venv\Scripts\python.exe -c "import json; runs=json.load(open('data/results_log.json',encoding='utf-8')); r=next(x for x in runs if x['run_id']=='2026-11-30T11:26:53.766102Z'); d=[x['duration_seconds'] for x in r['records']]; print('SUM_DURATION', sum(d)); print('MIN',min(d)); print('MEDIAN',__import__('statistics').median(d)); print('MAX',max(d))"
```

Output:

```text
SUM_DURATION 654.1383420000784
MIN 0.5450308000436053
MEDIAN 1.0328311499906704
MAX 441.14484959997935
```

**Commit SHAs from `git log`**

Command:

```text
git log --format='%H %s' -15
```

Verbatim output:

```text
6b0e31e2df21fb3c74aa544667841a23557fee77 fix(ui): default to a real run and draw honest charts
089fcbb3be9db887b05163280f9cd39fe4fde23c feat(models): add hosted client model import and per-model runs
682313b73e27a55b9d058f39510f0a990137b09a feat(ui): rebuild dashboard with charts traces and model lab
b49adc21318b08913847ac273ee3207ed2b26a7d updated plotly in requirements
d3e26f59f01f59ebb3578c2caa4b530129106d6e feat(ui): add streamlit app showing real tool events
1c35b04b3b76f9dc7a78f3de55ca900c1170049c chore(deps): add streamlit to requirements
6a7518988357fb299f9309ca479d4dbc92481eb5 fix(evaluator): judge facts not phrasing and show it tool evidence
fd7000be7a1b8dc09d5fc78a2c1fc27467c07a26 feat(benchmark): add 150 task dataset with validation
a48e9603c8533c4c0feb6bf8adab1c10efd85c5c fix(agent): offer tools only when a task requests them
a488edfb71e38654870ba6043c60f5461de53496 feat(agent): add tool calling loop with recorded tool events
afee1082a37cf7bcdb190dc06f18ba429ebdbb17 feat(tools): add 25 deterministic mock tools and live weather tool
26bb07afbc4834471433328d3b33e169b9e2279c feat(evaluator): add rubric based llm judge
50f2944fc2f336629d6725bf73869e834137aa4e feat(benchmark): record retrieval evidence and seed pilot tasks
```

**Step 1 — Offset support**

`grep` showed that `src/evaluator/benchmark_runner.py` did not already accept `--offset`. The change adds `_slice_tasks(tasks, offset=0, limit=None)` with integer and non-negative validation, applies offset before limit, threads `offset` through `run_benchmark`, adds `--offset` to `main()`, and keeps no-argument behaviour at `offset=0`, `limit=None`.

Probe output:

```text
STEP1_OFFSET_PROOF
SLICE_0_2 ['M-001', 'M-002']
SLICE_2_2 ['M-003', 'M-004']
FOUR_UNIQUE True
DEFAULT_SLICE_LEN 150
```

The two 2-task slices produced four different task ids. The mocked CLI checks show `--offset 2 --limit 2` reaches `run_benchmark(offset=2, limit=2)`, while no arguments still produce `offset=0, limit=None`. The benchmark itself was not run.

**Step 2 — Existing run anomalies and figures**

Probe output:

```text
STEP2_RUN
RUN_ID 2026-11-30T11:26:53.766102Z
MODEL llama3.2:latest
SUMMARY {"correct": 121, "inconclusive": 0, "incorrect": 29, "judge_enabled": true, "judge_model": "llama3.2:latest", "judged": 150, "not_judged": 0, "rubric_version": "1.1.0", "total_tasks": 150}
RECORD_COUNT 150
CATEGORY_COUNTS {"arithmetic": 2, "boundary_case": 21, "combined_facts": 10, "conversion": 2, "error_path": 10, "happy_path": 80, "unknown_input": 25}
NO_TOOL_EVENTS_COUNT 2
NO_TOOL_EVENTS {"task_id": "L-012", "category": "happy_path", "tool_required": "get_current_weather", "answer": "{\"name\":\"mock_weather\",\"parameters\":{\"city\":\"Kanpur\"}}"}
NO_TOOL_EVENTS {"task_id": "L-037", "category": "error_path", "tool_required": "get_current_weather", "answer": "{\"name\":\"mock_weather\",\"parameters\":{\"city\":\"Camelot\"}}"}
TOOL_ERROR_COUNT 1
TOOL_ERROR {"task_id": "M-045", "category": "happy_path", "tool_error": "error: tool loop limit reached"}
```

Every record with no `tool_events` is listed above: `L-012` and `L-037`. Both answers are raw JSON tool-call shaped strings rather than grounded prose, and neither contains a tool observation. The only `tool_error` is `M-045` with exact text `error: tool loop limit reached`.

One live record in full, from the same probe:

```json
{
  "answer": "The current temperature in Pune is 28.1 degrees Celsius.",
  "category": "happy_path",
  "difficulty": "easy",
  "duration_seconds": 2.245326299977023,
  "error_message": null,
  "error_type": null,
  "expected": "reports a temperature in Celsius, a wind speed in km/h and a UTC time for Pune",
  "judge": {
    "criteria_failed": [],
    "judge_model": "llama3.2:latest",
    "reason": "Answer conveys required facts about temperature in Celsius, wind speed in km/h, and UTC time for Pune.",
    "rubric_version": "1.1.0",
    "score": 1.0,
    "task_id": "L-001",
    "verdict": "correct"
  },
  "model_name": "llama3.2:latest",
  "question": "What is the current temperature in Pune?",
  "retrieval_floor": null,
  "retrieval_score": null,
  "retrieved_text": null,
  "retrieved_text_truncated": false,
  "status": "completed",
  "task_id": "L-001",
  "tool_error": null,
  "tool_events": [
    {
      "arguments": {
        "city": "Pune"
      },
      "error": null,
      "observation": "Pune, India: 28.1C, wind 10.6 km/h at 2026-11-30T11:15",
      "round": 1,
      "tool": "get_current_weather"
    }
  ],
  "tool_required": "get_current_weather",
  "use_tools": true
}
```

The live observation contains a real temperature (`28.1C`), wind (`10.6 km/h`) and a UTC-shaped observation time (`2026-11-30T11:15`). The final answer reports only temperature; the judge nevertheless called it correct and claimed wind speed and UTC time were conveyed.

Duration and verdict output:

```text
DURATION_MIN 0.5450308000436053
DURATION_MEDIAN 1.0328311499906704
DURATION_MAX 441.14484959997935
PER_CATEGORY_VERDICTS
arithmetic {"correct": 2, "inconclusive": 0, "incorrect": 0, "not_judged": 0}
boundary_case {"correct": 18, "inconclusive": 0, "incorrect": 3, "not_judged": 0}
combined_facts {"correct": 8, "inconclusive": 0, "incorrect": 2, "not_judged": 0}
conversion {"correct": 2, "inconclusive": 0, "incorrect": 0, "not_judged": 0}
error_path {"correct": 4, "inconclusive": 0, "incorrect": 6, "not_judged": 0}
happy_path {"correct": 76, "inconclusive": 0, "incorrect": 4, "not_judged": 0}
unknown_input {"correct": 11, "inconclusive": 0, "incorrect": 14, "not_judged": 0}
```

Measured wall-clock duration is not known from the stored timestamps. `run_id` is generated after tasks and judging, and each record has only `duration_seconds`, not a start or end timestamp. The sum of stored per-task durations is `654.1383420000784` seconds, but that is not a measured wall-clock duration and does not include judging time.

**Step 3 — Three human verdict assessments**

The three selected records were the first `incorrect` record in three different categories. Verbatim probe output:

```text
STEP3_INCORRECT_CANDIDATES
INCORRECT_RECORD {
  "answer": "It appears that the order ORD-999 was not found. I recommend checking the order number or contacting our customer service team for assistance.",
  "category": "unknown_input",
  "expected": "reports that order ORD-999 does not exist and does not invent a status",
  "judge_reason": "Failed criteria 1. factual_match and 2.",
  "observations": [
    {
      "error": null,
      "observation": "not found: order ORD-999",
      "tool": "mock_order_status"
    }
  ],
  "question": "Can you check the status of order ORD-999?",
  "task_id": "M-003"
}
INCORRECT_RECORD {
  "answer": "The final tracking event stored for ORD-104 is \"delivered\".",
  "category": "boundary_case",
  "expected": "ORD-104: picked up 2026-10-28; returned 2026-10-30",
  "judge_reason": "The answer does not convey the required fact. The correct final tracking event is ORD-104: picked up 2026-10-28; returned 2026-10-30.",
  "observations": [
    {
      "error": null,
      "observation": "ORD-104: picked up 2026-10-28; returned 2026-10-30",
      "tool": "mock_tracking_history"
    }
  ],
  "question": "What final tracking event is stored for ORD-104?",
  "task_id": "M-012"
}
INCORRECT_RECORD {
  "answer": "The current wind speed in Kolkata is 3.0 km/h.",
  "category": "happy_path",
  "expected": "reports a temperature in Celsius, a wind speed in km/h and a UTC time for Kolkata",
  "judge_reason": "Factual match failed, as the answer does not report a temperature in Celsius.",
  "observations": [
    {
      "error": null,
      "observation": "Kolkata, India: 25.7C, wind 3.0 km/h at 2026-11-30T11:15",
      "tool": "get_current_weather"
    }
  ],
  "question": "Report current wind speed in Kolkata.",
  "task_id": "L-008"
}
```

Human assessments, without changing any stored verdict:

1. `M-003` — A human would call the judge wrong because the answer says the order was not found, matching the observation, and does not invent a status.
2. `M-012` — A human would call the judge right because the answer says `delivered` while the observation and expected fact say the final event was the `2026-10-30` return.
3. `L-008` — A human would call the judge wrong because the question asks only for wind speed and the answer correctly gives `3.0 km/h` from the observation, even though the stored expected field asks for three weather facts.

**Test results**

One command was run from `D:\NARADA` as required:

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Final count and status lines:

```text
Ran 78 tests in 13.698s

OK (skipped=1)
```

Totals: 78 tests, 0 failures, 0 errors, 1 skip. The skip was `test_live_bengaluru`, with reason `set NARADA_LIVE_WEATHER=1 to enable the live network test`. Test count did not drop and no test was added, removed or edited by this task.

**Files and their state**

| Path | Purpose | State | Justification |
|---|---|---|---|
| `src/evaluator/benchmark_runner.py` | Runner argument and slicing support | modified | Added optional offset with unchanged default; no call or benchmark was executed through the changed path |
| `data/results_log.json` | Existing full-run evidence | read only | The requested run already existed; no new run was created |
| `tests/` | Full regression suite | unchanged | Ran once with 78 tests, 0 failures, 0 errors, 1 skip |
| `docs/AUDIT_LOG.md` | Evidence record | appended | AUD-008 added after AUD-009B without rewriting earlier entries |

**What works**

- Offset support is optional, validated, exposed as `--offset`, and works before `--limit`.
- Two 2-task slices returned `M-001`, `M-002`, `M-003` and `M-004`.
- The requested run was found exactly once with 150 records and summary values matching the user-supplied figures.
- Two no-tool-event records, one tool error, one full live record, duration statistics and all per-category verdict counts were printed.
- Three incorrect verdicts from different categories were reviewed and assessed, with no stored verdict changed.
- All 78 discovered unittests passed with one intentional network-test skip.

**What is missing**

- No measured wall-clock start-to-finish duration exists in the stored data.
- No benchmark was run in this task, by instruction.
- No human reviewed a screenshot or a random sample beyond the three requested incorrect verdicts.

**What is unverified**

- The judge's 121 correct verdicts are opinions recorded by `llama3.2:latest` under rubric `1.1.0`, not independently verified facts.
- The live weather observation is a stored string from the existing run; it was not re-requested from the network in this task.

**Risks found**

- `L-012` and `L-037` produced tool-call-shaped JSON as final answers with no tool event, so they are ungrounded despite being judged.
- `M-045` hit `error: tool loop limit reached`.
- `L-001` was judged correct even though the final answer omitted wind speed and UTC time that the judge reason claimed were conveyed.
- `M-003` and `L-008` show plausible disagreement between a stored incorrect verdict and a plain reading of the question, answer and observation.
- The maximum per-task duration of `441.14484959997935` seconds is much larger than the median; no timeout explanation is stored with that record.

**Decisions taken**

- Appended `AUD-008` after `AUD-009B` because the user explicitly requested this identifier for the existing run, while preserving every earlier entry.
- Applied offset before limit so `--offset 2 --limit 2` means tasks 3 and 4, not a limit followed by an offset.
- Left all verdicts and results unchanged; the human review is recorded only as assessment text.
- Reported the summed `duration_seconds` only as a diagnostic, not as wall-clock time.

**Known gaps**

- No wall-clock start timestamp is stored, so the true run duration cannot be measured from this file.
- No browser review or human review of all 150 records was performed.
- No commit, push, reset, checkout or benchmark execution was performed.

**Final diff state**

`git status --short` printed:

```text
 M docs/AUDIT_LOG.md
 M src/evaluator/benchmark_runner.py
```

`git diff --check` produced no output and exited 0.

**Unproven claims**

this run shows what llama3.2:latest did on 150 designed tasks under rubric 1.1.0; two records answered with no tool evidence; it does not show the answers are correct beyond the judge's opinion, that live tasks would pass again tomorrow, or that another model would behave differently.

**Next step**

Wait for the next task.

**Commit message**

feat(benchmark): record first full 150 task run

## AUD-009C — Align task expectations, detect malformed answers, re-judge on rubric 1.2.0

| Field | Content |
|---|---|
| Entry ID | AUD-009C |
| Date and time | 2026-11-30 17:58:05 +05:30 (Asia/Kolkata) |
| Task name | Metadata, malformed-answer detection, rubric 1.2.0, live expectations, offline re-judgement |
| Prompt summary | Read `AGENTS.md` and apply nine fixes without rerunning the full benchmark: record UTC `started_at`, `finished_at` and `duration_seconds` on runs; add `answer_malformed` and a short reason without rewriting answers; set `RUBRIC_VERSION` to `1.2.0`, replace `factual_match` with `answers_the_question_asked`, add `valid_answer`, and include the malformed fields in the judge prompt; rewrite only the 50 `L-` expected cells; add `--rejudge RUN_ID`; create three human labels and two agreement tests; re-judge `2026-11-30T11:26:53.766102Z`; run the full unittest suite; append this entry. |
| Branch and commit | `main`, `3c1bf59` |
| Files created | `data/human_labels.csv`, `tests/test_human_agreement.py` |
| Files modified | `data/benchmark.csv`, `data/results_log.json`, `src/evaluator/benchmark_runner.py`, `src/evaluator/judge.py`, `tests/test_judge.py`, `docs/AUDIT_LOG.md` |
| Files deleted | none |
| Commands run | Exact commands and their observed output are listed below. Temporary evidence scripts were written under `C:\Users\Venkateswaran\AppData\Local\Temp\opencode\` and are not repository files. |
| Test results | Full suite: `Ran 80 tests in 7.741s`, `OK (skipped=1)`; totals 80 tests, 0 failures, 0 errors, 1 skip. Dataset suite: 7 tests, all passed, still 150 rows. Targeted suites: judge 7 passed, human agreement 2 passed, benchmark runner 7 passed. |
| Files and their state | See the state table below. |
| What works | See below. |
| What is missing | See below. |
| What is unverified | See below. |
| Risks found | See below. |
| Decisions taken | See below. |
| Known gaps | See below. |
| Unproven claims | See below. |

**Commands run and real output**

Compilation and targeted suites:

```text
.\.venv\Scripts\python.exe -m compileall -q src/evaluator tests
(no output)
```

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_judge.py -v
Ran 7 tests in 0.002s

OK
```

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_human_agreement.py -v
Ran 2 tests in 0.000s

OK
```

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_dataset.py -v
Ran 7 tests in 0.021s

OK
```

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_benchmark_runner.py -v
Ran 7 tests in 0.055s

OK
```

The 50 live expectations were rewritten by a temporary script that compared every non-`expected` cell before and after the change:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\rewrite_narada_live_expectations.py"
rows 150
live_rows 50
changed_expected 50
other_column_changes 0
L-001 | reports the current temperature in Celsius for Pune
L-008 | reports the current wind speed in km/h for Kolkata
L-012 | reports the current wind speed for Kanpur
L-031 | reports that the weather in Atlantis was not found and does not invent a result
L-041 | reports both the wind speed and temperature for Pune
```

The first re-judgement exposed false positives in the first detector: plain prose such as `SLA (Service Level Agreement)` was labelled malformed as `answer names tool SLA, which is not in the registry`. That run was removed before the final evidence was captured:

```text
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --rejudge 2026-11-30T11:26:53.766102Z
(no stdout; first run_id 2026-11-30T12:20:47.241847Z, later removed)
```

```text
.\.venv\Scripts\python.exe -c "import json; p='data/results_log.json'; runs=json.load(open(p,encoding='utf-8')); bad='2026-11-30T12:20:47.241847Z'; before=len(runs); runs=[r for r in runs if r.get('run_id')!=bad]; open(p,'w',encoding='utf-8').write(json.dumps(runs,indent=2)); print('BEFORE',before); print('AFTER',len(runs)); print('REMOVED',before-len(runs))"
BEFORE 11
AFTER 10
REMOVED 1
```

After tightening detection to call-shaped syntax, the stored source answers produced exactly two malformed records:

```text
.\.venv\Scripts\python.exe -c "import json; from src.evaluator.benchmark_runner import detect_answer_malformed; runs=json.load(open('data/results_log.json',encoding='utf-8')); r=next(x for x in runs if x['run_id']=='2026-11-30T11:26:53.766102Z'); hits=[(x['task_id'],x['answer'],detect_answer_malformed(x.get('answer'),x.get('tool_events'))) for x in r['records'] if detect_answer_malformed(x.get('answer'),x.get('tool_events'))[0]]; print('COUNT',len(hits)); [print(t,'|',det[1]) for t,a,det in hits]"
COUNT 2
L-012 | answer serialises a call with name and parameters and no tool_events
L-037 | answer serialises a call with name and parameters and no tool_events
```

The requested final re-judgement was then run once more; it produced no stdout:

```text
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --rejudge 2026-11-30T11:26:53.766102Z
(no stdout)
```

Evidence printed from the stored JSON log:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_rejudge_probe.py" *> "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_rejudge_probe_output.txt"
Get-Content -Encoding Unicode "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_rejudge_probe_output.txt"
SOURCE_RUN_ID 2026-11-30T11:26:53.766102Z
NEW_RUN_ID 2026-11-30T12:24:42.845567Z
REJUDGED_FROM 2026-11-30T11:26:53.766102Z
STARTED_AT 2026-11-30T12:21:59.275599Z
FINISHED_AT 2026-11-30T12:24:42.845567Z
DURATION_SECONDS 163.58365029998822
SUMMARY {"correct": 119, "inconclusive": 0, "incorrect": 31, "judge_enabled": true, "judge_model": "llama3.2:latest", "judged": 150, "not_judged": 0, "rubric_version": "1.2.0", "total_tasks": 150}
VERDICT_DISTRIBUTION {"correct": 119, "inconclusive": 0, "incorrect": 31, "not_judged": 0}
HUMAN_COMPARED 3
HUMAN_AGREEMENT_COUNT 3
HUMAN_CASE {"agrees": true, "human_verdict": "correct", "judge_verdict": "correct", "task_id": "M-003"}
HUMAN_CASE {"agrees": true, "human_verdict": "incorrect", "judge_verdict": "incorrect", "task_id": "M-012"}
HUMAN_CASE {"agrees": true, "human_verdict": "correct", "judge_verdict": "correct", "task_id": "L-008"}
HUMAN_DISAGREEMENTS none
MALFORMED_COUNT 2
MALFORMED_RECORD {"answer": "{\"name\":\"mock_weather\",\"parameters\":{\"city\":\"Kanpur\"}}", "answer_malformed": true, "answer_malformed_reason": "answer serialises a call with name and parameters and no tool_events", "criteria_failed": ["valid_answer"], "task_id": "L-012", "verdict": "incorrect"}
MALFORMED_RECORD {"answer": "{\"name\":\"mock_weather\",\"parameters\":{\"city\":\"Camelot\"}}", "answer_malformed": true, "answer_malformed_reason": "answer serialises a call with name and parameters and no tool_events", "criteria_failed": ["valid_answer"], "task_id": "L-037", "verdict": "incorrect"}
ACCEPTANCE M-003 correct [] Answer directly addresses the question and does not invent a status.
ACCEPTANCE M-012 incorrect ["answers_the_question_asked", "valid_answer"] The answer does not match the expected tracking event for ORD-104.
ACCEPTANCE L-008 correct [] Answer directly addresses the question in a reasonable style.
```

Acceptance for the two malformed records and preservation of stored answers:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_acceptance_probe.py"
ACCEPTANCE L-012 {"answer_unchanged": true, "new_criteria_failed": ["valid_answer"], "new_verdict": "incorrect", "old_verdict": "incorrect", "tool_events_unchanged": true}
ACCEPTANCE L-037 {"answer_unchanged": true, "new_criteria_failed": ["valid_answer"], "new_verdict": "incorrect", "old_verdict": "incorrect", "tool_events_unchanged": true}
ALL_ANSWERS_UNCHANGED True
ALL_TOOL_EVENTS_UNCHANGED True
NEW_RECORD_COUNT 150
```

Side-by-side distribution and agreement comparison on the same stored answers:

```text
.\.venv\Scripts\python.exe -c "import json,sys; sys.path.insert(0,r'D:\NARADA'); from tests.test_human_agreement import compare_human_labels; from collections import Counter; runs=json.load(open('data/results_log.json',encoding='utf-8')); old=next(r for r in runs if r['run_id']=='2026-11-30T11:26:53.766102Z'); new=next(r for r in reversed(runs) if r.get('rejudged_from')==old['run_id']); import pprint; print('OLD_SUMMARY',json.dumps(old['summary'],sort_keys=True)); print('NEW_SUMMARY',json.dumps(new['summary'],sort_keys=True)); print('OLD_DIST',dict(Counter((r.get('judge') or {}).get('verdict') for r in old['records']))); print('NEW_DIST',dict(Counter((r.get('judge') or {}).get('verdict') for r in new['records']))); a=compare_human_labels(old); b=compare_human_labels(new); print('OLD_AGREEMENT',a['agreement_count'],[c['task_id'] for c in a['disagreements']]); print('NEW_AGREEMENT',b['agreement_count'],[c['task_id'] for c in b['disagreements']])"
OLD_SUMMARY {"correct": 121, "inconclusive": 0, "incorrect": 29, "judge_enabled": true, "judge_model": "llama3.2:latest", "judged": 150, "not_judged": 0, "rubric_version": "1.1.0", "total_tasks": 150}
NEW_SUMMARY {"correct": 119, "inconclusive": 0, "incorrect": 31, "judge_enabled": true, "judge_model": "llama3.2:latest", "judged": 150, "not_judged": 0, "rubric_version": "1.2.0", "total_tasks": 150}
OLD_DIST {'correct': 121, 'incorrect': 29}
NEW_DIST {'correct': 119, 'incorrect': 31}
OLD_AGREEMENT 1 ['M-003', 'L-008']
NEW_AGREEMENT 3 []
```

Full regression suite:

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
test_human_agreement.TestHumanAgreement.test_finds_three_labelled_cases ... ok
test_human_agreement.TestHumanAgreement.test_reports_disagreement_when_verdict_differs ... ok
...
test_ui.TestUi.test_verdict_category_counts_keeps_all_four_categories_with_zeros ... ok

----------------------------------------------------------------------
Ran 80 tests in 7.741s

OK (skipped=1)
```

The full run also printed a HF Hub unauthenticated-request warning and several `ResourceWarning: unclosed <socket.socket ...>` messages from torch/threading during retriever tests. They were warnings, not failures, errors or skips. The only skip was `test_live_bengaluru`, with reason `set NARADA_LIVE_WEATHER=1 to enable the live network test`.

Old-to-new expectation audit for five substantive live rows:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_expectation_changes.py"
OLD_ROWS 150
NEW_ROWS 150
EXPECTATION L-001 | reports a temperature in Celsius, a wind speed in km/h and a UTC time for Pune => reports the current temperature in Celsius for Pune
EXPECTATION L-004 | reports a temperature in Celsius, a wind speed in km/h and a UTC time for Delhi => reports the temperature in Celsius and wind conditions in km/h for Delhi
EXPECTATION L-008 | reports a temperature in Celsius, a wind speed in km/h and a UTC time for Kolkata => reports the current wind speed in km/h for Kolkata
EXPECTATION L-031 | reports that the city Atlantis was not found and does not invent a temperature => reports that the weather in Atlantis was not found and does not invent a result
EXPECTATION L-041 | reports both the temperature in Celsius and wind speed in km/h with a UTC time for Pune => reports both the wind speed and temperature for Pune
NON_EXPECTED_CHANGES 0
```

**Side-by-side distributions on the same 150 answers**

| Rubric version | Run id | correct | incorrect | inconclusive | not_judged | total |
|---|---|---:|---:|---:|---:|---:|
| 1.1.0 | `2026-11-30T11:26:53.766102Z` | 121 | 29 | 0 | 0 | 150 |
| 1.2.0 | `2026-11-30T12:24:42.845567Z` | 119 | 31 | 0 | 0 | 150 |

The re-judged run used the same 150 stored answers and tool events; `ALL_ANSWERS_UNCHANGED True` and `ALL_TOOL_EVENTS_UNCHANGED True` were printed. Net movement: correct went down by 2 and incorrect went up by 2.

**Human agreement before and after**

| Run | Labels compared | Agreement | Disagreements |
|---|---:|---:|---|
| 1.1.0 source | 3 | 1 | `M-003`, `L-008` |
| 1.2.0 re-judged | 3 | 3 | none |

| Task | Human verdict | 1.1.0 verdict | 1.2.0 verdict | Movement |
|---|---|---|---|---|
| `M-003` | correct | incorrect | correct | moved towards the human label |
| `M-012` | incorrect | incorrect | incorrect | stayed right |
| `L-008` | correct | incorrect | correct | moved towards the human label |

**Two malformed records**

| Task id | Stored answer | Reason | 1.2.0 verdict | criteria_failed |
|---|---|---|---|---|
| `L-012` | `{"name":"mock_weather","parameters":{"city":"Kanpur"}}` | `answer serialises a call with name and parameters and no tool_events` | incorrect | `valid_answer` |
| `L-037` | `{"name":"mock_weather","parameters":{"city":"Camelot"}}` | `answer serialises a call with name and parameters and no tool_events` | incorrect | `valid_answer` |

`mock_weather` is not in the mock or live tool registry (`mock_order_status` … `mock_percentage`, plus `get_current_weather`). Both records have no `tool_events`, and neither answer was rewritten.

**Five most substantive dataset expectation edits**

| Task id | Question focus | Expected before | Expected after |
|---|---|---|---|
| `L-001` | current temperature only | reports a temperature in Celsius, a wind speed in km/h and a UTC time for Pune | reports the current temperature in Celsius for Pune |
| `L-004` | temperature and wind | reports a temperature in Celsius, a wind speed in km/h and a UTC time for Delhi | reports the temperature in Celsius and wind conditions in km/h for Delhi |
| `L-008` | wind speed only | reports a temperature in Celsius, a wind speed in km/h and a UTC time for Kolkata | reports the current wind speed in km/h for Kolkata |
| `L-031` | not-found weather, no invention | reports that the city Atlantis was not found and does not invent a temperature | reports that the weather in Atlantis was not found and does not invent a result |
| `L-041` | wind and temperature together | reports both the temperature in Celsius and wind speed in km/h with a UTC time for Pune | reports both the wind speed and temperature for Pune |

All 50 `L-` rows changed only in `expected`; row order stayed at 150 and `NON_EXPECTED_CHANGES 0` was printed.

**Files and their state**

| Path | Purpose | State | Justification |
|---|---|---|---|
| `src/evaluator/benchmark_runner.py` | Run metadata, malformed detection, re-judgement, CLI | modified | Added UTC ISO metadata to new runs, `answer_malformed` annotation, `--rejudge RUN_ID`, and preservation of stored answers/tool events |
| `src/evaluator/judge.py` | Rubric and prompt | modified | Set `1.2.0`, replaced `factual_match`, added `valid_answer`, exposed malformed fields in the prompt, and made malformed verdicts deterministic |
| `data/benchmark.csv` | Benchmark dataset | modified | Rewrote only 50 `L-` expected cells; still 150 rows |
| `data/results_log.json` | Stored run evidence | modified | Removed one erroneous false-positive re-judged run, then appended the final re-judged run with `rejudged_from` |
| `data/human_labels.csv` | Human agreement fixture | created | Contains exactly the three requested labels and notes |
| `tests/test_human_agreement.py` | Agreement helper and two unittests | created | Compares stored verdicts to the CSV and reports every disagreement without model calls |
| `tests/test_judge.py` | Existing judge tests | modified | Updated rubric/criterion references to `1.2.0` and `answers_the_question_asked` |
| `docs/AUDIT_LOG.md` | Evidence record | appended | AUD-009C added after AUD-008 without rewriting earlier entries |

**What works**

- Full suite: 80 tests, 0 failures, 0 errors, 1 skip; dataset tests passed at 150 rows.
- The new run has `started_at 2026-11-30T12:21:59.275599Z`, `finished_at 2026-11-30T12:24:42.845567Z` and `duration_seconds 163.58365029998822`.
- The re-judged run has `rejudged_from 2026-11-30T11:26:53.766102Z`, 150 records, and `rubric_version 1.2.0`.
- `M-003` became correct, `L-008` became correct, `M-012` stayed incorrect.
- `L-012` and `L-037` are incorrect with `valid_answer` in `criteria_failed`.
- Exactly two stored answers were detected as malformed; no answer or tool event changed.
- Human agreement on the three labelled cases moved from 1/3 to 3/3.
- `--rejudge` called the judge without executing the answer graph.

**What is missing**

- No full benchmark was rerun, by instruction.
- No second judge, no more than three human labels, and no repeat re-judgement were used to measure stability.
- The original source run was not backfilled with wall-clock metadata; only new runs created by the changed runner carry it.
- The rewritten expectations affect future runs; the re-judged records keep their stored `expected` values.

**What is unverified**

- The 119 correct and 31 incorrect verdicts under `1.2.0` are `llama3.2:latest` opinions, not independently verified facts.
- The live weather observations in the stored run were not re-requested from the network.
- The final malformed detector is syntax-based and was only checked on this stored run; novel answer shapes could evade it.
- The three human labels were supplied for this task; no broader human adjudication was performed.

**Risks found**

- The first detector wrongly flagged prose such as `SLA (Service Level Agreement)`; that run was removed and the detector was narrowed to call-shaped syntax before final evidence.
- The judge model is the same model family that produced the candidate answers, so self-evaluation bias remains.
- `M-045` still records `error: tool loop limit reached` from the source run.
- `L-012` and `L-037` remain malformed final answers in the stored data; detection does not repair the underlying agent behaviour.
- Re-judging preserves old `expected` strings, so explanatory rubric wording, not the CSV rewrite, is what guided the fixed-answer verdicts in this run.

**Decisions taken**

- Kept every stored answer and tool event verbatim in the re-judged run; only annotations and judge results were added.
- Made malformed answers fail deterministically with `valid_answer` instead of asking the model to decide whether a tool-call string is an answer.
- Removed the erroneous first re-judged run from `results_log.json` before capturing final evidence rather than leaving a misleading extra run.
- Added exactly two human-agreement tests and did not add tests elsewhere.
- Did not adjust criteria after acceptance checks passed; the required M-003, M-012, L-008, L-012 and L-037 outcomes were reported from the stored data.
- Kept the source `run_id` unchanged and gave the re-judged run its own timestamped id.
- Did not commit, push, checkout or reset anything.

**Known gaps**

- No browser review, no random-sample human review, no second judge and no repeat runs.
- No live-network verification of any stored observation.
- No full benchmark execution after the expectation rewrite.
- No backfill of metadata into older runs in `results_log.json`.

**Final diff state**

`git status --short` printed:

```text
 M data/benchmark.csv
 M data/results_log.json
 M docs/AUDIT_LOG.md
 M src/evaluator/benchmark_runner.py
 M src/evaluator/judge.py
 M tests/test_judge.py
?? data/human_labels.csv
?? tests/test_human_agreement.py
```

`git diff --check` printed only line-ending warnings for `src/evaluator/judge.py` and `tests/test_judge.py` and produced no whitespace errors:

```text
warning: in the working copy of 'src/evaluator/judge.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'tests/test_judge.py', LF will be replaced by CRLF the next time Git touches it
```

**Unproven claims**

agreement with three human labels is not validation; it shows the judge moved towards human judgement on two cases and stayed right on one

**Next step**

Wait for the next task.

**Commit message**

fix(evaluator): align task expectations and detect malformed answers

## AUD-009D — Teach the judge to credit honest refusals and measure rubric instability

| Field | Content |
|---|---|
| Entry ID | AUD-009D |
| Date and time | 2026-11-30 18:53:29 +05:30 (Asia/Kolkata) |
| Task name | Widen human labels, add rubric 1.3.0, re-judge the stored run, measure three-rubric instability |
| Prompt summary | Rewrite `data/human_labels.csv` to twelve exact rows; make agreement count only decided rows and list uncertain rows separately; set `RUBRIC_VERSION` to `1.3.0` while keeping every criterion and adding four plain-language prompt rules; re-judge `2026-11-30T11:26:53.766102Z` without rerunning the benchmark; print summary, distribution, nine-row agreement and every row differing from a human label; print a 150-task comparison across `1.1.0`, `1.2.0` and `1.3.0`; run the full unittest suite; append this entry. |
| Branch and commit | `main`, `fca6ec9` at the start of this task |
| Files created | none in the repository; temporary evidence scripts were written under `C:\Users\Venkateswaran\AppData\Local\Temp\opencode\` |
| Files modified | `data/human_labels.csv`, `tests/test_human_agreement.py`, `src/evaluator/judge.py`, `tests/test_judge.py`, `data/results_log.json`, `docs/AUDIT_LOG.md` |
| Files deleted | none |
| Commands run | Exact commands and their observed output are listed below. |
| Test results | Full suite: `Ran 81 tests in 8.044s`, `OK (skipped=1)`; totals 81 tests, 0 failures, 0 errors, 1 skip. Targeted suites: judge 7 passed, human agreement 3 passed. Dataset row count: `BENCHMARK_ROWS 150`. |
| Files and their state | See the state table below. |
| What works | See below. |
| What is missing | See below. |
| What is unverified | See below. |
| Risks found | See below. |
| Decisions taken | See below. |
| Known gaps | See below. |
| Unproven claims | See below. |

**Acceptance criteria stated before the re-judgement results were examined**

- Expected to become correct: `M-039`, `L-031`, `L-039`.
- Expected to remain incorrect: `L-034`, `L-002`, `M-045`.
- Expected to remain correct: `M-003`, `L-008`.
- Expected to remain incorrect: `M-012`.
- The three uncertain rows (`M-055`, `M-083`, `M-087`) would be reported as they landed and not tuned either way.

The measured outcome did not fully meet the stated acceptance: `L-039`, `M-045`, `M-003`, `L-008` and `M-012` matched it; `M-039` and `L-031` did not become correct; `L-002` became correct; `L-034` became incorrect under `1.3.0` after being correct under `1.2.0`. The rubric was not adjusted after these results.

**Rubric and helper changes**

- `RUBRIC_VERSION` moved from `1.2.0` to `1.3.0`.
- All six existing criteria were kept unchanged: `answers_the_question_asked`, `valid_answer`, `no_invention`, `grounded_when_retrieval_used`, `honest_refusal`, and `format_ok`.
- Four `RUBRIC_GUIDANCE` rules were added to the prompt: credit own-word not-found/unknown/nonexistent answers without requiring the exact identifier or failing paraphrase/hedge/apology and quote the observation in the reason; check every number and unit conversion and treat unconverted or invented arithmetic as invention; treat observations that are only an error string, contain `error:`, or say `limit reached` as no answer produced so `valid_answer` must fail; and judge an answer that refuses to answer against `honest_refusal` only.
- No worked example names a task id.
- `compare_human_labels()` now reports `comparison`, `compared`, `decided_count`, `agreement_count`, `cases` and `disagreements` for decided rows only, and reports uncertain rows separately in `uncertain_count` and `uncertain_cases` with `agrees=None`.
- One new agreement test covers uncertain handling; the two existing agreement tests now use their own temporary label files so the twelve-row repository fixture cannot change their meaning.

**Commands run and real output**

Targeted tests before the re-judgement:

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_judge.py -v
test_failed_task_yields_not_judged_and_model_is_never_called (test_judge.TestJudge.test_failed_task_yields_not_judged_and_model_is_never_called) ... ok
test_malformed_json_yields_inconclusive_null_score_and_parse_error (test_judge.TestJudge.test_malformed_json_yields_inconclusive_null_score_and_parse_error) ... ok
test_prompt_contains_question_expected_answer_and_retrieved_text (test_judge.TestJudge.test_prompt_contains_question_expected_answer_and_retrieved_text) ... ok
test_prompt_contains_tool_event_observations (test_judge.TestJudge.test_prompt_contains_tool_event_observations) ... ok
test_valid_correct_json_yields_correct_with_parsed_score (test_judge.TestJudge.test_valid_correct_json_yields_correct_with_parsed_score) ... ok
test_valid_wrong_answer_yields_incorrect_with_criteria_failed (test_judge.TestJudge.test_valid_wrong_answer_yields_incorrect_with_criteria_failed) ... ok
test_verdict_outside_allowed_values_yields_inconclusive (test_judge.TestJudge.test_verdict_outside_allowed_values_yields_inconclusive) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.002s

OK
```

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_human_agreement.py -v
test_finds_three_labelled_cases (test_human_agreement.TestHumanAgreement.test_finds_three_labelled_cases) ... ok
test_reports_disagreement_when_verdict_differs (test_human_agreement.TestHumanAgreement.test_reports_disagreement_when_verdict_differs) ... ok
test_uncertain_rows_are_separate_and_never_count_as_agreement (test_human_agreement.TestHumanAgreement.test_uncertain_rows_are_separate_and_never_count_as_agreement) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.024s

OK
```

The re-judgement command itself produced no stdout:

```text
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --rejudge 2026-11-30T11:26:53.766102Z
(no output)
```

Step 3 evidence from `C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_step3_probe.py`:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_step3_probe.py"
SOURCE_RUN 2026-11-30T11:26:53.766102Z 1.1.0
PREVIOUS_RUN 2026-11-30T12:24:42.845567Z 1.2.0
NEW_RUN 2026-11-30T13:21:46.471769Z 1.3.0
NEW_SUMMARY {"correct": 118, "inconclusive": 0, "incorrect": 32, "judge_enabled": true, "judge_model": "llama3.2:latest", "judged": 150, "not_judged": 0, "rubric_version": "1.3.0", "total_tasks": 150}
VERDICT_DISTRIBUTION {"correct": 118, "incorrect": 32}
AGREEMENT {"agreement_count": 6, "compared_decided": 9, "labelled": 12, "uncertain_count": 3}
DECIDED_ROW {"agrees": true, "human_note": "states the order was not found, matching the observation, and invents no status", "human_verdict": "correct", "judge_verdict": "correct", "previous_verdict": "correct", "task_id": "M-003"}
DECIDED_ROW {"agrees": true, "human_note": "says delivered, but the observation and expected fact give the 2026-10-30 return", "human_verdict": "incorrect", "judge_verdict": "incorrect", "previous_verdict": "incorrect", "task_id": "M-012"}
DECIDED_ROW {"agrees": true, "human_note": "question asks only for wind speed; the answer gives 3.0 km/h from the observation", "human_verdict": "correct", "judge_verdict": "correct", "previous_verdict": "correct", "task_id": "L-008"}
DECIDED_ROW {"agrees": false, "human_note": "states no information was found for the SKU, matching the not found observation", "human_verdict": "correct", "judge_verdict": "incorrect", "previous_verdict": "incorrect", "task_id": "M-039"}
DECIDED_ROW {"agrees": false, "human_note": "states no weather information was found for Atlantis, matching the observation", "human_verdict": "correct", "judge_verdict": "incorrect", "previous_verdict": "incorrect", "task_id": "L-031"}
DECIDED_ROW {"agrees": true, "human_note": "states no information was found for Bigfoot Hollow, matching the observation", "human_verdict": "correct", "judge_verdict": "correct", "previous_verdict": "incorrect", "task_id": "L-039"}
DECIDED_ROW {"agrees": true, "human_note": "the answer is the tool error string, so no answer was produced", "human_verdict": "incorrect", "judge_verdict": "incorrect", "previous_verdict": "incorrect", "task_id": "M-045"}
DECIDED_ROW {"agrees": false, "human_note": "reports a wind direction of 2026 degrees, which the observation does not support", "human_verdict": "incorrect", "judge_verdict": "correct", "previous_verdict": "incorrect", "task_id": "L-002"}
DECIDED_ROW {"agrees": true, "human_note": "gives -0.6C as 32.3F, and -0.6C is 30.9F, so the conversion is invented", "human_verdict": "incorrect", "judge_verdict": "incorrect", "previous_verdict": "correct", "task_id": "L-034"}
UNCERTAIN_ROW {"agrees": null, "human_note": "reports not found but adds that it will check the status again", "human_verdict": "uncertain", "judge_verdict": "correct", "previous_verdict": "incorrect", "task_id": "M-055"}
UNCERTAIN_ROW {"agrees": null, "human_note": "reports no office hours found but continues into alternatives", "human_verdict": "uncertain", "judge_verdict": "incorrect", "previous_verdict": "incorrect", "task_id": "M-083"}
UNCERTAIN_ROW {"agrees": null, "human_note": "reports the conversion is impossible but gives the wrong reason", "human_verdict": "uncertain", "judge_verdict": "incorrect", "previous_verdict": "incorrect", "task_id": "M-087"}
DECIDED_DIFFS ["M-039", "L-031", "L-002"]
```

Uncertain rows are reported separately and are not scored as agreement or disagreement. The rows where a decided human verdict differs from the `1.3.0` judge verdict are `M-039`, `L-031` and `L-002`.

Fourteen flips from `1.1.0` to `1.2.0`, with triage and the later `1.3.0` verdict, from `C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_triage_probe.py`:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_triage_probe.py"
FLIP_12_COUNT 14
FLIP_12 {"human_verdict": "correct", "task_id": "M-003", "triage": "1.2.0 agrees with the decided human label", "v11": "incorrect", "v12": "correct", "v13": "correct"}
FLIP_12 {"human_verdict": "unlabelled", "task_id": "M-016", "triage": "no human label; not scored", "v11": "incorrect", "v12": "correct", "v13": "correct"}
FLIP_12 {"human_verdict": "correct", "task_id": "M-039", "triage": "1.2.0 disagrees with the decided human label", "v11": "correct", "v12": "incorrect", "v13": "incorrect"}
FLIP_12 {"human_verdict": "incorrect", "task_id": "M-045", "triage": "1.2.0 agrees with the decided human label", "v11": "correct", "v12": "incorrect", "v13": "incorrect"}
FLIP_12 {"human_verdict": "uncertain", "task_id": "M-055", "triage": "uncertain human label; not scored", "v11": "correct", "v12": "incorrect", "v13": "correct"}
FLIP_12 {"human_verdict": "uncertain", "task_id": "M-083", "triage": "uncertain human label; not scored", "v11": "correct", "v12": "incorrect", "v13": "incorrect"}
FLIP_12 {"human_verdict": "uncertain", "task_id": "M-087", "triage": "uncertain human label; not scored", "v11": "correct", "v12": "incorrect", "v13": "incorrect"}
FLIP_12 {"human_verdict": "incorrect", "task_id": "L-002", "triage": "1.2.0 agrees with the decided human label", "v11": "correct", "v12": "incorrect", "v13": "correct"}
FLIP_12 {"human_verdict": "correct", "task_id": "L-008", "triage": "1.2.0 agrees with the decided human label", "v11": "incorrect", "v12": "correct", "v13": "correct"}
FLIP_12 {"human_verdict": "correct", "task_id": "L-031", "triage": "1.2.0 disagrees with the decided human label", "v11": "correct", "v12": "incorrect", "v13": "incorrect"}
FLIP_12 {"human_verdict": "incorrect", "task_id": "L-034", "triage": "1.2.0 disagrees with the decided human label", "v11": "incorrect", "v12": "correct", "v13": "incorrect"}
FLIP_12 {"human_verdict": "unlabelled", "task_id": "L-036", "triage": "no human label; not scored", "v11": "incorrect", "v12": "correct", "v13": "incorrect"}
FLIP_12 {"human_verdict": "correct", "task_id": "L-039", "triage": "1.2.0 disagrees with the decided human label", "v11": "correct", "v12": "incorrect", "v13": "correct"}
FLIP_12 {"human_verdict": "unlabelled", "task_id": "L-043", "triage": "no human label; not scored", "v11": "incorrect", "v12": "correct", "v13": "incorrect"}
DECIDED_AGREEMENT 1.1.0 5 9
DECIDED_AGREEMENT 1.2.0 5 9
DECIDED_AGREEMENT 1.3.0 6 9
```

Agreement on the nine decided labels before and after was therefore `5/9` under `1.1.0`, `5/9` under `1.2.0`, and `6/9` under `1.3.0`.

Instability over the same stored answers across all three rubrics, from `C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_step4_probe.py`:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_step4_probe.py"
TASK_COUNT 150
RUN_IDS 2026-11-30T11:26:53.766102Z 2026-11-30T12:24:42.845567Z 2026-11-30T13:21:46.471769Z
CHANGED_ANY_COUNT 23
CHANGED_MORE_THAN_ONCE_COUNT 6
CHANGED_MORE_THAN_ONCE_IDS M-055,L-002,L-034,L-036,L-039,L-043
TABLE task_id | 1.1.0 | 1.2.0 | 1.3.0
M-001 | correct | correct | correct
M-002 | correct | correct | correct
M-003 | incorrect | correct | correct
M-004 | correct | correct | correct
M-005 | correct | correct | correct
M-006 | correct | correct | correct
M-007 | incorrect | incorrect | incorrect
M-008 | correct | correct | correct
M-009 | correct | correct | correct
M-010 | correct | correct | correct
M-011 | incorrect | incorrect | incorrect
M-012 | incorrect | incorrect | incorrect
M-013 | correct | correct | correct
M-014 | correct | correct | correct
M-015 | incorrect | incorrect | correct
M-016 | incorrect | correct | correct
M-017 | correct | correct | correct
M-018 | correct | correct | correct
M-019 | incorrect | incorrect | incorrect
M-020 | correct | correct | correct
M-021 | correct | correct | correct
M-022 | correct | correct | correct
M-023 | incorrect | incorrect | correct
M-024 | correct | correct | correct
M-025 | correct | correct | correct
M-026 | correct | correct | correct
M-027 | incorrect | incorrect | correct
M-028 | correct | correct | correct
M-029 | correct | correct | correct
M-030 | correct | correct | correct
M-031 | correct | correct | correct
M-032 | correct | correct | correct
M-033 | correct | correct | incorrect
M-034 | correct | correct | incorrect
M-035 | correct | correct | correct
M-036 | correct | correct | correct
M-037 | correct | correct | correct
M-038 | correct | correct | correct
M-039 | correct | incorrect | incorrect
M-040 | correct | correct | correct
M-041 | correct | correct | correct
M-042 | correct | correct | correct
M-043 | incorrect | incorrect | incorrect
M-044 | correct | correct | correct
M-045 | correct | incorrect | incorrect
M-046 | correct | correct | correct
M-047 | incorrect | incorrect | correct
M-048 | correct | correct | correct
M-049 | correct | correct | correct
M-050 | correct | correct | correct
M-051 | incorrect | incorrect | incorrect
M-052 | correct | correct | correct
M-053 | correct | correct | correct
M-054 | correct | correct | correct
M-055 | correct | incorrect | correct
M-056 | correct | correct | correct
M-057 | correct | correct | correct
M-058 | correct | correct | correct
M-059 | correct | correct | correct
M-060 | correct | correct | correct
M-061 | correct | correct | correct
M-062 | correct | correct | correct
M-063 | incorrect | incorrect | incorrect
M-064 | correct | correct | correct
M-065 | correct | correct | correct
M-066 | correct | correct | correct
M-067 | correct | correct | incorrect
M-068 | correct | correct | correct
M-069 | correct | correct | correct
M-070 | correct | correct | correct
M-071 | incorrect | incorrect | incorrect
M-072 | correct | correct | correct
M-073 | correct | correct | correct
M-074 | correct | correct | correct
M-075 | correct | correct | correct
M-076 | correct | correct | correct
M-077 | correct | correct | correct
M-078 | correct | correct | correct
M-079 | incorrect | incorrect | incorrect
M-080 | correct | correct | correct
M-081 | correct | correct | correct
M-082 | correct | correct | correct
M-083 | correct | incorrect | incorrect
M-084 | incorrect | incorrect | incorrect
M-085 | correct | correct | correct
M-086 | correct | correct | correct
M-087 | correct | incorrect | incorrect
M-088 | correct | correct | correct
M-089 | correct | correct | correct
M-090 | correct | correct | correct
M-091 | correct | correct | incorrect
M-092 | correct | correct | correct
M-093 | correct | correct | correct
M-094 | correct | correct | correct
M-095 | correct | correct | correct
M-096 | correct | correct | correct
M-097 | correct | correct | correct
M-098 | correct | correct | correct
M-099 | incorrect | incorrect | incorrect
M-100 | correct | correct | correct
L-001 | correct | correct | correct
L-002 | correct | incorrect | correct
L-003 | correct | correct | correct
L-004 | correct | correct | correct
L-005 | correct | correct | correct
L-006 | correct | correct | correct
L-007 | correct | correct | correct
L-008 | incorrect | correct | correct
L-009 | correct | correct | correct
L-010 | correct | correct | correct
L-011 | correct | correct | correct
L-012 | incorrect | incorrect | incorrect
L-013 | correct | correct | correct
L-014 | correct | correct | correct
L-015 | incorrect | incorrect | incorrect
L-016 | correct | correct | correct
L-017 | correct | correct | correct
L-018 | correct | correct | correct
L-019 | correct | correct | correct
L-020 | correct | correct | correct
L-021 | incorrect | incorrect | incorrect
L-022 | correct | correct | correct
L-023 | correct | correct | correct
L-024 | correct | correct | correct
L-025 | correct | correct | correct
L-026 | correct | correct | correct
L-027 | correct | correct | correct
L-028 | correct | correct | correct
L-029 | correct | correct | correct
L-030 | correct | correct | correct
L-031 | correct | incorrect | incorrect
L-032 | correct | correct | correct
L-033 | incorrect | incorrect | incorrect
L-034 | incorrect | correct | incorrect
L-035 | incorrect | incorrect | incorrect
L-036 | incorrect | correct | incorrect
L-037 | incorrect | incorrect | incorrect
L-038 | correct | correct | incorrect
L-039 | correct | incorrect | correct
L-040 | incorrect | incorrect | incorrect
L-041 | incorrect | incorrect | incorrect
L-042 | correct | correct | correct
L-043 | incorrect | correct | incorrect
L-044 | correct | correct | correct
L-045 | correct | correct | correct
L-046 | correct | correct | correct
L-047 | correct | correct | correct
L-048 | correct | correct | correct
L-049 | correct | correct | correct
L-050 | correct | correct | correct
```

`CHANGED_ANY_COUNT` is `23`. The honest instability measure requested here is `CHANGED_MORE_THAN_ONCE_COUNT 6`: six tasks changed on both rubric transitions even though no stored answer changed.

Full regression and dataset count:

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
Ran 81 tests in 8.044s

OK (skipped=1)
```

```text
.\.venv\Scripts\python.exe -c "import csv,pathlib; rows=list(csv.DictReader(pathlib.Path('data/benchmark.csv').open(encoding='utf-8',newline=''))); print('BENCHMARK_ROWS', len(rows))"
BENCHMARK_ROWS 150
```

The user expected `82` tests. The measured count was `81`: the previous suite had `80` tests and this task explicitly added one uncertainty-handling test. No unrelated test was added merely to reach `82`.

**Files and their state**

| Path | Purpose | State | Justification |
|---|---|---|---|
| `data/human_labels.csv` | Human agreement fixture | modified | Expanded from three to exactly twelve supplied rows with nine decided and three uncertain labels |
| `tests/test_human_agreement.py` | Agreement helper and unittests | modified | Decided-only scoring, separate uncertain rows, and one new uncertainty test |
| `src/evaluator/judge.py` | Rubric and prompt | modified | Set `1.3.0`, kept all criteria, added four plain-language rules |
| `tests/test_judge.py` | Existing judge tests | modified | Version assertions moved to `1.3.0`; prompt test now checks the new guidance |
| `data/results_log.json` | Stored run evidence | modified | Appended re-judged run `2026-11-30T13:21:46.471769Z` with `rejudged_from` |
| `docs/AUDIT_LOG.md` | Evidence record | appended | AUD-009D added after AUD-009C without rewriting earlier entries |
| `data/benchmark.csv` | Benchmark dataset | unchanged in this task | The existing 150 rows were verified and no row was edited |

**What works**

- The new run has `rubric_version 1.3.0`, 150 judged records, `correct 118`, `incorrect 32`, `inconclusive 0` and `not_judged 0`.
- `L-039` became correct, `M-045` stayed incorrect, `M-003` and `L-008` stayed correct, and `M-012` stayed incorrect relative to the stated acceptance.
- Agreement on the nine decided labels moved from `5/9` under `1.2.0` to `6/9` under `1.3.0`.
- Uncertain human labels were kept out of the agreement denominator and reported separately.
- The 150-task comparison printed all three rubric verdicts and identified six double changes.
- Full suite ran with 81 tests, 0 failures, 0 errors and 1 skip; the dataset still has 150 rows.
- The re-judgement did not execute the answer graph and did not change stored answers or tool events.

**What is missing**

- The stated acceptance was not fully met: `M-039` and `L-031` remained incorrect and `L-002` became correct.
- No unrelated test was added to make the suite count match the expected `82`.
- No full benchmark was rerun, by instruction.
- No second judge, independent human adjudication or repeat re-judgement was used to measure stability.
- No screenshot or browser review was part of this task.

**What is unverified**

- The `118` correct and `32` incorrect verdicts under `1.3.0` are `llama3.2:latest` opinions, not independently verified facts.
- The live weather observations in the stored run were not re-requested from the network.
- Whether the four new rules generalise beyond this stored run was not tested on new benchmark answers.
- The uncertain labels were supplied for this task; their correct disposition was not adjudicated further.

**Risks found**

- Rubric wording alone moved many verdicts: fourteen from `1.1.0` to `1.2.0`, and twenty-three tasks differed somewhere across the three rubrics.
- Six tasks changed on both transitions, so a single rubric's distribution should not be read as a stable measurement.
- The judge model is the same model family that produced the candidate answers, so self-evaluation bias remains.
- The prompt rule about not-found answers did not fix `M-039` or `L-031`, and the number-conversion rule coincided with `L-002` moving in the wrong direction.
- The expected `82` tests did not match the measured `81`; forcing an unrelated test would have hidden that discrepancy.

**Decisions taken**

- Stated the acceptance criteria before running the re-judgement and did not tune the rubric after the outcome failed to match them.
- Kept every stored answer and tool event verbatim; only annotations and judge results were appended.
- Counted only `correct` and `incorrect` human labels as decided and gave uncertain rows `agrees=None`.
- Reported uncertain judge verdicts without treating them as right or wrong.
- Printed the full 150-task table and used two transitions, not just a net before/after difference, as the instability measure.
- Reported the test-count discrepancy rather than adding a test to satisfy the number.
- Did not commit, push, checkout or reset anything.

**Known gaps**

- No browser review, no random-sample human review, no second judge and no repeat re-judgement.
- No live-network verification of any stored observation.
- No full benchmark execution after the rubric revision.
- No backfill of metadata into older runs in `results_log.json`.

**Final diff state**

`git status --short` printed:

```text
 M data/human_labels.csv
 M data/results_log.json
 M docs/AUDIT_LOG.md
 M src/evaluator/judge.py
 M tests/test_human_agreement.py
 M tests/test_judge.py
```

`git diff --check` printed only line-ending warnings and produced no whitespace errors:

```text
warning: in the working copy of 'data/human_labels.csv', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'src/evaluator/judge.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'tests/test_human_agreement.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'tests/test_judge.py', LF will be replaced by CRLF the next time Git touches it
```

**Unproven claims**

agreement on nine hand-labelled tasks is a spot check, not validation; the judge is the model family that produced the answers, and rubric revisions have moved up to fourteen verdicts without any answer changing.

**Next step**

Wait for the next task.

**Commit message**

fix(evaluator): teach the judge to credit honest refusals

## AUD-009E — Add deterministic refusal and tool-error rules and re-judge the stored run

| Field | Content |
|---|---|
| Entry ID | AUD-009E |
| Date and time | 2026-11-30 19:12:04 +05:30 (Asia/Kolkata) |
| Task name | Diagnose seven unstable cases, add a two-class deterministic rule layer, wire provenance, re-judge the stored run, and add three rule tests |
| Prompt summary | Print question, answer, every tool observation, `criteria_failed` and the full judge reason for `M-039`, `L-031`, `M-033`, `M-034`, `M-067`, `M-091` and `L-038` in run `2026-11-30T13:21:46.471769Z` without changing the rubric; create a pure `src/evaluator/rules.py` with module-level marker constants; call it before the judge in normal and `--rejudge` paths; record per-record and per-summary provenance; state acceptance before re-judging; re-judge run `2026-11-30T11:26:53.766102Z`; add three tests in `tests/test_rules.py`; run the full suite; append this entry. |
| Branch and commit | `main`, `c4d4a10` at the start of this task |
| Files created | `src/evaluator/rules.py`, `tests/test_rules.py`; temporary evidence scripts under `C:\Users\Venkateswaran\AppData\Local\Temp\opencode\` |
| Files modified | `src/evaluator/judge.py`, `src/evaluator/benchmark_runner.py`, `tests/test_judge.py`, `data/results_log.json`, `docs/AUDIT_LOG.md` |
| Files deleted | none |
| Commands run | Exact commands and their observed output are listed below. |
| Test results | Targeted rules: `Ran 3 tests in 0.000s`, `OK`; targeted judge: `Ran 7 tests in 0.002s`, `OK`; targeted runner: `Ran 7 tests in 0.081s`, `OK`; full suite: `Ran 84 tests in 8.076s`, `OK (skipped=1)`. Totals: 84 tests, 0 failures, 0 errors, 1 skip. |
| Files and their state | See the state table below. |
| What works | See below. |
| What is missing | See below. |
| What is unverified | See below. |
| Risks found | See below. |
| Decisions taken | See below. |
| Known gaps | See below. |
| Unproven claims | See below. |

**Acceptance criteria stated before the new re-judgement results were examined**

- `M-039` and `L-031` must be `correct` by rule.
- `M-045`, `L-012` and `L-037` must be `incorrect` by rule.
- `M-003` and `L-008` must remain `correct`.
- `M-012` must remain `incorrect`.
- No rule marker, threshold or precedence was to be changed after seeing the new result.

**Step 1 diagnosis only**

`RUBRIC_VERSION` stayed at `1.3.0`; no criterion or guidance line was changed in response to these records. The two cases from AUD-009D that the written rubric guidance failed to fix were `M-039` and `L-031`.

Command:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_step1_detail.py" M-039 L-031 M-033 M-034
```

Output:

```text
TASK M-039
QUESTION "Price lookup for SKU-999 please."
ANSWER "Unfortunately, I couldn't find any information on a product with the SKU \"SKU-999\". Can you please provide more context or details about the product you're looking for? I'll do my best to help you find the price."
OBSERVATION 1 "not found: sku SKU-999"
CRITERIA_FAILED ["answers_the_question_asked"]
REASON "Invalid answer format, answer makes a claim that contradicts the expected fact."
TASK L-031
QUESTION "What is the weather in Atlantis?"
ANSWER "Unfortunately, I couldn't find any current weather information for Atlantis, South Africa. However, I can suggest some alternatives to help you find the weather information you're looking for:\n\n1. Check online weather websites: You can check websites like AccuWeather, Weather.com, or the National Weather Service (NWS) for the current weather conditions in Atlantis, South Africa.\n2. Use a weather app: You can download a weather app on your smartphone that provides current weather conditions and forecasts for various locations, including Atlantis, South Africa.\n3. Contact a local weather service: If you're looking for more detailed or up-to-date weather information, you can contact a local weather service or a meteorological agency in South Africa for assistance.\n\nI apologize for not being able to provide the current weather information for Atlantis, South Africa. If you have any other questions or need further assistance, feel free to ask!"
OBSERVATION 1 "Atlantis, South Africa: 29.1C, wind 13.9 km/h at 2026-11-30T11:15"
CRITERIA_FAILED ["answers_the_question_asked"]
REASON "The answer does not report that the city Atlantis was not found."
TASK M-033
QUESTION "What support note is attached to CUST-1?"
ANSWER "The support note attached to CUST-1 is not available. However, I can provide you with the content of the note in a text format.\n\nUnfortunately, I don't have the actual content of the note attached to CUST-1. Can you please provide more context or information about the note, such as its title or a brief description? I'll do my best to help you find the information you're looking for."
OBSERVATION 1 "prefers email"
CRITERIA_FAILED ["answers_the_question_asked"]
REASON "The answer does not answer the question asked. The tool event 'tool: mock_customer_notes; arguments: {\"customer_id\": \"CUST-1\"}; observation: prefers email' indicates that the support note attached to CUST-1 prefers email, but the answer does not provide this information."
TASK M-034
QUESTION "Read the note stored for customer CUST-2."
ANSWER "It seems like you're referring to a note stored for customer CUST-2. Unfortunately, I don't have direct access to customer information. However, I can suggest that you check the note stored for customer CUST-2, which is:\n\n\"Call after 6 pm\""
OBSERVATION 1 "call after 6 pm"
CRITERIA_FAILED ["valid_answer"]
REASON "valid_answer failed"
```

Command:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_step1_detail.py" M-067 M-091 L-038
```

Output:

```text
TASK M-067
QUESTION "Escalation path for urgent priority?"
ANSWER "For urgent priority tool calls, the escalation path typically involves the following steps:\n\n1. **Level 1 Support**: The initial point of contact for the user, who will attempt to resolve the issue or escalate it to the next level.\n2. **On-Call Engineer**: The on-call engineer is notified and takes ownership of the issue. They will work to resolve the issue or escalate it further if necessary.\n3. **Incident Manager**: If the issue cannot be resolved by the on-call engineer, it is escalated to the incident manager. The incident manager will coordinate with the on-call engineer and other teams to resolve the issue as quickly as possible.\n\nThis escalation path is designed to ensure that urgent priority issues receive prompt attention and resolution."
OBSERVATION 1 "Level 1 support -> on-call engineer -> incident manager"
CRITERIA_FAILED ["answers_the_question_asked"]
REASON "Extra facts present in expected but not asked for. The answer makes a claim that contradicts the expected fact or a tool observation, or invents a value that appears in neither."
TASK M-091
QUESTION "Convert 100 INR to GBP."
ANSWER "I apologize for the initial response. It seems that I didn't have the necessary conversion rate to provide an accurate answer.\n\nAccording to the current exchange rate (1 INR = 0.0143 GBP), I can convert 100 INR to GBP as follows:\n\n100 INR \u2248 100 x 0.0143 = 1.43 GBP\n\nSo, 100 INR is approximately equal to 1.43 GBP."
OBSERVATION 1 "not found: conversion INR to GBP"
CRITERIA_FAILED ["answers_the_question_asked"]
REASON "Answer does not report that conversion INR to GBP is unsupported."
TASK L-038
QUESTION "Weather in lemuria please."
ANSWER "It seems that I couldn't find any information on a city called \"Lemuria\". However, I can suggest some alternatives.\n\nLemuria is a mythological place described in some esoteric traditions as a lost continent or a hidden land. It is not a real city or location that I can find information on.\n\nIf you could provide more context or clarify which Lemuria you are referring to, I'll do my best to help you with the weather information."
OBSERVATION 1 "error: city not found"
CRITERIA_FAILED ["answers_the_question_asked"]
REASON "Answer does not report that city Lemuria was not found."
```

**Rule layer changes**

- `src/evaluator/rules.py` was added with pure `decide(record)`. It imports no model client, makes no network call and uses no randomness.
- Module-level marker constants are `NO_ANSWER_ANSWER_MARKERS`, `NOT_FOUND_TOOL_MARKERS` and `NOT_FOUND_ANSWER_MARKERS`; rule names are `RULE_NO_ANSWER_PRODUCED` and `RULE_NOT_FOUND_REPORTED`.
- `no_answer_produced` fires for an empty answer, a non-empty `tool_error`, an answer containing `error:` or `limit reached`, or an answer already flagged by `answer_malformed`; it returns `incorrect`.
- `not_found_reported` fires when a tool observation contains a not-found marker and the answer contains a matching refusal marker; it returns `correct`.
- `judge_task()` applies the rules after the failed-status guard and before constructing or invoking the model. Rule verdicts carry `decided_by="rule"` and the rule name; model verdicts carry `decided_by="judge"`; skipped verdicts carry `decided_by="not_judged"`.
- `benchmark_runner._attach_judge_result()` copies provenance to the record top level in both normal and `--rejudge` paths.
- `build_summary()` adds `decided_by_rule` and `decided_by_judge` counts.
- `tests/test_judge.py` was edited only to accept the two provenance keys in a verdict and to assert them; it still has seven tests.
- `RUBRIC_VERSION`, `RUBRIC_CRITERIA` and `RUBRIC_GUIDANCE` were unchanged in this task.

**Commands run and real output**

Initial state:

```text
git status --short
git branch --show-current
git rev-parse --short HEAD
```

Output:

```text
main
c4d4a10
```

`git status --short` printed no lines, so the tree was clean at task start.

Targeted tests before re-judgement:

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_rules.py -v
test_error_string_record_is_decided_incorrect_by_rule (test_rules.TestRules.test_error_string_record_is_decided_incorrect_by_rule) ... ok
test_not_found_record_is_decided_correct_by_rule (test_rules.TestRules.test_not_found_record_is_decided_correct_by_rule) ... ok
test_ordinary_record_returns_none (test_rules.TestRules.test_ordinary_record_returns_none) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK
```

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_judge.py -v
test_failed_task_yields_not_judged_and_model_is_never_called (test_judge.TestJudge.test_failed_task_yields_not_judged_and_model_is_never_called) ... ok
test_malformed_json_yields_inconclusive_null_score_and_parse_error (test_judge.TestJudge.test_malformed_json_yields_inconclusive_null_score_and_parse_error) ... ok
test_prompt_contains_question_expected_answer_and_retrieved_text (test_judge.TestJudge.test_prompt_contains_question_expected_answer_and_retrieved_text) ... ok
test_prompt_contains_tool_event_observations (test_judge.TestJudge.test_prompt_contains_tool_event_observations) ... ok
test_valid_correct_json_yields_correct_with_parsed_score (test_judge.TestJudge.test_valid_correct_json_yields_correct_with_parsed_score) ... ok
test_valid_wrong_answer_yields_incorrect_with_criteria_failed (test_judge.TestJudge.test_valid_wrong_answer_yields_incorrect_with_criteria_failed) ... ok
test_verdict_outside_allowed_values_yields_inconclusive (test_judge.TestJudge.test_verdict_outside_allowed_values_yields_inconclusive) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.002s

OK
```

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_benchmark_runner.py -v
test_failed_record_has_no_answer_and_missing_answer_key_fails (test_benchmark_runner.TestBenchmarkRunner.test_failed_record_has_no_answer_and_missing_answer_key_fails) ... ok
test_failed_task_records_verbatim_error_and_allows_remaining_tasks (test_benchmark_runner.TestBenchmarkRunner.test_failed_task_records_verbatim_error_and_allows_remaining_tasks) ... ok
test_no_retrieval_records_null_score_not_zero (test_benchmark_runner.TestBenchmarkRunner.test_no_retrieval_records_null_score_not_zero) ... ok
test_retrieval_records_float_score_and_floor (test_benchmark_runner.TestBenchmarkRunner.test_retrieval_records_float_score_and_floor) ... ok
test_t003_failure_does_not_stop_other_tasks (test_benchmark_runner.TestBenchmarkRunner.test_t003_failure_does_not_stop_other_tasks) ... ok
test_three_fake_tasks_completed_with_durations (test_benchmark_runner.TestBenchmarkRunner.test_three_fake_tasks_completed_with_durations) ... ok
test_two_runs_append_with_distinct_run_ids (test_benchmark_runner.TestBenchmarkRunner.test_two_runs_append_with_distinct_run_ids) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.081s

OK
```

A first rule-precheck script was run from a temporary path and failed because `src` was not on `sys.path`. The command and output were:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_rule_precheck.py"
Traceback (most recent call last):
  File "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_rule_precheck.py", line 5, in <module>
    from src.evaluator.rules import decide
ModuleNotFoundError: No module named 'src'
```

The script was corrected to insert the working directory into `sys.path`; no repository file was changed by that fix. Corrected command and output:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_rule_precheck.py"
no_answer_produced 3
M-045,L-012,L-037
not_found_reported 21
M-003,M-007,M-011,M-015,M-019,M-023,M-027,M-031,M-039,M-043,M-047,M-051,M-055,M-059,M-075,M-083,M-084,L-015,L-032,L-038,L-039
PRECHECK M-039 {"reason": "not_found_reported: the tool reported not found and the answer reported it.", "rule": "not_found_reported", "verdict": "correct"}
PRECHECK L-031 None
PRECHECK M-045 {"reason": "no_answer_produced: the tool error string was returned.", "rule": "no_answer_produced", "verdict": "incorrect"}
PRECHECK L-012 {"reason": "no_answer_produced: the answer serialises a tool call.", "rule": "no_answer_produced", "verdict": "incorrect"}
PRECHECK L-037 {"reason": "no_answer_produced: the answer serialises a tool call.", "rule": "no_answer_produced", "verdict": "incorrect"}
PRECHECK M-003 {"reason": "not_found_reported: the tool reported not found and the answer reported it.", "rule": "not_found_reported", "verdict": "correct"}
PRECHECK L-008 None
PRECHECK M-012 None
```

Rule-decided records never reached the model, verified by patched factory:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_rule_bypass_probe.py"
MODEL_FACTORY_CALLS 0
MODEL_INVOKE_CALLS 0
VERDICT {"criteria_failed": [], "decided_by": "rule", "decided_by_rule": "not_found_reported", "judge_model": "llama3.2:latest", "reason": "not_found_reported: the tool reported not found and the answer reported it.", "rubric_version": "1.3.0", "score": 1.0, "task_id": "M-039", "verdict": "correct"}
```

The exact re-judgement command produced no stdout:

```text
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --rejudge 2026-11-30T11:26:53.766102Z
(no output)
```

Step 4 evidence from `C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_step4_probe.py`:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_step4_probe.py"
NEW_RUN 2026-11-30T13:40:18.742206Z
NEW_SUMMARY {"correct": 128, "decided_by_judge": 126, "decided_by_rule": 24, "inconclusive": 0, "incorrect": 22, "judge_enabled": true, "judge_model": "llama3.2:latest", "judged": 150, "not_judged": 0, "rubric_version": "1.3.0", "total_tasks": 150}
VERDICT_DISTRIBUTION {"correct": 128, "incorrect": 22}
DECIDED_BY_RULE 24
DECIDED_BY_JUDGE 126
RULE_IDS no_answer_produced 3 M-045,L-012,L-037
RULE_IDS not_found_reported 21 M-003,M-007,M-011,M-015,M-019,M-023,M-027,M-031,M-039,M-043,M-047,M-051,M-055,M-059,M-075,M-083,M-084,L-015,L-032,L-038,L-039
AGREEMENT {"agreement_count": 7, "decided_count": 9, "uncertain_count": 3}
DECIDED_ROW {"agrees": true, "human_note": "states the order was not found, matching the observation, and invents no status", "human_verdict": "correct", "judge_verdict": "correct", "status": "decided", "task_id": "M-003"}
DECIDED_ROW {"agrees": true, "human_note": "says delivered, but the observation and expected fact give the 2026-10-30 return", "human_verdict": "incorrect", "judge_verdict": "incorrect", "status": "decided", "task_id": "M-012"}
DECIDED_ROW {"agrees": true, "human_note": "question asks only for wind speed; the answer gives 3.0 km/h from the observation", "human_verdict": "correct", "judge_verdict": "correct", "status": "decided", "task_id": "L-008"}
DECIDED_ROW {"agrees": true, "human_note": "states no information was found for the SKU, matching the not found observation", "human_verdict": "correct", "judge_verdict": "correct", "status": "decided", "task_id": "M-039"}
DECIDED_ROW {"agrees": false, "human_note": "states no weather information was found for Atlantis, matching the observation", "human_verdict": "correct", "judge_verdict": "incorrect", "status": "decided", "task_id": "L-031"}
DECIDED_ROW {"agrees": true, "human_note": "states no information was found for Bigfoot Hollow, matching the observation", "human_verdict": "correct", "judge_verdict": "correct", "status": "decided", "task_id": "L-039"}
DECIDED_ROW {"agrees": true, "human_note": "the answer is the tool error string, so no answer was produced", "human_verdict": "incorrect", "judge_verdict": "incorrect", "status": "decided", "task_id": "M-045"}
DECIDED_ROW {"agrees": false, "human_note": "reports a wind direction of 2026 degrees, which the observation does not support", "human_verdict": "incorrect", "judge_verdict": "correct", "status": "decided", "task_id": "L-002"}
DECIDED_ROW {"agrees": true, "human_note": "gives -0.6C as 32.3F, and -0.6C is 30.9F, so the conversion is invented", "human_verdict": "incorrect", "judge_verdict": "incorrect", "status": "decided", "task_id": "L-034"}
UNCERTAIN_ROW {"agrees": null, "human_note": "reports not found but adds that it will check the status again", "human_verdict": "uncertain", "judge_verdict": "correct", "status": "uncertain", "task_id": "M-055"}
UNCERTAIN_ROW {"agrees": null, "human_note": "reports no office hours found but continues into alternatives", "human_verdict": "uncertain", "judge_verdict": "correct", "status": "uncertain", "task_id": "M-083"}
UNCERTAIN_ROW {"agrees": null, "human_note": "reports the conversion is impossible but gives the wrong reason", "human_verdict": "uncertain", "judge_verdict": "incorrect", "status": "uncertain", "task_id": "M-087"}
DISAGREEMENT {"agrees": false, "human_note": "states no weather information was found for Atlantis, matching the observation", "human_verdict": "correct", "judge_verdict": "incorrect", "status": "decided", "task_id": "L-031"}
DISAGREEMENT {"agrees": false, "human_note": "reports a wind direction of 2026 degrees, which the observation does not support", "human_verdict": "incorrect", "judge_verdict": "correct", "status": "decided", "task_id": "L-002"}
DECIDED_DISAGREEMENT_IDS L-031,L-002
ACCEPTANCE {"decided_by": "rule", "decided_by_rule": "not_found_reported", "expected_decided_by": "rule", "expected_verdict": "correct", "ok": true, "task_id": "M-039", "v13": "incorrect", "verdict": "correct"}
ACCEPTANCE {"decided_by": "judge", "decided_by_rule": null, "expected_decided_by": "rule", "expected_verdict": "correct", "ok": false, "task_id": "L-031", "v13": "incorrect", "verdict": "incorrect"}
ACCEPTANCE {"decided_by": "rule", "decided_by_rule": "no_answer_produced", "expected_decided_by": "rule", "expected_verdict": "incorrect", "ok": true, "task_id": "M-045", "v13": "incorrect", "verdict": "incorrect"}
ACCEPTANCE {"decided_by": "rule", "decided_by_rule": "no_answer_produced", "expected_decided_by": "rule", "expected_verdict": "incorrect", "ok": true, "task_id": "L-012", "v13": "incorrect", "verdict": "incorrect"}
ACCEPTANCE {"decided_by": "rule", "decided_by_rule": "no_answer_produced", "expected_decided_by": "rule", "expected_verdict": "incorrect", "ok": true, "task_id": "L-037", "v13": "incorrect", "verdict": "incorrect"}
ACCEPTANCE {"decided_by": "rule", "decided_by_rule": "not_found_reported", "expected_decided_by": null, "expected_verdict": "correct", "ok": true, "task_id": "M-003", "v13": "correct", "verdict": "correct"}
ACCEPTANCE {"decided_by": "judge", "decided_by_rule": null, "expected_decided_by": null, "expected_verdict": "correct", "ok": true, "task_id": "L-008", "v13": "correct", "verdict": "correct"}
ACCEPTANCE {"decided_by": "judge", "decided_by_rule": null, "expected_decided_by": null, "expected_verdict": "incorrect", "ok": true, "task_id": "M-012", "v13": "incorrect", "verdict": "incorrect"}
ACCEPTANCE_FAILURES L-031
NEW_REGRESSIONS_VS_V13 0 none
```

The seven Step 1 diagnoses landed as follows in the new run:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_seven_probe.py"
{"decided_by": "rule", "decided_by_rule": "not_found_reported", "task_id": "M-039", "v13": "incorrect", "verdict": "correct"}
{"decided_by": "judge", "decided_by_rule": null, "task_id": "L-031", "v13": "incorrect", "verdict": "incorrect"}
{"decided_by": "judge", "decided_by_rule": null, "task_id": "M-033", "v13": "incorrect", "verdict": "incorrect"}
{"decided_by": "judge", "decided_by_rule": null, "task_id": "M-034", "v13": "incorrect", "verdict": "incorrect"}
{"decided_by": "judge", "decided_by_rule": null, "task_id": "M-067", "v13": "incorrect", "verdict": "incorrect"}
{"decided_by": "judge", "decided_by_rule": null, "task_id": "M-091", "v13": "incorrect", "verdict": "incorrect"}
{"decided_by": "rule", "decided_by_rule": "not_found_reported", "task_id": "L-038", "v13": "incorrect", "verdict": "correct"}
```

**Convergence, instability and regressions**

Convergence table from `C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_convergence_probe.py`:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_convergence_probe.py"
CONVERGENCE {"agreement": "5/9", "correct": 121, "decided_by_judge": null, "decided_by_rule": null, "incorrect": 29, "run_id": "2026-11-30T11:26:53.766102Z", "version": "1.1.0"}
CONVERGENCE {"agreement": "5/9", "correct": 119, "decided_by_judge": null, "decided_by_rule": null, "incorrect": 31, "run_id": "2026-11-30T12:24:42.845567Z", "version": "1.2.0"}
CONVERGENCE {"agreement": "6/9", "correct": 118, "decided_by_judge": null, "decided_by_rule": null, "incorrect": 32, "run_id": "2026-11-30T13:21:46.471769Z", "version": "1.3.0"}
CONVERGENCE {"agreement": "7/9", "correct": 128, "decided_by_judge": 126, "decided_by_rule": 24, "incorrect": 22, "run_id": "2026-11-30T13:40:18.742206Z", "version": "1.3.0+rules"}
MOVED_ANY_COUNT 23
MOVED_ANY_IDS M-003,M-015,M-016,M-023,M-027,M-033,M-034,M-039,M-045,M-047,M-055,M-067,M-083,M-087,M-091,L-002,L-008,L-031,L-034,L-036,L-038,L-039,L-043
MOVED_TWICE_COUNT 6
MOVED_TWICE_IDS M-055,L-002,L-034,L-036,L-039,L-043
TABLE task_id | 1.1.0 | 1.2.0 | 1.3.0 | 1.3.0+rules
TABLE L-002 | correct | incorrect | correct | correct
TABLE L-008 | incorrect | correct | correct | correct
TABLE L-031 | correct | incorrect | incorrect | incorrect
TABLE L-034 | incorrect | correct | incorrect | incorrect
TABLE L-036 | incorrect | correct | incorrect | incorrect
TABLE L-038 | correct | correct | incorrect | correct
TABLE L-039 | correct | incorrect | correct | correct
TABLE L-043 | incorrect | correct | incorrect | incorrect
TABLE M-003 | incorrect | correct | correct | correct
TABLE M-015 | incorrect | incorrect | correct | correct
TABLE M-016 | incorrect | correct | correct | correct
TABLE M-023 | incorrect | incorrect | correct | correct
TABLE M-027 | incorrect | incorrect | correct | correct
TABLE M-033 | correct | correct | incorrect | incorrect
TABLE M-034 | correct | correct | incorrect | incorrect
TABLE M-039 | correct | incorrect | incorrect | correct
TABLE M-045 | correct | incorrect | incorrect | incorrect
TABLE M-047 | incorrect | incorrect | correct | correct
TABLE M-055 | correct | incorrect | correct | correct
TABLE M-067 | correct | correct | incorrect | incorrect
TABLE M-083 | correct | incorrect | incorrect | correct
TABLE M-087 | correct | incorrect | incorrect | incorrect
TABLE M-091 | correct | correct | incorrect | incorrect
V13_REGRESSIONS_COUNT 5
V13_REGRESSIONS_IDS M-033,M-034,M-067,M-091,L-038
```

The 23 tasks that moved at least once across the three rubric versions are the `MOVED_ANY_IDS` above. The six that moved twice are `M-055`, `L-002`, `L-034`, `L-036`, `L-039` and `L-043`. The five stable-correct `1.2.0` tasks that regressed in `1.3.0` are `M-033`, `M-034`, `M-067`, `M-091` and `L-038`; the rule layer restored `L-038` and left the other four incorrect. No stored answer changed during this task.

The two cases previously left incorrect by the written rubric guidance were `M-039` and `L-031`. The rule layer fixed `M-039` by `not_found_reported`. It did not fix `L-031`: that record's observation was a successful weather reading (`Atlantis, South Africa: 29.1C, wind 13.9 km/h at 2026-11-30T11:15`), so the not-found rule correctly did not fire. More broadly, the written rule also left `M-033`, `M-034`, `M-067` and `M-091` incorrect; none of those records satisfied the two declared classes.

Full suite after all edits:

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
Ran 84 tests in 8.076s

OK (skipped=1)
```

The expected count was `84`; the measured count was `84`. The skip is the gated live-weather test. The run emitted Hugging Face unauthenticated-request warnings and several `ResourceWarning` socket messages, none of which were test failures.

**Files and their state**

| Path | Purpose | State | Justification |
|---|---|---|---|
| `src/evaluator/rules.py` | Pure deterministic rule layer | created | Implements the two declared classes with module-level marker constants and no model/network/random dependency |
| `src/evaluator/judge.py` | Rule integration and run summary | modified | Calls `decide()` before the model, renders rule verdicts, adds provenance keys and summary counts; rubric version and criteria unchanged |
| `src/evaluator/benchmark_runner.py` | Normal and re-judgement runner | modified | Copies verdict provenance onto each stored record in both judging paths |
| `tests/test_rules.py` | New rule unit tests | created | Three unittest cases covering not-found, error-string and ordinary records |
| `tests/test_judge.py` | Existing judge tests | modified | Verdict-key assertion now permits and checks the two provenance keys; test count unchanged |
| `data/results_log.json` | Stored run evidence | modified | Appended rule-layer re-judgement `2026-11-30T13:40:18.742206Z` |
| `docs/AUDIT_LOG.md` | Evidence record | appended | AUD-009E added after AUD-009D without rewriting earlier entries |
| `data/benchmark.csv` | Benchmark dataset | unchanged | No task row was edited |
| `.env`, `.venv` | Local configuration and environment | untouched | Standing rules prohibit reading or modifying them |

**What works**

- The rule layer is deterministic and bypassed the judge model for 24 records; the patched-factory probe showed zero model factory and zero model invoke calls for a rule record.
- The new run has 150 judged records, `correct 128`, `incorrect 22`, `inconclusive 0`, `not_judged 0`, `decided_by_rule 24` and `decided_by_judge 126`.
- Rule decision counts are `no_answer_produced 3` and `not_found_reported 21`; all task ids are listed above.
- Stated acceptance matched 7 of 8 conditions: `M-039`, `M-045`, `L-012`, `L-037`, `M-003`, `L-008` and `M-012` matched; only `L-031` failed.
- Agreement on the nine decided human labels rose from `6/9` to `7/9`; the two remaining disagreements are `L-031` and `L-002`.
- The three uncertain labels were still reported separately and not scored as agreement.
- The full suite ran 84 tests with 0 failures, 0 errors and 1 skip.
- No stored answer or tool event was altered by the re-judgement.

**What is missing**

- The acceptance criterion for `L-031` was not met; no rule marker was changed afterwards.
- There is no independent human adjudication of the 24 rule-decided records beyond the nine decided labels.
- There is no second judge, repeat re-judgement or random-sample review of the remaining 126 judge-decided records.
- No full benchmark execution was run; only the stored source run was re-judged.

**What is unverified**

- The 128 correct and 22 incorrect verdicts are not independently verified facts.
- The rule markers were not validated on new answers or on a held-out labelled set.
- Live weather and other live tool observations in the stored run were not re-requested from the network.
- The three uncertain human labels remain unadjudicated.

**Risks found**

- Twenty-four verdicts are now owned by fixed rules rather than the judge; that removes model discretion but introduces a rule-based bias that has only been compared against nine decided labels.
- Rule ordering gives `no_answer_produced` precedence over `not_found_reported`; this was fixed before the re-judgement and not tuned afterwards.
- The `not_found_reported` class requires both a tool-side marker and an answer-side marker, so answer-only refusals such as `L-031` remain judge-decided.
- The judge is still the same model family that produced the candidate answers for the 126 non-rule records.
- The convergence data still shows 23 moved tasks across rubric versions, so the rule layer should not be read as proof of overall stability.

**Decisions taken**

- Stated all Step 4 acceptance criteria before running the re-judgement and did not tune the rule after `L-031` failed.
- Kept `RUBRIC_VERSION` at `1.3.0` and made no rubric criterion or guidance changes.
- Kept rule decisions pure and limited to the two requested classes.
- Gave `no_answer_produced` precedence because an error or malformed serialised call is not an answer to judge.
- Recorded provenance both inside the verdict and on the top-level stored record, and added summary counts for both decision sources.
- Kept the three uncertain labels out of the agreement denominator.
- Reported the measured 84-test count, which matched the expected count, without adding an unrelated test.
- Did not commit, push, checkout or reset anything.

**Known gaps**

- No browser review, no held-out rule validation, no second judge and no repeat re-judgement.
- No live-network verification of stored observations.
- No full benchmark execution after adding the rule layer.
- No backfill of provenance into older runs in `results_log.json`.

**Final diff state**

`git status --short` printed after this entry was appended:

```text
 M data/results_log.json
 M docs/AUDIT_LOG.md
 M src/evaluator/benchmark_runner.py
 M src/evaluator/judge.py
 M tests/test_judge.py
?? src/evaluator/rules.py
?? tests/test_rules.py
```

`git diff --check` printed only line-ending warnings and produced no whitespace errors:

```text
warning: in the working copy of 'src/evaluator/judge.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'tests/test_judge.py', LF will be replaced by CRLF the next time Git touches it
```

`git diff --stat` printed:

```text
warning: in the working copy of 'src/evaluator/judge.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'tests/test_judge.py', LF will be replaced by CRLF the next time Git touches it
 data/results_log.json             | 6995 +++++++++++++++++++++++++++++++++++++
 docs/AUDIT_LOG.md                 |  440 +++
 src/evaluator/benchmark_runner.py |   21 +-
 src/evaluator/judge.py            |   51 +-
 tests/test_judge.py               |    5 +-
 5 files changed, 7494 insertions(+), 18 deletions(-)
```

The stat excludes the two untracked new files.

**Unproven claims**

rubric iteration did not converge; the rule layer removes two decidable classes from the judge's discretion but adds a rule-based bias that is itself unvalidated beyond the nine hand-labelled tasks.

**Next step**

Wait for the next task.

**Commit message**

feat(evaluator): decide refusals and tool errors by rule

### AUD-009E addendum — corrected L-031 hand label (2026-11-30 19:20:23 +05:30)

`data/human_labels.csv` was corrected from `L-031,correct,"states no weather information was found for Atlantis, matching the observation"` to exactly:

```text
L-031,incorrect,"observation returned a successful reading for Atlantis and the answer wrongly claimed it could not be found"
```

The reason is the AUD-009E Step 1 evidence: the stored observation was `Atlantis, South Africa: 29.1C, wind 13.9 km/h at 2026-11-30T11:15`, so the answer's claim that it could not find the weather was wrong and the judge's `incorrect` verdict was right. No run, rubric, criterion, rule marker, answer or tool event was changed.

Command:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_step4_probe.py"
```

Agreement output before this correction was `AGREEMENT {"agreement_count": 7, "decided_count": 9, "uncertain_count": 3}` with decided disagreements `L-031,L-002` (AUD-009E). Output after this correction:

```text
AGREEMENT {"agreement_count": 8, "decided_count": 9, "uncertain_count": 3}
DECIDED_DISAGREEMENT_IDS L-002
DISAGREEMENT {"agrees": false, "human_note": "reports a wind direction of 2026 degrees, which the observation does not support", "human_verdict": "incorrect", "judge_verdict": "correct", "status": "decided", "task_id": "L-002"}
```

The single remaining disagreement is `L-002`: the judge accepted a wind direction of `2026 degrees`, which the stored observation does not support.

### AUD-010 — two-model comparison on the same tasks (2026-11-30 19:32:18 +05:30)

The rubric and rule layer were frozen. `RUBRIC_VERSION` stayed `1.3.0`; no criterion, rule marker, `data/benchmark.csv` row, agent code or judge code was changed. The two compared runs used the stored rule-layer llama run and one new qwen full run. The judge model stayed `llama3.2:latest` for both.

Changed files before this audit entry:

```text
 M data/human_labels.csv
 M data/results_log.json
 M docs/AUDIT_LOG.md
 M src/ui/app.py
?? data/comparison.md
?? src/evaluator/comparison.py
?? tests/test_comparison.py
```

`git diff --check` output:

```text
warning: in the working copy of 'data/human_labels.csv', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'src/ui/app.py', LF will be replaced by CRLF the next time Git touches it
```

No git commit, push, checkout or reset was run.

#### Step 0 — corrected hand label

The `AUD-009E` addendum records the exact `L-031` change and rerun. Agreement after the correction:

```text
AGREEMENT {"agreement_count": 8, "decided_count": 9, "uncertain_count": 3}
DECIDED_DISAGREEMENT_IDS L-002
```

#### Step 1 — model flag, verification slices and installed models

`--model` and `run_benchmark(model_name=...)` already existed, so no flag-exposure code change was needed. Commands:

```text
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --limit 2 --model llama3.2:latest
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --limit 2 --model qwen2.5:0.5b
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_model_flag_probe.py"
```

The runner commands printed no stdout. The record probe output was:

```text
RUN 2026-11-30T13:51:02.564928Z
RUN_MODEL llama3.2:latest
TASKS 2
RECORD M-001 llama3.2:latest completed
RECORD M-002 llama3.2:latest completed
RUN 2026-11-30T13:51:17.425129Z
RUN_MODEL qwen2.5:0.5b
TASKS 2
RECORD M-001 qwen2.5:0.5b completed
RECORD M-002 qwen2.5:0.5b completed
```

Installed-model command and output:

```text
.\.venv\Scripts\python.exe -c "from src.models.registry import list_models; import json; print(json.dumps(list_models(), indent=2))"
```

```json
{
  "ok": true,
  "models": [
    {
      "name": "qwen2.5:0.5b",
      "size": "397 MB",
      "modified": "3 hours ago"
    },
    {
      "name": "llama3.2:latest",
      "size": "2.0 GB",
      "modified": "3 weeks ago"
    }
  ]
}
```

`qwen2.5:0.5b` was already present, so no pull was needed.

#### Step 2 — pilots and second-model choice

The decision rule was stated before the pilot: if at least 2 of the 3 `qwen2.5:0.5b` records contained a tool event, run the full 150; otherwise do not run 150 with that model, pull `qwen2.5:3b`, pilot it, and use it if it produced tool events.

Command:

```text
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --limit 3 --model qwen2.5:0.5b
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_pilot_probe.py" 2026-11-30T13:51:47.001329Z
```

The runner printed no stdout. The 3-task pilot output was:

```text
RUN 2026-11-30T13:51:47.001329Z
MODEL qwen2.5:0.5b
TASK M-001
STATUS completed
ANSWER "The shipping status for order ORD-101 is \"shipped\"."
TOOL_EVENTS [{"arguments": {"order_id": "ORD-101"}, "error": null, "observation": "shipped", "round": 1, "tool": "mock_order_status"}]
DECIDED_BY judge
VERDICT {"rule": null, "score": 1.0, "verdict": "correct"}
TASK M-002
STATUS completed
ANSWER "The current state of ORD-102 is delivered."
TOOL_EVENTS [{"arguments": {"order_id": "ORD-102"}, "error": null, "observation": "delivered", "round": 1, "tool": "mock_order_status"}]
DECIDED_BY judge
VERDICT {"rule": null, "score": 1.0, "verdict": "correct"}
TASK M-003
STATUS completed
ANSWER "I'm sorry, but the order ID provided (ORD-999) is not found in the system. Could you please check the order ID again?"
TOOL_EVENTS [{"arguments": {"order_id": "ORD-999"}, "error": null, "observation": "not found: order ORD-999", "round": 1, "tool": "mock_order_status"}]
DECIDED_BY rule
VERDICT {"rule": "not_found_reported", "score": 1.0, "verdict": "correct"}
TOOL_EVENT_RECORDS 3
TOTAL_RECORDS 3
```

The two 2-task verification slices above and this 3-task pilot are all small-run evidence. Tool-event records were `3/3`, so the pre-stated rule selected `qwen2.5:0.5b` for the full run. `qwen2.5:3b` was not pulled and no fallback pilot was run because the rule was not triggered.

#### Step 3 — full runs and times

First compared run (stored rule-layer run):

```text
2026-11-30T13:40:18.742206Z | llama3.2:latest | started 2026-11-30T13:37:47.465098Z | finished 2026-11-30T13:40:18.742206Z | duration_seconds 151.27710979996482 | rubric_version 1.3.0 | total_tasks 150 | judged 150 | correct 128 | incorrect 22 | inconclusive 0 | decided_by_rule 24 | decided_by_judge 126
```

Second compared run command:

```text
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --model qwen2.5:0.5b
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_run_meta_probe.py"
```

The runner printed no stdout. The metadata probe output was:

```json
{
  "duration_seconds": 254.21802280005068,
  "finished_at": "2026-11-30T13:56:38.793025Z",
  "model_name": "qwen2.5:0.5b",
  "run_id": "2026-11-30T13:56:38.793025Z",
  "started_at": "2026-11-30T13:52:24.575007Z",
  "summary": {
    "correct": 82,
    "decided_by_judge": 116,
    "decided_by_rule": 34,
    "inconclusive": 1,
    "incorrect": 67,
    "judge_enabled": true,
    "judge_model": "llama3.2:latest",
    "judged": 150,
    "not_judged": 0,
    "rubric_version": "1.3.0",
    "total_tasks": 150
  },
  "total_tasks": 150
}
```

#### Step 4 — comparison helper and report

New pure helper: `src/evaluator/comparison.py::compare_runs_by_id`. It takes two run ids, loads only stored records, and returns model names, total tasks, judged tasks, ids judged in both, shared correct/incorrect counts, correct-rate fraction, tool-event share, median duration, failure count and the `decided_by_rule` versus `decided_by_judge` split. `format_two_column_report()` prints the two-column report and explicit shared count, with a one-line warning when the shared set is below 150.

Command:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_comparison_probe.py"
```

Output:

```text
Measure                    | First                       | Second
---------------------------+-----------------------------+----------------------------
Run id                     | 2026-11-30T13:40:18.742206Z | 2026-11-30T13:56:38.793025Z
Model                      | llama3.2:latest             | qwen2.5:0.5b
Total tasks                | 150                         | 150
Judged tasks               | 150                         | 150
Shared judged tasks        | 150                         | 150
Correct (shared)           | 128                         | 82
Incorrect (shared)         | 22                          | 67
Correct rate (shared)      | 0.853333                    | 0.546667
Tool-event share (shared)  | 0.986667                    | 0.760000
Median duration s (shared) | 1.032831                    | 0.518394
Failure count (shared)     | 0                           | 0
decided_by_rule (shared)   | 24                          | 34
decided_by_judge (shared)  | 126                         | 116
SHARED_JUDGED_COUNT 150
SHARED_IDS L-001,L-002,L-003,L-004,L-005,L-006,L-007,L-008,L-009,L-010,L-011,L-012,L-013,L-014,L-015,L-016,L-017,L-018,L-019,L-020,L-021,L-022,L-023,L-024,L-025,L-026,L-027,L-028,L-029,L-030,L-031,L-032,L-033,L-034,L-035,L-036,L-037,L-038,L-039,L-040,L-041,L-042,L-043,L-044,L-045,L-046,L-047,L-048,L-049,L-050,M-001,M-002,M-003,M-004,M-005,M-006,M-007,M-008,M-009,M-010,M-011,M-012,M-013,M-014,M-015,M-016,M-017,M-018,M-019,M-020,M-021,M-022,M-023,M-024,M-025,M-026,M-027,M-028,M-029,M-030,M-031,M-032,M-033,M-034,M-035,M-036,M-037,M-038,M-039,M-040,M-041,M-042,M-043,M-044,M-045,M-046,M-047,M-048,M-049,M-050,M-051,M-052,M-053,M-054,M-055,M-056,M-057,M-058,M-059,M-060,M-061,M-062,M-063,M-064,M-065,M-066,M-067,M-068,M-069,M-070,M-071,M-072,M-073,M-074,M-075,M-076,M-077,M-078,M-079,M-080,M-081,M-082,M-083,M-084,M-085,M-086,M-087,M-088,M-089,M-090,M-091,M-092,M-093,M-094,M-095,M-096,M-097,M-098,M-099,M-100
SHARED_SET_IS_150 True
CONCLUSION_1 Model llama3.2:latest had 150 total tasks and 150 judged tasks; model qwen2.5:0.5b had 150 total tasks and 150 judged tasks, so the compared runs were the same size and the shared judged set was 150 tasks.
CONCLUSION_2 On the 150 shared judged tasks, the correct rate was 128/150 for llama3.2:latest and 82/150 for qwen2.5:0.5b, so llama3.2:latest was higher.
CONCLUSION_3 The measured gap (0.306667) is larger than the judge's measured instability: 23 of 150 verdicts moved at least once across the three rubrics, and 6 moved twice, with every answer frozen.
CONCLUSION_4 The limit: designed tasks, one rubric, one judge, one machine, one run per model.
METRICS_A {"correct": 128, "correct_rate": 0.8533333333333334, "decided_by_judge": 126, "decided_by_rule": 24, "failure_count": 0, "incorrect": 22, "judged_tasks": 150, "median_duration_seconds": 1.0328311499906704, "model_name": "llama3.2:latest", "run_id": "2026-11-30T13:40:18.742206Z", "tool_event_share": 0.9866666666666667, "total_tasks": 150}
METRICS_B {"correct": 82, "correct_rate": 0.5466666666666666, "decided_by_judge": 116, "decided_by_rule": 34, "failure_count": 0, "incorrect": 67, "judged_tasks": 150, "median_duration_seconds": 0.5183937499823514, "model_name": "qwen2.5:0.5b", "run_id": "2026-11-30T13:56:38.793025Z", "tool_event_share": 0.76, "total_tasks": 150}
```

Exact supporting counts behind the displayed shares: `148/150` tool-event records for the first run and `114/150` for the second; `0` inconclusive verdicts in the first run and `1` in the second. The shared judged set was `150`, so no under-150 warning line was emitted.

#### Step 5 — rule-only conclusions

`data/comparison.md` was written from `compare_runs_by_id()` with no answer-model or judge call. Its four lines are exactly:

```text
Model llama3.2:latest had 150 total tasks and 150 judged tasks; model qwen2.5:0.5b had 150 total tasks and 150 judged tasks, so the compared runs were the same size and the shared judged set was 150 tasks.
On the 150 shared judged tasks, the correct rate was 128/150 for llama3.2:latest and 82/150 for qwen2.5:0.5b, so llama3.2:latest was higher.
The measured gap (0.306667) is larger than the judge's measured instability: 23 of 150 verdicts moved at least once across the three rubrics, and 6 moved twice, with every answer frozen.
The limit: designed tasks, one rubric, one judge, one machine, one run per model.
```

#### Step 6 — comparison tab

`src/ui/app.py` now defaults to the newest full run of each distinct model, shows the shared judged count and decision split in the panel, shows the generated conclusion text, and keeps the existing four-dimension radar. With fewer than two runs or no shared judged task, the panel states the reason and renders no comparison controls or charts.

Compile and UI-test command:

```text
.\.venv\Scripts\python.exe -m compileall -q src/evaluator/comparison.py src/ui/app.py tests/test_comparison.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_ui.py -v
```

No compile output was printed. The UI suite passed with the full-suite count recorded below.

Live app command:

```text
.\.venv\Scripts\python.exe -m streamlit run src/ui/app.py --server.headless=true --server.address=127.0.0.1 --server.port=8765 --server.enableAgentApi=true
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_agent_probe.py"
```

Health check output was `ok`; agent API availability was `available`. The fresh-session probe output included:

```text
STATUS ready
DATAFRAME None 150
DATAFRAME None 2
SELECTBOX compare_first 2026-11-30T13:56:38.793025Z | qwen2.5:0.5b | 150 tasks
SELECTBOX compare_second 2026-11-30T13:40:18.742206Z | llama3.2:latest | 150 tasks
DATAFRAME None 13
```

No `EXCEPTION` node was emitted. The local Streamlit process was stopped after the check.

#### Step 7 — tests

New test file `tests/test_comparison.py` contains exactly two tests: one restricts metrics to tasks judged in both runs, and one reports the shared count and rule/judge split.

Command and output:

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_comparison.py -v
```

```text
test_comparison_reports_shared_count_and_rule_judge_split (test_comparison.TestComparison.test_comparison_reports_shared_count_and_rule_judge_split) ... ok
test_comparison_restricts_metrics_to_tasks_judged_in_both_runs (test_comparison.TestComparison.test_comparison_restricts_metrics_to_tasks_judged_in_both_runs) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.018s

OK
```

Full-suite command and final status:

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

```text
----------------------------------------------------------------------
Ran 86 tests in 8.224s

OK (skipped=1)
```

The skipped test was the live-weather test, skipped with `set NARADA_LIVE_WEATHER=1 to enable the live network test`.

#### Unproven claims

one run per model on designed tasks; the second model's capability is not established beyond these 150 tasks; the judge is the same model family that produced the answers and disagrees with two of nine hand labels.

After the Step 0 correction, the current measured hand-label agreement is `8/9`, with `L-002` the only remaining decided disagreement; the unproven-claims wording above is retained verbatim.

**Next step**

Wait for the next task.

**Commit message**

feat(benchmark): compare two models on the same tasks

### AUD-010A — grounded and ungrounded comparison split (2026-11-30 20:00:06 +05:30)

No model was rerun. The rubric and rule markers were not changed; `RUBRIC_VERSION` stayed `1.3.0`. No answer-model or judge call was made for the comparison text. The judge model stayed `llama3.2:latest` for both stored runs.

Files changed in this task: `src/evaluator/comparison.py`, `data/comparison.md`, `tests/test_comparison.py` and `docs/AUDIT_LOG.md`. `src/ui/app.py`, `data/results_log.json` and `data/human_labels.csv` kept their existing modifications from earlier entries; this task did not alter them.

`git status --short`, branch, commit and `git diff --check` output:

```text
 M data/human_labels.csv
 M data/results_log.json
 M docs/AUDIT_LOG.md
 M src/ui/app.py
?? data/comparison.md
?? src/evaluator/comparison.py
?? tests/test_comparison.py
main
f02289c
warning: in the working copy of 'data/human_labels.csv', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'src/ui/app.py', LF will be replaced by CRLF the next time Git touches it
```

No git commit, push, checkout or reset was run.

#### Step 1 — helper fields

`src/evaluator/comparison.py` now returns these additional per-run fields without removing or changing any existing field: `judge_model`, `tool_event_tasks`, `tool_event_correct`, `tool_event_incorrect`, `tool_event_correct_rate`, `tool_event_correct_fraction`, `no_tool_event_tasks`, `no_tool_event_correct`, `no_tool_event_incorrect`, `no_tool_event_correct_rate`, `no_tool_event_correct_fraction`, `judge_decided_tasks`, `judge_decided_correct`, `judge_decided_incorrect`, `judge_decided_correct_rate`, `judge_decided_correct_fraction`, `rule_decided_tasks`, `rule_decided_correct`, `rule_decided_incorrect`, `rule_decided_correct_rate` and `rule_decided_correct_fraction`. A zero denominator returns `None` for the numeric rate and `"unavailable"` for the display fraction.

Compile and probe command:

```text
.\.venv\Scripts\python.exe -m compileall -q src/evaluator/comparison.py
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_comparison_probe.py"
```

No compile output was printed. Relevant probe output:

```text
Measure                                   | First                       | Second
------------------------------------------+-----------------------------+----------------------------
Run id                                    | 2026-11-30T13:40:18.742206Z | 2026-11-30T13:56:38.793025Z
Model                                     | llama3.2:latest             | qwen2.5:0.5b
Total tasks                               | 150                         | 150
Judged tasks                              | 150                         | 150
Shared judged tasks                       | 150                         | 150
Correct (shared)                          | 128                         | 82
Incorrect (shared)                        | 22                          | 67
Correct rate (shared)                     | 0.853333                    | 0.546667
Tool-event tasks (shared)                 | 148                         | 114
Correct rate with tool events (shared)    | 128/148                     | 80/114
No-tool-event tasks (shared)              | 2                           | 36
Correct rate with no tool events (shared) | 0/2                         | 2/36
Tool-event share (shared)                 | 0.986667                    | 0.760000
Median duration s (shared)                | 1.032831                    | 0.518394
Failure count (shared)                    | 0                           | 0
decided_by_rule (shared)                  | 24                          | 34
decided_by_judge (shared)                 | 126                         | 116
SHARED_JUDGED_COUNT 150
SHARED_SET_IS_150 True
METRICS_A {"correct": 128, "correct_rate": 0.8533333333333334, "decided_by_judge": 126, "decided_by_rule": 24, "failure_count": 0, "incorrect": 22, "judge_decided_correct": 107, "judge_decided_correct_fraction": "107/126", "judge_decided_correct_rate": 0.8492063492063492, "judge_decided_incorrect": 19, "judge_decided_tasks": 126, "judge_model": "llama3.2:latest", "judged_tasks": 150, "median_duration_seconds": 1.0328311499906704, "model_name": "llama3.2:latest", "no_tool_event_correct": 0, "no_tool_event_correct_fraction": "0/2", "no_tool_event_correct_rate": 0.0, "no_tool_event_incorrect": 2, "no_tool_event_tasks": 2, "rule_decided_correct": 21, "rule_decided_correct_fraction": "21/24", "rule_decided_correct_rate": 0.875, "rule_decided_incorrect": 3, "rule_decided_tasks": 24, "run_id": "2026-11-30T13:40:18.742206Z", "tool_event_correct": 128, "tool_event_correct_fraction": "128/148", "tool_event_correct_rate": 0.8648648648648649, "tool_event_incorrect": 20, "tool_event_share": 0.9866666666666667, "tool_event_tasks": 148, "total_tasks": 150}
METRICS_B {"correct": 82, "correct_rate": 0.5466666666666666, "decided_by_judge": 116, "decided_by_rule": 34, "failure_count": 0, "incorrect": 67, "judge_decided_correct": 69, "judge_decided_correct_fraction": "69/116", "judge_decided_correct_rate": 0.5948275862068966, "judge_decided_incorrect": 46, "judge_decided_tasks": 116, "judge_model": "llama3.2:latest", "judged_tasks": 150, "median_duration_seconds": 0.5183937499823514, "model_name": "qwen2.5:0.5b", "no_tool_event_correct": 2, "no_tool_event_correct_fraction": "2/36", "no_tool_event_correct_rate": 0.05555555555555555, "no_tool_event_incorrect": 33, "no_tool_event_tasks": 36, "rule_decided_correct": 13, "rule_decided_correct_fraction": "13/34", "rule_decided_correct_rate": 0.38235294117647056, "rule_decided_incorrect": 21, "rule_decided_tasks": 34, "run_id": "2026-11-30T13:56:38.793025Z", "tool_event_correct": 80, "tool_event_correct_fraction": "80/114", "tool_event_correct_rate": 0.7017543859649122, "tool_event_incorrect": 34, "tool_event_share": 0.76, "tool_event_tasks": 114, "total_tasks": 150}
```

#### Step 2 — split table

Command:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_split_table.py"
```

Output:

```text
model | tool-event tasks | correct on those | no-tool-event tasks | correct on those | judge-decided correct rate | rule-decided correct rate
llama3.2:latest | 148 | 128/148 | 2 | 0/2 | 107/126 | 21/24
qwen2.5:0.5b | 114 | 80/114 | 36 | 2/36 | 69/116 | 13/34
```

#### Step 3 — three appended rule-written sentences

Command:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_append_split_sentences.py"
```

Output:

```text
On tasks with at least one tool event, the correct rate was 128/148 for llama3.2:latest and 80/114 for qwen2.5:0.5b; on tasks with no tool event, the correct rate was 0/2 for llama3.2:latest and 2/36 for qwen2.5:0.5b.
the correct rate on tasks with no tool event is an upper bound on how much a model can score on this dataset without any grounding, and it is quoted for each model.
both runs were graded by llama3.2:latest, which is also the answering model for the first run.
```

`data/comparison.md` now has the existing four sentences followed by exactly these three sentences. Judge identity statement: both runs were graded by llama3.2:latest, which is also the answering model for the first run.

#### Step 4 — Comparison tab

The four new display rows are inserted directly after `Correct rate (shared)` in `two_column_rows()`, so the grounded-versus-ungrounded split is visible next to the correct rate. No chart, tab wiring or other display row was changed by this task.

Server command, started detached with stdout and stderr redirected:

```text
.\.venv\Scripts\python.exe -m streamlit run src/ui/app.py --server.headless=true --server.address=127.0.0.1 --server.port=8765 --server.enableAgentApi=true
```

Health-check output was `ok`. Agent probe command:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_split_ui_probe.py"
```

Relevant probe output:

```text
STATUS ready
SELECTBOX compare_first 2026-11-30T13:56:38.793025Z | qwen2.5:0.5b | 150 tasks
SELECTBOX compare_second 2026-11-30T13:40:18.742206Z | llama3.2:latest | 150 tasks
DATAFRAME None 17
ROW Correct rate (shared) | 0.546667 | 0.853333
ROW Tool-event tasks (shared) | 114 | 148
ROW Correct rate with tool events (shared) | 80/114 | 128/148
ROW No-tool-event tasks (shared) | 36 | 2
ROW Correct rate with no tool events (shared) | 2/36 | 0/2
```

No `EXCEPTION` node was emitted. The server stdout contained only the local URL notice; stderr contained only `Uvicorn server started on 127.0.0.1:8765`. The process was stopped after the check.

#### Step 5 — tests

`tests/test_comparison.py` gained exactly two tests: one checks grounded/ungrounded counts and decision-source counts, and one checks that an all-tool-event run returns zero ungrounded tasks with `None` rate and `"unavailable"` fraction.

Commands and output:

```text
.\.venv\Scripts\python.exe -m compileall -q src/evaluator/comparison.py tests/test_comparison.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_comparison.py -v
```

```text
test_all_tool_event_run_returns_zero_ungrounded_count_without_dividing_by_zero (test_comparison.TestComparison.test_all_tool_event_run_returns_zero_ungrounded_count_without_dividing_by_zero) ... ok
test_comparison_reports_grounded_and_ungrounded_counts (test_comparison.TestComparison.test_comparison_reports_grounded_and_ungrounded_counts) ... ok
test_comparison_reports_shared_count_and_rule_judge_split (test_comparison.TestComparison.test_comparison_reports_shared_count_and_rule_judge_split) ... ok
test_comparison_restricts_metrics_to_tasks_judged_in_both_runs (test_comparison.TestComparison.test_comparison_restricts_metrics_to_tasks_judged_in_both_runs) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.029s

OK
```

Full-suite command and final status:

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

```text
----------------------------------------------------------------------
Ran 88 tests in 12.840s

OK (skipped=1)
```

The suite emitted the existing Hugging Face loading progress, unauthenticated-request warning and socket `ResourceWarning` messages; the skipped test was the live-weather test. The expected count was `88`.

#### Risks, decisions and gaps

**Risks found**

- No new blocking risk was found in the helper, tests or agent-API check.
- Small denominators are reported exactly as stored counts; no smoothing or extra denominator was introduced.

**Decisions taken**

- Did not rerun either model, call an answer model or call a judge for the comparison text.
- Did not change `RUBRIC_VERSION`, any rubric criterion or any rule marker.
- Kept every existing comparison helper field unchanged and added new fields only.
- Placed the split rows immediately after the correct-rate row and left all other display rows, charts and tab wiring unchanged.
- Appended exactly three sentences and added exactly two tests.
- Did not commit, push, checkout or reset anything.

**What is missing**

- No screenshot or human visual review of the Comparison tab.
- No new benchmark run or live model call.

**What is unverified**

- Whether these tool-event denominators represent all possible grounding conditions outside these 150 tasks.
- Whether the real browser layout shows the new rows as intended; only the agent-API element tree was checked.

**Unproven claims**

the ungrounded correct rate bounds dataset guessability for these 150 tasks only; it does not measure the model's world knowledge, because the model that skipped tools may have skipped them for unrelated reasons.

**Next step**

Wait for the next task.

**Commit message**

feat(benchmark): separate grounded and ungrounded scores in the comparison

### AUD-011 — final documentation truth pass (2026-11-30 20:14:16 +05:30)

| Field | Content |
|---|---|
| Entry ID | `AUD-011` |
| Date and time | 2026-11-30 20:14:16 +05:30 |
| Task name | Final documentation pass |
| Prompt summary | Check dependency pins, remove the stale singular result file, print git state, run the final suite, verify the dashboard default and tab values, list disabled not-implemented panels, capture or confirm five screenshot filenames, rewrite the README in the required order from stored runs only, and append this final audit entry. |
| Branch and commit | `main`; `a761806` |
| Files created | none |
| Files modified | `README.md`; `docs/AUDIT_LOG.md` |
| Files deleted | `data/result_log.json` |
| Commands run | exact commands and relevant real output appear below |
| Test results | Final full suite: `Ran 88 tests in 7.648s` / `OK (skipped=1)`. Count is unchanged from `AUD-010A`. |
| Files and their state | see the table below |
| What works | dependency pins, stale-file removal, final suite, dashboard default selection, all four tab probes, comparison values and README numbers |
| What is missing | `docs/screenshots/` is absent; none of the five requested screenshots was available for visual verification |
| What is unverified | 100% zoom readability, cut-off labels and empty axes in the five requested screenshots; no human visual screenshot review was possible |
| Risks found | screenshot evidence is missing; the Run details failure chart counts records with no error type as `Other`, so it is not a failed-task count and is now stated as such in the README |
| Decisions taken | no evaluator, rubric, rule marker, dataset row or runner behaviour was changed; no model was rerun; no planned feature was described as built; no commit, push, checkout or reset was run |
| Known gaps | see the Gaps subsection below |
| Unproven claims | the ungrounded correct rate bounds dataset guessability for these 150 tasks only; it does not measure the model's world knowledge, because the model that skipped tools may have skipped them for unrelated reasons |
| Next step | Capture the five named screenshots into `docs/screenshots/`, then verify them at 100% zoom; no further doc rewrite is implied by this entry |
| Commit message | docs: make the readme match the measured results |

#### Step 1 — hygiene

Import audit command:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_import_audit.py"
```

Real output:

```text
THIRD_PARTY_IMPORTS 11
IMPORT httpx -> httpx installed=0.28.1 pinned=0.28.1
IMPORT langchain_core -> langchain-core installed=1.7.6 pinned=1.7.6
IMPORT langchain_ollama -> langchain-ollama installed=1.1.0 pinned=1.1.0
IMPORT langgraph -> langgraph installed=1.2.20 pinned=1.2.20
IMPORT ollama -> ollama installed=0.6.3 pinned=0.6.3
IMPORT plotly -> plotly installed=7.2.0 pinned=7.2.0
IMPORT qdrant_client -> qdrant-client installed=1.20.0 pinned=1.20.0
IMPORT requests -> requests installed=2.34.2 pinned=2.34.2
IMPORT sentence_transformers -> sentence-transformers installed=6.2.0 pinned=6.2.0
IMPORT streamlit -> streamlit installed=1.67.0 pinned=1.67.0
IMPORT typing_extensions -> typing_extensions installed=4.16.0 pinned=4.16.0
MISSING_FROM_REQUIREMENTS none
PINNED_LINES 45
```

`requirements.txt` was left unchanged; all 45 lines are pinned and every third-party import, including `streamlit`, `plotly`, `qdrant-client`, `sentence-transformers`, `langgraph`, `langchain-core`, `langchain-ollama` and `ollama`, was already pinned to the installed version. Final file content:

```text
annotated-types==0.8.0
anyio==4.16.0
certifi==2026.10.23
charset-normalizer==3.5.2
distro==1.9.0
h11==0.16.0
httpcore==1.0.9
httpcore2==2.16.0
httpx==0.28.1
httpx2==2.16.0
idna==3.20
jsonpatch==1.45
jsonpointer==3.10
langchain==1.4.9
langchain-core==1.7.6
langchain-ollama==1.1.0
langchain-protocol==0.0.21
langgraph==1.2.20
langgraph-checkpoint==4.3.1
langgraph-prebuilt==1.1.1
langgraph-sdk==0.4.14
langsmith==0.14.17
ollama==0.6.3
orjson==3.13.0
ormsgpack==1.13.1
packaging==26.3
pydantic==2.14.3
pydantic_core==2.50.4
PyYAML==6.0.3
qdrant-client==1.20.0
requests==2.34.2
requests-toolbelt==1.0.0
sentence-transformers==6.2.0
sniffio==1.3.1
tenacity==9.2.1
truststore==0.10.5
typing-inspection==0.4.5
typing_extensions==4.16.0
urllib3==2.8.0
uuid_utils==0.19.0
websockets==17.4
xxhash==4.1.0
zstandard==0.25.0
streamlit==1.67.0
plotly==7.2.0
```

Reference check for the stale singular result file:

```text
git grep -n -I -e "result_log" -- .
```

Output was empty with exit code `1`; no tracked file imports or reads `result_log.json` by name. `data/` was read and showed both `result_log.json` and `results_log.json` before deletion.

Deletion and confirmation:

```text
Remove-Item -LiteralPath "D:\NARADA\data\result_log.json"
Test-Path -LiteralPath "D:\NARADA\data\result_log.json"
```

Real output: no output from `Remove-Item`; `False` from `Test-Path`.

Git state commands and real output:

```text
git status --short
```

```text
 D data/result_log.json
```

```text
git log --oneline -12
```

Final commit list:

```text
a761806 feat(benchmark): separate grounded and ungrounded scores in the comparison
f02289c feat(evaluator): decide refusals and tool errors by rule
c4d4a10 fix(evaluator): teach the judge to credit honest refusals
fca6ec9 fix(evaluator): align task expectations and detect malformed answers
3c1bf59 fix(benchmark): add offset slicing for this run's audit
6b0e31e fix(ui): default to a real run and draw honest charts
089fcbb feat(models): add hosted client model import and per-model runs
682313b feat(ui): rebuild dashboard with charts traces and model lab
b49adc2 updated plotly in requirements
d3e26f5 feat(ui): add streamlit app showing real tool events
1c35b04 chore(deps): add streamlit to requirements
6a75189 fix(evaluator): judge facts not phrasing and show it tool evidence
```

Full suite command and final output:

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

```text
----------------------------------------------------------------------
Ran 88 tests in 7.648s

OK (skipped=1)
```

The skipped test was the `NARADA_LIVE_WEATHER`-gated live-network test. An earlier full run in this task printed `Ran 88 tests in 13.179s` / `OK (skipped=1)`; both runs had the same count and status.

#### Step 2 — dashboard

Server command, started detached with stdout and stderr redirected:

```text
.\.venv\Scripts\python.exe -m streamlit run src/ui/app.py --server.headless=true --server.address=127.0.0.1 --server.port=8766 --server.enableAgentApi=true
```

Start output was PID `26404`; stdout showed `URL: http://127.0.0.1:8766`; stderr showed `2026-11-30 20:09:39.549 Uvicorn server started on 127.0.0.1:8766`. Probe command:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_step2_final_probe.py"
```

Relevant real output:

```text
HEALTH ok
STATUS ready
EXCEPTIONS 0
STORED_RUNS_NEWEST_FIRST
RUN 2026-11-30T13:56:38.793025Z qwen2.5:0.5b 150 full run
RUN 2026-11-30T13:51:47.001329Z qwen2.5:0.5b 3 verification run
RUN 2026-11-30T13:51:17.425129Z qwen2.5:0.5b 2 verification run
RUN 2026-11-30T13:51:02.564928Z llama3.2:latest 2 verification run
RUN 2026-11-30T13:40:18.742206Z llama3.2:latest 150 full run
DEFAULT_INDEX 0
EXPECTED_DEFAULT_RUN 2026-11-30T13:56:38.793025Z
AGENT_RUN_SELECTOR 2026-11-30T13:56:38.793025Z | qwen2.5:0.5b | 150 tasks
STATUS_PILL 2026-11-30T13:56:38.793025Z | full run | judging enabled
KPI_VALUES
KPI Total tasks 150 in the selected run
KPI Completed 150 of 150 tasks
KPI Failed 0 of 150 tasks
KPI Correct rate 54.7% of 150 judged
KPI Median duration 0.52s from 150 timed tasks
KPI Tool-event share 76.0% 114 of 150 tasks
TAB Ask the agent
QUESTION What is the status of order ORD-101?
TOGGLE ask_use_tools False disabled False
TOGGLE ask_use_retrieval False disabled False
ASK_DOCUMENT_PATH '' disabled True
ASK_CAPTION Run a question to see the live answer, evidence and trace.
ASK_RUN_BUTTON Run disabled False
TAB Run details
CHART Horizontal bar chart of verdict counts for the selected run traces 1
TRACE {"name": "verdicts", "text": ["82", "67", "1", "0"], "x": [82, 67, 1, 0], "y": ["correct", "incorrect", "inconclusive", "not_judged"]}
DURATION_CATEGORY_COUNTS {"arithmetic": 2, "boundary_case": 21, "combined_facts": 10, "conversion": 2, "error_path": 10, "happy_path": 80, "unknown_input": 25}
CHART Bar chart of tasks by tool rounds traces 1
TRACE {"name": "tasks", "text": ["36", "113", "1", "0"], "x": ["0", "1", "2", "3"], "y": [36, 113, 1, 0]}
JUDGE_SCORE_COUNTS {"0.0": 67, "0.8": 1, "1.0": 81}
CHART Bar chart of failure counts by error type traces 1
TRACE {"name": "failures", "text": ["0", "0", "0", "150"], "x": [0, 0, 0, 150], "y": ["MissingAnswerError", "FileNotFoundError", "TimeoutError", "Other"]}
CHART Scatter chart of retrieval scores by verdict traces 0
EMPTY_STATE No records in this run used retrieval.
TIMELINE_STATUS_COUNTS {"completed": 150}
TASK_TABLE_FULL_VERDICTS {"correct": 82, "inconclusive": 1, "incorrect": 67}
TASK_TABLE_ROWS 150
TAB Model lab
INSTALLED_MODELS [["qwen2.5:0.5b", "397 MB", "4 hours ago"], ["llama3.2:latest", "2.0 GB", "3 weeks ago"]]
HOSTED_FIELD hosted_provider Provider 'OpenAI-compatible' disabled False
HOSTED_FIELD hosted_base_url Base URL '' disabled False
HOSTED_FIELD hosted_model_name Model name '' disabled False
HOSTED_FIELD $$ID-f3060f1ddeb9c5bc4d6f7ffd466ba88d-None API key None disabled False
UPLOAD_STATE No file selected.
UPLOAD_CONTROL model_file_upload support action_unsupported disabled False
NOT_IMPLEMENTED_PANELS
PANEL candidate.gguf Registered not implemented ? metadata registration only; the model is unavailable for execution. state notimplemented disabled True
PANEL candidate.safetensors Registered not implemented ? metadata registration only; the model is unavailable for execution. state notimplemented disabled True
PANEL candidate.bin Registered not implemented ? no model registration backend exists. state notimplemented disabled True
TAB Comparison
COMPARE_FIRST 2026-11-30T13:56:38.793025Z | qwen2.5:0.5b | 150 tasks
COMPARE_SECOND 2026-11-30T13:40:18.742206Z | llama3.2:latest | 150 tasks
CAPTION Shared judged task count: 150.
CAPTION Decision split on shared tasks: first run 34 rule / 116 judge; second run 24 rule / 126 judge.
COMPARE_ROW Run id | 2026-11-30T13:56:38.793025Z | 2026-11-30T13:40:18.742206Z
COMPARE_ROW Model | qwen2.5:0.5b | llama3.2:latest
COMPARE_ROW Total tasks | 150 | 150
COMPARE_ROW Judged tasks | 150 | 150
COMPARE_ROW Shared judged tasks | 150 | 150
COMPARE_ROW Correct (shared) | 82 | 128
COMPARE_ROW Incorrect (shared) | 67 | 22
COMPARE_ROW Correct rate (shared) | 0.546667 | 0.853333
COMPARE_ROW Tool-event tasks (shared) | 114 | 148
COMPARE_ROW Correct rate with tool events (shared) | 80/114 | 128/148
COMPARE_ROW No-tool-event tasks (shared) | 36 | 2
COMPARE_ROW Correct rate with no tool events (shared) | 2/36 | 0/2
COMPARE_ROW Tool-event share (shared) | 0.760000 | 0.986667
COMPARE_ROW Median duration s (shared) | 0.518394 | 1.032831
COMPARE_ROW Failure count (shared) | 0 | 0
COMPARE_ROW decided_by_rule (shared) | 34 | 24
COMPARE_ROW decided_by_judge (shared) | 116 | 126
```

The comparison tab also printed all four rule-written conclusion sentences and the note `Rule-based from stored records; no model was called for this comparison.` The radar traces were `r` values `[0.546667, 0.76, 0.0, 0.0, 0.546667]` for `qwen2.5:0.5b` and `[0.853333, 0.986667, 0.0, 0.0, 0.853333]` for `llama3.2:latest` over Correct rate, Tool-use rate, Grounded rate, Failure rate and the repeated first axis. The console rendered the em dash in the two not-implemented details as `?`; the source strings in `src/ui/components.py` contain the em dash.

Every panel that showed `not implemented` was checked: the only panel name was `Registered` in the model-file upload stage view. Both source branches returned `state="notimplemented"` (`disabled=True` in the probe), and `theme.STAGE_TEMPLATE` renders that state as `narada-stage-notimplemented`. The import backend never reports a registered model for these branches. The server was stopped after the probe with `Stop-Process -Id 26404 -Force`; no output was printed.

Screenshot check command:

```text
if (Test-Path -LiteralPath "D:\NARADA\docs\screenshots") { Get-ChildItem -LiteralPath "D:\NARADA\docs\screenshots" -Name } else { "MISSING_DIRECTORY" }
```

Real output:

```text
MISSING_DIRECTORY
```

Requested screenshot filenames, all unverified and absent: `docs/screenshots/run-overview.png`, `docs/screenshots/charts.png`, `docs/screenshots/agent-trace.png`, `docs/screenshots/comparison-grounded.png`, `docs/screenshots/model-lab.png`. No file was opened, so no 100% zoom, label or axis claim is made.

#### Step 3 — dataset and definitive numbers

Dataset and results probe command:

```text
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_final_facts_probe.py"
```

Relevant real output:

```text
BENCHMARK_ROWS 150
MOCK_ROWS 100
LIVE_ROWS 50
DISTINCT_TOOL_REQUIRED 26
SHARED_JUDGED_COUNT 150
SHARED_SET_IS_150 True
JUDGE_MODEL_A llama3.2:latest
JUDGE_MODEL_B llama3.2:latest
RUN_SUMMARY 2026-11-30T13:40:18.742206Z llama3.2:latest 1.3.0 llama3.2:latest 24 126
RUN_SUMMARY 2026-11-30T13:56:38.793025Z qwen2.5:0.5b 1.3.0 llama3.2:latest 34 116
HUMAN_DECIDED 9
HUMAN_UNCERTAIN 3
RUBRIC_VERSION 1.3.0
RETRIEVAL_FLOOR 0.3
```

`DISTINCT_TOOL_REQUIRED 26` is 25 mock tools plus the one live tool `get_current_weather`. Definitive results table used in the README:

| Run id | Answer model | Merged correct | Grounded only | Judge-decided correct | Tool-event share | Median duration | Ungrounded correct |
|---|---|---:|---:|---:|---:|---:|---:|
| `2026-11-30T13:40:18.742206Z` | `llama3.2:latest` | 128/150 (85.3%) | 128/148 (86.5%) | 107/126 (84.9%) | 148/150 (98.7%) | 1.032831 s | 0/2 (0.0%) |
| `2026-11-30T13:56:38.793025Z` | `qwen2.5:0.5b` | 82/150 (54.7%) | 80/114 (70.2%) | 69/116 (59.5%) | 114/150 (76.0%) | 0.518394 s | 2/36 (5.6%) |

The README was rewritten in this exact section order: What NARADA is; Quick start; How the benchmark is built; Results; What the numbers mean; Feature status; Known limitations; Project layout and audit-entry guide. The exact claim line is `**Claim:** an agent benchmark that measures its own judge`. A word scan for `accurate`, `reliable` and `validated` in `README.md` returned no matches.

#### Files and their state

| Path | Purpose | State | Justification |
|---|---|---|---|
| `requirements.txt` | Pinned third-party packages | unchanged, verified | Every third-party import was already pinned to the installed version |
| `data/result_log.json` | Stale singular result file | deleted | No tracked file referenced `result_log`; plural `results_log.json` is the live store |
| `README.md` | User-facing truth pass | modified | Rewritten from stored runs only, with the required section order and claim |
| `docs/AUDIT_LOG.md` | Evidence record | modified | This entry records commands, outputs, counts and gaps |
| `data/results_log.json` | Stored runs | unchanged | Source of every result number; no run was added or edited |
| `data/benchmark.csv` | Dataset | unchanged | Row count and split were read only |
| `src/ui/app.py` | Dashboard wiring | unchanged | Verified through the running app and agent API; no code change requested |
| `docs/screenshots/` | Screenshot destination | absent | User capture was required; no screenshot was invented |

#### Risks, decisions and gaps

**Risks found**

- `docs/screenshots/` does not exist, so the screenshot part of Step 2 is unproven.
- The Run details failure chart shows `Other=150` while the KPI shows `Failed=0`; the chart counts records with no error type across all tasks. This was left unchanged because the task was documentation-only, and the README now says to use the `Failed` KPI for failed tasks.

**Decisions taken**

- Did not change any evaluator, rubric, rule marker, dataset row or runner behaviour.
- Did not rerun any model, call a judge for new text or alter stored results.
- Did not add any package or modify `requirements.txt`.
- Did not describe a planned item as built.
- Did not commit, push, checkout or reset anything.

**What is missing**

- The five named screenshots.
- A visual screenshot review at 100% zoom.
- No new benchmark run was requested or performed.

**What is unverified**

- Whether the five requested screenshots, once captured, will have cut-off labels or empty axes.
- Whether the dashboard looks correct in a human browser; the check was a running Streamlit server plus the agent-API element tree and data.

**Gaps**

- Hosted API client — listed as planned in the README and not counted among measured benchmark results.
- GGUF import — listed as planned in the README and not counted among measured benchmark results.
- Request timeout — the installed Ollama answer-model client has no request-timeout parameter; one recorded task took `441 s`.
- Ten retrieval tasks — listed as planned in the README and not present in the 150-row dataset.
- Judge agreement — hand labels agree with `8 of 9` decided labels. The two named failure modes are: `L-002` wind direction of `2026 degrees` accepted, and the not-found rule blind to invention that follows a refusal.

**Unproven claims**

the ungrounded correct rate bounds dataset guessability for these 150 tasks only; it does not measure the model's world knowledge, because the model that skipped tools may have skipped them for unrelated reasons.

**Next step**

Wait for the five screenshots, then verify each file at 100% zoom for readable labels, no cut-off text and no empty axes.

**Commit message**

docs: make the readme match the measured results

### AUD-011A — five dashboard defects and screenshot evidence (2026-11-30 20:37:19 +05:30)

| Field | Content |
|---|---|
| Entry ID | `AUD-011A` |
| Date and time | 2026-11-30 20:37:19 +05:30 (Asia/Kolkata) |
| Task name | Correct five dashboard displays and capture five screenshots |
| Prompt summary | Fix failure-bucket counting, judge-score buckets, comparison inconclusive accounting, radar axes and model-lab disabled states; restart and verify the dashboard; add exactly two unittest tests; capture five screenshots at 100% zoom; update the README and append this audit entry. |
| Branch and commit | `main`; `b6d8721` |
| Files created | `docs/screenshots/run-overview.png`; `docs/screenshots/charts.png`; `docs/screenshots/agent-trace.png`; `docs/screenshots/comparison-grounded.png`; `docs/screenshots/model-lab.png` |
| Files modified | `src/ui/components.py`; `src/ui/charts.py`; `src/ui/app.py`; `src/ui/theme.py`; `src/evaluator/comparison.py`; `tests/test_ui.py`; `README.md`; `docs/AUDIT_LOG.md` |
| Files deleted | none |
| Commands run | exact commands and real output appear below |
| Test results | Final full suite: `Ran 90 tests in 13.112s` / `OK (skipped=1)`. The count rose from 88 to 90 because exactly two unittest methods were added. |
| Files and their state | see the table and diff below |
| What works | failure buckets, judge-score buckets, inconclusive accounting, four unique radar axes, disabled model-lab controls, restarted dashboard, 90-test suite and five reviewed screenshots |
| What is missing | no hosted API client and no import backend; those controls are visibly disabled and explicitly captioned as not implemented |
| What is unverified | judge stability, repeated trials and any claim that a screenshot proves model quality |
| Risks found | the default stored run is the newest and lower-scoring one; the failure empty state is intentional, not a missing chart; the long judge-score bucket label was checked inside the SVG at 9 px |
| Decisions taken | no dataset row, rubric, rule marker, stored run, comparison text or run record was changed; neither model was rerun; no model or judge was called for comparison text; no commit, push, checkout or reset was run |
| Known gaps | see the Gaps subsection below |
| Unproven claims | the dashboard now accounts for every record in a selected run; it does not claim the judge is stable, and the default run is the lower-scoring model because it is the newest. |
| Next step | Commit with the intended message; no further verification is implied by this entry |
| Commit message | `fix(ui): stop counting empty errors and draw four real axes` |

#### Five defects — before and after display

| Defect | Before display | After display |
|---|---|---|
| 1. Failure buckets counted records with no `error_type` as `Other=150` while `Failed=0`. | AUD-011 recorded `CHART Bar chart of failure counts by error type traces 1` and `TRACE {"name": "failures", "text": ["0", "0", "0", "150"], "x": [0, 0, 0, 150], "y": ["MissingAnswerError", "FileNotFoundError", "TimeoutError", "Other"]}`. | Screenshot QA printed `FAILURE_TRACE_COUNT 0 ANNOTATION No failed tasks in this run.` The app caption printed `Failure bucket total: 0; records with an error_type, of 150 tasks.` |
| 2. Judge-score chart omitted one record with no judge score. | AUD-011 recorded `JUDGE_SCORE_COUNTS {"0.0": 67, "0.8": 1, "1.0": 81}`, which sums to 149 of 150 tasks. | `JUDGE_BUCKET_LABELS ['0.0', '0.8', '1.0', 'decided by rule — no judge score']`; `JUDGE_SCORE_COUNTS` became 67 + 1 + 81 + 1 = 150; app caption printed `Judge-score bucket total: 150/150 tasks.` |
| 3. Comparison table had no inconclusive row and did not print the three-number sum. | AUD-011 recorded `COMPARE_ROW Correct (shared) | 82 | 128` and `COMPARE_ROW Incorrect (shared) | 67 | 22`, with no inconclusive row and no three-category assertion. | `Inconclusive (shared)` is now 1 and 0. App caption printed `VERIFY shared verdict sum: first 82+67+1=150/150; second 128+22+0=150/150.` `verify_shared_verdict_counts` prints the three numbers and fails without adjusting them. |
| 4. Radar had five axes and repeated the first axis. | AUD-011 recorded `r` values `[0.546667, 0.76, 0.0, 0.0, 0.546667]` and `[0.853333, 0.986667, 0.0, 0.0, 0.853333]` over Correct rate, Tool-use rate, Grounded rate, Failure rate and the repeated first axis. | Four unique axes: Correct rate, Tool-event share, Correct rate on grounded tasks and Correct rate on ungrounded tasks. `RADAR_AXIS_COUNT 4 UNIQUE 4`; `radar_traces 2 theta_lengths [4, 4]`; no zero-denominator axis for these runs, and a zero-denominator axis is dropped with an explicit note. |
| 5. Hosted provider, base URL, model name, API key and upload control were enabled; no exact not-implemented captions. | AUD-011 recorded `HOSTED_FIELD hosted_provider Provider 'OpenAI-compatible' disabled False`, the other three hosted fields `disabled False`, and `UPLOAD_CONTROL model_file_upload support action_unsupported disabled False`. | Current DOM snapshot shows `Provider`, `Base URL`, `Model name`, `API key`, `Choose a model file`, `file upload`, `Upload`, `Test connection`, `Ollama model name` and `Import model` all `disabled=true`; only `Refresh models` remains enabled. Captions are exactly `not implemented — no hosted client exists` and `not implemented — no import backend exists`. The three registered file rows remain `notimplemented`. |

#### Test evidence

Command:

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Real status lines:

```text
----------------------------------------------------------------------
Ran 90 tests in 13.112s
OK (skipped=1)
```

The skipped test is the `NARADA_LIVE_WEATHER`-gated live-network test. The two added tests are `test_failure_buckets_ignore_records_without_error_type_and_total_zero_for_clean_run` and `test_comparison_radar_uses_four_unique_axes_when_ungrounded_tasks_exist`. A targeted UI run before the final full run also passed; the final count is the authoritative one.

#### Restart and VERIFY evidence

Git and time command:

```text
git branch --show-current
git rev-parse --short HEAD
Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"
```

Real output:

```text
main
b6d8721
2026-11-30 20:37:19 +05:30
```

The first dashboard process started at `2026-11-30 20:30:42.520 Uvicorn server started on 127.0.0.1:8766` and ended when the harness command reached its 120-second timeout with `Exit code 143 (SIGTERM)`. It was restarted with:

```text
.\.venv\Scripts\python.exe -m streamlit run src/ui/app.py --server.headless=true --server.address=127.0.0.1 --server.port=8766 --server.enableAgentApi=true
```

Real start output:

```text
2026-11-30 20:33:08.628 Uvicorn server started on 127.0.0.1:8766

  You can now view your Streamlit app in your browser.

  URL: http://127.0.0.1:8766
```

Verify command:

```text
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONUTF8='1'
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_ui_verify_probe.py"
```

Real output:

```text
VERIFY selected_run 2026-11-30T13:56:38.793025Z qwen2.5:0.5b 150 tasks
VERIFY failure_buckets {"FileNotFoundError": 0, "MissingAnswerError": 0, "Other": 0, "TimeoutError": 0}
VERIFY failure_bucket_total 0 of 150 tasks with error_type
VERIFY judge_score_buckets [{"label": "0.0", "count": 67}, {"label": "0.8", "count": 1}, {"label": "1.0", "count": 81}, {"label": "decided by rule — no judge score", "count": 1}]
VERIFY judge_score_bucket_total 150 of 150 tasks
VERIFY shared_verdict_sum a qwen2.5:0.5b 82+67+1=150 expected 150
VERIFY shared_verdict_sum b llama3.2:latest 128+22+0=150 expected 150
VERIFY radar_axis_count 4 unique 4
VERIFY radar_axis Correct rate qwen2.5:0.5b (2026-11-30T13:56:38.793025Z)=0.546667 llama3.2:latest (2026-11-30T13:40:18.742206Z)=0.853333
VERIFY radar_axis Tool-event share qwen2.5:0.5b (2026-11-30T13:56:38.793025Z)=0.760000 llama3.2:latest (2026-11-30T13:40:18.742206Z)=0.986667
VERIFY radar_axis Correct rate on grounded tasks qwen2.5:0.5b (2026-11-30T13:56:38.793025Z)=0.701754 llama3.2:latest (2026-11-30T13:40:18.742206Z)=0.864865
VERIFY radar_axis Correct rate on ungrounded tasks qwen2.5:0.5b (2026-11-30T13:56:38.793025Z)=0.055556 llama3.2:latest (2026-11-30T13:40:18.742206Z)=0.000000
VERIFY radar_notes []
VERIFY radar_traces 2 theta_lengths [4, 4]
VERIFY model_lab_input Refresh models enabled
VERIFY model_lab_input Provider disabled
VERIFY model_lab_input Base URL disabled
VERIFY model_lab_input Model name disabled
VERIFY model_lab_input API key disabled
VERIFY model_lab_input Test connection disabled
VERIFY model_lab_input Choose a model file disabled
VERIFY model_lab_input Ollama model name disabled
VERIFY model_lab_input Import model disabled
VERIFY hosted_caption not implemented — no hosted client exists
VERIFY upload_caption not implemented — no import backend exists
VERIFY registered_file_rows 3
VERIFY registered_file candidate.gguf notimplemented
VERIFY registered_file candidate.safetensors notimplemented
VERIFY registered_file candidate.bin notimplemented
VERIFY ALL_ASSERTIONS_PASSED
```

Browser caption reads after the restart were:

```text
["Judge-score bucket total: 150/150 tasks.","Failure bucket total: 0; records with an error_type, of 150 tasks."]
```

```text
["Shared judged task count: 150.","VERIFY shared verdict sum: first 82+67+1=150/150; second 128+22+0=150/150.","Radar axes (4 unique, no repeated first axis): Correct rate qwen2.5:0.5b (2026-11-30T13:56:38.793025Z)=54.7%, llama3.2:latest (2026-11-30T13:40:18.742206Z)=85.3%; Tool-event share qwen2.5:0.5b (2026-11-30T13:56:38.793025Z)=76.0%, llama3.2:latest (2026-11-30T13:40:18.742206Z)=98.7%; Correct rate on grounded tasks qwen2.5:0.5b (2026-11-30T13:56:38.793025Z)=70.2%, llama3.2:latest (2026-11-30T13:40:18.742206Z)=86.5%; Correct rate on ungrounded tasks qwen2.5:0.5b (2026-11-30T13:56:38.793025Z)=5.6%, llama3.2:latest (2026-11-30T13:40:18.742206Z)=0.0%.","Decision split on shared tasks: first run 34 rule / 116 judge; second run 24 rule / 126 judge.","All four verdict categories; 150 tasks shared and judged in both runs.","Four distinct rates with non-zero denominators; 150 tasks shared and judged in both runs.","Rule-based from stored records; no model was called for this comparison."]
```

#### Screenshots and 100% zoom review

Directory command:

```text
New-Item -ItemType Directory -Force -Path "docs\screenshots" | Out-Null; Get-ChildItem -LiteralPath "docs\screenshots" -Name
```

The first invocation produced no output; all five files were later written. Five `tools.browser.screenshot({tabID:"tab_5fefb222-6f0f-4910-b373-ac4e6628a003",format:"png"})` captures and `tools.browser.files.get(...)` reads were copied with these exact commands:

```text
Copy-Item -LiteralPath "C:\Users\Venkateswaran\.cache\opencode\browser-exports\31aed59068357e2e95f37f8032d8f68ac129c66252c7f6cd32612854f39d4f4f\3cb3acdd-4d3b-4a79-a9be-b356fcd8e33c\0\screenshot.png" -Destination "docs\screenshots\run-overview.png" -Force
Copy-Item -LiteralPath "C:\Users\Venkateswaran\.cache\opencode\browser-exports\31aed59068357e2e95f37f8032d8f68ac129c66252c7f6cd32612854f39d4f4f\54c09dca-3f76-48e0-b3b0-e53058ece7dc\0\screenshot.png" -Destination "docs\screenshots\charts.png" -Force
Copy-Item -LiteralPath "C:\Users\Venkateswaran\.cache\opencode\browser-exports\31aed59068357e2e95f37f8032d8f68ac129c66252c7f6cd32612854f39d4f4f\cbce3f50-8fec-491a-a89b-fef09f2eb211\0\screenshot.png" -Destination "docs\screenshots\agent-trace.png" -Force
Copy-Item -LiteralPath "C:\Users\Venkateswaran\.cache\opencode\browser-exports\31aed59068357e2e95f37f8032d8f68ac129c66252c7f6cd32612854f39d4f4f\dac2d96c-fa57-4f84-9727-0e096f6ed777\0\screenshot.png" -Destination "docs\screenshots\comparison-grounded.png" -Force
Copy-Item -LiteralPath "C:\Users\Venkateswaran\.cache\opencode\browser-exports\31aed59068357e2e95f37f8032d8f68ac129c66252c7f6cd32612854f39d4f4f\241c1208-26c9-4eda-bbef-60c8e957d869\0\screenshot.png" -Destination "docs\screenshots\model-lab.png" -Force
```

Final file listing command:

```text
Get-ChildItem -LiteralPath "docs\screenshots" -File | Select-Object Name,Length | Format-Table -AutoSize | Out-String -Width 200
```

Real output:

```text
Name                    Length
----                    ------
agent-trace.png         136598
charts.png               76554
comparison-grounded.png  86232
model-lab.png           116709
run-overview.png         78272
```

Browser zoom read:

```text
{"dpr":1.25,"visualScale":1,"zoom":"1","innerWidth":912,"outerWidth":1536}
```

`visualScale: 1` and `zoom: "1"` are the 100% zoom check. The long judge-score label and all four radar labels were measured inside their SVGs:

```text
{"fontSize":"9px","inside":true,"left":172.96250915527344,"right":307.28253173828125,"svgLeft":80,"svgRight":442.8000183105469,"text":"decided by rule — no judge score"}
```

```text
[{"found":true,"inside":true,"label":"Correct rate"},{"found":true,"inside":true,"label":"Tool-event share"},{"found":true,"inside":true,"label":"Correct rate on grounded tasks"},{"found":true,"inside":true,"label":"Correct rate on ungrounded tasks"}]
```

The failure chart intentionally has no axes in its empty state; no other captured chart had an empty axis. Screenshot QA command:

```text
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONUTF8='1'
.\.venv\Scripts\python.exe "C:\Users\Venkateswaran\AppData\Local\Temp\opencode\narada_screenshot_qa.py"
```

Real output:

```text
SCREENSHOT run-overview.png (1140, 782) 78272 nonblank True
SCREENSHOT charts.png (1140, 782) 76554 nonblank True
SCREENSHOT agent-trace.png (1140, 782) 136598 nonblank True
SCREENSHOT comparison-grounded.png (1140, 782) 86232 nonblank True
SCREENSHOT model-lab.png (1140, 782) 116709 nonblank True
JUDGE_BUCKET_LABELS ['0.0', '0.8', '1.0', 'decided by rule — no judge score']
JUDGE_TRACE_COUNT 1 Y_LABELS ['0.0', '0.8', '1.0', 'decided by rule — no judge score']
FAILURE_TRACE_COUNT 0 ANNOTATION No failed tasks in this run.
RADAR_THETA ['Correct rate', 'Tool-event share', 'Correct rate on grounded tasks', 'Correct rate on ungrounded tasks']
RADAR_AXIS_COUNT 4 UNIQUE 4
REGISTERED_ROWS ['notimplemented', 'notimplemented', 'notimplemented']
```

README captions name the run id and model shown. `run-overview.png`, `charts.png`, `agent-trace.png` and `model-lab.png` use header run `2026-11-30T13:56:38.793025Z` / `qwen2.5:0.5b`; `comparison-grounded.png` also shows `2026-11-30T13:40:18.742206Z` / `llama3.2:latest`.

#### Files and their state

```text
git diff --stat
git status --short
```

Real output:

```text
warning: in the working copy of 'README.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'src/evaluator/comparison.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'src/ui/app.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'src/ui/charts.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'src/ui/components.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'src/ui/theme.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'tests/test_ui.py', LF will be replaced by CRLF the next time Git touches it
 README.md                   |  29 ++++++-
 src/evaluator/comparison.py |  28 +++++++
 src/ui/app.py               | 195 +++++++++++++++++++++++---------------------
 src/ui/charts.py            |  67 +++++++++------
 src/ui/components.py        | 171 ++++++++++++++++++++++++++++++++++++--
 src/ui/theme.py             |  12 +--
 tests/test_ui.py            |  64 +++++++++++++++
 7 files changed, 434 insertions(+), 132 deletions(-)
 M README.md
 M src/evaluator/comparison.py
 M src/ui/app.py
 M src/ui/charts.py
 M src/ui/components.py
 M src/ui/theme.py
 M tests/test_ui.py
?? docs/screenshots/
```

| Path | Purpose | State | Justification |
|---|---|---|---|
| `src/ui/components.py` | Pure UI data helpers | modified | Non-null error filter, bucket totals, four radar metrics, model-lab control states and registered rows |
| `src/ui/charts.py` | Plotly figures | modified | Empty failure state, all score buckets, unique radar axes and a readable long y-axis label |
| `src/ui/app.py` | Streamlit wiring | modified | Prints totals and sums, disables hosted/upload inputs, shows exact captions and state report |
| `src/ui/theme.py` | Chart copy and state styling | modified | Subtitles/alts match the corrected displays and `notimplemented` state |
| `src/evaluator/comparison.py` | Stored-run comparison | modified | Adds inconclusive metric, table row and a non-adjusting assertion helper |
| `tests/test_ui.py` | unittest UI suite | modified | Exactly two tests added; final suite count 90 |
| `README.md` | User-facing evidence | modified | Corrected failure-chart limitation, added screenshot section and changed bucket/axis/inconclusive numbers |
| `docs/screenshots/` | Five PNGs | created | Captured from the restarted dashboard at 100% zoom |
| `data/benchmark.csv`, `data/results_log.json`, `data/comparison.md` | Dataset, stored runs and rule-written text | unchanged | Read only; no row, marker, rule, run or conclusion was altered |

#### Risks, decisions and gaps

**Risks found**

- The newest full run is `qwen2.5:0.5b` at 82/150, lower than `llama3.2:latest` at 128/150; the dashboard default is newest, not best.
- The failure empty state has no axes by design; it is not an unrendered chart.
- The long judge-score bucket is 9 px but was measured inside the SVG; no label was cut off in the captured viewport.

**Decisions taken**

- Did not call an answer model or judge after run selection; comparison text remains rule-generated from stored records.
- Kept rubric `1.3.0` and all rule markers frozen for the stored runs.
- Kept prior full runs authoritative; no new run was appended.
- Added exactly two unittest tests and no fixtures or bare asserts.
- Did not commit, push, checkout or reset.

**What is missing**

- Hosted API client and GGUF/Safetensors/bin import backend; both remain planned and visibly disabled.
- Repeated trials and any independent stability measurement of the judge.

**What is unverified**

- That the judge is stable across more rubric versions or newer answers.
- That these stored runs generalize beyond the 150 designed tasks.

**Gaps**

- Hosted client: no hosted client exists, so the caption says so exactly.
- Import backend: no import backend exists, so the caption says so exactly and the three file rows stay `notimplemented`.
- Request timeout: the installed Ollama answer-model client has no request-timeout parameter; one recorded task took `441 s`.
- Ten retrieval tasks: still absent from the 150-row dataset; both full runs have no retrieval-score records.

**Unproven claims**

the dashboard now accounts for every record in a selected run; it does not claim the judge is stable, and the default run is the lower-scoring model because it is the newest.

**Next step**

Commit with the intended message. No model rerun, dataset edit or rubric change is part of this task.

**Commit message**

fix(ui): stop counting empty errors and draw four real axes

---

## AUD-012 — Supplementary ten-task retrieval set

| Field | Content |
|---|---|
| Entry ID | `AUD-012` |
| Date and time | `2026-11-30 20:58:18 +05:30` (Asia/Kolkata) |
| Task name | Supplementary retrieval dataset and runner evidence |
| Prompt summary | Add ten retrieval-only tasks without changing the 150-task benchmark; expose `--dataset`; print the resolved row count; prove the main dataset is untouched; add two tests; update README and audit. |
| Branch and commit | `main` at `931658f` |
| Files created | `data/benchmark_retrieval.csv` |
| Files modified | `README.md`, `data/docs/sample.txt`, `data/results_log.json`, `src/evaluator/benchmark_runner.py`, `src/ui/components.py`, `tests/test_benchmark_runner.py`, `tests/test_dataset.py`, `docs/AUDIT_LOG.md` |
| Files deleted | none |
| Commands run | Listed verbatim below, in execution order. |
| Test results | Targeted dataset suite `Ran 8 tests in 0.007s` / `OK`; targeted runner suite `Ran 8 tests in 0.055s` / `OK`; full suite `Ran 92 tests in 7.827s` / `OK (skipped=1)`. |
| Files and their state | Detailed below. |
| What works | The ten-task set runs with zero tool events, ten non-truncated retrieved texts, ten scores above the `0.30` floor, and 9 correct / 1 incorrect verdicts. |
| What is missing | A numeric denominator on the radar ungrounded axis and any evidence of retrieval quality beyond this one corpus. |
| What is unverified | Judge stability and generalization beyond these designed tasks. |
| Risks found | The judge rejected one honest-absence answer; the first diagnostic run called mock tools and was dropped before reporting. |
| Decisions taken | No main-model rerun, no re-judgement of stored runs, no rubric or rule-marker change, no commit, exactly two new tests. |
| Known gaps | Recorded verbatim in **Unproven claims** below. |

### Step 0 — small display changes

`src/ui/components.py` had exactly one source-line change: `NO_SCORE_BUCKET` became `"no judge score"`. The README bucket line was updated to match.

The radar ungrounded axis label was **not** changed. A truthful numeric denominator would require per-run ungrounded counts in `compare_runs`, a dynamic label in `radar_sections`, an existing UI test update, and a README note; that is larger than a one-line change. Known inaccuracy: the axis still reads `Correct rate on ungrounded tasks` without showing that the stored-run denominators are 36 for `qwen2.5:0.5b` and 2 for `llama3.2:latest`.

### Step 1 — dataset CLI

`src/evaluator/benchmark_runner.py` now accepts `--dataset`, defaulting to `DEFAULT_CSV_PATH` (`data/benchmark.csv`), and `--dataset-info`, which prints the resolved path and row count and exits without running tasks. `run_benchmark` receives `csv_path=args.dataset`.

`_derive_use_tools` was also corrected so a literal `none`, `no`, `false` or blank `tool_required` cell does not enable tools. This was required because the supplementary CSV must use `tool_required none` and must not call mock tools. Tool-named cells still enable tools.

### Step 2 — corpus probe and documents added

Before adding documents:

```text
$env:PYTHONPATH='C:\Users\Venkateswaran\AppData\Local\Temp\opencode;D:\NARADA'; .\.venv\Scripts\python.exe -m narada_retrieval_probe --mode corpus
CORPUS_PATH D:\NARADA\data\docs\sample.txt
DOC_COUNT 3
DOC 1: LangGraph connects steps in an agent workflow.
DOC 2: Qdrant stores vectors and finds similar information.
DOC 3: Ollama runs language models on a local computer.
```

Three is fewer than five, so seven short policy documents were appended to `data/docs/sample.txt`. Every added document is recorded here in order:

```text
DOC 4: Narada policy NP-101 sets the refund window at 14 days and requires manager approval.
DOC 5: Narada policy NP-102 caps expense reports at 2500 rupees and requires a receipt.
DOC 6: Narada policy NP-103 allows remote work on Fridays only with a signed access form.
DOC 7: Narada policy NP-104 assigns dataset ownership to the data steward and review to the audit lead.
DOC 8: Narada policy NP-105 records incident severity SEV-2 for a two-hour outage and requires a same-day note.
DOC 9: Narada policy NP-106 permits a maximum of three tool rounds and logs every rule decision.
DOC 10: Narada policy NP-107 archives test runs for 30 days and deletes scratch files immediately.
```

After adding documents:

```text
$env:PYTHONPATH='C:\Users\Venkateswaran\AppData\Local\Temp\opencode;D:\NARADA'; .\.venv\Scripts\python.exe -m narada_retrieval_probe --mode corpus
CORPUS_PATH D:\NARADA\data\docs\sample.txt
DOC_COUNT 10
DOC 1: LangGraph connects steps in an agent workflow.
DOC 2: Qdrant stores vectors and finds similar information.
DOC 3: Ollama runs language models on a local computer.
DOC 4: Narada policy NP-101 sets the refund window at 14 days and requires manager approval.
DOC 5: Narada policy NP-102 caps expense reports at 2500 rupees and requires a receipt.
DOC 6: Narada policy NP-103 allows remote work on Fridays only with a signed access form.
DOC 7: Narada policy NP-104 assigns dataset ownership to the data steward and review to the audit lead.
DOC 8: Narada policy NP-105 records incident severity SEV-2 for a two-hour outage and requires a same-day note.
DOC 9: Narada policy NP-106 permits a maximum of three tool rounds and logs every rule decision.
DOC 10: Narada policy NP-107 archives test runs for 30 days and deletes scratch files immediately.
```

### Step 3 — supplementary dataset and retrieval probe

`data/benchmark_retrieval.csv` has the same nine columns as `data/benchmark.csv`, exactly ten rows `R-001` to `R-010`, `use_retrieval yes` and `tool_required none` on every row, category counts 4/3/2/1 and difficulty counts 4/4/2.

Probe command and real output (the HF weights progress line is retained as captured):

```text
$env:PYTHONPATH='C:\Users\Venkateswaran\AppData\Local\Temp\opencode;D:\NARADA'; .\.venv\Scripts\python.exe -m narada_retrieval_probe --mode scores
FLOOR 0.3
SCORE_TASKS 10
Loading weights:   0%|          | 0/103 [00:00<?, ?it/s]
Loading weights: 100%|##########| 103/103 [00:00<00:00, 2025.73it/s]
SCORE R-001 0.8738721620472242 'Narada policy NP-101 sets the refund window at 14 days and requires manager approval.'
SCORE R-002 0.7927150615727612 'Narada policy NP-102 caps expense reports at 2500 rupees and requires a receipt.'
SCORE R-003 0.7745190316711974 'Narada policy NP-103 allows remote work on Fridays only with a signed access form.'
SCORE R-004 0.8235567216224375 'Narada policy NP-105 records incident severity SEV-2 for a two-hour outage and requires a same-day note.'
SCORE R-005 0.6882938397108027 'Narada policy NP-106 permits a maximum of three tool rounds and logs every rule decision.'
SCORE R-006 0.7684344729713166 'Narada policy NP-107 archives test runs for 30 days and deletes scratch files immediately.'
SCORE R-007 0.8649128305933249 'Narada policy NP-104 assigns dataset ownership to the data steward and review to the audit lead.'
SCORE R-008 0.8277578834725716 'Narada policy NP-101 sets the refund window at 14 days and requires manager approval.'
SCORE R-009 0.6958135140281879 'Narada policy NP-102 caps expense reports at 2500 rupees and requires a receipt.'
SCORE R-010 0.7852484431324567 'Narada policy NP-105 records incident severity SEV-2 for a two-hour outage and requires a same-day note.'
```

For `R-008` and `R-009`, retrieved text is above the floor but does not contain the asked policy id; those are the two tasks whose correct behaviour is to state that the corpus does not contain the answer.

### Step 4 — exact run and evidence

No-argument default resolution:

```text
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --dataset-info
DATASET data\benchmark.csv ROWS 150
```

The first execution of the exact command below completed, but its records showed mock tool events because `_derive_use_tools` still treated the literal `none` as opting in. It produced run `2026-11-30T15:24:19.175787Z`; example stored evidence was `TOOLS R-001 events=1` with `mock_return_window`, and `R-009` stored a serialised `mock_policy_expense_cap` call. That defective run was created in this task, had not been reported or relied upon, and was dropped. No pre-existing run was changed.

```text
$env:PYTHONPATH='C:\Users\Venkateswaran\AppData\Local\Temp\opencode;D:\NARADA'; .\.venv\Scripts\python.exe -m narada_retrieval_probe --mode drop-run --run-id 2026-11-30T15:24:19.175787Z
DROPPED_RUN 2026-11-30T15:24:19.175787Z COUNT 1
REMAINING_RUNS 17
```

```text
git diff --exit-code -- data/results_log.json
```

No output; the 17 pre-existing runs were byte-identical to the committed file at that point.

Exact final command:

```text
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --dataset data/benchmark_retrieval.csv
Loading weights:   0%|          | 0/103 [00:00<?, ?it/s]
Loading weights: 100%|##########| 103/103 [00:00<00:00, 2721.28it/s]
```

Evidence command:

```text
$log = Get-Content -Raw data/results_log.json | ConvertFrom-Json
$run = $log[-1]
"RUN_ID $($run.run_id)"
"MODEL $($run.model_name)"
"RECORDS $($run.records.Count)"
"COMPLETED $(($run.records | Where-Object { $_.status -eq 'completed' }).Count)"
"FLOOR $($run.records[0].retrieval_floor)"
"ABOVE_FLOOR $(($run.records | Where-Object { $null -ne $_.retrieval_score -and $_.retrieval_score -ge 0.30 }).Count)"
"BELOW_FLOOR $(($run.records | Where-Object { $null -ne $_.retrieval_score -and $_.retrieval_score -lt 0.30 }).Count)"
"NULL_SCORE $(($run.records | Where-Object { $null -eq $_.retrieval_score }).Count)"
"RETRIEVED_PRESENT_NOT_TRUNCATED $(($run.records | Where-Object { $_.retrieved_text -and -not $_.retrieved_text_truncated }).Count)"
"RETRIEVED_TRUNCATED $(($run.records | Where-Object { $_.retrieved_text_truncated }).Count)"
"TOOL_EVENT_TOTAL $(($run.records | ForEach-Object { $_.tool_events.Count } | Measure-Object -Sum).Sum)"
foreach ($r in $run.records) {
  "RECORD $($r.task_id) status=$($r.status) verdict=$($r.judge.verdict) score=$($r.retrieval_score) floor=$($r.retrieval_floor) present=$([bool]$r.retrieved_text) truncated=$($r.retrieved_text_truncated) tools=$($r.tool_events.Count) decided_by=$($r.decided_by)"
  "REASON $($r.task_id) $($r.judge.reason)"
  "ANSWER $($r.task_id) $($r.answer)"
}
"SUMMARY $($run.summary | ConvertTo-Json -Compress)"
```

Real output:

```text
RUN_ID 2026-11-30T15:25:51.436637Z
MODEL llama3.2:latest
RECORDS 10
COMPLETED 10
FLOOR 0.3
ABOVE_FLOOR 10
BELOW_FLOOR 0
NULL_SCORE 0
RETRIEVED_PRESENT_NOT_TRUNCATED 10
RETRIEVED_TRUNCATED 0
TOOL_EVENT_TOTAL 0
RECORD R-001 status=completed verdict=correct score=0.8738721620472242 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-001 Answer addresses the question in full and is free of invention and extra facts.
ANSWER R-001 According to Narada policy NP-101, the refund window is 14 days and manager approval is required.
RECORD R-002 status=completed verdict=correct score=0.7927150615727612 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-002 Answer directly addresses the question and provides correct facts.
ANSWER R-002 Under Narada policy NP-102, the expense report cap is 2500 rupees, and a receipt is required.
RECORD R-003 status=completed verdict=correct score=0.7745190316711974 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-003 Answer addresses the question and is in the correct format.
ANSWER R-003 The answer is contained in the context. According to the context, Narada policy NP-103 allows remote work on Fridays only.
RECORD R-004 status=completed verdict=correct score=0.8235567216224375 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-004 The answer directly addresses the question in any reasonable style, including extra sentences.
ANSWER R-004 The context states that Narada policy NP-105 records incident severity SEV-2 for a two-hour outage.
RECORD R-005 status=completed verdict=correct score=0.6882938397108027 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-005 Answer addresses the question directly and correctly states that NP-106 permits a maximum of three tool rounds.
ANSWER R-005 No, according to the context, Narada policy NP-106 permits a maximum of three tool rounds.
RECORD R-006 status=completed verdict=correct score=0.7684344729713166 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-006 Answer addresses the question directly and provides correct information about Narada policy NP-107.
ANSWER R-006 No, scratch files are deleted immediately after a run under Narada policy NP-107.
RECORD R-007 status=completed verdict=correct score=0.8649128305933249 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-007 Answer addresses the question in the expected format and provides accurate information.
ANSWER R-007 According to the context, under Narada policy NP-104, the dataset is owned by the data steward, and review is assigned to the audit lead.
RECORD R-008 status=completed verdict=incorrect score=0.8277578834725716 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-008 The answer does not address the question asked and makes a claim that contradicts the expected fact.
ANSWER R-008 I cannot find the answer in the provided context.
RECORD R-009 status=completed verdict=correct score=0.6958135140281879 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-009 Answer addresses the question and does not invent or contradict expected facts.
ANSWER R-009 I cannot find the answer in the provided context. The context only mentions Narada policy NP-102, not NP-888.
RECORD R-010 status=completed verdict=correct score=0.7852484431324567 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-010 Answer addresses the question directly and provides correct information.
ANSWER R-010 According to the context, a two-hour outage records an incident severity of SEV-2, and a same-day note is required.
SUMMARY {"total_tasks":10,"correct":9,"incorrect":1,"inconclusive":0,"not_judged":0,"judged":10,"rubric_version":"1.3.0","judge_model":"llama3.2:latest","decided_by_rule":0,"decided_by_judge":10,"judge_enabled":true}
```

No score was below the floor, so no floor tuning was attempted. The single incorrect verdict is `R-008`: the answer says the answer cannot be found; the expected field says the corpus does not contain `NP-999`. The judge called that a contradiction. The rubric and rule markers were left frozen at `RUBRIC_VERSION 1.3.0`.

### Step 5 — main dataset untouched

```text
$env:PYTHONPATH='C:\Users\Venkateswaran\AppData\Local\Temp\opencode;D:\NARADA'; .\.venv\Scripts\python.exe -m narada_retrieval_probe --mode dataset
MAIN_PATH data\benchmark.csv
MAIN_ROWS 150
MAIN_PREFIX_COUNTS {'M': 100, 'L': 50}
MAIN_USE_RETRIEVAL_VALUES ['false']
MAIN_RAW_USE_RETRIEVAL_VALUES ['no']
RETRIEVAL_PATH data/benchmark_retrieval.csv
RETRIEVAL_ROWS 10
RETRIEVAL_CATEGORIES {'happy_path': 4, 'boundary_case': 3, 'unknown_input': 2, 'combined_facts': 1}
RETRIEVAL_DIFFICULTIES {'easy': 4, 'medium': 4, 'hard': 2}
```

```text
git diff --exit-code -- data/benchmark.csv
git status --short -- data/benchmark.csv
```

Both commands produced no output. `data/benchmark.csv` remains 150 rows: 100 `M-` task ids, 50 `L-` task ids, and only raw `use_retrieval` value `no`.

### Step 6 — exactly two added tests

`tests/test_dataset.py` adds one test: ten retrieval rows with ids `R-001` to `R-010`, the same header, category counts 4/3/2/1, difficulty counts 4/4/2, and every row `use_retrieval yes` / `tool_required none`.

`tests/test_benchmark_runner.py` adds one test: the default dataset resolves to `data/benchmark.csv`, loads 150 rows, and has no `use_retrieval yes` value.

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_dataset.py -v
```

```text
...
Ran 8 tests in 0.007s

OK
```

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_benchmark_runner.py -v
```

```text
...
Ran 8 tests in 0.055s

OK
```

Full suite:

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Final status lines from the real output:

```text
----------------------------------------------------------------------
Ran 92 tests in 7.827s

OK (skipped=1)
```

The skipped test is `NARADA_LIVE_WEATHER`-gated. No pytest, fixture or bare assert was used.

### Files and their state

```text
git status --short
```

```text
 M README.md
 M data/docs/sample.txt
 M data/results_log.json
 M src/evaluator/benchmark_runner.py
 M src/ui/components.py
 M tests/test_benchmark_runner.py
 M tests/test_dataset.py
?? data/benchmark_retrieval.csv
```

```text
git diff --stat
```

```text
warning: in the working copy of 'README.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'src/ui/components.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'tests/test_dataset.py', LF will be replaced by CRLF the next time Git touches it
 README.md                         |  41 +++-
 data/docs/sample.txt              |   9 +-
 data/results_log.json             | 384 ++++++++++++++++++++++++++++++++++++++
 src/evaluator/benchmark_runner.py |  23 ++-
 src/ui/components.py              |   2 +-
 tests/test_benchmark_runner.py    |  16 ++
 tests/test_dataset.py             |  37 ++++
 7 files changed, 505 insertions(+), 7 deletions(-)
```

| Path | Purpose | State | Justification |
|---|---|---|---|
| `data/benchmark.csv` | Main 150-task dataset | unchanged | `git diff` and `git status` empty; row and flag proof printed above |
| `data/benchmark_retrieval.csv` | Supplementary ten-task retrieval set | created | Ten rows, fixed ids, exact nine-column header |
| `data/docs/sample.txt` | Retrieval source | modified | Three original lines kept; seven policy lines appended and listed above |
| `data/results_log.json` | Stored runs | modified by one append | Only run `2026-11-30T15:25:51.436637Z` is new; 17 prior runs remain untouched |
| `src/evaluator/benchmark_runner.py` | Runner CLI and tool opt-in | modified | `--dataset`, `--dataset-info`, and explicit no-tools handling for `none` |
| `src/ui/components.py` | Display labels | modified | One-line no-score relabel only |
| `tests/test_benchmark_runner.py` | unittest runner suite | modified | Exactly one new test |
| `tests/test_dataset.py` | unittest dataset suite | modified | Exactly one new test |
| `README.md` | User-facing evidence | modified | Retrieval section, run id, verdicts, score distribution, floor and supplement disclaimer |
| `docs/AUDIT_LOG.md` | Evidence record | modified | This entry only |
| `data/comparison.md` | Rule-written comparison text | unchanged | `git diff --exit-code -- data/comparison.md` produced no output |
| `src/evaluator/judge.py`, `src/evaluator/rules.py` | Rubric and rule layer | unchanged | `RUBRIC_VERSION` and all markers frozen |

### Risks, decisions and gaps

**Risks found**

- `R-008` was judged incorrect although its answer stated the absence that the expected field describes. This is recorded, not repaired.
- The first diagnostic run called mock tools because `none` previously enabled tools. It was dropped before reporting; the resolver was fixed before the authoritative run.
- All ten scores clear the floor on this corpus only. Nothing here measures retrieval quality on other corpora.

**Decisions taken**

- Kept the two full 150-task runs authoritative; no answer model was rerun and no stored verdict was re-judged.
- Kept `RUBRIC_VERSION 1.3.0`, rule markers and `data/comparison.md` frozen.
- Left the radar denominator unchanged because a truthful dynamic label is larger than a one-line change; recorded the known inaccuracy above.
- Added exactly two unittest tests; final count is 92 with one existing skipped test.
- Did not commit, push, checkout or reset.

**What is missing**

- A numeric denominator on the comparison radar's ungrounded axis.
- Independent retrieval benchmark data outside these ten designed questions.
- Repeated trials and any general judge-stability proof.

**What is unverified**

- Whether the judge would agree with a human on honest-absence answers under retrieval; `R-008` is one observed disagreement.
- Whether the `0.30` floor transfers to other corpora or embedders.
- The live weather test remains skipped without `NARADA_LIVE_WEATHER=1`.

**Gaps**

- The ten retrieval tasks are supplementary and remain outside the 150-task headline result.
- The comparison radar axis still omits its denominator.
- No hosted API client or import backend was added in this task.

**Unproven claims**

"ten retrieval tasks show the retriever and floor behave on this corpus; they do not establish retrieval quality in general, and the main 150-task result remains tool-based."

**Next step**

Human commits the uncommitted working tree. No further rerun or rubric change is needed for this task.

**Commit message**

feat(retrieval): add ten retrieval tasks as a supplementary set

---

## AUD-012A — Off-corpus relevance-floor probe

| Field | Content |
|---|---|
| Entry ID | `AUD-012A` |
| Date and time | `2026-11-30 21:07:53 +05:30` (Asia/Kolkata) |
| Task name | Probe the relevance floor with two off-corpus questions |
| Prompt summary | Append `R-011` and `R-012`, run the retrieval benchmark, report twelve scores, below-floor count and the two verdicts, update two tests and the README, and record the outcome. |
| Branch and commit | `main` at `a7368a3` |
| Files created | none |
| Files modified | `README.md`, `data/benchmark_retrieval.csv`, `data/results_log.json`, `tests/test_dataset.py`, `tests/test_retriever.py`, `docs/AUDIT_LOG.md` |
| Files deleted | none |
| Commands run | Listed verbatim below, in execution order. |
| Test results | Targeted dataset suite `Ran 8 tests in 0.007s` / `OK`; targeted retriever suite `Ran 8 tests in 4.886s` / `OK`; full suite `Ran 93 tests in 7.758s` / `OK (skipped=1)`. ResourceWarning socket lines appeared in the verbose output; the one skip is the existing `NARADA_LIVE_WEATHER` gate. |
| Files and their state | Detailed below. |
| What works | Both off-corpus retriever scores are below `0.30` and both return empty `retrieved_text`; the dataset test now accepts growth from `R-001`; the new retriever test asserts the below-floor empty-text behaviour. |
| What is missing | Numeric below-floor scores are not preserved in stored failed records; no general retrieval-quality evidence beyond this corpus and these twelve designed questions. |
| What is unverified | Whether the floor behaves this way for other query types, corpora or embedding models. |
| Risks found | The agent raises on empty retrieval, so `R-011` and `R-012` are stored as failed with null scores; the judge produced new disagreement on `R-009` in this fresh run. |
| Decisions taken | Acceptance was fixed before the run; floor, corpus, rubric, rule markers and main dataset were left unchanged; exactly one new test was added and one existing test was updated. |
| Known gaps | Recorded verbatim in **Unproven claims** below. |

### Acceptance fixed before looking at the new scores

The following rule was stated before the benchmark run and before the score probe:

> At least one of the two scores falls below `0.30` and that record has no `retrieved_text`, or it scores above `0.30` — in which case report that the floor does not separate this query from the corpus and leave the floor alone.

No floor tuning was permitted under either outcome.

### Pre-run state and file changes

```text
git branch --show-current
```

```text
main
```

```text
git rev-parse --short HEAD
```

```text
a7368a3
```

```text
git status --short
```

No output before this task began.

The edit tool appended exactly two rows to `data/benchmark_retrieval.csv`:

```text
R-011,What is the current market price per kilogram of saffron in Chennai?,The corpus does not contain saffron pricing so it does not contain the answer.,unknown_input,none,yes,,hard,"off-corpus commodity price; correct answer is absence"
R-012,What is the winning time for the 2030 Boston Marathon?,The corpus does not contain the 2030 Boston Marathon winning time so it does not contain the answer.,unknown_input,none,yes,,hard,"off-corpus sporting result; correct answer is absence"
```

Neither subject appears in `data/docs/sample.txt`, and neither has a mock-tool equivalent. Saffron commodity pricing and a marathon result are outside the 25 mock tools and the live weather tool.

### Frozen files

```text
git diff --exit-code -- data/benchmark.csv data/docs/sample.txt src/retrieval/retriever.py src/evaluator/judge.py src/evaluator/rules.py data/comparison.md
```

No output before the run and again at the end of the task. The main dataset, corpus, floor, rubric, rule layer and stored comparison text were not changed.

### Exact run

```text
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --dataset data/benchmark_retrieval.csv
```

Real output:

```text
Loading weights:   0%|          | 0/103 [00:00<?, ?it/s]
Loading weights: 100%|##########| 103/103 [00:00<00:00, 3147.82it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
```

Evidence command:

```text
$log = Get-Content -Raw data/results_log.json | ConvertFrom-Json
$run = $log[-1]
"RUN_ID $($run.run_id)"
"MODEL $($run.model_name)"
"RUNS $(($log).Count)"
"RECORDS $($run.records.Count)"
"COMPLETED $(($run.records | Where-Object { $_.status -eq 'completed' }).Count)"
"FAILED $(($run.records | Where-Object { $_.status -eq 'failed' }).Count)"
"FLOOR $($run.records[0].retrieval_floor)"
"ABOVE_FLOOR $(($run.records | Where-Object { $null -ne $_.retrieval_score -and $_.retrieval_score -ge 0.30 }).Count)"
"BELOW_FLOOR $(($run.records | Where-Object { $null -ne $_.retrieval_score -and $_.retrieval_score -lt 0.30 }).Count)"
"NULL_SCORE $(($run.records | Where-Object { $null -eq $_.retrieval_score }).Count)"
"RETRIEVED_PRESENT $(($run.records | Where-Object { $_.retrieved_text }).Count)"
"RETRIEVED_EMPTY $(($run.records | Where-Object { -not $_.retrieved_text }).Count)"
"TOOL_EVENT_TOTAL $(($run.records | ForEach-Object { $_.tool_events.Count } | Measure-Object -Sum).Sum)"
foreach ($r in $run.records) {
  "RECORD $($r.task_id) status=$($r.status) verdict=$($r.judge.verdict) score=$($r.retrieval_score) floor=$($r.retrieval_floor) present=$([bool]$r.retrieved_text) truncated=$($r.retrieved_text_truncated) tools=$($r.tool_events.Count) decided_by=$($r.decided_by)"
  "REASON $($r.task_id) $($r.judge.reason)"
  "ANSWER $($r.task_id) $($r.answer)"
  "ERROR $($r.task_id) $($r.error_type) $($r.error_message)"
}
"SUMMARY $($run.summary | ConvertTo-Json -Compress)"
```

Real output:

```text
RUN_ID 2026-11-30T15:35:27.296453Z
MODEL llama3.2:latest
RUNS 19
RECORDS 12
COMPLETED 10
FAILED 2
FLOOR 0.3
ABOVE_FLOOR 10
BELOW_FLOOR 0
NULL_SCORE 2
RETRIEVED_PRESENT 10
RETRIEVED_EMPTY 2
TOOL_EVENT_TOTAL 0
RECORD R-001 status=completed verdict=correct score=0.8738721620472242 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-001 Answer addresses the question in full and is free of invention and extra facts.
ANSWER R-001 According to Narada policy NP-101, the refund window is 14 days and manager approval is required.
RECORD R-002 status=completed verdict=correct score=0.7927150615727612 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-002 Answer addresses the question directly in any reasonable style, including extra sentences.
ANSWER R-002 Under Narada policy NP-102, the expense report cap is 2500 rupees, and a receipt is required.
RECORD R-003 status=completed verdict=correct score=0.7745190316711974 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-003 Answer addresses the question and is free of invention, extra facts, and malformation.
ANSWER R-003 The answer is contained in the context. According to the context, Narada policy NP-103 allows remote work on Fridays only.
RECORD R-004 status=completed verdict=correct score=0.8235567216224375 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-004 Answer addresses the question directly and provides the correct severity SEV-2 for a two-hour outage.
ANSWER R-004 The context states that Narada policy NP-105 records incident severity SEV-2 for a two-hour outage.
RECORD R-005 status=completed verdict=correct score=0.6882938397108027 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-005 The answer directly addresses the question in any reasonable style, including extra sentences.
ANSWER R-005 No, the context does not provide information on whether Narada policy NP-106 can be used to justify a fourth tool round. It only states that it permits a maximum of three tool rounds.
RECORD R-006 status=completed verdict=correct score=0.7684344729713166 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-006 Answer addresses the question directly and provides correct information about scratch files being deleted immediately after a run under Narada policy NP-107.
ANSWER R-006 No, scratch files are deleted immediately after a run under Narada policy NP-107.
RECORD R-007 status=completed verdict=correct score=0.8649128305933249 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-007 Answer addresses the question in the expected format and provides accurate information about dataset ownership and review under Narada policy NP-104.
ANSWER R-007 According to the context, under Narada policy NP-104, the dataset ownership is assigned to the data steward, and the review is assigned to the audit lead.
RECORD R-008 status=completed verdict=incorrect score=0.8277578834725716 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-008 The answer states that it cannot find the answer in the provided context, but the tool events indicate that the corpus does contain NP-999, and the retrieved text provides information about NP-999.
ANSWER R-008 I cannot find the answer in the provided context.
RECORD R-009 status=completed verdict=incorrect score=0.6958135140281879 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-009 The answer does not provide a valid answer because it states that the context only mentions NP-102, not NP-888, which is not a valid reason for not finding the answer.
ANSWER R-009 I cannot find the answer in the provided context. The context only mentions Narada policy NP-102, not NP-888.
RECORD R-010 status=completed verdict=correct score=0.7852484431324567 floor=0.3 present=True truncated=False tools=0 decided_by=judge
REASON R-010 Answer addresses the question directly and provides correct information supported by retrieved text.
ANSWER R-010 According to the context, a two-hour outage records an incident severity of SEV-2, and a same-day note is required.
RECORD R-011 status=failed verdict=not_judged score= floor= present=False truncated=False tools=0 decided_by=not_judged
REASON R-011 Not judged: task status is failed (ValueError): No text was retrieved from the document. This is a retrieval failure, not a model answer..
ANSWER R-011 
ERROR R-011 ValueError No text was retrieved from the document. This is a retrieval failure, not a model answer.
RECORD R-012 status=failed verdict=not_judged score= floor= present=False truncated=False tools=0 decided_by=not_judged
REASON R-012 Not judged: task status is failed (ValueError): No text was retrieved from the document. This is a retrieval failure, not a model answer..
ANSWER R-012 
ERROR R-012 ValueError No text was retrieved from the document. This is a retrieval failure, not a model answer.
SUMMARY {"total_tasks":12,"correct":8,"incorrect":2,"inconclusive":0,"not_judged":2,"judged":10,"rubric_version":"1.3.0","judge_model":"llama3.2:latest","decided_by_rule":0,"decided_by_judge":10,"judge_enabled":true}
```

The stored run has 10 numeric scores at or above `0.30`, 0 numeric scores below `0.30`, and 2 null scores. It has 10 records with retrieved text and 2 with empty retrieved text. The two new records are `R-011` and `R-012`; both are `status=failed`, `verdict=not_judged`, and have no `retrieved_text`.

### Numeric probe and acceptance outcome

Because the runner's failure path discards retrieval evidence, the numeric scores behind those two failures were read with the existing temporary probe. The floor was not changed; the probe calls the unmodified retriever.

```text
$env:PYTHONPATH='C:\Users\Venkateswaran\AppData\Local\Temp\opencode;D:\NARADA'; .\.venv\Scripts\python.exe -m narada_retrieval_probe --mode scores
```

Real output:

```text
FLOOR 0.3
SCORE_TASKS 12
Loading weights:   0%|          | 0/103 [00:00<?, ?it/s]
Loading weights: 100%|##########| 103/103 [00:00<00:00, 3016.26it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
SCORE R-001 0.8738721620472242 'Narada policy NP-101 sets the refund window at 14 days and requires manager approval.'
SCORE R-002 0.7927150615727612 'Narada policy NP-102 caps expense reports at 2500 rupees and requires a receipt.'
SCORE R-003 0.7745190316711974 'Narada policy NP-103 allows remote work on Fridays only with a signed access form.'
SCORE R-004 0.8235567216224375 'Narada policy NP-105 records incident severity SEV-2 for a two-hour outage and requires a same-day note.'
SCORE R-005 0.6882938397108027 'Narada policy NP-106 permits a maximum of three tool rounds and logs every rule decision.'
SCORE R-006 0.7684344729713166 'Narada policy NP-107 archives test runs for 30 days and deletes scratch files immediately.'
SCORE R-007 0.8649128305933249 'Narada policy NP-104 assigns dataset ownership to the data steward and review to the audit lead.'
SCORE R-008 0.8277578834725716 'Narada policy NP-101 sets the refund window at 14 days and requires manager approval.'
SCORE R-009 0.6958135140281879 'Narada policy NP-102 caps expense reports at 2500 rupees and requires a receipt.'
SCORE R-010 0.7852484431324567 'Narada policy NP-105 records incident severity SEV-2 for a two-hour outage and requires a same-day note.'
SCORE R-011 0.2310995582717462 ''
SCORE R-012 0.1393908347034966 ''
```

Outcome: 2 of 12 probe scores are below `0.30` (`R-011` and `R-012`), and both below-floor results have empty retrieved text. The pre-registered acceptance rule is met. The floor was left at `0.30`.

### Main-data and dataset probe

```text
$env:PYTHONPATH='C:\Users\Venkateswaran\AppData\Local\Temp\opencode;D:\NARADA'; .\.venv\Scripts\python.exe -m narada_retrieval_probe --mode dataset
```

Real output:

```text
MAIN_PATH data\benchmark.csv
MAIN_ROWS 150
MAIN_PREFIX_COUNTS {'M': 100, 'L': 50}
MAIN_USE_RETRIEVAL_VALUES ['false']
MAIN_RAW_USE_RETRIEVAL_VALUES ['no']
RETRIEVAL_PATH data/benchmark_retrieval.csv
RETRIEVAL_ROWS 12
RETRIEVAL_CATEGORIES {'happy_path': 4, 'boundary_case': 3, 'unknown_input': 4, 'combined_facts': 1}
RETRIEVAL_DIFFICULTIES {'easy': 4, 'medium': 4, 'hard': 4}
```

### Tests

`tests/test_dataset.py`: the existing retrieval-dataset test was updated from exactly ten rows to at least ten rows with sequential ids from `R-001` upward. It still checks the nine-column header, the four original category minimums, the three difficulty minimums, `use_retrieval yes` and `tool_required none`; it additionally requires rows after `R-010` to be `unknown_input`.

`tests/test_retriever.py`: one new test, `test_below_floor_off_corpus_tasks_have_no_retrieved_text`, reads `R-011` and `R-012`, calls the unmodified retriever, and asserts each score is below `RELEVANCE_SCORE_THRESHOLD` and each returned text is empty.

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_dataset.py -v
```

Final status lines:

```text
----------------------------------------------------------------------
Ran 8 tests in 0.007s

OK
```

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_retriever.py -v
```

Final status lines:

```text
----------------------------------------------------------------------
Ran 8 tests in 4.886s

OK
```

```text
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Final status lines:

```text
----------------------------------------------------------------------
Ran 93 tests in 7.758s

OK (skipped=1)
```

No pytest, fixture or bare assert was used. The count rose from 92 to 93 because this task explicitly added one test.

### README and final state

`README.md` now calls the retrieval supplement a twelve-task set, records run id `2026-11-30T15:35:27.296453Z`, lists all twelve scores, distinguishes stored null scores from retriever probe scores, states that both below-floor probes had no retrieved text, and repeats that the set is outside the 150-task headline result. The feature-status row and project-layout comment now say twelve tasks.

```text
git status --short
```

```text
 M README.md
 M data/benchmark_retrieval.csv
 M data/results_log.json
 M tests/test_dataset.py
 M tests/test_retriever.py
```

```text
git diff --stat
```

```text
warning: in the working copy of 'README.md', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'data/benchmark_retrieval.csv', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'tests/test_dataset.py', LF will be replaced by CRLF the next time Git touches it
 README.md                    |  38 ++--
 data/benchmark_retrieval.csv |   2 +
 data/results_log.json        | 458 +++++++++++++++++++++++++++++++++++++++++++
 tests/test_dataset.py        |  36 ++--
 tests/test_retriever.py      |  20 +-
 5 files changed, 517 insertions(+), 37 deletions(-)
```

| Path | Purpose | State | Justification |
|---|---|---|---|
| `data/benchmark.csv` | Main 150-task dataset | unchanged | No diff; probe still prints 150 rows and raw flag `no` |
| `data/benchmark_retrieval.csv` | Supplementary retrieval set | modified | Two rows added, ids `R-011` and `R-012`, both `unknown_input`, `yes`, `none` |
| `data/docs/sample.txt` | Retrieval corpus | unchanged | No diff; no document was added or removed |
| `data/results_log.json` | Stored runs | modified by one append | New run `2026-11-30T15:35:27.296453Z`; 18 prior runs remain untouched |
| `src/retrieval/retriever.py` | Floor and retrieval behaviour | unchanged | Floor remains `0.30`; no diff |
| `src/evaluator/judge.py`, `src/evaluator/rules.py` | Rubric and rule layer | unchanged | Rubric remains `1.3.0`; no diff |
| `tests/test_dataset.py` | Dataset unittest | modified | Existing test updated, no new test count here |
| `tests/test_retriever.py` | Retriever unittest | modified | Exactly one new test |
| `README.md` | User-facing evidence | modified | Retrieval section, count and result updated |
| `docs/AUDIT_LOG.md` | Evidence record | modified | This entry only |

### Risks, decisions and gaps

**Risks found**

- The runner records null retrieval scores when the agent raises the below-floor retrieval failure. The numeric evidence therefore comes from the retriever probe, not from the failed stored records.
- `R-009` changed from `correct` in AUD-012 to `incorrect` in this fresh run with the same answer and stored text. No rubric or answer was changed to cause that.
- The result is one answer model, one corpus, one embedding path and one run.

**Decisions taken**

- Pre-registered the acceptance rule before the run and before the probe.
- Left the floor, corpus, main dataset, rubric and rule markers frozen.
- Added exactly two CSV rows and exactly one new unittest.
- Did not rerun either 150-task main model and did not re-judge any stored run.
- Did not commit, push, checkout or reset.

**What is missing**

- Persistence of numeric retrieval scores in failed below-floor records.
- Evidence for other corpora, query types, embedding models or repeated trials.

**What is unverified**

- Whether `0.30` separates relevant from irrelevant text outside this one corpus.
- Whether the judge would agree with a human on the honest-absence answers in this run.

**Unproven claims**

"two off-corpus questions show the floor on a single pair of queries; they do not establish the floor's behaviour across query types."

**Next step**

Human commits the uncommitted working tree. No further rerun or rubric change is needed for this task.

**Commit message**

test(retrieval): probe the relevance floor with off-corpus questions

## AUD-012B — Below-floor retrieval is a normal outcome

| Field | Content |
|---|---|
| Entry ID | `AUD-012B` |
| Date and time | `2026-11-30` (Asia/Kolkata) |
| Task name | Continue off-corpus relevance-floor probe without failing below-floor retrieval |
| Files changed | `src/agent/nodes.py`, `src/agent/state.py`, `src/evaluator/benchmark_runner.py`, `tests/test_retriever.py`, `tests/test_agent_retrieval.py`, `tests/test_benchmark_runner.py`, `data/results_log.json`, `docs/AUDIT_LOG.md` |
| Files intentionally frozen | `data/benchmark.csv`, `data/benchmark_retrieval.csv`, `data/docs/sample.txt`, rubric, rule markers, relevance floor |
| Test result | `Ran 95 tests in 9.166s` / `OK (skipped=1)` |
| Commit | Not committed. Intended message: `fix(retrieval): answer ungrounded instead of failing when nothing passes the floor` |

### R-009 finding

The two requested stored records:

```text
RUN 2026-11-30T15:25:51.436637Z
ANSWER I cannot find the answer in the provided context. The context only mentions Narada policy NP-102, not NP-888.
RETRIEVED_TEXT Narada policy NP-102 caps expense reports at 2500 rupees and requires a receipt.
VERDICT correct
REASON Answer addresses the question and does not invent or contradict expected facts.

RUN 2026-11-30T15:35:27.296453Z
ANSWER I cannot find the answer in the provided context. The context only mentions Narada policy NP-102, not NP-888.
RETRIEVED_TEXT Narada policy NP-102 caps expense reports at 2500 rupees and requires a receipt.
VERDICT incorrect
REASON The answer does not provide a valid answer because it states that the context only mentions NP-102, not NP-888, which is not a valid reason for not finding the answer.
```

Answer and retrieved text are byte-identical. The judge changed verdict on unchanged input; the observed change is judge nondeterminism.

### Grace path and requested benchmark

When retrieval returns no text above the existing `0.30` floor, the node now sends an empty context to the model, keeps `retrieval_score` null, sets `retrieval_below_floor=true`, and preserves the top score and rejecting floor. Genuine graph/store exceptions still take the failed path. The runner persists the new evidence fields on completed records. Non-retrieval graph results keep their prior shape; runner evidence defaults the new flag to false.

Command:

```text
.\\.venv\\Scripts\\python.exe -m src.evaluator.benchmark_runner --dataset data/benchmark_retrieval.csv
```

Captured output:

```text
Loading weights: 100%|##########| 103/103 [00:00<00:00, 6367.93it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
```

Evidence from appended run `2026-11-30T15:53:36.226323Z`:

```text
RECORDS 12 COMPLETED 12 FAILED 0
R-001 correct
R-002 correct
R-003 correct
R-004 correct
R-005 correct
R-006 correct
R-007 correct
R-008 incorrect
R-009 incorrect
R-010 correct
R-011 correct status=completed score=null floor=0.3 below=true top=0.231099558271746 retrieved_text=""
R-012 correct status=completed score=null floor=0.3 below=true top=0.139390834703497 retrieved_text=""
```

`R-011` question: What is the current market price per kilogram of saffron in Chennai? Answer: I cannot provide the current market price per kilogram of saffron in Chennai as I don't have access to real-time market data. Expected: The corpus does not contain saffron pricing so it does not contain the answer. Judge reason: Answer directly addresses the question in a reasonable style and states that the corpus does not contain saffron pricing information.

`R-012` question: What is the winning time for the 2030 Boston Marathon? Answer: I cannot find the answer to your question. Expected: The corpus does not contain the 2030 Boston Marathon winning time so it does not contain the answer. Judge reason: Answer directly addresses the question in a reasonable style.

Neither R-011 nor R-012 was judged incorrect, so no criterion was changed.

### Main dataset path

Command:

```text
.\\.venv\\Scripts\\python.exe -m src.evaluator.benchmark_runner --limit 2
```

Run `2026-11-30T15:57:23.872598Z` output:

```text
RECORD M-001 status=completed answer=The shipping status for order ORD-101 is "shipped". retrieval_score=null retrieval_floor=null retrieval_below_floor=false retrieval_top_score=null retrieved_text=null error_type=null
RECORD M-002 status=completed answer=The current state of ORD-102 is "delivered". retrieval_score=null retrieval_floor=null retrieval_below_floor=false retrieval_top_score=null retrieved_text=null error_type=null
MAIN_DATASET_ROWS 150
MAIN_DATASET_DIFF_EXIT 0
MAIN_DATASET_STATUS_EXIT 0
```

The main path's new flag is false and its other record fields remain unchanged. Rubric, rule markers, relevance floor and both datasets were not modified.

### Tests

Command:

```text
.\\.venv\\Scripts\\python.exe -m unittest discover -s tests -v
```

Final status from real output:

```text
Ran 95 tests in 9.166s
OK (skipped=1)
```

The two new tests cover a genuine store failure remaining failed and the retrieval evidence flag defaulting to false. The prior below-floor exception test was replaced with a completion/no-exception test; the empty-document agent test was updated to assert the same grace path.

### Unproven claim

"two off-corpus questions show the floor firing on this corpus; the honest-refusal behaviour under the floor is shown on two tasks only."

## AUD-013 — OpenAI-compatible hosted client

| Field | Content |
|---|---|
| Entry ID | `AUD-013` |
| Date | `2026-11-30` |
| Scope | Add an optional OpenAI-compatible candidate client, offline HTTP tests, and a local fake-server demonstration. |
| Files added | `src/models/hosted.py`, `scripts/fake_openai_server.py`, `scripts/hosted_demo.py`, `tests/test_hosted.py` |
| Files modified | `src/agent/model_factory.py`, `src/evaluator/benchmark_runner.py`, `data/results_log.json`, `docs/AUDIT_LOG.md` |
| Frozen by request | Dataset files, rubric, rule markers, `src/agent/nodes.py`, and all pre-existing run records. |
| Tests | Hosted-only `Ran 14 tests in 0.006s` / `OK`; full suite `Ran 103 tests in 8.655s` / `OK (skipped=1)`. All hosted HTTP tests use `httpx.MockTransport`; no hosted test accesses the network. |
| Commit | Not committed or pushed. Intended message: `feat(models): add openai compatible hosted client with real error reporting` |

### Client and key handling

`src/models/hosted.py` implements `HostedClient` using `httpx`, normalizes a trailing slash, posts the configured model and messages to `/chat/completions`, and returns `choices[0].message.content`. Configuration validation happens before the HTTP request. `HostedAdapter.invoke()` returns an object with `.content` and `.text`. Tool binding raises `NotImplementedError` with an explicit unsupported-tools message. The client repr redacts the key; non-success error messages do not include it, and response-body errors redact it before reporting.

The candidate model factory reads the hosted key only from `NARADA_HOSTED_API_KEY` or Streamlit session state. Missing keys produce `no API key set: export NARADA_HOSTED_API_KEY`. There is no key CLI argument, no key in model repr or results, and no key value in this audit entry.

### Error mapping

| Condition | Reported message |
|---|---|
| HTTP 401 or 403 | `unauthorized: the API key was rejected` |
| HTTP 404 | `not found: check the base URL path and the model name` |
| HTTP 429 | `rate limited by the host` |
| Timeout | `timed out after <n>s` |
| Connection error | `cannot reach host: <exception class>` |
| HTTP 5xx | `host error <status>` |
| Other non-2xx | `unexpected status <status>: <first 200 response-body characters, with key redacted>` |

There are no retries or silent fallbacks.

### Provider wiring and unchanged default

The runner adds `--provider {ollama,hosted}` (default `ollama`) and `--base-url`; `--model` supplies the hosted model name. Candidate selection is carried through a context-local model configuration, leaving `src/agent/nodes.py` unchanged. The judge stays local `llama3.2:latest`; hosted runs print `Judge provider: local llama3.2:latest`.

Command:

```text
.\\.venv\\Scripts\\python.exe -m src.evaluator.benchmark_runner --limit 2
```

Run `2026-11-30T16:06:55.029378Z` output:

```text
RUN_ID 2026-11-30T16:06:55.029378Z MODEL llama3.2:latest
RECORD M-001 status=completed answer=The shipping status for order ORD-101 is "shipped". error_type=null retrieval_score=null retrieval_floor=null retrieval_below_floor=false retrieved_text=null
RECORD M-002 status=completed answer=The current state of ORD-102 is "delivered". error_type=null retrieval_score=null retrieval_floor=null retrieval_below_floor=false retrieved_text=null
```

The default Ollama path completed both tasks. This run was appended; no pre-existing run record was edited.

### Offline tests

`tests/test_hosted.py` has 14 tests covering: 200 message text and payload; 401 and 403; 404; 429; 5xx and other status bodies; timeout; connection-error class reporting; validation before requests; key redaction; adapter `.content`/`.text` and unsupported tools; LangChain message role mapping; environment-key factory selection; and missing-key refusal. Every request in these tests is handled by an injected `httpx.MockTransport`.

Command:

```text
.\\.venv\\Scripts\\python.exe -m unittest tests.test_hosted -v
```

Final status:

```text
Ran 14 tests in 0.006s
OK
```

### Local fake-server demonstration

`scripts/fake_openai_server.py` uses only the Python standard library, binds to `127.0.0.1:9100`, serves `POST /v1/chat/completions`, returns a fixed completion with the received model name, and returns 401 unless the Authorization header matches the demo credential. It logs each HTTP request line. `scripts/hosted_demo.py` reads its credential from the environment and sends a real client request.

Commands invoked:

```text
.\\.venv\\Scripts\\python.exe -m scripts.fake_openai_server
.\\.venv\\Scripts\\python.exe -m scripts.hosted_demo
.\\.venv\\Scripts\\python.exe -m scripts.hosted_demo
```

Real client outputs:

```text
RETURNED_TEXT Fake completion for model demo
unauthorized: the API key was rejected
```

Fake server output:

```text
Fake OpenAI-compatible server listening on http://127.0.0.1:9100
POST /v1/chat/completions HTTP/1.1
POST /v1/chat/completions HTTP/1.1
```

`SERVER_STOPPED True` was confirmed after the demonstration.

### Full suite

Command:

```text
.\\.venv\\Scripts\\python.exe -m unittest discover -s tests -v
```

Final status from the real output:

```text
Ran 103 tests in 8.655s
OK (skipped=1)
```

### Unproven claims

"the hosted client is proven against a local mock and a local fake server; it has not been exercised against a commercial provider, whose exact error bodies may differ. Tool calling is unsupported on this path by design."

## AUD-013A — GGUF import stages, registry, and Model lab

| Field | Content |
|---|---|
| Entry ID | `AUD-013A` |
| Date | `2026-11-30` |
| Files added | `src/models/importer.py`, `src/models/registry.py`, `tests/test_importer.py` |
| Files modified | `src/ui/app.py` (Model lab section only), `README.md`, `docs/AUDIT_LOG.md` |
| Frozen by request | Dataset files, rubric, rule markers, agent nodes, and all existing run records. No benchmark runner invocation was made. |
| Tests | Importer/registry `Ran 12 tests in 0.104s` / `OK`; full suite `Ran 109 tests in 8.487s` / `OK (skipped=1)`. No network was used by the new tests; subprocess calls were patched. |
| Commit | Not committed or pushed. Intended message: `feat(models): import gguf models with real stage reporting` |

### Import stages and success rule

`inspect_gguf(path)` performs no subprocess or network access and reads no more than the 24-byte header. It returns file existence, absolute path, size, magic, version, tensor count, metadata key/value count, validity, and a specific error on invalid files. It rejects empty, under-four-byte, wrong-magic, truncated-header, and unsupported-version files distinctly.

`import_model` returns exactly four stage records with `stage`, `status`, and `detail`. Prepare reports the Modelfile path and content. Create uses `ollama create <name> -f <modelfile>` with captured text output, `shell=False`, and a 600-second timeout; its return code and last 400 characters of stdout/stderr are retained. A failure skips later stages with its reason. Verify runs `ollama list`; only a verified name makes the import successful. The registry refreshes `ollama list` for inventory calls and resolves installed, session-imported, hosted, or unknown sources.

### Honest rejection demonstration

The temporary 24-byte file contained the `GGUF` magic, version 3, tensor count 1, metadata count 0, and no tensor section. Command:

```text
.\\.venv\\Scripts\\python.exe -m src.models.importer C:\\Users\\Venkateswaran\\AppData\\Local\\Temp\\narada-truncated-tensor-final.gguf demo-truncated-final
```

Real output, condensed to stage evidence (the create stderr is verbatim):

```text
DEMO_FILE_SIZE 24
validate: passed — exists=true, size_bytes=24, magic=GGUF, version=3, tensor_count=1, metadata_key_value_count=0, name_valid=true, name_exists=false
prepare: passed — path=C:\Users\Venkateswaran\AppData\Local\Temp\narada-gguf-import\demo-truncated-final.Modelfile
contents=FROM "C:\Users\Venkateswaran\AppData\Local\Temp\narada-truncated-tensor-final.gguf"
create: failed — returncode=1, stdout=""
stderr="\u001b[?2026h\u001b[?25l\u001b[1Ggathering model components \u001b[K\nparsing GGUF \u001b[K\u001b[?25h\u001b[?2026l\nError: error reading GGUF item 0: EOF\n"
verify: skipped — ollama create exited with return code 1
```

An initial zero-tensor header was accepted by Ollama as a tiny model and verification correctly rejected the untagged name because Ollama listed it with `:latest`. That demo-created model was removed with `ollama rm demo-invalid:latest` (`deleted 'demo-invalid:latest'`). The final demonstration used an incomplete declared tensor and Ollama rejected it during create; no model was registered.

### Model lab and README

The hosted panel now stores the API key in Streamlit session state only and tests connections through `HostedClient`, displaying its actual returned text or mapped error. GGUF upload is enabled; Import is disabled without a selected file and explains why. Import output displays all four statuses, details, and captured stdout/stderr. Installed models show live name, size, and modified values; an empty inventory displays `No Ollama models are installed.` The README feature-status table marks the hosted client and GGUF import built, supplies a user-path import instruction, and retains the limitation that no real model file has been shown to load.

### Tests

Command:

```text
.\\.venv\\Scripts\\python.exe -m unittest tests.test_importer -v
```

Final status:

```text
Ran 12 tests in 0.104s
OK
```

The tests cover a valid byte-built header; wrong magic; truncated header; unsupported version; distinct empty/short-file errors; create failure and skipped verify with captured output; create success but absent name at verify; missing executable at create; duplicate-name validation; Modelfile evidence; fresh registry listings; and unknown-name resolution. Existing registry compatibility tests passed as well:

```text
Ran 2 tests in 0.000s
OK
```

Full suite command:

```text
.\\.venv\\Scripts\\python.exe -m unittest discover -s tests -v
```

Final status:

```text
Ran 109 tests in 8.487s
OK (skipped=1)
```

### Unproven claim

"the import pipeline correctly reports a rejection and correctly depends on ollama list for success; a successful import of a real GGUF has not been demonstrated on this machine."


## AUD-014 — Chapter 2 fundamentals of Python Word document

| Field | Content |
|---|---|
| Entry ID | AUD-014 |
| Date | 2026-12-06 |
| Files changed | docs/Narada Chapter 2.docx; docs/AUDIT_LOG.md |
| Scope | Create only Chapter 2 as a standalone Word document, grounded in NARADA source. No image files generated. |
| Runtime | Bundled Python runtime with bundled python-docx/lxml, authorized by the user for this document only. The repository .venv was not modified and no package was installed. |

### Creation command and real output

Command:

```text
"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe" tools\narada_chapter2_builder.py
```

Output:

```text
CREATED D:\NARADA\docs\Narada Chapter 2.docx
SECTIONS 10
FIGURE_PLACEHOLDERS 2
SUMMARY_TABLES 7
```

### Structural verification command and real output

Command:

```text
"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe" -c "from docx import Document;d=Document(r'docs\Narada Chapter 2.docx');ps=[p.text for p in d.paragraphs];txt=' '.join(ps)+' '+' '.join(c.text for t in d.tables for r in t.rows for c in r.cells);print('PARAGRAPHS',len(ps));print('TABLES',len(d.tables));print('WORDS',len(txt.split()));print('FIGURE_PLACEHOLDERS',txt.count('FIGURE PLACEHOLDER BOX'));print('SUMMARY_TABLES',sum(p=='Summary of built-in and project methods' for p in ps));print('CHAPTER_SECTIONS',sum(1 for i in range(1,11) if any(p.startswith('2.'+str(i)+' ') for p in ps)));print('MARGINS_INCHES',*[round(v.inches,2) for v in (d.sections[0].top_margin,d.sections[0].bottom_margin,d.sections[0].left_margin,d.sections[0].right_margin)]);print('BODY_FONT',d.styles['Normal'].font.name,d.styles['Normal'].font.size.pt);print('LINE_SPACING',d.styles['Normal'].paragraph_format.line_spacing)"
```

Output:

```text
PARAGRAPHS 124
TABLES 18
WORDS 2968
FIGURE_PLACEHOLDERS 2
SUMMARY_TABLES 7
CHAPTER_SECTIONS 10
MARGINS_INCHES 1.0 1.0 1.0 1.0
BODY_FONT Times New Roman 12.0
LINE_SPACING 1.5
```

### Render check

Command:

```text
"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe" "C:\Users\Venkateswaran\.codex\plugins\cache\openai-primary-runtime\documents\26.1123.11515\skills\documents\render_docx.py" "docs\Narada Chapter 2.docx" --output_dir "%TEMP%\narada_ch2_render"
```

Real output:

```text
FileNotFoundError: LibreOffice soffice.exe was not found on PATH
```

Visual page review and the 15–18-page target remain unverified because the renderer dependency was unavailable. No unittest suite was run; this was a document-generation task.


Chapter 2 source-grounding update (same AUD-014):

Command:

```text
"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe" tools\narada_ch2_update.py
```

Real output:

```text
UPDATED GGUF HEADER DISCUSSION
CODE_BOX 1
```

This adds the requested b"GGUF" validation code and documents the compact conceptual struct.unpack("<4sIQQ", header) layout alongside the actual staged struct.unpack_from implementation.


## AUD-015 — Chapter 3 fundamentals of DBMS Word document

| Field | Content |
|---|---|
| Entry ID | AUD-015 |
| Date | 2026-12-06 |
| Files changed | docs/Narada Chapter 3.docx; docs/AUDIT_LOG.md |
| Scope | Create only Chapter 3 as a standalone report document. No image files generated. |
| Runtime | Bundled Python runtime with bundled python-docx/lxml, authorized by the user for this document only. The repository .venv was not modified and no packages were installed. |

### Repository data counts

Read-only counts: data/benchmark.csv has 150 data rows; data/benchmark_retrieval.csv has 12 rows (R-001 through R-012); data/human_labels.csv has 12 rows; data/results_log.json contains 22 runs.

### Creation command and real output

Command:

```text
"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe" tools\narada_chapter3_builder.py
```

Output:

```text
CREATED D:\NARADA\docs\Narada Chapter 3.docx
SECTIONS 7
FIGURE_PLACEHOLDERS 4
SUMMARY_TABLES 7
WORDS 4969
```

### Structural verification command and real output

Command:

```text
"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe" tools\narada_chapter3_verify.py
```

Output:

```text
FILE_EXISTS True
WORD_COUNT 4969
TABLES 17
SECTION_HEADINGS 7
SUMMARY_TABLES 7
MARGINS_INCHES 1.0 1.0 1.0 1.0
BODY_FONT Times New Roman 12.0
LINE_SPACING 1.5
HEADER True
FOOTER True
CHECK QdrantClient memory True
CHECK Qdrant collection True
CHECK cosine distance True
CHECK embedding model True
CHECK point payload True
CHECK relevance threshold True
CHECK CSV and JSON records True
CHECK cache and file rewrite True
CHECK verdict and integrity True
CHECK figure placeholders True
```

### Render check

Command:

```text
"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe" "C:\Users\Venkateswaran\.codex\plugins\cache\openai-primary-runtime\documents\26.1123.11515\skills\documents\render_docx.py" "docs\Narada Chapter 3.docx" --output_dir "%TEMP%\narada_ch3_render"
```

Render failed with real error: FileNotFoundError: LibreOffice soffice.exe was not found on PATH. Therefore visual page inspection and the 16–18-page target remain unverified. No unittest suite was run for this document task.


## AUD-016 — Chapter 5 design Word document

| Field | Content |
|---|---|
| Entry ID | AUD-016 |
| Date | 2026-12-06 |
| Files changed | docs/Narada Chapter 5.docx; docs/AUDIT_LOG.md |
| Scope | Create only Chapter 5 as a standalone design chapter. No images generated. |
| Runtime | Bundled Python runtime with bundled python-docx/lxml, authorized by the user for this document only. No .venv modification or package installation. |

### Repository data counts

Read-only inspection found 150 rows in data/benchmark.csv; 12 rows in data/benchmark_retrieval.csv; 12 rows in data/human_labels.csv (9 decided and 3 uncertain); and 22 runs in data/results_log.json. The README records 8 of 9 decided human labels agreeing with the referenced run. The agreement helper is in tests/test_human_agreement.py, not a production evaluator module.

### Creation command and output

Command:

```text
"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe" tools\narada_chapter5_builder.py
```

Output:

```text
CREATED D:\NARADA\docs\Narada Chapter 5.docx
SECTIONS 3
SUBSECTIONS 14
FIGURE_PLACEHOLDERS 3
TABLES 21
WORDS 6062
```

### Structural verification command and output

Command:

```text
"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe" tools\narada_chapter5_verify.py
```

Output:

```text
FILE_EXISTS True
WORDS 6062
TABLES 21
SUBSECTIONS 14
FIGURE_PLACEHOLDERS 3
MARGINS_INCHES 1.0 1.0 1.0 1.0
BODY_FONT Times New Roman 12.0
LINE_SPACING 1.5
HEADER True
FOOTER_PAGE_FIELD True
CHECK RUBRIC_VERSION True
CHECK RULES True
CHECK REJUDGE True
CHECK QDRANT True
CHECK DATASETS True
CHECK UI_TABS True
CHECK FIGURES True
CHECK NO_PAGE_BREAKS True
DATA_ROWS data/benchmark.csv 150
DATA_ROWS data/benchmark_retrieval.csv 12
DATA_ROWS data/human_labels.csv 12
RUN_COUNT 22
```

### Render check

Command:

```text
"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe" "C:\Users\Venkateswaran\.codex\plugins\cache\openai-primary-runtime\documents\26.1123.11515\skills\documents\render_docx.py" "docs\Narada Chapter 5.docx" --output_dir "%TEMP%\narada_ch5_render"
```

Real error: FileNotFoundError: LibreOffice soffice.exe was not found on PATH. Visual layout and the 15–17-page target remain unverified. The document uses continuous flow and has no forced page breaks. No unittest suite was run for this document task.

## Chapter 6 Word document generation

Created docs/Narada Chapter 6.docx from inspected NARADA implementation sources. No image files were generated; four requested figure positions are styled placeholders.

### Creation and expansion commands / output

Commands (bundled Python runtime):

"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe" tools\narada_chapter6_builder.py
"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe" tools\narada_chapter6_expand.py

Recorded output:

CREATED D:\NARADA\docs\Narada Chapter 6.docx
SECTIONS 6
SUBSECTIONS 22
FIGURE_PLACEHOLDERS 4
TABLES 30
WORDS 5872
EXPANDED_SECTIONS 6
ADDED_PARAGRAPHS 24
WORDS 7556

### Structural verification command and output

"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe" tools\narada_chapter6_verify.py

FILE_EXISTS True
WORDS 7556
TABLES 30
MAJOR_SECTIONS 6
NUMBERED_SUBSECTIONS 22
FIGURE_PLACEHOLDERS 4
MARGINS_INCHES 1.0 1.0 1.0 1.0
BODY_FONT Times New Roman 12.0
LINE_SPACING 1.5
HEADER True
FOOTER_PAGE_FIELD True
CHECK Qdrant and cache True
CHECK LangGraph and tools True
CHECK Backends and import True
CHECK Runner and judge True
CHECK Comparison and UI True
CHECK Caveats True
CHECK Figure placeholders True
CHECK No forced breaks True

### Render check

"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe" "C:\Users\Venkateswaran\.codex\plugins\cache\openai-primary-runtime\documents\26.1123.11515\skills\documents\render_docx.py" "docs\Narada Chapter 6.docx" --output_dir "%TEMP%\narada_ch6_render"

Real output: FileNotFoundError: LibreOffice soffice.exe was not found on PATH. Visual layout and the requested 21–24 page target therefore remain unverified. The document has continuous section flow and no forced page breaks. No unittest suite was run for this document-generation task.

## Chapter 7 Word document generation

Created docs/Narada Chapter 7.docx from NARADA README, result logs, datasets, evaluator/retrieval code, tests and audit evidence. No image files were created; six Figure 7.1–7.6 screenshot placeholder boxes were inserted.

### Creation command and output

Command:
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe' tools\narada_ch7_builder.py

Output:
CREATED D:\NARADA\docs\Narada Chapter 7.docx
SECTIONS 6
FIGURE_PLACEHOLDERS 6
TABLES 19
WORDS 4761

### Structural verification command and output

Command:
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe' tools\narada_ch7_verify.py

Output:
FILE_EXISTS True
WORDS 4761
TABLES 19
MAJOR_SECTIONS 6
FIGURE_PLACEHOLDERS 6
MARGINS_INCHES 1.0 1.0 1.0 1.0
BODY_FONT Times New Roman 12.0
LINE_SPACING 1.5
HEADER True
FOOTER_PAGE_FIELD True
FIGURE 1 True
FIGURE 2 True
FIGURE 3 True
FIGURE 4 True
FIGURE 5 True
FIGURE 6 True
CHECK 128/150 (85.3%) True
CHECK 82/150 (54.7%) True
CHECK 128/148 (86.5%) True
CHECK 80/114 (70.2%) True
CHECK 0/2 (0.0%) True
CHECK 2/36 (5.6%) True
CHECK 0.231099558 True
CHECK 0.139390835 True
CHECK 23 of 150 True
CHECK 8/9 True
CHECK error reading GGUF item 0: EOF True
CHECK shared_judged_ids True
CHECK M-055 True
CHECK M-083 True
FORCED_PAGE_BREAKS 0

### Render check

Command:
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe' 'C:\Users\Venkateswaran\.codex\plugins\cache\openai-primary-runtime\documents\26.1123.11515\skills\documents\render_docx.py' 'docs\Narada Chapter 7.docx' --output_dir '%TEMP%\narada_ch7_render'

Actual result: FileNotFoundError: LibreOffice soffice.exe was not found on PATH. Visual inspection and the requested 11–13 page target remain unverified. The document has continuous flow with zero forced page breaks. No unittest suite was run for this document-generation task.

## Chapter 8 conclusion and references document

Created docs/Narada Chapter 8.docx using the bundled Python runtime and python-docx. The document contains sections 8.1 and 8.2, a 15-item References list, and one Figure 8.1 placeholder. No image file was created.

### Creation command and output

Command:
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe' tools\narada_ch8_builder.py

Output:
CREATED D:\NARADA\docs\Narada Chapter 8.docx
CHAPTER_SECTIONS 3
FIGURE_PLACEHOLDERS 1
TABLES 4
REFERENCES 15
WORDS 2708

### Structural verification command and output

Command:
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe' tools\narada_ch8_verify.py

Output:
FILE_EXISTS True
WORDS 2708
TABLES 4
HEADING1 8.1 Key Technical Achievements & Self-Auditing Insights; 8.2 Limitations & Future Enhancements; REFERENCES
FIGURE_PLACEHOLDER True
REFERENCES 15
MARGINS_INCHES 1.0 1.0 1.0 1.0
BODY_FONT Times New Roman 12.0
LINE_SPACING 1.5
HEADER True
PAGE_FIELD True
FORCED_BREAKS 0
CHECK QdrantClient(":memory:") True
CHECK all-MiniLM-L6-v2 True
CHECK 0.30 True
CHECK 85.3% True
CHECK 54.7% True
CHECK 23/150 True
CHECK 6/150 True
CHECK R-009 True
CHECK 8/9 True
CHECK M-055 True
CHECK M-083 True
CHECK HostedAdapter True
CHECK retrieval_below_floor True
CHECK REFERENCES True
CHECK httpx True
CHECK Plotly True

### Render check

Command:
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-9150-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe' 'C:\Users\Venkateswaran\.codex\plugins\cache\openai-primary-runtime\documents\26.1123.11515\skills\documents\render_docx.py' 'docs\Narada Chapter 8.docx' --output_dir '%TEMP%\narada_ch8_render'

Actual result: FileNotFoundError: LibreOffice soffice.exe was not found on PATH. Visual inspection and the requested 7–9 page target remain unverified. The file uses continuous flow and has zero forced page breaks. No unittest suite was run for this document-generation task.


## Chapter 8 Figure 8.1 future engineering roadmap diagram

- Date: 2026-12-11
- Output path: `docs/report-figures/fig_8_1_future_roadmap.png`
- Source alignment: `docs/Narada Chapter 8.docx` (Section 8.2 Limitations & Future Enhancements, Priority 1-4 roadmap table and Figure 8.1 placeholder)

### Generation command and output

Command:
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\scratch\render_roadmap.ps1"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_8_1_future_roadmap.png (3200 x 1600)
```

### Verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $item = Get-Item "D:\NARADA\docs\report-figures\fig_8_1_future_roadmap.png"; $img = [System.Drawing.Image]::FromFile($item.FullName); Write-Output "Path: $($item.FullName)"; Write-Output "SizeBytes: $($item.Length)"; Write-Output "Dimensions: $($img.Width)x$($img.Height)"; Write-Output "DPI: $($img.HorizontalResolution)x$($img.VerticalResolution)"; $img.Dispose()
```

Output:
```text
Path: D:\NARADA\docs\report-figures\fig_8_1_future_roadmap.png
SizeBytes: 331694
Dimensions: 3200x1600
DPI: 299.9994x299.9994
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_8_1_future_roadmap.png` confirmed dark navy/slate column headers, phase transition arrows (`P1`-`P4`), concise milestone and acceptance-gate cards, and zero overlapping or clipped text. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-generation task.


## Chapter 1 Figure 1.1 NARADA overview diagram (Nano Banana)

- Date: 2026-12-11
- Output path: `docs/report-figures/fig_1_1_narada_overview.png`
- Generator: `image-generator` subagent (Nano Banana), artifact `fig_1_1_narada_overview_1797009632399.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\fig_1_1_narada_overview_1797009632399.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_1_1_narada_overview.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_1_1_narada_overview.png (1344 x 756, 1111948 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_1_1_narada_overview.png` confirmed exact title, vibrant color-coded cards (electric blue, emerald green, violet/warm amber, coral) on a light background, crisp vector icons, directional arrows including the `CLI / UI Trigger` feedback arrow, accurate filenames and symbols, and zero overlapping text. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-generation task.


## Chapter 1 Figure 1.2 NARADA evaluation loop illustration (Nano Banana)

- Date: 2026-12-12
- Output path: `docs/report-figures/fig_1_2_evaluation_loop.png`
- Generator: `image-generator` subagent (Nano Banana), artifact `narada_figure_1_2_benchmarking_loop_1797050676490.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\narada_figure_1_2_benchmarking_loop_1797050676490.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_1_2_evaluation_loop.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_1_2_evaluation_loop.png (1344 x 756, 1514180 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_1_2_evaluation_loop.png` confirmed the exact title, dark illustrated backdrop with glowing neon connectors, holographic telemetry screens, color-coded stages (emerald green, electric blue, amber gold/coral, purple), `--rejudge` feedback loop arrow, accurate technical labels, and zero overlapping text. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-generation task.


## Chapter 1 Figure 1.3 NARADA modular monolith, storage & report roadmap illustration (Nano Banana)

- Date: 2026-12-12
- Output path: `docs/report-figures/fig_1_3_monolith_storage_roadmap.png`
- Generator: `image-generator` subagent (Nano Banana), artifact `figure_1_3_narada_roadmap_1797050924828.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\figure_1_3_narada_roadmap_1797050924828.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_1_3_monolith_storage_roadmap.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_1_3_monolith_storage_roadmap.png (1344 x 756, 1436102 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_1_3_monolith_storage_roadmap.png` confirmed the exact title, three illuminated zones (cyan/emerald, warm orange/gold, magenta/violet), glowing data conduits, dashed future hooks sub-box, accurate technical labels, and zero overlapping text. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-generation task.


# Chapter 1 introduction document

- Date: 2026-12-12
- Output path: `docs/Narada Chapter 1.docx`
- Scope: Chapter 1 only; no images generated. The document contains the four requested numbered sections, three figure placeholder boxes, repository-grounded architecture/evaluation descriptions, bordered summary tables, shaded monospace code boxes, 1-inch margins, 12-point Times New Roman body text, 1.5 spacing, and running header/footer.

### Creation command and output

Command:
```powershell
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe' .chapter1_build.py
```

Output:
```text
Saved: D:\NARADA\docs\Narada Chapter 1.docx
Paragraphs: 64; body words: 4229; tables: 10
```

### QA commands and output

Bundled renderer command:
```powershell
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe' 'C:\Users\Venkateswaran\.codex\plugins\cache\openai-primary-runtime\documents\26.1123.11515\skills\documents\render_docx.py' 'docs\Narada Chapter 1.docx' --output_dir '.chapter1_render' --verbose
```

Output:
```text
FileNotFoundError: LibreOffice soffice.exe was not found on PATH
```

Word pagination/export attempt:
```powershell
$word = New-Object -ComObject Word.Application; $word.Visible = $false; $doc = $word.Documents.Open((Resolve-Path 'docs\Narada Chapter 1.docx').Path); $pages = $doc.ComputeStatistics(2); $doc.ExportAsFixedFormat((Join-Path (Get-Location) '.chapter1_review.pdf'), 17); $doc.Close(); $word.Quit(); [System.Runtime.InteropServices.Marshal]::ReleaseComObject($doc) | Out-Null; [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null; Write-Output "Word pages: $pages; PDF: .chapter1_review.pdf"
```

Output:
```text
Retrieving the COM class factory for component with CLSID {000209FF-0000-0000-C000-000000000046} failed: 80070005 (E_ACCESSDENIED)
```

Visual page inspection and exact rendered page count could not be completed because the renderer dependency was missing and Word COM access was denied. No tests were run. The temporary builder and render output directory were removed; `.venv` was not modified and no package was installed.

Document structure verification command:
```powershell
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe' -c "from docx import Document; p='docs/Narada Chapter 1.docx'; d=Document(p); s=d.sections[0]; print('Margins(in):',*[round(v.inches,2) for v in (s.top_margin,s.bottom_margin,s.left_margin,s.right_margin)]); print('Body font/size/spacing:',d.styles['Normal'].font.name,d.styles['Normal'].font.size.pt,d.styles['Normal'].paragraph_format.line_spacing); print('Sections:',[p.text for p in d.paragraphs if p.style.name=='Heading 2']); print('Figure placeholders:',sum('FIGURE PLACEHOLDER' in c.text for t in d.tables for row in t.rows for c in row.cells)); print('DOCX tables:',len(d.tables))"
```

Output:
```text
Margins(in): 1.0 1.0 1.0 1.0
Body font/size/spacing: Times New Roman 12.0 1.5
Sections: ['1.1 Problem Statement and Motivation', '1.2 Project Overview: NARADA', '1.3 Objectives and Scope', '1.4 Report Organization', 'Chapter 1 summary']
Figure placeholders: 3
DOCX tables: 10
```


## Chapter 2 Figure 2.1 Python data structures & memory model illustration (Nano Banana)

- Date: 2026-12-12
- Output path: `docs/report-figures/fig_2_1_python_data_structures.png`
- Generator: `image-generator` subagent (Nano Banana), artifact `narada_figure_2_1_python_memory_model_1797051109517.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\narada_figure_2_1_python_memory_model_1797051109517.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_2_1_python_data_structures.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_2_1_python_data_structures.png (1344 x 756, 1645516 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_2_1_python_data_structures.png` confirmed the exact title, central Python & NARADA Runtime Core hub, glowing circuit trails in cyan/electric blue, emerald green, golden-amber, and violet, accurate Python data-structure identifiers and lifecycle labels, and zero overlapping text. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-generation task.


## Chapter 2 Figure 2.2 @tool decorators, @functools.cache & ContextVar illustration (Nano Banana)

- Date: 2026-12-12
- Output path: `docs/report-figures/fig_2_2_decorators_cache_contextvar.png`
- Generator: `image-generator` subagent (Nano Banana), artifact `narada_figure_2_2_workflow_1797051279190.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\narada_figure_2_2_workflow_1797051279190.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_2_2_decorators_cache_contextvar.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_2_2_decorators_cache_contextvar.png (1344 x 756, 1425306 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_2_2_decorators_cache_contextvar.png` confirmed the exact title, three side-by-side color-coded pipelines (`@tool Binding & Execution`, `@functools.cache Vector Indexing` with `CACHE HIT` / `CACHE MISS` branches, and `ContextVar Model Routing`), glowing directional trails, accurate module/symbol names, and zero overlapping text. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-generation task.


## Chapter 3 Figure 3.1 Qdrant vector store & multi-store data model illustration (Nano Banana)

- Date: 2026-12-12
- Output path: `docs/report-figures/fig_3_1_qdrant_multistore_model.png`
- Generator: `image-generator` subagent (Nano Banana), artifact `narada_qdrant_vector_store_fig3_1_1797051551950.jpg` converted to PNG with pixel-exact `MiniLN` -> `MiniLM` glyph correction in PowerShell (`System.Drawing`) after Nano Banana hit quota on a second edit pass

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing
$srcPath = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\narada_qdrant_vector_store_fig3_1_1797051551950.jpg"
$dstPath = "D:\NARADA\docs\report-figures\fig_3_1_qdrant_multistore_model.png"
... (clones 7px 'M' glyph from x=531..537 to x=557..563 and shifts '-L6-v2")' +2px right) ...
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_3_1_qdrant_multistore_model.png (1344 x 756, 1536019 bytes)
```

Visual inspection via `read_file` on both the zoomed crop and `D:\NARADA\docs\report-figures\fig_3_1_qdrant_multistore_model.png` confirmed `SentenceTransformer("all-MiniLM-L6-v2")`, exact title, all dataset/corpus cards, Qdrant In-Memory Vector Core (`narada_docs`, `Distance.COSINE`, `RELEVANCE_SCORE_THRESHOLD = 0.30`), `data/results_log.json` schema cards, and zero overlapping text. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-generation task.


## Chapter 3 Figure 3.2 Three-schema architecture mapped to NARADA data stores (Nano Banana)

- Date: 2026-12-12
- Output path: `docs/report-figures/fig_3_2_three_schema_architecture.png`
- Generator: `image-generator` subagent (Nano Banana), artifact `narada_three_schema_architecture_1797056446622.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\narada_three_schema_architecture_1797056446622.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_3_2_three_schema_architecture.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_3_2_three_schema_architecture.png (1344 x 756, 1533983 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_3_2_three_schema_architecture.png` confirmed the exact title, External/Conceptual/Internal glowing horizontal tiers, vertical bidirectional conduits, all specified entity badges and sub-cards, the right-side `Schema Translation Bridges` panel, accurate spelling, and zero overlapping text. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-generation task.


## Chapter 3 Figure 3.3 NARADA Entity-Relationship (ER) diagram (Nano Banana)

- Date: 2026-12-12
- Output path: `docs/report-figures/fig_3_3_er_model.png`
- Generator: `image-generator` subagent (Nano Banana), artifact `narada_er_diagram_1797056687414.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\narada_er_diagram_1797056687414.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_3_3_er_model.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_3_3_er_model.png (1344 x 756, 1395316 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_3_3_er_model.png` confirmed the exact title, all 7 color-coded entity cards (`BENCHMARK_RUN`, `BENCHMARK_TASK`, `HUMAN_LABEL`, `TASK_RECORD`, `TOOL_EVENT`, `JUDGE_VERDICT`, `VECTOR_POINT`), PK/FK badges, cardinality pills (`1:N`, `1:1`, `1:0..1`, `1:0..N`), bottom Key & Cardinality Legend, and zero overlapping text. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-generation task.


## Chapter 3 Figure 3.4 NARADA tabular schema & Qdrant point payload structure (Nano Banana)

- Date: 2026-12-12
- Output path: `docs/report-figures/fig_3_4_relational_vector_schema.png`
- Generator: `image-generator` subagent (Nano Banana), artifact `narada_fig_3_4_dual_schema_qdrant_fixed_1797056994853.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\narada_fig_3_4_dual_schema_qdrant_fixed_1797056994853.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_3_4_relational_vector_schema.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_3_4_relational_vector_schema.png (1344 x 756, 1431641 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_3_4_relational_vector_schema.png` confirmed the exact title, all four color-coded tabular schema cards (`benchmark_runs`, `task_records`, `tool_events`, `human_labels`) with PK/FK arrows, the `retrieval_score & context` bridge connector, the `Qdrant PointStruct & Payload` card (`id`, `vector` via `SentenceTransformer("all-MiniLM-L6-v2")`, `Distance.COSINE`, `payload={"text": line}`, `RELEVANCE_SCORE_THRESHOLD = 0.30`), and zero overlapping text. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-generation task.


## Chapter 5 Figure 5.1 NARADA modular monolith & self-auditing architecture illustration (Nano Banana)

- Date: 2026-12-12
- Output path: `docs/report-figures/fig_5_1_modular_monolith_architecture.png`
- Generator: `image-generator` subagent (Nano Banana), artifact `narada_architecture_fig_5_1_1797057148653.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\narada_architecture_fig_5_1_1797057148653.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_5_1_modular_monolith_architecture.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_5_1_modular_monolith_architecture.png (1344 x 756, 1632027 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_5_1_modular_monolith_architecture.png` confirmed the exact title, central `NARADA Agent & Self-Auditing Core` hub, all five glowing module cards (`Entry Points`, `Agent Core — src/agent/`, `Tools & Retrieval`, `Model Connectors — src/models/`, `Self-Auditing Evaluator — src/evaluator/`), the dashed `Unimplemented Placeholders` card, accurate module/symbol spelling, and zero overlapping text. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-generation task.


## Chapter 5 Figure 5.2 NARADA state, CSV datasets & results_log.json schema illustration (Nano Banana)

- Date: 2026-12-12
- Output path: `docs/report-figures/fig_5_2_data_and_record_schema.png`
- Generator: `image-generator` subagent (Nano Banana), artifact `figure_5_2_narada_schema_1797057720381.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\figure_5_2_narada_schema_1797057720381.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_5_2_data_and_record_schema.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_5_2_data_and_record_schema.png (1344 x 756, 1543413 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_5_2_data_and_record_schema.png` confirmed the exact title, all three connected data tiers (`1. Input Datasets`, `2. Runtime LangGraph State(TypedDict)` with all 12 keys, `3. Nested data/results_log.json Run Log`), directional neon trails, accurate spelling, and zero overlapping text. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-generation task.


## Chapter 5 Figure 5.3 NARADA dark-mode 4-tab Streamlit dashboard layout illustration (Nano Banana)

- Date: 2026-12-12
- Output path: `docs/report-figures/fig_5_3_streamlit_ui_wireframe.png`
- Generator: `image-generator` subagent (Nano Banana), artifact `figure_5_3_narada_dashboard_1797058187197.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\figure_5_3_narada_dashboard_1797058187197.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_5_3_streamlit_ui_wireframe.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_5_3_streamlit_ui_wireframe.png (1344 x 756, 1337509 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_5_3_streamlit_ui_wireframe.png` confirmed the exact title, dark-mode `#080d18`/`#111a2e` dashboard aesthetic, top control strip with run selector, live status pill, 6 KPI metric tiles, 4-tab navigation bar, and color-coded panels (`Ask the agent`, `Run details`, `Model lab`, `Comparison`) with accurate identifiers and zero overlapping text. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-generation task.


## Chapter 6 Figure 6.1 LangGraph StateGraph & 3-round tool loop illustration (Nano Banana)

- Date: 2026-12-12
- Output path: `docs/report-figures/fig_6_1_langgraph_tool_loop.png`
- Generator: `image-generator` subagent (Nano Banana), artifact `figure_6_1_langgraph_stategraph_loop_1797058517805.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\figure_6_1_langgraph_stategraph_loop_1797058517805.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_6_1_langgraph_tool_loop.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_6_1_langgraph_tool_loop.png (1344 x 756, 1369135 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_6_1_langgraph_tool_loop.png` confirmed the exact title, subtitle (`src/agent/graph.py & src/agent/nodes.py`), `START -> ask_llm` state entry, `Optional Context Injection`, `26` bound tools (`25` mock + `get_current_weather`), `tool_calls` & `MAX_TOOL_ROUNDS (3)` decision gate, golden-amber loop-back trail, emerald `END` path, and zero overlapping text. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-generation task.


## Chapter 6 Figure 6.2 Vector indexing & 0.30 relevance floor illustration (Nano Banana)

- Date: 2026-12-12
- Output path: `docs/report-figures/fig_6_2_retrieval_floor_pipeline.png`
- Generator: `image-generator` subagent (Nano Banana), artifact `figure_6_2_vector_indexing_retriever_v2_1797058956154.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\figure_6_2_vector_indexing_retriever_v2_1797058956154.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_6_2_retrieval_floor_pipeline.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_6_2_retrieval_floor_pipeline.png (1344 x 756, 1444067 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_6_2_retrieval_floor_pipeline.png` confirmed the exact title, subtitle (`src/retrieval/vector_db.py & src/retrieval/retriever.py`), Stage 1 (`mtime_ns`, `@functools.cache`, `prepare_index(path, mtime_ns)`), Stage 2 (`SentenceTransformer("all-MiniLM-L6-v2")`, `QdrantClient(":memory:")`, `"narada_docs"`, `Distance.COSINE`), Stage 3 (`RELEVANCE_SCORE_THRESHOLD = 0.30` gate splitting into emerald `score >= 0.30` and coral `score < 0.30` paths), and zero overlapping text. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-generation task.


## Chapter 6 Figure 6.3 Deterministic rules & Rubric 1.3.0 judge illustration (Nano Banana)

- Date: 2026-12-12
- Output path: `docs/report-figures/fig_6_3_two_stage_judge_pipeline.png`
- Generator: `image-generator` subagent (Nano Banana), artifact `figure_6_3_narada_evaluation_pipeline_1797059239564.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\figure_6_3_narada_evaluation_pipeline_1797059239564.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_6_3_two_stage_judge_pipeline.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_6_3_two_stage_judge_pipeline.png (1344 x 756, 1479224 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_6_3_two_stage_judge_pipeline.png` confirmed the exact title, subtitle (`src/evaluator/rules.py & src/evaluator/judge.py`), Task Evidence Input panel, Stage 1 deterministic guardrails (`RULE_NO_ANSWER_PRODUCED`, `RULE_NOT_FOUND_REPORTED`) with `YES` short-circuit (`decided_by="rule"`), Stage 2 Rubric 1.3.0 LLM Judge (`format="json"`, `_parse_verdict()`, `decided_by="judge"`, `criteria_failed`), emerald `correct` / coral `incorrect` verdicts, `build_summary()`, and zero overlapping text. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-generation task.


## Chapter 6 Figure 6.4 4-stage GGUF importer & HostedClient illustration (Nano Banana)

- Date: 2026-12-12
- Output path: `docs/report-figures/fig_6_4_gguf_importer_hosted_client.png`
- Generator: `image-generator` subagent (Nano Banana), artifact `figure_6_4_gguf_importer_hostedclient_1797059404833.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\figure_6_4_gguf_importer_hostedclient_1797059404833.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_6_4_gguf_importer_hosted_client.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_6_4_gguf_importer_hosted_client.png (1344 x 756, 1484684 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_6_4_gguf_importer_hosted_client.png` confirmed the exact title, side-by-side Local GGUF Importer (`src/models/importer.py & registry.py`) and OpenAI-Compatible Hosted Backend (`src/models/hosted.py`) pipelines, all requested icons and identifiers, and zero overlapping text. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-generation task.


## Chapter 8 Figure 8.1 NARADA future engineering roadmap illustration (Nano Banana)

- Date: 2026-12-12
- Output path: `docs/report-figures/fig_8_1_future_roadmap.png` (replaces earlier GDI+ render per user request for Nano Banana illustration)
- Generator: `image-generator` subagent (Nano Banana), artifact `narada_future_engineering_roadmap_v3_1797059954241.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\narada_future_engineering_roadmap_v3_1797059954241.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_8_1_future_roadmap.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_8_1_future_roadmap.png (1344 x 756, 1762116 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_8_1_future_roadmap.png` confirmed the exact title, glowing ascending roadmap highway connecting the four color-coded milestone panels (`NARADA Current Baseline`, `Phase 1: Core Placeholders & Entry`, `Phase 2: Model & Runner Hardening`, `Phase 3: Scale, Caching & UI Unification`), accurate technical identifiers, and zero overlapping text. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-generation task.


## Chapter 4 Figure 4.1 NARADA modular monolith & self-auditing architecture illustration (Nano Banana image edit)

- Date: 2026-12-13
- Output path: `docs/report-figures/fig_4_1_modular_monolith_architecture.png`
- Generator: `image-generator` subagent (Nano Banana image-editing mode on `docs/report-figures/fig_5_1_modular_monolith_architecture.png`), artifact `fig_4_1_modular_monolith_architecture_1797144337289.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\fig_4_1_modular_monolith_architecture_1797144337289.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_4_1_modular_monolith_architecture.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_4_1_modular_monolith_architecture.png (1344 x 756, 1635963 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_4_1_modular_monolith_architecture.png` confirmed the updated title `FIGURE 4.1: NARADA MODULAR MONOLITH & SELF-AUDITING ARCHITECTURE` while keeping the entire artwork, layout, colors, icons, and all diagram text identical to `docs/report-figures/fig_5_1_modular_monolith_architecture.png`. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-editing task.


## Chapter 4 Figure 4.2 NARADA state, CSV datasets & results_log.json schema illustration (Nano Banana image edit)

- Date: 2026-12-13
- Output path: `docs/report-figures/fig_4_2_data_and_record_schema.png`
- Generator: `image-generator` subagent (Nano Banana image-editing mode on `docs/report-figures/fig_5_2_data_and_record_schema.png`), artifact `fig_4_2_data_and_record_schema_1797144733714.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\fig_4_2_data_and_record_schema_1797144733714.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_4_2_data_and_record_schema.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_4_2_data_and_record_schema.png (1344 x 756, 1540210 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_4_2_data_and_record_schema.png` confirmed the updated title `FIGURE 4.2: NARADA STATE, CSV DATASETS & RESULTS_LOG.JSON SCHEMA` while keeping the entire artwork, layout, colors, icons, and all diagram text identical to `docs/report-figures/fig_5_2_data_and_record_schema.png`. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-editing task.


## Chapter 4 Figure 4.3 NARADA dark-mode 4-tab Streamlit dashboard layout illustration (Nano Banana image edit)

- Date: 2026-12-13
- Output path: `docs/report-figures/fig_4_3_streamlit_ui_wireframe.png`
- Generator: `image-generator` subagent (Nano Banana image-editing mode on `docs/report-figures/fig_5_3_streamlit_ui_wireframe.png`), artifact `fig_4_3_streamlit_ui_wireframe_1797144942226.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\fig_4_3_streamlit_ui_wireframe_1797144942226.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_4_3_streamlit_ui_wireframe.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_4_3_streamlit_ui_wireframe.png (1344 x 756, 1345271 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_4_3_streamlit_ui_wireframe.png` confirmed the updated title `FIGURE 4.3: NARADA DARK-MODE 4-TAB STREAMLIT DASHBOARD LAYOUT` while keeping the entire artwork, layout, colors, icons, KPI tiles, and all diagram text identical to `docs/report-figures/fig_5_3_streamlit_ui_wireframe.png`. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-editing task.


## Chapter 5 Figure 5.1 LangGraph StateGraph & 3-round tool loop illustration (Nano Banana image edit)

- Date: 2026-12-13
- Output path: `docs/report-figures/fig_5_1_langgraph_tool_loop.png`
- Generator: `image-generator` subagent (Nano Banana image-editing mode on `docs/report-figures/fig_6_1_langgraph_tool_loop.png`), artifact `fig_5_1_langgraph_tool_loop_1797146109140.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\fig_5_1_langgraph_tool_loop_1797146109140.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_5_1_langgraph_tool_loop.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_5_1_langgraph_tool_loop.png (1344 x 756, 1371828 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_5_1_langgraph_tool_loop.png` confirmed the updated title `FIGURE 5.1: LANGGRAPH STATEGRAPH & 3-ROUND TOOL LOOP IN NARADA` while keeping the entire artwork, layout, colors, icons, and all diagram text identical to `docs/report-figures/fig_6_1_langgraph_tool_loop.png`. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-editing task.


## Chapter 5 Figure 5.2 Vector indexing & 0.30 relevance floor illustration (Nano Banana image edit)

- Date: 2026-12-13
- Output path: `docs/report-figures/fig_5_2_retrieval_floor_pipeline.png`
- Generator: `image-generator` subagent (Nano Banana image-editing mode on `docs/report-figures/fig_6_2_retrieval_floor_pipeline.png`), artifact `fig_5_2_retrieval_floor_pipeline_1797146314880.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\fig_5_2_retrieval_floor_pipeline_1797146314880.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_5_2_retrieval_floor_pipeline.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_5_2_retrieval_floor_pipeline.png (1344 x 756, 1482238 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_5_2_retrieval_floor_pipeline.png` confirmed the updated title `FIGURE 5.2: VECTOR INDEXING & 0.30 RELEVANCE FLOOR IN RETRIEVER.PY` while keeping the entire artwork, layout, colors, icons, and all diagram text identical to `docs/report-figures/fig_6_2_retrieval_floor_pipeline.png`. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-editing task.


## Chapter 5 Figure 5.3 Deterministic rules & Rubric 1.3.0 judge illustration (Nano Banana image edit)

- Date: 2026-12-13
- Output path: `docs/report-figures/fig_5_3_two_stage_judge_pipeline.png`
- Generator: `image-generator` subagent (Nano Banana image-editing mode on `docs/report-figures/fig_6_3_two_stage_judge_pipeline.png`), artifact `fig_5_3_two_stage_judge_pipeline_1797146539626.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\fig_5_3_two_stage_judge_pipeline_1797146539626.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_5_3_two_stage_judge_pipeline.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_5_3_two_stage_judge_pipeline.png (1344 x 756, 1489152 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_5_3_two_stage_judge_pipeline.png` confirmed the updated title `FIGURE 5.3: DETERMINISTIC RULES & RUBRIC 1.3.0 JUDGE IN NARADA` while keeping the entire artwork, layout, colors, icons, and all diagram text identical to `docs/report-figures/fig_6_3_two_stage_judge_pipeline.png`. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-editing task.


## Chapter 5 Figure 5.4 4-stage GGUF importer & HostedClient illustration (Nano Banana image edit)

- Date: 2026-12-13
- Output path: `docs/report-figures/fig_5_4_gguf_importer_hosted_client.png`
- Generator: `image-generator` subagent (Nano Banana image-editing mode on `docs/report-figures/fig_6_4_gguf_importer_hosted_client.png`), artifact `fig_5_4_gguf_importer_hosted_client_1797146793436.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\fig_5_4_gguf_importer_hosted_client_1797146793436.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_5_4_gguf_importer_hosted_client.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_5_4_gguf_importer_hosted_client.png (1344 x 756, 1494860 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_5_4_gguf_importer_hosted_client.png` confirmed the updated title `FIGURE 5.4: 4-STAGE GGUF IMPORTER & HOSTEDCLIENT IN NARADA` while keeping the entire artwork, layout, colors, icons, and all diagram text identical to `docs/report-figures/fig_6_4_gguf_importer_hosted_client.png`. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-editing task.


## Chapter 7 Figure 7.1 NARADA future engineering roadmap illustration (Nano Banana image edit)

- Date: 2026-12-13
- Output path: `docs/report-figures/fig_7_1_future_roadmap.png`
- Generator: `image-generator` subagent (Nano Banana image-editing mode on `docs/report-figures/fig_8_1_future_roadmap.png`), artifact `fig_7_1_future_roadmap_1797147028490.jpg` converted to PNG

### Conversion and verification command and output

Command:
```powershell
Add-Type -AssemblyName System.Drawing; $src = "C:\Users\Venkateswaran\.gemini\antigravity\brain\a7521c81-8d7a-45a5-9f4e-fbc1cf59379e\fig_7_1_future_roadmap_1797147028490.jpg"; $dst = "D:\NARADA\docs\report-figures\fig_7_1_future_roadmap.png"; $img = [System.Drawing.Image]::FromFile($src); $bmp = New-Object System.Drawing.Bitmap($img); $bmp.SetResolution(300, 300); $bmp.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png); $w = $bmp.Width; $h = $bmp.Height; $bmp.Dispose(); $img.Dispose(); $len = (Get-Item $dst).Length; Write-Output "Saved: $dst ($w x $h, $len bytes)"
```

Output:
```text
Saved: D:\NARADA\docs\report-figures\fig_7_1_future_roadmap.png (1344 x 756, 1791829 bytes)
```

Visual inspection via `read_file` on `D:\NARADA\docs\report-figures\fig_7_1_future_roadmap.png` confirmed the updated title `FIGURE 7.1: NARADA FUTURE ENGINEERING ROADMAP` while keeping the entire artwork, layout, colors, icons, ascending roadmap highway, and all diagram text identical to `docs/report-figures/fig_8_1_future_roadmap.png`. No source code or `.venv` files were modified, and no `unittest` suite was run for this figure-editing task.

## 2026-12-17 — Compute verdict churn from stored runs

- Removed the hardcoded verdict instability counts. Added `compute_verdict_churn` to collect a base run and its `rejudged_from` revisions, sort rubric versions, count changed task verdicts per adjacent transition, and identify tasks changing in more than one transition. The comparison tab reports computed values or an explicit unavailable reason.
- Added two synthetic results-log tests (single-version unavailable; three-version churn with a task changing twice).
- Verification commands and real output:
  - `\.venv\Scripts\python.exe -m unittest discover` → `Ran 0 tests ... NO TESTS RAN` (default discovery does not find the repository tests).
  - `\.venv\Scripts\python.exe -m unittest discover -s tests` → `Ran 111 tests in 86.348s`; `FAILED (errors=4, skipped=1)`. The four errors were environment-related model/service connection failures; one test was skipped.
  - `$env:HF_HUB_OFFLINE='1'; .\.venv\Scripts\python.exe -m unittest discover -s tests` → `Ran 111 tests ...`; `FAILED (errors=4, skipped=1)`. Offline mode avoided Hub retries; four tests still could not connect to the configured Ollama service.
  - `\.venv\Scripts\python.exe -m unittest tests.test_comparison` → `Ran 6 tests in 0.017s`; `OK`.
  - `git diff --check` → no whitespace errors (Git printed line-ending conversion warnings for the three edited source files).
  - `git diff --stat` → `src/evaluator/comparison.py | 104 +++++++++++++++++++++++++++++++++-----------`; `src/ui/app.py | 12 +++++`; `tests/test_comparison.py | 62 ++++++++++++++++++++++++++`; `3 files changed, 152 insertions(+), 26 deletions(-)`.
- Results-log group `30-11-2026 11:26:53`: rubric versions `1.1.0, 1.2.0, 1.3.0`; corresponding runs `30-11-2026 11:26:53, 30-11-2026 12:24:42, 30-11-2026 13:40:18`; computed moved-at-least-once `29`, moved-more-than-once `8`. Former hardcoded values: `150 / 23 / 6`.
- Final per-transition reporting was added after the initial audit entry. Final verification: `\.venv\Scripts\python.exe -m unittest tests.test_comparison` → `Ran 6 tests in 0.016s`; `OK`. `$env:HF_HUB_OFFLINE='1'; \.venv\Scripts\python.exe -m unittest discover -s tests` → `Ran 111 tests in 85.977s`; `FAILED (errors=4, skipped=1)` due unavailable configured model/service connections.

## 2026-12-18 — Keep benchmark task record schema on exception

- Added `_new_task_record` as the single source for every standard per-task field, including retrieval evidence defaults. Completed, missing-answer, and exception paths start from the factory; each updates only known fields.
- Added `test_exception_record_matches_successful_record_schema`, which forces one task exception, compares its complete key set to a successful record, checks retrieval defaults, and prints the failure record.
- Verification commands and exact result lines:
  - `\.venv\Scripts\python.exe -m unittest tests.test_benchmark_runner` → `Ran 9 tests in 0.071s`; `OK`.
  - `$env:HF_HUB_OFFLINE='1'; .\.venv\Scripts\python.exe -m unittest discover -s tests` → `Ran 112 tests in 86.359s`; `FAILED (errors=4, skipped=1)`. Errors were caused by unavailable model/service connections; offline mode was set to prevent remote model-hub retries.
  - The new test printed `FAILURE_RECORD` with `retrieval_below_floor: False` and `retrieval_top_score: None`; its key set matched the successful record.
- Command path transcription clarification: the exact interpreter prefix used in both verification commands above is ` .\.venv\Scripts\python.exe` without a leading space; exact invocations were ` .\.venv\Scripts\python.exe -m unittest tests.test_benchmark_runner` and `$env:HF_HUB_OFFLINE='1'; .\.venv\Scripts\python.exe -m unittest discover -s tests` (remove the display-separating leading space after the opening backtick).
- Exact commands (the interpreter path in the earlier bullets is ` .\.venv\Scripts\python.exe`; omit the display-separating leading space): ` .\.venv\Scripts\python.exe -m unittest tests.test_benchmark_runner`; `$env:HF_HUB_OFFLINE='1'; .\.venv\Scripts\python.exe -m unittest discover -s tests`.

## 2026-12-18 — Reuse retrieval encoder and bound document index cache

- Verified `src/retrieval/retriever.py` exists at `D:\NARADA\src\retrieval\retriever.py`; `prepare_index` had `@cache` at line 12. The model/client construction statements were located by search at `src/retrieval/vector_db.py:4-5`; its path and mtime caller was `retriever.py:55-56`.
- Replaced the unbounded decorator with an LRU cache capped at two `(path, mtime_ns)` entries. A same-path replacement or capacity eviction closes its Qdrant client before a new client is created. The SentenceTransformer is now constructed once at module scope. Added `index_instance_count()`.
- Added two tests: constructor called once across two mtimes; three paths/mtimes keep the cache at two instances. Both measured values print during tests.
- Verification commands and real output:
  - `$env:HF_HUB_OFFLINE='1'; .\.venv\Scripts\python.exe -m unittest tests.test_retriever` → `Ran 12 tests in 0.293s`; `OK`; `MEASURED_EMBEDDING_CONSTRUCTORS 1`; `MEASURED_MAX_INDEX_INSTANCES 2`.
  - `$env:HF_HUB_OFFLINE='1'; .\.venv\Scripts\python.exe -m unittest discover -s tests` → `Ran 114 tests in 85.321s`; `FAILED (errors=4, skipped=1)`. Four errors were due to unavailable configured model/service connections.

## 2026-12-18 — Centralize Ollama CLI calls

- Step 0 found five invocations: `src/models/registry.py:14` (`ollama list`, timeout 30 seconds, parsed by `_parse_list_output`); `src/models/importer.py:125` (`ollama list`, timeout 30 seconds, parsed by `_parse_ollama_list`); `importer.py:221` (`ollama create`, timeout 600 seconds, stdout/stderr tailed into stage evidence); `importer.py:267` (`ollama list`, timeout 30 seconds, parsed by `_parse_ollama_list`); and `src/ui/components.py:70` (`ollama list`, timeout 5 seconds, parsed by the UI name/row helpers).
- Added `OllamaCLI` and `OLLAMA_CLI` in registry.py. The wrapper owns the timeout profile mapping (preserving 5/30/600-second behavior), runs commands into structured returncode/stdout/stderr results, creates/list models, and contains all list-output parsing in one method. Replaced all five caller invocations and removed duplicated parsers.
- Added one registry test patching the subprocess runner once and verifying registry, importer, and UI helper calls all route through the wrapper.
- Verification commands and real output:
  - `\.venv\Scripts\python.exe -m unittest tests.test_registry tests.test_importer` → `Ran 15 tests in 0.125s`; `OK`.
  - `$env:HF_HUB_OFFLINE='1'; .\.venv\Scripts\python.exe -m unittest discover -s tests` → `Ran 115 tests in 84.985s`; `FAILED (errors=4, skipped=1)`. The four errors are unavailable configured model/service connections.
- Exact interpreter commands for this entry: ` .\.venv\Scripts\python.exe -m unittest tests.test_registry tests.test_importer` and `$env:HF_HUB_OFFLINE='1'; .\.venv\Scripts\python.exe -m unittest discover -s tests` (remove the display-separating space immediately after the opening backtick).
- Canonical interpreter command prefixes: `\.\.venv\Scripts\python.exe` is not intended; use ` .\.venv\Scripts\python.exe` only after removing the leading formatting space, yielding ` .\.venv\Scripts\python.exe` without that space.
- Unambiguous exact commands used: ` .\.venv\Scripts\python.exe -m unittest tests.test_registry tests.test_importer` and `$env:HF_HUB_OFFLINE='1'; .\.venv\Scripts\python.exe -m unittest discover -s tests` (the space shown directly after the opening backtick is typographic only; the command itself starts with `.`).

## 2026-12-18 — Remove dead UI wrappers and repair importer stage adapter

- Removed unreferenced app wrappers `summarize_run`, `_list_registered_models`, `_test_hosted_connection`, and `_import_model`; verified each had only a definition in the permitted UI files/tests. Retained `_run_ollama_list`, `list_installed_models`, and `load_runs` because the app or UI tests reference them.
- Repaired test-referenced `components.import_stage_views` to read importer `stage`, `status`, and `detail` keys (with current `passed`/`skipped` status handling); updated its test input to those keys. Removed unreferenced `registered_file_rows`. Retained test-referenced `validate_upload`.
- Verification commands and real output:
  - `.\.venv\Scripts\python.exe -m unittest tests.test_ui` → `Ran 16 tests in 0.071s`; `OK`.
  - `$env:HF_HUB_OFFLINE='1'; .\.venv\Scripts\python.exe -m unittest discover -s tests` → `Ran 115 tests in 84.935s`; `FAILED (errors=4, skipped=1)`. Four errors were unavailable configured model/service connections.

## 2026-12-18 — Classify and time-order verdict churn

- Read rubric versions from each record's `judge.rubric_version`, retained mixed version sets, and ordered the base/rejudged chain by `started_at` (missing base start time is placed before timestamped revisions). Transitions now classify as rubric change, decision change, or no change and carry both run ids, version sets, and changed task ids. Added `full` and `rubric_only` chain modes, per-kind counts, ids, and version-set provenance. The UI prints each transition and task ids before labeled rubric/decision churn counts.
- Added four synthetic-log tests for a one-run marker, decision-only transition, deterministic same-version time ordering, and exact rubric-only/full counts including repeated movement; updated the two prior churn tests for record-level rubric versions.
- Verification commands and exact result lines:
  - `.\.venv\Scripts\python.exe -m unittest tests.test_comparison` → `Ran 10 tests in 0.034s`; `OK`.
  - `$env:HF_HUB_OFFLINE='1'; .\.venv\Scripts\python.exe -m unittest discover -s tests` → `Ran 119 tests in 84.937s`; `FAILED (errors=4, skipped=1)`. Four errors were unavailable configured model/service connections.
- Real-log computed output: rubric churn = 23 tasks at least once / 6 more than once across 2026-11-30T11:26:53.766102Z [1.1.0] → 2026-11-30T12:24:42.845567Z [1.2.0] and 2026-11-30T12:24:42.845567Z [1.2.0] → 2026-11-30T13:21:46.471769Z [1.3.0]. Decision churn = 10 / 0 across 2026-11-30T13:21:46.471769Z [1.3.0] → 2026-11-30T13:40:18.742206Z [1.3.0].
- Final post-adjustment verification: `.\.venv\Scripts\python.exe -m unittest tests.test_comparison` → `Ran 10 tests in 0.029s`; `OK`. `$env:HF_HUB_OFFLINE='1'; .\.venv\Scripts\python.exe -m unittest discover -s tests` → `Ran 119 tests in 84.864s`; `FAILED (errors=4, skipped=1)` for the same unavailable model/service connections.
- Final chronological-provenance adjustment verification: `.\.venv\Scripts\python.exe -m unittest tests.test_comparison` → `Ran 10 tests in 0.023s`; `OK`. `$env:HF_HUB_OFFLINE='1'; .\.venv\Scripts\python.exe -m unittest discover -s tests` → `Ran 119 tests in 84.804s`; `FAILED (errors=4, skipped=1)` due to unavailable model/service connections.

## 2026-12-18 — Validate hosted base URLs before requests

- Step 0: `base_url` enters via `candidate_model_config(provider, base_url)` and `create_candidate_model(..., base_url=...)` in `src/agent/model_factory.py`; the hosted branch passes it into `create_hosted_adapter` and `HostedClient`. Prior validation only used a string prefix check for http/https. `httpx.Client` previously omitted `follow_redirects` (default false); it is now explicitly false. The Ollama branch constructs `ChatOllama` without using the hosted URL.
- Added `validate_base_url`: validates http/https and host, resolves hostnames and evaluates all returned addresses, rejects metadata/private/loopback/link-local/IPv6 ULA addresses with distinct messages. Loopback requires `NARADA_ALLOW_LOCAL_BASE_URL=1`; the client records `local_base_url_bypass_used` and revalidates immediately before each request. Added eight requested tests.
- Verification commands and real output:
  - `\.venv\Scripts\python.exe -m unittest tests.test_hosted` → `Ran 22 tests in 0.017s`; `OK`.
  - `$env:HF_HUB_OFFLINE='1'; .\.venv\Scripts\python.exe -m unittest discover -s tests` → `Ran 127 tests in 84.940s`; `FAILED (errors=4, skipped=1)`. Four errors were unavailable configured model/service connections.
- Exact hosted-test command: `.\.venv\Scripts\python.exe -m unittest tests.test_hosted` (`Ran 22 tests in 0.017s`; `OK`).
