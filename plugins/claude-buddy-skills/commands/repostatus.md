# /repo-status — Repo Status Check & Fix

Quick, practical status check on a single repo. Not an audit. Not a report generator. Just: what's here, what's missing, what's broken, and fix what you can.

**Target**: $ARGUMENTS (path to repo, or current working directory)

---

## WHAT TO DO

1. **Read the repo.** `ls -la`, read package.json / setup.py / go.mod / Cargo.toml (whatever applies), read README if it exists, skim the main source files to understand what this project IS.

2. **Run the checklist below.** Check every item. Report pass/fail with one-line notes.

3. **Fix what you can right now.** Missing .gitignore? Create one. No README? Write one from what you learned reading the code. Missing CHANGELOG? Start one. No run script? Create run-source-linux.sh. Just do it.

4. **Report what needs User input.** Things you can't decide alone (project description, whether to init git, which license, etc.) — list them at the end.

5. **Update the master tracker** at `/home/user/RAID/Development/Projects/portfolio/REPO-STATUS-TRACKER.md` — append this repo's results.

---

## THE CHECKLIST

Check every item. Mark: ✅ (present/good), ❌ (missing/broken), ⚠️ (exists but needs work)

### Identity
- [ ] **Name**: Repo folder name is clear and follows convention (lowercase-kebab)
- [ ] **Description**: One-liner exists somewhere (package.json, README first paragraph, setup.py)
- [ ] **Category**: What type? (Desktop App, Web App, API, CLI Tool, Library, AI/ML, Script Collection, etc.)
- [ ] **Stack**: Primary languages/frameworks identified

### Documentation
- [ ] **README.md**: Exists, has project name, description, install/usage instructions
- [ ] **CHANGELOG.md**: Exists, has at least one entry
- [ ] **LICENSE**: Exists (MIT unless project needs something else)

### Project Hygiene
- [ ] **.gitignore**: Exists, covers node_modules/venv/__pycache__/dist/build/.env
- [ ] **.git**: Initialized
- [ ] **No secrets in repo**: No .env files with real keys, no hardcoded API keys in source
- [ ] **No junk files**: No .DS_Store, no leftover temp files, no duplicate files

### Structure
- [ ] **Entry point clear**: main.js / app.py / main.go / whatever — obvious where the code starts
- [ ] **Dependencies declared**: package.json / requirements.txt / go.mod / Cargo.toml exists
- [ ] **Run script**: run-source-linux.sh or equivalent exists for local dev

### GitHub Readiness
- [ ] **Git remote**: Set to github.com/sanchez314c/REPO-NAME
- [ ] **.github/**: workflows directory exists (even if empty for now)
- [ ] **CONTRIBUTING.md**: Exists (can be minimal)
- [ ] **SECURITY.md**: Exists (can be minimal)
- [ ] **CODE_OF_CONDUCT.md**: Exists

### Quality Signals
- [ ] **Tests exist**: At least a test/ or tests/ or __tests__/ directory
- [ ] **Icons/branding**: Has an icon file somewhere
- [ ] **Screenshots**: For visual projects, at least one screenshot in repo

### Code Health (quick glance, not a full audit)
- [ ] **No obvious dead code**: Big commented-out blocks, unused imports
- [ ] **No TODO/FIXME bombs**: Not riddled with unfinished work markers
- [ ] **Runs without errors**: Can you actually start the project?

---

## OUTPUT FORMAT

Print the checklist results directly in chat. Short and punchy. Then list:

**FIXED NOW:**
- What you created/fixed during this check

**NEEDS USER INPUT:**
- Decisions only the User can make

**NEXT SESSION:**
- Bigger items that need dedicated time

Then append to the tracker file.

---

## RULES

- **DO THE WORK.** If .gitignore is missing, don't just report it. Create it.
- **Be fast.** This should take 5-10 minutes per repo, not an hour.
- **No fluff.** No executive summaries, no severity ratings, no scoring systems. Just the checklist.
- **Fix forward.** If you find a quick win, take it.
- **Track everything.** The tracker file is the source of truth across sessions.
