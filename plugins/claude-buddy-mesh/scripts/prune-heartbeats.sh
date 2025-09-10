#!/usr/bin/env bash
# Prune stale heartbeat files older than 10 minutes
find ~/.claude-buddy/heartbeats/ -name "*.json" -mmin +10 -delete 2>/dev/null
