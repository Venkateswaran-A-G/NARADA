import asyncio
import argparse
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from playwright.async_api import async_playwright


ROOT = Path(__file__).resolve().parents[1]
APP_URL = "http://localhost:8501"
APP_SELECTOR = '[data-testid="stAppViewContainer"]'
IMAGE_DIR = ROOT / "docs" / "workflow-images"
RESULTS_PATH = ROOT / "data" / "results_log.json"


def save_screenshot(page, filename):
    return page.screenshot(path=str(IMAGE_DIR / filename), full_page=False)


async def settle(page):
    await page.wait_for_load_state("networkidle", timeout=90_000)
    await asyncio.sleep(3)
    if await page.locator('[data-testid="stSpinner"]').count():
        raise RuntimeError("spinner remained visible; refusing to save a screenshot")


async def select_tab(page, label):
    tab = page.get_by_role("tab", name=label, exact=True)
    if await tab.count() != 1:
        raise RuntimeError(f"expected one tab named {label!r}")
    await tab.click()
    await settle(page)


async def align_locator(page, locator):
    box = await locator.bounding_box()
    if box is None:
        raise RuntimeError("could not measure the requested screenshot heading")
    await locator.evaluate(
        "element => element.scrollIntoView({ block: 'center', inline: 'nearest' })"
    )
    await settle(page)


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--resume",
        action="store_true",
        help="reuse the already captured single Ask/trace call and capture remaining screens",
    )
    args = parser.parse_args()
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    streamlit = ROOT / ".venv" / "Scripts" / "streamlit.exe"
    if not streamlit.exists():
        raise RuntimeError(f"venv Streamlit executable is missing: {streamlit}")
    with tempfile.NamedTemporaryFile(suffix=".gguf", delete=False) as invalid_file:
        invalid_file.write(
            b"GGUF"
            + struct.pack("<i", 3)
            + struct.pack("<q", 1)
            + struct.pack("<q", 0)
        )
        invalid_gguf = Path(invalid_file.name)

    with RESULTS_PATH.open("r", encoding="utf-8") as handle:
        runs_before = len(json.load(handle))

    server_env = os.environ.copy()
    server_env["PYTHONPATH"] = str(ROOT) + os.pathsep + server_env.get("PYTHONPATH", "")
    server = subprocess.Popen(
        [
            str(streamlit),
            "run",
            str(ROOT / "src" / "ui" / "app.py"),
            "--server.port",
            "8501",
            "--server.headless",
            "true",
        ],
        cwd=ROOT,
        env=server_env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.STDOUT,
    )

    try:
        async with async_playwright() as playwright:
            browser = await playwright.chromium.launch(headless=True)
            page = await browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)

            ready = False
            for _ in range(120):
                if server.poll() is not None:
                    raise RuntimeError("Streamlit exited before the page became ready")
                try:
                    await page.goto(APP_URL, wait_until="domcontentloaded", timeout=3_000)
                    await page.wait_for_selector(APP_SELECTOR, timeout=3_000)
                    ready = True
                    break
                except Exception:
                    await asyncio.sleep(1)
            if not ready:
                raise RuntimeError("Streamlit did not become ready")
            await settle(page)
            await save_screenshot(page, "01-dashboard-on-load.png")

            if not args.resume:
                await select_tab(page, "Ask the agent")
                question = page.get_by_label("Question", exact=True)
                if await question.count() != 1:
                    raise RuntimeError("Question field was not unique")
                await question.fill("What is the status of order ORD-101?")
                use_tools = page.get_by_role("switch", name="Use tools", exact=True)
                if await use_tools.count() != 1:
                    raise RuntimeError("Use tools switch was not unique")
                print(f"USE_TOOLS_SNAPSHOT {await use_tools.aria_snapshot()}")
                if not await use_tools.is_enabled():
                    raise RuntimeError("Use tools switch is disabled")
                if not await use_tools.is_checked():
                    await use_tools.set_checked(True, force=True)
                if not await use_tools.is_checked():
                    raise RuntimeError("Use tools switch did not turn on")
                run_button = page.get_by_role("button", name="Run", exact=True)
                if await run_button.count() != 1:
                    raise RuntimeError("Run button was not unique")
                await run_button.click()
                await page.get_by_text("Judge verdict", exact=True).wait_for(state="visible", timeout=240_000)
                await settle(page)
                await save_screenshot(page, "02-ask-the-agent.png")
                tool_trace = page.get_by_text("mock_order_status", exact=False)
                if await tool_trace.count() == 0:
                    raise RuntimeError("the real answer did not show the expected mock_order_status trace")
                trace_heading = page.get_by_text("Agent trace", exact=True)
                await trace_heading.scroll_into_view_if_needed()
                await settle(page)
                await save_screenshot(page, "03-agent-trace.png")
            else:
                for filename in ("02-ask-the-agent.png", "03-agent-trace.png"):
                    if not (IMAGE_DIR / filename).exists():
                        raise RuntimeError(f"cannot resume without existing screenshot {filename}")

            await select_tab(page, "Run details")
            plotly_charts = page.locator(".js-plotly-plot")
            chart_count = await plotly_charts.count()
            if chart_count < 8:
                raise RuntimeError(f"expected eight run-detail charts, found {chart_count}")
            verdict_heading = page.get_by_text("Verdict distribution", exact=True)
            await align_locator(page, verdict_heading)
            await save_screenshot(page, "04-run-details-verdict.png")
            judge_heading = page.get_by_text("Judge score distribution", exact=True)
            if await judge_heading.count() != 1:
                raise RuntimeError("judge-score chart heading was not unique")
            await align_locator(page, judge_heading)
            await save_screenshot(page, "05-run-details-judge-scores.png")

            await select_tab(page, "Model lab")
            upload = page.locator('input[type="file"]')
            if await upload.count() != 1:
                raise RuntimeError("model uploader was not unique")
            await upload.set_input_files(str(invalid_gguf))
            await settle(page)
            hosted_heading = page.get_by_text("Hosted connection", exact=True)
            await align_locator(page, hosted_heading)
            await save_screenshot(page, "06-model-lab-hosted-inputs.png")
            model_name = page.get_by_label("Ollama model name", exact=True)
            await model_name.fill("workflow-invalid-gguf")
            import_button = page.get_by_role("button", name="Import model", exact=True)
            if await import_button.count() != 1 or not await import_button.is_enabled():
                raise RuntimeError("Import model did not enable after selecting a GGUF file")
            await import_button.click()
            await page.get_by_text("create: failed", exact=True).wait_for(
                state="visible", timeout=120_000
            )
            await page.get_by_text("verify: skipped", exact=True).wait_for(state="visible")
            await settle(page)
            import_stages = page.get_by_text("Import stages", exact=True)
            await align_locator(page, import_stages)
            validate_stage = page.get_by_text("validate: passed", exact=True)
            prepare_stage = page.get_by_text("prepare: passed", exact=True)
            create_stage = page.get_by_text("create: failed", exact=True)
            verify_stage = page.get_by_text("verify: skipped", exact=True)
            for stage_locator in (validate_stage, prepare_stage, create_stage, verify_stage):
                if await stage_locator.count() != 1:
                    raise RuntimeError("an import stage status was missing or ambiguous")
            await align_locator(page, validate_stage)
            await save_screenshot(page, "07-model-lab-import-validate.png")
            await align_locator(page, prepare_stage)
            await save_screenshot(page, "08-model-lab-import-prepare.png")
            await align_locator(page, create_stage)
            await save_screenshot(page, "09-model-lab-import-create-verify.png")
            real_error = page.get_by_text("Error: error reading GGUF item 0: EOF", exact=False)
            if await real_error.count() == 0:
                raise RuntimeError("real Ollama stderr was not visible in the Model lab")

            await select_tab(page, "Comparison")
            comparison = page.get_by_text("Decision split on shared tasks:", exact=False)
            if await comparison.count() != 1:
                raise RuntimeError("comparison decision split was not visible")
            radar_subtitle = page.get_by_text("Four distinct rates with non-zero denominators;", exact=False)
            if await radar_subtitle.count() == 1:
                await align_locator(page, radar_subtitle)
            await save_screenshot(page, "10-comparison.png")

            await browser.close()

        with RESULTS_PATH.open("r", encoding="utf-8") as handle:
            runs_after = len(json.load(handle))
        print(f"RUNS_BEFORE {runs_before}")
        print(f"RUNS_AFTER {runs_after}")
        print(f"SCREENSHOTS {len(list(IMAGE_DIR.glob('*.png')))}")
        if runs_after != runs_before:
            raise RuntimeError("data/results_log.json gained or lost entries during capture")
    finally:
        if server.poll() is None:
            server.terminate()
            try:
                server.wait(timeout=15)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait(timeout=10)
        print(f"STREAMLIT_EXITED {server.poll() is not None}")
        invalid_gguf.unlink(missing_ok=True)


if __name__ == "__main__":
    asyncio.run(main())
