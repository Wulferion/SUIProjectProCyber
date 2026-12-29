import argparse
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen


MODEL_ID = "glm-5.4"
ALLOWED_SCORES = {
    "factual_accuracy": (0, 20, 40),
    "evidence_selection": (0, 10, 20),
    "handling_uncertainty": (0, 7.5, 15),
    "completeness_and_format": (0, 7.5, 15),
}


def judge_one(run, shared_evidence, api_key):
    output = run / "judges" / "judge1.json"
    if output.exists():
        return "already judged; skipped"

    answer = (run / "response.md").read_text(encoding="utf-8")
    if not answer.strip():
        raise ValueError("the saved response is empty")
    evidence = {
        **shared_evidence,
        "assistant_response": answer,
        "trace_jsonl": (run / "trace.jsonl").read_text(encoding="utf-8"),
    }
    request = Request(
        "http://localhost:3000/api/chat/completions",
        data=json.dumps({
            "model": MODEL_ID,
            "messages": [{
                "role": "user",
                "content": "Judge this one saved response and return only the requested JSON.\n"
                + json.dumps(evidence, ensure_ascii=False),
            }],
            "tool_ids": [],
            "stream": False,
        }).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    print(f"{run.name}: sending request to {MODEL_ID}; waiting for verdict", flush=True)
    with urlopen(request, timeout=900) as response:
        print(f"{run.name}: Open WebUI returned HTTP {response.status}; reading response", flush=True)
        try:
            completion = json.load(response)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Open WebUI returned a non-JSON response: {exc}") from exc
    choices = completion.get("choices") or []
    choice = choices[0] if choices else {}
    message = choice.get("message") or {}
    content = message.get("content")
    if message.get("tool_calls") or choice.get("finish_reason") in ("length", "tool_calls"):
        raise ValueError("the judge did not finish its verdict")
    if not isinstance(content, str) or not content.strip():
        raise ValueError("the judge did not return a verdict")

    print(f"{run.name}: validating verdict (finish_reason={choice.get('finish_reason')!r})", flush=True)
    try:
        verdict = json.loads(content)
    except json.JSONDecodeError as exc:
        hint = " (starts with a Markdown fence)" if content.lstrip().startswith("```") else ""
        raise ValueError(f"judge returned invalid verdict JSON{hint}: {exc}") from exc
    scores = verdict["scores"]
    if scores.keys() != ALLOWED_SCORES.keys():
        raise ValueError("verdict has unexpected score categories")
    for category, allowed in ALLOWED_SCORES.items():
        details = scores[category]
        score = details["score"]
        refs = details["evidence_refs"]
        if type(score) not in (int, float) or score not in allowed:
            raise ValueError(f"invalid score for {category}")
        if not isinstance(details["justification"], str) or not isinstance(refs, list):
            raise ValueError(f"invalid justification or evidence references for {category}")
        if not all(isinstance(ref, str) for ref in refs):
            raise ValueError(f"invalid evidence reference for {category}")
    if not isinstance(verdict["findings"], list) or not isinstance(verdict["overall_comment"], str):
        raise ValueError("verdict must include a findings array and an overall comment")

    result = {
        "schema_version": "1.0",
        "run_id": run.name,
        "question_id": shared_evidence["question_id"],
        "judge_id": MODEL_ID,
        "scores": scores,
        "findings": verdict["findings"],
        "overall_comment": verdict["overall_comment"],
    }
    print(f"{run.name}: verdict validated; writing {output.name}", flush=True)
    with output.open("x", encoding="utf-8") as file:
        file.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    return "saved judges/judge1.json"


def main():
    parser = argparse.ArgumentParser(description="Judge saved evaluation responses in Open WebUI.")
    parser.add_argument("--repetition", type=int, choices=(1, 2, 3), help="Judge all runs for this repetition.")
    args = parser.parse_args()

    evaluation = Path(__file__).resolve().parent
    runs_dir = evaluation / "runs"
    if args.repetition is None:
        candidates = [runs_dir / run_id / "metadata.json" for run_id in ("run-0001", "run-0004", "run-0007")]
    else:
        candidates = sorted(runs_dir.glob("run-????/metadata.json"))

    selected = {}
    for path in candidates:
        metadata = json.loads(path.read_text(encoding="utf-8"))
        if args.repetition is None or metadata["repetition"] == args.repetition:
            selected[path.parent] = metadata["question_id"]
    pending = {run: qid for run, qid in selected.items() if not (run / "judges" / "judge1.json").exists()}
    print(f"Selected {len(selected)} runs; {len(selected) - len(pending)} already judged; {len(pending)} pending.")
    if not pending:
        return

    api_key = os.environ.get("OPEN_WEBUI_API_KEY")
    if not api_key:
        raise SystemExit("Set OPEN_WEBUI_API_KEY to an Open WebUI API key first.")

    questions = {
        f"Q{q['id']:02d}": q["prompt"]
        for q in json.loads((evaluation / "questions.json").read_text(encoding="utf-8"))
    }
    mvp = (evaluation.parent / "design" / "mvp.md").read_text(encoding="utf-8").splitlines()
    expected_results = {}
    for line in mvp:
        if line.startswith("| "):
            cells = line.split("|")
            number = cells[1].strip()
            if number.isdecimal():
                expected_results[f"Q{int(number):02d}"] = cells[-2].strip()

    fixture = (evaluation / "fake_data.md").read_text(encoding="utf-8")
    fixture = fixture.split("\n### Fake API details that affect counts", 1)[0].strip()
    task_history = fixture.split("## Run and task history\n", 1)[1]
    task_history = task_history.split("\n## Checks for evaluating answers", 1)[0].strip()
    rubric_rows = tuple(f"| {name.replace('_', ' ').capitalize()} |" for name in ALLOWED_SCORES)
    shared_evidence = {
        "rubric": "\n".join(line for line in mvp if line.startswith(rubric_rows)),
        "output_format": {
            "scores": {
                name: {"score": f"one number from {allowed}", "justification": "text", "evidence_refs": ["ID"]}
                for name, allowed in ALLOWED_SCORES.items()
            },
            "findings": [
                {"category": "score category", "severity": "text", "description": "text",
                 "observed": "text", "expected": "text", "evidence_refs": ["ID"]},
            ],
            "overall_comment": "text",
        },
        "output_rules": "Use an empty findings array if there are no findings. Do not score API efficiency.",
    }
    evidence_by_question = {
        qid: {
            **shared_evidence,
            "question_id": qid,
            "question": questions[qid],
            "expected_result": expected_results[qid],
            "fixture_answer_key": task_history if qid == "Q01" else fixture,
        }
        for qid in set(pending.values())
    }
    print(f"Starting {len(pending)} judgments with {MODEL_ID} (up to 3 concurrent requests)", flush=True)
    failed = False
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {
            run.name: pool.submit(judge_one, run, evidence_by_question[qid], api_key)
            for run, qid in pending.items()
        }
        for run_id, job in jobs.items():
            try:
                print(f"{run_id}: {job.result()}", flush=True)
            except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
                failed = True
                print(f"{run_id}: judging failed: {exc}", flush=True)
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
