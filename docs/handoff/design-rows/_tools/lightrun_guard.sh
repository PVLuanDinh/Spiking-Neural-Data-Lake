#!/usr/bin/env bash
# Refuse (exit 1) unless a LIGHTRUN may start NOW: no HEAVY-RUN.lock / GATE-LIVE.txt, and no unmatched LIGHTRUN
# "start" from ANY author among the last 60 board messages (a start is matched by a later "end" from the same author).
# No python: reads msgs/*.json with grep. Usage: bash lightrun_guard.sh || exit 1
# Orchestrator 2026-11-06 (host pressure): the SAME64 v1 driver (s64_pairs.sh) admits once per pair, not per arm.
# With this stop file present, a v1 caller is ended HERE, i.e. between pairs (no run is live then), never mid-run.
STOP=D:/AI-project/lanes/tickets/SHOWCASE-EXP/same64/STOP_DRIVER_V1
if [ -e "$STOP" ] && tr '\0' ' ' < /proc/$PPID/cmdline 2>/dev/null | grep -q 's64_pairs\.sh'; then
  echo "GUARD: v1 driver stopped between pairs ($(date +%T))" >> D:/AI-project/lanes/tickets/SHOWCASE-EXP/same64/pairs_driver.log
  kill -TERM $PPID; exit 1
fi
L=D:/AI-project/lanes/engine-1024
M=C:/Users/vinhl/.claude/projects/D--AI-project/memory/archive/sndl-board-live/msgs
for f in HEAVY-RUN.lock GATE-LIVE.txt; do [ -e "$L/$f" ] && { echo "GUARD: $f present"; exit 1; }; done
declare -A open
for f in $(ls "$M" | tail -60); do
  grep -q '"thread": "LIGHTRUN"' "$M/$f" || continue
  who=$(grep -o '"from": "[^"]*"' "$M/$f" | head -1 | cut -d'"' -f4)
  body=$(grep -o '"body": "[^"]\{0,12\}' "$M/$f" | cut -d'"' -f4 | tr 'A-Z' 'a-z')
  case "$body" in start*) open[$who]=$f ;; end*) unset "open[$who]" ;; esac
done
if [ ${#open[@]} -gt 0 ]; then for w in "${!open[@]}"; do echo "GUARD: unmatched LIGHTRUN start by $w (${open[$w]})"; done; exit 1; fi
echo "GUARD: clear"
