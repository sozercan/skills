# Autoreview Skill

- Canonical source: `openclaw/agent-skills`, under `skills/autoreview`.
- Before editing any copy, fast-forward a checkout of `openclaw/agent-skills` from `origin/main`.
- Sync and validate the complete canonical directory, then omit the upstream tests, fixtures, `scripts/autoreview_test.py`, `scripts/measure_capture.py`, optional `scripts/test-review-harness*` wrappers, and `references/openclaw.md` (and trim docs for OpenClaw/ClawSweeper and the omitted scripts). Keep `references/repository-entrypoint.md` and the shared-installation paragraph in `SKILL.md`, retargeted to `sozercan/skills`.
- When syncing, also compare the repository-level `scripts/install-skills`, `scripts/install-skills.cjs`, and `scripts/install-skills.test.py` with upstream and take any changes. Reapply the three downstream overrides documented in `README.md` and retain only their focused downstream test.
- Do not add other repo-local behavior variants without explicit authorization.
