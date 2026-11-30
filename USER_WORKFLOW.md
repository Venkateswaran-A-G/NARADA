# NARADA user workflow

NARADA is a local Streamlit application for asking the agent questions and reviewing saved evaluation runs. It is a single page with tabs, not a web SaaS: the screens are tabs at `http://localhost:8501`, and there are no URL routes.

## 1. How to run and view

Run these commands from the repository root in PowerShell. The Ollama service must be running locally, and the model pulls are needed for the default candidate and the local judge.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
ollama pull llama3.2:latest
ollama pull qwen2.5:0.5b
streamlit run src/ui/app.py
```

Open [http://localhost:8501](http://localhost:8501) in a browser. On this copy of the application, the run selector opens on `2026-11-30T13:56:38.793025Z` (`qwen2.5:0.5b`, 150 tasks).

To re-capture the screenshots, with the project venv active run:

```powershell
python tools/capture_workflow.py
```

This helper starts and stops the local Streamlit process. By default, it submits one real ad hoc question to capture the answer and trace. To reuse the Ask and trace screenshots already captured and skip that model call, run `python tools/capture_workflow.py --resume`; the existing `02-ask-the-agent.png` and `03-agent-trace.png` files must be present. Open this file in an editor with Markdown preview enabled to view the screenshots inline.

## 2. High-level flow

1. Start Ollama and the Streamlit app from a terminal using the commands above.
2. Open the local address; no sign-up is needed.
3. Review the selected saved run in the header and its six KPI tiles.
4. Use **Ask the agent** for one live question, **Run details** to inspect a saved run, **Model lab** to check local/hosted model connections or import a GGUF, and **Comparison** to compare saved runs.
5. Switch the header's **Run** selector to review a different saved run; the tab bar stays on the same page.

There is no account system, authentication, or user account data in this application.

## 3. Step-by-step

The header and six KPI tiles are shared across all four tabs. The **Run** selector is populated from `data/results_log.json`; each option shows run ID, model and task count. The status pill shows the selected run ID, whether it is a full or verification run, and its judging state. The tiles show total tasks, completed, failed, correct rate among judged tasks, median recorded duration, and the share of tasks with tool events. If the log has no runs, the selector contains **No saved runs**, the pill says **no run selected | judging status unknown**, and the KPI values show zero counts or em dashes where there is no denominator.

### Ask the agent

**Route:** `single page, tab Ask the agent`

![Ask the agent with the live order answer](./docs/workflow-images/02-ask-the-agent.png)

![The live agent trace](./docs/workflow-images/03-agent-trace.png)

The form contains **Question**, **Model**, **Use tools**, **Use retrieval**, **Document path (optional)**, and **Run**. The question is prefilled with an order-status example. The model list is based on installed Ollama models, with the app's default model available as a fallback. **Use tools** and **Use retrieval** start off. **Document path** is disabled until retrieval is switched on. There is no saved-run requirement for asking a question.

After **Run**, the screen shows the answer and model badge, retrieval evidence and read-only retrieved text, the agent trace, raw event JSON, and a **Judge verdict** section. An ad hoc question has no expected fact, so the benchmark judge is not called and the verdict says `not judged`. Before the first answer, the empty state says **Run a question to see the live answer, evidence and trace.** If retrieval is on but no retrieved chunk clears the floor, the app sends empty retrieved text to the model and records the below-floor state; the answer can be an ungrounded answer rather than a retrieval failure. The screenshot shows a real tool call for `ORD-101`, its `shipped` observation, and the answer.

### Run details

**Route:** `single page, tab Run details`

![Saved run verdict and duration charts](./docs/workflow-images/04-run-details-verdict.png)

![Saved run judge score and failure charts](./docs/workflow-images/05-run-details-judge-scores.png)

This tab displays eight charts for the selected run: verdict distribution, duration by category, tool usage, tool rounds, judge-score distribution, failure breakdown, retrieval score by verdict, and run timeline. The judge-score and failure charts include captions that state their counted totals. A **Tasks** table follows with each task's verdict, duration, answer and recorded errors. If the header has no selected run, the tab shows **No saved run is selected.** The charts and table are then not rendered.

### Model lab

**Route:** `single page, tab Model lab`

![Hosted connection inputs and local model inventory](./docs/workflow-images/06-model-lab-hosted-inputs.png)

![GGUF validation stage](./docs/workflow-images/07-model-lab-import-validate.png)

![GGUF prepare stage](./docs/workflow-images/08-model-lab-import-prepare.png)

![GGUF create failure, captured Ollama stderr, and skipped verification](./docs/workflow-images/09-model-lab-import-create-verify.png)

**Installed models** has a **Refresh models** button and a table of model name, size and modified time. If the inventory is empty, the app says **No Ollama models are installed.** If listing models fails, it displays that error.

**Hosted connection** identifies its provider as OpenAI-compatible hosted and states that tool calling is unsupported. It has **Base URL**, **Model name**, a password-type **API key** input, and **Test connection**. The URL and model inputs are empty initially, and the key is read from `NARADA_HOSTED_API_KEY` into Streamlit session state or entered in the session-state input. Testing makes a real request and displays its returned text or mapped error. If there is no key, the message is **no API key set: export NARADA_HOSTED_API_KEY**. This local/mock implementation has not been exercised against a commercial provider.

**GGUF model import** has a file uploader for `.gguf`, an **Ollama model name** field, and **Import model**. Import is disabled until a file is selected; its help text says **Choose a GGUF file before importing.** A submitted file reports `validate`, `prepare`, `create`, and `verify` with the actual details and captured command output. The screenshots show the real rejection of a 24-byte fixture that has a valid GGUF header but no tensor data: validation and prepare passed, Ollama create failed with `Error: error reading GGUF item 0: EOF`, and verification was skipped. A successful import of a real model file has not been demonstrated.

### Comparison

**Route:** `single page, tab Comparison`

![Two-model comparison with grounded and ungrounded rates](./docs/workflow-images/10-comparison.png)

The **First run** and **Second run** selectors choose saved runs; defaults prefer the newest full run from each distinct model. The tab shows the shared judged-task count, a verification of each run's verdict totals, the decision split between rule and judge decisions, a two-model report table, a verdict chart, a four-axis radar chart, and a rule-based written conclusion. The axes include correct rate, tool-event share, correct rate on grounded tasks, and correct rate on ungrounded tasks.

The comparison panel is disabled with **At least two saved runs are required for comparison; the panel is disabled.** when there are fewer than two saved runs. Missing stored run IDs produce **Both runs need a stored run id; the panel is disabled.** If the selected runs have no shared judged tasks, the app says **No tasks were judged in both selected runs; comparison panels are disabled.** In each case the disabled panel is not rendered.

## 4. Where the numbers come from

Saved run records and task evidence are in [`data/results_log.json`](./data/results_log.json). The existing two-model summary is in [`data/comparison.md`](./data/comparison.md), and the run methods, known gaps, and audit evidence are in [`docs/AUDIT_LOG.md`](./docs/AUDIT_LOG.md).

Read those results with their measured limits: the judge agreed with 8 of 9 decided hand labels; 23 of 150 verdicts moved at least once across rubric revisions; one verdict flipped while the answer and retrieved text were byte-identical; the installed Ollama answer client has no request-timeout parameter (one task took 441 seconds); and the comparison has one full run per model. The R-009 change is evidence of judge nondeterminism on unchanged recorded input, not a model answer change.

The numbers describe this designed corpus, rubric history, judge and machine. The hosted client has been exercised with local mocks and a local fake server, not a commercial provider, so a provider's exact error bodies remain unproven. GGUF import has been demonstrated rejecting an incomplete file; successful loading of a real GGUF model remains unproven.
