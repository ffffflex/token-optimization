# Token Optimization for Codex

[简体中文](README.zh-CN.md)

A free, open-source Codex Skill for diagnosing and reducing avoidable context,
file reads, log output and tool calls across a whole task. It keeps sources,
exit codes and the acceptance checks required to finish the work.

## Install

In Codex, ask the bundled installer for the pinned Skill directory:

```text
$skill-installer
Install https://github.com/ffffflex/token-optimization/tree/v0.1.0/skills/token-optimization and verify that a new Codex conversation can discover it.
```

Or run the Codex installer's command for a standard macOS/Linux installation:

```sh
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo ffffflex/token-optimization --path skills/token-optimization \
  --ref v0.1.0 --dest "$HOME/.agents/skills" --method download
```

A standalone Skill ZIP and SHA-256 checksum are available in [v0.1.0 Releases](https://github.com/ffffflex/token-optimization/releases/tag/v0.1.0).
Open a new Codex conversation after installing, then invoke:

```text
$token-optimization
Inspect this task's context and token usage. Reduce duplicate reads, long logs
and needless tool calls while preserving the checks and evidence.
```

## What it does

- Diagnose unnecessary context and repeated work.
- Search by symbol or error before reading relevant file ranges.
- Keep full logs locally and present useful errors, context and exit status.
- Carry decisions and verification state across long sessions.
- Keep prompt caching, total tokens, context capacity and subscription usage distinct.

See [usage examples](examples/usage.md) and the [Chinese-language Skill](skills/token-optimization/SKILL.md).
[Benchmark method, token counts and quality checks](benchmarks/RESULTS.md) cover three synthetic scenarios.
Installation requires no package or runtime service. Reproducing the live
benchmark requires Python 3, Codex CLI, and a model available to your Codex account.

The Skill adds instructions to the task. Savings vary, and short tasks can use
more tokens. The Skill cannot enforce a model's context, intercept every call
or change subscription limits. API billing is a separate measurement.

## Attribution

Based on bm629/agent-skills.

Chinese localization and Codex adaptation by FlexStudio.

[Upstream details](UPSTREAM.md) · [MIT license](LICENSE)
