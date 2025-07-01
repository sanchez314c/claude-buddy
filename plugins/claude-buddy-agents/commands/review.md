---
description: Run dialectic code review on uncommitted changes
argument-hint: Optional file path or scope
---

# Code Review

Run the **code-reviewer** agent on the current changes.

## Context
- Current git status: !`git status --short`
- Changed files: !`git diff --name-only HEAD`

## Instructions

1. If $ARGUMENTS specifies a file or path, focus on that
2. Otherwise, review all uncommitted changes
3. Use the code-reviewer agent for the actual review
4. Present findings grouped by severity
5. Offer to fix any issues found
