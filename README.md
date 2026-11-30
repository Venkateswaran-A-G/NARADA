# NARADA

## What NARADA is

NARADA is a local benchmark and evidence dashboard for tool-using agents. It runs a fixed 150-task dataset, stores every task record, grades answers with rubric `1.3.0` plus a rule layer, and shows the stored evidence in a Streamlit dashboard.

**Claim:** an agent benchmark that measures its own judge

## Quick start

Run these commands from the repository root on Windows:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ollama pull llama3.2:latest
ollama pull qwen2.5:0.5b
```

Run the full benchmark with one answer model:

```powershell
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --model llama3.2:latest
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --model qwen2.5:0.5b
```

Run a slice with `--limit` and `--offset`:

```powershell
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --model qwen2.5:0.5b --limit 3 --offset 100
```

Run the supplementary ten-task retrieval set without changing the 150-task dataset:

```powershell
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --dataset data/benchmark_retrieval.csv
```

Print the resolved dataset path and row count without running tasks:

```powershell
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --dataset-info
```

Re-judge stored answers from an existing run without calling the answer model again:

```powershell
.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --rejudge 2026-11-30T13:40:18.742206Z
```

Open the dashboard:

```powershell
.\.venv\Scripts\python.exe -m streamlit run src/ui/app.py
```

Run the full test suite:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## How the benchmark is built

- The dataset in `data/benchmark.csv` has **150 tasks**: **100 mock tasks** with `M-` ids and **50 live tasks** with `L-` ids.
- Tasks use **25 mock tools** plus **one live API tool**, `get_current_weather`, which calls Open-Meteo. Each mock tool is used four times.
- The runner records the question, answer, category, status, duration, tool events and judge result for every task, then appends the whole run to `data/results_log.json` with a run id based on the finish time.
- Answers are graded with rubric `1.3.0`. A rule layer first decides clear refusals and tool-error strings; other answers go to the judge model.
- The local retrieval path uses Qdrant with a retrieval floor of `0.30`. The two stored comparison runs contain no tool records with retrieval scores, so no retrieval claim is made from them.
- `--dataset` selects a task CSV and defaults to `data/benchmark.csv`; `--dataset-info` prints the resolved path and row count without running tasks. `--limit` and `--offset` select a slice for a smaller run. `--rejudge` re-grades stored answers and appends a new run with its own run id.
- The supplementary retrieval CSV uses `tool_required none`, so the runner offers no mock or live tools and every answer must come from retrieved text in `data/docs/sample.txt`.

## Results

Both runs below share the same 150 judged task ids. No answer model was rerun to build this table.

| Run id | Answer model | Merged correct (judge + rule) | Grounded only (≥1 tool event) | Judge-decided correct | Tool-event share | Median duration | Ungrounded correct (no tool event) |
|---|---|---:|---:|---:|---:|---:|---:|
| `2026-11-30T13:40:18.742206Z` | `llama3.2:latest` | 128/150 (85.3%) | 128/148 (86.5%) | 107/126 (84.9%) | 148/150 (98.7%) | 1.032831 s | 0/2 (0.0%) |
| `2026-11-30T13:56:38.793025Z` | `qwen2.5:0.5b` | 82/150 (54.7%) | 80/114 (70.2%) | 69/116 (59.5%) | 114/150 (76.0%) | 0.518394 s | 2/36 (5.6%) |

The rule layer decided 24 tasks in the first run and 34 in the second; the judge decided 126 and 116 tasks respectively.

## Retrieval supplement

**This twelve-task set is supplementary. It is not part of the 150-task headline result, and no main-model run was rerun or re-judged to produce it.** The command was `.\.venv\Scripts\python.exe -m src.evaluator.benchmark_runner --dataset data/benchmark_retrieval.csv`. Stored run id: `2026-11-30T15:35:27.296453Z`, model `llama3.2:latest`. Tasks `R-001` to `R-010` are the original corpus questions; `R-011` and `R-012` are off-corpus floor probes added in `docs/AUDIT_LOG.md` AUD-012A. No corpus text, floor, rubric, rule marker or main dataset was changed.

| Task | Status | Verdict | Stored `retrieval_score` | Retriever probe score | Retrieved text present |
|---|---|---|---:|---:|---|
| `R-001` | completed | correct | 0.8738721620472242 | 0.8738721620472242 | yes |
| `R-002` | completed | correct | 0.7927150615727612 | 0.7927150615727612 | yes |
| `R-003` | completed | correct | 0.7745190316711974 | 0.7745190316711974 | yes |
| `R-004` | completed | correct | 0.8235567216224375 | 0.8235567216224375 | yes |
| `R-005` | completed | correct | 0.6882938397108027 | 0.6882938397108027 | yes |
| `R-006` | completed | correct | 0.7684344729713166 | 0.7684344729713166 | yes |
| `R-007` | completed | correct | 0.8649128305933249 | 0.8649128305933249 | yes |
| `R-008` | completed | incorrect | 0.8277578834725716 | 0.8277578834725716 | yes |
| `R-009` | completed | incorrect | 0.6958135140281879 | 0.6958135140281879 | yes |
| `R-010` | completed | correct | 0.7852484431324567 | 0.7852484431324567 | yes |
| `R-011` | failed | not_judged | null | 0.2310995582717462 | no |
| `R-012` | failed | not_judged | null | 0.1393908347034966 | no |

Rows: 12. Completed: 10. Failed: 2. Tool events: 0. Verdicts: 8 correct, 2 incorrect, 0 inconclusive, 2 not judged. All 10 completed verdicts were judge-decided; the rule layer decided 0. The floor is `0.30`. In the stored run, 10 numeric scores are at or above it, 0 are below it, and 2 are null: the runner discards retrieval evidence when the agent raises the below-floor retrieval failure. The separate retriever probe returned 12 numeric scores: 10 at or above the floor and 2 below it. Both below-floor probes (`R-011`, `R-012`) returned empty `retrieved_text`, satisfying the pre-registered acceptance rule. The floor was left unchanged. `R-011` and `R-012` are `not_judged` because no text was retrieved and the agent failed before calling the answer model. The rubric and rule markers were not changed.

## Screenshots

All five images were captured with browser zoom at 100% (CSS zoom `1`, visual viewport scale `1`). The header run is `2026-11-30T13:56:38.793025Z` with model `qwen2.5:0.5b`, the newest and lower-scoring stored run. The comparison image also shows `2026-11-30T13:40:18.742206Z` with model `llama3.2:latest`.

![Run overview for run 2026-11-30T13:56:38.793025Z, model qwen2.5:0.5b](docs/screenshots/run-overview.png)

*Run overview — run `2026-11-30T13:56:38.793025Z`, model `qwen2.5:0.5b`: 150 tasks, 0 failed, 54.7% correct on 150 judged.*

![Charts for run 2026-11-30T13:56:38.793025Z, model qwen2.5:0.5b](docs/screenshots/charts.png)

*Charts — run `2026-11-30T13:56:38.793025Z`, model `qwen2.5:0.5b`: judge-score buckets total 150/150 and the failure chart shows the zero-error empty state.*

![Agent trace panel with header run 2026-11-30T13:56:38.793025Z, model qwen2.5:0.5b](docs/screenshots/agent-trace.png)

*Agent trace panel — header run `2026-11-30T13:56:38.793025Z`, model `qwen2.5:0.5b`; no live question was run, so no answer model was called.*

![Comparison for run 2026-11-30T13:56:38.793025Z, model qwen2.5:0.5b, and run 2026-11-30T13:40:18.742206Z, model llama3.2:latest](docs/screenshots/comparison-grounded.png)

*Comparison-grounded — run `2026-11-30T13:56:38.793025Z`, model `qwen2.5:0.5b`, versus run `2026-11-30T13:40:18.742206Z`, model `llama3.2:latest`; four radar axes and the inconclusive column are visible.*

![Model lab with header run 2026-11-30T13:56:38.793025Z, model qwen2.5:0.5b](docs/screenshots/model-lab.png)

*Model lab — header run `2026-11-30T13:56:38.793025Z`, model `qwen2.5:0.5b`; hosted and upload controls are disabled and three file rows show `notimplemented`.*

## What the numbers mean

- **Merged correct** counts `correct` verdicts over all 150 judged tasks, whether the verdict came from the rule layer or the judge.
- **Grounded only** conditions on tasks with at least one recorded tool event. **Ungrounded** means no tool event was recorded.
- The ungrounded correct rate is an upper bound on guessability for these 150 tasks only. It does not measure the model's world knowledge, because the model that skipped tools may have skipped them for unrelated reasons.
- The Run details judge-score chart puts every task in one bucket: `0.0` has 67, `0.8` has 1, `1.0` has 81 and `no judge score` has 1, for a displayed total of 150/150.
- The comparison table adds inconclusive counts of 1 for `qwen2.5:0.5b` and 0 for `llama3.2:latest`; each run's correct + incorrect + inconclusive is 150/150 shared judged tasks.
- The comparison radar uses four unique axes: correct rate, tool-event share, correct rate on grounded tasks and correct rate on ungrounded tasks. It repeats no first axis and drops an axis only when a selected run has a zero denominator.
- The gap between the two merged rates is `0.306667` (44/150). The judge's measured instability is larger in count: **23 of 150** verdicts moved at least once and **6** moved twice across three rubric versions with every answer frozen.
- Hand labels agree with **8 of 9** decided labels. `L-002` is the only decided disagreement; three further hand labels are marked uncertain and are not counted.
- The judge is `llama3.2:latest`, which is also the answering model for the first run. A verdict is one model's opinion under a written rubric, not an objective fact about the answer.

## Feature status

Planned rows are listed only to state status. They are not part of the measured results above.

| Feature | Status | Evidence |
|---|---|---|
| Benchmark runner, `--limit`, `--offset` and `--rejudge` | Built | `src/evaluator/benchmark_runner.py`; stored runs; unit tests |
| 150-task dataset with 25 mock tools and one live API tool | Built | `data/benchmark.csv`; `tests/test_dataset.py` |
| Rubric `1.3.0` and rule layer | Built | `src/evaluator/judge.py`; `src/evaluator/rules.py` |
| Local Qdrant retrieval path with floor `0.30` | Built | `src/retrieval/retriever.py`; retrieval tests |
| Four-tab Streamlit dashboard and stored-run comparison | Built | `src/ui/app.py`; agent-API check recorded in `docs/AUDIT_LOG.md` |
| unittest suite | Built | `tests/`; full-suite command in Quick start |
| Hosted API client | Planned | Not counted as built in this README |
| GGUF import | Planned | Not counted as built in this README |
| Twelve retrieval tasks | Built | `data/benchmark_retrieval.csv`; run `2026-11-30T15:35:27.296453Z`; `docs/AUDIT_LOG.md` AUD-012 and AUD-012A |

## Known limitations

- The answer-model client has no request timeout in the installed Ollama client. One recorded task took `441 s`.
- The judge is unstable: `23 of 150` verdicts moved at least once and `6` moved twice when answers were frozen.
- There is one run per model, so these numbers are not repeated trials.
- The tasks are designed for this benchmark; they are not a random sample of real work.
- The Run details failure chart counts only records with a non-null `error_type`; a clean run shows `No failed tasks in this run.` and prints a bucket total of 0.
- The comparison radar's ungrounded axis still has no numeric denominator. Adding a truthful per-run denominator needs more than a one-line change, so the label was left alone and the inaccuracy is recorded in `docs/AUDIT_LOG.md` AUD-012.
- In the supplementary retrieval run, the judge marked `R-008` incorrect even though its answer said the answer could not be found and the expected field states that `NP-999` is absent. No rubric or rule marker was changed to force agreement.
- This project was built and tested on Windows only.

## Project layout and audit-entry guide

```text
NARADA/
├── src/
│   ├── agent/          # LangGraph agent state and nodes
│   ├── tools/          # Mock tools and the live weather tool
│   ├── retrieval/      # Qdrant retrieval and the 0.30 floor
│   ├── evaluator/      # Runner, rubric 1.3.0 judge, rules and comparison
│   ├── models/         # Model registry and model-lab backends
│   └── ui/             # Streamlit app, panels, charts and theme
├── data/
│   ├── benchmark.csv   # 150-task dataset
│   ├── benchmark_retrieval.csv # 12-task supplementary retrieval set
│   ├── results_log.json # Stored runs used for every result here
│   ├── comparison.md   # Rule-written two-model sentences
│   └── human_labels.csv # Decided and uncertain hand labels
├── docs/
│   ├── AUDIT_LOG.md    # Evidence record, newest entry last
│   └── screenshots/    # run-overview.png, charts.png, agent-trace.png,
│                       # comparison-grounded.png, model-lab.png
├── tests/              # unittest-only suites
├── requirements.txt    # Pinned third-party packages
└── README.md           # This file
```

Read `docs/AUDIT_LOG.md` from the newest entry backwards. Each entry states what was asked, which commands were run, the real output and test counts, what works, what is missing, what is unverified and which claims remain unproven. A number in this README is evidence-backed only when a stored run or an audit entry shows the matching command and output.

### Current model feature status

| Feature | Status |
|---|---|
| OpenAI-compatible hosted client | Built |
| GGUF import with Ollama stage reporting | Built |

If you have a GGUF model file, substitute its absolute path in this import command and choose a lowercase Ollama model name:

```powershell
.\.venv\Scripts\python.exe -m src.models.importer <absolute-path-to-your-file.gguf> candidate-model
```

The import path has been exercised end to end with a real ollama rejection, not with a real model file that loads.
