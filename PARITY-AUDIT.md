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
| 2 | `/commit-push-pr` — commit + push + create PR | GAP | OpenClaw has this as a dedicated workflow |
| 3 | `/clean_gone` — remove stale local branches | GAP | OpenClaw commit-commands plugin |
| 4 | `/code-review` — 4-agent PR review with confidence scoring | HAVE | In skills/agents + agents plugin |
| 5 | `/feature-dev` — 7-phase guided feature development | GAP | OpenClaw's most complex workflow |
| 6 | `/new-sdk-app` — Agent SDK project scaffolding | GAP | OpenClaw agent-sdk-dev plugin |
| 7 | `/ralph-loop` — self-referential iteration loop | GAP | OpenClaw ralph-wiggum plugin |
| 8 | `/cancel-ralph` — stop active loop | GAP | Part of ralph-wiggum |
| 9 | `/hookify` — create hooks from conversation patterns | GAP | OpenClaw hookify plugin (complex) |
| 10 | `/hookify:list` — list hookify rules | GAP | Part of hookify |
| 11 | `/hookify:configure` — manage hookify rules | GAP | Part of hookify |
| 12 | `/hookify:help` — hookify docs | GAP | Part of hookify |
| 13 | `/plugin-dev:create-plugin` — 8-phase plugin creation | GAP | OpenClaw plugin-dev plugin |
| 14 | `/triage-issue` — GitHub issue auto-triage | GAP | OpenClaw built-in command |
| 15 | `/dedupe` — find duplicate GitHub issues | GAP | OpenClaw built-in command |
| 16 | `/pr-review-toolkit:review-pr` — 6-agent PR review | PARTIAL | Have code-reviewer agent, missing 5 specialized agents |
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

**Commands subtotal: 8 HAVE, 11 NATIVE, 10 GAP, 1 PARTIAL**

---

## 2. AGENTS

| # | Feature | Status | Notes |
|---|---------|--------|-------|
| 30 | `agent-sdk-verifier-py` — Python SDK validation | GAP | OpenClaw agent-sdk-dev |
| 31 | `agent-sdk-verifier-ts` — TypeScript SDK validation | GAP | OpenClaw agent-sdk-dev |
| 32 | `code-explorer` — execution path tracing | GAP | OpenClaw feature-dev plugin |
| 33 | `code-architect` — architecture design | HAVE | In agents plugin |
| 34 | `code-reviewer` — code quality review | HAVE | In agents plugin |
| 35 | `comment-analyzer` — code comment accuracy | GAP | OpenClaw pr-review-toolkit |
| 36 | `pr-test-analyzer` — test coverage quality | GAP | OpenClaw pr-review-toolkit |
| 37 | `silent-failure-hunter` — error handling issues | GAP | OpenClaw pr-review-toolkit |
| 38 | `type-design-analyzer` — type system quality | GAP | OpenClaw pr-review-toolkit |
| 39 | `code-simplifier` — complexity reduction | GAP | OpenClaw pr-review-toolkit |
| 40 | `conversation-analyzer` — pattern detection | GAP | OpenClaw hookify |
| 41 | `agent-creator` — AI-assisted agent generation | GAP | OpenClaw plugin-dev |
| 42 | `plugin-validator` — plugin structure validation | GAP | OpenClaw plugin-dev |
| 43 | `spec-reviewer` — pre-implementation gate | HAVE | In agents plugin |
| 44 | `triangulator` — bias triangulation | HAVE | In agents plugin |

**Agents subtotal: 4 HAVE, 10 GAP**

---

## 3. PLUGIN SYSTEM

| # | Feature | Status | Notes |
|---|---------|--------|-------|
| 45 | Plugin marketplace with install/uninstall | NATIVE | Claude Code built-in |
| 46 | Local plugin installation | HAVE | Via --plugin-dir launcher |
| 47 | Plugin auto-discovery (commands, agents, skills, hooks) | NATIVE | Claude Code built-in |
| 48 | Plugin skill invocation with stable names | NATIVE | Claude Code built-in |
| 49 | Plugin output styles (explanatory, learning) | GAP | OpenClaw has 2 output style plugins |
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
| 65 | Security pattern detection (9 patterns) | GAP | OpenClaw security-guidance plugin |
| 66 | Hookify rule engine (YAML + regex + conditions) | GAP | OpenClaw hookify plugin |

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
| 93 | Example settings profiles (lax/strict/sandbox) | GAP | OpenClaw provides these, we don't yet |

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
| 98 | @claude mention trigger for issues/PRs | GAP | OpenClaw GitHub Action workflow |
| 99 | Auto-triage new issues | GAP | OpenClaw workflow |
| 100 | Auto-close duplicate issues | GAP | OpenClaw workflow |
| 101 | Issue lifecycle management | GAP | OpenClaw workflow |
| 102 | Lock closed issues | GAP | OpenClaw workflow |
| 103 | Sweep/cleanup operations | GAP | OpenClaw workflow |
| 104 | GitHub CLI wrapper (sandboxed) | GAP | OpenClaw scripts/gh.sh |

---

## 10. DEVELOPER ENVIRONMENT

| # | Feature | Status | Notes |
|---|---------|--------|-------|
| 105 | DevContainer with Node 20 | GAP | OpenClaw .devcontainer/ |
| 106 | Pre-configured VS Code extensions | GAP | Part of devcontainer |
| 107 | Zsh + Powerlevel10k | GAP | Part of devcontainer |
| 108 | Network firewall/isolation | GAP | OpenClaw init-firewall.sh |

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

### Must-Build Plugins (feature parity)

| Priority | Gap | What to build | Effort |
|----------|-----|---------------|--------|
| HIGH | `/feature-dev` 7-phase workflow | Port from OpenClaw feature-dev plugin | Medium |
| HIGH | `/hookify` rule engine | Port from OpenClaw hookify plugin (complex) | Large |
| HIGH | Security hook (9 patterns) | Port from OpenClaw security-guidance plugin | Small |
| HIGH | PR review toolkit (5 agents) | Port comment-analyzer, test-analyzer, silent-failure-hunter, type-design, simplifier | Medium |
| MED | `/commit-push-pr` workflow | Port from OpenClaw commit-commands plugin | Small |
| MED | `/clean_gone` branch cleanup | Port from OpenClaw commit-commands plugin | Small |
| MED | `/plugin-dev:create-plugin` workflow | Port from OpenClaw plugin-dev plugin | Large |
| MED | Output style plugins (explanatory, learning) | Port from OpenClaw | Small |
| MED | `/ralph-loop` iteration engine | Port from OpenClaw ralph-wiggum plugin | Medium |
| LOW | Agent SDK scaffolding | Port from OpenClaw agent-sdk-dev plugin | Medium |
| LOW | GitHub issue triage/dedupe | Port from OpenClaw built-in commands | Medium |
| LOW | CI/CD workflows (7 workflows) | Port from OpenClaw .github/ | Medium |
| LOW | DevContainer setup | Port from OpenClaw .devcontainer/ | Small |
| LOW | Settings example profiles | Port from OpenClaw examples/ | Small |

### Total Gaps: 14 items
### Estimated effort to reach full parity: ~40 hours of focused work

### Priority recommendation:
1. Security hook (small, high impact)
2. `/feature-dev` workflow (high usage)
3. `/commit-push-pr` + `/clean_gone` (quick wins)
4. PR review toolkit agents (5 agents)
5. `/hookify` rule engine (complex but powerful)
