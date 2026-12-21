#!/usr/bin/bash
# Waits for HEAVY-RUN.lock to be free (journal measurement), then runs the a7 leak sweep (it takes the lock itself).
export PATH=/usr/bin:$PATH
cd /d/AI-project/lanes/tickets/RESERVOIR-INPUT-WIDEN/pilot
echo "waiter start $(date -u +%FT%TZ)" >> logs_s1/leak_ext_meta.log
while [ -d /d/AI-project/lanes/engine-1024/HEAVY-RUN.lock ]; do sleep 60; done
echo "lock free $(date -u +%FT%TZ); starting sweep" >> logs_s1/leak_ext_meta.log
exec bash ./run_leak_ext.sh "$(cat leak_ext_jobs.txt)"
