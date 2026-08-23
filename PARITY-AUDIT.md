# OpenClaw vs claude-buddy — Feature Parity Audit

**Date**: 2026-04-09
**OpenClaw version**: 2.1.94 (official repo)
**claude-buddy**: 8 plugins built

Status key: HAVE = claude-buddy has it | NATIVE = Claude Code provides it (no plugin needed) | GAP = missing, needs building | PARTIAL = partially covered | N/A = not applicable

---

## 1. SLASH COMMANDS

| # | Feature | Status | Notes |
|---|---------|--------|-------|
| 1 | `/commit` — auto-generate commit from diff | HAVE | In skills plugin (migrated) |
| 2 | `/commit-push-pr` — commit + push + create PR | HAVE | claude-buddy-commit plugin (ported 2026-04-10) |
| 3 | `/clean_gone` — remove stale local branches | HAVE | claude-buddy-commit plugin (ported 2026-04-10) |
| 4 | `/code-review` — 4-agent PR review with confidence scoring | HAVE | In skills/agents + agents plugin |
| 5 | `/feature-dev` — 7-phase guided feature development | HAVE | claude-buddy-feature-dev plugin (ported 2026-04-10) |
| 6 | `/new-sdk-app` — Agent SDK project scaffolding | HAVE | claude-buddy-agent-sdk plugin (ported 2026-04-10) |
| 7 | `/ralph-loop` — self-referential iteration loop | HAVE | claude-buddy-ralph-loop plugin (ported 2026-04-10) |
| 8 | `/cancel-ralph` — stop active loop | HAVE | claude-buddy-ralph-loop plugin (ported 2026-04-10) |
| 9 | `/hookify` — create hooks from conversation patterns | BLOCKED | Not in claude-plugins-official; third-party source (coder-lab-plog/hookify) |
| 10 | `/hookify:list` — list hookify rules | BLOCKED | Part of hookify |
| 11 | `/hookify:configure` — manage hookify rules | BLOCKED | Part of hookify |
| 12 | `/hookify:help` — hookify docs | BLOCKED | Part of hookify |
| 13 | `/plugin-dev:create-plugin` — 8-phase plugin creation | HAVE | claude-buddy-plugin-dev plugin (ported 2026-04-10) |
| 14 | `/triage-issue` — GitHub issue auto-triage | HAVE | claude-buddy-gh-triage plugin (ported 2026-04-10) |
| 15 | `/dedupe` — find duplicate GitHub issues | HAVE | claude-buddy-gh-triage plugin (ported 2026-04-10) |
| 16 | `/pr-review-toolkit:review-pr` — 6-agent PR review | HAVE | claude-buddy-pr-review plugin (ported 2026-04-10) |
| 17 | `/cost` — API usage costs | NATIVE | Built into Claude Code |
| 18 | `/effort` — control effort level | NATIVE | Built into Claude Code |
| 19 | `/release-notes` — version release notes | NATIVE | Built into Claude Code |
| 20 | `/model` — model selection | NATIVE | Built into Claude Code |
| 21 | `/config` — settings menu | NATIVE | Built into Claude Code |
| 22 | `/plugin` — plugin management | NATIVE | Built into Claude Code |
| 23 | `/permissions` — tool permission management | NATIVE | Built into Claude Code |
| 24 | `/stats` — session statistics | NATIVE | Built into Claude Code |
| 25 | `/clear` — clear context | NATIVE | Built into Claude Code |
| 26 | `/resume` — resume sessions | NATIVE | Built into Claude Code |
| 27 | `/bug` — report bugs | NATIVE | Built into Claude Code |
| 28 | `/help` — help docs | NATIVE | Built into Claude Code |
| 29 | `/powerup` — interactive lessons | NATIVE | Built into Claude Code |

**Commands subtotal: 16 HAVE, 11 NATIVE, 0 GAP, 0 PARTIAL, 4 BLOCKED (hookify)**

---

## 2. AGENTS

| # | Feature | Status | Notes |
|---|---------|--------|-------|
| 30 | `agent-sdk-verifier-py` — Python SDK validation | HAVE | claude-buddy-agent-sdk (ported 2026-04-10) |
| 31 | `agent-sdk-verifier-ts` — TypeScript SDK validation | HAVE | claude-buddy-agent-sdk (ported 2026-04-10) |
| 32 | `code-explorer` — execution path tracing | HAVE | claude-buddy-feature-dev (ported 2026-04-10) |
| 33 | `code-architect` — architecture design | HAVE | In agents plugin + feature-dev |
| 34 | `code-reviewer` — code quality review | HAVE | In agents plugin + feature-dev + pr-review |
| 35 | `comment-analyzer` — code comment accuracy | HAVE | claude-buddy-pr-review (ported 2026-04-10) |
| 36 | `pr-test-analyzer` — test coverage quality | HAVE | claude-buddy-pr-review (ported 2026-04-10) |
| 37 | `silent-failure-hunter` — error handling issues | HAVE | claude-buddy-pr-review (ported 2026-04-10) |
| 38 | `type-design-analyzer` — type system quality | HAVE | claude-buddy-pr-review (ported 2026-04-10) |
| 39 | `code-simplifier` — complexity reduction | HAVE | claude-buddy-pr-review (ported 2026-04-10) |
| 40 | `conversation-analyzer` — pattern detection | BLOCKED | Part of hookify (third-party) |
| 41 | `agent-creator` — AI-assisted agent generation | HAVE | claude-buddy-plugin-dev (ported 2026-04-10) |
| 42 | `plugin-validator` — plugin structure validation | HAVE | claude-buddy-plugin-dev (ported 2026-04-10) |
| 43 | `spec-reviewer` — pre-implementation gate | HAVE | In agents plugin |
| 44 | `triangulator` — bias triangulation | HAVE | In agents plugin |

**Agents subtotal: 14 HAVE, 1 BLOCKED (conversation-analyzer/hookify)**

---

## 3. PLUGIN SYSTEM

| # | Feature | Status | Notes |
|---|---------|--------|-------|
| 45 | Plugin marketplace with install/uninstall | NATIVE | Claude Code built-in |
| 46 | Local plugin installation | HAVE | Via --plugin-dir launcher |
| 47 | Plugin auto-discovery (commands, agents, skills, hooks) | NATIVE | Claude Code built-in |
| 48 | Plugin skill invocation with stable names | NATIVE | Claude Code built-in |
| 49 | Plugin output styles (explanatory, learning) | HAVE | claude-buddy-explanatory-style + claude-buddy-learning-style (ported 2026-04-10) |
| 50 | Plugin bin/ executables | NATIVE | Claude Code built-in |
| 51 | Plugin CLAUDE.md auto-loading | NATIVE | Claude Code built-in |
| 52 | 13 bundled plugins in marketplace | N/A | We build our own, not theirs |

---

## 4. HOOK SYSTEM

| # | Feature | Status | Notes |
|---|---------|--------|-------|
| 53 | PreToolUse hooks | HAVE | Guardian (backup), memory could add security |
| 54 | PostToolUse hooks | HAVE | Mesh heartbeat writer |
| 55 | Stop hooks | HAVE | Mesh completion + memory extraction |
| 56 | SessionStart hooks | HAVE | Core workspace loader |
| 57 | UserPromptSubmit hooks | HAVE | Mesh reader + memory recall |
| 58 | PreCompact hooks | HAVE | Mesh state flush + continuity buffer |
| 59 | SessionEnd hooks | GAP | Not using yet |
| 60 | SubagentStop hooks | GAP | Not using yet |
| 61 | Notification hooks | GAP | Not using yet |
| 62 | TaskCreated hooks | GAP | Not using yet |
| 63 | CwdChanged hooks | GAP | Not using yet |
| 64 | FileChanged hooks | GAP | Not using yet |
| 65 | Security pattern detection (9 patterns) | HAVE | claude-buddy-security (ported 2026-04-10) |
| 66 | Hookify rule engine (YAML + regex + conditions) | BLOCKED | Third-party source, not in official marketplace |

---

## 5. TOOLS & CAPABILITIES (All NATIVE to Claude Code)

| # | Feature | Status |
|---|---------|--------|
| 67–80 | Bash, Read, Write, Edit, MultiEdit, Grep, Glob, WebSearch, WebFetch, MCP, Computer Use, etc. | NATIVE |

---

## 6. SESSION & CONTEXT MANAGEMENT

| # | Feature | Status | Notes |
|---|---------|--------|-------|
| 81 | Session mesh (cross-session awareness) | HAVE | Mesh plugin — OpenClaw does NOT have this |
| 82 | Semantic memory (auto-recall/memorize) | HAVE | Memory plugin — OpenClaw does NOT have this |
| 83 | Session continuity (tail buffers, tonal) | HAVE | Continuity plugin — OpenClaw does NOT have this |
| 84 | Session resumption | NATIVE | Claude Code --resume |
| 85 | Session history | NATIVE | Claude Code built-in |
| 86 | Context compaction | NATIVE | Claude Code built-in |
| 87 | Token counting/cost tracking | NATIVE | Claude Code built-in |

---

## 7. SETTINGS & CONFIGURATION

| # | Feature | Status | Notes |
|---|---------|--------|-------|
| 88 | Permission rules (allow/ask/deny) | NATIVE | Claude Code built-in |
| 89 | Bash sandbox mode | NATIVE | Claude Code built-in |
| 90 | Network isolation | NATIVE | Claude Code built-in |
| 91 | Settings hierarchy (global/project/local/managed) | NATIVE | Claude Code built-in |
| 92 | Managed settings for org policy | NATIVE | Claude Code built-in |
| 93 | Example settings profiles (lax/strict/sandbox) | HAVE | examples/settings/ (ported 2026-04-10) |

---

## 8. DESKTOP CONTROL

| # | Feature | Status | Notes |
|---|---------|--------|-------|
| 94 | VNC remote control | HAVE | MCP server installed |
| 95 | X11 native desktop control | HAVE | MCP server installed |
| 96 | Browser automation (Playwright) | HAVE | MCP server installed |
| 97 | Computer use (native) | NATIVE | Claude Code built-in (macOS) |

---

## 9. CI/CD & GITHUB AUTOMATION

| # | Feature | Status | Notes |
|---|---------|--------|-------|
| 98 | @claude mention trigger for issues/PRs | HAVE | .github/workflows/claude.yml (ported 2026-04-10) |
| 99 | Auto-triage new issues | HAVE | .github/workflows/claude-issue-triage.yml (ported 2026-04-10) |
| 100 | Auto-close duplicate issues | HAVE | .github/workflows/auto-close-duplicates.yml + claude-dedupe-issues.yml (ported 2026-04-10) |
| 101 | Issue lifecycle management | HAVE | .github/workflows/issue-lifecycle-comment.yml (ported 2026-04-10) |
| 102 | Lock closed issues | HAVE | .github/workflows/lock-closed-issues.yml (ported 2026-04-10) |
| 103 | Sweep/cleanup operations | HAVE | .github/workflows/sweep.yml (ported 2026-04-10) |
| 104 | GitHub CLI wrapper (sandboxed) | GAP | Not in claude-plugins-official; gh CLI is native to Claude Code |

---

## 10. DEVELOPER ENVIRONMENT

| # | Feature | Status | Notes |
|---|---------|--------|-------|
| 105 | DevContainer with Node 20 | HAVE | .devcontainer/devcontainer.json (ported 2026-04-10) |
| 106 | Pre-configured VS Code extensions | HAVE | Part of .devcontainer/devcontainer.json (ported 2026-04-10) |
| 107 | Zsh + Powerlevel10k | HAVE | Part of .devcontainer/Dockerfile (ported 2026-04-10) |
| 108 | Network firewall/isolation | HAVE | .devcontainer/init-firewall.sh (ported 2026-04-10) |

---

## 11. FEATURES UNIQUE TO CLAUDE-BUDDY (OpenClaw doesn't have these)

| # | Feature | Plugin |
|---|---------|--------|
| 109 | Session mesh (heartbeat + event bus) | mesh |
| 110 | Semantic memory (vector store + auto-recall + consolidation) | memory |
| 111 | Session continuity (tail buffers + tonal memory) | continuity |
| 112 | Soul system (SOUL.md + IDENTITY.md + USER.md) | core |
| 113 | Conductor mode (Kitty IPC worker orchestration) | conductor |
| 114 | Pre-edit automatic file backup | guardian |
| 115 | Bias triangulation (3-provider cross-reference) | agents |
| 116 | 49 Master Control commands | skills |
| 117 | Workspace file system (HEARTBEAT.md, MEMORY.md) | core |
| 118 | Desktop control via VNC + X11 + Playwright MCP | system-level |
| 119 | Personality state persistence | core |
| 120 | Daily log system with PreCompact flush | mesh |

---

## GAP SUMMARY

### Ported 2026-04-10 (13 of 14)

| Priority | Gap | Status | Destination |
|----------|-----|--------|-------------|
| HIGH | `/feature-dev` 7-phase workflow | DONE | claude-buddy-feature-dev |
| HIGH | `/hookify` rule engine | BLOCKED | Not in claude-plugins-official (third-party) |
| HIGH | Security hook (9 patterns) | DONE | claude-buddy-security |
| HIGH | PR review toolkit (5 agents) | DONE | claude-buddy-pr-review |
| MED | `/commit-push-pr` workflow | DONE | claude-buddy-commit |
| MED | `/clean_gone` branch cleanup | DONE | claude-buddy-commit |
| MED | `/plugin-dev:create-plugin` workflow | DONE | claude-buddy-plugin-dev |
| MED | Output style plugins (explanatory, learning) | DONE | claude-buddy-explanatory-style + claude-buddy-learning-style |
| MED | `/ralph-loop` iteration engine | DONE | claude-buddy-ralph-loop |
| LOW | Agent SDK scaffolding | DONE | claude-buddy-agent-sdk |
| LOW | GitHub issue triage/dedupe | DONE | claude-buddy-gh-triage |
| LOW | CI/CD workflows (7 workflows) | DONE | .github/workflows/ (10 workflows) |
| LOW | DevContainer setup | DONE | .devcontainer/ |
| LOW | Settings example profiles | DONE | examples/settings/ |

### Final tally: 13 of 14 ported, 1 BLOCKED (hookify — not in official marketplace)

### Remaining work
- `/hookify` rule engine: needs decision on whether to port `coder-lab-plog/hookify` (third-party) or build from scratch
