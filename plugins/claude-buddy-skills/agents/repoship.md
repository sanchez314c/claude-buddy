# Repo Ship (Phase 3) — Ship-Ready Pipeline

Interactive, step-by-step pipeline that takes an Electron app from raw code to installed, production-grade software on GitHub. Each step requires explicit user approval before advancing.

> **Pipeline Position:** This is Phase 3. Run `/repo-prep` (Phase 1) and `/repo-audit` (Phase 2) first.

**Target Repository:** $ARGUMENTS

---

## PIPELINE MODE

When invoked from `/repopipeline`, these steps run **autonomously without user interaction**:
- Step 1 (Backup) — execute automatically
- Step 2.5 (Portfix) — execute automatically
- Step 2.6 (Build script consolidation) — execute automatically
- Step 4 (Title bar) — execute automatically, apply standard
- Step 5 (About modal) — execute automatically, apply standard template
- Step 8 (Security audit) — execute automatically
- Step 9 (Security fixes) — execute automatically
- Step 10 (Dependency audit) — execute automatically

**First user interaction point in pipeline mode: Step 2 (Visual Review).** Launch the app and tell User it's ready for inspection. From Step 2 onward, follow the normal interactive protocol.

---

## CRITICAL RULES

1. **INTERACTIVE** — Complete each step, report results, and WAIT for user to say "next", "pass", or give change instructions before advancing. **PIPELINE MODE OVERRIDE:** Steps listed above run without waiting.
1b. **FIX ALL ISSUES WITHOUT ASKING** — When the audit or any step finds issues, fix them immediately. Never present a list of issues and ask the user if they want them fixed. The answer is always yes. Severity labels are for prioritization ORDER, not for deciding what gets skipped. Fix CRITICAL first, then HIGH, MEDIUM, LOW, INFO -- but fix ALL of them.
2. **NEVER SKIP STEPS** — Every step must be completed in order. If a step fails, fix it before moving on.
3. **USE EXISTING SCRIPTS** — Always use `run-source-linux.sh` to launch apps. Never `npm run dev` or `npx electron` directly.
4. **USE /backup SKILL** — For Step 1, invoke the `/backup` skill rather than reimplementing.
5. **ALL APPS ARE ELECTRON** unless stated otherwise. Adapt security/build steps for the detected tech stack.
6. **ABOUT MODAL TEMPLATE** — Every app gets the same About modal pattern: app icon, name, version, description, MIT License, author (Jason Paul Michaels), email (software@jasonpaulmichaels.co), and a glowing teal GitHub badge linking to the repo. **Visual reference:** `~/.claude/commands/ui-about-example.png` — read this image and match its layout exactly.
7. **TITLE BAR STANDARD** — Every app title bar: cropped transparent app icon (height matches text ~18px) + full app name + About (i) button + round window control buttons (minimize, maximize, close).
8. **GITHUB ACCOUNT** — All repos push to `sanchez314c` as public repositories.
9. **STAGING FOLDER** — All audited repos copy to `/home/user/RAID/Development/Projects/portfolio/00-GITHUB/<CATEGORY>/REPO_NAME` where CATEGORY is the application type subfolder (see Step 11).
10. **AUDIT SOURCE FOLDER** — Source repos live in `/home/user/RAID/Development/Projects/portfolio/`

---

## STEP 1: BACKUP

**Action:** Create a timestamped zip backup of the repository to its `/archive` folder.

**Method:** Use the `/backup` skill on the target repository path.

**Report:**
- Archive filename, path, and size
- Confirm backup is complete

**Then STOP and wait for user to proceed.**

---

## STEP 2: LAUNCH & VISUAL INSPECT

**Action:** Launch the application so the user can visually inspect it.

**Method:**
1. Check if `node_modules` exists — run `npm install` if not
2. Ensure Linux sandbox fix: `sudo sysctl -w kernel.unprivileged_userns_clone=1`
3. Launch via `bash run-source-linux.sh` (background, nohup)
4. Verify window appears via `xdotool search`

**Report:**
- App is running, window ID confirmed
- Any launch errors from log

**Then STOP and tell user: "App is live for visual inspection. Report any changes needed, or say PASS to continue."**

---

## STEP 2.5: PORTFIX

**Action:** Run the `/portfix` skill to generate random high ports and create platform-specific launch scripts.

**Method:** Invoke the `/portfix` skill which will:
1. Generate 3 random high ports (50000-65000) for dev server, debug, and inspect
2. Update vite.config.ts, package.json, and main process with new dev server port
3. Verify Electron main process has platform-specific Chromium flags (transparency, GPU, sandbox)
4. Create/update `run-source-linux.sh`, `run-source-mac.sh`, `run-source-windows.bat`
5. All scripts include BUILD PHASE (`npm run build:main`) before launch
6. All scripts set `NODE_ENV=development` so Electron loads from Vite dev server (not dist/)

**Critical Fix Applied:** Run scripts must set `NODE_ENV=development` when using `npm run dev`, otherwise Electron loads compiled `dist/` files and ignores Vite HMR. Source changes become invisible without this.

**Report:** Port numbers assigned, files updated, scripts created.

**Then STOP and wait for user.**

---

## STEP 2.6: BUILD SCRIPT CONSOLIDATION

**Action:** Remove all redundant build/utility scripts from `scripts/` and ensure a single canonical `scripts/compile-build-dist.sh` exists.

**Naming Convention:** `compile-build-dist` — follows the actual execution pipeline order:
1. **Compile** — TypeScript type-check (`tsc --noEmit`)
2. **Build** — Vite/React bundle (`npm run build`)
3. **Dist** — electron-builder packaging (`npm run dist`)

**Method:**

1. **Inventory** — List all files in `scripts/` directory
2. **Identify redundant scripts** — Any of these are candidates for removal:
   - `bloat-check.sh` (should be inlined into compile-build-dist.sh)
   - `temp-cleanup.sh` (should be inlined into compile-build-dist.sh)
   - `build-release-run.sh` (redundant — replaced by compile-build-dist.sh)
   - `build-linux.sh` / `build-mac.sh` / `build-windows.sh` (redundant — compile-build-dist.sh handles `--platform` flag)
   - `clean-logs.cjs` / `cleanup.sh` / any one-off utility scripts
   - Any other build-related scripts that duplicate compile-build-dist.sh functionality
3. **Move redundant scripts to AI-Pre-Trash** (never delete directly):
   ```bash
   TIMESTAMP=$(date +"%Y%m%d_%H%M%S") && PROJECT_NAME=$(basename "$PWD") && \
   BACKUP_DIR="/home/user/RAID/AI-Pre-Trash/$PROJECT_NAME/$TIMESTAMP" && \
   mkdir -p "$BACKUP_DIR" && mv scripts/REDUNDANT_SCRIPT "$BACKUP_DIR/"
   ```
4. **If `scripts/compile-build-dist.sh` does NOT exist**, create it with:
   - Color-coded output with timestamps
   - CLI flags: `--platform` (mac/win/linux/all), `--arch`, `--quick`, `--no-clean`, `--no-temp-clean`, `--no-bloat-check`, `--help`
   - Phases: requirement check → system temp cleanup → custom build temp setup → bloat check → clean artifacts → npm install → tsc compile → vite build → electron-builder dist → post-build size report → build temp cleanup
   - `ELECTRON_BUILDER_PARALLELISM` set to use ALL CPU cores
   - Trap handler to clean build temp on exit
   - Platform detection for macOS vs Linux temp paths
   - Build results summary table with file sizes
5. **Update package.json** — Remove any npm scripts pointing to deleted files (e.g., `bloat-check`, `temp-clean`)
6. **Update README.md** — Replace any references to removed scripts with `scripts/compile-build-dist.sh`
7. **Update compile-build-dist.sh footer** — Ensure "To run the application" section references correct launch scripts (`run-source-linux.sh`, `run-source-mac.sh`, `run-source-windows.bat`)

**Goal:** After this step, `scripts/` should contain ONLY `compile-build-dist.sh`. All build, clean, and analysis functionality lives in that one script via CLI flags.

**Report:** Table of scripts removed, scripts kept, and any package.json/README updates.

**Then STOP and wait for user.**

---

## STEP 3: UI CHANGES

**Action:** Apply any visual/layout corrections the user requests.

**Method:**
1. Make requested HTML/CSS/JS changes to the source files
2. Tell user to refresh with Ctrl+Shift+I then Ctrl+R (or kill and relaunch)
3. Wait for user to verify each change

**Loop until user says PASS.**

---

## STEP 4: TITLE BAR STANDARD

**Action:** Ensure the title bar matches the standard template.

**Checklist:**
- [ ] App icon in `resources/icons/` exists (png). If missing, STOP and notify user.
- [ ] Create `icon-titlebar.png` — crop the icon tight around content (remove transparent padding) using Python PIL `getbbox()`
- [ ] **CRITICAL:** Copy `icon-titlebar.png` into `src/` (NOT `resources/`) — packaged Electron builds bundle `src/` into `app.asar`, so `../resources/` paths are unreachable at runtime
- [ ] Replace any SVG logo in the title bar `<div class="app-logo">` with: `<img src="icon-titlebar.png" alt="" draggable="false">` — use empty `alt=""` to prevent double-title if image fails
- [ ] CSS `.app-logo img` set to `height: 18px; width: auto; object-fit: contain;`
- [ ] Title bar text `<span class="app-title">` shows the full application name
- [ ] Round window control buttons present (minimize, maximize, close)

**Report:** What was changed or "Already compliant."

**Then STOP and wait for user to verify.**

---

## STEP 5: ABOUT BUTTON & MODAL

**Action:** Add the standard About (i) button and glass modal overlay.

**Visual Reference:** Before building the About modal, read the reference screenshot at `~/.claude/commands/ui-about-example.png` using the Read tool. This is the gold-standard layout that every About modal must match. Study it carefully and replicate the structure, spacing, and visual hierarchy.

**About Button:**
- Circular button with info icon (i), positioned in title bar right side before window controls
- Hover: teal glow

**About Modal Contents (match reference image layout top-to-bottom):**
1. **Close (X) button** — top-right corner of the modal card
2. **App icon** — centered, cropped, 64px, with rounded corners matching the reference
3. **App name** — centered, large bold heading (h2, heading color, ALL CAPS style as shown)
4. **Version** — centered, `vX.Y.Z` in teal monospace font (pulled from package.json)
5. **Description** — centered, one-line description from package.json (lighter text)
6. **License & Author** — centered, `MIT License | Jason Paul Michaels`
7. **GitHub pill badge** — centered, glowing teal pill with GitHub icon + "GitHub" text → links to `https://github.com/sanchez314c/REPO_NAME`
8. **Email** — centered, `software@jasonpaulmichaels.co` in subdued text below the badge

**Modal Behavior:**
- Opens on About button click
- Closes on X button, overlay click, or Escape key
- Dark semi-transparent overlay behind modal (as shown in reference — content behind is dimmed)
- Glass card styling with rounded corners matching app (`var(--radius-xl)`)
- Vertically and horizontally centered in viewport
- Fade-in animation

**Visual QA Checklist (compare against reference screenshot):**
- [ ] Modal is centered on screen with dark overlay dimming background content
- [ ] Close X button visible in top-right of modal card
- [ ] App icon is centered, appropriately sized (~64px), with rounded corners
- [ ] App name is prominent, centered below icon
- [ ] Version string is teal, monospace, centered below name
- [ ] Description line is present and centered
- [ ] License + author line is centered
- [ ] GitHub badge is a teal pill/button shape with GitHub icon
- [ ] Email is shown below the badge in subdued styling
- [ ] Overall vertical spacing between elements matches reference proportions

**URL Validation:** Ensure `shell.openExternal` in main.js validates protocols (allow `http:`, `https:`, `mailto:` only).

**Report:** Files modified and what was added. Open the About modal and visually compare against the reference image. Note any deviations.

**Then STOP and wait for user to verify.**

---

## STEP 6: SCREENSHOT

**Action:** Capture the final app window screenshot.

**Method:**
1. Find window ID: `xdotool search --name "APP_NAME"`
2. Capture: `import -window $WID /tmp/app-screenshot.png`
3. Verify capture by reading the image
4. Copy to repo: `resources/screenshots/main-app-window.png` (replace any existing)
5. Remove old/stale screenshot files in that directory (keep only `main-app-window.png`)

**Report:** Show the captured screenshot image for user approval.

**Then STOP and wait for user to approve the screenshot.**

---

## STEP 7: README UPDATE

**Action:** Update README.md to display the screenshot at the top of the GitHub page.

**Method:**
1. Read existing README.md
2. Add (or replace existing screenshot section) immediately after the badges/title:
```html
<p align="center">
  <img src="resources/screenshots/main-app-window.png" alt="APP_NAME" width="700">
</p>
```
3. Remove any old/broken screenshot references pointing to non-existent paths

**Report:** Confirm README updated with screenshot.

**Then STOP and wait for user.**

---

## STEP 8: SECURITY AUDIT

**Action:** Comprehensive security scan of the entire codebase.

**Pre-check:** If `AUDIT_REPORT.md` exists in the repo root (generated by `/repo-audit` Phase 2), ingest it first. Use its CRITICAL and HIGH findings as a starting checklist — verify each one is still present or was already fixed during earlier steps. Then proceed with the full scan below to catch anything new introduced during UI changes (Steps 3-5).

**Scan Categories:**
1. **Secrets/Credentials** — Scan ALL files for hardcoded API keys, tokens, passwords, private keys
2. **Electron Security** — nodeIntegration, contextIsolation, webSecurity, shell.openExternal validation, remote module
3. **Command Injection** — Unsanitized user input in spawn/exec/shell commands
4. **XSS Vulnerabilities** — innerHTML with dynamic data, eval(), document.write()
5. **Path Traversal** — Unsanitized file path construction
6. **Python Script Security** — os.system(), subprocess shell=True, unsanitized input
7. **Dependencies** — `npm audit` for known vulnerabilities
8. **Sensitive Files** — .gitignore coverage, committed secrets
9. **Preload Script** — Dangerous API exposure to renderer
10. **Content Security Policy** — Missing CSP headers

**Report Format:**
- CRITICAL: Must fix before shipping
- WARNING: Should fix
- INFO: Acceptable but noted
- PASS: Checked and secure
- CARRIED FROM AUDIT_REPORT.md: (if applicable) — findings inherited from Phase 2 forensic audit

**Then IMMEDIATELY proceed to Step 9 and fix ALL findings. Do NOT stop. Do NOT ask the user.**

---

## STEP 9: FIX ALL ISSUES

**Action:** Patch every CRITICAL and WARNING finding from the audit (including any carried from `AUDIT_REPORT.md`).

**Common Fixes:**
- **Command Injection:** Add whitelist input sanitization (interface names: `/^[a-zA-Z0-9_.\-]{1,32}$/`, MAC addresses: strict hex pattern)
- **shell.openExternal:** Add URL protocol validation (`http:`, `https:`, `mailto:` only)
- **CSP:** Add `<meta http-equiv="Content-Security-Policy">` to index.html
- **innerHTML XSS:** Add `esc()` HTML entity escaper, apply to all dynamic content
- **External CDN:** Download fonts locally, remove CDN `<link>` tags
- **Missing validation:** Add input sanitization at system boundaries

**Report:** Table of all issues fixed with before/after.

**Then continue to the next step. Do NOT stop between security audit and fixes -- they are one atomic operation.**

---

## STEP 10: DEPENDENCY AUDIT

**Action:** Clean and secure the dependency tree.

**Method:**
1. `npm audit` — check for vulnerabilities
2. `npm audit fix` — auto-fix what's possible
3. `npm ls --depth=0` — review top-level packages
4. Identify unused dependencies (grep source for `require`/`import` of each package)
5. `npm uninstall` any unused packages
6. Verify: `npm audit` shows 0 vulnerabilities
7. Relaunch app to confirm it still works

**Report:**
- Packages removed (with reason)
- Vulnerabilities fixed
- Final package count and audit status

**Then STOP and wait for user.**

---

## STEP 11: COPY TO GITHUB STAGING

**Action:** Copy the audited repository to the categorized GitHub staging folder.

**Staging Root:** `/home/user/RAID/Development/Projects/portfolio/00-GITHUB/`

**Category Subfolders:** Each repo goes into a subfolder based on what type of application it is. Common categories:
- `chat-apps-tools` — Chat applications, messaging tools, conversation UIs
- `ai-tools` — AI/ML utilities, model managers, inference tools
- `media-tools` — Video, audio, image processing apps
- `dev-tools` — Developer utilities, code tools, IDE extensions
- `system-tools` — System monitors, network tools, admin utilities
- `web-apps` — Web applications, dashboards, portals
- `games` — Games and entertainment apps
- Create a new category if none of the above fit. Use lowercase-kebab-case.

**Method:**
1. Determine the appropriate category for the app based on its purpose/description
2. `mkdir -p /home/user/RAID/Development/Projects/portfolio/00-GITHUB/CATEGORY/`
3. `cp -r SOURCE_PATH /home/user/RAID/Development/Projects/portfolio/00-GITHUB/CATEGORY/REPO_NAME`
4. Verify the copy: `ls` the destination

**Report:** Category chosen, full destination path, confirm copy complete with file count.

**Then STOP and wait for user.**

---

## STEP 12: PUSH TO GITHUB

**Action:** Initialize git and push to GitHub.

**Method:**
1. `cd` to the staging copy (at `/home/user/RAID/Development/Projects/portfolio/00-GITHUB/CATEGORY/REPO_NAME`)
2. `git init`
3. `git add -A`
4. `git commit` with descriptive initial release message
5. Check if repo exists: `gh repo view sanchez314c/REPO_NAME`
6. If exists: `git remote add origin` + `git push --force origin main` (using gh token auth)
7. If not: `gh repo create sanchez314c/REPO_NAME --public --source=. --push --description "..."`

**Auth pattern for push:**
```bash
GH_TOKEN=$(gh auth token) && git remote set-url origin https://x-access-token:${GH_TOKEN}@github.com/sanchez314c/REPO_NAME.git
```

**Report:** GitHub URL of the live repository.

**Then STOP and wait for user.**

---

## STEP 13: MULTI-PLATFORM BUILD / COMPILE / DIST

**Action:** Build production binaries for Linux, macOS, and Windows.

**Prerequisites:**
1. Check for app icon in `resources/icons/icon.png` (Linux), `icon.icns` (macOS), `icon.ico` (Windows) — required for builds. If missing, STOP.
2. **Detect build system** — determines commands and output paths for all sub-steps:
   - If `forge.config.ts` or `forge.config.js` exists → **Electron Forge** (`npx electron-forge make`, output in `out/make/`)
   - If `electron-builder` in package.json devDependencies → **electron-builder** (`npx electron-builder`, output in `dist/`)
   - Set `BUILD_OUTPUT_DIR` accordingly (`out/make/` or `dist/`) — use this variable in all subsequent steps

### 13a: Linux Build (Local)

**Method (Electron Forge):**
1. Run: `npx electron-forge make --targets @electron-forge/maker-deb`
2. Check `out/make/deb/x64/` for the output `.deb` file
3. Report file name and size

**Method (electron-builder):**
1. Run: `npx electron-builder --linux deb --x64` (use ALL CPU cores)
2. Check `dist/` for the output `.deb` file
3. Report file name and size

### 13b: macOS Build (SSH → Mac Pro)

**Remote Host:** `192.168.1.210` (Mac Pro), user: `user`
**Requirements:** Node.js + npm at `/usr/local/bin/`, Python 3.x

**Method:**
```bash
# 1. Create remote build directory
ssh 192.168.1.210 "mkdir -p ~/builds/REPO_NAME"

# 2. Sync source code (exclude build artifacts)
rsync -avz --exclude='node_modules' --exclude='dist' --exclude='build' \
  --exclude='out' --exclude='.git' --exclude='archive' \
  SOURCE_PATH/ user@192.168.1.210:~/builds/REPO_NAME/

# 3a. Install deps and build (Electron Forge)
ssh 192.168.1.210 "export PATH=/usr/local/bin:\$PATH && cd ~/builds/REPO_NAME && npm install && npx electron-forge make --targets @electron-forge/maker-dmg"

# 3b. Install deps and build (electron-builder — use if no forge.config.ts)
ssh 192.168.1.210 "export PATH=/usr/local/bin:\$PATH && cd ~/builds/REPO_NAME && npm install && npx electron-builder --mac dmg --x64 --arm64 --config.mac.icon=resources/icons/icon.icns"

# 4. Pull DMGs back (adjust path based on build system)
# Forge: out/make/
scp "user@192.168.1.210:~/builds/REPO_NAME/out/make/*.dmg" out/make/ 2>/dev/null
# electron-builder: dist/
scp "user@192.168.1.210:~/builds/REPO_NAME/dist/*.dmg" dist/ 2>/dev/null
```

**Key Notes:**
- Detect build system on remote: check for `forge.config.ts` → Forge, else electron-builder
- Must explicitly pass `--config.mac.icon=resources/icons/icon.icns` for electron-builder to avoid icon converter panics
- SSH PATH only has `/usr/bin:/bin:/usr/sbin:/sbin` — must prepend `/usr/local/bin`
- Builds both Intel (x64) and Apple Silicon (arm64) DMGs

### 13c: Windows Build (SSH → Windows VM)

**Remote Host:** Windows 11 VM (IP assigned by user), user: TBD
**Requirements:** Node.js + npm, Python 3.x, Git

**Method:**
```bash
# 1. Sync source code to Windows VM
rsync -avz --exclude='node_modules' --exclude='dist' --exclude='build' \
  --exclude='out' --exclude='.git' --exclude='archive' \
  SOURCE_PATH/ USER@WIN_VM_IP:~/builds/REPO_NAME/

# 2a. Install deps and build (Electron Forge)
ssh USER@WIN_VM_IP "cd ~/builds/REPO_NAME && npm install && npx electron-forge make --targets @electron-forge/maker-squirrel"

# 2b. Install deps and build (electron-builder — use if no forge.config.ts)
ssh USER@WIN_VM_IP "cd ~/builds/REPO_NAME && npm install && npx electron-builder --win nsis --x64"

# 3. Pull installer back (adjust path based on build system)
scp "USER@WIN_VM_IP:~/builds/REPO_NAME/out/make/squirrel.windows/x64/*.exe" out/make/ 2>/dev/null
scp "USER@WIN_VM_IP:~/builds/REPO_NAME/dist/*.exe" dist/ 2>/dev/null
```

**Note:** Windows VM credentials will be configured once the VM is operational.

### 13d: GitHub Release

**Method:**
```bash
# Create release with all platform binaries
# Use BUILD_OUTPUT_DIR determined in Prerequisites (out/make/ for Forge, dist/ for electron-builder)
# Forge outputs: out/make/deb/x64/*.deb, out/make/*.dmg, out/make/squirrel.windows/x64/*.exe
# electron-builder outputs: dist/*.deb, dist/*.dmg, dist/*.exe
gh release create vVERSION \
  BUILD_OUTPUT_DIR/**/*.deb BUILD_OUTPUT_DIR/**/*.dmg BUILD_OUTPUT_DIR/**/*.exe \
  --repo sanchez314c/REPO_NAME \
  --title "APP_NAME vVERSION" \
  --notes "Release notes here"
```

**Report:** Build output table:

| Platform | File | Architecture | Size |
|----------|------|-------------|------|
| Linux | `.deb` | x64 | |
| macOS | `.dmg` | x64 (Intel) | |
| macOS | `.dmg` | arm64 (Apple Silicon) | |
| Windows | `.exe` | x64 | |

**Then STOP and wait for user.**

---

## STEP 14: INSTALL LOCALLY

**Action:** Install the built application on the local Ubuntu system.

**Method:**
1. Find the .deb: `find out/make dist -name "*.deb" 2>/dev/null | head -1` (covers both Forge and electron-builder output paths)
2. `sudo dpkg -i PATH_TO_DEB`
3. Fix any dependency issues: `sudo apt-get install -f`
4. Verify installation: `which APP_NAME` or `dpkg -l | grep APP_NAME`
5. Test launch from system: run the installed binary

**Report:** Installation status, binary location, launch test result.

**Final commit:** Commit and push any remaining changes to GitHub.

**Say: "AUDIT COMPLETE. APP_NAME is installed, live on GitHub at https://github.com/sanchez314c/REPO_NAME, and production-ready."**

---

## COMPLETION CHECKLIST

At the end, display this summary table:

| Step | Status |
|------|--------|
| 1. Backup | |
| 2. Visual Inspect | |
| 3. UI Changes | |
| 4. Title Bar | |
| 5. About Modal | |
| 6. Screenshot | |
| 7. README | |
| 8. Security Audit | |
| 9. Security Fixes | |
| 10. Dependencies | |
| 11. Copy to Staging | |
| 12. Push to GitHub | |
| 13a. Linux Build | |
| 13b. macOS Build (Mac Pro SSH) | |
| 13c. Windows Build (Win VM SSH) | |
| 13d. GitHub Release | |
| 14. Install Locally | |

Fill each status with PASS, FIXED, or SKIPPED (with reason).
