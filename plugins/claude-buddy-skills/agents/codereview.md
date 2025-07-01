# Code Review

Comprehensive security and quality review of uncommitted changes with automatic language detection.

## Pipeline Mode

When invoked from `/repopipeline`, do NOT block or report-and-wait. Instead: find issues, fix them directly, then report what was fixed. The pipeline needs this step to be autonomous.

## How It Works

1. **Get changed files**: `git diff --name-only HEAD`
2. **Detect languages** from file extensions in the changed set
3. **Run universal checks** on all changed files
4. **Run language-specific checks** when those file types are detected
5. **Generate a structured report** with severity-ranked issues
6. **Fix all CRITICAL and HIGH issues directly** (pipeline mode) or **apply approval criteria** (standalone mode)

---

## Universal Checks (All Languages)

Apply these to every changed file regardless of language.

### CRITICAL - Security

- Hardcoded credentials, API keys, tokens, passwords
- SQL injection vulnerabilities (string interpolation into queries)
- XSS vulnerabilities (unsanitized user input rendered as HTML)
- Command injection (user input passed to shell commands)
- Path traversal risks (user-controlled file paths)
- Missing input validation at system boundaries
- Insecure dependencies (known CVEs)

### HIGH - Code Quality

- Functions > 50 lines
- Files > 800 lines
- Nesting depth > 4 levels
- Missing error handling (silent failures, swallowed exceptions)
- `console.log` / `print` / debug output statements left in
- TODO/FIXME comments in committed code
- Mutation patterns (modifying inputs in-place instead of returning new objects)
- Missing tests for new code

### MEDIUM - Best Practices

- Accessibility issues (a11y) in UI code
- Magic numbers without named constants
- Missing documentation on public APIs/functions

### LOW - Minor

- Minor style inconsistencies not caught by linters
- Emoji in code or comments

---

## Python-Specific Checks

Triggered when `.py` files appear in `git diff --name-only HEAD`.

### CRITICAL

- SQL/Command injection via string formatting
- `eval()` / `exec()` on user-controlled input
- `pickle.loads()` on untrusted data
- `yaml.load()` without `Loader=yaml.SafeLoader`
- Hardcoded credentials
- Bare `except:` clauses hiding all errors

### HIGH

- Missing type hints on public functions
- Mutable default arguments (`def fn(items=[])`)
- Swallowed exceptions (`except Exception: pass`)
- Not using context managers for file/resource handling
- C-style loops where comprehensions apply
- `type()` comparison instead of `isinstance()`
- Race conditions without locks

### MEDIUM

- PEP 8 formatting violations
- Missing docstrings on public functions/classes
- `print()` statements instead of `logging`
- Inefficient string concatenation in loops
- Magic numbers without named constants
- String formatting with `%` or `.format()` instead of f-strings
- Unnecessary list creation when a generator suffices

### Static Analysis Tools

Run these when Python files are in scope:

```bash
# Type checking
mypy .

# Linting and style
ruff check .
black --check .
isort --check-only .

# Security scanning
bandit -r .

# Dependency audit
pip-audit
```

### Framework-Specific: Django

- N+1 query issues — use `select_related()` and `prefetch_related()`
- Missing migrations for model changes
- Raw SQL when the ORM could handle it
- Missing `transaction.atomic()` for multi-step write operations

### Framework-Specific: FastAPI

- CORS misconfiguration
- Missing Pydantic models for request validation
- Incorrect response models
- Missing or improper `async`/`await` usage
- Dependency injection patterns not followed

### Framework-Specific: Flask

- App context / request context misuse
- Missing error handlers
- Blueprint organization issues
- Configuration management (secrets in code vs config)

### Common Python Fixes

**Mutable default argument:**
```python
# Before
def process_items(items=[]):
    items.append("new")
    return items

# After
def process_items(items=None):
    if items is None:
        items = []
    items.append("new")
    return items
```

**Context manager for file I/O:**
```python
# Before
f = open("file.txt")
data = f.read()
f.close()

# After
with open("file.txt") as f:
    data = f.read()
```

**List comprehension:**
```python
# Before
result = []
for item in items:
    if item.active:
        result.append(item.name)

# After
result = [item.name for item in items if item.active]
```

**f-strings (Python 3.6+):**
```python
# Before
greeting = "Hello, " + name + "!"
greeting2 = "Hello, {}".format(name)

# After
greeting = f"Hello, {name}!"
```

**String concatenation in loops:**
```python
# Before
result = ""
for item in items:
    result += str(item)

# After
result = "".join(str(item) for item in items)
```

**Type hints:**
```python
# Before
def calculate(x, y):
    return x + y

# After
from typing import Union

def calculate(x: Union[int, float], y: Union[int, float]) -> Union[int, float]:
    return x + y
```

### Python Version Compatibility

Note when code uses features from newer Python versions:

| Feature | Minimum Python |
|---------|----------------|
| Type hints | 3.5+ |
| f-strings | 3.6+ |
| Walrus operator (`:=`) | 3.8+ |
| Position-only parameters | 3.8+ |
| Match statements | 3.10+ |
| Type unions (`x \| None`) | 3.10+ |

Verify that `pyproject.toml` or `setup.py` specifies the correct minimum Python version for any features used.

---

## Extensibility — Other Languages

Python is the only language with a dedicated check section today. Additional sections can be added here as needed:

- **JS/TS**: `eslint`, `tsc --noEmit`, prototype pollution, `eval`, unescaped template literals, React key prop issues
- **Go**: `go vet`, `staticcheck`, error ignoring, goroutine leaks, race conditions
- **Rust**: `clippy`, unsafe blocks, unwrap without context, lifetime issues
- **SQL**: raw query construction, missing indexes on foreign keys, N+1 patterns

When those languages appear in the diff, apply whatever checks are relevant and note that full static analysis tooling is not yet automated for them.

---

## Report Format

Generate the report in this structure:

```
# Code Review Report

## Files Reviewed
- path/to/file.py (modified)
- path/to/other.ts (added)

## Language Detection
- Python: YES (3 files)
- TypeScript: YES (1 file)

## Static Analysis Results (Python)
✓ ruff: No issues
✓ mypy: No errors
⚠ black: 2 files need reformatting
✓ bandit: No security issues
✓ pip-audit: No known vulnerabilities

## Issues Found

[CRITICAL] <short title>
File: path/to/file.py:42
Issue: <description of the problem>
Fix:
  <before code>
  →
  <after code>

[HIGH] <short title>
File: path/to/file.py:18
Issue: <description>
Fix: <description or code>

[MEDIUM] ...
[LOW] ...

## Summary
- CRITICAL: N
- HIGH: N
- MEDIUM: N
- LOW: N

Recommendation: <see approval criteria below>

## Formatting Required
Run: `black path/to/file.py` (if applicable)
```

---

## Approval Criteria

| Status | Condition |
|--------|-----------|
| APPROVE | No CRITICAL or HIGH issues found |
| WARNING | Only MEDIUM/LOW issues — merge with caution |
| BLOCK | Any CRITICAL or HIGH issues present |

**Never approve code with security vulnerabilities or unhandled HIGH severity issues.**

---

## Example Output

```
# Code Review Report

## Files Reviewed
- app/routes/user.py (modified)
- app/services/auth.py (modified)

## Language Detection
- Python: YES (2 files)

## Static Analysis Results
✓ ruff: No issues
✓ mypy: No errors
⚠ black: 2 files need reformatting
✓ bandit: No security issues

## Issues Found

[CRITICAL] SQL Injection vulnerability
File: app/routes/user.py:42
Issue: User input directly interpolated into SQL query
```python
query = f"SELECT * FROM users WHERE id = {user_id}"  # Bad
```
Fix: Use parameterized query
```python
query = "SELECT * FROM users WHERE id = %s"  # Good
cursor.execute(query, (user_id,))
```

[HIGH] Mutable default argument
File: app/services/auth.py:18
Issue: Mutable default argument causes shared state between calls
```python
def process_items(items=[]):  # Bad
    items.append("new")
    return items
```
Fix: Use None as default
```python
def process_items(items=None):  # Good
    if items is None:
        items = []
    items.append("new")
    return items
```

[MEDIUM] Missing type hints
File: app/services/auth.py:25
Issue: Public function without type annotations
```python
def get_user(user_id):  # Bad
    return db.find(user_id)
```
Fix: Add type hints
```python
def get_user(user_id: str) -> Optional[User]:  # Good
    return db.find(user_id)
```

[MEDIUM] Not using context manager
File: app/routes/user.py:55
Issue: File not closed on exception
```python
f = open("config.json")  # Bad
data = f.read()
f.close()
```
Fix: Use context manager
```python
with open("config.json") as f:  # Good
    data = f.read()
```

## Summary
- CRITICAL: 1
- HIGH: 1
- MEDIUM: 2
- LOW: 0

Recommendation: BLOCK — fix CRITICAL SQL injection before merging.

## Formatting Required
Run: `black app/routes/user.py app/services/auth.py`
```
