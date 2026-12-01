import csv
import json
import math
import sys
from collections import defaultdict
from scipy.stats import spearmanr

if len(sys.argv) != 3 or sys.argv[1] not in {"dev", "test"}:
    raise SystemExit("用法: python scripts/score_predictions.py dev|test predictions.jsonl")

mode, path = sys.argv[1:]

expected = (
    ["STSBenchmark-dev"]
    if mode == "dev"
    else [
        "STS12", "STS13", "STS14", "STS15", "STS16",
        "STSBenchmark", "SICKRelatedness",
    ]
)

groups = defaultdict(list)

with open(path, encoding="utf-8") as source:
    for line_number, line in enumerate(source, 1):
        row = json.loads(line)
        gold = float(row["gold"])
        pred = float(row["pred"])

        if not (math.isfinite(gold) and math.isfinite(pred)):
            raise ValueError(f"第 {line_number} 行包含非有限数值")

        groups[row["task"]].append((gold, pred))

if set(groups) != set(expected):
    raise ValueError(f"任务不完整：实际 {sorted(groups)}，预期 {expected}")

writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(["task", "pairs", "spearman_x100"])

rounded_scores = []

for task in expected:
    gold, pred = zip(*groups[task])
    score = float(spearmanr(gold, pred).statistic) * 100

    if not math.isfinite(score):
        raise ValueError(f"{task} 的 Spearman 不是有限值")

    rounded = float(f"{score:.2f}")
    rounded_scores.append(rounded)
    writer.writerow([task, len(gold), f"{rounded:.2f}"])

writer.writerow([
    "Mean",
    sum(len(groups[task]) for task in expected),
    f"{sum(rounded_scores) / len(rounded_scores):.2f}",
])
