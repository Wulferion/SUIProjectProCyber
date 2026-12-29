import json
from collections import defaultdict
from pathlib import Path
from statistics import mean, median


def main():
    evaluation = Path(__file__).resolve().parent
    references = {}
    for line in (evaluation.parent / "design" / "mvp.md").read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.split("|")]
        if len(cells) > 3 and cells[1].isdecimal() and cells[3].isdecimal():
            references[f"Q{int(cells[1]):02d}"] = int(cells[3])

    criteria = ("factual_accuracy", "evidence_selection", "handling_uncertainty", "completeness_and_format")
    by_model = defaultdict(dict)
    for metadata_file in sorted((evaluation / "runs").glob("run-????/metadata.json")):
        run = metadata_file.parent
        metadata = json.loads(metadata_file.read_text(encoding="utf-8"))
        question = metadata["question_id"]
        model_runs = by_model[metadata["model_id"]]
        key = (question, metadata["repetition"])
        if key in model_runs:
            raise ValueError(f"{run.name}: duplicitní běh pro model, otázku a opakování.")

        verdicts = [
            json.loads((run / "judges" / f"judge{number}.json").read_text(encoding="utf-8"))["scores"]
            for number in (1, 2, 3)
        ]
        scores = [[verdict[criterion]["score"] for verdict in verdicts] for criterion in criteria]
        requests = 0
        with (run / "trace.jsonl").open(encoding="utf-8") as trace:
            for line in trace:
                if line.strip():
                    event = json.loads(line)
                    if event["source"] == "connector" and event["event"] == "http_request":
                        requests += 1
        efficiency = 0
        if requests and median(scores[1]) == 20:
            efficiency = 10 * min(1, references[question] / requests)
        model_runs[key] = (*map(mean, scores), efficiency, requests)

    questions = [f"Q{number:02d}" for number in range(1, 13)]
    repetitions = (1, 2, 3)
    expected = {(question, repetition) for question in questions for repetition in repetitions}
    if len(by_model) != 5 or any(runs.keys() != expected for runs in by_model.values()):
        raise ValueError("Očekáváno všech 12 otázek ve třech opakováních pro každý z pěti modelů.")

    results = []
    for model, runs in by_model.items():
        *categories, efficiency, requests = map(mean, zip(*runs.values()))
        quality = sum(categories)
        results.append((quality + efficiency, model, quality, efficiency, requests, categories))
    results.sort(key=lambda result: (-result[0], result[1]))

    summary = [
        "| Model | Kvalita odpovědi (max. 90) | Efektivita API (max. 10) | Celkem (max. 100) | Průměrný počet HTTP požadavků na test |",
        "|---|---:|---:|---:|---:|",
    ]
    detail = [
        "| Model | Věcná správnost (max. 40) | Výběr podkladů (max. 20) | Zacházení s nejistotou (max. 15) | Úplnost a forma (max. 15) | Efektivita API (max. 10) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for total, model, quality, efficiency, requests, categories in results:
        qf, ef, tf, rf = (f"{value:.2f}".replace(".", ",") for value in (quality, efficiency, total, requests))
        summary.append(f"| `{model}` | {qf} | {ef} | **{tf}** | {rf} |")
        cells = " | ".join(f"{value:.2f}".replace(".", ",") for value in (*categories, efficiency))
        detail.append(f"| `{model}` | {cells} |")

    models = [result[1] for result in results]
    question_rows = {question: [question] for question in questions}
    variation = [
        "| Model | Směrodatná odchylka (body) | Nejlépe hodnocená otázka | Nejhůře hodnocená otázka |",
        "|---|---:|---|---|",
    ]
    for model in models:
        question_means = {}
        for question in questions:
            totals = [sum(by_model[model][question, repetition][:-1]) for repetition in repetitions]
            average = mean(totals)
            question_means[question] = average
            cell = f"{average:.2f} ({min(totals):.2f}–{max(totals):.2f})"
            question_rows[question].append(cell.replace(".", ","))

        center = mean(question_means.values())
        deviation = mean((value - center) ** 2 for value in question_means.values()) ** 0.5
        highest, lowest = max(question_means.values()), min(question_means.values())
        best = ", ".join(q for q in questions if question_means[q] == highest)
        worst = ", ".join(q for q in questions if question_means[q] == lowest)
        scores = f"{deviation:.2f} | {best} ({highest:.2f}) | {worst} ({lowest:.2f})"
        variation.append(f"| `{model}` | {scores.replace('.', ',')} |")

    per_question = [
        "| Otázka | " + " | ".join(f"`{model}`" for model in models) + " |",
        "|---|" + "---:|" * len(models),
        *("| " + " | ".join(cells) + " |" for cells in question_rows.values()),
    ]
    output = [
        *summary, "", *detail, "",
        "## Celkové skóre po otázkách", "",
        "Průměr (minimum–maximum) celkového skóre z připravených tří opakování; maximum je 100 bodů.",
        "", *per_question, "",
        "## Kolísání skóre mezi otázkami", "",
        "Směrodatná odchylka je vypočtena z průměrných skóre všech 12 otázek pro daný model.",
        "", *variation, "",
    ]
    (evaluation / "scores.md").write_text("\n".join(output), encoding="utf-8")


if __name__ == "__main__":
    main()
