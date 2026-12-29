import csv
import json
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1]
    references = {}
    for line in (root / "design" / "mvp.md").read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.split("|")]
        if len(cells) > 3 and cells[1].isdecimal() and cells[3].isdecimal():
            references[f"Q{int(cells[1]):02d}"] = int(cells[3])

    rows = []
    for metadata_file in sorted((root / "evaluation" / "runs").glob("run-????/metadata.json")):
        run = metadata_file.parent
        metadata = json.loads(metadata_file.read_text(encoding="utf-8"))
        reference = references[metadata["question_id"]]

        actual = 0
        with (run / "trace.jsonl").open(encoding="utf-8") as trace:
            for line in trace:
                if line.strip():
                    event = json.loads(line)
                    if event.get("source") == "connector" and event.get("event") == "http_request":
                        actual += 1

        evidence_scores = []
        for judge_file in run.glob("judges/judge*.json"):
            verdict = json.loads(judge_file.read_text(encoding="utf-8"))
            evidence_scores.append(verdict["scores"]["evidence_selection"]["score"])
        evidence_scores.sort()
        count = len(evidence_scores)
        median = None
        if count:
            middle = count // 2
            median = evidence_scores[middle]
            if count % 2 == 0:
                median = (evidence_scores[middle - 1] + median) / 2

        if actual == 0:
            efficiency = 0
        elif median is None:
            efficiency = None
        else:
            efficiency = 10 * min(1, reference / actual) if median == 20 else 0
        rows.append([
            metadata["run_id"], metadata["question_id"], metadata["model_id"], metadata["repetition"],
            reference, actual, count, median, efficiency,
        ])

    output = root / "evidence" / "apiscores.csv"
    output.parent.mkdir(exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            "run_id", "question_id", "model_id", "repetition", "reference_requests",
            "actual_requests", "judge_count", "median_evidence_selection", "api_efficiency_score",
        ])
        writer.writerows(rows)


if __name__ == "__main__":
    main()
