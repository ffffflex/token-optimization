#!/usr/bin/env python3
"""Extract per-turn Token counts from Codex exec JSONL without copying transcripts."""
import argparse
import json
from pathlib import Path


def summarize(lines):
    turns = []
    for line in lines:
        if not line.strip():
            continue
        event = json.loads(line)
        if event.get("type") != "turn.completed":
            continue
        usage = event["usage"]
        input_count = usage["input_tokens"]
        output_count = usage["output_tokens"]
        cached = usage.get("cached_input_tokens")
        reasoning = usage.get("reasoning_output_tokens")
        if any(type(value) is not int or value < 0 for value in (input_count, output_count)):
            raise ValueError("Expected non-negative input and output token counts")
        if cached is not None and (type(cached) is not int or not 0 <= cached <= input_count):
            raise ValueError("Cached input must be a subset of input tokens")
        turns.append({
            "input_tokens": input_count, "output_tokens": output_count,
            "cached_input_tokens": cached, "reasoning_output_tokens": reasoning,
            "total_tokens": input_count + output_count,
        })
    if not turns:
        raise ValueError("No completed usage envelopes")
    return turns


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jsonl", type=Path)
    args = parser.parse_args()
    try:
        with args.jsonl.open(encoding="utf-8") as source:
            print(json.dumps({"turns": summarize(source)}, indent=2))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"Could not read usage counts: {error}\n")


if __name__ == "__main__":
    main()
