#!/usr/bin/env bash
# Spawn a new Claude Code worker in a Kitty terminal tab
# Usage: spawn-kitty-worker.sh <task-title> <task-prompt> [working-dir]

set -euo pipefail

TITLE="${1:?Usage: spawn-kitty-worker.sh <title> <prompt> [cwd]}"
PROMPT="${2:?Usage: spawn-kitty-worker.sh <title> <prompt> [cwd]}"
CWD="${3:-$(pwd)}"

# Find Kitty socket
KITTY_SOCKET=$(ls /tmp/kitty-* 2>/dev/null | head -1)
if [ -z "$KITTY_SOCKET" ]; then
    echo "ERROR: No Kitty socket found. Is Kitty running?"
    exit 1
fi

# Launch new tab with claude-buddy
kitty @ --to "unix:${KITTY_SOCKET}" launch \
    --type=tab \
    --title="[worker] ${TITLE}" \
    --cwd="${CWD}" \
    bash -c "claude-buddy -p \"${PROMPT}\" --output-format text; echo ''; echo 'Worker completed. Press Enter to close.'; read"

echo "Worker spawned: ${TITLE}"
