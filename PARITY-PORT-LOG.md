# OpenClaw -> claude-buddy Parity Port Log

**Source**: `anthropics/claude-plugins-official` (cloned to `/media/MasterControl-Share/openclaw-src/`)
**Target**: `/media/heathen-admin/RAID/Development/Projects/portfolio/00-ACTIVE/claude-buddy/plugins/`
**Started**: 2026-04-10

Note: PARITY-AUDIT.md used "OpenClaw" as shorthand for Anthropic's official plugin marketplace (the actual openclaw.ai project is an unrelated multi-channel messaging gateway). The correct source is `anthropics/claude-plugins-official`.

---

## Status At Session Start

Four HIGH-priority shells already populated from an earlier session:
- `claude-buddy-security/hooks/` — security_reminder_hook.py (280 lines) + hooks.json, byte-identical to source
- `claude-buddy-feature-dev/` — feature-dev.md + 3 agents (code-architect, code-explorer, code-reviewer), identical content
- `claude-buddy-pr-review/` — 6 agents + review-pr.md, all populated (code-simplifier has YAML formatting diff, functionally equivalent)
- `claude-buddy-commit/` — commit.md, commit-push-pr.md, clean_gone.md, all identical to source

That covers HIGH items: security-guidance, /feature-dev, PR toolkit agents (5), /commit-push-pr, /clean_gone.

---

## Ports This Session

### MED priority

**claude-buddy-ralph-loop** (NEW plugin)
- Source: `plugins/ralph-loop/`
- Ported: `/commands/ralph-loop.md`, `/commands/cancel-ralph.md`, `/commands/help.md`, `/hooks/hooks.json`, `/hooks/stop-hook.sh`, `/scripts/setup-ralph-loop.sh`, README + LICENSE
- plugin.json rewritten with `claude-buddy-ralph-loop` name, version 1.0.0
- Paths use `${CLAUDE_PLUGIN_ROOT}` — portable, no edits needed
- chmod +x applied to shell scripts

**claude-buddy-plugin-dev** (NEW plugin)
- Source: `plugins/plugin-dev/`
- Ported: full tree — `/commands/create-plugin.md`, 3 agents (agent-creator, plugin-validator, skill-reviewer), 5 skills (plugin-structure, agent-development, command-development, plugin-settings, hook-development) with references/examples/scripts subtrees, README + LICENSE
- plugin.json rewritten with `claude-buddy-plugin-dev` name

**claude-buddy-explanatory-style** (NEW plugin)
- Source: `plugins/explanatory-output-style/`
- Ported: hooks.json, hooks-handlers/session-start.sh, README + LICENSE
- plugin.json rewritten

**claude-buddy-learning-style** (NEW plugin)
- Source: `plugins/learning-output-style/`
- Ported: hooks.json, hooks-handlers/session-start.sh, README + LICENSE
- plugin.json rewritten

### LOW priority

**claude-buddy-agent-sdk** (NEW plugin)
- Source: `plugins/agent-sdk-dev/`
- Ported: `/commands/new-sdk-app.md`, 2 agents (agent-sdk-verifier-py, agent-sdk-verifier-ts), README + LICENSE
- plugin.json rewritten

**claude-buddy-gh-triage** (NEW plugin)
- Source: `anthropics/claude-code` repo (not in claude-plugins-official marketplace — they live in main Claude Code repo's `.claude/commands/`)
- Ported: `/commands/triage-issue.md`, `/commands/dedupe.md`
- plugin.json with triage + dedupe description

**CI Workflows** (project-level .github/workflows/)
- From claude-plugins-official: `close-external-prs.yml`, `validate-frontmatter.yml`, `validate-marketplace.yml`
- From claude-code: `claude.yml` (@claude mention trigger), `claude-issue-triage.yml`, `claude-dedupe-issues.yml`, `auto-close-duplicates.yml`, `issue-lifecycle-comment.yml`, `lock-closed-issues.yml`, `sweep.yml`
- Frontmatter/marketplace validation scripts in `.github/scripts/` (3 TypeScript files)

**DevContainer** (project-level .devcontainer/)
- From claude-code: `devcontainer.json`, `Dockerfile`, `init-firewall.sh`

**Settings profiles** (project-level examples/settings/)
- From claude-code: `settings-lax.json`, `settings-strict.json`, `settings-bash-sandbox.json` + README

---

## Source Map

OpenClaw = `anthropics/claude-plugins-official` (marketplace)
Additional sources from `anthropics/claude-code` (shallow clone at /tmp/claude-code-ref)

## Verification

All plugin directories have:
- `.claude-plugin/plugin.json` with proper `claude-buddy-*` name
- Source files copied byte-identical where possible
- Shell scripts chmod +x
- `${CLAUDE_PLUGIN_ROOT}` references preserved (Claude Code injects this)

## Not Ported

- `/hookify` — flagged HIGH in audit but NOT in claude-plugins-official repo (it's third-party, `coder-lab-plog/hookify` on GitHub). Would need separate port decision. Status: BLOCKED (source not in official marketplace).
- `conversation-analyzer` agent — also part of hookify, blocked for same reason.
