# Skills

A small personal collection of agent skills. The layout is intentionally simple:

```text
skills/
└── <skill-name>/
    └── SKILL.md
```

Each skill is self-contained. There are no category folders under `skills/` unless a future skill genuinely needs extra supporting files.

Skills may include runtime support files such as `scripts/`. Locally maintained skills keep non-runtime maintenance files outside the install payload; fully vendored upstream skills may retain their canonical tests and fixtures in place.

## Available skills

| Skill | Purpose |
| --- | --- |
| [`a365-cli`](skills/a365-cli/SKILL.md) | Safe user-facing operation of the `a365` CLI for Microsoft 365 through agent365 MCP servers. |
| [`autoreview`](skills/autoreview/SKILL.md) | Structured closeout code review minimally adapted from OpenClaw. Defaults to Codex `gpt-6.2-sol` (with `gpt-6.1-sol` fallback) and optional Claude `claude-opus-5-6`, both with `high` reasoning. |
| [`kusto-cli`](skills/kusto-cli/SKILL.md) | Safe user-facing operation of `kusto-cli` for Azure Data Explorer/Kusto terminal work. |
| [`pr-closeout`](skills/pr-closeout/SKILL.md) | Drive a GitHub PR to merge-ready: resolve conflicts, fix CI, and address or push back on review threads. Bundles a read-only `scripts/pr_snapshot.sh` state helper. |
| [`kindctl`](skills/kindctl/SKILL.md) | Repo/worktree-scoped kind cluster management. Installs only the skill docs and runtime `scripts/kindctl`; tests and templates stay outside the skill payload. |

## Install

Install all skills with the `skills` CLI:

```bash
npx skills@latest add sozercan/skills --all
```

List available skills without installing:

```bash
npx skills@latest add sozercan/skills --list
```

Install one skill:

```bash
npx skills@latest add sozercan/skills --skill a365-cli -y
npx skills@latest add sozercan/skills --skill autoreview -y
npx skills@latest add sozercan/skills --skill kindctl -y
npx skills@latest add sozercan/skills --skill kusto-cli -y
npx skills@latest add sozercan/skills --skill pr-closeout -y
```

Add `--global` to install globally instead of project-locally, or `--agent <name>` to target a specific supported agent.

### Shared install from a checkout

To share one installation across every repository, clone this repo and link skills into `~/.agents/skills`:

```bash
git clone https://github.com/sozercan/skills.git
cd skills
scripts/install-skills autoreview
```

The installer needs Node.js; autoreview itself needs Python 3.11+. On Windows, run `node scripts/install-skills.cjs` with the same options.

Each selected skill becomes a symlink to this checkout, so `git pull` updates every repository that uses it. Other options:

```bash
scripts/install-skills --list                     # list skills
scripts/install-skills --dry-run                  # preview without changing files
scripts/install-skills --target ~/.claude/skills  # install somewhere else
scripts/install-skills --mode copy autoreview     # copy instead of symlink
scripts/install-skills --force autoreview         # replace an existing install
```

Existing entries are skipped unless `--force` is given, and targets that contain or sit inside the source are refused. Copy-mode installs need `--mode copy --force` again after each update. The installer is taken from [`openclaw/agent-skills`](https://github.com/openclaw/agent-skills) under the MIT License (see [`skills/autoreview/README.md`](skills/autoreview/README.md#upstream-license)).

Repositories that use autoreview keep only a `.agents/skills/autoreview/SKILL.md` entrypoint copied from [the repository template](skills/autoreview/references/repository-entrypoint.md), plus their own review requirements.

## Writing style

These skills are meant to be practical operator guides:

- user-facing, not implementation-facing
- task-oriented, with clear workflows and completion criteria
- safe by default, especially for commands that touch live services
- concise enough to load quickly
- examples use placeholders rather than real emails, IDs, tokens, tenant IDs, or customer data

## Add a skill

Use the `skills` CLI initializer from the `skills/` directory:

```bash
cd skills
npx skills@latest init my-skill
```

Then edit `skills/my-skill/SKILL.md`. Keep the top-level `skills/` directory flat unless there is a strong reason to add more structure.
