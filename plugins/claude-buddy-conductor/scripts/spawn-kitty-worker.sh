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
    # Security: pass PROMPT as a positional parameter instead of interpolating it
    # into the bash -c string. Interpolation let any double-quote in the prompt
    # break out and execute arbitrary commands as the invoking user.
    bash -c 'claude-buddy -p "$1" --output-format text; echo; echo "Worker completed. Press Enter to close."; read' _ "${PROMPT}"

echo "Worker spawned: ${TITLE}"
