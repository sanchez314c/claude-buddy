# Timestamp Backup Command

Create a full timestamped zip backup of the current project into an `/archive` folder within the project directory.

## Instructions

1. Create the `archive` directory in the current project root if it doesn't exist
2. Generate a timestamp in format `YYYYMMDD_HHMMSS`
3. Create a zip archive named `{timestamp}.zip` (timestamp-only, no project name prefix)
4. **IMPORTANT**: First check actual folder names in the project (use `ls`) to identify the correct exclusion patterns (watch for hyphens vs underscores)

## Standard Exclusions

Exclude all of the following from the backup. **CRITICAL: Use `*/` recursive wildcards** for directories that may appear nested (e.g. `python/.venv/`, `packages/app/node_modules/`):

- `node_modules/*` AND `*/node_modules/*` - Node.js dependencies (may be nested)
- `.git/*` - Git repository data
- `dist/*` - Distribution builds
- `dist-electron/*` - Electron distribution builds
- `build/*` - Build outputs
- `build-temp/*` - Temporary build files
- `build_temp/*` - Temporary build files (underscore variant)
- `out/*` - Output directories
- `release/*` - Release builds
- `*.env` - Environment files
- `env/*` AND `*/env/*` - Python virtual environments (may be nested)
- `venv/*` AND `*/venv/*` - Python virtual environments (may be nested)
- `.venv/*` AND `*/.venv/*` - Python virtual environments (may be nested)
- `__pycache__/*` AND `*/__pycache__/*` - Python cache (may be nested)
- `*.pyc` - Python compiled files
- `.cache/*` - Cache directories
- `archive/*` - Don't include previous archives
- `*.log` - Log files
- `.DS_Store` - macOS metadata
- `*.tmp` - Temporary files
- `tmp/*` - Temporary directories
- `temp/*` - Temporary directories
- `.next/*` - Next.js build
- `.nuxt/*` - Nuxt.js build
- `coverage/*` - Test coverage reports
- `.pytest_cache/*` - Pytest cache
- `target/*` - Rust/Java build output
- `vendor/*` - Go/PHP vendor dependencies (optional, ask user)

## Execution

Run a zip command similar to:

```bash
mkdir -p archive && TIMESTAMP=$(date +"%Y%m%d_%H%M%S") && zip -r "archive/${TIMESTAMP}.zip" . -x "node_modules/*" -x "*/node_modules/*" -x ".git/*" -x "dist/*" -x "dist-electron/*" -x "build/*" -x "build-temp/*" -x "build_temp/*" -x "out/*" -x "release/*" -x "*.env" -x "env/*" -x "*/env/*" -x "venv/*" -x "*/venv/*" -x ".venv/*" -x "*/.venv/*" -x "__pycache__/*" -x "*/__pycache__/*" -x "*.pyc" -x ".cache/*" -x "archive/*" -x "*.log" -x ".DS_Store" -x "*.tmp" -x "tmp/*" -x "temp/*" -x ".next/*" -x ".nuxt/*" -x "coverage/*" -x ".pytest_cache/*" -x "target/*" && ls -lh archive/*.zip | tail -1
```

## Output

Report the following upon completion:
- Archive filename and path
- Archive size
- List of exclusion categories applied

## Optional Arguments

$ARGUMENTS

If the user provides additional folder names to exclude, add them to the exclusion list.

Example: `/backup exclude vendor cargo-cache` would add `-x "vendor/*" -x "cargo-cache/*"` to the command.
