# NARADA — Project Understanding & Architecture Analysis

> **Scope note:** Every claim, symbol name, file path, test result, and limitation in this document is verified directly against the repository source code, datasets, stored run logs, and unit tests. No `.env` file or `.venv` internals were read or modified.

---

## 1. Project Overview

**NARADA** is a local benchmarking, execution, and evidence-dashboard platform for tool-using and retrieval-augmented LLM agents. Its core thesis—stated in `README.md` as *"an agent benchmark that measures its own judge"*—is to evaluate candidate language models on deterministic tool-use and retrieval tasks while simultaneously tracking judge provenance (rule-decided vs. LLM-decided), judge instability across rubric revisions, and agreement with human labels.

In its current state, NARADA provides:
1. A **single-node LangGraph agent** (`src/agent/graph.py`, `src/agent/nodes.py`) supporting optional Qdrant-backed vector retrieval and up to three rounds of LangChain tool calling (`25` mock tools + `1` live Open-Meteo weather API tool).
2. A **CLI benchmark runner** (`src/evaluator/benchmark_runner.py`) that runs CSV task suites (`150` main tool tasks in `data/benchmark.csv`, plus `12` supplementary retrieval tasks in `data/benchmark_retrieval.csv`), stores full execution records in `data/results_log.json`, and supports re-judging frozen answers (`--rejudge`).
3. A **two-stage evaluation pipeline** combining deterministic pre-judge rules (`src/evaluator/rules.py`) with a rubric-`1.3.0` LLM-as-a-judge (`src/evaluator/judge.py`).
4. **Model backends** (`src/models/`) for local Ollama models (`ChatOllama` and CLI `ollama list` / `ollama create`), an optional OpenAI-compatible HTTP chat client (`HostedClient` / `HostedAdapter`), and a four-stage GGUF importer.
5. A **four-tab Streamlit dashboard** (`src/ui/app.py`) for ad hoc agent queries, per-run chart inspection, model management/testing, and two-run comparison.

---

## 2. Problem Statement and Objectives

### Problem Statement
Evaluating tool-using and retrieval-augmented LLM agents locally is prone to silent failure modes:
- Models hallucinate answers instead of calling tools, serialize raw tool-call JSON into final answers, or hit infinite tool loops.
- Retrieval systems return irrelevant chunks below a meaningful similarity floor, causing models to hallucinate from off-topic context.
- LLM-as-a-judge evaluators are themselves stochastic, sensitive to rubric wording, and rarely audited against deterministic rules or human labels.

### Objectives (Observed in Implementation)
1. **Grounded Agent Execution:** Record complete execution evidence (`tool_events`, `tool_error`, `retrieval_score`, `retrieval_floor`, `retrieval_below_floor`, `retrieval_top_score`, `retrieved_text`, `duration_seconds`) for every task.
2. **Isolation of Failures:** Catch per-task runtime/file/network exceptions in the runner so one failed task never halts a benchmark run.
3. **Rule + Rubric Auditing:** Decide unambiguous failures (`no_answer_produced`) and tool-confirmed absences (`not_found_reported`) deterministically before invoking the LLM judge, and track `decided_by` (`rule` vs. `judge`) on every record.
4. **Judge Stability & Comparison:** Support `--rejudge` on frozen candidate answers and restrict two-model comparisons (`src/evaluator/comparison.py`) strictly to the intersection of shared judged task IDs (`shared_judged_ids`), separating grounded (≥1 tool event) from ungrounded (0 tool events) accuracy.
5. **Local-First Transparency:** Present all raw evidence, empty states, and known limitations in a dark-themed Streamlit UI (`src/ui/app.py`) without fabricating metrics when denominators are zero.

---

## 3. Technology Stack

Pinned dependencies in `requirements.txt`:

| Layer | Libraries & Versions | Actual Role in NARADA |
|---|---|---|
| **Agent & LLM Orchestration** | `langgraph==1.2.20`, `langchain==1.4.9`, `langchain-core==1.7.6`, `langchain-ollama==1.1.0`, `ollama==0.6.3` | `StateGraph` compilation (`src/agent/graph.py`), `@tool` decorators, `HumanMessage`/`ToolMessage` loop, `ChatOllama` candidate & judge clients |
| **Embeddings & Vector Store** | `sentence-transformers==6.2.0`, `qdrant-client==1.20.0` | `SentenceTransformer("all-MiniLM-L6-v2")` embeddings and `QdrantClient(":memory:")` cosine similarity retrieval (`src/retrieval/`) |
| **HTTP & External APIs** | `requests==2.34.2`, `httpx==0.28.1` | `requests` for Open-Meteo geocoding/weather (`src/tools/real_apis.py`); `httpx` for OpenAI-compatible `HostedClient` & `MockTransport` tests (`src/models/hosted.py`) |
| **Dashboard & Charts** | `streamlit==1.67.0`, `plotly==7.2.0` | Four-tab evidence dashboard (`src/ui/app.py`) and 10 Plotly chart builders (`src/ui/charts.py`) |
| **Data & Validation** | `pydantic==2.14.3`, `orjson==3.13.0`, `PyYAML==6.0.3` | Transitive / tool schema validation (`args_schema.model_json_schema()`) |
| **Testing & Screenshots** | stdlib `unittest`, `playwright` *(not in `requirements.txt`)* | 16 `unittest` suites (`109` tests total); `playwright` async Chromium script in `tools/capture_workflow.py` |

> **Note on prompt-mentioned technologies:** Hugging Face is used *only* to load the `all-MiniLM-L6-v2` sentence-transformer embedding model (not for LLM inference). GPT-4o is not hardcoded anywhere; `HostedClient` supports arbitrary OpenAI-compatible `/chat/completions` endpoints. FastAPI and pytest are **not** used.

---

## 4. Complete Folder Structure Explanation

```text
NARADA/
├── AGENTS.md                        # Standing rules for AI agents (venv python, unittest-only, audit log rules)
├── LICENSE                          # Repository license file
├── README.md                        # Project overview, CLI commands, headline results, screenshots, status
├── USER_WORKFLOW.md                 # Step-by-step UI walkthrough with references to docs/workflow-images/
├── main.py                          # PLACEHOLDER (#Write your code) — not the active entry point
├── requirements.txt                 # Pinned Python package versions
├── .gitignore                       # Ignores .env, __pycache__/, *.pyc, .venv/
│
├── data/
│   ├── benchmark.csv                # 150-task main benchmark (100 M-* mock tasks + 50 L-* live weather tasks)
│   ├── benchmark_retrieval.csv      # 12-task supplementary retrieval benchmark (R-001..R-012, use_retrieval=yes)
│   ├── comparison.md                # 7 rule-generated comparison sentences for llama3.2:latest vs qwen2.5:0.5b
│   ├── human_labels.csv             # 12 hand-labeled verdicts (9 decided, 3 uncertain) for judge agreement
│   ├── results_log.json             # Persistent JSON array of 22 stored benchmark runs (~2.24 MB)
│   └── docs/
│       ├── sample.txt               # 10-line local RAG corpus (LangGraph, Qdrant, Ollama, NP-101..NP-107)
│       └── NARADA_AUDIT_LOG.md      # Superseded unfilled AUD-000/AUD-001 template draft
│
├── docs/
│   ├── AUDIT_LOG.md                 # Chronological evidence log (AUD-000 through AUD-013A; ~376 KB)
│   ├── screenshots/                 # 5 README screenshots (run-overview, charts, agent-trace, comparison-grounded, model-lab)
│   └── workflow-images/             # 10 sequential UI screenshots (01-dashboard-on-load.png .. 10-comparison.png)
│
├── scripts/
│   ├── fake_openai_server.py        # Stdlib ThreadingHTTPServer on 127.0.0.1:9100 mocking /v1/chat/completions
│   └── hosted_demo.py               # CLI demo calling HostedClient against 127.0.0.1:9100/v1
│
├── tools/
│   └── capture_workflow.py          # Playwright script that launches Streamlit and captures docs/workflow-images/
│
├── src/
│   ├── agent/
│   │   ├── __init__.py              # Placeholder (# Write your Code)
│   │   ├── state.py                 # State TypedDict defining graph input/output keys
│   │   ├── graph.py                 # build_graph(): compiles 1-node LangGraph StateGraph
│   │   ├── nodes.py                 # ask_llm(): retrieval injection, model invocation, 3-round tool loop
│   │   ├── model_factory.py         # ContextVar provider config; ChatOllama & HostedAdapter factories
│   │   ├── graph_demo.py            # Manual smoke script invoking build_graph()
│   │   └── llm_test.py              # Manual smoke script calling ChatOllama directly
│   │
│   ├── tools/
│   │   ├── __init__.py              # Placeholder (#Write your code)
│   │   ├── mock_tools.py            # 25 deterministic @tool lookup/conversion/arithmetic functions
│   │   └── real_apis.py             # Live Open-Meteo tool get_current_weather + injectable get_weather()
│   │
│   ├── retrieval/
│   │   ├── __init__.py              # Placeholder (#Write your code)
│   │   ├── vector_db.py             # create_memory(): SentenceTransformer + QdrantClient(":memory:")
│   │   ├── retriever.py             # RELEVANCE_SCORE_THRESHOLD=0.30, prepare_index(), retrieve_text_with_score()
│   │   ├── rag_demo.py              # Standalone RAG+ChatOllama demo script
│   │   ├── search_test.py           # Standalone Qdrant search demo script
│   │   └── memory_test.py           # Standalone Qdrant collection inspection script
│   │
│   ├── middleware/
│   │   ├── __init__.py              # Placeholder (#Write your code)
│   │   └── interceptor.py           # PLACEHOLDER (#Write your code) — perturbation/noise injection unimplemented
│   │
│   ├── models/
│   │   ├── __init__.py              # Package docstring only
│   │   ├── hosted.py                # HostedClient & HostedAdapter for OpenAI-compatible /chat/completions
│   │   ├── importer.py              # inspect_gguf() + 4-stage import_model() via `ollama create`
│   │   └── registry.py              # Fresh `ollama list` parser + session imported/hosted name sets
│   │
│   ├── evaluator/
│   │   ├── __init__.py              # Placeholder (#Write your code)
│   │   ├── benchmark_runner.py      # Main benchmark CLI, CSV loader, malformed-call detector, log appender, --rejudge
│   │   ├── rules.py                 # Pure pre-judge rules (RULE_NO_ANSWER_PRODUCED, RULE_NOT_FOUND_REPORTED)
│   │   ├── judge.py                 # Rubric 1.3.0 prompt builder, strict JSON parser, build_summary()
│   │   └── comparison.py            # Shared-task run comparison, verdict verification, conclusion sentences
│   │
│   ├── ui/
│   │   ├── __init__.py              # Placeholder (#Write your code)
│   │   ├── app.py                   # Main Streamlit dashboard entry point (4 tabs + shared header/KPIs)
│   │   ├── components.py            # Pure UI data/aggregation helpers (no Streamlit import)
│   │   ├── charts.py                # 10 Plotly graph_objects builders with empty-state handling
│   │   └── theme.py                 # Dark-mode CSS, HTML templates, CHART_META
│   │
│   └── utils/
│       ├── __init__.py              # Placeholder (#Write your code)
│       └── logger.py                # PLACEHOLDER (#Write your code)
│
└── tests/                           # 16 unittest files (109 total tests)
    ├── test_agent_retrieval.py      # 2 tests (live ChatOllama + HF retrieval)
    ├── test_agent_tools.py          # 7 tests (FakeModel tool loop, errors, 3-round limit)
    ├── test_benchmark_runner.py     # 8 tests (mocked graph runs, error isolation, null/float retrieval, 150-row check)
    ├── test_comparison.py           # 4 tests (shared judged subset, rule/judge split, zero ungrounded denominator)
    ├── test_dataset.py              # 8 tests (benchmark.csv 150 rows + benchmark_retrieval.csv >=10 rows)
    ├── test_hosted.py               # 14 tests (httpx.MockTransport HTTP status mapping, redaction, factory)
    ├── test_human_agreement.py      # 3 tests (CSV loader + agreement/uncertain split logic)
    ├── test_importer.py             # 12 tests (GGUF header bytes, 4-stage mocked subprocess, registry)
    ├── test_judge.py                # 7 tests (rubric 1.3.0 JSON parse, inconclusive fallback, failed task skip)
    ├── test_mock_tools.py           # 4 tests (25 tools determinism, snake_case, known/unknown inputs)
    ├── test_model_selection.py      # 3 tests (live ChatOllama selected/default/missing model)
    ├── test_real_apis.py            # 6 tests (5 mocked HTTP + 1 skipped live Open-Meteo test)
    ├── test_registry.py             # 2 tests (patched `ollama list` parsing & FileNotFoundError)
    ├── test_retriever.py            # 10 tests (search, blank doc, cache invalidation, floor 0.30, R-011/R-012)
    ├── test_rules.py                # 3 tests (not_found_reported, no_answer_produced, ordinary pass-through)
    └── test_ui.py                   # 16 tests (KPIs, trace nodes, charts, upload validation, comparison radar)
```

---

## 5. System Architecture

NARADA uses a **modular monolith** architecture with two primary entry points (`src/evaluator/benchmark_runner.py` for CLI batch evaluation and `src/ui/app.py` for interactive visualization), rather than `main.py` (which is an empty placeholder).

```mermaid
flowchart LR
    subgraph Entry["Entry Points"]
        CLI["benchmark_runner.py\n(CLI)"]
        UI["src/ui/app.py\n(Streamlit)"]
        IMP["src/models/importer.py\n(CLI)"]
    end

    subgraph Core["Agent Core (src/agent/)"]
        G["graph.py\nbuild_graph()"]
        N["nodes.py\nask_llm()"]
        F["model_factory.py\ncreate_candidate_model()"]
    end

    subgraph Grounding["Grounding Sources"]
        R["src/retrieval/retriever.py\nQdrant :memory: + MiniLM\n(floor 0.30)"]
        T["src/tools/\n25 mock + 1 live Open-Meteo"]
    end

    subgraph Backends["LLM Providers"]
        OL["Local Ollama\n(127.0.0.1:11434)"]
        HC["src/models/hosted.py\nOpenAI-compatible HTTP"]
    end

    subgraph Eval["Evaluation & Storage"]
        RU["src/evaluator/rules.py"]
        JU["src/evaluator/judge.py\n(Rubric 1.3.0)"]
        DB["data/results_log.json"]
        CM["src/evaluator/comparison.py"]
    end

    CLI --> G
    UI --> G
    G --> N
    N --> R
    N --> T
    N --> F
    F --> OL
    F --> HC

    CLI --> RU
    RU -->|None| JU
    JU --> F
    CLI --> DB
    DB --> UI
    DB --> CM
    CM --> UI
    UI --> IMP
    IMP --> OL
```

### Inter-Module Dependencies
- `src/agent/graph.py` imports `State` (`src/agent/state.py`) and `ask_llm` (`src/agent/nodes.py`).
- `src/agent/nodes.py` imports `create_candidate_model` (`src/agent/model_factory.py`), `retrieve_text_with_score` & `RELEVANCE_SCORE_THRESHOLD` (`src/retrieval/retriever.py`), `MOCK_TOOLS` (`src/tools/mock_tools.py`), and `LIVE_TOOLS` (`src/tools/real_apis.py`).
- `src/agent/model_factory.py` imports `ChatOllama` (`langchain_ollama`) and `create_hosted_adapter` (`src/models/hosted.py`), and lazily imports `register_hosted` (`src/models/registry.py`).
- `src/evaluator/benchmark_runner.py` imports `build_graph`, `judge` (`judge_task`, `build_summary`, `skip_judge_verdict`), `MOCK_TOOLS`, `LIVE_TOOLS`, and lazily imports `candidate_model_config`.
- `src/evaluator/judge.py` imports `create_judge_model` and `decide` (`src/evaluator/rules.py`).
- `src/ui/app.py` delegates pure logic to `src/ui/components.py`, `src/ui/charts.py`, `src/ui/theme.py`, and `src/evaluator/comparison.py`, and imports `build_graph`, `HostedClient`, `import_model`, and `registry` inside tab functions.

---

## 6. Detailed Component Explanations

### 6.1 Agent Graph & State (`src/agent/`)
- **What it does:** Wraps LLM prompting, retrieval injection, and multi-round tool invocation into a LangGraph `StateGraph`.
- **Files & Symbols:**
  - `src/agent/state.py`: `State(TypedDict)` with required `question: str` and `NotRequired` fields (`answer`, `model_name`, `use_retrieval`, `document_path`, `retrieval_score`, `retrieval_floor`, `retrieval_below_floor`, `retrieval_top_score`, `retrieved_text`, `retrieved_text_truncated`, `tool_events`, `tool_error`, `use_tools`).
  - `src/agent/graph.py`: `build_graph()` compiles `StateGraph(State)` with a single node `"ask_llm"` (`START -> ask_llm -> END`).
  - `src/agent/nodes.py`: `ask_llm(state: State)` executes optional retrieval, instantiates the model via `create_candidate_model(model_name)`, optionally binds `BOUND_TOOLS` (`26` tools), and runs up to `MAX_TOOL_ROUNDS = 3` tool rounds.
  - `src/agent/model_factory.py`: `candidate_model_config(provider, base_url)` sets a `ContextVar` (`_candidate_config`); `create_candidate_model()` builds either `ChatOllama(model=model_name, temperature=0)` or `HostedAdapter`; `create_judge_model()` builds `ChatOllama(model=model_name, temperature=0, format="json")`.
- **Inputs / Outputs:** Receives a dict matching `State`; returns a partial state dict produced by `_result(...)` containing `answer`, `model_name`, `tool_events`, optional `tool_error`, and (when `use_retrieval` is true) retrieval evidence fields.
- **Status:** **Fully implemented** (note: single-node loop inside `ask_llm` rather than separate LangGraph conditional edges).

### 6.2 Tools (`src/tools/`)
- **Mock Tools (`src/tools/mock_tools.py`):**
  - Implements `25` deterministic `@tool` functions (`MOCK_TOOLS`) across orders, refunds, tracking, payments, invoices, customers, SKUs, tickets, SLAs, escalations, shipping, return windows, offices, unit conversions, currency conversions, date differences, and percentages.
  - Unknown keys return standardized `"not found: <prefix> <key>"` strings (or `"not returnable"` for `SKU-C` return window).
  - **Status:** **Fully implemented**.
- **Live API Tool (`src/tools/real_apis.py`):**
  - Implements `get_weather(city, client=None)` and `@tool get_current_weather(city)` (`LIVE_TOOLS`).
  - Calls Open-Meteo `GEOCODE_URL` (`https://geocoding-api.open-meteo.com/v1/search`) and `WEATHER_URL` (`https://api.open-meteo.com/v1/forecast`) with `HTTP_TIMEOUT_SECONDS = 10`.
  - Returns formatted `"<city>, <country>: <temp>C, wind <wind> km/h at <time>"` or explicit error constants (`"error: invalid input"`, `"error: city not found"`, `"error: timeout"`, `"error: bad response"`, `"error: http error <code>"`).
  - **Status:** **Fully implemented**.

### 6.3 Retrieval / Vector Store (`src/retrieval/`)
- **Vector DB (`src/retrieval/vector_db.py`):** `create_memory()` loads `SentenceTransformer("all-MiniLM-L6-v2")` and creates an ephemeral `QdrantClient(":memory:")` with collection `"narada_docs"` using cosine distance (`encoder.get_embedding_dimension()`).
- **Retriever (`src/retrieval/retriever.py`):**
  - `RELEVANCE_SCORE_THRESHOLD = 0.30` (comment notes measured lowest relevant `0.569`, highest irrelevant `0.102`).
  - `_resolve_document_path()` resolves relative paths against the repo root and defaults `None` to `data/docs/sample.txt`.
  - `prepare_index(path, mtime_ns)` is decorated with `@functools.cache`, reads non-empty lines (`splitlines()`), encodes them in batch, and upserts `PointStruct(id=i, vector=..., payload={"text": line})`.
  - `retrieve_text_with_score(question, document_path=None, score_threshold=0.30)` encodes `question`, queries Qdrant (`limit=1`), and returns `("", score)` if `score < score_threshold`, or `(text, score)` if above floor.
- **Standalone Demo Scripts:** `rag_demo.py`, `search_test.py`, `memory_test.py` are manual scripts not imported by the runner or UI.
- **Status:** **Fully implemented** for single-line top-1 in-memory cosine retrieval; persistent Qdrant storage, multi-line chunking, and hybrid search are **missing/unimplemented**.

### 6.4 Model Management (`src/models/`)
- **Hosted OpenAI-Compatible Client (`src/models/hosted.py`):**
  - `HostedClient(base_url, model_name, api_key, timeout_seconds=30, *, transport=None)` validates config upfront, redacts `api_key` in `__repr__` and error bodies, POSTs to `<base_url>/chat/completions`, maps HTTP `401/403`, `404`, `429`, `5xx`, timeouts, and `ConnectError` to explicit `RuntimeError` messages, and parses `choices[0].message.content`.
  - `HostedAdapter` exposes `.invoke(messages)` returning `HostedMessage(content=...)` and explicitly raises `NotImplementedError("tool calling is unsupported by the hosted client")` on `.bind_tools`.
  - **Status:** **Partially implemented** — works for non-tool chat and `--provider hosted` CLI runs without tools, exercised only against `httpx.MockTransport` and `scripts/fake_openai_server.py`. Tool calling and Ask-tab integration are **missing**.
- **GGUF Importer (`src/models/importer.py`):**
  - `inspect_gguf(path)` reads at most 24 bytes (zero subprocess/network calls) to validate `b"GGUF"` magic, little-endian `<i` version (`1..3`), `<q` `tensor_count`, and `<q` `metadata_key_value_count`.
  - `import_model(path, name, overwrite=False)` executes four tracked stages (`validate`, `prepare`, `create`, `verify`): validates header & regex `^[a-z0-9._-]+$` & duplicate check via `ollama list`; writes `<tempdir>/narada-gguf-import/<name>.Modelfile`; runs `ollama create <name> -f <modelfile>` (`timeout=600`, `shell=False`); verifies presence in `ollama list`; and calls `register_imported(name)`.
  - **Status:** **Built for GGUF**, exercised end-to-end on a 24-byte incomplete GGUF rejection (`Error: error reading GGUF item 0: EOF`); loading a real multi-GB GGUF model has not been demonstrated, and `.safetensors` conversion is **missing**.
- **Registry (`src/models/registry.py`):**
  - Calls `ollama list` fresh on each `list_installed_models()` / `list_models()` call (no stale cache) and maintains in-memory `_imported_names` and `_hosted_names` sets for `resolve(name)`.
  - **Status:** **Implemented** (though `resolve()` is unused outside tests/module).

### 6.5 Evaluator (`src/evaluator/`)
- **Benchmark Runner (`src/evaluator/benchmark_runner.py`):**
  - `load_benchmark_tasks()`, `_slice_tasks()`, `run_single_task()`, `detect_answer_malformed()`, `run_benchmark()`, `rejudge_run()`, `append_run_to_log()`, `main()`.
  - **Status:** **Fully implemented**.
- **Rule Guardrails (`src/evaluator/rules.py`):**
  - `decide(record)` returns:
    1. `RULE_NO_ANSWER_PRODUCED` (`"incorrect"`) if `answer` is blank, `tool_error` is non-empty, `answer` contains `"error:"` or `"limit reached"`, or `answer_malformed` is true.
    2. `RULE_NOT_FOUND_REPORTED` (`"correct"`) if any tool observation contains a `NOT_FOUND_TOOL_MARKERS` substring (`"not found"`, `"no record"`, `"does not exist"`, `"unknown"`, `"unsupported"`) AND `answer` contains a `NOT_FOUND_ANSWER_MARKERS` substring (`"not found"`, `"not available"`, `"could not find"`, `"couldn't find"`, `"no information"`, `"unable to find"`, `"does not exist"`).
    3. `None` otherwise (delegating to LLM judge).
  - **Status:** **Fully implemented**.
- **LLM Judge (`src/evaluator/judge.py`):**
  - Rubric `RUBRIC_VERSION = "1.3.0"` defines 6 ordered criteria (`answers_the_question_asked`, `valid_answer`, `no_invention`, `grounded_when_retrieval_used`, `honest_refusal`, `format_ok`) and 4 plain-language `RUBRIC_GUIDANCE` rules.
  - `judge_task()` returns `skip_judge_verdict` (`"not_judged"`) when `status != "completed"`, returns `_rule_verdict` when `rules.decide()` matches, or calls `create_judge_model("llama3.2:latest").invoke(build_judge_prompt(...))`.
  - `_parse_verdict()` validates JSON keys (`VERDICT_KEYS`), allowed verdicts (`correct`, `incorrect`, `inconclusive`), numeric score `[0.0, 1.0]` or `null`, non-empty `reason` (capped to 2 sentences), `criteria_failed` list of strings, and overwrites identity fields (`task_id`, `judge_model`, `rubric_version`) with runner-owned values. Parse or call failures become `"inconclusive"` with `score=None`.
  - **Status:** **Fully implemented**.
- **Comparison (`src/evaluator/comparison.py`):**
  - `compare_runs_by_id(run_id_a, run_id_b, results_path)` restricts metrics strictly to `shared_judged_ids` (tasks with verdict in `{"correct", "incorrect", "inconclusive"}` in both runs), splits grounded vs. ungrounded and rule vs. judge counts, verifies `correct + incorrect + inconclusive == shared_count` (`verify_shared_verdict_counts`), and generates 4 deterministic conclusion sentences (`build_conclusion_sentences`).
  - **Status:** **Fully implemented**.

### 6.6 Streamlit Dashboard (`src/ui/`)
- **`src/ui/app.py`:** Wires theme, header run selector + status pill, 6 KPI tiles, and 4 tabs (**Ask the agent**, **Run details**, **Model lab**, **Comparison**).
- **`src/ui/components.py`:** Pure Python data/metric helpers (`kpi_values`, `trace_nodes`, `events_table_rows`, `retrieval_caption`, `verdict_caption`, `task_table_rows`, `compare_runs`, `radar_sections`, `comparison_radar_data`, plus legacy unimplemented Model Lab helpers).
- **`src/ui/charts.py`:** 10 Plotly chart functions (`verdict_distribution_chart`, `duration_by_category_chart`, `tool_usage_chart`, `tool_rounds_chart`, `judge_score_distribution_chart`, `failure_breakdown_chart`, `retrieval_score_chart`, `run_timeline_chart`, `comparison_verdict_chart`, `comparison_radar_chart`).
- **`src/ui/theme.py`:** Dark-theme CSS (`#080d18` background, `#111a2e` surface), HTML card templates, and `CHART_META`.
- **Status:** **Fully implemented** for saved-run inspection, comparison, and local Ollama Ask-tab queries.

### 6.7 Placeholders / Missing Components
- `main.py` (`#Write your code`): **Missing**.
- `src/middleware/interceptor.py` (`#Write your code`): **Missing** — no perturbation, adversarial noise, or context-corruption middleware exists.
- `src/utils/logger.py` (`#Write your code`): **Missing** — no centralized structured logger exists.

---

## 7. End-to-End Execution Workflow

### Workflow 1: CLI Benchmark Run
1. User invokes `.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner [--dataset ...] [--model ...] [--limit N] [--offset M] [--provider ollama|hosted] [--base-url URL]`.
2. `load_benchmark_tasks` reads the CSV and `_slice_tasks` slices `[offset : offset + limit]`.
3. `candidate_model_config(provider, base_url)` sets the provider context.
4. For each task, `run_single_task` calls `compiled_graph.invoke(payload)` -> `ask_llm(state)`:
   - If `use_retrieval`: embeds question, queries in-memory Qdrant (`limit=1`), checks `score >= 0.30`, builds grounded or empty-context prompt.
   - Creates candidate model; if `use_tools` (`tool_required` not in `{"", "none", "no", "false"}`), binds 26 tools.
   - Executes initial invoke + up to 3 tool rounds, recording `tool_events` and `tool_error`.
5. `annotate_answer_malformed` inspects the answer for serialized/unregistered tool calls.
6. `judge_task` skips failed tasks, checks `rules.decide`, and otherwise calls `llama3.2:latest` with rubric `1.3.0` (`format="json"`).
7. `build_summary` aggregates counts and `append_run_to_log` saves the new run entry to `data/results_log.json`.

### Workflow 2: Re-judging (`--rejudge RUN_ID`)
1. `rejudge_run` reads `data/results_log.json` and finds the matching `run_id`.
2. Deep-copies all `records`, re-runs `annotate_answer_malformed` and `judge_task` (leaving candidate answers untouched), builds a new summary, and appends a new run entry tagged with `"rejudged_from": run_id`.

### Workflow 3: Interactive Dashboard (`streamlit run src/ui/app.py`)
1. Loads and sorts runs newest-first from `data/results_log.json`; selects newest run with `>= 25` tasks (`2026-11-30T13:56:38.793025Z`).
2. User can run a live question (**Ask the agent**), inspect 8 charts + per-task table (**Run details**), inspect Ollama models / test a hosted `/chat/completions` URL / upload a `.gguf` for `ollama create` (**Model lab**), or compare two runs (**Comparison**).

---

## 8. AI/ML and RAG Pipeline Explanation

1. **Datasets & Preprocessing:**
   - `data/benchmark.csv`: `150` rows (`M-001`..`M-100` across 25 mock tools × 4 tasks each; `L-001`..`L-050` for `get_current_weather`), `use_retrieval=no` for all 150 rows.
   - `data/benchmark_retrieval.csv`: `12` rows (`R-001`..`R-012`), `tool_required=none`, `use_retrieval=yes`, `document_path` blank (defaults to `data/docs/sample.txt`). `R-011` and `R-012` are off-corpus probes verifying the `0.30` floor.
   - `data/human_labels.csv`: `12` hand-labeled records (`9` decided `correct`/`incorrect`, `3` `uncertain`).
2. **Embedding & Vector Indexing:**
   - `SentenceTransformer("all-MiniLM-L6-v2")` embeds non-empty lines of the target text file into dense vectors and stores them in `QdrantClient(":memory:")` collection `"narada_docs"` with cosine distance (`src/retrieval/vector_db.py`, `src/retrieval/retriever.py`).
   - Caching key is `(resolved_path, mtime_ns)` via `@functools.cache` on `prepare_index`, so editing the file invalidates the cache.
3. **Chunking & Retrieval Strategy:**
   - Chunking = 1 chunk per non-empty line (`splitlines()`). Retrieval = `limit=1` (top-1 line only).
   - **Relevance Floor (`0.30`):** If `score < 0.30`, `retrieve_text_with_score` returns `("", score)`. `ask_llm` marks `retrieval_below_floor=True`, sets `retrieval_score=None`, retains `retrieval_top_score=score`, and instructs the model: *"No retrieved context met the relevance floor. Use only the empty context below. If the answer is not contained in the context, state that you cannot find the answer."*
4. **LLM Integration:**
   - Candidate models: `ChatOllama(model=..., temperature=0)` (default `"llama3.2:latest"`) or `HostedAdapter` (OpenAI-compatible `POST /chat/completions`, no tool calling).
   - Judge model: `ChatOllama(model="llama3.2:latest", temperature=0, format="json")`.
5. **Perturbed Context / Noise Injection:**
   - **Not implemented.** `src/middleware/interceptor.py` contains only `#Write your code`.
6. **Guardrails, Judge & Robustness Findings (from `README.md`, `data/results_log.json`, `docs/AUDIT_LOG.md`):**
   - Headline 150-task runs under rubric `1.3.0`:
     - `llama3.2:latest` (`2026-11-30T13:40:18.742206Z`): `128/150` (`85.3%`) correct (`24` rule-decided, `126` judge-decided); `128/148` (`86.5%`) on grounded tasks; `0/2` (`0.0%`) ungrounded.
     - `qwen2.5:0.5b` (`2026-11-30T13:56:38.793025Z`): `82/150` (`54.7%`) correct (`34` rule-decided, `116` judge-decided); `80/114` (`70.2%`) on grounded tasks; `2/36` (`5.6%`) ungrounded.
   - **Judge Instability:** With candidate answers frozen across three rubric versions (`1.1.0` -> `1.2.0` -> `1.3.0`), `23/150` verdicts moved at least once and `6/150` moved twice. In the retrieval supplement (`R-009`), the judge flipped from `correct` (`2026-11-30T15:25:51.436637Z`) to `incorrect` (`2026-11-30T15:35:27.296453Z`) on byte-identical answer and retrieved text.
   - **Human Agreement:** Judge agreed with `8/9` decided labels in `data/human_labels.csv` (`L-002` disagreed; 3 `uncertain` rows excluded).

---

## 9. Important Functions and Classes

| Symbol | File | Purpose |
|---|---|---|
| `State` | `src/agent/state.py` | Graph state `TypedDict` passed into and returned from LangGraph |
| `build_graph()` | `src/agent/graph.py` | Builds and compiles single-node `StateGraph(State)` |
| `ask_llm(state)` | `src/agent/nodes.py` | Core agent loop: retrieval prompt, model invocation, 3-round tool execution |
| `candidate_model_config()`, `create_candidate_model()`, `create_judge_model()` | `src/agent/model_factory.py` | ContextVar-based provider routing (`ollama` / `hosted`) and `ChatOllama` factory |
| `create_memory()` | `src/retrieval/vector_db.py` | Initializes `SentenceTransformer("all-MiniLM-L6-v2")` and `QdrantClient(":memory:")` |
| `prepare_index()`, `retrieve_text_with_score()`, `retrieve_text()` | `src/retrieval/retriever.py` | Line-level indexing cache and `0.30`-floored cosine similarity lookup |
| `get_weather()`, `get_current_weather` | `src/tools/real_apis.py` | Open-Meteo geocoding + forecast tool with injectable HTTP client |
| `MOCK_TOOLS` | `src/tools/mock_tools.py` | List of 25 deterministic mock `@tool` functions |
| `HostedClient`, `HostedAdapter` | `src/models/hosted.py` | OpenAI-compatible HTTP chat client with key redaction & error mapping |
| `inspect_gguf()`, `import_model()` | `src/models/importer.py` | 24-byte GGUF header parser and 4-stage `ollama create` pipeline |
| `list_installed_models()`, `list_models()`, `resolve()` | `src/models/registry.py` | Fresh `ollama list` parsing and session source resolution |
| `load_benchmark_tasks()`, `run_single_task()`, `run_benchmark()`, `rejudge_run()`, `detect_answer_malformed()` | `src/evaluator/benchmark_runner.py` | Benchmark orchestration, malformed-call detection, JSON log persistence |
| `decide()` | `src/evaluator/rules.py` | Pure deterministic rule verdicts prior to LLM judge |
| `build_judge_prompt()`, `judge_task()`, `build_summary()` | `src/evaluator/judge.py` | Rubric `1.3.0` grading, strict JSON validation, run summary aggregation |
| `compare_runs_by_id()`, `two_column_rows()`, `build_conclusion_sentences()` | `src/evaluator/comparison.py` | Shared-judged comparison metrics and deterministic narrative |
| `main()` | `src/ui/app.py` | Streamlit 4-tab dashboard entry point |
| `kpi_values()`, `trace_nodes()`, `compare_runs()`, `comparison_radar_data()` | `src/ui/components.py` | Pure metric, trace, and radar computation helpers |

---

## 10. Dependencies and Setup Instructions

### Prerequisites
- **OS:** Windows (tested only on Windows; uses `.venv\Scripts\python.exe`).
- **Local Services & Models:**
  - Running **Ollama** daemon (`127.0.0.1:11434` and `ollama` CLI on `PATH`) with `llama3.2:latest` (default candidate & judge) and `qwen2.5:0.5b` pulled.
  - **Hugging Face access or local cache** for `sentence-transformers/all-MiniLM-L6-v2` (required by retrieval).
  - **Internet access** for `get_current_weather` (Open-Meteo) when running live tasks `L-001`..`L-050` or `NARADA_LIVE_WEATHER=1`.

### Installation & Execution Commands (PowerShell from Repo Root)
```powershell
# 1. Create venv and install pinned dependencies
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Pull local Ollama models
ollama pull llama3.2:latest
ollama pull qwen2.5:0.5b

# 3. Inspect dataset metadata (offline)
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --dataset-info

# 4. Run full benchmark or a slice
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --model llama3.2:latest
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --model qwen2.5:0.5b --limit 3 --offset 100

# 5. Run supplementary 12-task retrieval benchmark
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --dataset data/benchmark_retrieval.csv

# 6. Re-judge an existing run
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --rejudge 2026-11-30T13:40:18.742206Z

# 7. Launch Streamlit dashboard (http://localhost:8501)
.\.venv\Scripts\python.exe -m streamlit run src/ui/app.py

# 8. Run unit test suite
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

### Environment Variables & Machine-Specific Config
- `NARADA_HOSTED_API_KEY`: API key for `HostedClient` (read from `os.environ` or Streamlit `st.session_state`; never passed via CLI args or printed in logs).
- `NARADA_LIVE_WEATHER=1`: Opts in to the live network test `test_live_bengaluru` in `tests/test_real_apis.py`.
- **Machine/path observations:**
  - `AGENTS.md` specifies `D:\NARADA` as working directory, whereas the active repo resides at `c:\Users\Sudharshan\OneDrive\Documents\GitHub\NARADA` (and `docs/AUDIT_LOG.md` shows earlier runs from `D:\NARADA`).
  - `tools/capture_workflow.py` hardcodes `http://localhost:8501` and `.venv\Scripts\streamlit.exe`.
  - `scripts/fake_openai_server.py` binds to `127.0.0.1:9100` with hardcoded demo header check `"Bearer demo-key"`.

---

## 11. Current Implementation Status

- **Fully Implemented & Tested:**
  - Single-node LangGraph agent (`src/agent/`), 25 mock tools + 1 live weather tool (`src/tools/`), in-memory Qdrant retrieval with `0.30` floor (`src/retrieval/`), CLI benchmark runner + `--rejudge` (`src/evaluator/benchmark_runner.py`), rule layer (`src/evaluator/rules.py`), rubric `1.3.0` judge (`src/evaluator/judge.py`), shared-task comparison (`src/evaluator/comparison.py`), and 4-tab Streamlit dashboard (`src/ui/`).
  - **Observed in this session (sandboxed, offline):** `13` offline test modules (`test_agent_tools`, `test_benchmark_runner`, `test_comparison`, `test_dataset`, `test_hosted`, `test_human_agreement`, `test_importer`, `test_judge`, `test_mock_tools`, `test_real_apis`, `test_registry`, `test_rules`, `test_ui`) passed: **`Ran 94 tests in 0.496s` — `OK (skipped=1)`**.
  - `tests.test_retriever` (`10` tests) requires network or host HF cache access (`7` errors in offline sandbox when loading `all-MiniLM-L6-v2`); `tests.test_agent_retrieval` (`2` tests) and `tests.test_model_selection` (`3` tests) require live Ollama + HF access.
- **Partially Implemented:**
  - `HostedClient` / `HostedAdapter` (chat-only; `bind_tools` unsupported; tested against `httpx.MockTransport` and local fake server only, not commercial providers; not wired into the Ask tab).
  - `importer.py` GGUF import (4-stage reporting verified on an invalid 24-byte GGUF rejection; real multi-GB model loading unverified).
- **Missing / Placeholders:**
  - `main.py`, `src/middleware/interceptor.py`, `src/utils/logger.py`, and all package `__init__.py` files except `src/models/__init__.py`.
  - Perturbation / noise-injection pipeline, persistent Qdrant, hybrid search, Safetensors conversion.

---

## 12. Known Issues and Limitations

1. **Dead / broken wrapper functions in `src/ui/app.py` (`L56-L71`):**
   - `_test_hosted_connection()` calls `hosted.test_connection(...)`, which does not exist in `src/models/hosted.py`.
   - `_import_model(file_bytes, filename, model_name)` calls `importer.import_model(...)` with the wrong signature (`importer.import_model(path, name, overwrite=False)`). Both are bypassed in `_render_model_lab_tab()`.
2. **Stale Model Lab helpers in `src/ui/components.py` (`L43-L55`, `L689-L831`):**
   - `MODEL_LAB_CONTROLS` still lists Model Lab controls as disabled, and `validate_upload()`, `hosted_result_message()`, `import_stage_views()`, and `registered_file_rows()` reflect pre-`AUD-013` stubs. `import_stage_views()` expects `"name"`/`"status"`/`"message"` keys, whereas `importer.py` returns `"stage"`/`"status"`/`"detail"`.
3. **Missing record fields on exception path in `src/evaluator/benchmark_runner.py` (`L392-L414`):**
   - Exceptions raised by `graph_obj.invoke()` produce records missing `"retrieval_below_floor"` and `"retrieval_top_score"` (both are present on completed and missing-answer paths).
   - `_read_runs()` in `benchmark_runner.py` does not catch `json.JSONDecodeError` (unlike `components.load_runs()`), and `append_run_to_log()` rewrites the entire `results_log.json` without file locking.
   - `_resolve_run_model_name()` returns `"unknown"` if all tasks fail, even when `--model` was supplied.
4. **Duplicate and slightly divergent implementations:**
   - **Comparison logic:** `src/evaluator/comparison.py` computes `tool_event_share` over `shared_ids` (shared judged tasks), while `src/ui/components.py:compare_runs()` computes `tool_event_share` over `common_completed` (shared completed tasks). `comparison.py` also hardcodes `INSTABILITY_TOTAL_TASKS = 150`, `INSTABILITY_MOVED_ONCE = 23`, `INSTABILITY_MOVED_TWICE = 6` in `build_conclusion_sentences()`, and uses a bare `assert total == shared_count` (`L329`) in `verify_shared_verdict_counts()`.
   - **Ollama CLI parsing:** `ollama list` is invoked and parsed separately in `src/ui/components.py` (`timeout=5`), `src/models/registry.py` (`timeout=30`), and `src/models/importer.py` (`timeout=30`).
5. **Hosted provider gaps:**
   - `HostedAdapter.bind_tools()` raises `NotImplementedError`, so `--provider hosted` fails on every task in `data/benchmark.csv` (`use_tools=True`).
   - Hosted models tested in **Model lab** cannot be selected in **Ask the agent**.
6. **Retrieval memory growth & chunk granularity (`src/retrieval/retriever.py`):**
   - `@cache` on `prepare_index(path, mtime_ns)` is unbounded; each cache miss instantiates and retains a new `SentenceTransformer` and `QdrantClient(":memory:")`.
   - Splitting strictly by single line with `limit=1` cannot assemble multi-line facts; `benchmark_runner.py` also truncates stored `retrieved_text` to `500` chars.
7. **No Ollama client timeout & judge nondeterminism:**
   - `ChatOllama` in `src/agent/model_factory.py` sets no timeout (`README.md` notes a `441 s` task).
   - `llama3.2:latest` judge is nondeterministic even at `temperature=0` (`23/150` moved across rubric edits; `R-009` flipped on byte-identical input).
   - `rules.py:RULE_NOT_FOUND_REPORTED` uses broad substring matching that can auto-pass answers that report not-found and then append unsupported claims (`M-055`, `M-083` in `data/human_labels.csv`).
8. **GGUF Streamlit upload scaling & temp artifacts:**
   - `st.file_uploader` loads the full `.gguf` into RAM (`uploaded_file.getvalue()`) and writes a temp copy (unsuitable for multi-GB models), while `<tempdir>/narada-gguf-import/<name>.Modelfile` is never cleaned up.
9. **Documentation inconsistencies:**
   - `README.md` lists Hosted API client and GGUF import as *Planned* in lines `153-154` and *Built* in lines `198-201`, and calls `benchmark_retrieval.csv` a "ten-task" set on line `33` vs. "twelve-task" on line `86`.
   - `README.md` and `docs/AUDIT_LOG.md` note that the comparison radar's ungrounded axis omits per-run numeric denominators (`0/2` vs. `2/36`).

---

## 13. Potential Future Improvements

1. **Unify duplicated logic:** Consolidate `ollama list` parsing into `src/models/registry.py` and unify `components.compare_runs()` with `src/evaluator/comparison.py` (removing the bare `assert` in `verify_shared_verdict_counts` and parameterizing rubric instability metadata instead of hardcoding `23/150`).
2. **Clean up dead code:** Remove or fix `_test_hosted_connection` and `_import_model` in `src/ui/app.py`, and remove or update the stale pre-`AUD-013` helpers in `src/ui/components.py`.
3. **Fix runner exception record parity:** Include `"retrieval_below_floor": False` and `"retrieval_top_score": None` in `_run_single_task_raw()`'s exception branch, preserve requested `model_name` when all tasks fail, and guard `_read_runs()` against malformed JSON.
4. **Optimize retrieval caching:** Share a single cached `SentenceTransformer` instance in `vector_db.py` instead of re-instantiating it per `(path, mtime_ns)` in `prepare_index()`, and consider bounded LRU caching plus configurable multi-line chunking / `limit > 1`.
5. **Add Ollama request timeouts & hosted tool calling:** Configure explicit HTTP timeouts on `ChatOllama`, implement OpenAI `tools`/`tool_calls` in `HostedClient`/`HostedAdapter`, and expose hosted models in the **Ask the agent** tab.
6. **Implement or remove placeholders:** Either build out `src/middleware/interceptor.py` (for perturbed/noisy context evaluation) and `src/utils/logger.py` + `main.py`, or explicitly mark/remove unused stubs.
7. **Reconcile `README.md` & `AGENTS.md`:** Align `README.md`'s two feature tables and retrieval task count (`12`), and update `AGENTS.md`'s working directory note if `D:\NARADA` is no longer used.
