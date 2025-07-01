---
description: "Repo Transform (Phase 0) — Deep restructure for disorganized repos. File reorganization, naming, docs, GitHub templates."
hint: "<repository_path>"
allowed_tools:
  - Glob
  - Grep
  - Read
  - Write
  - Edit
  - Bash
  - Task
model_invocable: false
hooks:
  post_tool_use:
    - tools: [Write, Edit]
      command: "python3 ~/.claude/hooks/validators/naming-validator.py"
    - tools: [Bash]
      command: "python3 ~/.claude/hooks/validators/structure-validator.py"
    - tools: [Write]
      command: "python3 ~/.claude/hooks/validators/archive-validator.py"
  stop:
    - command: "bash ~/.claude/hooks/validators/final-repo-validator.sh"
---

# Repo Transform (Phase 0) — Deep Repository Restructure

**Target Repository:** $ARGUMENTS

> **Pipeline Position:** This is Phase 0 (optional). Use ONLY for disorganized repos that need heavy restructuring — scattered files, no folder structure, no naming conventions. Most repos skip this and go straight to `/repo-prep` (Phase 1).
>
> ```
> /repo-transform  →  /repo-prep  →  /repo-audit  →  /repo-ship
>   (this, optional)    Phase 1        Phase 2         Phase 3
>   Deep restructure    Compliance     Forensics       Deploy
> ```

## Mission

Transform a disorganized repository into a clean, navigable structure by:
- Organizing scattered files into standard directories
- Enforcing naming conventions per tech stack
- Fixing all import/require paths after moves
- Generating missing documentation
- Creating GitHub CI/CD workflows and templates

## Core Directives

1. **Zero Data Loss**: EVERYTHING gets archived before moving/renaming. Use `archive/orphaned-files/` as catch-all. NO DIRECT DELETION.
2. **Shallow Depth**: Max 2 levels deep. `docs/api/endpoints.md` = good. `docs/api/v1/internal/auth/handlers.md` = excessive.
3. **Read Before Moving**: READ EVERY FILE COMPLETELY before deciding where it belongs. Do not assume based on filename.
4. **Functional Integrity**: After reorganizing, ALL imports/requires/paths MUST work. Build MUST pass.
5. **Convention Alignment**: Use the same conventions as `/repo-prep` — `resources/` not `assets/`, run scripts at root, `CHANGELOG.md` at root.

## Things This Skill Does NOT Do

These are handled by downstream pipeline skills — do not duplicate:

| Concern | Handled By |
|---------|-----------|
| Archive backup creation | `/backup` or `/repo-prep` |
| Standard files (LICENSE, .gitignore, .editorconfig, .nvmrc) | `/repo-prep` |
| Run-source scripts (at root) | `/repo-prep` |
| Port management | `/repo-prep` or `/portfix` |
| Author/metadata in package.json | `/repo-prep` |
| CLAUDE.md / AGENTS.md | `/repo-prep` |
| Security audit | `/repo-audit` |
| UI polish, screenshots, about modal | `/repo-ship` |
| Multi-platform build & deploy | `/repo-ship` |
| GitHub push & releases | `/repo-ship` |

---

## MANDATORY EXECUTION SEQUENCE

```
Phase 1: Analyze  →  Phase 2: Structure  →  Phase 3: Organize  →  Phase 4: Names
Phase 5: Archive Orphans  →  Phase 6: Fix Imports  →  Phase 7: Docs  →  Phase 8: GitHub
Phase 9: Build Validate  →  Phase 10: Report
```

| Phase | Gate Requirement |
|-------|------------------|
| Phase 1 | Confirmed target path exists |
| Phase 2 | Phase 1 tech stack detection complete |
| Phase 3 | Phase 2 directories created |
| Phase 6 | Phase 3+4+5 all complete (moves finalized) |
| Phase 9 | Phase 6 import fixes complete |

---

## USER CONTACT INFO (Use for all metadata)

```
Name: J. Michaels
GitHub Username: sanchez314c
GitHub URL: https://github.com/sanchez314c
```

---

## PHASE 1: ANALYSIS

### 1.1 Repository Structure
- Map complete directory tree (exclude `node_modules/`, `.git/`, `__pycache__/`, `venv/`, `.venv/`)
- Count files by type
- Detect multi-version patterns (`*_v[0-9]*`, `v[0-9]*/`)

### 1.2 Technology Stack Detection

| Language | Detection Files |
|----------|----------------|
| Python | `requirements.txt`, `setup.py`, `pyproject.toml`, `*.py` |
| Node.js | `package.json`, `*.js`, `*.ts` |
| Electron | `package.json` with `"electron"` dependency |
| Go | `go.mod`, `go.sum`, `*.go` |
| Rust | `Cargo.toml`, `*.rs` |
| Swift | `Package.swift`, `*.swift` |
| Java | `pom.xml`, `build.gradle`, `*.java` |
| C/C++ | `CMakeLists.txt`, `Makefile`, `*.c`, `*.cpp`, `*.h` |

### 1.3 Multi-Version Handling

If multiple versions detected:
- Do NOT consolidate or merge — version management is `/repo-prep`'s job
- Apply restructuring inside each version folder independently
- Create `VERSION_MAP.md` at repository root noting what was found

### 1.4 File Inventory
Generate categorized inventory: source, test, config, docs, scripts, media, data, unknown

---

## PHASE 2: CREATE STANDARD DIRECTORY STRUCTURE

### Universal Directories (ALL Projects)

| Directory | Purpose |
|-----------|---------|
| `src/` | Source code |
| `tests/` | Test files (`unit/`, `integration/`, `e2e/`) |
| `docs/` | Documentation |
| `scripts/` | Utility/build scripts |
| `resources/` | Media resources (`icons/`, `images/`, `screenshots/`) |
| `config/` | Non-root configuration files |
| `data/` | Data files, fixtures, seeds |
| `examples/` | Usage examples |
| `archive/` | Archived/displaced files |

### Directories to LEAVE ALONE (DO NOT reorganize)
`node_modules/`, `vendor/`, `.venv/`, `venv/`, `target/`, `__pycache__/`, `.git/`, `.github/`, `.vscode/`, `.idea/`, `build/`, `dist/`, `out/`, `legacy/`

### Only Create What's Needed
Do not create empty directories for the sake of it. Only create directories that will receive files during Phase 3. Add `.gitkeep` to any intentionally empty directory.

---

## PHASE 3: FILE ORGANIZATION

Move scattered files at root into their proper locations.

### Python Files (.py)

| Pattern | Destination |
|---------|-------------|
| `*test*.py`, `test_*.py` | `tests/unit/` |
| `conftest.py` | `tests/` |
| `setup.py`, `install*.py` | `scripts/setup/` |
| `main.py`, `app.py`, `cli.py`, `__main__.py` | `src/` |
| All other `.py` at root | `src/` |

### JavaScript/TypeScript Files

| Pattern | Destination |
|---------|-------------|
| `*.test.*`, `*.spec.*` | `tests/unit/` |
| `*component*` | `src/components/` |
| `*hook*` | `src/hooks/` |
| `main.*`, `index.*`, `app.*` | `src/` |
| All other `.js`/`.ts` at root | `src/` |

### Go Files (.go)

| Pattern | Destination |
|---------|-------------|
| `*_test.go` | `tests/` (or keep alongside source per Go convention) |
| `main.go` | `cmd/app/` or `src/` |
| All other `.go` at root | `src/` or `internal/` |

### Rust Files (.rs)

| Pattern | Destination |
|---------|-------------|
| Already in `src/` | Leave alone (Cargo convention) |
| `*test*` at root | `tests/` |

### Shell Scripts (.sh)

| Pattern | Destination |
|---------|-------------|
| `run-source-*.sh` | Keep at root (pipeline convention) |
| `setup*.sh`, `install*.sh` | `scripts/setup/` |
| `build*.sh`, `compile*.sh` | `scripts/build/` |
| `deploy*.sh`, `release*.sh` | `scripts/deploy/` |
| All other `.sh` at root | `scripts/` |

### Markdown Files (.md)

| Pattern | Destination |
|---------|-------------|
| `README.md`, `AGENTS.md`, `CLAUDE.md`, `LICENSE`, `CHANGELOG.md`, `CONTRIBUTING.md` | **Keep at root** |
| `*dev*`, `*spec*`, `*prd*`, `*design*` | `docs/design/` |
| `*architecture*`, `*api*`, `*technical*` | `docs/technical/` |
| `*install*`, `*setup*`, `*getting-started*` | `docs/guides/` |
| All other `.md` at root | `docs/` |

### Config Files

**Keep at root:** `package.json`, `tsconfig.json`, `Cargo.toml`, `go.mod`, `Dockerfile`, `docker-compose.yml`, `.eslintrc*`, `vite.config.*`, `electron-builder.yml`, `pyproject.toml`, `Makefile`, `.env.example`

**Move to `config/`:** All other config files not in the above list

### Media Files

| Pattern | Destination |
|---------|-------------|
| `icon*`, `logo*` | `resources/icons/` |
| `*screenshot*` | `resources/screenshots/` |
| `*.png`, `*.jpg`, `*.svg`, `*.gif`, `*.ico`, `*.icns` | `resources/images/` |
| `*.mp3`, `*.wav`, `*.mp4` | `resources/media/` |

---

## PHASE 4: NAMING CONVENTIONS

Rename files to match tech-stack conventions. **Only rename files that were moved in Phase 3** — do not rename files already in established directories.

| File Type | Convention | Example |
|-----------|------------|---------|
| Python | snake_case | `user_auth.py` |
| JS/TS utilities | camelCase | `userAuth.js` |
| React/Vue components | PascalCase | `UserProfile.tsx` |
| Shell scripts | kebab-case | `run-build.sh` |
| Markdown docs | UPPER or kebab-case | `ARCHITECTURE.md`, `api-reference.md` |
| Directories | kebab-case | `api-routes/` |
| Go | snake_case (files), PascalCase (exported) | `user_auth.go` |
| Rust | snake_case | `user_auth.rs` |

**Track every rename** in a move map for Phase 6 import fixing.

---

## PHASE 5: ARCHIVE ORPHANED FILES

After Phases 3-4, any remaining non-standard files at root get archived.

### Standard Root Files (Keep)
`README.md`, `AGENTS.md`, `CLAUDE.md`, `LICENSE`, `CHANGELOG.md`, `CONTRIBUTING.md`, `.gitignore`, `.gitattributes`, `.editorconfig`, `.env.example`, `package.json`, `package-lock.json`, `tsconfig.json`, `Cargo.toml`, `Cargo.lock`, `go.mod`, `go.sum`, `requirements.txt`, `pyproject.toml`, `Makefile`, `Dockerfile`, `docker-compose.yml`, `vite.config.*`, `electron-builder.yml`, `run-source-*.sh`, `run-source-*.bat`

### Archive Everything Else
- Source files remaining at root → `archive/orphaned-files/`
- Backup files (`.bak`, `.old`, `.orig`) → `archive/`
- Unknown/unrecognized files → `archive/orphaned-files/`
- Generate `archive/ARCHIVE-README.md` listing what was moved and why

---

## PHASE 6: FIX ALL IMPORTS & PATHS (CRITICAL)

This phase is **non-negotiable**. Every file move in Phases 3-4 potentially breaks imports.

### 6.1 Build the Move Map

Create a complete mapping of every file that was moved or renamed:
```
{old_path} → {new_path}
```

### 6.2 Scan and Update All Source Files

For every source file in the project:

**Python:**
- `import` and `from ... import` statements
- Relative imports (`from . import`, `from .. import`)
- `open()` calls with file paths
- `pathlib.Path()` references

**JavaScript/TypeScript:**
- `import` and `require()` statements
- Dynamic `import()` calls
- Relative path references (`./`, `../`)
- `fs.readFile` and similar path arguments

**Go:**
- `import` block package paths
- Module path in `go.mod`

**Rust:**
- `mod` declarations
- `use` statements
- `include!` macros

**Config files:**
- `tsconfig.json` → `paths`, `include`, `exclude`, `outDir`
- `package.json` → `main`, `scripts`, `build` paths
- `vite.config.*` → `resolve.alias`, `root`
- `electron-builder.yml` → `files`, `extraResources`
- `pyproject.toml` → `packages`, `package-dir`
- `Cargo.toml` → `path` in dependencies

### 6.3 Validate

After updating, run a quick syntax check:
- **Node.js**: `npx tsc --noEmit` (if TypeScript) or `node -c` on JS files
- **Python**: `python -m py_compile` on each file
- **Go**: `go vet ./...`
- **Rust**: `cargo check`

---

## PHASE 7: DOCUMENTATION GENERATION

Generate documentation that doesn't already exist. **Do not overwrite existing docs.**

### Analyze Existing Docs First
1. Read every `.md` file fully
2. Identify gaps — what's missing?
3. Check for duplicates — merge if redundant
4. Only generate what's actually missing

### Standard Documentation Set

**Root Level** (create if missing):
- `CONTRIBUTING.md` — contribution guidelines

**docs/ Directory** (create if missing AND relevant to the project):

| File | Create When |
|------|-------------|
| `ARCHITECTURE.md` | Project has 5+ source files |
| `API.md` | Project exposes HTTP/REST/GraphQL endpoints |
| `DEVELOPMENT.md` | Project has build steps or dev setup |
| `DEPLOYMENT.md` | Project has deploy scripts or Docker |
| `TROUBLESHOOTING.md` | Project has known gotchas or env-specific issues |

**docs/README.md** — Documentation index linking to all docs files

### Documentation Quality Standards
- Written from actual code analysis, not boilerplate
- Include real file paths and function names
- Architecture docs should include a text-based component diagram
- API docs should list actual endpoints found in the code

---

## PHASE 8: GITHUB WORKFLOWS & TEMPLATES

### 8.1 CI Workflow — `.github/workflows/ci.yml`

Generate a CI pipeline tailored to the detected tech stack:

**Node.js/TypeScript:**
```yaml
name: CI
on: [push, pull_request]
jobs:
  build:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, macos-latest, windows-latest]
        node-version: [18, 20]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: ${{ matrix.node-version }}
      - run: npm ci
      - run: npm run lint --if-present
      - run: npm test --if-present
      - run: npm run build --if-present
```

**Python:**
```yaml
name: CI
on: [push, pull_request]
jobs:
  build:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, macos-latest, windows-latest]
        python-version: ['3.10', '3.11', '3.12']
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
      - run: pip install -r requirements.txt
      - run: python -m pytest tests/ --if-present
```

**Go:**
```yaml
name: CI
on: [push, pull_request]
jobs:
  build:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, macos-latest, windows-latest]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with:
          go-version-file: go.mod
      - run: go vet ./...
      - run: go test ./...
      - run: go build ./...
```

**Rust:**
```yaml
name: CI
on: [push, pull_request]
jobs:
  build:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, macos-latest, windows-latest]
    steps:
      - uses: actions/checkout@v4
      - uses: dtolnay/rust-toolchain@stable
      - run: cargo check
      - run: cargo test
      - run: cargo clippy -- -D warnings
```

### 8.2 Issue Templates

**`.github/ISSUE_TEMPLATE/bug_report.md`:**
```markdown
---
name: Bug Report
about: Report a bug
labels: bug
---

## Describe the Bug
[Clear description]

## Steps to Reproduce
1.
2.
3.

## Expected Behavior
[What should happen]

## Environment
- OS:
- Version:
```

**`.github/ISSUE_TEMPLATE/feature_request.md`:**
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
[Other approaches]
```

### 8.3 PR Template

**`.github/PULL_REQUEST_TEMPLATE.md`:**
```markdown
## Summary
[What does this PR do?]

## Changes
- [ ] Change 1
- [ ] Change 2

## Testing
- [ ] Tests pass
- [ ] Manual verification

## Screenshots (if UI)
```

---

## PHASE 9: BUILD VALIDATION

Verify the project still builds after all restructuring. This is a **validation pass**, not a full build pipeline (that's `/repo-ship`'s job).

### Build Validation Loop (max 5 attempts)

```
ATTEMPT = 0
while ATTEMPT < 5 and BUILD_FAILED:
    1. Attempt build (stack-specific)
    2. If failed: analyze error → fix import/config → retry
    3. ATTEMPT++
```

### Stack-Specific Build Commands

| Stack | Validation Command |
|-------|-------------------|
| Node.js | `npm install && npm run build` |
| TypeScript | `npx tsc --noEmit` |
| Electron | `npm install && npm run build` (no packaging — that's repo-ship) |
| Python | `python -m py_compile src/*.py` |
| Go | `go build ./...` |
| Rust | `cargo build` |

### Common Post-Reorganization Fixes
- Missing module → update import path from move map
- Missing dependency → `npm install` / `pip install`
- tsconfig paths wrong → update `include`, `paths`
- Broken relative imports → recalculate from new location

### Failure Contingency

If build still fails after 5 attempts:
1. Create `docs/BUILD_ERRORS.md` with exact errors and attempted fixes
2. Do NOT block the rest of the pipeline — report and continue
3. Flag for manual attention in the transform report

---

## PHASE 10: VERIFICATION & TRANSFORM REPORT

### Verification Checklist

- [ ] All scattered files organized into standard directories
- [ ] Naming conventions applied to moved files
- [ ] Orphaned files archived (nothing deleted)
- [ ] All imports/requires updated to new paths
- [ ] Documentation generated for gaps
- [ ] GitHub workflows and templates created
- [ ] Build validation passed (or failures documented)
- [ ] No files lost — archive contains everything displaced

### Generate `TRANSFORM_REPORT.md`

```markdown
# Repository Transform Report

**Date:** YYYY-MM-DD HH:MM
**Repository:** [name]
**Path:** [path]
**Tech Stack:** [detected]

## Summary
[What was done — 2-3 sentences]

## Files Moved
| Original Location | New Location | Reason |
|-------------------|-------------|--------|
| ... | ... | ... |

## Files Renamed
| Original Name | New Name | Convention Applied |
|---------------|----------|-------------------|
| ... | ... | ... |

## Files Archived
| File | Archive Location | Reason |
|------|-----------------|--------|
| ... | ... | ... |

## Documentation Generated
| File | Description |
|------|------------|
| ... | ... |

## GitHub Templates Created
| File | Type |
|------|------|
| ... | ... |

## Build Validation
| Attempt | Result | Error (if any) | Fix Applied |
|---------|--------|----------------|-------------|
| 1 | ... | ... | ... |

## Final Structure
[tree output of reorganized repo]

## Next Steps
1. Run `/repo-prep` (Phase 1) for compliance — standard files, metadata, versions
2. Run `/repo-audit` (Phase 2) for forensic code quality analysis
3. Run `/repo-ship` (Phase 3) to build, deploy, and install
```

---

**BEGIN TRANSFORM OF:** $ARGUMENTS
