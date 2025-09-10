#!/usr/bin/env python3
"""claude-buddy-guardian: PreToolUse hook.

Creates a timestamped backup of any file before Edit/Write/MultiEdit modifies it.
Keeps the 5 most recent backups per file, auto-prunes older ones.
"""

import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

MAX_BACKUPS = 5


def main():
    try:
        input_data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        sys.exit(0)

    tool_name = input_data.get("tool_name", "")
    tool_input = input_data.get("tool_input", {})

    # Get file path from tool input
    file_path = tool_input.get("file_path", "")
    if not file_path:
        sys.exit(0)

    source = Path(file_path)

    # Only backup if file exists (new files don't need backup)
    if not source.exists() or not source.is_file():
        sys.exit(0)

    # Skip backup files themselves
    if ".backup." in source.name:
        sys.exit(0)

    # Skip files in temp/cache directories
    skip_dirs = {"/tmp", "/var/tmp", "__pycache__", "node_modules", ".cache"}
    if any(skip in str(source) for skip in skip_dirs):
        sys.exit(0)

    # Create backup
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = source.parent / f"{source.name}.backup.{timestamp}"

    try:
        shutil.copy2(str(source), str(backup_path))
    except (PermissionError, OSError):
        sys.exit(0)

    # Prune old backups (keep MAX_BACKUPS most recent)
    pattern = f"{source.name}.backup.*"
    backups = sorted(source.parent.glob(pattern))

    if len(backups) > MAX_BACKUPS:
        for old_backup in backups[:-MAX_BACKUPS]:
            try:
                old_backup.unlink()
            except (PermissionError, OSError):
                pass

    sys.exit(0)


if __name__ == "__main__":
    main()
