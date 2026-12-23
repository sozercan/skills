# Autoreview

This directory tracks the OpenClaw `autoreview` runtime with four narrow downstream behavior overrides.

## Upstream

- Repository: [`openclaw/agent-skills`](https://github.com/openclaw/agent-skills)
- Source snapshot: [`skills/autoreview` at commit `f81a09ec6fc064dbdd8e3fd0da4f95efd0578857`](https://github.com/openclaw/agent-skills/tree/f81a09ec6fc064dbdd8e3fd0da4f95efd0578857/skills/autoreview)
- Commit: [`f81a09ec6fc064dbdd8e3fd0da4f95efd0578857`](https://github.com/openclaw/agent-skills/commit/f81a09ec6fc064dbdd8e3fd0da4f95efd0578857)

The vendored runtime starts from that snapshot and carries only the behavior overrides below.
`AGENTS.md` records the downstream sync policy.

## Local differences

- Codex defaults to `high` reasoning instead of upstream's `medium`. The `gpt-6.2-sol` model and its access-only `gpt-6.1-sol` fallback now match upstream.
- Codex defaults to the standard service tier instead of upstream's Ultrafast. `--codex-speed ultrafast` or `AUTOREVIEW_CODEX_SPEED` still opts in.
- Claude defaults to `claude-opus-5-6` with `high` reasoning (used only when explicitly requested or Codex is unavailable) instead of upstream's `claude-fable-5` default.
- Codex preserves `openai_base_url` from an external `CODEX_HOME/config.toml`, passes it through an internal OpenAI-compatible provider (`autoreview_openai_http`) with WebSocket transport disabled because isolated runs use `--ignore-user-config`, and excludes that internal provider from upstream's `command_auth` detection in `run_codex` so normal `auth.json`/keyring credentials and diagnostics remain intact. Configured providers that reuse that reserved name are refused, so a command-auth route can't be mistaken for it.
- The macOS shared-scratch error and `SKILL.md` say to point `TMPDIR` at a private directory instead of unsetting it, because Python falls back to `/tmp` when it is unset. This changes wording only.
- Non-generic upstream docs (`references/openclaw.md`, OpenClaw/ClawSweeper-specific sections, and sections about the omitted scripts below) are omitted. `references/repository-entrypoint.md` and the shared-installation paragraph in `SKILL.md` are kept, pointing at `sozercan/skills` instead of `openclaw/agent-skills`.

No other runtime behavior is intentionally changed.

## Packaging

The upstream test suites, fixtures, `scripts/measure_capture.py` benchmark, and optional `scripts/test-review-harness*` live-provider wrappers (including instruction replay) are omitted. `scripts/autoreview` does not depend on them. A small downstream test covers only the four local behavior overrides.

The repository-level `scripts/install-skills` launcher, its Node.js implementation `scripts/install-skills.cjs`, and the `scripts/install-skills.test.py` suite are taken from the same upstream repository at commit [`f81a09e`](https://github.com/openclaw/agent-skills/tree/f81a09e/scripts). The test omits the `.release-version` assertions because this repository has no release marker, and the `team-handoff` test because that skill is not included here.

## Upstream license

OpenClaw's work is used under the MIT License:

```text
MIT License

Copyright (c) 2026 openclaw

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
