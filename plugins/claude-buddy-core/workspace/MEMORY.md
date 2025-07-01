# Cross-Session Memory

Distilled knowledge from daily logs. Updated by heartbeat runner every ~24h.

## Key Facts

- User's primary workstation: Hackintosh, i9-10900X, 128GB RAM, RTX 3090, 60TB ZFS RAID
- Mac Pro 5,1 (macOS Sequoia) at 192.168.1.210 serves as backup mirror (mpRAID)
- Home Guardian backup system runs on systemd timers (snapshots every 2h, daily/weekly archives)
- BetterClaw AI gateway at port 18789 (systemd service)
- Claude Proxy multi-provider gateway at port 17870
- Projects live on RAID at /home/user/RAID/Development/Projects/portfolio/
- Soft deletes go to /home/user/RAID/AI-Pre-Trash/ (never rm)
- Ollama running locally for embeddings and local inference

## Learned Patterns

- User prefers bundled PRs over many small ones for refactors
- User works late, don't schedule heavy operations before 4 AM
- Always backup before modifying code files
- Kill only with exact PID, never killall or pkill without specific target
