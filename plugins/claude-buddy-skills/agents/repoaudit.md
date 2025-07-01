---
description: "Deep Codebase Analysis — Forensic audit, improvement proposals, and bug hunting in one command"
hint: "<path> [audit|improve|repair|full] [--exorcise]"
allowed_tools:
  - Glob
  - Grep
  - Read
  - Write
  - Edit
  - Bash
  - Task
  - Agent
model_invocable: false
---

# REPO AUDIT — Deep Codebase Analysis

**MASTER CONTROL PARANORMAL DIVISION ACTIVATED.**

Perform a forensic-level analysis of the codebase at the specified path. This command unifies three analysis protocols into one orchestrated pipeline: compliance audit with auto-fix, read-only improvement analysis with feature proposals, and deep forensic bug/security hunting.

> **Pipeline Position:** This is Phase 2. Run `/repo-prep` (Phase 1) first for structural compliance. Run `/repo-ship` (Phase 3) after to build and deploy.

**Target**: $ARGUMENTS (parse path from first token, mode from second token, flags from remaining tokens)

---

## ARGUMENT PARSING & MODE SELECTION

Parse `$ARGUMENTS` as follows:

```
Usage: /repoaudit [path] [mode] [--exorcise]

  path        Directory to analyze (default: current working directory)
  mode        One of: audit | improve | repair | full (default: audit)
  --exorcise  Repair mode only: also apply fixes after hunting ghosts
```

**Examples:**
- `/repoaudit` — audit mode on current directory
- `/repoaudit ./my-project` — audit mode on ./my-project
- `/repoaudit ./my-project improve` — improve mode (read-only analysis + proposals)
- `/repoaudit ./my-project repair` — repair mode, scan only (report, no fixes)
- `/repoaudit ./my-project repair --exorcise` — repair mode with auto-fix
- `/repoaudit ./my-project full` — run all three passes sequentially

**Mode Summary:**

| Mode | What It Does | Writes Files? | Output Report |
|------|-------------|---------------|---------------|
| `audit` | Full compliance audit + auto-fix ALL findings | Yes (fixes everything) | `AUDIT_REPORT.md` |
| `improve` | Read-only analysis + feature expansion proposals | No (read-only) | `DEEPDIVE_REPORT.md` |
| `repair` | Forensic bug/security hunt; report only by default | No (scan) / Yes (--exorcise) | `GHOSTS_REPORT.md` |
| `full` | Runs audit, then improve, then repair sequentially | Yes (audit fixes; repair conditionally) | All three reports |

**Default mode if none specified: `audit`**

After parsing, announce:
```
DETECTED MODE: [mode]
TARGET: [resolved absolute path]
FLAGS: [--exorcise if present, else none]
```

Then proceed to SHARED PHASE 0.

---

## CRITICAL DIRECTIVES (ALL MODES)

1. **YOU MUST READ EVERY SINGLE FILE.** Do not skip files. Do not skim. Do not assume you know what a file contains based on its name. You MUST ingest the full contents of every file. Use parallel sub-agents (Sonnet) to read files in batches of 10-20 for speed.

2. **MAP THE ENTIRE DIRECTORY TREE FIRST.** Before reading any file, run `find <TARGET> -type f` and `find <TARGET> -type d` to understand the full scope. Exclude `node_modules/`, `__pycache__/`, `.git/`, `.DS_Store`, `dist/`, `build/`, and other artifact dirs.

3. **AUTO-DETECT THE STACK.** Identify languages, frameworks, platforms, build systems, and runtimes before any analysis. Adapt every subsequent phase to the detected stack. Apply only phases relevant to what is actually in the codebase.

4. **MAP THE ARCHITECTURE FIRST.** Understand the full topology — entry points, data flow, dependency graph, IPC boundaries, state management. You cannot audit, improve, or hunt ghosts in a system you do not understand.

5. **ZERO FALSE POSITIVES (repair mode).** Every ghost you report must be REAL and VERIFIABLE. Cite the exact file, exact line number, exact code. If unsure, mark it `SUSPECTED` — never state certainty you do not have.

6. **CONTEXT IS EVERYTHING.** A pattern that is a bug in one context is intentional in another. Understand the WHY before flagging the WHAT. Read surrounding code, comments, config files.

7. **DO NOT SUMMARIZE FINDINGS AS YOU GO.** Collect everything first, then produce one consolidated report at the end. Do not ask questions mid-analysis unless you literally cannot proceed.

8. **USE MAXIMUM CONTEXT AND REASONING CAPACITY.** Be exhaustively comprehensive — include EVERYTHING, omit NOTHING. If you think a finding might be minor or redundant, include it anyway. Forensic completeness, not editorial curation.

9. **TRACK PROGRESS EXPLICITLY.** Maintain a mental checklist of every file. If you hit context limits, tell the user exactly where you stopped and what remains for a follow-up pass.

10. **USE PARALLEL SUB-AGENTS** for speed. Divide files into batches. Each agent analyzes its batch. Consolidate all findings into the master report.

---

## SHARED PHASE 0: STACK DETECTION, INGESTION & ARCHITECTURE MAP

**Runs for ALL modes before any mode-specific phases.**

### Phase 0.1 — Full Inventory & Tech Stack Detection

Run `find <TARGET> -type f` and `find <TARGET> -type d`. Exclude dependency dirs, build artifacts, caches, VCS dirs. Count total files, total lines of code, language breakdown.

**Check for all of the following stack fingerprints:**

**Package manifests:**
`package.json`, `Cargo.toml`, `go.mod`, `pyproject.toml`, `setup.py`, `requirements.txt`, `Pipfile`, `Gemfile`, `build.gradle`, `pom.xml`, `composer.json`, `mix.exs`, `cabal.yaml`, `Package.swift`, `*.csproj`, `CMakeLists.txt`, `Makefile`, `deno.json`, `bun.lockb`

**Lock files:**
`package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`, `Cargo.lock`, `go.sum`, `poetry.lock`, `Gemfile.lock`, `composer.lock`, `mix.lock`

**Config files:**
`tsconfig.json`, `webpack.config.*`, `vite.config.*`, `next.config.*`, `nuxt.config.*`, `angular.json`, `svelte.config.*`, `.babelrc`, `rollup.config.*`, `esbuild.*`, `turbo.json`, `nx.json`, `lerna.json`, `rust-toolchain.toml`, `Dockerfile`, `docker-compose.*`, `fly.toml`, `vercel.json`, `netlify.toml`, `serverless.yml`, `terraform/`, `pulumi/`, `k8s/`, `helm/`

**Entry points:**
`main.*`, `index.*`, `app.*`, `server.*`, `cmd/`, `src/main.rs`, `lib.rs`, `manage.py`, `wsgi.py`, `asgi.py`, `Program.cs`, `Main.java`

**Framework markers:**
`pages/`, `app/` (Next.js/Rails), `routes/`, `controllers/`, `templates/`, `views/`, `migrations/`, `prisma/`, `drizzle/`, `alembic/`, `ecto/`

**Test infrastructure:**
`jest.config.*`, `vitest.config.*`, `pytest.ini`, `conftest.py`, `.rspec`, `_test.go`, `*_test.rs`, `*Test.java`, `*.test.*`, `*.spec.*`, `cypress/`, `playwright.config.*`, `test/`, `tests/`, `spec/`, `__tests__/`

**CI/CD:**
`.github/workflows/`, `.gitlab-ci.yml`, `Jenkinsfile`, `.circleci/`, `bitbucket-pipelines.yml`, `.travis.yml`

**Infrastructure as code:**
`terraform/`, `pulumi/`, `cdk/`, `cloudformation/`, `ansible/`, `chef/`, `puppet/`

**Classify the application type** — one or more of:

| Type | Indicators |
|------|-----------|
| **Web Frontend (SPA/SSR/SSG)** | React, Vue, Svelte, Angular, Next.js, Nuxt, SvelteKit, Astro, pages/, components/ |
| **REST/GraphQL API** | Express, FastAPI, Gin, Actix, Spring Boot, Rails, Django REST, routes/, controllers/ |
| **gRPC / RPC Service** | .proto files, tonic, gRPC packages, service definitions |
| **CLI Tool** | Argument parsing (yargs, clap, cobra, argparse, click), bin/, cmd/ |
| **Desktop App** | Electron, Tauri, Qt, GTK, WinForms, SwiftUI, main window setup |
| **Mobile App** | React Native, Flutter, Swift/Kotlin native, Expo, android/, ios/ |
| **Library / SDK** | Exports-focused, no entry point, published to registry, lib/ |
| **Worker / Daemon** | Queue consumers, cron jobs, background processors, no HTTP surface |
| **Data Pipeline** | ETL scripts, DAGs (Airflow, Dagster, Prefect), batch processors |
| **ML / AI System** | Model training, inference endpoints, embeddings, vector stores |
| **Infrastructure** | Terraform, Pulumi, CDK, Ansible, Helm charts, K8s manifests |
| **Monorepo** | Multiple packages/, apps/, services/, workspace config |
| **Embedded / Systems** | C/C++/Rust with hardware targets, RTOS, drivers, firmware |
| **Game** | Game loop, ECS, rendering pipeline, asset pipeline, Unity/Godot/Unreal |
| **Blockchain / Smart Contract** | Solidity, Rust (Solana), Hardhat, Foundry, truffle-config |
| **Compiler / Language Tool** | Lexer, parser, AST, codegen, LSP server |
| **Bash Framework / Script Collection** | Shell scripts, Claude Code frameworks, prompt collections, no compiled code |

**Output the detected stack:**

```
DETECTED STACK:
  Language(s): [primary] + [secondary]
  Framework(s): [list]
  Application Type: [from table above]
  Build System: [tool]
  Package Manager: [tool]
  Test Framework: [tool]
  Deployment Target: [cloud/container/binary/package registry/app store/etc.]
```

**Adapt all subsequent analysis to the detected stack.** Apply the idioms, best practices, and common pitfalls specific to the detected language and framework:
- **Python**: PEP 8, type hints, virtual envs, async patterns, GIL implications
- **Rust**: Ownership, lifetimes, unsafe usage, error handling via Result/Option, clippy lints
- **Go**: Error handling patterns, goroutine leaks, interface satisfaction, go vet/staticcheck
- **Java/Kotlin**: Spring patterns, null safety, JVM tuning, dependency injection
- **C/C++**: Memory management, RAII, undefined behavior, sanitizer compatibility
- **TypeScript/JavaScript**: Type coverage, async/await patterns, bundle size, runtime differences (Node/Deno/Bun/browser)
- **Ruby**: Rails conventions, gem hygiene, N+1 queries, background jobs
- **Elixir**: OTP supervision trees, GenServer patterns, telemetry, hot code reloading
- **Swift/Kotlin**: Platform API usage, concurrency (async/await, coroutines), memory management
- **Rust (embedded)**: no_std compatibility, panic handling, interrupt safety
- **Solidity**: Gas optimization, reentrancy, storage layout, upgrade patterns
- **Bash**: `set -e`/`set -o pipefail`, quoting, portability, signal handling

### Phase 0.2 — Topology Map

- **Entry points**: What starts the application? (main files, CLI entry, server bootstrap, Lambda/Cloud Function handlers, GUI app main, daemon entry, test runners, user-invoked scripts)
- **Data flow**: How does data move? (HTTP, gRPC, GraphQL, WebSocket, IPC, message queues, file I/O, stdin/stdout, pipes, shared memory, database triggers)
- **Trust boundaries**: Where does untrusted input enter? (HTTP params, WebSocket messages, file uploads, CLI args, env vars, IPC from renderer, user config files, deserialized data, queue messages)
- **State stores**: Where does state live? (SQL databases, NoSQL, files, in-memory, localStorage, session stores, Redis, etcd, environment, config files, keychain/keystore)
- **External dependencies**: What does the app talk to? (APIs, databases, message brokers, file systems, other processes, cloud services, hardware interfaces)
- **Call graph**: Which scripts/modules call/source/invoke other scripts/modules? Build the complete dependency tree.
- **Orphaned files**: Identify files never referenced by anything else.
- **Execution order**: Intended sequence of operations from start to finish.
- **Configuration & environment**: All environment variables used (both set and consumed), all hardcoded paths/URLs/API endpoints/model names/credentials, all config files and what they control.

### Phase 0.3 — Full Codebase Ingestion

Read the ENTIRE project tree. For every file, internalize:

- Its purpose and responsibilities
- Its relationships and dependencies (imports, calls, data flow)
- Its patterns (error handling, logging, config, naming conventions, state management)
- Its rough quality (duplication, complexity, dead code, TODO/FIXME/HACK comments)
- Its adherence to the detected stack's idiomatic conventions

After ingestion, produce a **Codebase Architecture Map** covering:

- **Directory structure** and the reasoning behind it
- **Core modules** and their single-sentence responsibilities
- **Data flow diagram**: entry points -> processing -> storage -> output
- **External dependencies** and integration points (APIs, databases, message queues, file systems, hardware)
- **Configuration surface area**: env vars, config files, feature flags, compile-time flags, runtime args
- **The "style" of the codebase**: paradigms (OOP, functional, procedural, actor-based, reactive), conventions, idioms in use
- **Language-specific observations**: version constraints, compiler flags, runtime requirements, platform targets
- **Build & deployment surface**: how is the application built, packaged, and shipped?

Also produce a **Pipeline/Workflow Inventory** — map every distinct processing pipeline from input to output. For each pipeline document:

- **Trigger**: what initiates it (HTTP request, cron, queue message, user action, event, CLI invocation, signal, hardware interrupt, file watcher, webhook, blockchain event)
- **Input**: what data it ingests and from where
- **Processing**: what transformations, validations, or business logic it applies
- **External calls**: what services/APIs/databases/hardware it interacts with
- **Quality gates**: what checks, filters, or validation exist before output
- **Output**: where results go (database, file, API response, queue, UI, external service, stdout, hardware, blockchain)
- **Failure mode**: what happens when it fails (retry, dead letter, silent drop, error response, crash, supervisor restart, circuit breaker, fallback)
- **Concurrency model**: serial, threaded, async, actor-based, multi-process, distributed

### Phase 0.4 — Dependency Health Check

Read ALL dependency manifests: `package.json`, `requirements.txt`, `pyproject.toml`, `Pipfile`, `go.mod`, `go.sum`, `Cargo.toml`, `Cargo.lock`, `Gemfile`, `pom.xml`, `build.gradle`, `composer.json`, `Package.swift`, `pubspec.yaml`, `mix.exs`, `CMakeLists.txt`, `vcpkg.json`, `Makefile`, etc.

- Flag known problematic or deprecated packages
- Flag wildcard/range version specs that could pull breaking changes
- Flag dev dependencies in production bundles
- Flag duplicate dependencies at different versions
- Flag dependencies with known CVEs (check advisory databases where recognizable)
- Flag dependencies that are unmaintained, archived, or abandoned
- Flag pinning to exact versions that prevent security patches
- Flag unused dependencies still in manifests
- Flag dependencies imported for a single utility function (could be hand-rolled)
- Flag missing lockfiles (or lockfiles not committed)
- Flag circular build dependencies

---

## AUDIT MODE PHASES

*Runs when mode is `audit` or `full`. After completing, proceeds to auto-remediation.*

### Audit Phase 1: Structural Reconnaissance

#### 1.1 — Directory & File Inventory
- Complete tree listing of every file and directory
- Categorize each file by type: bash script, prompt/template, config, documentation, data, utility, test, other
- Note file sizes, last-modified dates
- Identify hidden files, temp files, backup artifacts, or unintentional files

#### 1.2 — Dependency & Execution Flow Mapping
- Trace ENTRY POINTS: Which scripts are called directly by user or Claude Code?
- Map CALL GRAPH: Which scripts call/source/invoke other scripts? Build complete dependency tree.
- Identify which prompt files are referenced by which scripts, and how they're injected (cat, variable substitution, heredoc, piping)
- Document EXECUTION ORDER: Intended sequence of operations from start to finish
- Flag orphaned files never referenced by anything else

#### 1.3 — Configuration & Environment Analysis
- All environment variables used across the framework (both set and consumed)
- All hardcoded paths, URLs, API endpoints, model names, or credentials
- All configuration files and what they control
- All `.env`, `.config`, `.yaml`, `.json`, `.toml` files and their relationships

---

### Audit Phase 2: Bash Script Deep Audit

For EVERY bash script:

#### 2.1 — Correctness & Bugs
- Syntax errors or potential parsing issues
- Unquoted variables (word splitting / globbing bugs)
- Missing/incorrect error handling (`set -e`, `set -o pipefail`, trap handlers)
- Race conditions in parallel/concurrent operations
- Incorrect `[` vs `[[`, `==` vs `=`, arithmetic contexts
- Off-by-one errors in loops or string manipulation
- Broken pipe handling, signal handling issues
- Commands failing silently (missing `|| exit 1`, unchecked return codes)
- Subshell scope issues (variables in pipelines not propagating)

#### 2.2 — Security Vulnerabilities
- Command injection risks (unescaped input to eval, bash -c, xargs)
- Path traversal vulnerabilities
- Insecure temp file creation (not using `mktemp`)
- Credentials or API keys hardcoded or logged
- Unsafe `curl` without certificate verification
- World-writable files/directories
- TOCTOU race conditions
- Unsafe deserialization or eval of external data

#### 2.3 — Robustness & Edge Cases
- Behavior from unexpected working directories
- Empty inputs, missing files, missing dependencies
- Disk full, network down, API rate limit scenarios
- Timeout handling on network calls and long operations
- Filenames with spaces, special characters, unicode
- Partial failure mid-execution — state consistency
- Cleanup handlers for interrupted execution

#### 2.4 — Performance & Efficiency
- Unnecessary subshell forks (`cat file | grep` vs `grep file`)
- Useless use of cat/echo anti-patterns
- N+1 problems (looping API calls that could be batched)
- Redundant file reads or repeated expensive operations
- Large files loaded into memory when streaming would work
- Missing parallelization opportunities

#### 2.5 — Portability & Compatibility
- Bashisms that break on POSIX sh (if portability intended)
- GNU vs BSD tool differences (sed, grep, date)
- macOS vs Linux compatibility issues
- Missing dependency checks for required tools
- Hardcoded paths assuming specific OS/directory structure

#### 2.6 — Code Quality & Maintainability
- Missing/inadequate comments on complex logic
- Inconsistent naming conventions (variables, functions, files)
- Functions too long or doing too many things
- Copy-pasted code that should be shared functions
- Dead code (unreachable branches, commented-out blocks)
- Magic numbers or unexplained string literals
- Missing usage/help text for user-facing scripts

---

### Audit Phase 2.5: Dependency Vulnerability Scan (MANDATORY)

**CRITICAL: This phase MUST be executed for ALL projects with package managers.**

#### 2.5.1 — Node.js Projects (npm/yarn/pnpm)

**ALWAYS RUN:**
```bash
npm audit
npm audit fix
```

**Ask User Before --force:**
- If `npm audit fix` leaves vulnerabilities that require `--force` (breaking changes)
- Present the list of breaking changes and ASK USER before running `npm audit fix --force`
- Common breaking upgrades: Electron major versions, React major versions, framework upgrades

**Report Format:**
```markdown
### Dependency Vulnerabilities

| Package | Severity | Vulnerability | Fix Available | Breaking Change |
|---------|----------|---------------|---------------|-----------------|
| tar | HIGH | Path traversal | Yes (npm audit fix) | No |
| electron | MODERATE | ASAR bypass | Yes (--force) | Yes (33->41) |
```

#### 2.5.2 — Python Projects (pip/poetry)

**ALWAYS RUN:**
```bash
pip-audit  # If available
# OR
safety check  # If available
# OR check requirements.txt for known vulnerable versions
```

#### 2.5.3 — Go Projects

**ALWAYS RUN:**
```bash
go list -m -json all | nancy sleuth  # If available
# OR check go.mod for outdated versions
```

#### 2.5.4 — Rust Projects

**ALWAYS RUN:**
```bash
cargo audit  # If available
```

#### 2.5.5 — Remediation Protocol

1. **Run `npm audit fix` (or equivalent) FIRST** — fixes non-breaking vulnerabilities
2. **Report remaining vulnerabilities** with severity and impact
3. **For breaking changes**: Ask user before proceeding with `--force`
4. **Document all fixes** in CHANGELOG.md
5. **Rebuild native modules** if Node ABI changed (e.g., `@electron/rebuild`)

---

### Audit Phase 3: Prompt & Template Audit

For EVERY natural language prompt/template file:

#### 3.1 — Prompt Engineering Quality
- Clarity and specificity of instructions
- Role/persona framing effectiveness
- Few-shot examples where needed
- Edge case handling in instructions
- Output format specifications — precise enough to parse?
- Token efficiency — unnecessary verbosity?
- Conflicting instructions within same prompt
- Instructions Claude is likely to ignore based on known model behavior

#### 3.2 — Variable Substitution & Templating
- All template variables properly populated at runtime?
- Template variables defined but never substituted?
- Substitution patterns that break with special characters?
- Proper escaping of user content injected into prompts?

#### 3.3 — Prompt Injection & Safety
- User-controlled input injected in ways that override system instructions?
- Proper boundaries between system instructions and user content?
- Multi-turn conversation history manipulation risks?

#### 3.4 — Coherence Across Framework
- Consistent terminology and conventions across prompt files?
- Contradictory instructions between different files?
- Consistent persona/role across all prompts?
- Sequential prompts properly building on each other's context?

---

### Audit Phase 4: Integration & Orchestration Audit

#### 4.1 — Inter-Component Communication
- How scripts pass data between each other (files, stdout, env vars, temp files)
- Serialization/deserialization boundaries that could fail
- Validation of data between components
- Assumptions about data format not enforced

#### 4.2 — State Management
- State persistence between operations
- Corrupt/missing/versioned state file handling
- Locking for concurrent access to shared state
- Crash recovery at any execution point

#### 4.3 — Error Propagation
- Sub-component failure propagation to caller
- Error message informativeness for diagnosis
- Logging comprehensiveness for debugging
- Silent failures where errors are swallowed

#### 4.4 — Claude Code Integration Specifics
- CLAUDE.md and .claude/ directory conventions used correctly?
- Assumptions about Claude Code behavior across versions?
- Context window limitation robustness?
- Claude Code orchestration anti-patterns?

---

### Audit Phase 5: Documentation & Completeness Audit

#### 5.1 — Documentation Coverage
- Top-level README / getting-started guide
- Every script's purpose documented
- Complex workflows with sequence diagrams / step-by-step guides
- Architecture overview document
- Environment setup requirements

#### 5.2 — Missing Components
- Referenced files/scripts that don't exist
- Features mentioned in docs but not implemented
- TODO/FIXME/HACK comments indicating unfinished work
- Missing features/safeguards a production framework should have

---

### Audit Phase 6: Automatic Remediation (MANDATORY)

After the audit report is written, you MUST automatically fix all findings. Do NOT ask the user whether to proceed — remediation is part of the audit pipeline.

#### 6.1 — Remediation Execution

**ZERO TOLERANCE POLICY: FIX EVERYTHING. NO EXCEPTIONS. NO DEFERRALS.**

We do not ship code with known errors. Every finding at every severity level gets fixed before the audit is marked complete. There is no such thing as "too minor to fix" or "deferred to next iteration."

1. **Dispatch parallel sub-agents** to fix findings by file/category groupings. Group related fixes to avoid edit conflicts.
2. **Fix ALL findings — CRITICAL, HIGH, MEDIUM, LOW, and INFO.** Fix them in priority order (CRITICAL first, then HIGH, then MEDIUM, then LOW, then INFO), but fix ALL of them.
3. **Each fix must be verified** — the sub-agent must read the file, apply the fix, and confirm the change was applied correctly.
4. **Do NOT skip fixes** because they seem hard. If a fix requires restructuring (e.g., replacing a conversation loop pattern), implement the fix properly.
5. **Do NOT defer fixes** to "future work" or mark them as "low priority, not fixed." If you found it, you fix it. The only acceptable deferral is a major dependency version upgrade (e.g., Electron 25 to 34) that would break the entire build — and even then, document exactly what needs to happen.
6. **INFO findings** that are purely observational (no code change possible) are the only items that may remain unfixed. If an INFO finding has a concrete fix, apply it.

#### 6.2 — Remediation Constraints

- **Never break existing functionality** — if a fix changes behavior, ensure the new behavior is correct.
- **Never upgrade major dependency versions** (e.g., Electron 25->34, React 18->19) during auto-remediation. These require separate migration work. Instead, note them as "REQUIRES MANUAL MIGRATION" in the report.
- **Always back up files before multi-line edits** — use the standard backup protocol.
- **Update CHANGELOG.md** with a timestamped entry listing all fixes applied.

#### 6.3 — Remediation Report

After all fixes are applied, append a `## REMEDIATION LOG` section to the AUDIT_REPORT.md:

```markdown
## REMEDIATION LOG

**Remediation Date:** [date/time]
**Total Findings:** [count]
**Findings Fixed:** [count] (must equal total or explain why not)

### Fixed Findings
| ID | Severity | Finding | Fix Applied |
|----|----------|---------|-------------|
| C1 | CRITICAL | description | what was changed |
| H1 | HIGH | description | what was changed |
| M1 | MEDIUM | description | what was changed |
| L1 | LOW | description | what was changed |
| ... | ... | ... | ... |

### Requires Manual Migration (ONLY for major dependency upgrades)
| ID | Severity | Finding | Migration Required |
|----|----------|---------|-------------------|
| (This section should be empty for most audits) | | | |
```

**The "Deferred" concept does not exist.** Every finding gets fixed. The only exception is major dependency version upgrades that would break the build (e.g., Electron 25 to 34, React 17 to 19). Everything else — CRITICAL through LOW — gets fixed in this session.

#### 6.4 — Post-Remediation Validation

After all fixes are applied:
1. **Run dependency vulnerability fix** (`npm audit fix` or equivalent) — MANDATORY
2. **Rebuild native modules** if Node ABI changed (Electron projects: `npx @electron/rebuild`)
3. **Run the build** (`npm run build`, `cargo build`, `go build`, etc.) to verify nothing is broken.
4. **Run linting** if available (`npm run lint`, `eslint`, etc.).
5. If build or lint fails, fix the regression before completing.
6. **Test app launch** (`./run-source-linux.sh` or equivalent) to verify it opens.
7. Report build/lint/launch status in the remediation log.

---

### Audit Mode Output Format

Write the audit report to `<TARGET>/AUDIT_REPORT.md`:

```markdown
# FORENSIC AUDIT REPORT
**Audit Date:** [date]
**Auditor:** Master Control (Claude Code)
**Framework Location:** [path]
**Total Files Analyzed:** [count]
**Total Lines of Code:** [count]

## EXECUTIVE SUMMARY
[2-3 paragraph overview of overall framework health, critical findings, top recommendations]

## SEVERITY CLASSIFICATION
- CRITICAL: Security vulnerabilities, data loss risks, breaking bugs
- HIGH: Significant bugs, reliability issues, major gaps
- MEDIUM: Code quality issues, minor bugs, missing error handling
- LOW: Style issues, minor improvements, nice-to-haves
- INFO: Observations, architectural notes, suggestions

## FILE INVENTORY
[Complete listing of every file with category and status]

## DEPENDENCY & FLOW MAP
[Architecture diagram in text/mermaid format showing component connections]

## FINDINGS BY SEVERITY

### CRITICAL FINDINGS
[file, line number(s), description, impact, recommended fix with code]

### HIGH FINDINGS
[Same format]

### MEDIUM FINDINGS
[Same format]

### LOW FINDINGS
[Same format]

### INFORMATIONAL NOTES
[Same format]

## FINDINGS BY FILE
[Every file with ALL findings, regardless of severity — for file-by-file fixes]

## PROMPT QUALITY SCORECARD
[Table rating each prompt: Clarity, Specificity, Edge Case Handling, Output Format, Token Efficiency — scored 1-5]

## MISSING COMPONENTS & RECOMMENDATIONS
[What should exist but doesn't]

## ARCHITECTURAL RECOMMENDATIONS
[High-level suggestions for framework improvements]

## APPENDIX: RAW FILE ANALYSIS NOTES
[Detailed notes on each file — include EVERYTHING observed]

## REMEDIATION LOG
[Appended after Phase 6 completes]
```

---

## IMPROVE MODE PHASES

*Runs when mode is `improve` or `full`. This is a READ-ONLY pass. No code is written or modified.*

### Improve Phase 2: Refinement Audit

Analyze every module against these seven dimensions. Be specific — cite file paths and line ranges.

#### 2a. Core Domain Logic (DEEP DIVE — PRIORITY FOCUS)

This is the most important section. Go file-by-file, function-by-function through every component that implements the application's primary purpose. Evaluate:

**Completeness & Coverage**

- What does the application claim to do vs. what is actually implemented?
- What major capabilities are MISSING that users would reasonably expect?
- Are there features that are partially implemented, stubbed out, or wired up but not functional?
- Is there a pluggable/extensible architecture, or is each variation hardcoded?
- How painful is it to add a new [provider/source/handler/adapter/plugin/driver/backend/target] for the core domain?
- For libraries/SDKs: is the public API surface complete, consistent, and well-documented?
- For CLIs: are subcommands, flags, and help text complete and consistent?
- For UIs: are all user flows complete from start to finish?

**Data Ingestion & Processing**

- What data sources does the application consume? List every single one.
- How does data enter the system? (APIs, files, user input, scrapers, queues, webhooks, sensors, stdin, IPC, shared memory, blockchain, hardware registers)
- Is ingested data validated, sanitized, and normalized before processing?
- What happens when a data source is down, rate-limited, or returns garbage?
- Are there retries with backoff? Circuit breakers? Graceful degradation?
- How are duplicates handled across processing runs?
- What is the data freshness guarantee? Scheduled, event-driven, continuous, or on-demand?
- Are there stale data paths where old data could contaminate current processing?
- For typed languages: are data boundaries properly typed (not `any`/`interface{}`/`Object`/`void*`)?
- For untyped languages: is there runtime validation at system boundaries?

**Business Logic & Decision Making**

- Where are the critical business rules implemented? Are they centralized or scattered?
- Are decision points well-documented or opaque?
- Is there a clear separation between policy (what to do) and mechanism (how to do it)?
- Are thresholds, weights, scoring models, or heuristics configurable or hardcoded?
- Can the decision logic be tested independently of I/O?
- For ML systems: is there a clear boundary between model inference and application logic?

**Output & Delivery**

- How are results delivered to consumers? (API response, file, queue, notification, UI render, email, webhook, stdout, hardware output, transaction)
- Is output quality assessed before delivery? Automated validation? Human review? Nothing?
- Is there multi-format/multi-target support or is output locked to one destination?
- Can output be previewed, staged, or rolled back?
- For APIs: are response schemas documented and consistent?
- For UIs: is rendering correct, accessible, and responsive?

**External Service Integration**

- What external APIs/services/databases/hardware does the application depend on?
- How are credentials managed? (env vars, secrets manager, config files, keychain, hardware security module, hardcoded)
- What happens when a credential expires or gets revoked?
- Are we respecting rate limits and ToS for external services?
- Is there request throttling, connection pooling, or retry logic?
- Are external call timeouts configured? What happens on timeout?

#### 2b. Code Quality & Maintainability

- Duplicated logic that should be abstracted
- Functions/methods that violate single responsibility
- Inconsistent patterns (e.g., error handling done 3 different ways)
- Missing or misleading type annotations / interfaces / schemas / documentation
- Dead code, unreachable branches, unused exports/functions/types
- Naming inconsistencies (mixed conventions within the same layer)
- God files/classes/modules doing too many things
- Inappropriate coupling between layers or modules
- For OOP: inheritance hierarchies that should be composition
- For FP: impure functions disguised as pure, missing monadic error handling
- For Go: exported symbols that should be unexported, inconsistent receiver types
- For Rust: unnecessary clones, missing derives, suboptimal trait bounds
- For Python: missing `__init__.py`, circular imports, mutable default arguments
- Stack-specific anti-patterns and linter violations

#### 2c. Robustness & Error Handling

- **Unhandled errors**: uncaught exceptions, unhandled promise rejections, ignored Result/Error returns, unchecked nil/null, panic in production code, unhandled errno
- Missing input validation or sanitization at system boundaries
- **Race conditions**: data races, TOCTOU, deadlocks, goroutine leaks, thread safety violations, mutex ordering issues
- Missing retry logic on external calls (network, disk, IPC)
- Failure modes that cascade silently — if one component fails, does the whole system stall?
- Missing or inadequate timeouts on outbound calls (HTTP, database, RPC, IPC, hardware I/O)
- Missing graceful shutdown (in-flight work dropped on SIGTERM/SIGINT)
- For long-running processes: memory leaks, file descriptor leaks, connection pool exhaustion
- For distributed systems: split-brain scenarios, message ordering assumptions, at-least-once vs. exactly-once
- For embedded: stack overflow risk, interrupt handler safety, watchdog timer handling
- For blockchain: reentrancy, front-running, oracle manipulation

#### 2d. Performance

- N+1 queries or redundant data fetching
- Data that could be cached with a short TTL but is not (in-memory, Redis, CDN, memoization)
- Jobs/tasks that run serially but could be parallelized
- Large payloads that should be paginated, streamed, or compressed
- Memory leaks or unbounded growth patterns in long-running processes
- Redundant data storage (same data stored in multiple places without sync)
- Missing connection pooling (database, HTTP, gRPC, socket)
- Blocking operations in async/event-driven/non-blocking code paths
- For compiled languages: missed compiler optimizations, unnecessary allocations, cache-unfriendly data layouts
- For JVM: GC pressure, object churn, boxing overhead
- For Python: GIL bottlenecks, sync code in async paths, missing C extensions for hot paths
- For frontend: bundle size, render blocking, unnecessary re-renders, missing lazy loading, unoptimized assets
- For databases: missing indexes, full table scans, unoptimized queries, missing query plans
- For ML: batch size tuning, GPU utilization, unnecessary data copies between CPU/GPU
- For embedded: interrupt latency, DMA usage, memory alignment, power consumption

#### 2e. Security

- Hardcoded secrets, tokens, API keys, or private keys
- Missing authentication/authorization checks on routes, endpoints, actions, or resources
- **Injection vulnerabilities**: SQL injection, XSS, command injection, path traversal, LDAP injection, template injection, deserialization attacks, prototype pollution, header injection
- Overly permissive CORS, firewall rules, network policies, or access controls
- Sensitive data in logs, error messages, stack traces, or debug output
- Secrets in build artifacts, container images, client-side bundles, or version control
- Missing encryption for data at rest or in transit
- **Platform-specific**: Electron nodeIntegration/contextIsolation, mobile WebView bridges, container privileges, setuid binaries, capability escalation
- For web: CSRF, clickjacking, open redirects, cookie security flags, CSP headers, SSRF
- For APIs: broken object-level authorization, mass assignment, excessive data exposure
- For smart contracts: reentrancy, integer overflow, unchecked external calls, storage collision
- For embedded: debug ports left open, unsigned firmware, buffer overflows
- Dependency vulnerabilities: known CVEs in direct or transitive dependencies
- For cryptography: weak algorithms, improper IV/nonce usage, timing attacks, insufficient key length

#### 2f. Developer Experience

- Missing or outdated documentation (README, API docs, architecture docs, inline docs)
- Missing tests or low-coverage areas (unit, integration, E2E, property-based, fuzz)
- Difficult local setup / missing dev scripts / missing run scripts / undocumented prerequisites
- Unclear or brittle configuration (magic values, undocumented env vars, implicit defaults)
- Is there a way to run the app against mock/sample data without hitting live services?
- Missing linting / formatting enforcement (language-appropriate: eslint, clippy, golangci-lint, ruff, rubocop, etc.)
- Missing CI/CD pipeline or broken build
- Missing contribution guidelines or development workflow documentation
- For libraries: missing examples, unclear API documentation, no changelog
- For monorepos: unclear workspace boundaries, missing cross-package scripts
- Long build times that could be optimized (caching, incremental builds, parallel compilation)
- Missing or broken IDE/editor support (LSP config, debug launch configs, devcontainer)

#### 2g. Observability

- Can you look at a dashboard or log and understand: what the system is doing right now, what succeeded, what failed, and why?
- Missing logging at critical decision points
- No structured error context (just raw stack traces or generic messages)
- Missing health checks, readiness probes, or liveness probes
- No metrics, tracing, or performance monitoring hooks
- No alerting when critical components fail or degrade
- For distributed systems: missing correlation IDs, distributed tracing, request tracking
- For background workers: no visibility into queue depth, processing rate, or failure rate
- For ML: no model performance tracking, data drift detection, or inference latency metrics
- For embedded: no telemetry, diagnostic logging, or crash reporting
- Missing audit trail for security-sensitive operations

---

### Improve Phase 3: Feature Expansion Analysis

Based on your deep understanding of the architecture, propose feature expansions. For each proposal:

- **Feature Name** — concise label
- **User Value** — what problem it solves or what capability it adds
- **Architectural Fit** — how it aligns with existing patterns (don't fight the codebase)
- **Implementation Sketch** — which existing modules it touches, what new modules it needs, key interfaces
- **Complexity Estimate** — S / M / L with brief justification
- **Dependencies & Risks** — what it requires, what could go wrong
- **Suggested Priority** — based on value-to-effort ratio

Organize expansions into these categories (adapt labels to match the application's domain):

#### Core Capability Expansions
- New integrations, providers, adapters, drivers, backends, or data sources the architecture could support
- Real-time processing capabilities vs. current batch/polling patterns (or vice versa if appropriate)
- Capabilities the existing infrastructure almost supports but are not exposed
- Missing CRUD operations, API endpoints, CLI commands, or UI flows for data that clearly exists
- Cross-platform or multi-target support the architecture could accommodate

#### Quality & Intelligence Expansions
- Automated validation, scoring, or ranking of outputs
- Feedback loops where results inform future processing
- A/B testing, variant generation, or experimentation with automated selection
- Analytics or reporting on system performance and output quality
- For ML: model versioning, experiment tracking, A/B model comparison
- For data pipelines: data quality monitoring, schema evolution, lineage tracking

#### Operational & Admin Expansions
- Admin dashboard, CLI, or control plane for system health, throughput, and status
- Automation opportunities for manual or multi-step workflows
- Webhook, event, or notification capabilities the architecture could support
- Batch processing or bulk operation variants of existing single-item operations
- Manual override / curation layer for human-in-the-loop control
- Backup, disaster recovery, or data export capabilities
- Multi-environment support (dev, staging, production) with proper isolation

#### Developer & Platform Expansions
- Plugin/extension architecture for third-party contributions
- API versioning, documentation generation, or SDK/client generation
- Multi-tenancy, user isolation, or workspace capabilities
- Configuration UI or management interface instead of file/env-var-only config
- Improved testing infrastructure (test fixtures, factories, mocks, contract tests)
- Developer tooling (custom linters, code generators, scaffolding scripts)
- For libraries: more language bindings, WASM compilation, FFI support

---

### Improve Phase 4: Prioritized Action Plan

Synthesize everything into a single prioritized action plan with three tiers:

#### Tier 1: Quick Wins (< 1 hour each)
Refinements that improve quality with minimal risk. Things you could ship today.

#### Tier 2: High-Value Improvements (1-4 hours each)
Refinements or features that meaningfully improve the product. Worth scheduling this week.

#### Tier 3: Strategic Expansions (4+ hours each)
Larger features or refactors that require planning. Worth scoping and designing.

For each item across all tiers, include:
- **What to do** (specific, actionable)
- **Where to do it** (file paths and line ranges)
- **Why it matters** (user impact, risk reduction, or developer velocity)
- **What to watch out for** (breaking changes, edge cases, dependencies)

Bias the prioritization toward the application's core domain logic and data processing layer. A polished UI consuming bad data produces a bad product. A rough UI consuming excellent data still delivers value. Fix the intelligence layer first.

For libraries/SDKs: bias toward API correctness, documentation, and backward compatibility.
For infrastructure: bias toward reliability, security, and operational simplicity.
For embedded: bias toward safety, correctness, and resource efficiency.

---

### Improve Mode Output Format

Write the analysis to `<TARGET>/DEEPDIVE_REPORT.md`. Structure as a single document with clear headers for each phase. Use file paths as anchors throughout. Be direct — state what is wrong and what is missing without hedging. If something is good, say so briefly and move on. Spend your depth budget on problems and opportunities.

Begin with the detected stack summary from Phase 0. This anchors the entire analysis.

```markdown
# CODEBASE DEEP DIVE REPORT
**Analysis Date:** [date]
**Analyst:** Master Control (Claude Code)
**Target:** [path]
**Total Files Analyzed:** [count]
**Total Lines of Code:** [count]

## DETECTED STACK
[Stack summary from Phase 0]

## ARCHITECTURE MAP
[Directory structure, module map, data flow diagram, pipeline inventory]

## REFINEMENT AUDIT

### 2a. Core Domain Logic
[File-by-file, function-by-function findings]

### 2b. Code Quality & Maintainability
[Findings with file:line citations]

### 2c. Robustness & Error Handling
[Findings with file:line citations]

### 2d. Performance
[Findings with file:line citations]

### 2e. Security
[Findings with file:line citations]

### 2f. Developer Experience
[Findings with file:line citations]

### 2g. Observability
[Findings with file:line citations]

## FEATURE EXPANSION PROPOSALS

### Core Capability Expansions
[Proposals]

### Quality & Intelligence Expansions
[Proposals]

### Operational & Admin Expansions
[Proposals]

### Developer & Platform Expansions
[Proposals]

## PRIORITIZED ACTION PLAN

### Tier 1: Quick Wins
[Items]

### Tier 2: High-Value Improvements
[Items]

### Tier 3: Strategic Expansions
[Items]
```

Use your maximum context window. Be exhaustively thorough — do not omit, summarize, or leave out ANY information. Include every single detail, data point, and observation. I need EVERYTHING.

---

## REPAIR MODE PHASES

*Runs when mode is `repair` or `full`. Defaults to scan-only. Add `--exorcise` to also apply fixes.*

**MASTER CONTROL PARANORMAL DIVISION ACTIVATED.**

Hunt down every ghost lurking in the codebase — the bugs that have not bitten yet, the security holes waiting to be exploited, the dead code rotting in the walls, the race conditions ticking like time bombs, the memory leaks dripping in the dark.

This is not a linter. This is not a style check. This is a **deep forensic investigation** into the living, breathing corruptions hiding in the matrix.

| Sub-Mode | Behavior |
|----------|----------|
| `scan` (default) | Hunt and report only. Touch nothing. Produce `GHOSTS_REPORT.md`. |
| `--exorcise` | Hunt, report, AND fix every ghost found. Create backup first. |

---

### Repair Phase 1: The Hunt — Security Ghosts

The most dangerous ghosts. These can be exploited.

#### 1.1 — Injection Vectors
- **SQL Injection**: String concatenation in queries, missing parameterized queries, ORM raw query misuse, f-strings in SQL, format strings in queries
- **Command Injection**: User input flowing to `exec()`, `spawn()`, `system()`, `eval()`, `child_process`, `os.popen()`, `subprocess.run(shell=True)`, backtick execution, `Runtime.exec()`, `os.exec()`
- **XSS**: Unescaped user content in HTML/templates, `dangerouslySetInnerHTML`, `innerHTML`, `document.write()`, `v-html`, `[innerHTML]`, `{!! !!}`, `| safe`, `mark_safe()`, missing CSP headers
- **Path Traversal**: User input in file paths without sanitization, `../` sequences, missing path canonicalization, symlink following, archive extraction (zip slip)
- **Prototype Pollution** (JS/TS): Unsafe `Object.assign()`, recursive merge of user-controlled objects, `__proto__` access
- **Deserialization**: Unsafe `pickle.loads()`, `yaml.load()` without SafeLoader, `unserialize()`, `JSON.parse()` of untrusted schema, `Marshal.load()`, Java `ObjectInputStream`
- **Template Injection**: User input in template strings evaluated server-side (Jinja2, EJS, Handlebars `{{{triple}}}`, Mako, Twig)
- **LDAP/XML/SSRF/Header Injection**: Any user input reaching structured query/protocol/URL contexts
- **Regex DoS (ReDoS)**: User-controlled input matched against exponential-backtracking patterns

#### 1.2 — Authentication & Authorization Ghosts
- Missing auth checks on routes/endpoints/RPC handlers
- Broken session management (predictable tokens, missing expiry, no rotation)
- Hardcoded credentials, API keys, tokens, passwords (in code, config, comments, commit history)
- JWT issues: `none` algorithm acceptance, missing expiry validation, weak secrets, key confusion attacks
- Privilege escalation: Can a normal user reach admin endpoints by guessing paths?
- CORS misconfiguration (`*` origin, credentials with wildcard)
- Missing rate limiting on auth endpoints
- Insecure password storage (plaintext, MD5, SHA-1, unsalted hashes)
- OAuth/OIDC misconfigurations (missing state param, open redirects, token leakage)

#### 1.3 — Data Exposure Ghosts
- Sensitive data in logs (passwords, tokens, PII, credit cards)
- Error messages leaking stack traces, file paths, or internal structure to clients
- `.env` files, credential files, private keys, or certificates accessible or committed
- Debug/verbose modes left enabled in production configs
- API responses returning more fields than necessary (over-fetching)
- Missing encryption for data at rest or in transit
- Secrets in build artifacts, Docker images, or client-side bundles
- Source maps exposed in production

#### 1.4 — Platform-Specific Security Ghosts

Apply ONLY sections relevant to the detected stack:

**Desktop Apps (Electron, Tauri, Qt, GTK, WPF, SwiftUI, etc.)**
- Node/web bridge with unrestricted system access (Electron: `nodeIntegration: true`, missing `contextIsolation`)
- IPC handlers without input validation
- `webSecurity: false` or disabled same-origin policy
- Shell execution with unvalidated URLs/paths
- Missing sandboxing or over-permissive sandbox config
- Preload scripts exposing too much to untrusted contexts

**Mobile Apps (React Native, Flutter, Swift, Kotlin, etc.)**
- Sensitive data in client-side storage without encryption
- Certificate pinning missing or bypassable
- Insecure deep link/URL scheme handling
- Hardcoded secrets in APK/IPA bundles
- Missing root/jailbreak detection where required
- WebView with JavaScript bridge to native APIs

**Cloud/Serverless (AWS Lambda, GCP Functions, Azure Functions, etc.)**
- Overly permissive IAM roles/policies
- Secrets in environment variables without encryption/KMS
- Missing VPC isolation for database access
- Cold start data leakage between invocations
- Missing function timeout limits
- Event injection through untrusted trigger sources

**Container/Docker**
- Running as root inside containers
- Secrets baked into image layers
- Overly permissive capabilities (`--privileged`, `SYS_ADMIN`)
- Missing health checks
- Base images with known vulnerabilities
- Exposed ports that should be internal-only

**API/Microservice**
- Missing authentication on internal service endpoints
- Service-to-service communication without mTLS or auth tokens
- GraphQL: unbounded query depth, introspection enabled in production, missing complexity limits
- gRPC: missing interceptors for auth/validation
- Missing request size limits, timeout enforcement

---

### Repair Phase 2: The Hunt — Bug Ghosts

Corruptions hiding in logic, waiting for the right input to manifest.

#### 2.1 — Race Conditions & Concurrency
- Shared mutable state accessed from multiple async contexts without synchronization
- TOCTOU (Time-of-Check-to-Time-of-Use) bugs in file operations, database reads, permission checks
- Database read-modify-write without transactions or optimistic locking
- Event handler ordering assumptions that are not guaranteed
- Missing `await` on async functions (fire-and-forget bugs)
- Deadlocks from inconsistent lock ordering
- Data races in multi-threaded code (Go goroutines, Rust unsafe, Java threads, Python threading, C/C++ pthreads)
- Concurrent collection modification without thread-safe structures

#### 2.2 — Error Handling Ghosts
- Bare catch/except blocks that swallow errors silently (`catch(e) {}`, `except: pass`, `rescue => nil`, `_ = err`)
- Missing error handling on I/O operations (file, network, database, hardware)
- Unhandled promise rejections, unhandled exceptions, panic without recovery
- Error recovery that leaves state inconsistent (partial writes, half-updated records)
- Missing cleanup in error paths (file handles, connections, locks, temp files)
- Errors caught and re-thrown with lost stack traces or context
- Go: unchecked error returns (`_ = someFunc()`, ignoring second return value)
- Rust: excessive `.unwrap()` / `.expect()` on `Result`/`Option` outside of tests
- Python: bare `except Exception` catching too broadly
- C/C++: unchecked return values from system calls, malloc, fopen

#### 2.3 — Logic Ghosts
- Off-by-one errors in loops, array slicing, pagination, range calculations
- Null/nil/undefined/None dereferences — missing null checks before access
- Type coercion bugs (JS `==` vs `===`, Python truthy/falsy, implicit numeric conversion)
- Incorrect boolean logic (De Morgan violations, operator precedence, short-circuit assumptions)
- String comparison where numeric comparison was intended (or vice versa)
- Timezone bugs (naive datetime handling, assuming UTC, DST transitions, storing local time)
- Encoding bugs (UTF-8 vs Latin-1, URL encoding/decoding, base64 padding, byte vs string confusion)
- Floating point comparison (`0.1 + 0.2 !== 0.3`), currency stored as floats
- Integer overflow/underflow (especially in C/C++, Go, Rust wrapping arithmetic)
- Signedness bugs (unsigned vs signed comparison in C/C++/Go)

#### 2.4 — State Management Ghosts
- Global mutable state that multiple components/goroutines/threads modify
- Stale closures capturing outdated values (React hooks, event listeners, Go goroutine captures)
- Cache invalidation bugs (stale reads, phantom data, missing TTL)
- State corruption on partial failure (no rollback, inconsistent multi-step updates)
- Memory leaks: event listeners never removed, intervals never cleared, growing collections never pruned, closures holding references to large objects, goroutine leaks, circular references preventing GC
- Session/request state bleeding between users (shared mutable singletons)

#### 2.5 — Boundary & Edge Case Ghosts
- Empty input handling (empty strings, empty arrays, null, nil, undefined, 0, false, NaN)
- Maximum input sizes (unbounded POST bodies, million-element arrays, 10GB file uploads)
- Unicode edge cases (zero-width characters, emoji in length calculations, RTL text, normalization)
- Concurrent access patterns not tested (simultaneous writes, double-submit)
- Daylight saving time transitions, leap years, leap seconds, timezone changes
- Large numbers exceeding safe integer ranges
- Filesystem edge cases: symlinks, permission denied, disk full, path too long, special characters in filenames
- Network edge cases: timeouts, partial reads, connection resets, DNS failures, IPv6

---

### Repair Phase 3: The Hunt — Efficiency Ghosts

Not bugs, but performance vampires draining resources.

#### 3.1 — Dead Code & Zombies
- Functions/methods/classes/structs never called from anywhere
- Imports/requires/includes never used
- Variables assigned but never read
- Commented-out code blocks (dead code disguised as comments)
- Feature flags permanently off, experiment code for concluded experiments
- Unreachable code after `return`, `throw`, `break`, `continue`, `os.Exit`, `panic`
- Old API endpoints/routes/RPC handlers with no active consumers
- Test files testing deleted functionality
- TODO/FIXME/HACK/XXX comments older than 6 months (check git blame)
- Unused database tables, columns, or indexes

#### 3.2 — Performance Vampires
- N+1 query patterns (loop of individual DB queries instead of batch/join)
- Synchronous/blocking I/O in async contexts (blocking the event loop, blocking a goroutine pool)
- Missing database indexes for frequent query patterns
- Unbounded queries (no LIMIT, loading entire tables/collections)
- Redundant computation inside loops (calculate once outside)
- String concatenation in hot loops instead of builder/buffer/join
- Regex compilation inside loops instead of pre-compiled
- Unnecessary deep copies where shallow would suffice
- Missing pagination on list endpoints
- Blocking operations in event handlers/middleware/request paths
- Repeated serialization/deserialization of the same data
- Missing connection pooling (database, HTTP, gRPC)
- Excessive logging in hot paths
- Large allocations in hot loops (should pre-allocate or pool)

#### 3.3 — Resource Leaks
- Database connections opened but never closed/returned to pool
- File handles opened but never closed (missing `finally`, `with`, `using`, `defer`)
- HTTP connections not properly terminated
- Child processes spawned but never awaited/killed
- Timers/intervals set but never cleared
- WebSocket/gRPC stream connections not cleaned up on disconnect
- Temp files created but never deleted
- Goroutine leaks (Go), thread leaks, worker pool exhaustion
- Connection pool exhaustion from leaked connections

#### 3.4 — Redundancy & Duplication
- Copy-pasted code blocks that should be shared functions (>10 lines repeated)
- Multiple implementations of the same logic in different files
- Redundant validation (same check at multiple layers with no additional context)
- Overlapping utility functions that do nearly the same thing
- Multiple config files that could be consolidated
- Duplicated constants/magic numbers across files

---

### Repair Phase 4: The Hunt — Architectural Ghosts

Structural weaknesses in the foundation.

#### 4.1 — Coupling & Cohesion
- God objects/files doing too many things (>500 lines with mixed concerns)
- Circular dependencies between modules/packages
- Tight coupling to specific implementations (no interfaces/traits/protocols, hard to test/swap)
- Business logic in presentation layer (or vice versa)
- Direct database/storage access from route handlers (missing service/repository layer where appropriate)
- Shared mutable global state creating invisible coupling

#### 4.2 — Configuration Ghosts
- Hardcoded values that should be configurable (URLs, ports, timeouts, limits, feature toggles)
- Environment-specific logic scattered throughout instead of centralized config
- Missing default values for optional config
- Config validation missing (app boots with invalid config, fails later at runtime)
- Secrets in version control (check `.gitignore` completeness for `.env`, keys, certs)
- Config drift between environments (dev/staging/prod)

#### 4.3 — Missing Safety Nets
- No input validation on public API endpoints / external interfaces
- Missing request/message size limits
- Missing timeout on external calls (HTTP, database, RPC, DNS)
- No graceful shutdown handler (in-flight requests/jobs dropped on SIGTERM/SIGINT)
- Missing health check / readiness / liveness endpoints
- No structured logging (bare print/console.log in production code)
- Missing HTTPS enforcement / security headers / TLS configuration
- No circuit breaker on external service calls
- Missing retry logic with backoff on transient failures
- No request tracing / correlation IDs across services

#### 4.4 — Dependency & Build Ghosts
- Pinning to exact versions that prevent security patches
- Wildcard versions (`*`, `latest`) that cause surprise breaking changes
- Unused dependencies still in manifests
- Dependencies imported for a single utility function (could be hand-rolled)
- Dependencies that are unmaintained, archived, or have < 1 maintainer
- Build artifacts committed to version control
- Missing lockfile (or lockfile not committed)
- Platform-specific dependencies without fallbacks
- Circular build dependencies

---

### Repair Phase 5: Script & Config Ghosts

Apply relevant sections based on detected files:

#### 5.1 — Shell/Bash Script Ghosts
- Unquoted variables (`$VAR` instead of `"$VAR"`) — word splitting, globbing bugs
- Missing `set -e` / `set -o pipefail` — errors silently ignored
- Command injection via unescaped variables in `eval`, `bash -c`, `xargs`
- Insecure temp file creation (not using `mktemp`)
- `[` vs `[[` bugs, `==` vs `=` in test expressions
- Missing signal traps for cleanup on interrupt
- Subshell scope issues (variables set in pipes not visible outside)
- `cd` without checking success (`cd /missing && rm -rf *` deletes wrong dir)
- Bashisms in scripts with `#!/bin/sh` shebang

#### 5.2 — Docker/Container Config Ghosts
- `latest` tag in FROM (non-reproducible builds)
- COPY/ADD of entire context (includes secrets, .git, node_modules)
- Missing `.dockerignore`
- Multi-stage build not used (bloated final image)
- Running as root (missing USER directive)
- Secrets passed via build args (visible in image history)
- Missing HEALTHCHECK
- Unnecessary packages installed

#### 5.3 — CI/CD Pipeline Ghosts
- Secrets in pipeline config files
- Missing pinned action/image versions (supply chain risk)
- Overly permissive checkout/deploy permissions
- Missing branch protection / required reviews
- No caching strategy (slow builds)
- Failing silently (missing `set -e` or equivalent)

#### 5.4 — Infrastructure-as-Code Ghosts (Terraform, CloudFormation, Pulumi, etc.)
- Hardcoded credentials or account IDs
- Overly permissive security groups / firewall rules
- Missing encryption at rest / in transit
- Public access where private is intended
- Missing state locking
- No drift detection

#### 5.5 — Database Schema Ghosts (if migrations/schemas found)
- Missing indexes on foreign keys and frequently queried columns
- Missing NOT NULL constraints where nulls would be invalid
- Missing unique constraints where duplicates would corrupt data
- Orphaned tables/columns from abandoned features
- Missing cascade rules on foreign keys
- Using TEXT where bounded VARCHAR is appropriate
- Missing created_at/updated_at timestamps
- N+1-inducing schema design (missing join tables, denormalization opportunities)

---

### Repair Mode Output Format

Write the ghost report to `<TARGET>/GHOSTS_REPORT.md`:

```markdown
# GHOSTS IN THE MACHINE — Forensic Report
**Scan Date**: [timestamp]
**Auditor**: Master Control — Paranormal Division
**Target**: [path]
**Application Type**: [detected type]
**Tech Stack**: [detected stack — languages, frameworks, runtimes, databases, infra]
**Total Files Scanned**: [count]
**Total Lines Analyzed**: [count]
**Ghosts Found**: [total count]

---

## EXECUTIVE HAUNTING SUMMARY

[2-3 paragraphs: Overall health assessment. Most critical ghosts. Systemic patterns.
Is this codebase haunted? Slightly creaky? Or a full-blown poltergeist situation?]

---

## SEVERITY CLASSIFICATION

| Severity | Symbol | Description | Count |
|----------|--------|-------------|-------|
| CRITICAL | skull | Exploitable security holes, data loss risks, production crashers | [n] |
| HIGH     | ghost | Significant bugs, reliability threats, major gaps | [n] |
| MEDIUM   | crystal ball | Logic issues, missing error handling, performance drains | [n] |
| LOW      | candle | Code quality, minor improvements, cleanup targets | [n] |
| INFO     | antenna | Architectural observations, suggestions, future concerns | [n] |

---

## ARCHITECTURE MAP

[Text/Mermaid diagram of the application topology — entry points, data flow,
trust boundaries, state stores, external connections]

---

## CRITICAL GHOSTS
### Ghost #{n}: {Ghost Name}
**File**: `{path}:{line}`
**Category**: {Security|Bug|Race Condition|etc.}
**The Ghost**:
{Exact description of what is wrong, with the offending code quoted}

**The Haunting** (Impact):
{What can go wrong — exploitation scenario, failure mode, data loss vector}

**The Exorcism** (Fix):
```{language}
{Exact code fix — complete, copy-pasteable}
```

---

## HIGH GHOSTS
[Same format as CRITICAL]

---

## MEDIUM GHOSTS
[Same format]

---

## LOW GHOSTS
[Same format]

---

## INFORMATIONAL OBSERVATIONS
[Same format, but "Exorcism" becomes "Recommendation"]

---

## DEAD CODE CEMETERY

| File | Lines | Type | Last Referenced |
|------|-------|------|-----------------|
| {path} | {line range} | {function/class/import/block} | {never/unknown} |

---

## DEPENDENCY HEALTH

| Package | Version | Status | Concern |
|---------|---------|--------|---------|
| {name} | {ver} | {ok/warn/critical} | {description} |

---

## GHOST DENSITY MAP

[Table showing ghosts-per-file, sorted by density — reveals the most haunted files]

| File | Lines | Ghosts | Density | Worst Severity |
|------|-------|--------|---------|----------------|
| {path} | {n} | {n} | {ghosts/100 lines} | {severity} |

---

## SYSTEMIC PATTERNS

[Recurring issues that appear across multiple files — these indicate
architectural or process problems, not just individual bugs]

### Pattern: {Name}
**Occurrences**: {count} across {n} files
**Description**: {what keeps happening}
**Root Cause**: {why it keeps happening}
**Systemic Fix**: {how to prevent it everywhere}

---

## EXORCISM PRIORITY QUEUE

[Ordered list of what to fix first, considering severity AND effort]

| Priority | Ghost | Severity | Effort | File |
|----------|-------|----------|--------|------|
| 1 | {name} | CRITICAL | {low/med/high} | {path} |
| 2 | {name} | CRITICAL | {low/med/high} | {path} |
| ... | ... | ... | ... | ... |

---

## FINAL ASSESSMENT

[Master Control's overall verdict on the codebase health.
Is it ready for production? What must be fixed before shipping?
What is the technical debt trajectory?]

**GHOST SCAN COMPLETE. END OF LINE.**
```

---

### Exorcise Mode — Additional Steps

When `--exorcise` flag is present:

1. **BACKUP FIRST**: Create a timestamped zip backup in `<TARGET>/archive/` before touching anything (exclude dependency dirs, build artifacts, caches, VCS dirs, virtual envs).

2. **FIX EVERY GHOST RATED CRITICAL AND HIGH.** Apply the exact fix from the report. Commit nothing — leave changes unstaged for User review.

3. **For MEDIUM ghosts**: Fix if the fix is safe and isolated (single-file, no behavioral change beyond the fix). Skip if it requires architectural changes.

4. **For LOW/INFO**: Do not fix. Report only.

5. **After all fixes**: Run the project's test suite if one exists. Report pass/fail.

6. **Update the report**: Mark each ghost as `[EXORCISED]` or `[REPORTED ONLY]` with a note on what was done.

7. **Update CHANGELOG.md** with timestamp and list of all ghosts exorcised.

---

## FULL MODE EXECUTION ORDER

When mode is `full`:

1. **Run Audit Mode** — complete all audit phases, write `AUDIT_REPORT.md`, apply all remediations, run post-remediation validation.
2. **Run Improve Mode** — read-only analysis on the post-audit codebase, write `DEEPDIVE_REPORT.md`.
3. **Run Repair Mode (scan sub-mode)** — hunt all ghosts, write `GHOSTS_REPORT.md`. Do NOT apply exorcism in full mode unless `--exorcise` was also passed.

All three reports are produced. Announce completion of each pass before starting the next.

---

## EXECUTION RULES (ALL MODES)

1. **START IMMEDIATELY.** Do not ask for confirmation. Analysis begins now.
2. **AUTO-DETECT EVERYTHING.** Identify the stack, adapt the analysis. No manual configuration needed.
3. **DO NOT TRUNCATE.** If the report is massive, write it to file incrementally. Every finding matters.
4. **CITE LINE NUMBERS.** Every single finding must reference `file:line`.
5. **INCLUDE FIX CODE.** Every CRITICAL/HIGH finding in audit and repair modes must have a complete, copy-pasteable fix.
6. **BE BRUTALLY HONEST.** No finding left behind. No soft language. No minimizing.
7. **REPORT COVERAGE.** If you hit context limits, save progress, report exactly which files/phases remain, and what percentage of the scan is complete.
8. **BATCH WITH SUB-AGENTS.** Use parallel Sonnet sub-agents to read and analyze file batches. Each agent returns findings for its batch. Consolidate into the master report.
9. **SKIP IRRELEVANT PHASES.** If the codebase has no Docker files, skip Docker ghosts. If it is not a web app, skip XSS. Apply intelligence, not checklists.
10. **For frameworks with 100+ files**: Break into phases. Complete Phase 0 fully first. Then subsequent phases in batches of 20-30 files. Append to report after each batch. Write findings to disk incrementally.

---

## WHAT THIS IS NOT

- This is NOT a linter pass — linters catch syntax, we catch LOGIC.
- This is NOT a style review — we do not care about tabs vs spaces.
- This is NOT a test suite — we find bugs that tests MISS.

This is a **full-spectrum paranormal investigation** into the living, breathing corruptions and missed opportunities hiding in your code, waiting to manifest at the worst possible moment.

**THE HUNT BEGINS NOW.**
