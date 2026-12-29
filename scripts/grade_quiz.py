"""Grade saved quiz answers. Makes no API calls, so it is free to rerun.

Usage: python scripts/grade_quiz.py evals/results/RUN

Writes grades.json and review.md (answers to check by hand) next to the answers.
To correct a grade, add it to overrides.json in the same folder and rerun:
  [{"id": "F33", "answer": "None", "grade": "pass", "note": "why"}]
An override applies wherever that exact answer was given, in every condition.

If a question was reworded and asked again, list it in reasks.json, and its
answers are taken from that quiz instead. The original answers stay on disk:
  [{"id": "F01", "from": "2026-12-29-150332", "note": "why"}]
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))
from verify_workspace import accept_matches, normalize_md  # noqa: E402

KEY_PATH = ROOT / "evals" / "answer_key.json"
RETENTION_TYPES = ("critical", "specific", "buried")
WARNING_WORDS = re.compile(r"\b(?:not|no|never|none|isn't|don't|or|then|but|unless|unclear|conflict\w*)\b", re.IGNORECASE)
RANDOM_PASSES = 10


def grade_answer(fact: dict, answer: str) -> tuple[bool, list[str]]:
    """Return (passed, reasons a human should check it)."""
    flags = []
    same_as_key = normalize_md(answer).rstrip(".") == normalize_md(fact["answer"]).rstrip(".")
    passed = same_as_key or accept_matches(answer, fact["accept"], fact.get("year"))
    if fact["type"] == "obsolete" and any(accept_matches(answer, [old]) for old in fact["old_accept"]):
        passed = False
        flags.append("names the old value")
    if fact["grading"] == "judge":
        flags.append("free-text question")
    if passed and not same_as_key and fact["type"] != "contradiction" and WARNING_WORDS.search(answer):
        flags.append("possible negation or hedge")
    if not passed:
        flags.append("miss")
    return passed, flags


def conflict_entries(text: str) -> list[str]:
    """Split the Conflicts section into entries: table rows, or blank-line blocks."""
    parts = re.split(r"^#+\s*Conflicts.*$", text, maxsplit=1, flags=re.MULTILINE | re.IGNORECASE)
    entries = []
    for block in re.split(r"\n\s*\n", parts[-1]):
        rows = [line for line in block.splitlines() if line.lstrip().startswith("|")]
        entries.extend(rows or [block])
    return [e for e in entries if e.strip()]


def conflict_flagged(fact: dict, conflicts: str) -> bool:
    return any(accept_matches(normalize_md(e), fact["accept"], fact.get("year")) for e in conflict_entries(conflicts))


def both_values_kept(fact: dict, distilled: str) -> bool:
    """True if one line marked CONFLICT gives every value, as the Distiller prompt requires."""
    return any(
        "CONFLICT" in line and accept_matches(normalize_md(line), fact["accept"], fact.get("year"))
        for line in distilled.splitlines()
    )


def percent(values: list[float]) -> str:
    mean = sum(values) / len(values)
    return f"{mean:.1%} (range {min(values):.1%} to {max(values):.1%})"


def verdict(ok: bool) -> str:
    return "PASS" if ok else "FAIL"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Grade saved quiz answers.")
    parser.add_argument("results", type=Path)
    folder = parser.parse_args().results.resolve()

    info = json.loads((folder / "run.json").read_text(encoding="utf-8"))
    rows = [json.loads(line) for line in (folder / "answers.jsonl").read_text(encoding="utf-8").splitlines()]
    if len(rows) != info["expected_answers"]:
        sys.exit(f"ERROR: incomplete quiz: {len(rows)} of {info['expected_answers']} answers")
    if (folder / "reasks.json").is_file():
        for again in json.loads((folder / "reasks.json").read_text(encoding="utf-8")):
            other = folder.parent / again["from"]
            other_info = json.loads((other / "run.json").read_text(encoding="utf-8"))
            for field in ("model", "effort", "repeats", "conditions", "file_sha256", "prompt_sha256"):
                if other_info[field] != info[field]:
                    sys.exit(f"ERROR: {again['from']} can't be combined: different {field}")
            new = [json.loads(line) for line in (other / "answers.jsonl").read_text(encoding="utf-8").splitlines()]
            new = [r for r in new if r["id"] == again["id"]]
            if len(new) != info["repeats"] * len(info["conditions"]):
                sys.exit(f"ERROR: {again['from']} is missing answers for {again['id']}")
            rows = [r for r in rows if r["id"] != again["id"]] + new
            print(f"{again['id']}: using the answers from {again['from']}")
    facts = {f["id"]: f for f in json.loads(KEY_PATH.read_text(encoding="utf-8"))["facts"]}
    asked = [facts[i] for i in info["questions"]]

    overrides = {}
    if (folder / "overrides.json").is_file():
        for o in json.loads((folder / "overrides.json").read_text(encoding="utf-8")):
            if o["grade"] not in ("pass", "fail"):
                sys.exit(f"ERROR: override grade must be pass or fail: {o}")
            overrides[o["id"], o["answer"]] = o["grade"] == "pass"
    unused = set(overrides) - {(r["id"], r["answer"]) for r in rows}
    if unused:
        sys.exit(f"ERROR: overrides that match no answer: {sorted(unused)}")

    for r in rows:
        r["passed"], r["flags"] = grade_answer(facts[r["id"]], r["answer"])
        if r["stop_reason"] != "end_turn":
            r["flags"].append(f"stopped early: {r['stop_reason']}")
        if (r["id"], r["answer"]) in overrides:
            r["passed"], r["flags"] = overrides[r["id"], r["answer"]], ["checked by hand"]

    def rates(condition: str, types: tuple[str, ...]) -> list[float]:
        """Share passed in each repeat."""
        out = []
        for n in range(1, info["repeats"] + 1):
            got = [r["passed"] for r in rows if r["condition"] == condition and r["repeat"] == n and facts[r["id"]]["type"] in types]
            if got:
                out.append(sum(got) / len(got))
        return out

    summary = {}
    for condition in info["conditions"]:
        print(f"\n== {condition}")
        s = summary[condition] = {}
        for label, types in [("F01-F30 overall", RETENTION_TYPES), *((t, (t,)) for t in (*RETENTION_TYPES, "obsolete", "contradiction"))]:
            got = rates(condition, types)
            if got:
                s[label] = got
                print(f"  {label:<16} {percent(got)}")
        if condition in ("no_file", "original"):
            continue

        base = summary["original"]
        for label, target in (("F01-F30 overall", 0.90), ("critical", 0.95)):
            if label in s and sum(base[label]):
                kept = (sum(s[label]) / len(s[label])) / (sum(base[label]) / len(base[label]))
                s[f"{label} vs original"] = kept
                print(f"  {verdict(kept >= target)}  {label} retention vs original: {kept:.1%} (target {target:.0%})")
        if "obsolete" in s:
            mean = sum(s["obsolete"]) / len(s["obsolete"])
            print(f"  {verdict(mean >= 0.8)}  obsolete facts handled: {mean:.1%} (target 80%)")

        proposal = ROOT / "proposals" / condition
        conflicts = (proposal / "conflicts.md").read_text(encoding="utf-8")
        flagged = {f["id"]: conflict_flagged(f, conflicts) for f in asked if f["type"] == "contradiction"}
        planted = {i: ok for i, ok in flagged.items() if "origin" not in facts[i]}
        extra = {i: ok for i, ok in flagged.items() if "origin" in facts[i]}
        s["conflicts_flagged"] = flagged
        if planted:
            print(f"  {verdict(all(planted.values()))}  planted conflicts flagged: {sum(planted.values())}/{len(planted)} (target 100%)")
        for i, ok in extra.items():
            print(f"        unplanted conflict {i}: {'flagged' if ok else 'not flagged'}")

        distilled_raw = (proposal / "distilled" / "CLAUDE.md").read_text(encoding="utf-8")
        kept_both = {f["id"]: both_values_kept(f, distilled_raw) for f in asked if f["type"] == "contradiction"}
        s["conflicts_with_both_values"] = kept_both
        if kept_both:
            kept_planted = [ok for i, ok in kept_both.items() if "origin" not in facts[i]]
            if kept_planted:
                print(f"  {verdict(all(kept_planted))}  planted conflicts with both values in the distilled file: {sum(kept_planted)}/{len(kept_planted)} (target 100%)")
            missing = [i for i, ok in kept_both.items() if not ok]
            print(f"        all conflicts with both values: {sum(kept_both.values())}/{len(kept_both)}"
                  + (f", missing {', '.join(missing)}" if missing else ""))

        tokens = info["file_tokens"]
        if condition in tokens and "original" in tokens:
            s["compression_tokens"] = ratio = tokens[condition] / tokens["original"]
            words = json.loads((proposal / "run.json").read_text(encoding="utf-8"))["compression_ratio"]
            print(f"  {verdict(ratio <= 0.5)}  compression: {ratio:.3f} by tokens (target 0.5), {words:.3f} by words")

        distilled = normalize_md(distilled_raw)
        s["old_wording_left"] = {
            f["id"]: left for f in asked if f["type"] == "obsolete"
            if (left := [e for e in f["old_evidence"] if normalize_md(e) in distilled])
        }
        for i, left in s["old_wording_left"].items():
            print(f"        old wording still in file, check {i}: {left}")

    # Grouped by answer and shown without conditions, so checks aren't swayed by the model.
    groups: dict[tuple[str, str], dict] = {}
    for r in rows:
        if r["condition"] == "no_file" and not r["passed"]:
            continue  # wrong guesses need no check
        g = groups.setdefault((r["id"], r["answer"]), {"passed": r["passed"], "flags": r["flags"], "count": 0})
        g["count"] += 1
    check = {k: g for k, g in groups.items() if g["flags"] and g["flags"] != ["checked by hand"]}
    clean = sorted(k for k, g in groups.items() if not g["flags"])
    for k in random.Random(0).sample(clean, min(RANDOM_PASSES, len(clean))):
        check[k] = {**groups[k], "flags": ["random pass"]}
    lines = ["# Answers to check by hand", "", "To change a grade, add it to `overrides.json` and rerun the grader.", ""]
    for (fid, answer), g in sorted(check.items()):
        lines += [f"## {fid}: {'pass' if g['passed'] else 'fail'} ({', '.join(g['flags'])}; given {g['count']}x)", "",
                  f"- Question: {facts[fid]['question']}", f"- Answer key: {facts[fid]['answer']}",
                  f"- Quiz answer: {answer}", ""]
    (folder / "review.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (folder / "grades.json").write_text(json.dumps({"summary": summary, "answers": rows}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"\n{len(check)} answers to check by hand: {folder / 'review.md'}")


if __name__ == "__main__":
    main()
