"""Run the Distiller agent once and save its proposal under proposals/.

Usage: python scripts/run_distiller.py [--model MODEL] [--effort LEVEL] [--input PATH]

The API key is read only from CONTEXT_JANITOR_API_KEY.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPOSALS = ROOT / "proposals"
PROMPT_PATH = ROOT / "agents" / "distiller.md"

API_KEY_VAR = "CONTEXT_JANITOR_API_KEY"
API_URL = "https://api.anthropic.com"
MAX_TOKENS = 64000
EFFORT_LEVELS = ("low", "medium", "high", "xhigh", "max")
SECTIONS = ("distilled", "cut_log", "conflicts")

# USD per million tokens: (input, output, largest prompt the price applies to).
PRICES = {
    "claude-haiku-5-5": (0.10, 0.50, 100_000),
    "claude-sonnet-5-5": (2.00, 10.00, None),
    "claude-opus-5-5": (4.00, 20.00, None),
    "claude-sonnet-5-6": (2.00, 10.00, None),
    "claude-opus-5-6": (4.00, 20.00, None),
}


def fail(message: str) -> None:
    sys.exit(f"ERROR: {message}")


def safe_path(path: Path) -> Path:
    """Resolve path (following links) and refuse anything outside proposals/."""
    resolved = path.resolve()
    # PROPOSALS is deliberately not resolved: if proposals/ is itself a link to
    # somewhere else, resolved paths land outside it and are refused.
    if PROPOSALS not in resolved.parents:
        fail(f"refusing to write outside proposals/: {resolved}")
    return resolved


def write_file(path: Path, text: str) -> None:
    target = safe_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    # Mode "x" never overwrites an existing file.
    with open(target, "x", encoding="utf-8", newline="\n") as f:
        f.write(text)


def parse_sections(raw: str) -> tuple[dict[str, str], list[str]]:
    """Return the sections found, and the names of any missing or empty ones.

    If a closing tag is missing, the section ends where the next one opens. It
    never ends at the end of the text, since that could hide a cut-off response.
    """
    found = {}
    for name in SECTIONS:
        others = "|".join(s for s in SECTIONS if s != name)
        match = re.search(rf"^<{name}>(.*?)(?:</{name}>|^(?=<(?:{others})>))", raw, re.DOTALL | re.MULTILINE)
        if match and match.group(1).strip():
            found[name] = match.group(1).strip() + "\n"
    return found, [name for name in SECTIONS if name not in found]


def unclosed_sections(raw: str) -> list[str]:
    return [name for name in SECTIONS if f"</{name}>" not in raw]


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float | None:
    """Return the cost, or None if the price table doesn't cover this prompt size."""
    input_price, output_price, max_prompt = PRICES[model]
    if max_prompt is not None and input_tokens > max_prompt:
        return None
    return round((input_tokens * input_price + output_tokens * output_price) / 1_000_000, 6)


def git_state() -> tuple[str | None, bool | None]:
    """Return (commit hash, has uncommitted changes), or None for what git can't say."""

    def git(*args: str) -> str | None:
        try:
            result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        except OSError:
            return None
        return result.stdout.strip() if result.returncode == 0 else None

    # Untracked files count as uncommitted, the same as in git status.
    status = git("status", "--porcelain")
    return git("rev-parse", "HEAD"), None if status is None else bool(status)


def call_model(api_key: str, model: str, effort: str, system: str, user: str):
    try:
        import anthropic
    except ImportError:
        fail(f"the anthropic package is missing. Run: {sys.executable} -m pip install anthropic")

    # API error text is safe to show, but connection errors can quote request
    # headers (which hold the key), so only their type is reported.
    try:
        # base_url is explicit so ANTHROPIC_BASE_URL can't send the key elsewhere.
        client = anthropic.Anthropic(api_key=api_key, base_url=API_URL)
        with client.messages.stream(
            model=model,
            max_tokens=MAX_TOKENS,
            thinking={"type": "adaptive"},
            output_config={"effort": effort},
            system=system,
            messages=[{"role": "user", "content": user}],
        ) as stream:
            return stream.get_final_message()
    except anthropic.AuthenticationError:
        fail(f"the API rejected the key in {API_KEY_VAR}.")
    except anthropic.APIStatusError as e:
        fail(f"API error {e.status_code}: {e.message}")
    except Exception as e:
        fail(f"request failed ({type(e).__name__}).")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Distiller agent once.")
    parser.add_argument("--model", default="claude-haiku-5-5", choices=list(PRICES))
    parser.add_argument("--effort", default="medium", choices=EFFORT_LEVELS, help="thinking effort")
    parser.add_argument("--input", type=Path, default=ROOT / "workspace" / "CLAUDE.md")
    args = parser.parse_args()

    api_key = os.environ.get(API_KEY_VAR, "").strip()
    if not api_key:
        fail(f"environment variable {API_KEY_VAR} is not set.")

    input_path = args.input.resolve()
    try:
        input_bytes = input_path.read_bytes()
        input_text = input_bytes.decode("utf-8")
        prompt_bytes = PROMPT_PATH.read_bytes()
        system = prompt_bytes.decode("utf-8")
    except (OSError, UnicodeDecodeError) as e:
        fail(f"could not read input: {e}")
    if not input_text.strip():
        fail(f"input file is empty: {input_path}")

    # Check the output location before paying for a request.
    run_dir = safe_path(PROPOSALS / f"{datetime.now():%Y-%m-%d-%H%M%S}-{args.model}")

    # Recorded before this run writes anything, so its own output doesn't count.
    git_commit, git_dirty = git_state()

    print(f"Running Distiller with {args.model} at {args.effort} effort on {input_path} ...")
    start = time.perf_counter()
    message = call_model(api_key, args.model, args.effort, system, f"<file>\n{input_text}\n</file>")
    duration = time.perf_counter() - start

    raw = "".join(block.text for block in message.content if block.type == "text")
    write_file(run_dir / "raw-response.txt", raw)

    input_tokens = message.usage.input_tokens
    output_tokens = message.usage.output_tokens
    details = message.usage.output_tokens_details
    thinking_tokens = details.thinking_tokens if details else None
    cost = cost_usd(args.model, input_tokens, output_tokens)
    cost_text = "unknown (prompt is larger than the price table covers)" if cost is None else f"${cost:.6f}"
    print(f"Tokens: {input_tokens} in / {output_tokens} out ({thinking_tokens} thinking). Cost: {cost_text}. Time: {duration:.1f}s")

    sections, missing = parse_sections(raw)
    if missing or message.stop_reason != "end_turn":
        problem = f"missing sections: {', '.join(missing)}" if missing else "response is incomplete"
        fail(f"{problem} (stop reason: {message.stop_reason}). Raw response saved in {run_dir}")

    input_words = len(input_text.split())
    distilled_words = len(sections["distilled"].split())
    recorded_input = input_path.relative_to(ROOT) if ROOT in input_path.parents else input_path
    run_info = {
        "model": args.model,
        "effort": args.effort,
        "input_file": recorded_input.as_posix(),
        "input_sha256": hashlib.sha256(input_bytes).hexdigest(),
        "prompt_sha256": hashlib.sha256(prompt_bytes).hexdigest(),
        "git_commit": git_commit,
        "git_uncommitted_changes": git_dirty,
        "stop_reason": message.stop_reason,
        "unclosed_sections": unclosed_sections(raw),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "thinking_tokens": thinking_tokens,
        "cost_usd": cost,
        "duration_seconds": round(duration, 2),
        "input_words": input_words,
        "distilled_words": distilled_words,
        "compression_ratio": round(distilled_words / input_words, 4),
    }

    write_file(run_dir / "distilled" / "CLAUDE.md", sections["distilled"])
    write_file(run_dir / "cut-log.md", sections["cut_log"])
    write_file(run_dir / "conflicts.md", sections["conflicts"])
    write_file(run_dir / "run.json", json.dumps(run_info, indent=2) + "\n")

    print(f"Compression ratio: {run_info['compression_ratio']} ({input_words} -> {distilled_words} words)")
    print(f"Proposal saved in {run_dir}")


if __name__ == "__main__":
    main()
