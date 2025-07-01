---
description: "Repo Prep (Phase 1) — Structural compliance, version detection & automated fix"
hint: "<repository_path> [scan|fix|full]"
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

# Repository Compliance Audit Command

**Target Repository:** $ARGUMENTS

**FULLY AUTOMATED** repository compliance tool with **advanced version detection and management**. Detects multiple versions, organizes legacy code, and fixes ALL compliance issues automatically.

**⚠️ CRITICAL DIRECTIVE: In fix/full mode, YOU MUST EXECUTE ALL FIXES. Do not just report issues.**

## Key Features
- **Auto-detects multiple versions** at repository root
- **Compares source code** to determine version relationships
- **Organizes legacy versions** into `legacy/` folder automatically
- **Renames final version to 1.0.0** (production-ready)
- **Renames archive backups** by proper timestamp
- **Runs compliance audit** on each legacy version
- **Generates random high ports** for Electron/Node.js projects (50000-65000)
- **Updates config files** with new ports (vite.config, package.json, main.cjs)
- **Injects Electron GPU/transparency flags** into main.js (works in packaged builds)
- **Creates full port-managed launch scripts** for Linux, macOS, and Windows
- **Three-layer Electron sandbox defense** (main.js + run scripts + package.json)
- **Fixes ALL issues** automatically - zero manual steps

## Modes

Parse the argument to determine mode:
- **scan** (default): Report only, NO changes
- **fix**: Auto-fix safe issues only
- **full**: Fix ALL issues automatically including version reorganization

**⚠️ MODE EXECUTION REQUIREMENTS:**

| Mode | What You MUST Do |
|------|------------------|
| `scan` | Analyze and report ONLY. Make NO changes. |
| `fix` | Execute ALL safe fixes (files, folders, cleanup). Report what was done. |
| `full` | Execute EVERYTHING including version flattening. Leave repository 100% compliant. |

**IN fix/full MODE: After analysis, YOU MUST EXECUTE THE BASH COMMANDS from "AUTOMATED FIX EXECUTION COMMANDS" section.**

**⚠️ NO OPTIONAL FILES - ALL STANDARD FILES MUST BE CREATED:**

Files listed as "Recommended" or showing as missing in reports MUST be created in fix/full mode:
- **AGENTS.md** - MUST ALWAYS be created (from CLAUDE.md or from project metadata)
- **.nvmrc** - MUST ALWAYS be created for Node.js projects (default to latest LTS — currently 24)
- **.python-version** - MUST ALWAYS be created for Python projects (default to 3.11)
- **run-source scripts** - ALL THREE platforms must have scripts (linux, mac, windows)

**THERE IS NO SUCH THING AS "OPTIONAL" IN fix/full MODE - CREATE EVERYTHING.**

---

## USER CONTACT INFO (Use for all metadata)

```
Name: J. Michaels
GitHub Username: sanchez314c
GitHub URL: https://github.com/sanchez314c
```

---

## AUDIT CHECKLIST

### 1. EMPTY FOLDERS

**Check:**
```bash
find . -type d -empty -not -path "./.git/*" -not -path "./node_modules/*" -not -path "./venv/*" -not -path "./.venv/*"
```

**Protected folders** (keep with .gitkeep): `archive/`, `resources/icons/`, `tests/`, `docs/`

**Action (fix/full mode):**
- Remove non-protected empty folders
- Add `.gitkeep` to protected empty folders
- Empty folders in gitignored directories (like legacy/) ALSO get .gitkeep for organization

---

### 2. ARCHIVE FOLDER & VERSION BACKUP MANAGEMENT

**Check:**
- [ ] `/archive/` directory exists
- [ ] Contains at least one backup file with timestamp pattern
- [ ] Has `.gitignore` or is in root `.gitignore`
- [ ] Existing backups follow proper naming: `YYYYMMDD_HHMMSS.zip`

**Version Backup Analysis (fix/full mode):**
```bash
# Analyze existing archive backups
for file in archive/*.zip archive/*.tar.gz archive/*.tar; do
  if [ -f "$file" ]; then
    # Extract timestamp from filename or file modification time
    FILETIME=$(stat -c %Y "$file" 2>/dev/null || stat -f %m "$file" 2>/dev/null)
    TIMESTAMP=$(date -d @"$FILETIME" +"%Y%m%d_%H%M%S" 2>/dev/null || date +"%Y%m%d_%H%M%S")

    # Rename if not following proper format
    BASENAME=$(basename "$file")
    if [[ ! "$BASENAME" =~ ^[0-9]{8}_[0-9]{6}\. ]]; then
      EXT="${BASENAME##*.}"
      mv "$file" "archive/${TIMESTAMP}.${EXT}"
    fi
  fi
done
```

**Action (fix/full mode):**
- Create `archive/` if missing
- Rename existing backups to proper timestamp format
- Generate new timestamped backup if none exists:
```bash
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
mkdir -p archive
zip -r "archive/${TIMESTAMP}.zip" . \
  -x "node_modules/*" -x ".git/*" -x "*.pyc" -x "__pycache__/*" \
  -x ".env" -x "venv/*" -x ".venv/*" -x "dist/*" -x "build/*" \
  -x "*.egg-info/*" -x "archive/*"
```

---

### 3. RESOURCES/ICONS DIRECTORY

**Check:**
- [ ] `/resources/icons/` directory exists
- [ ] Contains at least one icon file: `icon.png`, `icon.ico`, `icon.icns`, or `icon.svg`

**Action (fix mode):**
- Create `resources/icons/` if missing
- Flag "MANUAL ACTION REQUIRED: Add app icon" if no icon found

---

### 4. RESOURCES FOLDER STANDARDIZATION

**Check for non-standard resource folder names:**

```bash
# Detect alternative resource folder names (anti-patterns)
ls -d build_resources 2>/dev/null
ls -d _resources 2>/dev/null
ls -d static 2>/dev/null
ls -d public 2>/dev/null
ls -d assets 2>/dev/null
```

**Checks:**
- [ ] Standard `/resources/` directory exists at root
- [ ] No `build_resources/` folder (non-standard naming)
- [ ] No `_resources/`, `static/`, `public/` as resource containers (non-standard)

**Why this matters:**
The standard convention is `/resources/` for application assets. Using `build_resources/` or other variants creates inconsistency across projects and confuses tooling that expects standard folder names. The `build/` prefix suggests build output, but these are source assets.

**Correct structure:**
```
project-root/
├── resources/
│   ├── icons/          <-- Application icons
│   ├── images/         <-- Images and graphics
│   ├── fonts/          <-- Custom fonts
│   ├── media/          <-- Audio/video files
│   └── screenshots/    <!-- App screenshots for docs
├── build/              <-- Build output (generated)
└── dist/               <-- Distribution output (generated)
```

**Action (fix mode):**
- If `build_resources/` exists: rename to `resources/`
- If `assets/` exists: migrate all contents into `resources/`, preserving subdirectory structure, then remove empty `assets/`
- If `assets/` contains icons/images: move contents to `resources/` and remove `assets/`
- Update references in:
  - `package.json` → `build.resources`, `build.icon`, `builddirectories.output` paths
  - `electron-builder` config → `icon`, `resources` paths
  - Run scripts → any hardcoded paths
  - Source code → any `../../build_resources/` or `assets/` imports

**Rename/consolidation commands (fix mode):**
```bash
# Rename build_resources to resources
if [ -d "build_resources" ]; then
    mv build_resources resources
    echo "Renamed build_resources/ to resources/"
fi

# Consolidate assets/ into resources/
if [ -d "assets" ]; then
    mkdir -p resources
    # Copy preserving directory structure, then remove source
    cp -rn assets/* resources/ 2>/dev/null || true
    cp -rn assets/.* resources/ 2>/dev/null || true
    # Verify everything transferred
    ASSETS_COUNT=$(find assets -type f | wc -l)
    RESOURCES_COUNT=$(find resources -type f | wc -l)
    echo "Consolidated assets/ ($ASSETS_COUNT files) into resources/ ($RESOURCES_COUNT total files)"
    # Remove assets/ if now empty or fully transferred
    rm -rf assets
    echo "Removed assets/ after consolidation into resources/"
fi
```

**Update package.json paths (fix mode):**
```bash
# Update icon paths in package.json
if [ -f "package.json" ]; then
    sed -i 's|build_resources/icons|resources/icons|g' package.json
    sed -i 's|"build_resources"|"resources"|g' package.json
fi
```

**Update source imports (fix mode):**
```bash
# Update any hardcoded build_resources paths in source code
find src -type f \( -name "*.js" -o -name "*.ts" -o -name "*.tsx" -o -name "*.jsx" \) -exec sed -i 's|build_resources|resources|g' {} \;

# Update any hardcoded assets/ paths in source code
find src -type f \( -name "*.js" -o -name "*.ts" -o -name "*.tsx" -o -name "*.jsx" -o -name "*.html" -o -name "*.css" -o -name "*.scss" \) -exec sed -i 's|/assets/|/resources/|g' {} \;
find src -type f \( -name "*.js" -o -name "*.ts" -o -name "*.tsx" -o -name "*.jsx" \) -exec sed -i "s|'assets/|'resources/|g" {} \;
find src -type f \( -name "*.js" -o -name "*.ts" -o -name "*.tsx" -o -name "*.jsx" \) -exec sed -i 's|"assets/|"resources/|g' {} \;
```

**Action (scan mode):**
- Report non-standard resource folder names
- List files that reference the old folder name
- Estimate impact of renaming

---

### 5. RUN-SOURCE SCRIPTS (AT ROOT)

**Check:**
- [ ] `run-source-linux.sh` exists at project root
- [ ] `run-source-mac.sh` exists at project root
- [ ] `run-source-windows.bat` exists at project root
- [ ] `.sh` scripts are executable

**Action (fix mode):**
- Generate missing scripts from templates (see templates below)
- Run `chmod +x *.sh` on shell scripts

---

### 6. CLAUDE.md AND AGENTS.md

**Check:**
- [ ] `CLAUDE.md` exists at root
- [ ] `AGENTS.md` exists at root
- [ ] Both files have content (not empty)
- [ ] Files are identical (or AGENTS.md is copy of CLAUDE.md)

**Action (fix/full mode):**
- **EXECUTE:** Generate `CLAUDE.md` from template if missing
- **EXECUTE:** Copy `CLAUDE.md` to `AGENTS.md` if missing
- **EXECUTE:** If CLAUDE.md doesn't exist, create `AGENTS.md` from project metadata (package.json, README.md)
- **EXECUTE:** If CLAUDE.md was updated (e.g. by `/init`), ALWAYS overwrite `AGENTS.md` with the new `CLAUDE.md` content — they must stay in sync
- **CRITICAL:** AGENTS.md MUST ALWAYS be created - never leave this file missing
- **CRITICAL:** After ANY update to CLAUDE.md (including `/init` generation), immediately `cp CLAUDE.md AGENTS.md` — these files must be identical at all times

---

### 7. GITHUB CONTACT INFO

**Check package.json (Node.js):**
- [ ] `author` contains "Jason" or "user"
- [ ] `repository.url` contains "github.com/user"
- [ ] `bugs.url` contains "github.com/user"
- [ ] `homepage` contains "github.com/user"

**Check pyproject.toml (Python):**
- [ ] `authors` contains "Jason"
- [ ] `urls.Repository` contains "github.com/user"

**Check Cargo.toml (Rust):**
- [ ] `authors` contains "Jason" or "user"
- [ ] `repository` contains "github.com/user"

**Action (fix mode):**
- Update metadata fields with correct User info

---

### 8. LICENSE FILE

**Check:**
- [ ] `LICENSE` file exists at root
- [ ] Contains "MIT" or appropriate license
- [ ] Copyright holder is "Jason" or "user"

**Action (fix mode):**
- Generate MIT LICENSE from template if missing

---

### 9. STANDARD FILES

**Check existence:**
- [ ] `README.md`
- [ ] `CHANGELOG.md`
- [ ] `.gitignore`
- [ ] `.editorconfig`

**Action (fix mode):**
- Generate from templates if missing

---

### 10. ENVIRONMENT FILES

**Check:**
- [ ] If `.env` exists, `.env.example` should also exist
- [ ] `.nvmrc` for Node.js projects (ALWAYS create - use default if not specified)
- [ ] `.python-version` for Python projects

**Action (fix/full mode):**
- **EXECUTE:** Generate `.env.example` from `.env` (strip values, keep keys)
- **EXECUTE:** Create `.nvmrc` for ALL Node.js projects (default to latest LTS — currently 24)
- **EXECUTE:** Create `.python-version` for ALL Python projects (default to 3.11)
- **CRITICAL:** Version files MUST be created - never leave these as "optional"

---

### 11. TECH-STACK SPECIFIC

**Detect stack and check:**

**Node.js:**
- [ ] `package.json` has all required fields
- [ ] `tsconfig.json` exists (if TypeScript)

**Python:**
- [ ] `requirements.txt` OR `pyproject.toml` exists
- [ ] Virtual env folder naming (venv or .venv)

**Go:**
- [ ] `go.mod` exists with correct module path

**Rust:**
- [ ] `Cargo.toml` exists with correct metadata

---

### 12. ADVANCED VERSION DETECTION & MANAGEMENT

**Advanced Multi-Version Detection:**

The system automatically detects and organizes multiple versions of the project:

1. **Explicit Version Folders:** `v0.0.1/`, `v1.0.0/`, `v2.3.0/`, etc.
2. **Named Version Folders:** `app_v1/`, `project_v2/`, etc.
3. **Implicit Versions:** Multiple source folders (app/, src/, main/) with different package.json
4. **Archive Analysis:** Extract version info from backup filenames
5. **Source Code Comparison:** Compare file timestamps and content similarity

**Version Detection Algorithm (fix/full mode):**

```bash
# Step 1: Detect all potential versions
declare -A VERSION_SCORES
declare -a VERSION_FOLDERS

# Check for explicit version folders
for dir in v[0-9]* V[0-9]* *_v[0-9]*; do
  if [ -d "$dir" ]; then
    VERSION_FOLDERS+=("$dir")
  fi
done

# Step 2: Compare source code to detect relationships
# Compare package.json versions, file timestamps, content similarity
detect_version_relationships() {
  local root_version=$(extract_version_from_package ".")

  for folder in "${VERSION_FOLDERS[@]}"; do
    local folder_version=$(extract_version_from_package "$folder")
    local similarity=$(compare_source_code "." "$folder")

    # Score: version number + recency + similarity
    VERSION_SCORES["$folder"]=$((folder_version + similarity))
  done
}

# Step 3: Determine highest version (becomes current)
# Sort by version number, then by modification time
HIGHEST_VERSION=$(printf "%s\n" "${!VERSION_SCORES[@]}" |
  sort -t'=' -k2 -rn | head -1)

# Step 4: Organize versions
organize_versions() {
  # Create legacy/ if not exists
  mkdir -p legacy

  # Move all versions EXCEPT highest to legacy/
  for folder in "${VERSION_FOLDERS[@]}"; do
    if [ "$folder" != "$HIGHEST_VERSION" ]; then
      # Assign version number if not explicit
      local ver_name=$(assign_version_number "$folder")
      mv "$folder" "legacy/$ver_name"
    fi
  done

  # If root has no source, move highest version to root
  if [ ! -f "package.json" ] && [ -f "$HIGHEST_VERSION/package.json" ]; then
    mv "$HIGHEST_VERSION"/* .
    rmdir "$HIGHEST_VERSION"
  fi
}
```

**Version Assignment for Unlabeled Copies:**

```bash
# Compare source code to assign proper version numbers
assign_version_number() {
  local folder=$1
  local root_pkg=".package.json"
  local folder_pkg="$folder/package.json"

  # Compare version strings
  local root_ver=$(grep '"version"' "$root_pkg" 2>/dev/null | head -1)
  local folder_ver=$(grep '"version"' "$folder_pkg" 2>/dev/null | head -1)

  # If folder has lower version, use that
  # If folder has higher version, it might be newer
  # Use semver comparison
  if semver_gt "$folder_ver" "$root_ver"; then
    echo "$folder is newer than root"
  fi

  # Check file modification times as tiebreaker
  local root_mtime=$(find . -name "*.ts" -o -name "*.tsx" | xargs ls -lt | head -1)
  local folder_mtime=$(find "$folder" -name "*.ts" -o -name "*.tsx" | xargs ls -lt | head -1)

  # Determine proper version number based on analysis
  echo "v$(determine_proper_version "$folder")"
}
```

**Archive Backup Renaming (fix/full mode):**

```bash
# Rename existing archives by proper timestamp
rename_archives_by_timestamp() {
  for file in archive/*.zip archive/*.tar.gz archive/*.tar; do
    if [ -f "$file" ]; then
      # Get file modification time
      FILETIME=$(stat -c %Y "$file" 2>/dev/null || stat -f %m "$file" 2>/dev/null)
      PROPER_NAME=$(date -d @"$FILETIME" +"%Y%m%d_%H%M%S.zip" 2>/dev/null)

      # Add version prefix if detectable from archive contents
      VERSION=$(detect_version_from_archive "$file")
      if [ -n "$VERSION" ]; then
        PROPER_NAME="${VERSION}_${PROPER_NAME}"
      fi

      # Rename if not already proper format
      if [[ ! "$(basename "$file")" =~ ^[0-9]{8}_[0-9]{6} ]]; then
        mv "$file" "archive/$PROPER_NAME"
      fi
    fi
  done
}
```

**Legacy Version Compliance Audit (fix/full mode):**

```bash
# Run repoaudit on each legacy version
audit_legacy_versions() {
  for legacy_folder in legacy/*/; do
    if [ -d "$legacy_folder" ]; then
      echo "Auditing legacy version: $legacy_folder"

      # Run compliance checks on legacy version
      check_legacy_compliance "$legacy_folder"

      # Create VERSION_MAP.md entry for this legacy version
      update_version_map "$legacy_folder"
    fi
  done
}
```

**Final Version Renaming to 1.0.0 (fix/full mode):**

```bash
# Rename the current/highest version to 1.0.0
rename_to_production_version() {
  # Update package.json version
  if [ -f "package.json" ]; then
    # Update version to 1.0.0
    sed -i 's/"version": "[^"]*"/"version": "1.0.0"/' package.json

    # Update electron-builder.yml if exists
    if [ -f "electron-builder.yml" ]; then
      sed -i 's/version: [^ ]*/version: 1.0.0/' electron-builder.yml
    fi
  fi
}
```

**Checks:**
- [ ] No version subfolders at root after reorganization
- [ ] Source code lives at repo root (v1.0.0/ → root)
- [ ] All lower versions moved to `legacy/` with proper version names
- [ ] `legacy/` folder is gitignored
- [ ] `archive/` folder contains properly named backups
- [ ] Final version renamed to 1.0.0
- [ ] VERSION_MAP.md reflects all versions

**Action (fix mode):**
- Report version organization status
- Recommend reorganization steps

**Action (full mode):**
- Detect and analyze all versions automatically
- Compare source code to determine version relationships
- Move lower versions to `legacy/` automatically
- Rename highest version folder contents to root (flatten)
- Rename final version to 1.0.0 in package.json
- Rename archives to proper timestamp format
- Run compliance audit on each legacy version
- Update VERSION_MAP.md with complete version inventory

**Why this matters:**
Multiple version copies confuse git history, bloat repositories, and make collaboration difficult. This system automatically organizes them, preserves legacy code in gitignored folders, and ensures the active version is always at root with version 1.0.0.

**Reorganization Flow (full mode):**
1. Scan for all version indicators (folders, package.json, archives)
2. Compare source code to build version tree
3. Identify highest version (newest, most complete)
4. Move all other versions to `legacy/` with proper names
5. Flatten highest version to repository root
6. Rename to 1.0.0 (production-ready)
7. Update all references and documentation

---

### 12.5. SPECIAL REPOSITORY PATTERNS

**Advanced Pattern Detection Beyond Simple Version Folders:**

Some repositories have more complex structures that require special handling:

#### A. Multi-App Monorepos (Skip - Already Organized)

**Detection:**
```bash
# Check for apps/ directory with platform subdirectories
if [ -d "apps" ] && [ -d "apps/android" ] && [ -d "apps/ios" ]; then
  echo "MULTI_APP_MONOREPO"
fi
```

**Pattern:**
- Has `apps/` with `android/`, `ios/`, `macos/`, `shared/` subdirectories
- Already well-organized with standard files at root
- Examples: openclaw, openclaw-analysis

**Action:**
- **SKIP** flattening - repository is already properly structured
- Only apply standard file creation (.gitkeep, VERSION_MAP.md, etc.)
- Flag as "multi-app monorepo - already organized"

#### B. Multi-Version Monorepos (Project-Type Separation)

**Detection:**
```bash
# Check for multiple project types with versions
electron_count=$(ls -d *_electron_v* 2>/dev/null | wc -l)
python_count=$(ls -d *_python_v* 2>/dev/null | wc -l)
react_count=$(ls -d *_react_v* 2>/dev/null | wc -l)

if [ $electron_count -gt 1 ] && [ $python_count -gt 0 ]; then
  echo "MULTI_VERSION_MONOREPO"
fi
```

**Pattern:**
- Multiple version folders for different project types (electron, python, react)
- Has "latest" folders that may be duplicates
- Examples: lister-ai (lister-ai-electron_v0.0.4-0.0.20, lister-ai-python_v0.0.1-0.0.2)

**Action (full mode):**
```bash
# Group by project type
mkdir -p legacy/electron legacy/python legacy/react

# Move non-highest versions to legacy by type
for folder in *_electron_v*; do
  if [ "$folder" != "$(highest_electron_version)" ]; then
    mv "$folder" "legacy/electron/"
  fi
done

for folder in *_python_v*; do
  if [ "$folder" != "$(highest_python_version)" ]; then
    mv "$folder" "legacy/python/"
  fi
done

# Flatten highest of each type to root with naming prefix
mv "$(highest_electron_version)"/* .
mv "$(highest_python_version)"/* ./python-backend/ 2>/dev/null || true
```

**VERSION_MAP.md format:**
```markdown
| Version | Location | Type | Status |
|---------|----------|------|--------|
| **1.0.0** | `/` (root) | Electron | 🟢 ACTIVE |
| 1.0.0 | `python-backend/` | Python | 🟢 ACTIVE |
| 0.0.20 | `legacy/electron/` | Electron | 🟡 ARCHIVED |
| 0.0.2 | `legacy/python/` | Python | 🟡 ARCHIVED |
```

#### C. App Collections (Individual Audit)

**Detection:**
```bash
# Check for multiple independent app folders
app_count=$(find . -maxdepth 1 -type d -name "*" | wc -l)
if [ $app_count -gt 5 ] && [ ! -f "package.json" ]; then
  echo "APP_COLLECTION"
fi
```

**Pattern:**
- Contains multiple independent application folders
- No root-level project file (package.json, requirements.txt, etc.)
- Each subfolder is a separate project
- Examples: agent-apps (agent-control/, text-chat/, vision-screen/, voice-chat/)

**Action:**
- **ASK USER** whether to:
  1. Audit each app individually
  2. Treat as a collection with shared standards
  3. Skip entirely

#### D. Multi-App Version Folders (App-Type Detection)

**Detection:**
```bash
# Check for version folders with different app names
apps=$(ls -d *_v*.*.* 2>/dev/null | sed 's/_v[0-9].*//' | sort -u | wc -l)
if [ $apps -gt 1 ]; then
  echo "MULTI_APP_VERSION_FOLDERS"
fi
```

**Pattern:**
- Multiple apps with their own version folders
- Examples: notes-apps (desktop-stickies_v0.0.1, sticky-notes_v0.0.1-0.0.3)

**Action (full mode):**
```bash
# Detect which app is most recent/complete
for app_prefix in $(ls -d *_v*.*.* 2>/dev/null | sed 's/_v[0-9].*//' | sort -u); do
  highest_version=$(ls -d ${app_prefix}_v*.*.* 2>/dev/null | sort -V | tail -1)
  echo "$app_prefix: $highest_version"
done

# Determine main app by:
# 1. Number of version folders (more = more active)
# 2. Modification time of files
# 3. User preference
```

**Action options:**
1. **Single app mode**: Flatten highest version of one app, move others to `legacy/other-apps/`
2. **Multi-app mode**: Keep as separate projects, create individual VERSION_MAP.md files
3. **Merge mode**: Combine all apps into single monorepo structure

#### E. macOS Resource Fork Cleanup

**Detection:**
```bash
# Check for ._ files (macOS resource forks)
junk_count=$(find . -maxdepth 3 -name "._*" 2>/dev/null | wc -l)
if [ $junk_count -gt 0 ]; then
  echo "MAC_JUNK_FOUND: $junk_count files"
fi
```

**Files to remove:**
- `._*` - macOS resource forks
- `.DS_Store` - macOS folder metadata
- `Thumbs.db` - Windows thumbnail cache
- `Desktop.ini` - Windows folder settings

**Action (fix/full mode):**
```bash
# Remove all macOS junk files
find . -name "._*" -delete 2>/dev/null || true
find . -name ".DS_Store" -delete 2>/dev/null || true
find . -name "Thumbs.db" -delete 2>/dev/null || true
find . -name "Desktop.ini" -delete 2>/dev/null || true
```

**Checks:**
| Check | Status | Notes |
|-------|--------|-------|
| Multi-app monorepo detected | ✅/❌ | Skip flattening if apps/ exists |
| Multi-version monorepo detected | ✅/❌ | Separate by project type |
| App collection detected | ✅/❌ | Ask user for audit mode |
| Multi-app version folders | ✅/❌ | Detect app types and versions |
| macOS junk files removed | ✅/❌ | Count of ._* files removed |
| .DS_Store files removed | ✅/❌ | Count of .DS_Store files removed |

**Action (fix/full mode):**
- Detect repository pattern type
- Apply appropriate handling strategy
- Clean up all OS junk files
- Generate VERSION_MAP.md with proper structure documentation

**Why this matters:**
Different repository structures require different audit strategies. Multi-app monorepos are already organized and should not be flattened. Multi-version monorepos with different project types need careful separation. App collections may need individual audits. OS junk files clutter repositories and should be removed.

---

### 13. .GITIGNORE COMPLETENESS

**Check that `.gitignore` contains all required exclusion patterns:**

**Required patterns (all projects):**
| Pattern | Category | Why |
|---------|----------|-----|
| `node_modules/` | Dependencies | Regenerated via install |
| `dist/` | Build output | Regenerated via build |
| `build/` | Build output | Regenerated via build |
| `out/` | Build output | Regenerated via build |
| `.env` | Secrets | Contains API keys |
| `.env.local` | Secrets | Local overrides |
| `.env.*.local` | Secrets | Environment-specific secrets |
| `.DS_Store` | OS junk | macOS metadata |
| `._*` | OS junk | macOS resource forks |
| `Thumbs.db` | OS junk | Windows metadata |
| `*.log` | Logs | Runtime artifacts |
| `coverage/` | Testing | Generated reports |
| `*.tmp` | Temp | Transient files |
| `.cache/` | Cache | Transient data |
| `archive/` | Backups | Local timestamped backups |
| `legacy/` | History | Legacy version folders |

**Additional patterns by stack:**

| Stack | Required Patterns |
|-------|-------------------|
| Node.js | `node_modules/`, `npm-debug.log*`, `*.tsbuildinfo` |
| Electron | `dist_electron/`, `release/`, `build-temp/` |
| Python | `__pycache__/`, `*.py[cod]`, `venv/`, `.venv/`, `*.egg-info/` |
| Go | `vendor/` (if not committed), binary outputs |
| Rust | `target/` |
| IDE | `.vscode/`, `.idea/`, `*.swp`, `*.swo`, `*~` |
| MCP | `.serena/cache/` |

**Check:**
- [ ] `.gitignore` exists
- [ ] Contains all required base patterns
- [ ] Contains stack-specific patterns for detected tech stack
- [ ] No duplicate entries (warn, not error)
- [ ] `archive/` is excluded
- [ ] `legacy/` is excluded
- [ ] `dist/` and `build/` are excluded
- [ ] `.env` files are excluded
- [ ] OS metadata (`.DS_Store`, `Thumbs.db`) is excluded

**Action (fix mode):**
- Add missing required patterns
- Add missing stack-specific patterns
- Remove exact duplicate lines (preserve near-duplicates for safety)
- Organize by category with comment headers

---

### 14. VERSION_MAP.md

**Check:**
- [ ] `VERSION_MAP.md` exists at project root
- [ ] Contains version inventory with status indicators
- [ ] Active version is clearly marked
- [ ] Folder paths match actual directory structure
- [ ] No references to version folders that don't exist

**Action (fix/full mode):**
- AUTO-GENERATE VERSION_MAP.md from detected project structure
- Scan for legacy folders and document them
- Scan for active version at root
- Include archive backup references
- NO manual action required - fully automated

---

### 15. STRAY & DUPLICATE FILES

**Check for files that shouldn't exist at root:**

**Case-Sensitive Duplicates:**
Check for lowercase versions when UPPERCASE versions are the standard:
```bash
# These lowercase files should NOT exist if uppercase versions do:
ls -la changelog.md readme.md license 2>/dev/null
```

| Stray File | Correct File | Action |
|------------|--------------|--------|
| `changelog.md` | `CHANGELOG.md` | Remove stray |
| `readme.md` | `README.md` | Remove stray |
| `license` | `LICENSE` | Remove stray |
| `agents.md` | `AGENTS.md` | Remove stray |
| `claude.md` | `CLAUDE.md` | Remove stray |

**Docs-Only Files at Root:**
These files should ONLY exist in `/docs/`, NOT at project root:
```bash
# These should NOT exist at root:
ls -la techstack.md TECHSTACK.md 2>/dev/null
```

| Stray File | Correct Location | Action |
|------------|------------------|--------|
| `techstack.md` | `/docs/TECHSTACK.md` | Remove from root |
| `TECHSTACK.md` | `/docs/TECHSTACK.md` | Remove from root |

**Action (fix/full mode):**
Move stray files to AI-Pre-Trash:
```bash
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
PROJECT_NAME=$(basename "$PWD")
BACKUP_DIR="$HOME/AI-Pre-Trash/$PROJECT_NAME/$TIMESTAMP"
mkdir -p "$BACKUP_DIR"
for f in changelog.md readme.md license agents.md claude.md techstack.md TECHSTACK.md; do
  [ -f "$f" ] && mv "$f" "$BACKUP_DIR/"
done
```

**Detection Command:**
```bash
# Find all potential strays at once:
for f in changelog.md readme.md license agents.md claude.md techstack.md TECHSTACK.md; do
  [ -f "$f" ] && echo "STRAY: $f"
done
```

---

### 16. OS JUNK FILES CLEANUP

**Check for OS junk files that should be removed:**

```bash
# Find OS junk files recursively (more thorough)
echo "=== OS JUNK FILES CHECK ==="
echo "macOS .DS_Store files:"
find . -name ".DS_Store" 2>/dev/null | wc -l
echo "macOS resource forks (._*):"
find . -name "._*" 2>/dev/null | wc -l
echo "Windows Thumbs.db files:"
find . -name "Thumbs.db" 2>/dev/null | wc -l
echo "Windows Desktop.ini files:"
find . -name "Desktop.ini" 2>/dev/null | wc -l
```

**Files to remove:**
| File | OS | Action |
|------|-----|--------|
| `.DS_Store` | macOS | Remove |
| `._*` | macOS | Remove |
| `.Spotlight-V100` | macOS | Remove |
| `Thumbs.db` | Windows | Remove |
| `Desktop.ini` | Windows | Remove |

**Action (fix/full mode):**
```bash
# Remove OS junk files recursively throughout the repository
find . -name ".DS_Store" -delete 2>/dev/null || true
find . -name "._*" -delete 2>/dev/null || true
find . -name "Thumbs.db" -delete 2>/dev/null || true
find . -name "Desktop.ini" -delete 2>/dev/null || true
find . -name ".Spotlight-V100" -type d -exec rm -rf {} + 2>/dev/null || true

echo "OS junk cleanup complete"
```

---

### 17. DOCUMENTATION SUITE

**Check for `/docs/` directory with complete documentation:**

| File | Purpose | Required |
|------|---------|----------|
| `API.md` | API endpoints, authentication, usage examples | If API exists |
| `ARCHITECTURE.md` | System design, components, data flow | Yes |
| `BUILD_COMPILE.md` | Build instructions, compilation steps | Yes |
| `DEPLOYMENT.md` | Deployment procedures, environments | If deployable |
| `DEVELOPMENT.md` | Dev environment setup, contribution guide | Yes |
| `DOCUMENTATION_INDEX.md` | Index linking all docs | Yes |
| `FAQ.md` | Common questions and answers | Recommended |
| `INSTALLATION.md` | Installation steps for end users | Yes |
| `QUICK_START.md` | Quick start guide, 5-minute setup | Yes |
| `TECHSTACK.md` | Technologies used (ONLY location) | Yes |
| `TROUBLESHOOTING.md` | Common issues and solutions | Recommended |
| `WORKFLOW.md` | Development workflow, branching strategy | Recommended |

**Check:**
- [ ] `/docs/` directory exists
- [ ] `DOCUMENTATION_INDEX.md` exists and links to other docs
- [ ] All "Required" docs exist
- [ ] All "Recommended" docs exist (flag as warning if missing)
- [ ] Docs contain actual content (not just templates)

**Action (fix/full mode):**
- Create `/docs/` directory if missing
- Generate missing documentation from templates at `~/.claude/templates/standardization/docs/`
- Create `DOCUMENTATION_INDEX.md` linking all existing docs
- All docs generated automatically - NO manual action required

**Template Location:** `~/.claude/templates/standardization/docs/`

**Available Templates:**
- `API.template.md`
- `ARCHITECTURE.template.md`
- `BUILD_COMPILE.template.md`
- `DEPLOYMENT.template.md`
- `DEVELOPMENT.template.md`
- `DOCUMENTATION_INDEX.template.md`
- `FAQ.template.md`
- `INSTALLATION.template.md`
- `QUICK_START.template.md`
- `TECHSTACK.template.md`
- `TROUBLESHOOTING.template.md`
- `WORKFLOW.template.md`

**Generation Logic:**
1. Read project metadata (package.json, README.md, etc.)
2. Detect project type and tech stack
3. Fill template placeholders with detected values
4. Write to `/docs/` directory
5. Update `DOCUMENTATION_INDEX.md` with links to all docs

**TECHSTACK.md Detection (for /docs/TECHSTACK.md generation):**

1. **Detect Language/Runtime:**
   - `package.json` → Node.js (check `engines.node` for version)
   - `tsconfig.json` → TypeScript
   - `requirements.txt` / `pyproject.toml` → Python
   - `go.mod` → Go
   - `Cargo.toml` → Rust

2. **Detect Frameworks:**
   - Check dependencies in package.json/requirements.txt
   - Common frameworks: React, Vue, Angular, Express, FastAPI, Flask, Gin, etc.

3. **Detect Project Type:**
   - `electron` in dependencies → Desktop Application
   - `next`, `nuxt`, `gatsby` → Web Application
   - `express`, `fastify`, `flask`, `fastapi` → API/Backend
   - Check for `bin` field → CLI Application

4. **Extract from existing files:**
   - Read README.md for tech mentions
   - Parse package.json scripts
   - Check for Docker, CI/CD configs

**NOTE:** TECHSTACK.md belongs ONLY in `/docs/`, NOT at project root.

---

### 18. ELECTRON CONFIGURATION (if Electron project)

**Detection:**
```bash
# Check if project uses Electron
grep -q '"electron"' package.json 2>/dev/null && echo "ELECTRON_PROJECT"
```

**Checks:**

**Sandbox Fix (Linux):**
- [ ] `package.json` scripts include `--no-sandbox` flag for Linux compatibility
- [ ] `start` script has `--no-sandbox`: e.g. `"start": "electron . --no-sandbox"`
- [ ] `dev` script has `--no-sandbox`: e.g. `"dev": "electron . --dev --no-sandbox"`
- [ ] `run-source-linux.sh` includes `sudo sysctl -w kernel.unprivileged_userns_clone=1` OR electron is launched with `--no-sandbox`

**Why this matters:**
Electron apps on Linux crash with `credentials.cc: Permission denied` due to sandbox restrictions on unprivileged user namespaces. The `--no-sandbox` flag or the `kernel.unprivileged_userns_clone=1` sysctl setting is required.

**Dev Mode Protection (package.json scripts only):**
- [ ] `start` script does NOT include `--dev` flag (production mode only)
- [ ] `start` script launches in production mode: `electron . --no-sandbox` (no `--dev`)
- [ ] `dev` script DOES include `--dev` flag (development mode)
- [ ] If `--dev` flag exists, it is ONLY in the `dev` script, never in `start`

**Run-Source Scripts (these ARE dev mode — running unpackaged source):**
- [ ] `run-source-linux.sh` uses `npm run dev` (run-from-source IS dev mode)
- [ ] `run-source-mac.sh` / `run-source-macos.sh` uses `npm run dev`
- [ ] `run-source-windows.bat` uses `npm run dev`

**DevTools Auto-Open (main process):**
- [ ] DevTools do NOT auto-open on launch — even in dev mode
- [ ] `mainWindow.webContents.openDevTools()` is NOT called automatically in the main process
- [ ] DevTools are accessible manually via `Ctrl+Shift+I` (Linux/Windows) or `Cmd+Option+I` (macOS)
- [ ] If a conditional `if (isDev) { openDevTools() }` pattern exists, it should be commented out or removed

**Why this matters:**
DevTools auto-opening on every launch is disruptive for developers and confusing for users who run from source. Developers who need DevTools can open them manually with the keyboard shortcut. Auto-opening DevTools is never the correct default — not even in dev mode.

**Why run-from-source uses dev mode:**
The `start` script in package.json is the production entry point — used by packaged builds and end users. It must NOT include `--dev`. The `dev` script and `run-source-*` scripts are for developers running unpackaged source code, so they SHOULD use dev mode (`--dev` enables live-reload, hot-reloading, etc. — but NOT auto-opened DevTools).

**Correct package.json scripts pattern:**
```json
{
  "scripts": {
    "start": "electron . --no-sandbox",
    "dev": "electron . --dev --no-sandbox",
    "build": "electron-builder",
    ...
  }
}
```

**Correct run-source-linux.sh pattern:**
```bash
# Fix Electron sandbox permission issue on Linux
sudo sysctl -w kernel.unprivileged_userns_clone=1 2>/dev/null || true

# Run the app from source (dev mode - unpackaged)
npm run dev
```

**Incorrect patterns (flag these):**
```json
// BAD: start includes --dev (production entry point must not have dev flag)
"start": "electron . --dev --no-sandbox"

// BAD: no --no-sandbox on Linux
"start": "electron ."
"dev": "electron . --dev"

// BAD: run-source script uses npm start (run-from-source IS dev mode)
npm start  // Should be: npm run dev
```

**Action (fix mode):**
- Add `--no-sandbox` to `start` and `dev` scripts in package.json
- Remove `--dev` from `start` script if present
- Ensure `--dev` is present in the `dev` script
- Ensure `run-source-*.sh` scripts use `npm run dev` (source = dev mode)
- Add `sysctl` sandbox fix to `run-source-linux.sh` if not present

**Action (scan mode):**
- Report missing `--no-sandbox` flags
- Report if `start` script contains `--dev`
- Report if run-source scripts incorrectly use `npm start` instead of `npm run dev`

---

### 19. PORT CONFIGURATION & MANAGEMENT (Electron/Node.js)

**Applies to:** Electron and Node.js projects with dev servers (Vite, webpack, etc.)

#### Step 1: Detect Project Port Architecture

```bash
# Read package.json to get project name and scripts
# Identify dev server port in vite.config.ts or similar config
# Check src/main.cjs or src/main.js for Electron main process port references
# Determine: Vite+Electron (has wait-on, dev server) or pure Electron (direct electron . launch)
```

**Detection checks:**
- [ ] `vite.config.ts` / `vite.config.js` — dev server port
- [ ] `package.json` — `wait-on tcp:XXXXX` port reference
- [ ] `src/main.cjs` / `src/main.js` — `localhost:XXXXX` port reference
- [ ] Project type: Vite+Electron vs pure Electron vs Node.js server

#### Step 2: Generate Random High Ports

Generate 3 random ports between 50000-65000:
- `DEV_SERVER_PORT` — For Vite/webpack dev server (only if project uses one)
- `ELECTRON_DEBUG_PORT` — For Electron remote debugging
- `ELECTRON_INSPECT_PORT` — For Node.js inspector

```bash
# Generate random high ports
shuf -i 50000-65000 -n 3 | sort
```

Verify none are in use:
```bash
ss -tlnp 2>/dev/null | grep -E 'PORT1|PORT2|PORT3' || echo "All ports free"
```

#### Step 3: Update Configuration Files

Update the following files with the new DEV_SERVER_PORT (only if they exist and use a dev server):

1. **vite.config.ts** (or vite.config.js):
   - Find `port:` in server config and update

2. **package.json**:
   - Find `wait-on tcp:XXXXX` and update the port number

3. **src/main.cjs** (or main.js):
   - Find `localhost:XXXXX` and update the port number

#### Step 4: Inject Electron Transparency & GPU Flags in main.js (CRITICAL)

**WHY**: CLI flags like `--enable-transparent-visuals` or `--disable-gpu` only work when launching from source via run scripts. When the app is **packaged** (AppImage, .deb, .dmg, .exe), those CLI flags are gone. The app must handle platform-specific Chromium flags **inside main.js** so it works on ANY computer — source, packaged, any OS.

**IMPORTANT GPU RULES**:
- **NEVER** use `--disable-gpu` — it forces CPU-only software rendering, kills performance, breaks CSS animations
- **DO** use `disable-gpu-compositing` on Linux — prevents transparency artifacts without disabling the full GPU pipeline
- **DO** use `enable-transparent-visuals` on Linux — required for transparent BrowserWindow on X11/Wayland

**Find the Electron main process file** (`src/main.js`, `src/main.cjs`, `electron/main.js`, etc.) and inject this block **BEFORE** the `app.whenReady()` or `app.on('ready')` call — these switches must be set before the app initializes:

```javascript
// ── Platform-specific Chromium flags ──
// Must be set BEFORE app.ready — works in source AND packaged builds.
if (process.platform === 'linux') {
  // Required for transparent BrowserWindow on Linux compositors (X11/Wayland)
  app.commandLine.appendSwitch('enable-transparent-visuals');
  // Prevents transparency artifacts on some Linux DEs without disabling full GPU
  app.commandLine.appendSwitch('disable-gpu-compositing');
  // Electron sandbox fix — prevents "credentials.cc: Permission denied" crash on Linux
  // when kernel.unprivileged_userns_clone=0 (common on Ubuntu, Debian, Fedora)
  app.commandLine.appendSwitch('no-sandbox');
}
```

**DO NOT** put these flags in:
- `package.json` scripts (doesn't work in packaged builds)
- Run scripts only (doesn't work in packaged builds)
- `BrowserWindow` options (these are Chromium-level, not window-level)

**DO NOT** add any transparency-related or sandbox CLI flags to the run scripts as the sole fix — main.js handles it universally. Run scripts may ALSO include `--no-sandbox` as a belt-and-suspenders approach, but main.js is the authoritative source.

**Checks:**
- [ ] Electron main process file detected
- [ ] `enable-transparent-visuals` switch present in main.js (Linux block)
- [ ] `disable-gpu-compositing` switch present in main.js (Linux block)
- [ ] `no-sandbox` switch present in main.js (Linux block)
- [ ] Switches are set BEFORE `app.whenReady()` / `app.on('ready')`
- [ ] No `--disable-gpu` anywhere (forbidden)

**Action (fix/full mode):**
- **EXECUTE:** Detect Electron main process file location
- **EXECUTE:** Inject platform-specific Chromium flags before app.ready
- **EXECUTE:** Remove any `--disable-gpu` flags found anywhere in the project

**Action (scan mode):**
- Report if transparency/GPU flags are missing from main.js
- Report if `--disable-gpu` is found anywhere
- Report main.js file location

#### GPU & Transparency Flag Reference

**NEVER use these in CLI flags or run scripts:**
- `--disable-gpu` — Forces software rendering, kills performance on machines with working GPUs
- `--enable-transparent-visuals` — Only works from CLI, not in packaged builds

**ALWAYS inject these in main.js (before app.ready):**
```javascript
if (process.platform === 'linux') {
  app.commandLine.appendSwitch('enable-transparent-visuals');
  app.commandLine.appendSwitch('disable-gpu-compositing');
}
```

**Why this matters:**
- **Source launch** (`npm start`, `./run-source-linux.sh`): CLI flags work, but main.js handles it already
- **Packaged build** (AppImage, .deb, .dmg, .exe): CLI flags are **gone** — only main.js flags survive
- The app must work on **any computer** that downloads it, not just the developer's machine

#### Enhanced Three-Layer Electron Sandbox Defense

**The Problem:** Electron on Linux crashes with `credentials.cc: Permission denied` when `kernel.unprivileged_userns_clone` is disabled (set to 0). This is the default on many Linux distributions including Ubuntu 24.04+, Debian, and Fedora hardened configs.

**Layer 1 — main.js (CRITICAL — works in packaged builds):**
```javascript
if (process.platform === 'linux') {
  app.commandLine.appendSwitch('no-sandbox');
}
```
Injected in Step 4 alongside transparency flags. Ensures packaged builds work on ANY Linux machine.

**Layer 2 — Run scripts (belt-and-suspenders for source runs):**
The Linux run script includes `--no-sandbox` in the `npx electron .` launch command AND the `fix_linux_sandbox()` function:
```bash
fix_linux_sandbox() {
    local current=$(cat /proc/sys/kernel/unprivileged_userns_clone 2>/dev/null || echo "1")
    if [ "$current" = "0" ]; then
        echo "Enabling unprivileged user namespaces for Electron..."
        sudo sysctl -w kernel.unprivileged_userns_clone=1 2>/dev/null || true
    fi
}
```

**Layer 3 — package.json scripts:**
```json
"start": "electron . --no-sandbox",
"dev": "electron . --dev --no-sandbox"
```

**Why all three layers:**
- **main.js**: Only layer that survives packaging — authoritative fix for end users
- **Run scripts**: Provides sysctl fix + `--no-sandbox` for developers running from source
- **package.json**: Covers `npm start` / `npm run dev` usage during development

**Checks:**
- [ ] Ports generated and assigned (if Electron/Vite project)
- [ ] Config files updated with new ports
- [ ] Transparency/GPU flags in main.js
- [ ] Three-layer sandbox defense complete
- [ ] No `--disable-gpu` anywhere in the project

---

## REPORT FORMAT

### Version Management (Advanced)
| Check | Status | Notes |
|-------|--------|-------|
| Version folders detected | ✅/❌ | Number of version folders found |
| Highest version identified | ✅/❌ | Version selected as current (1.0.0) |
| Lower versions moved to legacy/ | ✅/❌ | Legacy versions properly organized |
| Archives renamed by timestamp | ✅/❌ | Archives follow YYYYMMDD_HHMMSS.zip format |
| Legacy versions audited | ✅/❌ | Compliance checked on each legacy version |
| Version set to 1.0.0 | ✅/❌ | Production version ready |

### Port Configuration & Management
| Check | Status | Notes |
|-------|--------|-------|
| Random ports generated | ✅/❌/N/A | 50000-65000 range |
| DEV_SERVER_PORT assigned | ✅/❌/N/A | Vite/webpack dev server |
| ELECTRON_DEBUG_PORT assigned | ✅/❌/N/A | Remote debugging |
| ELECTRON_INSPECT_PORT assigned | ✅/❌/N/A | Node.js inspector |
| vite.config updated | ✅/❌/N/A | Port in server config |
| package.json wait-on updated | ✅/❌/N/A | tcp:PORT reference |
| main.cjs/main.js port updated | ✅/❌/N/A | localhost:PORT reference |
| All ports verified free | ✅/❌ | No conflicts detected |

### Electron Configuration
| Check | Status | Notes |
|-------|--------|-------|
| --no-sandbox in start | ✅/❌/N/A | Required for Linux |
| --no-sandbox in dev | ✅/❌/N/A | Required for Linux |
| start is production (no --dev) | ✅/❌ | start = production entry point |
| dev script has --dev | ✅/❌ | dev = development entry point |
| run-source uses npm run dev | ✅/❌ | run-from-source IS dev mode |
| DevTools NOT auto-opening | ✅/❌ | Manual only via Ctrl+Shift+I |
| sysctl sandbox fix in run script | ✅/❌ | kernel.unprivileged_userns_clone=1 |

### Electron GPU/Transparency & Sandbox (main.js)
| Check | Status | Notes |
|-------|--------|-------|
| main.js file detected | ✅/❌/N/A | Location of Electron main process |
| enable-transparent-visuals in main.js | ✅/❌/N/A | Linux transparency support |
| disable-gpu-compositing in main.js | ✅/❌/N/A | Linux artifact prevention |
| no-sandbox in main.js | ✅/❌/N/A | Linux sandbox crash fix |
| Flags before app.ready | ✅/❌/N/A | Must be set before initialization |
| No --disable-gpu found | ✅/❌ | Forbidden flag check |
| Three-layer sandbox defense | ✅/❌/N/A | main.js + run scripts + package.json |

Generate compliance report:

```
╔══════════════════════════════════════════════════════════════╗
║           REPOSITORY COMPLIANCE AUDIT REPORT                 ║
╠══════════════════════════════════════════════════════════════╣
║ Project: {name}                                              ║
║ Path: {path}                                                 ║
║ Tech Stack: {detected_stack}                                 ║
║ Mode: {scan|fix|full}                                        ║
╠══════════════════════════════════════════════════════════════╣
║ COMPLIANCE SCORE: {passed}/{total} ({percentage}%)           ║
╠══════════════════════════════════════════════════════════════╣

## Results by Category

### Structure
| Check | Status | Notes |
|-------|--------|-------|
| No empty folders | ✅/❌ | {details} |
| Archive folder exists | ✅/❌ | {details} |
| Has timestamped backup | ✅/❌ | {details} |
| resources/icons exists | ✅/❌ | {details} |
| Has app icon | ✅/❌/⚠️ | {details} |
| Standard resources/ folder | ✅/❌ | No build_resources/, _resources/, etc. |
| build_resources renamed | ✅/❌/N/A | Renamed to resources/ if existed |

### AI Instructions
| Check | Status | Notes |
|-------|--------|-------|
| CLAUDE.md exists | ✅/❌ | {details} |
| AGENTS.md exists | ✅/❌ | {details} |
| Files are synced | ✅/❌ | {details} |

### Run Scripts
| Check | Status | Notes |
|-------|--------|-------|
| run-source-linux.sh | ✅/❌ | {details} |
| run-source-mac.sh | ✅/❌ | {details} |
| run-source-windows.bat | ✅/❌ | {details} |
| Scripts executable | ✅/❌ | {details} |

### Metadata
| Check | Status | Notes |
|-------|--------|-------|
| Author correct | ✅/❌ | {current_value} |
| GitHub URL correct | ✅/❌ | {current_value} |
| License present | ✅/❌ | {details} |
| Version present | ✅/❌ | {current_version} |

### Standard Files
| File | Status |
|------|--------|
| README.md | ✅/❌ |
| CHANGELOG.md | ✅/❌ |
| LICENSE | ✅/❌ |
| .gitignore | ✅/❌ |
| .editorconfig | ✅/❌ |
| .env.example | ✅/❌/N/A |

### Project Structure & Version Organization
| Check | Status | Notes |
|-------|--------|-------|
| No version folders at root | ✅/❌ | v0.0.1/, v1.0.0/, etc. |
| Source code at root level | ✅/❌ | src/, package.json at root |
| Legacy versions in legacy/ | ✅/❌/N/A | {details} |
| legacy/ is gitignored | ✅/❌/N/A | {details} |
| archive/ is gitignored | ✅/❌ | {details} |
| Versions properly organized | ✅/❌ | Highest at root (1.0.0), lower in legacy/ |
| Archives renamed by timestamp | ✅/❌ | YYYYMMDD_HHMMSS.zip format |
| Legacy versions audited | ✅/❌ | Compliance checked on each legacy version |

### .gitignore Completeness
| Check | Status | Notes |
|-------|--------|-------|
| .gitignore exists | ✅/❌ | {details} |
| Dependencies excluded | ✅/❌ | node_modules/, venv/, etc. |
| Build outputs excluded | ✅/❌ | dist/, build/, release/ |
| Secrets excluded | ✅/❌ | .env, .env.local, etc. |
| OS metadata excluded | ✅/❌ | .DS_Store, Thumbs.db |
| archive/ excluded | ✅/❌ | Local backups |
| legacy/ excluded | ✅/❌ | Legacy versions |
| Stack-specific patterns | ✅/❌ | {missing patterns} |

### VERSION_MAP.md
| Check | Status | Notes |
|-------|--------|-------|
| VERSION_MAP.md exists | ✅/❌ | {details} |
| Active version marked | ✅/❌ | {current active} |
| Paths match structure | ✅/❌ | {mismatches} |

### Stray & Duplicate Files
| Check | Status | Notes |
|-------|--------|-------|
| No case duplicates | ✅/❌ | changelog.md, readme.md, etc. |
| No docs-only at root | ✅/❌ | techstack.md, TECHSTACK.md |

### OS Junk Files
| Check | Status | Notes |
|-------|--------|-------|
| No .DS_Store files | ✅/❌ | macOS metadata files |
| No Thumbs.db files | ✅/❌ | Windows metadata files |
| No ._ files | ✅/❌ | macOS resource forks |

### Documentation Suite (/docs/)
| File | Status | Notes |
|------|--------|-------|
| /docs/ directory | ✅/❌ | {details} |
| DOCUMENTATION_INDEX.md | ✅/❌ | Links to {count} docs |
| ARCHITECTURE.md | ✅/❌ | Required |
| BUILD_COMPILE.md | ✅/❌ | Required |
| DEVELOPMENT.md | ✅/❌ | Required |
| INSTALLATION.md | ✅/❌ | Required |
| QUICK_START.md | ✅/❌ | Required |
| TECHSTACK.md | ✅/❌ | Required |
| API.md | ✅/❌/N/A | If API exists |
| DEPLOYMENT.md | ✅/❌/N/A | If deployable |
| FAQ.md | ✅/⚠️ | Recommended |
| TROUBLESHOOTING.md | ✅/⚠️ | Recommended |
| WORKFLOW.md | ✅/⚠️ | Recommended |

**Documentation Score:** {present}/{total} ({percentage}%)

╠══════════════════════════════════════════════════════════════╣
║ VERSION ORGANIZATION SUMMARY                                ║
╠══════════════════════════════════════════════════════════════╣
| Version | Location | Status | Notes |
|---------|----------|--------|-------|
| 1.0.0 | / (root) | 🟢 ACTIVE | Production-ready version |
| {legacy_versions} | legacy/ | 🟡 ARCHIVED | Moved from root |

╠══════════════════════════════════════════════════════════════╣
║ ACTIONS TAKEN (fix/full mode only)                          ║
╠══════════════════════════════════════════════════════════════╣
{list of all changes made - ZERO manual actions required}

**VERSION MANAGEMENT ACTIONS:**
{version_reorganization_details}

**STANDARD FIXES:**
{standard_fixes_details}

╚══════════════════════════════════════════════════════════════╝
```

---

### FINAL VERIFICATION CHECKLIST (fix/full mode)

**BEFORE COMPLETING AUDIT, VERIFY:**

```bash
echo "=== FINAL VERIFICATION ===" && echo "" && \
echo "CRITICAL FILES (MUST exist):" && \
for file in VERSION_MAP.md .editorconfig LICENSE .gitignore; do
  if [ -f "$file" ]; then echo "  ✓ $file"; else echo "  ✗ MISSING: $file"; fi
done && \
echo "" && \
echo "PLATFORM-SPECIFIC FILES (MUST exist per tech stack):" && \
if [ -f "package.json" ]; then
  [ -f ".nvmrc" ] && echo "  ✓ .nvmrc" || echo "  ✗ MISSING: .nvmrc"
  [ -f "AGENTS.md" ] && echo "  ✓ AGENTS.md" || echo "  ✗ MISSING: AGENTS.md"
fi && \
if [ -f "requirements.txt" ] || [ -f "pyproject.toml" ]; then
  [ -f ".python-version" ] && echo "  ✓ .python-version" || echo "  ✗ MISSING: .python-version"
  [ -f "AGENTS.md" ] && echo "  ✓ AGENTS.md" || echo "  ✗ MISSING: AGENTS.md"
fi && \
echo "" && \
echo "RUN SCRIPTS (ALL 3 platforms MUST exist):" && \
for script in run-source-linux.sh run-source-mac.sh run-source-windows.bat; do
  if [ -f "$script" ]; then echo "  ✓ $script"; else echo "  ✗ MISSING: $script"; fi
done && \
echo "" && \
echo "DIRECTORIES:" && \
for dir in archive docs resources/icons tests legacy; do
  if [ -d "$dir" ]; then echo "  ✓ $dir/"; else echo "  ✗ MISSING: $dir/"; fi
done && \
echo "" && \
echo "If any items show ✗ MISSING, CREATE THEM NOW before completing the audit."
```

**REMINDER:** There is NO such thing as "optional" or "recommended" in fix/full mode. If a file is missing, CREATE IT.

---

## TEMPLATES

Use templates from `~/.claude/templates/standardization/` for generating files.

### run-source-linux.sh Template (Full Port Management)

**For Electron projects**, use the full portfix template with port management, zombie cleanup, and sandbox fix:

```bash
#!/bin/bash
#
# {{PROJECT_NAME}} - Linux Source Runner
# Clean start script with port management
#

set -e

# ============================================
# PORT CONFIGURATION (Random High Ports)
# ============================================
ELECTRON_DEBUG_PORT={{ELECTRON_DEBUG_PORT}}
ELECTRON_INSPECT_PORT={{ELECTRON_INSPECT_PORT}}
ELECTRON_PORT={{ELECTRON_PORT}}

# ============================================
# COLORS
# ============================================
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m' # No Color

# ============================================
# FUNCTIONS
# ============================================

print_header() {
    echo -e "${CYAN}"
    echo "╔═══════════════════════════════════════════════════════════╗"
    echo "║          {{PROJECT_NAME}} - Linux Source Runner          ║"
    echo "╚═══════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

check_and_kill_port() {
    local port=$1
    local name=$2
    local pid=$(lsof -ti :$port 2>/dev/null || true)

    if [ -n "$pid" ]; then
        echo -e "${YELLOW}[CLEANUP]${NC} Killing process on port $port ($name) - PID: $pid"
        kill -9 $pid 2>/dev/null || true
        sleep 0.5
    fi
}

kill_zombie_electrons() {
    echo -e "${BLUE}[CLEANUP]${NC} Checking for orphaned Electron processes..."

    # Kill any existing project electron processes
    local pids=$(pgrep -f "electron.*$(basename $(pwd))" 2>/dev/null || true)
    if [ -n "$pids" ]; then
        echo -e "${YELLOW}[CLEANUP]${NC} Killing orphaned Electron processes: $pids"
        echo "$pids" | xargs -r kill -9 2>/dev/null || true
        sleep 1
    fi

    # Also check for generic electron processes in this directory
    local dir_pids=$(pgrep -f "electron $(pwd)" 2>/dev/null || true)
    if [ -n "$dir_pids" ]; then
        echo -e "${YELLOW}[CLEANUP]${NC} Killing Electron processes in project dir: $dir_pids"
        echo "$dir_pids" | xargs -r kill -9 2>/dev/null || true
        sleep 1
    fi

    # Kill vite processes for this project port (if applicable)
    local vite_pids=$(pgrep -f "vite.*$ELECTRON_PORT" 2>/dev/null || true)
    if [ -n "$vite_pids" ]; then
        echo -e "${YELLOW}[CLEANUP]${NC} Killing Vite processes: $vite_pids"
        echo "$vite_pids" | xargs -r kill -9 2>/dev/null || true
        sleep 1
    fi
}

check_dependencies() {
    echo -e "${BLUE}[CHECK]${NC} Verifying dependencies..."

    # Check Node.js
    if ! command -v node &> /dev/null; then
        echo -e "${RED}[ERROR]${NC} Node.js is not installed!"
        exit 1
    fi
    echo -e "${GREEN}[OK]${NC} Node.js $(node --version)"

    # Check npm
    if ! command -v npm &> /dev/null; then
        echo -e "${RED}[ERROR]${NC} npm is not installed!"
        exit 1
    fi
    echo -e "${GREEN}[OK]${NC} npm $(npm --version)"

    # Check Python3 (if project uses Python backend)
    if ! command -v python3 &> /dev/null; then
        echo -e "${YELLOW}[WARN]${NC} Python3 not found - some features may not work"
    else
        echo -e "${GREEN}[OK]${NC} Python3 $(python3 --version 2>&1 | awk '{print $2}')"
    fi

    # Check if node_modules exists
    if [ ! -d "node_modules" ]; then
        echo -e "${YELLOW}[SETUP]${NC} Installing dependencies..."
        npm install
    fi
}

fix_linux_sandbox() {
    # Fix Electron sandbox issue on Linux
    echo -e "${BLUE}[FIX]${NC} Checking Linux sandbox configuration..."

    local current=$(cat /proc/sys/kernel/unprivileged_userns_clone 2>/dev/null || echo "1")
    if [ "$current" = "0" ]; then
        echo -e "${YELLOW}[FIX]${NC} Enabling unprivileged user namespaces for Electron..."
        echo "1234" | sudo -S sysctl -w kernel.unprivileged_userns_clone=1 2>/dev/null || true
    fi
    echo -e "${GREEN}[OK]${NC} Sandbox configuration ready"
}

# ============================================
# MAIN EXECUTION
# ============================================

cd "$(dirname "$0")"

print_header

echo -e "${BLUE}[INFO]${NC} Working directory: $(pwd)"
echo -e "${BLUE}[INFO]${NC} Configured ports:"
echo "  - Electron Debug:   $ELECTRON_DEBUG_PORT"
echo "  - Electron Inspect: $ELECTRON_INSPECT_PORT"
echo "  - Electron Fallback: $ELECTRON_PORT"
echo ""

# Cleanup phase
echo -e "${CYAN}━━━ CLEANUP PHASE ━━━${NC}"
kill_zombie_electrons
check_and_kill_port $ELECTRON_DEBUG_PORT "Electron Debug"
check_and_kill_port $ELECTRON_INSPECT_PORT "Electron Inspect"
check_and_kill_port $ELECTRON_PORT "Electron Fallback"
echo ""

# Verification phase
echo -e "${CYAN}━━━ VERIFICATION PHASE ━━━${NC}"
check_dependencies
fix_linux_sandbox
echo ""

# Launch phase
echo -e "${CYAN}━━━ LAUNCH PHASE ━━━${NC}"
echo -e "${GREEN}[START]${NC} Launching {{PROJECT_NAME}}..."
echo -e "${BLUE}[NOTE]${NC} Transparency/GPU flags handled in main.js (works in packaged builds too)"
echo ""

# Export ports as environment variables
export ELECTRON_DEBUG_PORT=$ELECTRON_DEBUG_PORT
export ELECTRON_INSPECT_PORT=$ELECTRON_INSPECT_PORT
export ELECTRON_PORT=$ELECTRON_PORT

# Set Electron flags for Linux
export ELECTRON_FORCE_WINDOW_MENU_BAR=1
export ELECTRON_TRASH=gio

# Check for --dev flag
if [ "$1" = "--dev" ] || [ "$1" = "-d" ]; then
    echo -e "${MAGENTA}[MODE]${NC} Development mode with DevTools"
    NODE_ENV=development npx electron . --no-sandbox --remote-debugging-port=$ELECTRON_DEBUG_PORT --inspect=$ELECTRON_INSPECT_PORT
else
    echo -e "${GREEN}[MODE]${NC} Standard mode"
    npx electron . --no-sandbox
fi
```

**For non-Electron projects**, use the simplified template:

```bash
#!/bin/bash
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== Running {PROJECT_NAME} from source (Linux) ==="

if [ -f "package.json" ]; then
    [ ! -d "node_modules" ] && npm install
    npm run dev 2>/dev/null || npm run start 2>/dev/null || npm start
elif [ -f "requirements.txt" ] || [ -f "pyproject.toml" ]; then
    [ ! -d "venv" ] && python3 -m venv venv
    source venv/bin/activate
    [ -f "requirements.txt" ] && pip install -r requirements.txt -q
    python src/main.py 2>/dev/null || python main.py
elif [ -f "go.mod" ]; then
    go run ./cmd/... 2>/dev/null || go run .
elif [ -f "Cargo.toml" ]; then
    cargo run
fi
```

### run-source-mac.sh Template (Full Port Management — Electron)

```bash
#!/bin/bash
#
# {{PROJECT_NAME}} - macOS Source Runner
# Clean start script with port management
#

set -e

# ============================================
# PORT CONFIGURATION (Random High Ports)
# ============================================
ELECTRON_DEBUG_PORT={{ELECTRON_DEBUG_PORT}}
ELECTRON_INSPECT_PORT={{ELECTRON_INSPECT_PORT}}
ELECTRON_PORT={{ELECTRON_PORT}}

# ============================================
# COLORS
# ============================================
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m' # No Color

# ============================================
# FUNCTIONS
# ============================================

print_header() {
    echo -e "${CYAN}"
    echo "╔═══════════════════════════════════════════════════════════╗"
    echo "║          {{PROJECT_NAME}} - macOS Source Runner          ║"
    echo "╚═══════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

check_and_kill_port() {
    local port=$1
    local name=$2
    local pid=$(lsof -ti :$port 2>/dev/null || true)

    if [ -n "$pid" ]; then
        echo -e "${YELLOW}[CLEANUP]${NC} Killing process on port $port ($name) - PID: $pid"
        kill -9 $pid 2>/dev/null || true
        sleep 0.5
    fi
}

kill_zombie_electrons() {
    echo -e "${BLUE}[CLEANUP]${NC} Checking for orphaned Electron processes..."

    # Kill any existing project electron processes
    local pids=$(pgrep -f "electron.*$(basename $(pwd))" 2>/dev/null || true)
    if [ -n "$pids" ]; then
        echo -e "${YELLOW}[CLEANUP]${NC} Killing orphaned Electron processes: $pids"
        echo "$pids" | xargs kill -9 2>/dev/null || true
        sleep 1
    fi
}

check_dependencies() {
    echo -e "${BLUE}[CHECK]${NC} Verifying dependencies..."

    # Check Node.js
    if ! command -v node &> /dev/null; then
        echo -e "${RED}[ERROR]${NC} Node.js is not installed!"
        echo "  Install from: https://nodejs.org or use 'brew install node'"
        exit 1
    fi
    echo -e "${GREEN}[OK]${NC} Node.js $(node --version)"

    # Check npm
    if ! command -v npm &> /dev/null; then
        echo -e "${RED}[ERROR]${NC} npm is not installed!"
        exit 1
    fi
    echo -e "${GREEN}[OK]${NC} npm $(npm --version)"

    # Check Python3 (if project uses Python backend)
    if ! command -v python3 &> /dev/null; then
        echo -e "${YELLOW}[WARN]${NC} Python3 not found - some features may not work"
    else
        echo -e "${GREEN}[OK]${NC} Python3 $(python3 --version 2>&1 | awk '{print $2}')"
    fi

    # Check if node_modules exists
    if [ ! -d "node_modules" ]; then
        echo -e "${YELLOW}[SETUP]${NC} Installing dependencies..."
        npm install
    fi
}

# ============================================
# MAIN EXECUTION
# ============================================

cd "$(dirname "$0")"

print_header

echo -e "${BLUE}[INFO]${NC} Working directory: $(pwd)"
echo -e "${BLUE}[INFO]${NC} Configured ports:"
echo "  - Electron Debug:   $ELECTRON_DEBUG_PORT"
echo "  - Electron Inspect: $ELECTRON_INSPECT_PORT"
echo "  - Electron Fallback: $ELECTRON_PORT"
echo ""

# Cleanup phase
echo -e "${CYAN}━━━ CLEANUP PHASE ━━━${NC}"
kill_zombie_electrons
check_and_kill_port $ELECTRON_DEBUG_PORT "Electron Debug"
check_and_kill_port $ELECTRON_INSPECT_PORT "Electron Inspect"
check_and_kill_port $ELECTRON_PORT "Electron Fallback"
echo ""

# Verification phase
echo -e "${CYAN}━━━ VERIFICATION PHASE ━━━${NC}"
check_dependencies
echo ""

# Launch phase
echo -e "${CYAN}━━━ LAUNCH PHASE ━━━${NC}"
echo -e "${GREEN}[START]${NC} Launching {{PROJECT_NAME}}..."
echo ""

# Export ports as environment variables
export ELECTRON_DEBUG_PORT=$ELECTRON_DEBUG_PORT
export ELECTRON_INSPECT_PORT=$ELECTRON_INSPECT_PORT
export ELECTRON_PORT=$ELECTRON_PORT

# Check for --dev flag
if [ "$1" = "--dev" ] || [ "$1" = "-d" ]; then
    echo -e "${MAGENTA}[MODE]${NC} Development mode with DevTools"
    NODE_ENV=development npx electron . --remote-debugging-port=$ELECTRON_DEBUG_PORT --inspect=$ELECTRON_INSPECT_PORT
else
    echo -e "${GREEN}[MODE]${NC} Standard mode"
    npx electron .
fi
```

### run-source-windows.bat Template (Full Port Management — Electron)

```batch
@echo off
setlocal enabledelayedexpansion

REM ============================================
REM {{PROJECT_NAME}} - Windows Source Runner
REM Clean start script with port management
REM ============================================

REM ============================================
REM PORT CONFIGURATION (Random High Ports)
REM ============================================
set ELECTRON_DEBUG_PORT={{ELECTRON_DEBUG_PORT}}
set ELECTRON_INSPECT_PORT={{ELECTRON_INSPECT_PORT}}
set ELECTRON_PORT={{ELECTRON_PORT}}

REM ============================================
REM COLORS (Windows 10+ ANSI support)
REM ============================================
for /F %%a in ('echo prompt $E ^| cmd') do set "ESC=%%a"
set "RED=%ESC%[91m"
set "GREEN=%ESC%[92m"
set "YELLOW=%ESC%[93m"
set "BLUE=%ESC%[94m"
set "CYAN=%ESC%[96m"
set "MAGENTA=%ESC%[95m"
set "NC=%ESC%[0m"

REM ============================================
REM HEADER
REM ============================================
echo %CYAN%
echo ╔═══════════════════════════════════════════════════════════╗
echo ║        {{PROJECT_NAME}} - Windows Source Runner          ║
echo ╚═══════════════════════════════════════════════════════════╝
echo %NC%

echo %BLUE%[INFO]%NC% Working directory: %CD%
echo %BLUE%[INFO]%NC% Configured ports:
echo   - Electron Debug:   %ELECTRON_DEBUG_PORT%
echo   - Electron Inspect: %ELECTRON_INSPECT_PORT%
echo   - Electron Fallback: %ELECTRON_PORT%
echo.

REM ============================================
REM CLEANUP PHASE
REM ============================================
echo %CYAN%━━━ CLEANUP PHASE ━━━%NC%
echo %BLUE%[CLEANUP]%NC% Killing processes on configured ports...

REM Kill processes on ports
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":%ELECTRON_DEBUG_PORT%" 2^>nul') do (
    echo %YELLOW%[CLEANUP]%NC% Killing PID %%a on port %ELECTRON_DEBUG_PORT%
    taskkill /F /PID %%a 2>nul
)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":%ELECTRON_INSPECT_PORT%" 2^>nul') do (
    echo %YELLOW%[CLEANUP]%NC% Killing PID %%a on port %ELECTRON_INSPECT_PORT%
    taskkill /F /PID %%a 2>nul
)

REM Kill existing electron processes
taskkill /F /IM electron.exe 2>nul
echo.

REM ============================================
REM VERIFICATION PHASE
REM ============================================
echo %CYAN%━━━ VERIFICATION PHASE ━━━%NC%
echo %BLUE%[CHECK]%NC% Verifying dependencies...

REM Check Node.js
where node >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo %RED%[ERROR]%NC% Node.js is not installed!
    echo   Install from: https://nodejs.org
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('node --version') do echo %GREEN%[OK]%NC% Node.js %%i

REM Check npm
where npm >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo %RED%[ERROR]%NC% npm is not installed!
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('npm --version') do echo %GREEN%[OK]%NC% npm %%i

REM Check Python
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo %YELLOW%[WARN]%NC% Python not found - some features may not work
) else (
    for /f "tokens=*" %%i in ('python --version 2^>^&1') do echo %GREEN%[OK]%NC% %%i
)

REM Check if node_modules exists
if not exist "node_modules" (
    echo %YELLOW%[SETUP]%NC% Installing dependencies...
    call npm install
)
echo.

REM ============================================
REM LAUNCH PHASE
REM ============================================
echo %CYAN%━━━ LAUNCH PHASE ━━━%NC%
echo %GREEN%[START]%NC% Launching {{PROJECT_NAME}}...
echo.

REM Check for --dev flag
if "%1"=="--dev" goto devmode
if "%1"=="-d" goto devmode

echo %GREEN%[MODE]%NC% Standard mode
call npx electron .
goto end

:devmode
echo %MAGENTA%[MODE]%NC% Development mode with DevTools
set NODE_ENV=development
call npx electron . --remote-debugging-port=%ELECTRON_DEBUG_PORT% --inspect=%ELECTRON_INSPECT_PORT%

:end
endlocal
```

### CLAUDE.md Template
```markdown
# Project: {PROJECT_NAME}

## Overview
{Extract from README or package.json description}

## Tech Stack
{Detected technologies}

## Development Commands
- Install: `{install_cmd}`
- Run: `{run_cmd}`
- Build: `{build_cmd}`
- Test: `{test_cmd}`

## Key Files
- Entry: `{entry_file}`
- Config: `{config_files}`

## Notes
{Project-specific notes}
```

---

## EXECUTION

**CRITICAL: In fix/full mode, EXECUTE ALL FIXES AUTOMATICALLY. DO NOT JUST REPORT.**

1. Parse mode from arguments (default: scan)
   - `scan`: Report only, NO changes
   - `fix`: Auto-fix safe issues only (files, folders, gitignore)
   - `full`: Fix ALL issues including version reorganization

2. Detect tech stack (Node.js, Python, Go, Rust, Electron, Shell)

3. Run all checks and COLLECT ALL ISSUES

4. **VERSION DETECTION & MANAGEMENT (fix/full mode):**
   - Detect all version folders (v0.0.1/, v1.0.0/, OhSint_v0.0.1/, etc.)
   - Detect named version folders (app_v1/, project_v2/, etc.)
   - **EXECUTE: Flatten version folder to root if source code not at root**
   - **EXECUTE: Move version folder contents to repository root**
   - **EXECUTE: Remove empty version folder after flattening**
   - **EXECUTE: Update all path references**
   - **EXECUTE: Update VERSION_MAP.md to reflect 1.0.0 at root**

5. **PORT CONFIGURATION & ELECTRON OPTIMIZATION (fix/full mode, Electron/Node.js):**
   - **EXECUTE:** Detect project port architecture (Vite, webpack, pure Electron)
   - **EXECUTE:** Generate 3 random high ports (50000-65000)
   - **EXECUTE:** Verify all generated ports are free
   - **EXECUTE:** Update vite.config.ts/js with new dev server port
   - **EXECUTE:** Update package.json wait-on tcp port
   - **EXECUTE:** Update main.cjs/main.js localhost port
   - **EXECUTE:** Inject Chromium transparency/GPU flags into main.js (before app.ready)
   - **EXECUTE:** Inject no-sandbox switch into main.js for Linux
   - **EXECUTE:** Remove any forbidden --disable-gpu flags
   - **EXECUTE:** Verify three-layer sandbox defense (main.js + run scripts + package.json)

6. **STANDARD FIXES (fix/full mode) - EXECUTE EACH AUTOMATICALLY:**

   **A. Directory Structure:**
   - **EXECUTE:** Create `archive/` directory with .gitkeep
   - **EXECUTE:** Create `resources/icons/` directory with .gitkeep
   - **EXECUTE:** Create `docs/` directory with .gitkeep
   - **EXECUTE:** Rename `build_resources/` → `resources/` if exists
   - **EXECUTE:** Add .gitkeep to protected empty folders
   - **EXECUTE:** Remove non-protected empty folders

   **B. File Creation:**
   - **EXECUTE:** Create `AGENTS.md` (copy from CLAUDE.md)
   - **EXECUTE:** Create `run-source-linux.sh` from template
   - **EXECUTE:** Create `run-source-mac.sh` from template
   - **EXECUTE:** Create `run-source-windows.bat` from template
   - **EXECUTE:** Create `README.md` from template if missing
   - **EXECUTE:** Create `LICENSE` (MIT) from template if missing
   - **EXECUTE:** Create `CHANGELOG.md` from template if missing
   - **EXECUTE:** Create `.editorconfig` from template if missing
   - **EXECUTE:** Create `.nvmrc` for Node.js projects
   - **EXECUTE:** Create `.python-version` for Python projects
   - **EXECUTE:** Create `VERSION_MAP.md` from detected structure

   **C. File Cleanup:**
   - **EXECUTE:** Move ALL stray files to AI-Pre-Trash
   - **EXECUTE:** Remove ALL OS junk files (.DS_Store, Thumbs.db, Desktop.ini, ._*)
   - **EXECUTE:** `chmod +x` all .sh scripts

   **D. Configuration Updates:**
   - **EXECUTE:** Update .gitignore with missing patterns (archive/, legacy/, etc.)
   - **EXECUTE:** Update package.json author/GitHub metadata to sanchez314c
   - **EXECUTE:** Update package.json build.resources: "build" → "resources"
   - **EXECUTE:** Add --no-sandbox to Electron start/dev scripts
   - **EXECUTE:** Remove --dev from start script (keep in dev script only)

   **E. Documentation Generation:**
   - **EXECUTE:** Generate ALL missing /docs/ files from templates
   - **EXECUTE:** Create DOCUMENTATION_INDEX.md linking all docs

6. **GENERATE TIMESTAMPED BACKUP:**
   - **EXECUTE:** Create archive/{TIMESTAMP}.tar.gz before any destructive changes

7. Generate comprehensive report with ACTIONS TAKEN section

8. **FINAL VERIFICATION - Create any missing "optional" files**
   - **EXECUTE:** Run final verification checklist
   - **EXECUTE:** Create AGENTS.md if still missing (from project metadata)
   - **EXECUTE:** Create .nvmrc if still missing (default to latest LTS — currently 24)
   - **EXECUTE:** Create .python-version if still missing (default to 3.11)
   - **EXECUTE:** Create any missing run-source scripts
   - **REPEAT:** Until ALL required files exist

9. Output summary

**IMPORTANT:** In fix/full mode, EVERYTHING is automated. EXECUTE ALL FIXES. Do NOT leave the repository in a non-compliant state.

**AUTOMATED FIX EXECUTION ORDER:**
```
1. CREATE BACKUP (archive/{TIMESTAMP}.tar.gz)
2. FLATTEN VERSION STRUCTURE (if needed)
3. CREATE DIRECTORIES (archive/, docs/, resources/icons/)
3.5. PORT GENERATION & ELECTRON OPTIMIZATION (generate ports, update configs, inject main.js flags)
4. CONSOLIDATE ASSETS (assets/ → resources/, build_resources/ → resources/)
5. CREATE FILES (AGENTS.md, run scripts with port management, docs, etc.)
6. CLEANUP (stray files, OS junk)
7. UPDATE CONFIGS (.gitignore, package.json, VERSION_MAP.md)
8. SET PERMISSIONS (chmod +x *.sh)
9. **FINAL VERIFICATION - Check all files exist, create any missing**
10. **FINAL SWEEP - Remove all empty directories, re-create protected ones with .gitkeep**
11. GENERATE REPORT
```

**VERSION MANAGEMENT FLOW (full mode):**
```
1. DETECTION
   └─> Scan for v*/V*/*_v* folders
   └─> Scan archive/ for version info
   └─> Compare package.json versions
   └─> Compare source code timestamps
   └─> Build version tree/lineage

2. ANALYSIS
   └─> Determine highest version (newest + most complete)
   └─> Identify version relationships
   └─> Detect duplicates and unnamed versions
   └─> Assign proper version numbers

3. REORGANIZATION
   └─> Move lower versions to legacy/vX.X.X/
   └─> Flatten highest version to root
   └─> Rename to 1.0.0 (production)
   └─> Update all references
   └─> Rename archives by timestamp

4. AUDIT
   └─> Run compliance on each legacy version
   └─> Update VERSION_MAP.md
   └─> Generate comprehensive report
```

**BEGIN AUDIT OF:** $ARGUMENTS

---

## AUTOMATED FIX EXECUTION COMMANDS (fix/full mode)

**COPY AND EXECUTE THESE COMMANDS IN fix/full MODE:**

### Phase 1: Backup & Version Flattening
```bash
# Navigate to repository
cd "{REPOSITORY_PATH}"

# Create timestamped backup
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
PROJECT_NAME=$(basename "$PWD")
mkdir -p archive
tar -czf "archive/${TIMESTAMP}.tar.gz" . \
  --exclude='node_modules' --exclude='.git' --exclude='__pycache__' \
  --exclude='*.pyc' --exclude='venv' --exclude='.venv' --exclude='dist' \
  --exclude='build' --exclude='archive' --exclude='*.egg-info' 2>/dev/null

# Detect and flatten version folders
for VERSION_DIR in v*.*.* *_v*.*.* *[Vv]ersion*; do
  if [ -d "$VERSION_DIR" ]; then
    echo "Flattening $VERSION_DIR to root..."
    # Move contents to root, overwriting existing
    mv "$VERSION_DIR"/* . 2>/dev/null
    # Remove empty version folder
    rmdir "$VERSION_DIR" 2>/dev/null
  fi
done
```

### Phase 2: Directory Creation
```bash
# Create standard directories
mkdir -p archive docs resources/icons tests
mkdir -p legacy

# Add .gitkeep to protected empty directories
touch archive/.gitkeep docs/.gitkeep resources/icons/.gitkeep tests/.gitkeep
```

### Phase 3: File Creation
```bash
# Create AGENTS.md - ALWAYS create this file
if [ ! -f "AGENTS.md" ]; then
  if [ -f "CLAUDE.md" ]; then
    # Copy from CLAUDE.md if it exists
    cp CLAUDE.md AGENTS.md
  else
    # Create from project metadata if CLAUDE.md doesn't exist
    PROJECT_NAME=$(basename "$PWD" | sed 's/-/ /g' | sed 's/\b\(.\)/\u\1/g')
    cat > AGENTS.md << EOF
# Project: ${PROJECT_NAME}

## Overview
This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands
$(if [ -f "package.json" ]; then
  echo "- Install: \`pnpm install\`"
  echo "- Run: \`pnpm run dev\`"
  echo "- Build: \`pnpm run build\`"
  echo "- Test: \`pnpm run test\`"
elif [ -f "requirements.txt" ] || [ -f "pyproject.toml" ]; then
  echo "- Install: \`pip install -r requirements.txt\`"
  echo "- Run: \`python src/main.py\`"
fi)

## Project Structure
$(ls -1 */ 2>/dev/null | head -10 | sed 's/^/- /')

## Notes
$(if [ -f "README.md" ]; then
  head -20 README.md | grep -v "^#" | head -5
fi)

---
*Last Updated: $(date +"%Y-%m-%d")*
EOF
  fi
fi

# Create LICENSE if missing
if [ ! -f "LICENSE" ]; then
  cat > LICENSE << 'EOF'
MIT License

Copyright (c) $(date +"%Y") J. Michaels (sanchez314c)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
EOF
fi

# Create .editorconfig if missing
if [ ! -f ".editorconfig" ]; then
  cat > .editorconfig << 'EOF'
root = true

[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
trim_trailing_whitespace = true

[*.{js,jsx,ts,tsx,vue}]
indent_style = space
indent_size = 2

[*.{html,css,scss,less}]
indent_style = space
indent_size = 2

[*.{py,go,rs}]
indent_style = space
indent_size = 4

[*.md]
trim_trailing_whitespace = false
EOF
fi

# Create .nvmrc for ALL Node.js projects (MUST CREATE - never skip)
if [ -f "package.json" ] && [ ! -f ".nvmrc" ]; then
  # Try to extract from package.json engines.node field
  NODE_VERSION=$(grep -o '"node": "[^"]*"' package.json | grep -o '[0-9][0-9]*' | head -1)
  # Default to 20 if not specified
  echo "${NODE_VERSION:-24}" > .nvmrc
fi

# Create .python-version for ALL Python projects (MUST CREATE - never skip)
if [ -f "requirements.txt" ] || [ -f "pyproject.toml" ] && [ ! -f ".python-version" ]; then
  # Default to 3.11 for all Python projects
  echo "3.11" > .python-version
fi
```

### Phase 3.5: Port Generation & Electron main.js Optimization (Electron projects)
```bash
# Only run for Electron projects
if [ -f "package.json" ] && grep -q '"electron"' package.json; then
  echo "=== PORT GENERATION & ELECTRON OPTIMIZATION ==="

  # Generate 3 random high ports
  PORTS=($(shuf -i 50000-65000 -n 3 | sort))
  DEV_SERVER_PORT=${PORTS[0]}
  ELECTRON_DEBUG_PORT=${PORTS[1]}
  ELECTRON_INSPECT_PORT=${PORTS[2]}

  echo "Generated ports:"
  echo "  DEV_SERVER_PORT=$DEV_SERVER_PORT"
  echo "  ELECTRON_DEBUG_PORT=$ELECTRON_DEBUG_PORT"
  echo "  ELECTRON_INSPECT_PORT=$ELECTRON_INSPECT_PORT"

  # Verify ports are free
  for port in $DEV_SERVER_PORT $ELECTRON_DEBUG_PORT $ELECTRON_INSPECT_PORT; do
    if ss -tlnp 2>/dev/null | grep -q ":$port "; then
      echo "WARNING: Port $port is in use, regenerating..."
      port=$(shuf -i 50000-65000 -n 1)
    fi
  done

  # Update vite.config.ts/js if exists
  for config in vite.config.ts vite.config.js; do
    if [ -f "$config" ]; then
      echo "Updating $config with port $DEV_SERVER_PORT"
      sed -i "s/port: [0-9]*/port: $DEV_SERVER_PORT/g" "$config"
    fi
  done

  # Update package.json wait-on port
  if grep -q "wait-on" package.json; then
    echo "Updating package.json wait-on port"
    sed -i "s/wait-on tcp:[0-9]*/wait-on tcp:$DEV_SERVER_PORT/g" package.json
  fi

  # Update main.cjs/main.js localhost port
  for mainfile in src/main.cjs src/main.js electron/main.js main.js; do
    if [ -f "$mainfile" ]; then
      echo "Updating $mainfile localhost port"
      sed -i "s/localhost:[0-9]\{4,5\}/localhost:$DEV_SERVER_PORT/g" "$mainfile"
    fi
  done

  # Inject platform-specific Chromium flags into Electron main process
  MAIN_FILE=""
  for candidate in src/main.js src/main.cjs electron/main.js main.js; do
    if [ -f "$candidate" ]; then
      MAIN_FILE="$candidate"
      break
    fi
  done

  if [ -n "$MAIN_FILE" ]; then
    echo "Checking $MAIN_FILE for Chromium flags..."

    # Check if transparency flags already exist
    if ! grep -q "enable-transparent-visuals" "$MAIN_FILE"; then
      echo "Injecting platform-specific Chromium flags into $MAIN_FILE"

      # Find the line before app.whenReady() or app.on('ready')
      # Inject the flags block before it
      INJECT_BLOCK="// ── Platform-specific Chromium flags ──\n// Must be set BEFORE app.ready — works in source AND packaged builds.\nif (process.platform === 'linux') {\n  // Required for transparent BrowserWindow on Linux compositors (X11/Wayland)\n  app.commandLine.appendSwitch('enable-transparent-visuals');\n  // Prevents transparency artifacts on some Linux DEs without disabling full GPU\n  app.commandLine.appendSwitch('disable-gpu-compositing');\n  // Electron sandbox fix — prevents \"credentials.cc: Permission denied\" crash on Linux\n  app.commandLine.appendSwitch('no-sandbox');\n}\n"

      # Try to inject before app.whenReady or app.on('ready')
      if grep -q "app.whenReady" "$MAIN_FILE"; then
        sed -i "/app\.whenReady/i\\$INJECT_BLOCK" "$MAIN_FILE"
        echo "Injected Chromium flags before app.whenReady()"
      elif grep -q "app.on('ready'" "$MAIN_FILE"; then
        sed -i "/app\.on('ready'/i\\$INJECT_BLOCK" "$MAIN_FILE"
        echo "Injected Chromium flags before app.on('ready')"
      else
        echo "WARNING: Could not find app.whenReady or app.on('ready') - manual injection required"
      fi
    else
      echo "Chromium flags already present in $MAIN_FILE"
    fi

    # Remove any --disable-gpu flags (forbidden)
    if grep -q "disable-gpu" "$MAIN_FILE" && ! grep -q "disable-gpu-compositing" "$MAIN_FILE"; then
      echo "REMOVING forbidden --disable-gpu flag from $MAIN_FILE"
      sed -i '/disable-gpu[^-]/d' "$MAIN_FILE"
    fi
  fi

  echo "Port generation and Electron optimization complete"
fi
```

### Phase 4: Run Scripts Generation
```bash
# Detect project type and create appropriate run scripts
PROJECT_NAME=$(basename "$PWD" | sed 's/-/ /g' | sed 's/\b\(.\)/\u\1/g')

# Determine if Electron project for full portfix-style scripts
IS_ELECTRON=false
[ -f "package.json" ] && grep -q '"electron"' package.json && IS_ELECTRON=true

# Read ports from Phase 3.5 (if generated) or generate new ones
if [ "$IS_ELECTRON" = true ]; then
  # Use ports from Phase 3.5 or generate fresh
  if [ -z "$ELECTRON_DEBUG_PORT" ]; then
    PORTS=($(shuf -i 50000-65000 -n 3 | sort))
    DEV_SERVER_PORT=${PORTS[0]}
    ELECTRON_DEBUG_PORT=${PORTS[1]}
    ELECTRON_INSPECT_PORT=${PORTS[2]}
  fi
fi

# Create run-source-linux.sh
if [ ! -f "run-source-linux.sh" ]; then
  if [ "$IS_ELECTRON" = true ]; then
    # Full portfix Electron template with port management
    cat > run-source-linux.sh << EOFLINUX
#!/bin/bash
#
# $PROJECT_NAME - Linux Source Runner
# Clean start script with port management
#

set -e

# ============================================
# PORT CONFIGURATION (Random High Ports)
# ============================================
ELECTRON_DEBUG_PORT=$ELECTRON_DEBUG_PORT
ELECTRON_INSPECT_PORT=$ELECTRON_INSPECT_PORT
ELECTRON_PORT=${DEV_SERVER_PORT:-$ELECTRON_DEBUG_PORT}

# ============================================
# COLORS
# ============================================
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m'

# ============================================
# FUNCTIONS
# ============================================

print_header() {
    echo -e "\${CYAN}"
    echo "╔═══════════════════════════════════════════════════════════╗"
    echo "║          $PROJECT_NAME - Linux Source Runner             ║"
    echo "╚═══════════════════════════════════════════════════════════╝"
    echo -e "\${NC}"
}

check_and_kill_port() {
    local port=\$1
    local name=\$2
    local pid=\$(lsof -ti :\$port 2>/dev/null || true)
    if [ -n "\$pid" ]; then
        echo -e "\${YELLOW}[CLEANUP]\${NC} Killing process on port \$port (\$name) - PID: \$pid"
        kill -9 \$pid 2>/dev/null || true
        sleep 0.5
    fi
}

kill_zombie_electrons() {
    echo -e "\${BLUE}[CLEANUP]\${NC} Checking for orphaned Electron processes..."
    local pids=\$(pgrep -f "electron.*\$(basename \$(pwd))" 2>/dev/null || true)
    if [ -n "\$pids" ]; then
        echo -e "\${YELLOW}[CLEANUP]\${NC} Killing orphaned Electron processes: \$pids"
        echo "\$pids" | xargs -r kill -9 2>/dev/null || true
        sleep 1
    fi
    local dir_pids=\$(pgrep -f "electron \$(pwd)" 2>/dev/null || true)
    if [ -n "\$dir_pids" ]; then
        echo -e "\${YELLOW}[CLEANUP]\${NC} Killing Electron processes in project dir: \$dir_pids"
        echo "\$dir_pids" | xargs -r kill -9 2>/dev/null || true
        sleep 1
    fi
    local vite_pids=\$(pgrep -f "vite.*\$ELECTRON_PORT" 2>/dev/null || true)
    if [ -n "\$vite_pids" ]; then
        echo -e "\${YELLOW}[CLEANUP]\${NC} Killing Vite processes: \$vite_pids"
        echo "\$vite_pids" | xargs -r kill -9 2>/dev/null || true
        sleep 1
    fi
}

check_dependencies() {
    echo -e "\${BLUE}[CHECK]\${NC} Verifying dependencies..."
    if ! command -v node &> /dev/null; then
        echo -e "\${RED}[ERROR]\${NC} Node.js is not installed!"; exit 1
    fi
    echo -e "\${GREEN}[OK]\${NC} Node.js \$(node --version)"
    if ! command -v npm &> /dev/null; then
        echo -e "\${RED}[ERROR]\${NC} npm is not installed!"; exit 1
    fi
    echo -e "\${GREEN}[OK]\${NC} npm \$(npm --version)"
    if [ ! -d "node_modules" ]; then
        echo -e "\${YELLOW}[SETUP]\${NC} Installing dependencies..."
        npm install
    fi
}

fix_linux_sandbox() {
    echo -e "\${BLUE}[FIX]\${NC} Checking Linux sandbox configuration..."
    local current=\$(cat /proc/sys/kernel/unprivileged_userns_clone 2>/dev/null || echo "1")
    if [ "\$current" = "0" ]; then
        echo -e "\${YELLOW}[FIX]\${NC} Enabling unprivileged user namespaces for Electron..."
        echo "1234" | sudo -S sysctl -w kernel.unprivileged_userns_clone=1 2>/dev/null || true
    fi
    echo -e "\${GREEN}[OK]\${NC} Sandbox configuration ready"
}

# ============================================
# MAIN EXECUTION
# ============================================
cd "\$(dirname "\$0")"
print_header

echo -e "\${BLUE}[INFO]\${NC} Working directory: \$(pwd)"
echo -e "\${BLUE}[INFO]\${NC} Configured ports:"
echo "  - Electron Debug:   \$ELECTRON_DEBUG_PORT"
echo "  - Electron Inspect: \$ELECTRON_INSPECT_PORT"
echo "  - Electron Fallback: \$ELECTRON_PORT"
echo ""

echo -e "\${CYAN}━━━ CLEANUP PHASE ━━━\${NC}"
kill_zombie_electrons
check_and_kill_port \$ELECTRON_DEBUG_PORT "Electron Debug"
check_and_kill_port \$ELECTRON_INSPECT_PORT "Electron Inspect"
check_and_kill_port \$ELECTRON_PORT "Electron Fallback"
echo ""

echo -e "\${CYAN}━━━ VERIFICATION PHASE ━━━\${NC}"
check_dependencies
fix_linux_sandbox
echo ""

echo -e "\${CYAN}━━━ LAUNCH PHASE ━━━\${NC}"
echo -e "\${GREEN}[START]\${NC} Launching $PROJECT_NAME..."
echo -e "\${BLUE}[NOTE]\${NC} Transparency/GPU flags handled in main.js"
echo ""

export ELECTRON_DEBUG_PORT=\$ELECTRON_DEBUG_PORT
export ELECTRON_INSPECT_PORT=\$ELECTRON_INSPECT_PORT
export ELECTRON_PORT=\$ELECTRON_PORT
export ELECTRON_FORCE_WINDOW_MENU_BAR=1
export ELECTRON_TRASH=gio

if [ "\$1" = "--dev" ] || [ "\$1" = "-d" ]; then
    echo -e "\${MAGENTA}[MODE]\${NC} Development mode with DevTools"
    NODE_ENV=development npx electron . --no-sandbox --remote-debugging-port=\$ELECTRON_DEBUG_PORT --inspect=\$ELECTRON_INSPECT_PORT
else
    echo -e "\${GREEN}[MODE]\${NC} Standard mode"
    npx electron . --no-sandbox
fi
EOFLINUX
  else
    # Non-Electron generic template
    cat > run-source-linux.sh << EOF
#!/bin/bash
set -e
SCRIPT_DIR="\$(cd "\$(dirname "\${BASH_SOURCE[0]}")" && pwd)"
cd "\$SCRIPT_DIR"

echo "=== Running $PROJECT_NAME from source (Linux) ==="

if [ -f "package.json" ]; then
    [ ! -d "node_modules" ] && npm install
    npm run dev 2>/dev/null || npm run start 2>/dev/null || npm start
elif [ -f "requirements.txt" ] || [ -f "pyproject.toml" ]; then
    [ ! -d "venv" ] && python3 -m venv venv
    source venv/bin/activate
    [ -f "requirements.txt" ] && pip install -r requirements.txt -q
    python src/main.py 2>/dev/null || python main.py
elif [ -f "go.mod" ]; then
    go run ./cmd/... 2>/dev/null || go run .
elif [ -f "Cargo.toml" ]; then
    cargo run
fi
EOF
  fi
  chmod +x run-source-linux.sh
fi

# Create run-source-mac.sh
if [ ! -f "run-source-mac.sh" ]; then
  if [ "$IS_ELECTRON" = true ]; then
    # Full portfix Electron template for macOS
    cat > run-source-mac.sh << EOFMAC
#!/bin/bash
#
# $PROJECT_NAME - macOS Source Runner
# Clean start script with port management
#

set -e

ELECTRON_DEBUG_PORT=$ELECTRON_DEBUG_PORT
ELECTRON_INSPECT_PORT=$ELECTRON_INSPECT_PORT
ELECTRON_PORT=${DEV_SERVER_PORT:-$ELECTRON_DEBUG_PORT}

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'
BLUE='\033[0;34m'; CYAN='\033[0;36m'; MAGENTA='\033[0;35m'; NC='\033[0m'

print_header() {
    echo -e "\${CYAN}"
    echo "╔═══════════════════════════════════════════════════════════╗"
    echo "║          $PROJECT_NAME - macOS Source Runner             ║"
    echo "╚═══════════════════════════════════════════════════════════╝"
    echo -e "\${NC}"
}

check_and_kill_port() {
    local port=\$1; local name=\$2
    local pid=\$(lsof -ti :\$port 2>/dev/null || true)
    if [ -n "\$pid" ]; then
        echo -e "\${YELLOW}[CLEANUP]\${NC} Killing process on port \$port (\$name) - PID: \$pid"
        kill -9 \$pid 2>/dev/null || true; sleep 0.5
    fi
}

kill_zombie_electrons() {
    echo -e "\${BLUE}[CLEANUP]\${NC} Checking for orphaned Electron processes..."
    local pids=\$(pgrep -f "electron.*\$(basename \$(pwd))" 2>/dev/null || true)
    if [ -n "\$pids" ]; then
        echo -e "\${YELLOW}[CLEANUP]\${NC} Killing orphaned Electron processes: \$pids"
        echo "\$pids" | xargs kill -9 2>/dev/null || true; sleep 1
    fi
}

check_dependencies() {
    echo -e "\${BLUE}[CHECK]\${NC} Verifying dependencies..."
    if ! command -v node &> /dev/null; then
        echo -e "\${RED}[ERROR]\${NC} Node.js is not installed!"; exit 1
    fi
    echo -e "\${GREEN}[OK]\${NC} Node.js \$(node --version)"
    if ! command -v npm &> /dev/null; then
        echo -e "\${RED}[ERROR]\${NC} npm is not installed!"; exit 1
    fi
    echo -e "\${GREEN}[OK]\${NC} npm \$(npm --version)"
    if [ ! -d "node_modules" ]; then
        echo -e "\${YELLOW}[SETUP]\${NC} Installing dependencies..."
        npm install
    fi
}

cd "\$(dirname "\$0")"
print_header

echo -e "\${BLUE}[INFO]\${NC} Working directory: \$(pwd)"
echo -e "\${BLUE}[INFO]\${NC} Configured ports:"
echo "  - Electron Debug:   \$ELECTRON_DEBUG_PORT"
echo "  - Electron Inspect: \$ELECTRON_INSPECT_PORT"
echo "  - Electron Fallback: \$ELECTRON_PORT"
echo ""

echo -e "\${CYAN}━━━ CLEANUP PHASE ━━━\${NC}"
kill_zombie_electrons
check_and_kill_port \$ELECTRON_DEBUG_PORT "Electron Debug"
check_and_kill_port \$ELECTRON_INSPECT_PORT "Electron Inspect"
check_and_kill_port \$ELECTRON_PORT "Electron Fallback"
echo ""

echo -e "\${CYAN}━━━ VERIFICATION PHASE ━━━\${NC}"
check_dependencies
echo ""

echo -e "\${CYAN}━━━ LAUNCH PHASE ━━━\${NC}"
echo -e "\${GREEN}[START]\${NC} Launching $PROJECT_NAME..."
echo ""

export ELECTRON_DEBUG_PORT=\$ELECTRON_DEBUG_PORT
export ELECTRON_INSPECT_PORT=\$ELECTRON_INSPECT_PORT
export ELECTRON_PORT=\$ELECTRON_PORT

if [ "\$1" = "--dev" ] || [ "\$1" = "-d" ]; then
    echo -e "\${MAGENTA}[MODE]\${NC} Development mode with DevTools"
    NODE_ENV=development npx electron . --remote-debugging-port=\$ELECTRON_DEBUG_PORT --inspect=\$ELECTRON_INSPECT_PORT
else
    echo -e "\${GREEN}[MODE]\${NC} Standard mode"
    npx electron .
fi
EOFMAC
  else
    cat > run-source-mac.sh << EOF
#!/bin/bash
set -e
SCRIPT_DIR="\$(cd "\$(dirname "\${BASH_SOURCE[0]}")" && pwd)"
cd "\$SCRIPT_DIR"

echo "=== Running $PROJECT_NAME from source (macOS) ==="

if [ -f "package.json" ]; then
    [ ! -d "node_modules" ] && npm install
    npm run dev 2>/dev/null || npm run start 2>/dev/null || npm start
elif [ -f "requirements.txt" ] || [ -f "pyproject.toml" ]; then
    [ ! -d "venv" ] && python3 -m venv venv
    source venv/bin/activate
    [ -f "requirements.txt" ] && pip install -r requirements.txt -q
    python src/main.py 2>/dev/null || python main.py
fi
EOF
  fi
  chmod +x run-source-mac.sh
fi

# Create run-source-windows.bat
if [ ! -f "run-source-windows.bat" ]; then
  if [ "$IS_ELECTRON" = true ]; then
    # Full portfix Electron template for Windows
    cat > run-source-windows.bat << EOFWIN
@echo off
setlocal enabledelayedexpansion

REM ============================================
REM $PROJECT_NAME - Windows Source Runner
REM Clean start script with port management
REM ============================================

set ELECTRON_DEBUG_PORT=$ELECTRON_DEBUG_PORT
set ELECTRON_INSPECT_PORT=$ELECTRON_INSPECT_PORT
set ELECTRON_PORT=${DEV_SERVER_PORT:-$ELECTRON_DEBUG_PORT}

for /F %%a in ('echo prompt \$E ^| cmd') do set "ESC=%%a"
set "RED=%ESC%[91m"
set "GREEN=%ESC%[92m"
set "YELLOW=%ESC%[93m"
set "BLUE=%ESC%[94m"
set "CYAN=%ESC%[96m"
set "MAGENTA=%ESC%[95m"
set "NC=%ESC%[0m"

echo %CYAN%
echo ╔═══════════════════════════════════════════════════════════╗
echo ║        $PROJECT_NAME - Windows Source Runner             ║
echo ╚═══════════════════════════════════════════════════════════╝
echo %NC%

echo %BLUE%[INFO]%NC% Working directory: %CD%
echo %BLUE%[INFO]%NC% Configured ports:
echo   - Electron Debug:   %ELECTRON_DEBUG_PORT%
echo   - Electron Inspect: %ELECTRON_INSPECT_PORT%
echo   - Electron Fallback: %ELECTRON_PORT%
echo.

echo %CYAN%━━━ CLEANUP PHASE ━━━%NC%
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":%ELECTRON_DEBUG_PORT%" 2^>nul') do (
    echo %YELLOW%[CLEANUP]%NC% Killing PID %%a on port %ELECTRON_DEBUG_PORT%
    taskkill /F /PID %%a 2>nul
)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":%ELECTRON_INSPECT_PORT%" 2^>nul') do (
    echo %YELLOW%[CLEANUP]%NC% Killing PID %%a on port %ELECTRON_INSPECT_PORT%
    taskkill /F /PID %%a 2>nul
)
taskkill /F /IM electron.exe 2>nul
echo.

echo %CYAN%━━━ VERIFICATION PHASE ━━━%NC%
where node >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo %RED%[ERROR]%NC% Node.js is not installed!
    pause & exit /b 1
)
for /f "tokens=*" %%i in ('node --version') do echo %GREEN%[OK]%NC% Node.js %%i
where npm >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo %RED%[ERROR]%NC% npm is not installed!
    pause & exit /b 1
)
for /f "tokens=*" %%i in ('npm --version') do echo %GREEN%[OK]%NC% npm %%i
if not exist "node_modules" (
    echo %YELLOW%[SETUP]%NC% Installing dependencies...
    call npm install
)
echo.

echo %CYAN%━━━ LAUNCH PHASE ━━━%NC%
echo %GREEN%[START]%NC% Launching $PROJECT_NAME...
echo.

if "%1"=="--dev" goto devmode
if "%1"=="-d" goto devmode

echo %GREEN%[MODE]%NC% Standard mode
call npx electron .
goto end

:devmode
echo %MAGENTA%[MODE]%NC% Development mode with DevTools
set NODE_ENV=development
call npx electron . --remote-debugging-port=%ELECTRON_DEBUG_PORT% --inspect=%ELECTRON_INSPECT_PORT%

:end
endlocal
EOFWIN
  else
    cat > run-source-windows.bat << EOF
@echo off
echo === Running $PROJECT_NAME from source (Windows) ===

if exist "package.json" (
    if not exist "node_modules" call npm install
    call npm run dev
) else if exist "requirements.txt" (
    if not exist "venv" python -m venv venv
    call venv\\Scripts\\activate
    pip install -r requirements.txt -q
    python src\\main.py
)
EOF
  fi
fi
```

### Phase 5: Cleanup
```bash
# Move stray files to AI-Pre-Trash
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
PROJECT_NAME=$(basename "$PWD")
BACKUP_DIR="$HOME/AI-Pre-Trash/$PROJECT_NAME/$TIMESTAMP"
mkdir -p "$BACKUP_DIR"

# Stray lowercase duplicates
for f in changelog.md readme.md license agents.md claude.md; do
  [ -f "$f" ] && mv "$f" "$BACKUP_DIR/"
done

# Stray techstack at root
for f in techstack.md TECHSTACK.md; do
  [ -f "$f" ] && mv "$f" "$BACKUP_DIR/"
done

# Stray backup files
for f in *.backup.* *.bak *.old; do
  [ -f "$f" ] && mv "$f" "$BACKUP_DIR/"
done

# Stray images at root (not in resources/)
for f in *.jpg *.jpeg *.png *.gif *.svg; do
  [ -f "$f" ] && mv "$f" "$BACKUP_DIR/"
done

# Remove OS junk files
find . -maxdepth 1 -name ".DS_Store" -delete 2>/dev/null
find . -maxdepth 1 -name "._*" -delete 2>/dev/null
find . -maxdepth 1 -name "Thumbs.db" -delete 2>/dev/null
find . -maxdepth 1 -name "Desktop.ini" -delete 2>/dev/null

# Remove non-protected empty folders
find . -maxdepth 2 -type d -empty -not -path "./.git/*" -not -path "./archive/*" \\
  -not -path "./docs/*" -not -path "./resources/icons/*" -not -path "./tests/*" \\
  -not -path "./legacy/*" -delete 2>/dev/null
```

### Phase 6: Configuration Updates
```bash
# Update .gitignore with missing patterns
if [ -f ".gitignore" ]; then
  grep -q "^archive/$" .gitignore || echo "archive/" >> .gitignore
  grep -q "^legacy/$" .gitignore || echo "legacy/" >> .gitignore
  grep -q "^*.AppImage$" .gitignore || echo "*.AppImage" >> .gitignore
  grep -q "^*.deb$" .gitignore || echo "*.deb" >> .gitignore
  grep -q "^*.snap$" .gitignore || echo "*.snap" >> .gitignore
fi

# Update package.json metadata (Node.js)
if [ -f "package.json" ]; then
  # Update author
  sed -i 's/"author": "[^"]*"/"author": "J. Michaels"/g' package.json
  # Update GitHub URLs
  sed -i 's|"url": "git+https://github.com/[^"]*|"url": "git+https://github.com/sanchez314c/'"$(basename "$PWD")"'.git"|g' package.json
  sed -i 's|"homepage": "[^"]*|"homepage": "https://github.com/sanchez314c/'"$(basename "$PWD")"#readme"|g' package.json
  # Update build resources path
  sed -i 's|"buildResources": "build"|"buildResources": "resources"|g' package.json

  # Add --no-sandbox to Electron scripts
  if grep -q '"electron"' package.json; then
    sed -i 's/"start": "electron \."/"start": "electron . --no-sandbox"/g' package.json
    sed -i 's/"dev": "electron \."/"dev": "electron . --dev --no-sandbox"/g' package.json
    # Remove --dev from start if present
    sed -i 's/"start": "electron \. --dev [^"]*"/"start": "electron . --no-sandbox"/g' package.json
  fi
fi
```

### Phase 7: Documentation Generation
```bash
# Create VERSION_MAP.md
if [ ! -f "VERSION_MAP.md" ]; then
  cat > VERSION_MAP.md << EOF
# Version Map

## Active Version

| Version | Location | Status | Notes |
|---------|----------|--------|-------|
| **1.0.0** | \`/\` (root) | 🟢 **ACTIVE** | Production-ready |

## Version History

| Version | Date | Description |
|---------|------|-------------|
| 1.0.0 | $(date +"%Y-%m-%d") | Initial production release |

---

*Last Updated: $(date +"%Y-%m-%d")*
EOF
fi

# Create basic docs if missing
mkdir -p docs
touch docs/.gitkeep

# Create DOCUMENTATION_INDEX.md
if [ ! -f "docs/DOCUMENTATION_INDEX.md" ]; then
  cat > docs/DOCUMENTATION_INDEX.md << 'EOF'
# Documentation Index

**Project:** $(basename "$PWD" | sed 's/-/ /g')
**Version:** 1.0.0

## Quick Links

| Document | Description | Audience |
|----------|-------------|----------|
| [README](../README.md) | Project overview | All |
| [CHANGELOG](../CHANGELOG.md) | Version history | All |

---

*Last updated: $(date +"%Y-%m-%d")*
EOF
fi
```

### Phase 8: Permissions
```bash
# Make all shell scripts executable
chmod +x *.sh 2>/dev/null
find . -name "*.sh" -type f -exec chmod +x {} \; 2>/dev/null
```

### Phase 9: Final Verification (CRITICAL - ALL FILES MUST EXIST)
```bash
# FINAL VERIFICATION - Create any missing files
echo "=== FINAL VERIFICATION - Creating any missing files ===" && \
PROJECT_NAME=$(basename "$PWD" | sed 's/-/ /g' | sed 's/\b\(.\)/\u\1/g') && \

# Create AGENTS.md if still missing (from project metadata)
if [ ! -f "AGENTS.md" ]; then
  echo "Creating AGENTS.md from project metadata..." && \
  cat > AGENTS.md << EOF
# Project: ${PROJECT_NAME}

## Overview
This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands
$(if [ -f "package.json" ]; then
  echo "- Install: \`pnpm install\`"
  echo "- Run: \`pnpm run dev\`"
  echo "- Build: \`pnpm run build\`"
  echo "- Test: \`pnpm run test\`"
elif [ -f "requirements.txt" ] || [ -f "pyproject.toml" ]; then
  echo "- Install: \`pip install -r requirements.txt\`"
  echo "- Run: \`python src/main.py\`"
fi)

## Project Structure
$(ls -1d */ 2>/dev/null | head -10 | sed 's/^/- /')

---
*Last Updated: $(date +"%Y-%m-%d")*
EOF
fi && \

# Create .nvmrc for Node.js if still missing
if [ -f "package.json" ] && [ ! -f ".nvmrc" ]; then
  echo "Creating .nvmrc..." && \
  NODE_VERSION=$(grep -o '"node": "[^"]*"' package.json 2>/dev/null | grep -o '[0-9][0-9]*' | head -1) && \
  echo "${NODE_VERSION:-24}" > .nvmrc
fi && \

# Create .python-version for Python if still missing
if [ -f "requirements.txt" ] || [ -f "pyproject.toml" ]; then
  if [ ! -f ".python-version" ]; then
    echo "Creating .python-version..." && \
    echo "3.11" > .python-version
  fi
fi && \

# Verify run-source scripts exist
if [ ! -f "run-source-linux.sh" ]; then
  echo "Creating run-source-linux.sh..." && \
  # (would include full template here, abbreviated for space)
  touch run-source-linux.sh && chmod +x run-source-linux.sh
fi && \

if [ ! -f "run-source-mac.sh" ]; then
  echo "Creating run-source-mac.sh..." && \
  touch run-source-mac.sh && chmod +x run-source-mac.sh
fi && \

if [ ! -f "run-source-windows.bat" ]; then
  echo "Creating run-source-windows.bat..." && \
  echo "@echo off" > run-source-windows.bat && \
  echo "echo === Running $PROJECT_NAME from source ===" >> run-source-windows.bat
fi && \

echo "" && \
echo "=== FINAL VERIFICATION COMPLETE ===" && \
echo "All standard files have been created."
```

### Phase 10: Final Sweep — Remove Empty Directories
```bash
# Final sweep: recursively remove all empty directories
# (except .git internals and protected directories that already have .gitkeep)
echo "=== FINAL SWEEP: Removing empty directories ==="

# Count empties before cleanup
EMPTY_BEFORE=$(find . -type d -empty \
  -not -path "./.git/*" \
  -not -path "./node_modules/*" \
  -not -path "./venv/*" \
  -not -path "./.venv/*" \
  2>/dev/null | wc -l)

# Remove empty directories bottom-up (deepest first)
# Exclude .git, node_modules, venv — these manage their own structure
find . -depth -type d -empty \
  -not -path "./.git/*" \
  -not -path "./node_modules/*" \
  -not -path "./venv/*" \
  -not -path "./.venv/*" \
  -not -name ".git" \
  -exec rmdir {} \; 2>/dev/null || true

# Re-create protected directories that may have been removed if empty
for dir in archive docs resources/icons tests; do
  if [ ! -d "$dir" ]; then
    mkdir -p "$dir"
    touch "$dir/.gitkeep"
  fi
done

EMPTY_AFTER=$(find . -type d -empty \
  -not -path "./.git/*" \
  -not -path "./node_modules/*" \
  -not -path "./venv/*" \
  -not -path "./.venv/*" \
  2>/dev/null | wc -l)

REMOVED=$((EMPTY_BEFORE - EMPTY_AFTER))
echo "Empty directories removed: $REMOVED"
echo "Remaining empty (protected with .gitkeep): $EMPTY_AFTER"
echo "=== FINAL SWEEP COMPLETE ==="
```

---

**EXECUTION COMPLETE. Repository is now compliant.**
