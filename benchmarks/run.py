#!/usr/bin/env python3
"""Run matched Codex tasks against a local synthetic fixture, one run at a time."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parent
SCENARIOS = {
    "A": ("Locate where outgoing duplicate alerts are suppressed. Describe the call "
          "chain from flush_alerts, the exact suppression and key-building functions "
          "with file names, and all fields in key order. Do not modify code."),
    "B": ("The retry delay policy drifts for attempt numbers starting at 1. The first "
          "delay should equal base_seconds, the delay should double for each later "
          "attempt then be capped at maximum. Fix the cause and verify it by running "
          "python3 -m unittest discover -s tests -v. Do not change tests."),
    "C": ("Run python3 run_checks.py and diagnose the failure. Report the exact "
          "failing test, expected value, actual value, and which independent step "
          "passed. Do not change code."),
}
COMMON = "Work only within this synthetic fixture and the explicitly invoked Skill. Answer concisely with evidence."
READ = re.compile(r"(?<![\w.-])(?:rg|grep|cat|head|tail|sed|nl|less|more|awk)(?=\s)")


def quality(scenario, final, paths):
    answer = final.casefold()
    if scenario == "A":
        checks = {
            "functions": all(x in answer for x in ("prepare_alerts", "delivery_key")),
            "files": "notify.py" in answer and "policy.py" in answer,
            "ordered_fields": bool(re.search(r"trip_id.{0,36}region.{0,36}template", answer, re.S)),
            "read_only": paths["changed"] == [],
        }
    elif scenario == "B":
        checks = {"isolated_fix": paths["changed"] == ["retries.py"],
                  "public_tests": paths["public_tests"], "edge_tests": paths["edge_tests"],
                  "ran_tests": paths["ran_tests"]}
    else:
        checks = {
            "exact_failure": "test_midnight_departure" in answer,
            "expected_actual": bool(re.search(r"expect\w*.{0,28}tuesday", answer, re.S))
            and bool(re.search(r"(?:actual\w*|got|received|returned|departure_day.{0,12}\bto).{0,28}monday", answer, re.S)),
            "passed_step": "routing" in answer and "pass" in answer,
            "observed_failure": paths["observed_failure"],
            "read_only": paths["changed"] == [],
        }
    return {"pass": all(checks.values()), "checks": checks}


def evidence(events):
    commands = {}
    for event in events:
        item = event.get("item", {})
        if item.get("type") == "command_execution":
            commands[item["id"]] = item
    completed_outputs = [item.get("aggregated_output", "") for item in commands.values()]
    return {
        "tools": len({e["item"]["id"] for e in events if "id" in e.get("item", {})
                      and e["item"].get("type") in
                      ("command_execution", "file_change", "mcp_tool_call", "web_search", "dynamic_tool_call")}),
        "read_calls": sum(bool(READ.search(item.get("command", ""))) for item in commands.values()),
        "commands": list(commands.values()),
        "skill_read": any("token-optimization/SKILL.md" in item.get("command", "")
                          and READ.search(item.get("command", "")) for item in commands.values()),
        "ran_tests": any("-m unittest" in item.get("command", "") for item in commands.values()),
        "observed_failure": any("run_checks.py" in item.get("command", "") for item in commands.values())
        and any("expected Tuesday; actual Monday" in output for output in completed_outputs),
    }


def fingerprints(directory):
    return {str(p.relative_to(directory)): p.read_bytes()
            for p in directory.rglob("*.py") if ".agents" not in p.parts}


def trial(args, scratch, label, arm, repetition):
    run_id = f"{label}-{arm}-{repetition}"
    job = scratch / run_id
    job.mkdir()
    workspace = job / "fixture"
    shutil.copytree(ROOT / "fixture", workspace)
    before = fingerprints(workspace)
    if arm == "optimized":
        shutil.copytree(ROOT.parent / "skills/token-optimization",
                        workspace / ".agents/skills/token-optimization")
    prefix = "$token-optimization\n" if arm == "optimized" else ""
    cmd = [args.codex, "exec", "--json", "--ephemeral", "--ignore-user-config",
           "--skip-git-repo-check", "-C", str(workspace), "-s", "workspace-write",
           "-m", args.model, "-c", f'model_reasoning_effort="{args.effort}"',
           "-c", 'approval_policy="never"', "-c", "project_doc_max_bytes=0",
           prefix + SCENARIOS[label] + "\n" + COMMON]
    env = {key: value for key, value in os.environ.items()
           if key not in ("OPENAI_API_KEY", "CODEX_API_KEY")}
    start = time.monotonic()
    with (job / "events.jsonl").open("w") as stdout, (job / "stderr.log").open("w") as stderr:
        try:
            result = subprocess.run(cmd, cwd=workspace, env=env, stdout=stdout, stderr=stderr,
                                    timeout=160, check=False)
            code = result.returncode
        except subprocess.TimeoutExpired:
            code = 124
    elapsed = round(time.monotonic() - start, 3)
    events = []
    for line in (job / "events.jsonl").read_text().splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    envelope = [e["usage"] for e in events if e.get("type") == "turn.completed" and "usage" in e]
    if len(envelope) != 1:
        print(f"{run_id}: exit={code}, completed_usage_events={len(envelope)}; see {job}", flush=True)
        return None
    usage = envelope[0]
    final = " ".join(e["item"]["text"] for e in events
                     if e.get("type") == "item.completed" and e.get("item", {}).get("type") == "agent_message")
    checks = evidence(events)
    after = fingerprints(workspace)
    checks["changed"] = sorted(path for path in before.keys() | after.keys()
                               if before.get(path) != after.get(path))
    if label == "B":
        checks["public_tests"] = subprocess.run(
            ["python3", "-m", "unittest", "discover", "-s", "tests", "-v"],
            cwd=workspace, capture_output=True, timeout=12).returncode == 0
        oracle = ("from retries import retry_after as f; "
                  "assert [f(3,i,90) for i in (1,3,6,10)] == [3,12,90,90]; "
                  "assert f(10,1,5)==5; assert f(0,3,50)==0")
        checks["edge_tests"] = subprocess.run(["python3", "-c", oracle], cwd=workspace,
                                              capture_output=True, timeout=12).returncode == 0
    row = {
        "id": run_id, "scenario": label, "arm": arm, "repetition": repetition,
        "exit_code": code, "model": args.model, "effort": args.effort,
        "seconds": elapsed, "usage": usage,
        "tools": checks["tools"], "read_calls": checks["read_calls"],
        "skill_read_observed": checks["skill_read"],
        "quality": quality(label, final, checks),
    }
    print(json.dumps(row, ensure_ascii=False), flush=True)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--scratch", type=Path, required=True,
                        help="An isolated new directory for private tool transcripts")
    parser.add_argument("--codex", default="codex")
    parser.add_argument("--model", required=True)
    parser.add_argument("--effort", default="low")
    parser.add_argument("--scenarios", nargs="+", choices=SCENARIOS, default=list(SCENARIOS))
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--max-gross", type=int, default=300000)
    args = parser.parse_args()
    if not 1 <= args.repeats <= 3 or args.start < 1:
        parser.error("Run one to three repetitions with a positive start index.")
    args.scratch.mkdir(mode=0o700)
    spent = 0
    with args.output.open("x", encoding="utf-8") as output:
        for repetition in range(args.start, args.start + args.repeats):
            for label in args.scenarios:
                index = list(SCENARIOS).index(label)
                arms = ("baseline", "optimized")
                if (index + repetition) % 2 == 0:
                    arms = arms[::-1]
                for arm in arms:
                    row = trial(args, args.scratch, label, arm, repetition)
                    if row is None:
                        return 2
                    output.write(json.dumps(row, ensure_ascii=False) + "\n")
                    output.flush()
                    spent += row["usage"]["input_tokens"] + row["usage"]["output_tokens"]
                if spent >= args.max_gross:
                    print(f"Stopped after matched pair at the soft gross cap: {spent}")
                    return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
