#!/usr/bin/env bash
# Prune event files older than 24 hours
find ~/.claude-buddy/events/ -name "*.json" -mmin +1440 -delete 2>/dev/null
