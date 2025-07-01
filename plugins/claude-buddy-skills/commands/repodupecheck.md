---
description: "Repository Duplicate & Version Analysis - Identify duplicates, establish version lineage"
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
      command: "python3 ~/.claude/hooks/validators/version-map-validator.py"
    - tools: [Bash]
      command: "python3 ~/.claude/hooks/validators/archive-validator.py"
    - tools: [Write]
      command: "python3 ~/.claude/hooks/validators/naming-validator.py"
  stop:
    - command: "python3 ~/.claude/hooks/validators/duplicate-validator.py"
    - command: "python3 ~/.claude/hooks/validators/version-map-validator.py"
    - command: "python3 ~/.claude/hooks/validators/archive-validator.py"
---

# Repository Duplicate & Version Analysis

**Target Directory:** $ARGUMENTS

You are tasked with analyzing this project directory for duplicate versions, archive redundancies, and version lineage. Determine which folders are:
1. **Unique versions** (keep)
2. **Complete duplicates** (safe to archive)
3. **Modified copies** (need review before action)
4. **Archive extractions** (likely duplicates of existing versions)

---

## MANDATORY Naming Convention

All versioned folders **MUST** follow this pattern:

```
AppName_vX.X.X
```

| Component | Description | Example |
|-----------|-------------|---------|
| `AppName` | Project/application name (PascalCase or original casing) | `MyApp`, `DOWKnee`, `ProjectX` |
| `_v` | Literal separator (underscore + lowercase v) | `_v` |
| `X.X.X` | Semantic version (MAJOR.MINOR.PATCH) | `0.0.1`, `1.2.3`, `2.0.0` |

### Valid Examples
- `MyApp_v0.0.1`
- `DOWKnee_v1.2.3`
- `ProjectName_v0.0.1-dev` (for divergent development branches)

### Invalid Examples (Must Be Renamed)
- `myapp1` → `MyApp_v0.0.1`
- `project_copy` → Determine version, rename or archive
- `app-v2` → `App_v2.0.0`
- `ProjectName_00` → `ProjectName_v0.0.X`

**During analysis, any folder not matching this convention should be flagged for renaming or archival.**

---

## Analysis Protocol

### Phase 1: Initial Discovery

1. **List all top-level contents** with metadata:
   ```bash
   ls -la $ARGUMENTS
   ```

2. **Identify folder types:**
   - Versioned folders following convention (e.g., `AppName_v0.0.1`, `AppName_v1.2.3`)
   - Non-conforming versioned folders (e.g., `project-v2`, `app_00`) - **flag for renaming**
   - Ambiguously named folders (e.g., `project1`, `project_copy`) - **analyze and classify**
   - Archive folders (e.g., `archive/`, `backup/`, `old/`)
   - Extracted archives (look for `__MACOSX/`, `.tar.gz` siblings, recent uniform timestamps)

3. **Check for existing documentation:**
   - Look for `VERSION_MAP.md`, `CHANGELOG.md`, `VERSIONS.md`, or similar
   - Read any standardization reports or version history files
   - These provide context on intended version relationships

### Phase 2: Version Mapping

For each folder, collect:

1. **File count** (excluding node_modules, .git, build artifacts):
   ```bash
   find /path/to/folder -type f ! -path "*/node_modules/*" ! -path "*/.git/*" ! -path "*/dist/*" ! -name ".DS_Store" | wc -l
   ```

2. **Key file checksums** (package.json, main entry points, config files):
   ```bash
   md5sum /path/to/folder/package.json 2>/dev/null
   md5sum /path/to/folder/src/index.js 2>/dev/null
   ```

3. **Modification dates** on key files:
   ```bash
   stat --format="%y %s" /path/to/folder/package.json
   ```

4. **Disk usage** (approximate, excluding large dependencies):
   ```bash
   du -sh /path/to/folder --exclude=node_modules --exclude=.git
   ```

### Phase 3: Comparison Matrix

Create a comparison matrix with these columns:

| Folder | Files | Size | Key Checksum | Last Modified | Matches | Status |
|--------|-------|------|--------------|---------------|---------|--------|
| Name   | Count | MB/GB| md5 (short)  | Date          | Which   | Keep/Dup/Review |

### Phase 4: Duplicate Detection

**Exact Duplicates:** Same checksum on key files = DUPLICATE
```bash
md5sum /folder1/package.json /folder2/package.json
```

**Near Duplicates:** Same checksum but different file counts = EVOLVED VERSION
```bash
diff -rq --exclude=node_modules --exclude=.git --exclude=dist --exclude=.DS_Store /folder1 /folder2 | head -50
```

**Archive Detection:** Look for signs of extracted archives
- `__MACOSX/` folder present
- All files have identical timestamps (extraction time)
- Sibling `.tar.gz`, `.zip`, or `.7z` file exists
- Folder name matches archive name

### Phase 4b: Archive Expansion & Deduplication

**CRITICAL:** This phase expands ALL compressed archives, compares them against existing versions, and removes duplicates. The goal is **zero archives** - only properly named version folders.

#### Step 1: Find All Archives

```bash
# Find all compressed archives in target directory (max 2 levels deep)
find "$TARGET" -maxdepth 2 \( -name "*.zip" -o -name "*.tar.gz" -o -name "*.tgz" -o -name "*.7z" \) -type f 2>/dev/null
```

#### Step 2: Extract Each Archive to Temp Location

```bash
# Create temp extraction directory
TEMP_EXTRACT=$(mktemp -d)
ARCHIVE_NAME=$(basename "$ARCHIVE" | sed 's/\.\(zip\|tar\.gz\|tgz\|7z\)$//')

# Extract based on type
case "$ARCHIVE" in
    *.zip)
        unzip -q "$ARCHIVE" -d "$TEMP_EXTRACT/$ARCHIVE_NAME"
        ;;
    *.tar.gz|*.tgz)
        mkdir -p "$TEMP_EXTRACT/$ARCHIVE_NAME"
        tar -xzf "$ARCHIVE" -C "$TEMP_EXTRACT/$ARCHIVE_NAME"
        ;;
    *.7z)
        7z x "$ARCHIVE" -o"$TEMP_EXTRACT/$ARCHIVE_NAME" -y
        ;;
esac
```

#### Step 3: Compare Extracted Contents Against Existing Versions

For each extracted archive, compare against ALL existing version folders:

```bash
# Get checksums of key files in extracted archive
EXTRACTED_CHECKSUM=$(find "$TEMP_EXTRACT/$ARCHIVE_NAME" -name "package.json" -o -name "pyproject.toml" -o -name "main.py" -o -name "index.js" 2>/dev/null | head -5 | xargs md5sum 2>/dev/null | sort)

# Compare against each existing version
for VERSION_DIR in $(ls -d *_v[0-9]* 2>/dev/null); do
    VERSION_CHECKSUM=$(find "$VERSION_DIR" -name "package.json" -o -name "pyproject.toml" -o -name "main.py" -o -name "index.js" 2>/dev/null | head -5 | xargs md5sum 2>/dev/null | sort)

    if [ "$EXTRACTED_CHECKSUM" = "$VERSION_CHECKSUM" ]; then
        echo "DUPLICATE: $ARCHIVE_NAME matches $VERSION_DIR"
        MATCH_FOUND="$VERSION_DIR"
        break
    fi
done
```

#### Step 4: Classification & Action

| Comparison Result | Classification | Action |
|-------------------|----------------|--------|
| Checksums match existing version | **DUPLICATE** | Delete extracted, move archive to `archive/processed/` |
| Checksums differ from all versions | **UNIQUE** | Rename extracted to `AppName_vX.X.X`, delete original archive |
| Cannot determine (no key files) | **REVIEW** | Keep extracted for manual review |

#### Step 5: Execute Actions

**For DUPLICATE archives:**
```bash
# Remove extracted contents
rm -rf "$TEMP_EXTRACT/$ARCHIVE_NAME"

# Move original archive to processed folder
mkdir -p "$TARGET/archive/processed_archives"
mv "$ARCHIVE" "$TARGET/archive/processed_archives/"
echo "Archived: $ARCHIVE (duplicate of $MATCH_FOUND)"
```

**For UNIQUE archives (new versions):**
```bash
# Determine version number (analyze package.json, pyproject.toml, or folder structure)
VERSION=$(grep -o '"version": "[^"]*"' "$TEMP_EXTRACT/$ARCHIVE_NAME/package.json" 2>/dev/null | head -1 | cut -d'"' -f4)
[ -z "$VERSION" ] && VERSION=$(grep '^version = ' "$TEMP_EXTRACT/$ARCHIVE_NAME/pyproject.toml" 2>/dev/null | head -1 | cut -d'"' -f2)
[ -z "$VERSION" ] && VERSION="0.0.X"  # Placeholder if version not found

# Determine app name from existing versions or archive name
APP_NAME=$(ls -d *_v[0-9]* 2>/dev/null | head -1 | sed 's/_v.*//')
[ -z "$APP_NAME" ] && APP_NAME=$(echo "$ARCHIVE_NAME" | sed 's/[-_]v[0-9].*//' | sed 's/.*/\u&/')

# Move extracted to proper location with correct naming
mv "$TEMP_EXTRACT/$ARCHIVE_NAME" "$TARGET/${APP_NAME}_v${VERSION}"

# Delete original archive (no longer needed)
rm -f "$ARCHIVE"
echo "Expanded: $ARCHIVE → ${APP_NAME}_v${VERSION}/"
```

#### Step 6: Cleanup

```bash
# Remove temp directory
rm -rf "$TEMP_EXTRACT"

# Remove __MACOSX folders if present
find "$TARGET" -type d -name "__MACOSX" -exec rm -rf {} + 2>/dev/null
```

#### Archive Expansion Summary Table

After processing, generate:

```
| Archive | Size | Result | Action Taken |
|---------|------|--------|--------------|
| backup_v1.zip | 50MB | DUPLICATE of v0.0.1 | Moved to archive/processed/ |
| project_new.tar.gz | 30MB | UNIQUE | Expanded to MyApp_v0.0.2/ |
| old_copy.zip | 45MB | DUPLICATE of v0.0.1 | Moved to archive/processed/ |
```

#### Size Limits

- **Skip archives > 2GB** - Flag for manual review instead
- **Warn on archives > 500MB** - Proceed but note in report

---

### Phase 5: Lineage Determination

Establish version timeline:

1. **Sort by modification date** of key files
2. **Identify the canonical/latest version** (usually the one with most recent standardization)
3. **Trace evolution:** Original -> Copy -> Modified -> Standardized
4. **Document relationships:**
   - "FolderA is the source of FolderB"
   - "FolderC is a duplicate of FolderD"
   - "FolderE has unique changes not in any other version"

### Phase 6: Classification Output

Categorize each folder:

#### KEEP (Unique Versions)
- Properly versioned, standardized folders
- Contains unique code/changes not found elsewhere
- Is the canonical/latest version

#### DUPLICATE (Safe to Archive)
- Identical checksums to another folder
- Extracted archive contents that match existing versions
- Backup copies with no modifications

#### REVIEW (Needs Investigation)
- Has modifications newer than its "parent" version
- Contains unique files not in the standardized version
- Checksum differs but unclear if changes are valuable

#### PROCESSED ARCHIVE (Expanded & Deduplicated)
- Archives that were expanded and compared in Phase 4b
- Duplicate archives moved to `archive/processed_archives/`
- Unique archives expanded to proper `AppName_vX.X.X/` folders

---

## Phase 7: Reversion (Handling Divergent Branches)

When a folder contains **unique modifications** not found in the canonical version, it represents a **divergent development branch** that must be preserved, not archived.

### Identifying Divergent Branches

1. **Check for unique files:**
   ```bash
   diff -rq --exclude=node_modules --exclude=.git --exclude=dist --exclude=.DS_Store /canonical_version /potential_divergent 2>/dev/null | grep "Only in /potential_divergent"
   ```

2. **Check for modified files:**
   ```bash
   diff -rq --exclude=node_modules --exclude=.git --exclude=dist --exclude=.DS_Store /canonical_version /potential_divergent 2>/dev/null | grep "^Files"
   ```

3. **Compare dates:** If the "duplicate" has NEWER modifications than the canonical version, it likely contains additional development work.

### Reversion Actions

For divergent branches with valuable unique content:

1. **Rename to follow naming convention with `-dev` suffix:**
   ```bash
   # Pattern: AppName_vX.X.X-dev
   mv /project/ambiguous_folder /project/AppName_v0.0.3-dev
   ```

   Examples:
   - `dowknee1` → `DOWKnee_v0.0.3-dev` (branched from v0.0.3)
   - `myapp_experimental` → `MyApp_v1.2.0-dev` (branched from v1.2.0)

2. **Document the relationship in VERSION_MAP.md:**
   - Note which version it branched from
   - List unique files/changes
   - Record the modification dates

3. **Do NOT archive** - these contain unique work that may need to be merged later.

---

## Phase 7b: Internal Version Synchronization

After renaming folders to follow the `AppName_vX.X.X` convention, **update the version field inside each project's configuration files** to match.

### Why This Matters

The folder name and internal version should match:
```
Folder: MyApp_v0.0.3/
package.json: "version": "0.0.3"    ✓ CORRECT

Folder: MyApp_v0.0.3/
package.json: "version": "1.0.0"    ✗ MISMATCH - must fix
```

### Version Files by Project Type

| Project Type | Version File | Field/Location |
|--------------|--------------|----------------|
| Node.js/Electron | `package.json` | `"version": "X.X.X"` |
| Python (modern) | `pyproject.toml` | `version = "X.X.X"` |
| Python (legacy) | `setup.py` | `version="X.X.X"` |
| Python (init) | `__init__.py` | `__version__ = "X.X.X"` |
| Rust | `Cargo.toml` | `version = "X.X.X"` |
| Go | `go.mod` or version constant | varies |
| Java/Maven | `pom.xml` | `<version>X.X.X</version>` |
| .NET | `*.csproj` | `<Version>X.X.X</Version>` |

### Synchronization Commands

**Node.js (package.json):**
```bash
# Extract version from folder name and update package.json
FOLDER="AppName_v0.0.3"
VERSION=$(echo "$FOLDER" | sed 's/.*_v//')
cd "$FOLDER"
# Using jq if available:
jq ".version = \"$VERSION\"" package.json > tmp.json && mv tmp.json package.json
# Or using sed:
sed -i "s/\"version\": \"[^\"]*\"/\"version\": \"$VERSION\"/" package.json
```

**Python (pyproject.toml):**
```bash
VERSION="0.0.3"
sed -i "s/^version = \"[^\"]*\"/version = \"$VERSION\"/" pyproject.toml
```

**Python (__init__.py):**
```bash
VERSION="0.0.3"
sed -i "s/__version__ = \"[^\"]*\"/__version__ = \"$VERSION\"/" src/__init__.py
```

### Synchronization Workflow

For each renamed/versioned folder:

1. **Extract version from folder name:**
   ```bash
   VERSION=$(basename "$FOLDER" | sed 's/.*_v//')
   ```

2. **Detect project type** by checking for config files:
   ```bash
   [ -f "package.json" ] && TYPE="node"
   [ -f "pyproject.toml" ] && TYPE="python"
   [ -f "Cargo.toml" ] && TYPE="rust"
   ```

3. **Update the version field** in the appropriate file

4. **Verify the change:**
   ```bash
   grep -i "version" package.json | head -1
   ```

### Pre-Release Suffix Handling

For `-dev`, `-alpha`, `-beta`, `-rc.X` versions:

```
Folder: MyApp_v0.0.3-dev/
package.json: "version": "0.0.3-dev"   ✓ Include the suffix
```

The full version string including suffix should be synchronized.

---

## Phase 8: Archive Operations

After classification, move duplicates to a structured archive rather than deleting.

### Archive Structure

```
project/
├── archive/
│   ├── original_archive_YYYYMMDD.tar.gz    # Keep compressed backups
│   └── duplicates_YYYYMMDD/                 # Dated folder for identified duplicates
│       ├── folder1_dup_of_vX.X.X/
│       ├── folder2_dup_of_vX.X.X/
│       └── extracted_archive_name/
```

### Archive Workflow

1. **Create dated duplicates folder:**
   ```bash
   mkdir -p $ARGUMENTS/archive/duplicates_$(date +%Y%m%d)
   ```

2. **Move duplicates with descriptive names:**
   ```bash
   mv /project/duplicate_folder /project/archive/duplicates_YYYYMMDD/foldername_dup_of_vX.X.X
   mv /project/extracted_folder /project/archive/duplicates_YYYYMMDD/foldername_extracted_archive
   mv /project/empty_folder /project/archive/duplicates_YYYYMMDD/foldername_empty
   ```

### Naming Convention for Archived Duplicates

| Original Location | Archive Name |
|-------------------|--------------|
| Root `folderA/` | `folderA_dup_of_vX.X.X` |
| `archive/folderB/` | `folderB_dup_of_vX.X.X_archive` |
| Extracted archive | `foldername_extracted_archive` |
| Empty folder | `foldername_empty` |

---

## Phase 9: Documentation - VERSION_MAP.md

After reorganization, **update or create** the project's `VERSION_MAP.md` file.

### If VERSION_MAP.md EXISTS:
1. Increment version count if new versions were identified
2. Add entries for new versions (including -dev branches)
3. Update comparison matrix with new columns
4. Document archive contents with relationships
5. Update last modified date

### If VERSION_MAP.md DOES NOT EXIST - CREATE IT:

Use this template and populate with discovered version data:

```markdown
# [AppName] Version Map

**Last Updated:** YYYY-MM-DD
**Total Versions:** X
**Naming Convention:** `AppName_vX.X.X`

---

## Version Inventory

### v0.0.1: Initial Version
- **Folder:** `AppName_v0.0.1/`
- **Created:** YYYY-MM-DD
- **Status:** Legacy
- **Notes:** [Description of this version]

### v0.0.2: [Version Description]
- **Folder:** `AppName_v0.0.2/`
- **Created:** YYYY-MM-DD
- **Status:** Legacy | Development | Production Ready
- **Notes:** [What changed from previous version]

### v0.0.X-dev: Development Branch (if applicable)
- **Folder:** `AppName_v0.0.X-dev/`
- **Branched From:** v0.0.X
- **Created:** YYYY-MM-DD
- **Status:** Experimental/Development
- **Unique Content:**
  - [List unique files or features]
  - [Additional changes not in canonical version]

---

## Version Comparison Matrix

| Version | Files | Size | Key Checksum | Created | Status |
|---------|-------|------|--------------|---------|--------|
| v0.0.1  | XXX   | XX MB| abc123...    | Date    | Legacy |
| v0.0.2  | XXX   | XX MB| def456...    | Date    | Active |

---

## Archive Structure

**Location:** `archive/`

### Preserved Archives
| Archive | Date | Contents |
|---------|------|----------|
| `original_backup.tar.gz` | YYYY-MM-DD | Historical snapshot |

### Archived Duplicates
**Location:** `archive/duplicates_YYYYMMDD/`

| Folder | Original Location | Relationship |
|--------|-------------------|--------------|
| `name_dup_of_v0.0.1` | Root | Duplicate of v0.0.1 |
| `name_extracted_archive` | Root | Extracted archive contents |

---

## Version Lineage

```
v0.0.1 (Original)
  └── v0.0.2 (Evolution)
        ├── v0.0.3 (Current Stable)
        └── v0.0.3-dev (Divergent Branch)
```

---

## Notes

- [Any additional context about version history]
- [Migration notes between versions]
- [Known issues or deprecations]

---

*Generated by repodupecheck analysis on YYYY-MM-DD*
```

### VERSION_MAP.md Location

The `VERSION_MAP.md` file **MUST** be created in the root of the target directory:

```
$ARGUMENTS/VERSION_MAP.md
```

---

## Output Template

### Summary Table

```
| Item               | Type    | Classification | Relationship         | Action                    |
|--------------------|---------|----------------|----------------------|---------------------------|
| Project_v0.0.1/    | Folder  | KEEP           | Canonical v1         | Retain                    |
| Project_v0.0.2/    | Folder  | KEEP           | Canonical v2         | Retain                    |
| project_copy/      | Folder  | DUPLICATE      | = Project_v0.0.1     | Archive folder            |
| project_old/       | Folder  | REVIEW         | v0.0.1 + changes     | Investigate               |
| backup_v1.zip      | Archive | DUPLICATE      | = Project_v0.0.1     | Move to processed/        |
| project_new.tar.gz | Archive | UNIQUE         | New version found    | Expand to Project_v0.0.3/ |
```

### Detailed Findings

For each folder, document:
- **Checksum comparison results**
- **File count differences**
- **Date analysis**
- **Unique files (if any)**
- **Recommendation with reasoning**

### Archive Commands (When Confirmed)

```bash
# Move duplicates to archive after user confirms
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
PROJECT_NAME=$(basename "$PWD")
BACKUP_DIR="/Volumes/apfsRAID2/AI-Pre-Trash/$PROJECT_NAME/$TIMESTAMP"
mkdir -p "$BACKUP_DIR"
mv /path/to/confirmed/duplicate1 "$BACKUP_DIR/"
mv /path/to/confirmed/duplicate2 "$BACKUP_DIR/"
```

---

## Project-Specific Key Files

### Node.js/Electron Projects
- `package.json`, `package-lock.json`, `yarn.lock`
- `src/main/main.js` or `src/index.js`
- `electron-builder.json`

### Python Projects
- `requirements.txt`, `pyproject.toml`, `setup.py`
- `src/__init__.py` or main entry point

### General Projects
- Main config file, primary source entry point
- Build configuration, README.md

---

## Safety Checklist Before Archive/Deletion

- [ ] Verified checksums match between duplicate and canonical version
- [ ] Confirmed no unique files exist in duplicate that aren't in canonical
- [ ] Checked modification dates - duplicate isn't newer with valuable changes
- [ ] Archive/backup exists if needed for historical reference
- [ ] User has explicitly confirmed action is acceptable

---

## Execution Modes

### Analysis Only (Default)
1. List all folders in target directory
2. Read any VERSION_MAP.md or similar documentation
3. Collect checksums and file counts for each folder
4. Build comparison matrix
5. Identify duplicates vs unique versions
6. Present findings with clear recommendations
7. **Wait for user confirmation before any actions**

### Full Workflow (With User Approval)
1. **Discovery:** List all folders and archives, check for existing VERSION_MAP.md
2. **Mapping:** Collect checksums, file counts, dates for each folder
3. **Comparison:** Build matrix, identify relationships between folders
4. **Archive Expansion:** Extract ALL .zip/.tar.gz/.7z archives to temp location
5. **Archive Comparison:** Compare extracted contents against existing versions
6. **Archive Processing:**
   - DUPLICATE archives → Delete extracted, move archive to `archive/processed/`
   - UNIQUE archives → Rename extracted to `AppName_vX.X.X`, delete original archive
7. **Classification:** Categorize remaining folders as KEEP/DUPLICATE/REVIEW
8. **Standardization:** Rename folders to `AppName_vX.X.X` convention
9. **Reversion:** Rename divergent branches to `AppName_vX.X.X-dev` naming
10. **Version Sync:** Update internal version files (package.json, pyproject.toml, etc.) to match folder version
11. **Folder Archive:** Create dated duplicates folder, move confirmed duplicate folders
12. **Documentation:** Update existing VERSION_MAP.md **OR create new one** using template
13. **Verification:** List final structure - should have ZERO archives, only properly named version folders

---

**IMPORTANT:**
- Always preserve at least one copy of each unique version
- When in doubt, classify as REVIEW rather than DUPLICATE
- **Archives are NOT preserved by default** - they are expanded and compared:
  - Duplicate archives → moved to `archive/processed_archives/`
  - Unique archives → expanded to proper version folders, original deleted
- Goal: **Zero archives at completion** - only properly named `AppName_vX.X.X/` folders
- Never delete without explicit user confirmation

**BEGIN ANALYSIS OF:** $ARGUMENTS
