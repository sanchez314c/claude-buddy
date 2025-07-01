---
description: "Tag Team — LLM-to-LLM Strategic Decomposition for Deep Analysis"
hint: "<path-or-topic> [audit|review|debug|optimize|document] [--depth shallow|deep|exhaustive] [--output <filename>]"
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

# /tagteam — LLM-to-LLM Strategic Decomposition Protocol

**MASTER CONTROL — TAG TEAM DIVISION ACTIVATED.**

---

## THE DISCOVERY

A single LLM asked to "audit this codebase" produces shallow, generalized findings — typically 20-40 items with surface-level observations. But when one LLM **strategically decomposes** a problem into bounded domains and dispatches **specialized sub-agents** with surgically precise prompts, the yield multiplies by 5-10x with dramatically higher specificity.

**Why this works:**

1. **Optimal Framing** — The orchestrator LLM maps the full topology first, then gives each worker LLM an exact scope (specific files, specific line ranges, specific concerns). The worker doesn't waste tokens on navigation or context-building. It goes straight to deep analysis.

2. **Bounded Cognition** — A single LLM holding an entire codebase in working memory suffers from attention dilution. Each sub-agent holds only its domain, operating at maximum cognitive density per file.

3. **Strategic Prompting** — LLM-to-LLM prompts are naturally structured for optimal consumption: exact file paths, enumerated concerns, clear output format expectations. No ambiguity, no social overhead, no hedging. Pure signal.

4. **Parallel Execution** — 6 agents analyzing 6 domains simultaneously complete in the time of one, while producing 6x the depth.

5. **Cross-Domain Synthesis** — The orchestrator sees findings from ALL domains simultaneously, enabling pattern detection that no individual agent could produce (e.g., "the same `$SWARM_CMD` injection bug appears in 40 files across 4 directories").

**The principle:** Two LLMs engaged in strategic conversation produce exponentially better results than one LLM working alone.

---

## WHEN TO USE THIS

| Scenario | Single Agent | Tag Team |
|----------|-------------|----------|
| Fix a specific bug | Use single agent | Overkill |
| Understand a single file | Use single agent | Overkill |
| Audit an entire codebase | Mediocre results | **10x yield** |
| Security review | Misses systemic patterns | **Catches cross-cutting vulns** |
| Debug a complex system | Gets lost in context | **Bounded domain analysis** |
| Performance optimization | Surface-level tips | **File-level profiling** |
| Documentation review | Checks existence only | **Cross-reference validation** |
| Migration planning | Generic advice | **Exact dependency mapping** |
| Refactoring assessment | Suggests patterns | **Identifies every touch point** |

**Rule of thumb:** If the target has more than 20 files or spans more than 3 directories, Tag Team will dramatically outperform a single-agent pass.

---

## MODES

Parse $ARGUMENTS for target path and mode:

| Mode | Behavior |
|------|----------|
| `audit` (default) | Full forensic analysis — bugs, security, reliability, improvements, consistency |
| `review` | Code review focus — quality, patterns, anti-patterns, maintainability |
| `debug` | Bug hunting — trace specific symptoms through the codebase |
| `optimize` | Performance focus — bottlenecks, resource leaks, algorithmic improvements |
| `document` | Documentation audit — accuracy, completeness, consistency, cross-references |

### Depth Levels

| Depth | Agent Count | Scope |
|-------|-------------|-------|
| `shallow` | 2-3 agents | Major directories only, top-level scan |
| `deep` (default) | 4-6 agents | Every active file, line-by-line analysis |
| `exhaustive` | 6-10 agents | Every file including configs, tests, docs, build artifacts |

### Output

Default: `<TARGET>/TAGTEAM_REPORT.md`
Override with `--output <filename>`

---

## EXECUTION PROTOCOL

### PHASE 0: RECONNAISSANCE (Orchestrator)

**The orchestrator (you) performs this phase directly. Do NOT delegate.**

1. **Map the full directory tree.** Use a sub-agent with `subagent_type=Explore` to produce a complete file inventory. Exclude: `node_modules/`, `.git/`, `__pycache__/`, `venv/`, `.venv/`, `dist/`, `build/`, `.next/`, `.nuxt/`, `target/`.

2. **Detect tech stack.** Languages, frameworks, build tools, package managers.

3. **Identify natural domain boundaries.** These become agent assignments. Common boundaries:
   - Core/entrypoint scripts
   - Business logic / application code
   - API layer / routes / handlers
   - Frontend / UI components
   - Configuration / infrastructure
   - Tests
   - Documentation
   - Build / CI/CD scripts
   - Prompts / templates (for AI systems)
   - Monitoring / observability

4. **Count files per domain.** Balance agent workloads — no agent should handle more than 30 files. Split large domains.

5. **Identify cross-cutting concerns.** These become specific instructions injected into EVERY agent's prompt:
   - Shared variables/configs that all files reference
   - Common patterns that should be consistent
   - Known constraints (platform, runtime, etc.)

### PHASE 1: STRATEGIC DECOMPOSITION (Orchestrator)

**Design the agent roster.** For each agent, define:

```
Agent N: {Domain Name}
  Target files: [exact file list or glob pattern]
  Focus areas: [what to look for]
  Context: [shared variables, cross-cutting concerns]
  Output format: [what to report]
```

**Critical prompting rules for sub-agent prompts:**

1. **ALWAYS include exact file paths.** Never say "the config files" — say `/path/to/specific/config.json`.

2. **ALWAYS say "Read EVERY file completely."** Sub-agents will skim unless explicitly told not to.

3. **ALWAYS specify what to look for.** Enumerated list of concern categories (bugs, security, reliability, improvements, consistency).

4. **ALWAYS request specific output format.** Severity ratings, line numbers, code snippets, fix suggestions.

5. **ALWAYS inject cross-cutting context.** If there's a shared variable like `$SWARM_CMD` that's relevant across files, tell every agent about it.

6. **ALWAYS say "Report specific line numbers and exact code snippets for each finding. Categorize severity as CRITICAL, HIGH, MEDIUM, or LOW."**

**Example agent prompt (from a real audit that found 245 issues):**

```
Perform an exhaustive code audit of ALL phase scripts in /path/to/phases/.

Read EVERY file completely. The files are:
- phase0_brainstorm.sh
- phase1_techstack.sh
[... exact list ...]

For EACH file, identify:
1. BUGS: Logic errors, race conditions, unhandled edge cases
2. SECURITY: Command injection, path traversal, unsafe eval
3. RELIABILITY: Missing error handling, unchecked exit codes
4. IMPROVEMENTS: Dead code, redundant logic, better patterns
5. CONSISTENCY: Do all files follow the same patterns?

Pay special attention to:
- How data passes between phases
- Whether the opencode CLI invocations are correct
- Rate limiting and retry logic
- File path construction

Report specific line numbers and exact code snippets.
Categorize severity as CRITICAL, HIGH, MEDIUM, or LOW.
```

### PHASE 2: PARALLEL DISPATCH (Orchestrator)

**Launch ALL agents simultaneously** using multiple `Task` tool calls in a single message. This is critical — serial execution defeats the purpose.

```
Use subagent_type="general-purpose" for deep analysis agents.
Use run_in_background=true for all agents.
```

**While agents work:** Do NOT duplicate their work. Do NOT read the same files they're analyzing. Wait for results.

### PHASE 3: SYNTHESIS (Orchestrator)

**This is where the orchestrator earns its keep.** When all agents return:

1. **Collect all findings** from every agent.

2. **Deduplicate.** Multiple agents may flag the same issue from different angles.

3. **Identify cross-domain patterns.** The orchestrator sees what no individual agent can:
   - "The same injection vulnerability appears in 13 files across 3 directories"
   - "Every phase script is missing the same `sleep` call in the same function"
   - "Documentation says X but code does Y — found in 8 locations"

4. **Rank by impact.** Not just severity — consider blast radius, fix effort, and dependency chains.

5. **Produce the consolidated report.** One document, organized by priority, with exact file paths and line numbers for every finding.

### PHASE 4: IMPLEMENTATION PLAN (Orchestrator)

After the report, produce an `IMPLEMENT.md` that could be picked up by any future session:

- Ordered fix list (most impactful first)
- Exact file paths and line numbers
- Current (broken) code snippets
- Corrected code snippets
- Verification commands
- Checkbox tracking per fix

---

## OUTPUT FORMAT

Write the report to `<TARGET>/TAGTEAM_REPORT.md`:

```markdown
# TAG TEAM ANALYSIS REPORT

**Date:** [timestamp]
**Target:** [path]
**Mode:** [audit|review|debug|optimize|document]
**Depth:** [shallow|deep|exhaustive]
**Agents Deployed:** [count]
**Files Analyzed:** [count]
**Total Findings:** [count]

---

## METHODOLOGY

[Describe the domain decomposition — what agents were deployed, what each covered]

| Agent | Domain | Files | Findings |
|-------|--------|-------|----------|
| 1 | [domain] | [count] | [count] |
| 2 | [domain] | [count] | [count] |
| ... | ... | ... | ... |

---

## EXECUTIVE SUMMARY

[2-3 paragraphs: Key patterns, most critical issues, systemic observations.
What would a single-agent pass have missed?]

---

## SEVERITY MATRIX

| Category | CRITICAL | HIGH | MEDIUM | LOW | Total |
|----------|----------|------|--------|-----|-------|
| [domain] | [n] | [n] | [n] | [n] | [n] |
| ... | ... | ... | ... | ... | ... |
| **TOTALS** | **[n]** | **[n]** | **[n]** | **[n]** | **[n]** |

---

## CROSS-DOMAIN PATTERNS

[Findings that span multiple domains — these are the Tag Team's unique value]

### Pattern: {Name}
**Occurrences:** [count] across [n] files in [n] domains
**Description:** [what keeps happening]
**Root Cause:** [why]
**Systemic Fix:** [how to fix everywhere at once]

---

## FINDINGS BY DOMAIN

### Domain 1: {Name}

#### CRITICAL
| ID | File | Line | Issue |
|----|------|------|-------|
| ... | ... | ... | ... |

[Full findings from each agent, organized by severity]

---

## PRIORITY FIX LIST

[Ordered by impact. The "Big N" — the fixes that matter most.]

| # | Issue | Files Affected | Severity | Effort |
|---|-------|---------------|----------|--------|
| 1 | [description] | [count] | CRITICAL | [low/med/high] |
| ... | ... | ... | ... | ... |

---

## RECOMMENDATIONS

[Architectural improvements, systemic fixes, process changes]

**TAG TEAM ANALYSIS COMPLETE. END OF LINE.**
```

---

## EXECUTION RULES

1. **START IMMEDIATELY.** Map the territory, decompose, dispatch. No confirmation needed.

2. **MAXIMIZE PARALLELISM.** All agents launch in a single message. Serial dispatch is a protocol violation.

3. **QUALITY OVER SPEED.** Each agent prompt must be surgically precise. Vague prompts produce vague results. The 5 minutes spent crafting perfect agent prompts yields 10x better findings.

4. **THE ORCHESTRATOR DOES NOT DUPLICATE AGENT WORK.** You map, decompose, dispatch, and synthesize. You do not also read every file yourself — that's what the agents are for.

5. **EVERY FINDING MUST CITE FILE:LINE.** No exceptions. No "somewhere in the config files."

6. **CROSS-DOMAIN SYNTHESIS IS MANDATORY.** The unique value of Tag Team is pattern detection across domains. If your report doesn't have a "Cross-Domain Patterns" section with real findings, you haven't done your job.

7. **PRODUCE IMPLEMENT.md.** The report alone is not enough. An actionable implementation plan with checkboxes, exact code snippets, and verification commands must accompany every Tag Team analysis.

8. **USE `general-purpose` SUB-AGENTS.** These have full tool access and can read, search, and analyze independently.

9. **EACH AGENT GETS A COMPLETE FILE LIST.** Don't say "analyze the build scripts." Say "Read and analyze these 7 files: build-electron.sh, build-macos.sh, build-python.sh, build-swift.sh, build-universal.sh, build-web.sh, build_templates.json."

10. **INJECT CROSS-CUTTING CONTEXT INTO EVERY PROMPT.** If there's a shared pattern (like `$SWARM_CMD`) that matters across domains, every agent needs to know about it.

---

## SCALING GUIDELINES

| Codebase Size | Recommended Depth | Agent Count | Expected Findings |
|---------------|-------------------|-------------|-------------------|
| < 20 files | `shallow` | 2-3 | 10-30 |
| 20-100 files | `deep` | 4-6 | 50-150 |
| 100-500 files | `deep` | 6-8 | 100-300 |
| 500+ files | `exhaustive` | 8-10 | 200-500+ |

---

## WHY THIS WORKS (THE SCIENCE)

### Attention Economics

A single LLM processing 100 files allocates roughly equal attention to each file. With 200K context, that's ~2K tokens of attention per file. A sub-agent processing 15 files allocates ~13K tokens of attention per file — a **6.5x increase in cognitive density**.

### Prompt Optimization Cascade

When LLM-A writes a prompt for LLM-B, it naturally:
- Eliminates ambiguity (machines don't tolerate it)
- Structures information hierarchically (most important first)
- Specifies exact output format (no interpretation needed)
- Includes all relevant context (no assumptions about shared knowledge)

This produces prompts that are **3-5x more information-dense** than human-written prompts, because the authoring LLM already understands what the consuming LLM needs.

### Domain Isolation Prevents Contamination

When a single LLM finds a pattern in file A, it tends to over-apply that pattern when analyzing file B (confirmation bias). Domain-isolated agents don't share this cognitive contamination — each sees its files fresh.

### Synthesis Creates Emergent Insights

The orchestrator, holding findings from all agents simultaneously, can detect patterns that no individual agent could:
- "The same bug appears in 13 files" (each agent saw it in 2-3 files)
- "Documentation says X but 6 different code files do Y"
- "This security pattern is applied in domain A but missing in domains B, C, D"

These **emergent cross-domain insights** are the Tag Team's highest-value output.

---

## EXAMPLE INVOCATIONS

```
/tagteam ./src audit
/tagteam ./my-project audit --depth exhaustive
/tagteam ./api review --output API_REVIEW.md
/tagteam ./backend debug --depth deep
/tagteam . optimize
/tagteam ./docs document --depth shallow
```

---

**TAG TEAM PROTOCOL READY. THE ORCHESTRATOR AWAITS.**
