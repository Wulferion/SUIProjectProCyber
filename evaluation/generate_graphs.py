import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    evaluation = Path(__file__).resolve().parent
    by_model = defaultdict(list)
    with (evaluation / "apiscores.csv").open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            run = evaluation / "runs" / row["run_id"]
            if int(row["judge_count"]) != 3:
                raise ValueError(f"{run.name}: skóre API musí vycházet ze tří posudků.")
            judge_totals = []
            for number in (1, 2, 3):
                verdict = json.loads((run / "judges" / f"judge{number}.json").read_text(encoding="utf-8"))
                judge_totals.append(sum(category["score"] for category in verdict["scores"].values()))
            ratio = int(row["actual_requests"]) / int(row["reference_requests"])
            by_model[row["model_id"]].append((
                mean(judge_totals), float(row["api_efficiency_score"]),
                ratio, float(row["median_evidence_selection"]) < 20,
            ))
    if len(by_model) != 5 or any(len(runs) != 36 for runs in by_model.values()):
        raise ValueError("Očekáváno 36 běhů pro každý z pěti modelů.")

    averages = {
        model: (mean(r[0] for r in runs), mean(r[1] for r in runs))
        for model, runs in by_model.items()
    }
    models = sorted(averages, key=lambda model: -sum(averages[model]))
    quality, efficiency = zip(*(averages[model] for model in models))

    fig, ax = plt.subplots(figsize=(11, 4), layout="constrained")
    ax.barh(models, quality, color="#264a73", label="Kvalita odpovědi (max. 90)")
    ax.barh(models, efficiency, left=quality, color="#147a68", label="Efektivita API (max. 10)")
    for position, model in enumerate(models):
        total = sum(averages[model])
        ax.text(total - 0.6, position, f"{total:.2f}".replace(".", ","),
                ha="right", va="center", color="white")
    ax.set(xlim=(0, 100), xlabel="Body", title="Celkové skóre podle modelu")
    ax.invert_yaxis()
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.12), ncol=2)
    fig.savefig(evaluation / "model_scores.png", dpi=300)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 5), layout="constrained")
    ax.boxplot([[r[2] for r in by_model[model]] for model in models], tick_labels=models)
    ax.axhline(1, color="#147a68", linestyle="--", label="Referenční počet požadavků")
    flagged_label = "Nedostatečné podklady"
    for position, model in enumerate(models, start=1):
        flagged = [r[2] for r in by_model[model] if r[3]]
        if flagged:
            offsets = [position + 0.08 * (i - (len(flagged) - 1) / 2) for i in range(len(flagged))]
            ax.scatter(offsets, flagged, marker="x", color="#a52828", zorder=4, label=flagged_label)
            flagged_label = None
    ax.set(ylabel=r"Poměr požadavků $A_q/R_q$", title="Počet HTTP požadavků vůči referenci", ylim=(0, None))
    plt.setp(ax.get_xticklabels(), rotation=20, ha="right")
    ax.legend()
    fig.savefig(evaluation / "api_request_ratios.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    main()
