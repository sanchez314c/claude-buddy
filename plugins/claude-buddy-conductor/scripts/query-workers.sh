#!/usr/bin/env bash
# Query all Kitty tabs and match to heartbeat files
# Shows which workers are running and their status

set -euo pipefail

KITTY_SOCKET=$(ls /tmp/kitty-* 2>/dev/null | head -1)
HEARTBEAT_DIR="$HOME/.claude-buddy/heartbeats"

echo "=== Active Kitty Tabs ==="
if [ -n "$KITTY_SOCKET" ]; then
    kitty @ --to "unix:${KITTY_SOCKET}" ls 2>/dev/null | \
        python3 -c "
import json, sys
data = json.load(sys.stdin)
for win in data:
    for tab in win.get('tabs', []):
        title = tab.get('title', '')
        pid = tab.get('active_window', {}).get('pid', '')
        print(f'  {title} (PID: {pid})')
" 2>/dev/null || echo "  (Could not query Kitty)"
else
    echo "  No Kitty socket found"
fi

echo ""
echo "=== Session Heartbeats ==="
if [ -d "$HEARTBEAT_DIR" ]; then
    for f in "$HEARTBEAT_DIR"/*.json; do
        [ -f "$f" ] || continue
        python3 -c "
import json, sys
from datetime import datetime, timezone
data = json.load(open('$f'))
sid = data.get('session_id', 'unknown')[:8]
status = data.get('status', 'unknown')
task = data.get('current_task', 'idle')
last = data.get('last_beat', '')
project = data.get('project', '').split('/')[-1]
age = ''
if last:
    try:
        dt = datetime.fromisoformat(last)
        now = datetime.now(timezone.utc) if dt.tzinfo else datetime.now()
        diff = (now - dt).total_seconds()
        if diff < 60: age = 'just now'
        elif diff < 3600: age = f'{int(diff/60)}m ago'
        else: age = f'{int(diff/3600)}h ago'
    except: age = '?'
print(f'  [{status}] {sid}... ({project}) {task} ({age})')
" 2>/dev/null
    done
else
    echo "  No heartbeats directory"
fi
