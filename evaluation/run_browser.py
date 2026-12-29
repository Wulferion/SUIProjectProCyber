import argparse
import json
import os
from pathlib import Path

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright


def run_one(page, run, prompts, shared_trace, *, require_tool_trace):
    response_file = run / "response.md"
    trace_file = run / "trace.jsonl"
    metadata = json.loads((run / "metadata.json").read_text(encoding="utf-8"))
    model_id = metadata["model_id"]
    question = prompts[metadata["question_id"]]

    page.goto(f"http://localhost:3000/?models={model_id}", wait_until="domcontentloaded")
    composer = page.locator("#chat-input")
    composer.press("Control+a")
    composer.press("Backspace")
    composer.press_sequentially(question, delay=15)
    if not require_tool_trace and not shared_trace.exists():
        raise SystemExit("No shared trace found; check that MCP tracing is enabled.")
    offset = shared_trace.stat().st_size if shared_trace.exists() else 0
    page.locator("#send-message-button").click()
    page.wait_for_url("**/c/*", wait_until="commit", timeout=15_000)
    page.evaluate("""() => {
        navigator.clipboard.writeText = async text => { window.__veeamEvalAnswer = text; };
        navigator.clipboard.write = async items => {
            const item = items.find(entry => entry.types.includes("text/plain"));
            if (item) window.__veeamEvalAnswer = await (await item.getType("text/plain")).text();
        };
    }""")
    copy_button = page.locator('button.copy-response-button[aria-label="Copy"]').last
    timed_out = False
    try:
        copy_button.wait_for(state="visible", timeout=900_000)
    except PlaywrightTimeoutError:
        timed_out = True
        trace_file.touch(exist_ok=True)
        response_file.write_text("Timed out after 15 minutes — score: 0 points.\n", encoding="utf-8")
        print(f"{run.name} timed out; stopping its Open WebUI tasks.", flush=True)
        page.evaluate("""async () => {
            const chatId = encodeURIComponent(location.pathname.split("/").pop());
            const token = localStorage.getItem("token");
            const headers = token ? { Authorization: `Bearer ${token}` } : {};
            const signal = AbortSignal.timeout(15_000);
            const activeTasks = async () => {
                const response = await fetch(`/api/tasks/chat/${chatId}`, { headers, signal });
                if (!response.ok) throw new Error(`Cannot verify chat tasks (HTTP ${response.status})`);
                const { task_ids } = await response.json();
                if (!Array.isArray(task_ids)) throw new Error("Cannot verify chat tasks");
                return task_ids;
            };
            for (const id of await activeTasks()) {
                const response = await fetch(`/api/tasks/stop/${encodeURIComponent(id)}`, {
                    method: "POST", headers, signal,
                });
                if (!response.ok && response.status !== 404)
                    throw new Error(`Cannot stop chat task (HTTP ${response.status})`);
            }
            while ((await activeTasks()).length)
                await new Promise(resolve => setTimeout(resolve, 500));
        }""")
    else:
        copy_button.click()
        page.wait_for_function("typeof window.__veeamEvalAnswer === 'string'", timeout=5_000)
        answer = page.evaluate("window.__veeamEvalAnswer")
        message = page.evaluate("""async () => {
            const chatId = location.pathname.split("/").pop();
            const token = localStorage.getItem("token");
            const headers = token ? { Authorization: `Bearer ${token}` } : {};
            const response = await fetch(`/api/v1/chats/${encodeURIComponent(chatId)}`, { headers });
            if (!response.ok) throw new Error(`Chat lookup failed (HTTP ${response.status})`);
            const { chat } = await response.json();
            const message = chat?.history?.messages?.[chat.history.currentId];
            return { model: message?.model, role: message?.role, error: Boolean(message?.error) };
        }""")

        if message.get("model") != model_id:
            raise SystemExit(f"Expected model {model_id!r}, but Open WebUI used {message.get('model')!r}.")
        if message.get("role") != "assistant" or message.get("error") or not answer.strip():
            raise SystemExit("Open WebUI did not return a final assistant reply.")

    if not shared_trace.exists():
        raise SystemExit("No shared trace found; check that MCP tracing is enabled.")
    with shared_trace.open("rb") as trace:
        if trace.seek(0, os.SEEK_END) < offset:
            raise SystemExit("The shared trace was truncated during the run.")
        trace.seek(offset)
        new_trace = trace.read()
    records = [json.loads(line) for line in new_trace.splitlines()]
    calls = {row["call_id"] for row in records if row["source"] == "mcp" and row["event"] == "tool_call"}
    results = {row["call_id"] for row in records if row["source"] == "mcp" and row["event"] == "tool_result"}
    requests = {row["call_id"] for row in records if row["source"] == "connector"}
    if calls != results or requests - calls:
        raise SystemExit("Incomplete MCP trace; stopping before the next run.")
    if require_tool_trace and not timed_out and not requests:
        raise SystemExit("No complete Veeam tool trace; check that the model preset enables VeeamMCP.")

    trace_file.write_bytes(new_trace)
    if not timed_out:
        response_file.write_text(answer, encoding="utf-8")
    print(f"Saved response and trace to evaluation/runs/{run.name}", flush=True)


def main():
    parser = argparse.ArgumentParser(description="Run evaluations through Open WebUI in Brave.")
    parser.add_argument("--batch", action="store_true", help="Run all unfinished evaluation runs in order.")
    args = parser.parse_args()

    evaluation = Path(__file__).resolve().parent
    runs_dir = evaluation / "runs"
    runs = sorted(path for path in runs_dir.glob("run-????") if path.is_dir())
    if not args.batch:
        runs = [runs_dir / "run-0001"]

    pending = []
    for run in runs:
        response_file = run / "response.md"
        trace_file = run / "trace.jsonl"
        has_response = response_file.exists() and response_file.stat().st_size > 0
        if args.batch and has_response and trace_file.is_file():
            continue
        if has_response or (trace_file.exists() and trace_file.stat().st_size > 0):
            raise SystemExit(f"{run.name} already has output; refusing to overwrite it.")
        pending.append(run)
    if not pending:
        print("No unfinished evaluation runs.")
        return

    executable = os.environ.get("BRAVE_EXECUTABLE")
    profile = os.environ.get("VEEAM_EVAL_BROWSER_PROFILE")
    if not executable or not profile:
        raise SystemExit("Set BRAVE_EXECUTABLE and VEEAM_EVAL_BROWSER_PROFILE first.")
    questions = json.loads((evaluation / "questions.json").read_text(encoding="utf-8"))
    prompts = {f"Q{q['id']:02d}": q["prompt"] for q in questions}
    shared_trace = evaluation.parent / "results" / "trace.jsonl"

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch_persistent_context(
            user_data_dir=profile, executable_path=executable, headless=False,
        )
        try:
            page = browser.pages[0] if browser.pages else browser.new_page()
            for index, run in enumerate(pending, start=1):
                print(f"[{index}/{len(pending)}] Running {run.name}", flush=True)
                run_one(page, run, prompts, shared_trace, require_tool_trace=not args.batch)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
