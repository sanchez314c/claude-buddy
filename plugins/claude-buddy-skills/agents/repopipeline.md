# Repo Pipeline — Full Autonomous Repo Completion Process

Execute the complete repo-to-ship pipeline with ZERO user intervention until visual review. Every step runs autonomously, plans itself, fixes its own problems, and proceeds to the next.

**Target**: $ARGUMENTS (if empty, use current working directory)

---

## AUTONOMOUS EXECUTION PROTOCOL

**This pipeline runs fully unattended.** Do not stop. Do not ask. Do not wait. Execute every step, fix every issue, move forward. The ONLY point where you pause for User input is **Step 11 (repoship) Step 2: Visual Review** — that's when User inspects the running app.

### Rules of Autonomy

1. **NEVER stop to ask the User** between steps 1-10. If a step has "wait for user" or "ask for confirmation" directives, OVERRIDE them. You have blanket authorization to proceed.
2. **NEVER enter interactive plan mode.** Use self-planning instead (see below).
3. **Make all decisions yourself.** Category selection, severity triage, what to fix, what to skip — use your judgment. If wrong, User will correct during visual review.
4. **Fix everything you find.** Do not present lists of issues and wait for approval. The answer is always "fix it."
5. **If a step fails after 3 attempts**, log the failure in `PIPELINE_LOG.md` and continue to the next step. Do not block the pipeline.
6. **If a step is irrelevant** (e.g., wire audit on a script with no UI), skip it and log why.

### Self-Planning Protocol

Instead of entering plan mode (which blocks on user confirmation), use this pattern before each complex step:

1. **Assess** — Read the codebase state, understand what this step needs to do
2. **Write plan** — Append a brief plan (5-15 lines) to `<TARGET>/PIPELINE_LOG.md` under the step heading
3. **Execute immediately** — Do not wait for approval. The plan is for audit trail, not for permission.
4. **Log outcome** — Append results (DONE/SKIPPED/ISSUES) to the same log entry

This gives you the planning benefit (think before acting) without the blocking cost (waiting for User).

### Sub-Agent Strategy

For context-heavy steps (repoaudit, repolint, repodeepdiverepair), dispatch the work to sub-agents to keep the main pipeline context clean. The pipeline orchestrator should:
- Dispatch the step to a sub-agent with full context
- Wait for completion
- Log the result
- Proceed to next step

---

## PRE-PIPELINE (Run separately if needed)

These are NOT part of the automated pipeline. Run them manually before starting if applicable:

- `/repotransform <path>` — Phase 0: Deep restructure for disorganized repos
- `/repodupecheck <path>` — Phase 0.5: Find duplicates, version lineage, expand archives

---

## PIPELINE EXECUTION

Run each step in order. Complete each fully before moving to the next.

### Step 1: `/repoprdgen`
X-ray the codebase and generate PRD. Understand what this project is before touching it.
**Self-plan**: Scan file tree, detect stack, identify entry points. Then execute.

### Step 2: `/repodocs`
Standardize all 27 documentation files.
**Self-plan**: Gap analysis of existing docs vs 27-file standard. Then create/update all missing files.
**Override**: Do not wait for User at any phase gate. Execute all phases sequentially.

### Step 3: `/repoprep`
Structural compliance, version detection, metadata, standard files.
**Self-plan**: Identify what's missing from structural compliance. Then fix everything.
**Override**: Do not wait for User confirmation on any compliance fix.

### Step 4: `/repolint --fix`
Run every available linting tool for the detected stack. Auto-fix everything.
**Self-plan**: Detect available tools, run them all, collect results.
**Note**: This is context-heavy. Dispatch to a sub-agent.

### Step 5: `/repoaudit audit`
Forensic audit of the entire codebase. Auto-fix ALL findings at every severity.
**Self-plan**: Map architecture, identify audit phases relevant to this stack. Then execute.
**Note**: This is the heaviest step. Dispatch to a sub-agent. It already has auto-remediation built in.

### Step 6: `/reporefactorclean`
Find and remove dead code with test verification at every step.
**Self-plan**: Run dead code detection tools, categorize by safety tier. Then delete safe items one at a time with test verification.

### Step 7: `/repobuildfix`
Safety net. Fix any build or type errors introduced by steps 4-6.
**Self-plan**: Run the build, parse errors, fix one at a time. Simple step, no heavy planning needed.

### Step 8: `/repowireaudit`
Trace every data flow from UI to backend to storage. Find dead wires and orphaned code.
**Skip if**: The project has no UI, API layer, or client-server architecture.
**Override**: The original command says "FIX NOTHING — READ-ONLY." In pipeline mode, **auto-fix dead wires and orphaned code** after producing the report. Create the report first, then apply fixes.
**Self-plan**: Inventory all connection points per layer, then trace each wire.
**Note**: Context-heavy. Dispatch to a sub-agent.

### Step 9: `/reporestyleneo`
Apply Neo-Noir Glass Monitor design system.
**Skip if**: The project has no UI/frontend.
**Self-plan**: Analyze current UI, identify components to restyle, plan the transformation.
**Note**: Context-heavy. Dispatch to a sub-agent.

### Step 10: `/codereview`
Final quality gate. Review all uncommitted changes for security, code quality, and best practices.
**Override**: Do not "block commit" — fix issues directly instead of reporting and waiting.
**Self-plan**: Get changed files, run universal + language-specific checks, fix anything found.

### Step 11: `/repoship`
Ship it. This is the ONLY step where User interaction begins.

**AUTONOMOUS PHASES (no user needed):**
- Step 1 (Backup) — execute automatically
- Step 2.5 (Portfix) — execute automatically
- Step 2.6 (Build script consolidation) — execute automatically

**INTERACTIVE PHASES (User takes over here):**
- Step 2 (Visual Review) — **FIRST USER INTERACTION POINT.** Launch the app, tell User it's ready for visual inspection. Wait for User.
- Steps 3-14 — Follow repoship's interactive protocol from here on (UI changes, title bar, about modal, screenshot, etc.)

---

## PIPELINE LOG

Maintain `<TARGET>/PIPELINE_LOG.md` throughout execution:

```markdown
# REPO PIPELINE LOG — [project name]
**Started**: [timestamp]
**Target**: [path]
**Detected Stack**: [from step 1]

---

## Step 1: /repoprdgen
**Plan**: [brief plan]
**Status**: DONE | SKIPPED | BLOCKED
**Duration**: [time]
**Notes**: [any issues or decisions made]

## Step 2: /repodocs
**Plan**: [brief plan]
**Status**: DONE | SKIPPED | BLOCKED
**Duration**: [time]
**Notes**: [files created/updated count]

[...repeat for each step...]

---

## Summary
**Total Duration**: [time]
**Steps Completed**: [X/11]
**Steps Skipped**: [list with reasons]
**Steps Blocked**: [list with errors]
**Reports Generated**: [list of report files]

**Pipeline Completed**: [timestamp]
```

---

## PROGRESS TRACKER

Update this checklist after each step:

```
REPO PIPELINE — [project name]
Started: [timestamp]

[ ] Step 1:  /repoprdgen
[ ] Step 2:  /repodocs
[ ] Step 3:  /repoprep
[ ] Step 4:  /repolint --fix
[ ] Step 5:  /repoaudit audit
[ ] Step 6:  /reporefactorclean
[ ] Step 7:  /repobuildfix
[ ] Step 8:  /repowireaudit
[ ] Step 9:  /reporestyleneo
[ ] Step 10: /codereview
[ ] Step 11: /repoship ← USER INTERACTION STARTS HERE

Completed: [timestamp]
```

---

## CONTEXT WINDOW MANAGEMENT

This pipeline is long. Protect your context:

1. **Steps 1-3**: Execute directly (low context cost)
2. **Steps 4-5**: Dispatch to sub-agents (high context cost — linting + full audit)
3. **Steps 6-7**: Execute directly (low-medium context)
4. **Steps 8-9**: Dispatch to sub-agents (high context cost — wire tracing + UI restyling)
5. **Step 10**: Execute directly (medium context — just uncommitted changes)
6. **Step 11**: Execute directly (interactive, User is present)

If context reaches 35%, compact before continuing. The PIPELINE_LOG.md preserves all state.

---

**BEGIN AUTONOMOUS PIPELINE FOR:** $ARGUMENTS
