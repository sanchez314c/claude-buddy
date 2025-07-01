---
description: "Repo Docs — Standardize all documentation for a single repository"
hint: "<repository_path>"
allowed_tools:
  - Glob
  - Grep
  - Read
  - Write
  - Edit
  - Bash
  - Agent
model_invocable: false
---

# Repo Docs — Documentation Standardization

**Target Repository:** $ARGUMENTS

> **Pipeline Position:** Standalone. Can run independently or after `/repo-transform` (Phase 0).
>
> ```
> /repo-transform  →  /repo-docs  →  /repo-prep  →  /repo-audit  →  /repo-ship
>   (optional)        THIS SKILL      Phase 1        Phase 2         Phase 3
>   Restructure       Docs standard   Compliance     Forensics       Deploy
> ```

## Mission

Read ALL source code in the target repository, then ensure every standard documentation file exists with accurate, code-derived content. Rename, move, merge, and create files as needed. Zero boilerplate. Every word must reflect what the code actually does.

## Core Directives

1. **READ CODE FIRST**: You MUST read every source file before writing any documentation. No exceptions.
2. **NO BOILERPLATE**: Every doc reflects the actual project. Real file paths, real function names, real architecture.
3. **NO DELETION**: Move displaced files to `archive/` instead of deleting.
4. **MERGE, DON'T DUPLICATE**: Consolidate fragmented docs into standard locations.
5. **PRESERVE EXISTING QUALITY**: If a doc already exists and is good, leave it alone. Only update if it's wrong or incomplete.

## USER CONTACT INFO (Use for all metadata)

```
Name: J. Michaels
GitHub Username: sanchez314c
GitHub URL: https://github.com/sanchez314c
```

---

## 27 STANDARD FILES

Every repository MUST have these files. No exceptions.

### Root Level (9 files)

| File | Purpose |
|------|---------|
| `README.md` | Project overview, badges, usage, installation summary |
| `CHANGELOG.md` | Version history with dates |
| `CONTRIBUTING.md` | How to contribute, code standards, PR process |
| `LICENSE` | MIT license (no .md extension) |
| `CODE_OF_CONDUCT.md` | Contributor Covenant v2.1 |
| `SECURITY.md` | Vulnerability reporting policy |
| `CLAUDE.md` | AI assistant context for working on this project |
| `AGENTS.md` | How AI agents can interact with this codebase |
| `VERSION_MAP.md` | Active version, version history, archive locations, legacy versions |

### GitHub Templates (3 files)

| File | Purpose |
|------|---------|
| `.github/ISSUE_TEMPLATE/bug_report.md` | Structured bug report template |
| `.github/ISSUE_TEMPLATE/feature_request.md` | Feature request template |
| `.github/PULL_REQUEST_TEMPLATE.md` | PR template with checklist |

### Documentation (15 files)

| File | Purpose |
|------|---------|
| `docs/README.md` | Documentation index linking to all docs |
| `docs/ARCHITECTURE.md` | System architecture, component relationships, data flow |
| `docs/INSTALLATION.md` | Prerequisites, setup steps, verification |
| `docs/DEVELOPMENT.md` | Dev environment, build commands, testing, workflow |
| `docs/API.md` | API reference, endpoints, function signatures, IPC channels |
| `docs/BUILD_COMPILE.md` | Build system, compilation steps, platform-specific builds, packaging |
| `docs/DEPLOYMENT.md` | Deployment procedures, release process, distribution |
| `docs/FAQ.md` | Frequently asked questions with real answers from the codebase |
| `docs/TROUBLESHOOTING.md` | Common issues, error messages, solutions, debugging tips |
| `docs/TECHSTACK.md` | Full technology stack breakdown, versions, why each was chosen |
| `docs/WORKFLOW.md` | Development workflow, branching strategy, CI/CD, release cycle |
| `docs/QUICK_START.md` | Fastest path from clone to running -- minimal steps |
| `docs/LEARNINGS.md` | Lessons learned during development, gotchas, things that didn't work |
| `docs/PRD.md` | Product requirements document -- what this project is, goals, scope |
| `docs/TODO.md` | Known issues, planned features, technical debt, future work |

---

## MANDATORY EXECUTION SEQUENCE

```
Phase 1: Read & Analyze  →  Phase 2: Rename & Move  →  Phase 3: Merge
Phase 4: Create Missing  →  Phase 5: Update CHANGELOG  →  Phase 6: Report
```

---

## PHASE 1: READ & ANALYZE

### 1.1 Map the Repository
- List ALL files and directories (exclude node_modules, .git, __pycache__, venv, dist, build)
- Identify tech stack from package.json, requirements.txt, go.mod, Cargo.toml, etc.
- Count source files by type

### 1.2 Read ALL Source Code
- Read EVERY source file completely (`.ts`, `.js`, `.py`, `.go`, `.rs`, `.java`, `.cpp`, `.c`, `.h`, `.sh`, etc.)
- Understand: What does this project do? What's the architecture? What are the main components?
- Note: entry points, key classes/functions, dependencies, configuration, API endpoints

### 1.3 Read ALL Existing Documentation
- Read every `.md` file in the project
- Assess: Is it accurate? Is it in the right place? Should it be merged with another file?
- Build a gap analysis: what's missing from the 27-file standard?

### 1.4 Identify Operations Needed
Categorize every action needed:
- **RENAME**: Files with wrong case (changelog.md → CHANGELOG.md)
- **MOVE**: Files in wrong location (SECURITY.md in docs/ → root)
- **MERGE**: Fragmented docs that should be consolidated
- **CREATE**: Missing standard files
- **RELOCATE**: Pipeline reports to archive/

---

## PHASE 2: RENAME & MOVE

### 2.1 Case Corrections
Rename lowercase standard files to UPPERCASE:
```
changelog.md → CHANGELOG.md
contributing.md → CONTRIBUTING.md
security.md → SECURITY.md
code_of_conduct.md → CODE_OF_CONDUCT.md
```

### 2.2 Fix Misplaced Governance Files
These belong at ROOT, not in docs/:
- `SECURITY.md`
- `CODE_OF_CONDUCT.md`
- `CONTRIBUTING.md`
- `CHANGELOG.md`

If found in docs/, move to root. If both exist, merge content then archive the duplicate.

### 2.3 Fix Singular/Plural Naming
- `AGENT.md` → rename to `AGENTS.md`

### 2.4 Relocate Reports
Move to `archive/` folder:
- `STANDARDIZATION_REPORT.md`
- `AUDIT_REPORT.md`
- `TRANSFORM_REPORT.md`
- Any other pipeline-generated reports

### 2.5 Consolidate Duplicate Docs
If a `DOCUMENTATION_INDEX.md` exists, merge its content into `docs/README.md` and archive the original.
If a `SETUP.md` or `GETTING_STARTED.md` exists, merge into `docs/INSTALLATION.md` and archive.
If a `BUILD.md` or `BUILDING.md` exists, merge into `docs/BUILD_COMPILE.md` and archive.

### 2.6 Update References
After ANY rename or move, grep the entire project for references to the old path/name and update them.

---

## PHASE 3: CREATE MISSING FILES

For each missing standard file, create it with REAL content derived from your code analysis.

### Root Level Files

#### 3.1 README.md
If missing or empty, create with:
- Project name and one-line description (from package.json or code analysis)
- Badges (License, Node/Python version, tech stack)
- What it does (2-3 sentences from actual functionality)
- Quick install steps
- Basic usage example
- Link to docs/INSTALLATION.md for full setup
- Link to CONTRIBUTING.md
- License line

#### 3.2 CHANGELOG.md
If missing:
```markdown
# Changelog

## v1.0.0 - [DATE]

### Documentation Standardization
- Standardized all documentation to portfolio standard
- [list actual changes made]
```

#### 3.3 CONTRIBUTING.md
Create with:
- Actual dev setup steps (from package.json scripts, requirements.txt, etc.)
- Real code conventions found in the project (indentation, naming, file structure)
- PR process referencing the PR template
- Reference to CODE_OF_CONDUCT.md

#### 3.4 LICENSE
MIT License, Copyright (c) 2026 Jason Paul Michaels. No .md extension.

#### 3.5 CODE_OF_CONDUCT.md
Contributor Covenant v2.1 (standard text, project name inserted).

#### 3.6 SECURITY.md
- Actual security considerations for this specific project
- Supported versions
- How to report vulnerabilities (email/GitHub security advisory)
- Known security boundaries from actual code analysis

#### 3.7 CLAUDE.md
AI assistant context file containing:
- Project purpose (from code analysis)
- Tech stack and key dependencies
- File structure overview
- Key architectural decisions
- Build/run commands
- Common tasks and how to do them
- Things to watch out for

#### 3.8 AGENTS.md
How AI agents interact with this codebase:
- Available entry points
- Key files to read first
- Testing commands
- What NOT to modify
- Project-specific conventions

#### 3.9 VERSION_MAP.md
Version tracking file containing:
- Active version (version number, status, location, notes)
- Version history table (version, date, description)
- Archive location info (where timestamped backups live)
- Legacy versions (if any exist, or note that git history covers it)

### GitHub Templates

#### 3.10 .github/ISSUE_TEMPLATE/bug_report.md
```markdown
---
name: Bug Report
about: Report a bug
labels: bug
---

## Description
[Clear description of the bug]

## Steps to Reproduce
1.
2.
3.

## Expected Behavior
[What should happen]

## Actual Behavior
[What actually happens]

## Environment
- OS:
- Node/Python version:
- Project version:
```

#### 3.11 .github/ISSUE_TEMPLATE/feature_request.md
```markdown
---
name: Feature Request
about: Suggest a feature
labels: enhancement
---

## Problem
[What problem does this solve?]

## Proposed Solution
[How should it work?]

## Alternatives Considered
[Other approaches you've thought about]
```

#### 3.12 .github/PULL_REQUEST_TEMPLATE.md
```markdown
## Summary
Brief description of what this PR does.

## Changes
- Change 1
- Change 2

## Type
- [ ] Bug fix
- [ ] New feature
- [ ] Refactor
- [ ] Documentation

## Checklist
- [ ] Tests pass
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] No secrets committed
```

### Documentation Files

#### 3.13 docs/README.md
Documentation index linking to ALL docs files in the project. Must reference every file in docs/ and key root-level docs.

#### 3.14 docs/ARCHITECTURE.md
From actual code analysis:
- System overview diagram (text-based)
- Component descriptions with real file paths
- Data flow between components
- Key design decisions
- Dependencies and their roles

#### 3.15 docs/INSTALLATION.md
From actual project files:
- Prerequisites (real versions from engines, python_requires, etc.)
- Step-by-step installation (real commands)
- Configuration (real env vars, config files)
- Verification steps

#### 3.16 docs/DEVELOPMENT.md
From actual project files:
- Dev environment setup
- Real build commands (from package.json scripts, Makefile, etc.)
- Testing commands
- Code style and conventions
- Project structure explanation

#### 3.17 docs/API.md
From actual code analysis:
- All API endpoints, IPC channels, or public function signatures
- Request/response formats with real examples
- Authentication/authorization if applicable
- Error codes and responses

#### 3.18 docs/BUILD_COMPILE.md
From actual build configuration:
- Build system overview (electron-builder, webpack, tsc, go build, etc.)
- Platform-specific build commands
- Build output locations
- Packaging and distribution formats
- Build optimization flags

#### 3.19 docs/DEPLOYMENT.md
From actual project setup:
- Deployment targets (npm, GitHub Releases, app stores, servers)
- Release process steps
- Environment-specific configuration
- Post-deployment verification

#### 3.20 docs/FAQ.md
From actual project knowledge:
- Real questions a user/developer would have about this project
- Answers derived from code behavior, not guesses
- Links to relevant docs for deeper info

#### 3.21 docs/TROUBLESHOOTING.md
From actual code analysis:
- Common error messages and their fixes
- Platform-specific issues (macOS vs Windows vs Linux)
- Dependency conflicts and resolution
- Debugging steps with real commands

#### 3.22 docs/TECHSTACK.md
From actual dependencies:
- Every major technology used with version numbers
- Why each technology was chosen (infer from usage patterns)
- Runtime dependencies vs dev dependencies
- System-level requirements

#### 3.23 docs/WORKFLOW.md
From actual project setup:
- Development workflow (branch, code, test, PR, merge)
- CI/CD pipeline if present (.github/workflows/)
- Release cycle and versioning strategy
- Code review process

#### 3.24 docs/QUICK_START.md
Minimal path from zero to running:
- Clone command
- Install command
- Run command
- "You should see..." verification
- Maximum 10 steps, no detours

#### 3.25 docs/LEARNINGS.md
Development insights:
- Gotchas discovered during development
- Things that didn't work and why
- Platform-specific surprises
- Performance discoveries
- If no prior learnings exist, seed with observations from the code (e.g., "Context isolation requires all IPC to go through preload")

#### 3.26 docs/PRD.md
Product requirements:
- What this project is and why it exists
- Target users
- Core features and their priority
- Non-goals (what this project does NOT do)
- Success criteria

#### 3.27 docs/TODO.md
Current state of work:
- Known bugs or issues
- Planned features
- Technical debt items
- Nice-to-haves
- If no prior TODO exists, derive from code analysis (TODOs in comments, incomplete features, hardcoded values)

---

## PHASE 4: UPDATE CHANGELOG

Add a new entry to CHANGELOG.md:

```markdown
## vX.X.X - [DATE] -- Documentation Standardization

- [List every file renamed, moved, merged, or created]
- [Be specific about what was done]
```

If the changelog already has version entries, increment the patch version.

---

## PHASE 5: COMPLETION REPORT

Output a structured report:

```
DOCUMENTATION STANDARDIZATION COMPLETE

Project: [name]
Path: [path]
Tech Stack: [detected]

FILES RENAMED:
- old → new

FILES MOVED:
- old location → new location

FILES MERGED:
- source files → target file

FILES CREATED:
- file (description)

FILES RELOCATED:
- file → archive/

STANDARD FILE CHECKLIST:
[x] README.md
[x] CHANGELOG.md
[x] CONTRIBUTING.md
[x] LICENSE
[x] CODE_OF_CONDUCT.md
[x] SECURITY.md
[x] CLAUDE.md
[x] AGENTS.md
[x] VERSION_MAP.md
[x] .github/ISSUE_TEMPLATE/bug_report.md
[x] .github/ISSUE_TEMPLATE/feature_request.md
[x] .github/PULL_REQUEST_TEMPLATE.md
[x] docs/README.md
[x] docs/ARCHITECTURE.md
[x] docs/INSTALLATION.md
[x] docs/DEVELOPMENT.md
[x] docs/API.md
[x] docs/BUILD_COMPILE.md
[x] docs/DEPLOYMENT.md
[x] docs/FAQ.md
[x] docs/TROUBLESHOOTING.md
[x] docs/TECHSTACK.md
[x] docs/WORKFLOW.md
[x] docs/QUICK_START.md
[x] docs/LEARNINGS.md
[x] docs/PRD.md
[x] docs/TODO.md

27/27 standard files present.
```

---

## QUALITY GATES

Before marking complete, verify:
- [ ] ALL 27 standard files exist
- [ ] Every doc references real code, real paths, real commands
- [ ] No boilerplate or placeholder text remains
- [ ] No files were deleted (displaced files archived)
- [ ] All references to renamed/moved files have been updated
- [ ] CHANGELOG.md has been updated with this session's changes
- [ ] LICENSE has no .md extension
- [ ] Governance files are at root, not in docs/
- [ ] docs/README.md index links to ALL 15 docs/ files

---

**BEGIN DOCUMENTATION STANDARDIZATION OF:** $ARGUMENTS
