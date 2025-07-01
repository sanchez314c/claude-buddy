---
description: "Ultimate Multi-Stack Linting - Run every lint/quality tool for detected tech stack"
argument-hint: "[path] [--fix] [--security] [--strict] [--report]"
allowed-tools:
  - Glob
  - Grep
  - Read
  - Write
  - Edit
  - Bash
  - Task
model-invocable: false
hooks:
  post_tool_use:
    - tools: [Bash]
      command: "python3 ~/.claude/hooks/validators/lint-validator.py"
  stop:
    - command: "python3 ~/.claude/hooks/validators/lint-validator.py"
---

# ULTIMATE LINT PROTOCOL

You are executing an exhaustive, multi-stack linting operation. This is not a simple lint - this is a COMPREHENSIVE code quality audit using EVERY applicable tool for the detected technology stack.

**Target Path**: $ARGUMENTS (default: current directory)

Parse arguments:
- `--fix` = Auto-fix issues where supported
- `--security` = Include security-focused linting (slower but thorough)
- `--strict` = Treat warnings as errors, zero tolerance
- `--report` = Generate detailed markdown report at `LINT_REPORT.md`

---

## PHASE 1: TECHNOLOGY STACK DETECTION

Scan the target directory and identify ALL technologies present. Check for these indicators:

### Language Detection Matrix

| Technology | Detection Files |
|------------|-----------------|
| **Python** | `*.py`, `pyproject.toml`, `setup.py`, `requirements.txt`, `Pipfile`, `poetry.lock`, `.python-version` |
| **JavaScript** | `*.js`, `*.mjs`, `*.cjs`, `package.json`, `.npmrc` |
| **TypeScript** | `*.ts`, `*.tsx`, `tsconfig.json` |
| **Go** | `*.go`, `go.mod`, `go.sum` |
| **Rust** | `*.rs`, `Cargo.toml`, `Cargo.lock` |
| **Java** | `*.java`, `pom.xml`, `build.gradle`, `build.gradle.kts` |
| **Kotlin** | `*.kt`, `*.kts` |
| **C/C++** | `*.c`, `*.cpp`, `*.cc`, `*.cxx`, `*.h`, `*.hpp`, `CMakeLists.txt`, `Makefile` |
| **C#** | `*.cs`, `*.csproj`, `*.sln` |
| **Ruby** | `*.rb`, `Gemfile`, `Rakefile`, `.ruby-version` |
| **PHP** | `*.php`, `composer.json` |
| **Swift** | `*.swift`, `Package.swift` |
| **Scala** | `*.scala`, `build.sbt` |
| **Elixir** | `*.ex`, `*.exs`, `mix.exs` |
| **Haskell** | `*.hs`, `*.cabal`, `stack.yaml` |
| **Lua** | `*.lua`, `.luacheckrc` |
| **Perl** | `*.pl`, `*.pm` |
| **R** | `*.R`, `*.Rmd`, `DESCRIPTION` |
| **Julia** | `*.jl`, `Project.toml` |
| **Zig** | `*.zig`, `build.zig` |
| **Nim** | `*.nim`, `*.nimble` |
| **V** | `*.v`, `v.mod` |
| **Dart/Flutter** | `*.dart`, `pubspec.yaml` |
| **Shell** | `*.sh`, `*.bash`, `*.zsh`, `*.fish` |
| **PowerShell** | `*.ps1`, `*.psm1` |
| **SQL** | `*.sql` |
| **GraphQL** | `*.graphql`, `*.gql` |
| **Protobuf** | `*.proto` |
| **Terraform** | `*.tf`, `*.tfvars` |
| **Ansible** | `*.yml` in `playbooks/`, `roles/`, `ansible.cfg` |
| **Kubernetes** | `*.yaml` with `apiVersion:`, `kind:` |
| **Docker** | `Dockerfile*`, `docker-compose*.yml`, `.dockerignore` |
| **Helm** | `Chart.yaml`, `values.yaml` in charts/ |

### Config/Data Detection

| Type | Detection Files |
|------|-----------------|
| **YAML** | `*.yaml`, `*.yml` |
| **JSON** | `*.json` |
| **TOML** | `*.toml` |
| **XML** | `*.xml` |
| **INI** | `*.ini`, `*.cfg`, `*.conf` |
| **Markdown** | `*.md`, `*.markdown` |
| **HTML** | `*.html`, `*.htm` |
| **CSS** | `*.css` |
| **SCSS/SASS** | `*.scss`, `*.sass` |
| **LESS** | `*.less` |
| **ENV** | `.env*` |

Create a list: `DETECTED_STACKS` containing all found technologies.

---

## PHASE 2: TOOL AVAILABILITY CHECK

For each detected stack, verify which linting tools are available. Use `command -v` or `which` to check.

### Master Tool Registry

```
PYTHON_TOOLS=(
    "ruff"           # Ultra-fast Python linter (replaces flake8, isort, pyupgrade, and more)
    "pylint"         # Comprehensive Python linter
    "flake8"         # Style guide enforcement
    "mypy"           # Static type checker
    "pyright"        # Microsoft's type checker
    "bandit"         # Security linter
    "black"          # Code formatter (--check mode)
    "isort"          # Import sorter (--check mode)
    "pydocstyle"     # Docstring checker
    "vulture"        # Dead code finder
    "safety"         # Dependency vulnerability checker
    "pip-audit"      # Dependency audit
    "radon"          # Complexity checker
    "xenon"          # Complexity threshold enforcer
    "pyroma"         # Package quality checker
    "dodgy"          # Security issue finder
    "prospector"     # Meta-linter
)

JAVASCRIPT_TOOLS=(
    "eslint"         # Primary JS/TS linter
    "biome"          # Fast linter/formatter (Rome successor)
    "prettier"       # Code formatter (--check mode)
    "jshint"         # JavaScript linter
    "standard"       # JavaScript Standard Style
    "xo"             # Opinionated linter
    "npm"            # npm audit for vulnerabilities
    "yarn"           # yarn audit for vulnerabilities
    "pnpm"           # pnpm audit for vulnerabilities
    "depcheck"       # Unused dependency checker
    "madge"          # Circular dependency checker
    "unimported"     # Find unused files
)

TYPESCRIPT_TOOLS=(
    "tsc"            # TypeScript compiler (--noEmit for type check)
    "eslint"         # With TypeScript parser
    "biome"          # TypeScript support
    "ts-prune"       # Find unused exports
    "type-coverage"  # Type coverage reporter
)

GO_TOOLS=(
    "golangci-lint"  # Meta-linter (runs 50+ linters)
    "go vet"         # Built-in static analysis
    "staticcheck"    # Advanced static analysis
    "errcheck"       # Unchecked error finder
    "ineffassign"    # Ineffectual assignment finder
    "deadcode"       # Dead code finder
    "gofmt"          # Format checker (-l mode)
    "goimports"      # Import formatter
    "gosec"          # Security checker
    "govulncheck"    # Vulnerability checker
    "golint"         # Style checker (deprecated but useful)
    "revive"         # golint replacement
    "gocritic"       # Opinionated linter
    "misspell"       # Spelling checker
)

RUST_TOOLS=(
    "cargo clippy"   # Official Rust linter
    "cargo check"    # Fast compilation check
    "cargo fmt"      # Rustfmt (--check mode)
    "cargo audit"    # Security vulnerability checker
    "cargo deny"     # Dependency policy checker
    "cargo outdated" # Outdated dependency checker
    "cargo geiger"   # Unsafe code finder
    "cargo machete"  # Unused dependency finder
)

JAVA_TOOLS=(
    "checkstyle"     # Style checker
    "pmd"            # Source code analyzer
    "spotbugs"       # Bug finder
    "error-prone"    # Compile-time bug detector
    "google-java-format" # Formatter (--dry-run mode)
    "gradle"         # gradle check task
    "mvn"            # maven verify phase
)

C_CPP_TOOLS=(
    "clang-tidy"     # Clang static analyzer
    "cppcheck"       # C/C++ static analysis
    "cpplint"        # Google C++ style checker
    "include-what-you-use" # Header inclusion checker
    "clang-format"   # Formatter (--dry-run mode)
    "scan-build"     # Clang static analyzer wrapper
    "flawfinder"     # Security flaw finder
    "rats"           # Rough Auditing Tool for Security
    "splint"         # C static checker
    "infer"          # Facebook's static analyzer
)

CSHARP_TOOLS=(
    "dotnet format"  # .NET formatter/analyzer
    "roslynator"     # Roslyn-based analyzer
    "stylecop"       # Style checker
    "sonarscanner"   # SonarQube scanner
)

RUBY_TOOLS=(
    "rubocop"        # Ruby linter/formatter
    "reek"           # Code smell detector
    "flay"           # Duplicate code finder
    "flog"           # Complexity checker
    "brakeman"       # Security scanner (Rails)
    "bundler-audit"  # Dependency vulnerability checker
    "rails_best_practices" # Rails-specific checker
    "rubycritic"     # Quality reporter
    "sorbet"         # Type checker
    "steep"          # Type checker
)

PHP_TOOLS=(
    "phpstan"        # Static analysis
    "psalm"          # Static analysis with type inference
    "phpcs"          # Code sniffer (style)
    "phpcbf"         # Code beautifier
    "phpmd"          # Mess detector
    "phan"           # Static analyzer
    "php-cs-fixer"   # Formatter
    "phpunit"        # Test runner with coverage
    "composer"       # composer audit
    "security-checker" # Symfony security checker
)

SWIFT_TOOLS=(
    "swiftlint"      # Swift linter
    "swiftformat"    # Swift formatter
    "periphery"      # Unused code finder
)

SHELL_TOOLS=(
    "shellcheck"     # Shell script analysis
    "shfmt"          # Shell formatter
    "bashate"        # Bash style checker
    "checkbashisms"  # POSIX compliance checker
)

DOCKER_TOOLS=(
    "hadolint"       # Dockerfile linter
    "dockle"         # Container image linter
    "trivy"          # Vulnerability scanner
    "grype"          # Vulnerability scanner
    "dive"           # Image efficiency analyzer
)

KUBERNETES_TOOLS=(
    "kubeval"        # Kubernetes manifest validator
    "kube-linter"    # Kubernetes linter
    "kubeconform"    # Kubernetes schema validator
    "pluto"          # Deprecated API finder
    "polaris"        # Best practices checker
    "kube-score"     # Static code analysis
    "conftest"       # Policy testing
)

TERRAFORM_TOOLS=(
    "terraform fmt"  # Terraform formatter (-check mode)
    "terraform validate" # Configuration validator
    "tflint"         # Terraform linter
    "tfsec"          # Security scanner
    "checkov"        # Policy-as-code scanner
    "terrascan"      # Security scanner
    "infracost"      # Cost estimation
)

ANSIBLE_TOOLS=(
    "ansible-lint"   # Ansible linter
    "yamllint"       # YAML linter
)

UNIVERSAL_TOOLS=(
    "editorconfig-checker" # EditorConfig compliance
    "codespell"      # Typo finder
    "cspell"         # Code spell checker
    "misspell"       # Commonly misspelled words
    "typos"          # Fast typo finder
    "detect-secrets" # Secret detection
    "gitleaks"       # Git secret scanner
    "trufflehog"     # Credential scanner
    "semgrep"        # Multi-language static analysis
    "megalinter"     # Meta-linter runner
    "pre-commit"     # Hook runner (--all-files)
    "actionlint"     # GitHub Actions linter
    "alex"           # Insensitive language checker
    "write-good"     # English prose linter
)

CONFIG_TOOLS=(
    "yamllint"       # YAML linter
    "jsonlint"       # JSON validator
    "jq"             # JSON processor (validation mode)
    "yq"             # YAML processor (validation mode)
    "taplo"          # TOML linter/formatter
    "xmllint"        # XML validator
    "dotenv-linter"  # .env file linter
)

MARKUP_TOOLS=(
    "markdownlint"   # Markdown linter (mdl or markdownlint-cli)
    "markdown-link-check" # Link validator
    "remark"         # Markdown processor/linter
    "textlint"       # Natural language linter
    "proselint"      # Prose linter
    "vale"           # Prose style linter
)

WEB_TOOLS=(
    "htmlhint"       # HTML linter
    "html-validate"  # HTML validator
    "stylelint"      # CSS/SCSS/LESS linter
    "csslint"        # CSS linter
    "sass-lint"      # SASS linter (deprecated)
    "postcss"        # CSS processor
    "lighthouse"     # Performance/accessibility audit
    "pa11y"          # Accessibility testing
    "axe"            # Accessibility testing
)

SQL_TOOLS=(
    "sqlfluff"       # SQL linter/formatter
    "sql-lint"       # SQL linter
    "squawk"         # PostgreSQL migration linter
)

GRAPHQL_TOOLS=(
    "graphql-schema-linter" # Schema linter
    "graphql-inspector"     # Schema inspector
)

PROTOBUF_TOOLS=(
    "buf"            # Protobuf linter/formatter
    "protolint"      # Protobuf linter
)
```

For each detected stack, check tool availability and record:
- `AVAILABLE_TOOLS` = tools found on system
- `MISSING_TOOLS` = tools not found (report these)

---

## PHASE 3: EXECUTE LINTING OPERATIONS

Run ALL available tools for ALL detected stacks. Execute in this order:

### 3.1 Formatters First (Check Mode)

Run formatters in check/dry-run mode to detect formatting issues without modifying files (unless `--fix` is specified):

```bash
# Python
black --check --diff .
isort --check-only --diff .
ruff format --check .

# JavaScript/TypeScript
prettier --check "**/*.{js,jsx,ts,tsx,json,css,scss,md}"
biome check .

# Go
gofmt -l .
goimports -l .

# Rust
cargo fmt --check

# And so on for each detected language...
```

If `--fix` flag is present, run formatters in fix mode FIRST before linting.

### 3.2 Type Checkers

```bash
# Python
mypy . --strict --show-error-codes
pyright .

# TypeScript
tsc --noEmit --strict

# Ruby
sorbet tc

# PHP
phpstan analyse --level=max
psalm --show-info=true
```

### 3.3 Primary Linters

Execute the main linter for each language:

```bash
# Python (use ruff as primary - it's fast and comprehensive)
ruff check . --output-format=grouped
pylint **/*.py --output-format=colorized

# JavaScript/TypeScript
eslint . --ext .js,.jsx,.ts,.tsx --format=stylish
biome lint .

# Go (golangci-lint runs 50+ linters)
golangci-lint run --enable-all ./...

# Rust
cargo clippy --all-targets --all-features -- -D warnings

# Java
./gradlew check || mvn verify
checkstyle -c /google_checks.xml src/

# C/C++
clang-tidy **/*.{c,cpp,cc,cxx,h,hpp}
cppcheck --enable=all --error-exitcode=1 .

# Ruby
rubocop --format=progress

# PHP
phpcs --standard=PSR12 .
phpmd . text cleancode,codesize,controversial,design,naming,unusedcode

# Shell
shellcheck **/*.sh

# And continue for all detected languages...
```

### 3.4 Security Linting (if `--security` flag)

```bash
# Universal
semgrep --config=auto .
gitleaks detect --source=. --verbose
detect-secrets scan .
trufflehog filesystem . --only-verified

# Python
bandit -r . -ll
safety check
pip-audit

# JavaScript/Node
npm audit --audit-level=moderate
snyk test

# Go
gosec ./...
govulncheck ./...

# Rust
cargo audit
cargo deny check

# Ruby
brakeman --no-pager
bundler-audit check

# PHP
composer audit
security-checker security:check

# Docker
trivy fs .
grype .

# Terraform
tfsec .
checkov -d .
terrascan scan
```

### 3.5 Complexity & Quality Metrics

```bash
# Python
radon cc . -a -s         # Cyclomatic complexity
radon mi . -s            # Maintainability index
xenon . --max-absolute B # Complexity threshold

# JavaScript
eslint . --format=json | npx eslint-formatter-summary

# Go
gocyclo -over 15 .
gocritic check ./...

# Ruby
flog .
flay .
rubycritic .

# General
tokei .                  # Lines of code
cloc .                   # Alternative LOC counter
```

### 3.6 Dead Code & Unused Dependencies

```bash
# Python
vulture .
dead .

# JavaScript
depcheck
unimported
madge --circular .

# TypeScript
ts-prune

# Go
deadcode ./...

# Rust
cargo machete

# Ruby
debride .
```

### 3.7 Configuration & Data Files

```bash
# YAML
yamllint .

# JSON
find . -name "*.json" -exec jsonlint -q {} \;

# TOML
taplo check

# XML
find . -name "*.xml" -exec xmllint --noout {} \;

# Markdown
markdownlint "**/*.md"
markdown-link-check **/*.md

# .env files
dotenv-linter .

# EditorConfig
editorconfig-checker

# GitHub Actions
actionlint
```

### 3.8 Docker & Infrastructure

```bash
# Dockerfiles
hadolint Dockerfile*

# Docker Compose
docker-compose config -q

# Kubernetes
kubeval -d k8s/
kube-linter lint k8s/
kubeconform k8s/

# Terraform
terraform fmt -check -recursive
terraform validate
tflint --recursive

# Ansible
ansible-lint
```

---

## PHASE 4: AGGREGATE RESULTS

Collect ALL output into a structured report. Track:

```
LINT_RESULTS = {
    "summary": {
        "total_files_scanned": N,
        "total_issues": N,
        "errors": N,
        "warnings": N,
        "info": N,
        "fixed": N  (if --fix)
    },
    "by_tool": {
        "tool_name": {
            "status": "pass|fail|warn|skipped",
            "issues": N,
            "duration": "Xs",
            "output": "..."
        }
    },
    "by_severity": {
        "critical": [...],
        "error": [...],
        "warning": [...],
        "info": [...]
    },
    "by_file": {
        "path/to/file.ext": [
            {"line": N, "col": N, "tool": "...", "rule": "...", "message": "...", "severity": "..."}
        ]
    },
    "security_findings": [...],
    "missing_tools": [...],
    "recommendations": [...]
}
```

---

## PHASE 5: OUTPUT REPORT

### Console Output (Always)

Display a summary table:

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                           LINT PROTOCOL RESULTS                              ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  Target:     /path/to/project                                                ║
║  Stacks:     Python, TypeScript, Docker, Kubernetes                          ║
║  Duration:   45.2s                                                           ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                              ║
║  SUMMARY                                                                     ║
║  ───────────────────────────────────────────────────────────────────────────║
║  Files Scanned:    247                                                       ║
║  Total Issues:     83                                                        ║
║    Critical:       2   ████░░░░░░                                            ║
║    Errors:         15  ████████░░                                            ║
║    Warnings:       41  ████████████████████░░░░░░                            ║
║    Info:           25  ████████████░░░░░░░░░░░░░░                            ║
║                                                                              ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  TOOL RESULTS                                                                ║
║  ───────────────────────────────────────────────────────────────────────────║
║  Tool              Status    Issues    Time                                  ║
║  ─────────────────────────────────────────────────────────                   ║
║  ruff              FAIL      23        0.4s                                  ║
║  mypy              FAIL      8         2.1s                                  ║
║  eslint            WARN      12        1.8s                                  ║
║  prettier          FAIL      15        0.6s                                  ║
║  hadolint          PASS      0         0.1s                                  ║
║  shellcheck        WARN      5         0.2s                                  ║
║  yamllint          PASS      0         0.3s                                  ║
║  bandit            FAIL      2         1.2s   [SECURITY]                     ║
║  gitleaks          PASS      0         3.4s   [SECURITY]                     ║
║  ...                                                                         ║
║                                                                              ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  CRITICAL ISSUES (Require Immediate Attention)                               ║
║  ───────────────────────────────────────────────────────────────────────────║
║  [SECURITY] src/auth/login.py:45 - Potential SQL injection (bandit:B608)    ║
║  [SECURITY] config/secrets.yaml:12 - Hardcoded password detected            ║
║                                                                              ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  TOP FILES BY ISSUES                                                         ║
║  ───────────────────────────────────────────────────────────────────────────║
║  src/legacy/old_handler.py          18 issues                                ║
║  src/components/DataTable.tsx       12 issues                                ║
║  scripts/deploy.sh                  8 issues                                 ║
║                                                                              ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  MISSING TOOLS (Install for better coverage)                                 ║
║  ───────────────────────────────────────────────────────────────────────────║
║  Python:     vulture, xenon, pyright                                         ║
║  Security:   trivy, semgrep, trufflehog                                      ║
║                                                                              ║
║  Install with:                                                               ║
║    pip install vulture xenon pyright                                         ║
║    brew install trivy semgrep trufflehog                                     ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

### Markdown Report (if `--report` flag)

Generate `LINT_REPORT.md` with:
- Full executive summary
- Complete issue listing by file
- Tool-by-tool breakdown
- Security findings section
- Recommendations for improvement
- Commands to fix issues
- Timestamp and configuration used

---

## PHASE 6: EXIT STATUS

Determine exit behavior based on findings:

| Condition | Exit | Action |
|-----------|------|--------|
| `--strict` + any issues | Non-zero | Report failure |
| Critical/Error issues found | Non-zero | Report failure |
| Only warnings/info | Zero | Report success with warnings |
| No issues | Zero | Report clean |

---

## EXECUTION NOTES

1. **Parallelization**: Run independent linters in parallel where possible using background processes or GNU parallel
2. **Caching**: Respect tool caches (e.g., mypy cache, eslint cache) for faster subsequent runs
3. **Timeouts**: Set reasonable timeouts (60s default) per tool to prevent hangs
4. **Graceful Degradation**: If a tool fails/crashes, log it and continue with others
5. **Output Deduplication**: Some tools report overlapping issues - deduplicate in final report
6. **Config Files**: Respect existing config files (.eslintrc, pyproject.toml, .golangci.yml, etc.)

---

## BEGIN LINT PROTOCOL

Execute all phases sequentially. Be thorough. Be relentless. Miss nothing.

**LINT EVERYTHING.**
