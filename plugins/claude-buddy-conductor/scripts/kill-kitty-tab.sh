#!/usr/bin/env bash
# Close a specific Kitty tab by title match
# Usage: kill-kitty-tab.sh <title-substring>

set -euo pipefail

MATCH="${1:?Usage: kill-kitty-tab.sh <title-substring>}"

KITTY_SOCKET=$(ls /tmp/kitty-* 2>/dev/null | head -1)
if [ -z "$KITTY_SOCKET" ]; then
    echo "ERROR: No Kitty socket found"
    exit 1
fi

# Find and close matching tab
kitty @ --to "unix:${KITTY_SOCKET}" ls 2>/dev/null | \
    python3 -c "
import json, sys
match = '${MATCH}'.lower()
data = json.load(sys.stdin)
found = False
for win in data:
    for tab in win.get('tabs', []):
        title = tab.get('title', '')
        if match in title.lower():
            tab_id = tab.get('id')
            print(f'Closing tab: {title} (id: {tab_id})')
            found = True
            # Output tab_id for the close command
            print(f'TAB_ID:{tab_id}')
if not found:
    print(f'No tab matching \"{match}\" found')
" 2>/dev/null | while read -r line; do
    if [[ "$line" == TAB_ID:* ]]; then
        TAB_ID="${line#TAB_ID:}"
        kitty @ --to "unix:${KITTY_SOCKET}" close-tab --match "id:${TAB_ID}" 2>/dev/null
    else
        echo "$line"
    fi
done
