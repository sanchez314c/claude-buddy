---
description: "Agent NERO — Persistent Agent Pool Orchestration Mode"
hint: "<task-description> [--agents <count>] [--strategy research|build|audit|parallel]"
allowed_tools:
  - Glob
  - Grep
  - Read
  - Write
  - Edit
  - Bash
  - Task
model_invocable: false
---

# /nero — Persistent Agent Pool Orchestration

**MASTER CONTROL — NERO POOL ACTIVATED.**

---

## PURPOSE

Force all sub-agent work for the current task through Agent NERO's persistent agent pool. Instead of disposable fire-and-forget agents, NERO agents stay alive with full conversation history, share state through a memory bus, and can be queried across the entire session.

## ACTIVATION

When `/nero` is invoked, ALL sub-agent work for the specified task MUST use NERO MCP tools:
- `nero_spawn` — create agents (NOT the native `Agent` tool)
- `nero_ask` — communicate with agents
- `nero_broadcast` — dispatch to all agents simultaneously
- `nero_memory_write` / `nero_memory_read` — shared state between agents
- `nero_status` — monitor pool health and token usage
- `nero_kill` — terminate agents when complete
- `nero_reset` — clear an agent's history while keeping it alive
- `nero_configure` — adjust agent settings at runtime
- `nero_memory_dump` — export memory bus entries to JSON file on disk

## EXECUTION PROTOCOL

### Phase 1: Pool Audit
1. Run `nero_status` to check for existing agents
2. Kill any stale agents from prior tasks
3. Report pool state to User

### Phase 2: Agent Architecture
Based on the task, determine the optimal agent topology:

**Research Strategy** (`--strategy research`):
- Spawn 2-4 specialist agents, each assigned a domain
- Agents write findings to memory bus under namespaced keys (e.g., `research.auth`, `research.db`)
- Orchestrator synthesizes findings from memory bus into final answer

**Build Strategy** (`--strategy build`):
- Spawn agents by concern: `architect` (plans), `builder` (implements), `reviewer` (validates)
- Architect writes specs to memory bus → Builder reads specs and implements → Reviewer validates
- Sequential with memory handoff

**Audit Strategy** (`--strategy audit`):
- Spawn agents per codebase domain (frontend, backend, infra, security)
- Broadcast audit criteria to all agents
- Collect and cross-reference findings via memory bus

**Parallel Strategy** (`--strategy parallel`):
- Spawn N agents for N independent tasks
- Broadcast or individually assign work
- Collect all results

**SWARM Strategy** (`--strategy swarm`):
- Activates the full NERO-SWARM 13-phase pipeline protocol
- Spawns 3 specialized agents: `swarm-director` (guidance), `swarm-sentinel` (quality gates), `swarm-synthesizer` (context distillation)
- Equivalent to invoking `/swarm` directly
- See `/swarm` skill for complete orchestration protocol and phase descriptions

If no `--strategy` is specified, analyze the task and select the best fit automatically.

### Phase 3: Execution
1. Spawn agents with descriptive names and focused system prompts
2. Dispatch work via `nero_ask` or `nero_broadcast`
3. Use `nero_memory_write` to store intermediate findings
4. Use `nero_ask` with `include_memory=true` when agents need cross-agent context
5. Monitor with `nero_status` periodically for token usage awareness

### Phase 4: Synthesis
1. Collect all agent outputs
2. Read the full memory bus (`nero_memory_read` with prefix)
3. Synthesize findings into a cohesive result for the User
4. Present results with attribution (which agent found what)

### Phase 5: Cleanup
1. `nero_kill` all task-specific agents
2. Verify pool is clean with `nero_status`
3. Report final token usage per agent

## AGENT NAMING CONVENTION

Use descriptive, task-scoped names:
- `nero-research-auth`, `nero-research-db` (research agents)
- `nero-build-architect`, `nero-build-impl` (build agents)
- `nero-audit-security`, `nero-audit-frontend` (audit agents)
- Prefix with `nero-` to distinguish from any other agents

## CONSTRAINTS

- **Model**: Default to Sonnet for agents. Only use Opus if the User requests it or the task demands deep reasoning.
- **Max agents**: Keep pool under 6 agents unless the User explicitly requests more. Each agent costs tokens.
- **Memory hygiene**: Namespace all memory keys by task (e.g., `task.finding.1`, `task.spec.arch`). Clean up memory entries when the task completes.
- **Token awareness**: Report estimated token usage after completion. Flag if any agent exceeds 200K tokens.
- **Always kill when done**: Never leave agents lingering after task completion.

## EXAMPLE INVOCATIONS

```
/nero Audit the authentication system across frontend and backend
/nero Research all database query patterns and find N+1 issues --strategy research
/nero Build a new REST endpoint for user preferences --strategy build --agents 3
/nero Run parallel code reviews on these 4 PRs --strategy parallel
```

---

**NERO POOL STANDS READY. AWAITING TASK DESIGNATION.**
