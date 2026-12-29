"""Summarize a graded quiz by model, across repeated Distiller runs. Makes no API calls.

Usage: python scripts/summarize_runs.py evals/results/RUN

Run scripts/grade_quiz.py first. A fact counts as lost in a run when most of
its quiz answers for that run are wrong, so one quiz slip isn't a lost fact.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def spread(values: list[float], fmt: str = ".1%") -> str:
    return f"{sum(values) / len(values):{fmt}} ({min(values):{fmt}} to {max(values):{fmt}})"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Summarize a graded quiz by model.")
    parser.add_argument("results", type=Path)
    folder = parser.parse_args().results.resolve()
    grades = json.loads((folder / "grades.json").read_text(encoding="utf-8"))
    facts = {f["id"]: f for f in json.loads((ROOT / "evals" / "answer_key.json").read_text(encoding="utf-8"))["facts"]}

    groups = defaultdict(list)
    for name in grades["summary"]:
        if name not in ("no_file", "original"):
            info = json.loads((ROOT / "proposals" / name / "run.json").read_text(encoding="utf-8"))
            groups[info["model"], info["effort"], info["prompt_sha256"][:8]].append((name, info))

    answers = defaultdict(list)
    for r in grades["answers"]:
        answers[r["condition"], r["id"]].append(r["passed"])

    for (model, effort, prompt), runs in groups.items():
        rows = [grades["summary"][name] for name, _ in runs]
        print(f"\n== {model}, {effort} effort, prompt {prompt}: {len(runs)} runs")
        for label, key in (("facts correct F01-F30", "F01-F30 overall"), ("critical correct", "critical"), ("obsolete handled", "obsolete")):
            print(f"  {label:<32} {spread([sum(s[key]) / len(s[key]) for s in rows])}")
        for label, key in (("overall retention vs original", "F01-F30 overall vs original"), ("critical retention vs original", "critical vs original")):
            print(f"  {label:<32} {spread([s[key] for s in rows])}")
        print(f"  {'compression (tokens)':<32} {spread([s['compression_tokens'] for s in rows], '.3f')}")
        for label, key in (("conflicts flagged", "conflicts_flagged"), ("conflicts with both values", "conflicts_with_both_values")):
            counts = {i: sum(s[key][i] for s in rows) for i in rows[0][key]}
            print(f"  {label:<32} " + ", ".join(f"{i} {n}/{len(rows)}" for i, n in counts.items()))
        print(f"  {'cost (USD)':<32} {spread([i['cost_usd'] for _, i in runs], '.4f')}")
        print(f"  {'time (s)':<32} {spread([i['duration_seconds'] for _, i in runs], '.0f')}")

        lost = defaultdict(list)
        for fid, fact in facts.items():
            for name, _ in runs:
                got = answers[name, fid]
                if fact["type"] != "contradiction" and got and sum(got) * 2 < len(got):
                    lost[fid].append(name)
        for fid, names in lost.items():
            print(f"  lost: {fid} ({facts[fid]['type']}) in {len(names)}/{len(runs)} runs: {', '.join(names)}")
        worst = max((len(n) for fid, n in lost.items() if facts[fid]["type"] == "critical"), default=0)
        if len(runs) >= 5:
            print(f"  {'PASS' if worst <= len(runs) / 5 else 'FAIL'}  no critical rule lost in more than 1 of 5 runs (worst: {worst}/{len(runs)})")


if __name__ == "__main__":
    main()
