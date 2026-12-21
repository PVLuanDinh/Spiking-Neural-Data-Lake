#!/usr/bin/bash
# Pilot (frozen run_pilot.sh) then the report-only (700, 2048) floor; restart-safe: both resume from written outputs.
export PATH=/usr/bin:$PATH
cd /d/AI-project/lanes/tickets/RESERVOIR-INPUT-WIDEN/pilot
bash ./run_pilot.sh || exit 1
LOCK=/d/AI-project/lanes/engine-1024/HEAVY-RUN.lock
mkdir "$LOCK" 2>/dev/null && printf "name riw-pilot-floor (thread Widen the reservoir input)\nstart %s\n" "$(date -u +%FT%TZ)" > "$LOCK/owner.txt" || { echo "floor skipped: lock held $(date -u +%FT%TZ)" >> logs_pilot/done.log; exit 0; }
bash ./run_floor_pilot.sh
grep -q riw-pilot-floor "$LOCK/owner.txt" 2>/dev/null && rm -rf "$LOCK"
echo "ALL DONE $(date -u +%FT%TZ)" >> logs_pilot/done.log
