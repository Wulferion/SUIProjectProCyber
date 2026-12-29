import argparse
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen


def main():
    parser = argparse.ArgumentParser(description="Run one evaluation using Open WebUI.")
    parser.add_argument("run_id", nargs="?", default="run-0001")
    parser.add_argument("--tool-id", action="append", help="Open WebUI tool ID; repeat as needed.")
    parser.add_argument("--stream", action="store_true", help="Use Open WebUI's streaming completion API.")
    args = parser.parse_args()
    if not (len(args.run_id) == 8 and args.run_id.startswith("run-") and args.run_id[4:].isdigit()):
        parser.error("run_id must use the format run-0001")

    api_key = os.environ.get("OPEN_WEBUI_API_KEY")
    if not api_key:
        parser.error("set OPEN_WEBUI_API_KEY to an Open WebUI API key")

    evaluation = Path(__file__).resolve().parent
    run = evaluation / "runs" / args.run_id
    response_file = run / "response.md"
    trace_file = run / "trace.jsonl"
    if any(path.exists() and path.stat().st_size for path in (response_file, trace_file)):
        parser.error("the run already has output; refusing to overwrite it")

    metadata = json.loads((run / "metadata.json").read_text(encoding="utf-8"))
    questions = json.loads((evaluation / "questions.json").read_text(encoding="utf-8"))
    question = next((q["prompt"] for q in questions if f"Q{q['id']:02d}" == metadata["question_id"]), None)
    if question is None:
        parser.error(f"unknown question ID: {metadata['question_id']}")

    payload = {
        "model": metadata["model_id"],
        "messages": [
            {"role": "system", "content": (evaluation / "systempromt.txt").read_text(encoding="utf-8")},
            {"role": "user", "content": question},
        ],
        "stream": args.stream,
    }
    if args.tool_id:
        payload["tool_ids"] = args.tool_id

    request = Request(
        "http://localhost:3000/api/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    shared_trace = evaluation.parent / "results" / "trace.jsonl"
    offset = shared_trace.stat().st_size if shared_trace.exists() else 0
    try:
        with urlopen(request, timeout=300) as response:
            if args.stream:
                content_type = response.headers.get_content_type()
                if content_type != "text/event-stream":
                    raise SystemExit(f"Open WebUI returned {content_type}, not a completion stream.")
                parts = []
                pending_calls = set()
                finish_reason = None
                for line in response:
                    if not line.startswith(b"data:"):
                        continue
                    data = line.removeprefix(b"data:").strip()
                    if data == b"[DONE]":
                        break
                    if not data:
                        continue
                    event = json.loads(data)
                    if event.get("error"):
                        raise SystemExit("Open WebUI reported an error in the completion stream.")
                    choices = event.get("choices") or []
                    if not choices:
                        continue
                    if finish_reason == "tool_calls":
                        parts.clear()
                        pending_calls.clear()
                        finish_reason = None
                    choice = choices[0]
                    delta = choice.get("delta") or {}
                    content = delta.get("content")
                    if isinstance(content, str):
                        parts.append(content)
                    for index, call in enumerate(delta.get("tool_calls") or []):
                        pending_calls.add(call.get("index", index))
                    finish_reason = choice.get("finish_reason") or finish_reason
                answer = "".join(parts)
                tool_call_count = len(pending_calls)
            else:
                completion = json.load(response)
                choices = completion.get("choices") or []
                choice = choices[0] if choices else {}
                message = choice.get("message") or {}
                answer = message.get("content")
                tool_call_count = len(message.get("tool_calls") or [])
                finish_reason = choice.get("finish_reason")
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Open WebUI request failed: {exc}") from exc

    has_answer_text = isinstance(answer, str) and bool(answer.strip())
    if tool_call_count or not has_answer_text or (args.stream and finish_reason != "stop"):
        raise SystemExit(
            "Open WebUI did not return a final answer "
            f"(finish_reason={finish_reason!r}, "
            f"has_answer_text={has_answer_text}, tool_calls={tool_call_count})."
        )

    if not shared_trace.exists():
        raise SystemExit("No shared trace found; check that MCP tracing is enabled.")
    with shared_trace.open("rb") as trace:
        trace.seek(offset)
        new_trace = trace.read()
    records = [json.loads(line) for line in new_trace.splitlines()]
    tool_calls = {row["call_id"] for row in records if row["source"] == "mcp" and row["event"] == "tool_call"}
    tool_results = {row["call_id"] for row in records if row["source"] == "mcp" and row["event"] == "tool_result"}
    requests = {row["call_id"] for row in records if row["source"] == "connector" and row["event"] == "http_request"}
    if tool_calls != tool_results or not tool_calls & requests:
        raise SystemExit("No complete Veeam tool trace; check tool selection and MCP configuration.")

    trace_file.write_bytes(new_trace)
    response_file.write_text(answer, encoding="utf-8")
    print(f"Saved response and trace to {run.relative_to(evaluation.parent)}")


if __name__ == "__main__":
    main()
