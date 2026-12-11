# Upstream and changes

Based on bm629/agent-skills.
Chinese localization and Codex adaptation by FlexStudio.

- Source: https://github.com/bm629/agent-skills/tree/7f3a7ecc18621deac40b5c366bcceeb84089d912/skills/token-optimization
- Upstream checkout: `7f3a7ecc18621deac40b5c366bcceeb84089d912`
- Last commit affecting the target in that checkout: `d2a2ad8e5d11e19d80ea967e18b2fabab0c587bc`
- Upstream skill front matter: `1.8.3`. This distribution uses its own `0.1.0` version.
- MIT notice: Copyright (c) 2026 Bhushan Modi. The notice and license are included in the repository and the installed package.

The upstream workflow and on-demand references informed the Chinese adaptation. The Codex version uses the live CLI usage envelope, gated loading, explicit validation, fixture-only benchmarks and output limits that preserve failure evidence. Provider-specific switches, assumed token ratios and expected savings ranges were omitted. No other upstream skills, executables or dependencies are bundled.
