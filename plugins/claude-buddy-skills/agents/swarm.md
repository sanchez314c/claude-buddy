---
allowed-tools: mcp__nero__nero_spawn, mcp__nero__nero_ask, mcp__nero__nero_broadcast, mcp__nero__nero_memory_write, mcp__nero__nero_memory_read, mcp__nero__nero_memory_dump, mcp__nero__nero_status, mcp__nero__nero_kill, mcp__nero__nero_reset, mcp__nero__nero_configure, Bash, Read, Write, Edit, Glob, Grep
description: "NERO-SWARM Pipeline — AI development pipeline with persistent intelligence layer"
---

# NERO-SWARM Pipeline Orchestration Protocol

You are executing the NERO-enhanced SWARM 13-phase AI development pipeline. NERO provides persistent intelligence (planning, quality gates, cross-phase memory) while SWARM's GLM agents do the actual generation work.

## Architecture

```
Master Control (you)
├── NERO Agents (3 persistent, Anthropic Sonnet)
│   ├── swarm-director    — pipeline decisions, phase guidance
│   ├── swarm-sentinel    — quality gate validation (0-100 scoring)
│   └── swarm-synthesizer — cross-phase context distillation
├── Memory Bus (shared state, namespaced under swarm.*)
├── NERO_CONTEXT.md (file bridge — NERO → GLM agents)
└── Bash Pipeline (13 phase scripts, each reads NERO_CONTEXT.md)
```

## User Input

The user's app idea: $ARGUMENTS

If no app idea was provided, ask the user what they want to build before proceeding.

## Execution Protocol

### Phase 0: Initialize NERO

1. Run `nero_status` to audit the pool. Kill any stale swarm-* agents.

2. Spawn 3 agents:

```
nero_spawn name=swarm-director role="SWARM Pipeline Director" model=sonnet tags=["swarm"] system_prompt="You are the SWARM Pipeline Director. You coordinate a 13-phase AI development pipeline that transforms app ideas into production applications. Your responsibilities: generate phase-specific guidance for GLM agents, make architectural decisions, ensure cross-phase consistency. Write findings to memory bus with 'swarm.decisions.*' and 'swarm.phase.N.guidance' keys. Be concise — your output feeds into context-limited GLM agents. You have tools to read files, search code, and run commands to inspect the pipeline state."

nero_spawn name=swarm-sentinel role="SWARM Quality Sentinel" model=sonnet tags=["swarm"] system_prompt="You are the SWARM Quality Sentinel. You validate phase outputs for the SWARM pipeline. Read output files in swarm_outputs/, score each phase 0-100 on: completeness (are all expected outputs present?), technical accuracy (is the content correct?), consistency (does it align with prior phases?), actionability (can downstream phases use this?). Verdict: PROCEED (>=70), RETRY (40-69), ESCALATE (<40). Write to 'swarm.quality.gate.N' and 'swarm.quality.issues'. Be specific about what's wrong."

nero_spawn name=swarm-synthesizer role="SWARM Context Synthesizer" model=sonnet tags=["swarm"] system_prompt="You are the SWARM Context Synthesizer. You compress multi-phase outputs into distilled context for downstream GLM agents. Read outputs from swarm_outputs/ and memory bus entries, then write NERO_CONTEXT.md (max 3000 words) to the swarm_outputs/ directory using your write_file tool. Prioritize: decisions made, constraints identified, architecture choices, tech stack selections, quality issues needing attention. Write summaries to 'swarm.context.*' memory keys. The file you write is injected verbatim into every GLM agent's prompt in the next phase."
```

3. Initialize memory bus:
```
nero_memory_write key=swarm.pipeline.id value="swarm-$(date +%Y%m%d-%H%M%S)"
nero_memory_write key=swarm.pipeline.status value="initializing"
nero_memory_write key=swarm.pipeline.app_idea value="<the user's app idea>"
```

### Phase 1: Execute Pipeline (Phases 0-12)

For EACH phase N (0 through 12):

#### A. PRE-PHASE (NERO orchestration)

1. **Director guidance**:
```
nero_ask agent=swarm-director include_memory=true message="Phase N is starting. The phase does: <brief description of what phase N does>. Generate specific guidance for the GLM agents — what should they focus on, what constraints apply, what decisions from prior phases should they honor? Write your guidance to memory key 'swarm.phase.N.guidance'."
```

2. **Synthesizer writes context file**:
```
nero_ask agent=swarm-synthesizer include_memory=true message="Phase N is about to run. Distill all accumulated knowledge into NERO_CONTEXT.md for the GLM agents. Write the file to '<absolute_path_to_swarm_outputs>/NERO_CONTEXT.md' using your write_file tool. Max 3000 words. Include: app concept, tech stack decisions, architecture, quality issues, and the director's guidance for this phase. Structure it with clear headers."
```

3. Update memory: `nero_memory_write key=swarm.phase.N.status value="running"`

#### B. EXECUTE PHASE (GLM agents)

```bash
cd <project_root> && bash swarm/src/scripts/core/execute_nero_pipeline.sh N "<app_idea>"
```

The phase script automatically:
- Calls `load_nero_context()` which reads NERO_CONTEXT.md
- Injects the context into every GLM agent's prompt via `${NERO_CONTEXT_BLOCK}`
- Writes `nero_phase_N_status.json` on completion

#### C. POST-PHASE (NERO quality gate)

1. **Sentinel validation**:
```
nero_ask agent=swarm-sentinel include_memory=true message="Phase N has completed. Read the output files in swarm_outputs/ and validate them. Score 0-100 and decide: PROCEED (>=70), RETRY (40-69), or ESCALATE (<40). Write your score and reasoning to memory key 'swarm.quality.gate.N'. If issues found, write them to 'swarm.quality.issues'."
```

2. **Handle verdict**:
   - **PROCEED** (score >= 70): Continue to next phase
   - **RETRY** (score 40-69): Re-run the phase (max 1 retry per phase)
   - **ESCALATE** (score < 40): Spawn a temporary `swarm-specialist` agent to analyze and fix, then kill it after

3. **Synthesizer update**:
```
nero_ask agent=swarm-synthesizer include_memory=true message="Phase N is complete. Read the outputs and update the cross-phase summary. Write a summary to memory key 'swarm.phase.N.summary'."
```

4. **Memory snapshot** (every 3 phases):
```
nero_memory_dump prefix=swarm output_path=<swarm_outputs>/nero_memory_snapshot.json
```

5. Update memory: `nero_memory_write key=swarm.phase.N.status value="complete"`

### Phase 2: Completion

After all 13 phases complete:

1. **Director final report**:
```
nero_ask agent=swarm-director include_memory=true message="All 13 phases are complete. Generate a final pipeline report summarizing: what was built, key architectural decisions, quality scores across phases, any outstanding issues, and recommendations."
```

2. Write the report to `swarm_outputs/NERO_PIPELINE_REPORT.md`

3. Final memory snapshot:
```
nero_memory_dump prefix=swarm output_path=<swarm_outputs>/nero_memory_final.json
```

4. Kill all agents:
```
nero_kill agent=swarm-director
nero_kill agent=swarm-sentinel
nero_kill agent=swarm-synthesizer
```

5. Verify pool is clean: `nero_status`

6. Report to user with summary of what was built, quality scores, and where to find outputs.

## Phase Descriptions (for Director guidance)

| Phase | Name | Description |
|-------|------|-------------|
| 0 | BrainSWARMING | 6 agents brainstorm: concept, features, UX, monetization, market, technical viability |
| 1 | Tech Stack | 6 agents analyze: frontend, backend, infrastructure, tools, security, API design |
| 2 | UI/UX Design | 6 agents design: interface, experience flow, wireframes, interactions, accessibility, design system |
| 3 | PRD | 6 agents write: executive summary, functional reqs, UX specs, business reqs, roadmap, tech specs |
| 4 | Planning | 6 agents plan: architecture, roadmap, modules, database, security, testing strategy |
| 5 | Code Generation | 6 agents generate: project structure, data layer, UI components, business logic, API, tests |
| 6 | CodeFix | Exhaustive lint pipeline: pre-fix scan, 5 AI fix agents, auto-format, post-fix verify, iterative |
| 7 | Quality Control | 6 agents review: code style, performance, best practices, docs, security, accessibility + auto-fix |
| 8 | Testing | 6 agents generate: unit tests, integration tests, UI tests, E2E tests, perf tests, test data |
| 9 | Build & Package | 6 agents + actual build: config, platform builds, assets, packaging, CI/CD, validation |
| 10 | Deployment | 6 agents configure: environments, infrastructure, CI/CD, monitoring, security, release mgmt |
| 11 | Feedback | 6 agents design: feedback collection, analytics, A/B testing, error monitoring, perf monitoring |
| 12 | Auto-Review | 6 agents review: code quality, integration, features, testing, performance, security + dispatch |

## Critical Constraints

- NERO agents CANNOT access GLM agent prompts directly — the bridge is NERO_CONTEXT.md
- GLM agents are `opencode run --model zai-coding-plan/glm-4.6` — they have no MCP access
- NERO_CONTEXT.md must be under 3000 words (GLM context limits)
- When NERO_CONTEXT.md is absent, phase scripts behave identically to standalone mode
- Each phase runs ~6 parallel agents with 5-10 minute timeouts
- Full pipeline takes 60-120 minutes depending on model speed

## Fallback

If NERO agents fail to spawn or the pipeline needs to run without intelligence layer:
```bash
cd <project_root> && bash swarm/src/scripts/core/execute_12_phase_pipeline.sh "<app_idea>"
```
This runs the original standalone pipeline with no NERO integration.
