# Kitty Launch — Multi-Tab Claude Code Swarm Spawner

Launch multiple Claude Code instances as named tabs in a single Kitty terminal window. Each tab is an independent Claude Code session controllable from the master session.

## ARGUMENT FORMAT

The user provides either:
- A number: `/kitty-launch 5` → spawns 5 agents named agent-1 through agent-5
- Named agents: `/kitty-launch researcher builder tester` → spawns 3 agents with those names
- Kill command: `/kitty-launch --kill` → terminates the running swarm
- No args: `/kitty-launch` → prompt the user for count or names

## EXECUTION

### Step 1: Parse Arguments

Determine the agent count and names from the user's input: `$ARGUMENTS`

If no arguments provided, ask the user how many agents or what names they want.

### Step 2: Kill Existing Swarm (if any)

If `--kill` was passed:
```bash
pkill -f "instance-group claude-swarm-session" 2>/dev/null || true
rm -f /tmp/claude-swarm-sock* 2>/dev/null || true
```
Report "Swarm terminated." and stop.

### Step 3: Launch the Swarm

Run the swarm script:
```bash
~/bin/claude-swarm.sh <args>
```

Where `<args>` is either the count or the space-separated list of names.

**IMPORTANT**: This script takes ~25 seconds to complete (Kitty launch + Claude Code boot + permissions acceptance). Run it with a 60-second timeout.

### Step 4: Capture Swarm State

After the script completes, capture the socket path and window IDs from its output. Store them for use in subsequent commands.

The socket file will be at `/tmp/claude-swarm-sock-*`. Find it:
```bash
SOCK_FILE=$(ls /tmp/claude-swarm-sock* 2>/dev/null | head -1)
```

List all tabs and their window IDs:
```bash
kitty @ --to "unix:$SOCK_FILE" ls 2>/dev/null | python3 -c "
import json, sys
data = json.load(sys.stdin)
for os_win in data:
    for tab in os_win['tabs']:
        for win in tab['windows']:
            print(f\"{tab['title']} → id:{win['id']}\")
"
```

### Step 5: Report to User

Display a summary:
- How many agents launched
- Tab names and window IDs
- Socket path
- How to send prompts to agents from this session:

```
kitty @ --to "unix:SOCKET_PATH" send-text --match "id:WID" 'prompt here\r'
```

### Step 6: Inject Prompts (if user provides them)

If the user also provided prompts or tasks for the agents, inject them:
```bash
kitty @ --to "unix:$SOCK_FILE" send-text --match "id:$WID" 'the prompt text\r'
```

To read back what an agent responded:
```bash
kitty @ --to "unix:$SOCK_FILE" get-text --match "id:$WID"
```

## SENDING COMMANDS TO RUNNING AGENTS

After launch, the master session (you) can interact with any agent tab:

**Send a prompt:**
```bash
kitty @ --to "unix:$SOCK_FILE" send-text --match "id:$WID" 'your prompt here\r'
```

**Read current screen content:**
```bash
kitty @ --to "unix:$SOCK_FILE" get-text --match "id:$WID"
```

**Focus a specific tab (bring to front):**
```bash
kitty @ --to "unix:$SOCK_FILE" focus-tab --match "title:agent-name"
```

**Add another tab to a running swarm:**
```bash
kitty @ --to "unix:$SOCK_FILE" launch --type=tab --tab-title="new-agent" bash -c 'unset CLAUDECODE && cd ~ && claude --dangerously-skip-permissions --verbose; bash'
```

**Close a specific agent:**
```bash
kitty @ --to "unix:$SOCK_FILE" send-text --match "id:$WID" '/exit\r'
```

**Kill entire swarm:**
```bash
~/bin/claude-swarm.sh --kill
```

## NOTES

- Each agent runs as a fully independent Claude Code session with its own context window
- All agents load the user's CLAUDE.md and have full system access (--dangerously-skip-permissions)
- The Kitty window uses teal powerline tabs for easy visual identification
- Socket path persists until swarm is killed — master session can reconnect after context compaction
- Maximum tested: works reliably with 25+ tabs
- Requires: kitty terminal with allow_remote_control
