#!/usr/bin/env python3
"""Summarize matched whole-task Codex counts and quality for all trials."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
from statistics import median


def interval(values):
    return {"median": median(values), "min": min(values), "max": max(values)}


def aggregate(rows):
    groups = defaultdict(list)
    ids = set()
    for row in rows:
        if row["id"] in ids:
            raise ValueError("Duplicate trial")
        ids.add(row["id"])
        groups[row["scenario"], row["arm"]].append(row)
    if not groups:
        raise ValueError("No completed trials")
    model_settings = {(row["model"], row["effort"]) for row in rows}
    if len(model_settings) != 1:
        raise ValueError("Mixed model or effort")
    model, effort = model_settings.pop()
    result = {"model": model, "effort": effort, "trials": len(rows), "scenarios": {}}
    for scenario in sorted({scenario for scenario, _ in groups}):
        arms = {arm: groups[scenario, arm] for arm in ("baseline", "optimized")}
        repetitions = [[row["repetition"] for row in arm] for arm in arms.values()]
        if any(len(arm) != len(set(arm)) for arm in repetitions) or set(repetitions[0]) != set(repetitions[1]):
            raise ValueError(f"Unmatched trials for {scenario}")
        pair = {}
        for arm, trials in arms.items():
            pair[arm] = {"count": len(trials), "quality_pass": sum(trial["quality"]["pass"] for trial in trials)}
            counts = [trial["usage"] for trial in trials]
            fields = ("input_tokens", "output_tokens", "cached_input_tokens", "reasoning_output_tokens")
            for field in fields:
                values = [usage.get(field) for usage in counts]
                pair[arm][field] = None if None in values else interval(values)
            pair[arm]["total"] = interval([u["input_tokens"] + u["output_tokens"] for u in counts])
            for field in ("seconds", "tools", "read_calls"):
                pair[arm][field] = interval([trial[field] for trial in trials])
        before = pair["baseline"]["total"]["median"]
        after = pair["optimized"]["total"]["median"]
        pair["total_delta_percent"] = 100 * (after / before - 1)
        result["scenarios"][scenario] = pair
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+")
    args = parser.parse_args()
    rows = [json.loads(line) for file in args.files for line in file.read_text().splitlines() if line.strip()]
    try:
        print(json.dumps(aggregate(rows), indent=2, ensure_ascii=False))
    except ValueError as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
