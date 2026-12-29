---
name: autoreview
description: Structured code review through the shared sozercan/skills installation.
---

# Auto Review

## Contract

- Use canonical [autoreview skill](https://github.com/sozercan/skills/tree/main/skills/autoreview).
- Before reviewing: read complete installed `~/.agents/skills/autoreview/SKILL.md`
  + required references. Another operator-selected location: use that installation.
- Repository entrypoint contains no review implementation.

- Skill missing: clone `https://github.com/sozercan/skills`, or `git pull` an
  existing checkout (older checkouts lack `scripts/install-skills.cjs`);
  run `node scripts/install-skills.cjs autoreview` from checkout.
- Installed link present but `SKILL.md` missing (moved or deleted checkout):
  rerun with `--force` to replace that link; the installer otherwise skips it.
- On Windows, add `--mode copy` if directory symlinks are unavailable.
- Can't install: report the review as unavailable; don't skip it silently.

- On unfamiliar installations, check the helper's `--help` for required flags.
  If one is missing, update the shared installation when authorized or report
  the mismatch. Preserve the requested scope, severity and engine settings.
- Run shared `scripts/autoreview` helper as an executable from reviewed repository;
  preserve working directory. Follow repository review requirements + canonical skill.
- Codex CLI unavailable: follow the canonical skill's Copilot subagent route,
  preferring an accessible Codex model or a comparable model. Preserve repository
  scope and severity requirements; disclose host/model and limitations. This is
  not a helper engine and does not provide helper isolation or validated status.

- Keep shared fixes/instructions upstream in `sozercan/skills`.
- Update shared checkout once for all symlinked consumers; reinstall copy-mode
  skills after source update. Never add repository-local helpers or test copies.
