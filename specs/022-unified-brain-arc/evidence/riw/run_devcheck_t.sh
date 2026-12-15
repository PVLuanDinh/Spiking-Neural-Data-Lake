#!/usr/bin/bash
# RIW-T pre-freeze dev checks (PREREG-RIW-T r3.2 s2): seed 9599, both cells, full data. Takes HEAVY-RUN.lock as riw-t-dev.
export PATH=/usr/bin:$PATH
export PYTHONPATH='D:/AI-project/lanes/riw-r2-315/src'
export RIW_WORKTREE='D:\AI-project\lanes\riw-r2-315'
export NORD_HOME=/c/Users/vinhl/riw-t/scratch_home SNDL_LIVE_HOME_GUARD=1
export OMP_NUM_THREADS=6 MKL_NUM_THREADS=6 OPENBLAS_NUM_THREADS=6
cd /d/AI-project/lanes/tickets/RESERVOIR-INPUT-WIDEN/pilot
PY=/d/AI-project/venvs/.venv-lake-315t/Scripts/python.exe
[ "$(sha256sum riw_t.py | cut -c1-12)" = 5c7dec03c283 ] || { echo "REFUSED: riw_t.py hash"; exit 1; }
[ -f /d/AI-project/lanes/engine-1024/GATE-LIVE.txt ] && { echo "GATE-LIVE present"; exit 1; }
OUT=/c/Users/vinhl/riw-t/dev; mkdir -p $OUT /c/Users/vinhl/riw-t/scratch_home
LOCK=/d/AI-project/lanes/engine-1024/HEAVY-RUN.lock
if mkdir "$LOCK" 2>/dev/null; then printf "name riw-t-dev (thread Widen the reservoir input)\nstart %s\n" "$(date -u +%FT%TZ)" > "$LOCK/owner.txt"
elif ! grep -q riw-t-dev "$LOCK/owner.txt" 2>/dev/null; then echo "LOCK HELD BY ANOTHER $(date -u +%FT%TZ)" >> $OUT/done.log; exit 1; fi
for c in ${CELLS:-64_2048 700_2048}; do
  [ -f "$OUT/devcheck_9599_${c/_/_}.json" ] || "$PY" riw_t.py devcheck --dev --seed 9599 --cell $c --out "C:/Users/vinhl/riw-t/dev" > $OUT/dev_$c.log 2>&1 &
done; wait
echo "RIW-T DEV DONE $(date -u +%FT%TZ)" >> $OUT/done.log
grep -q riw-t-dev "$LOCK/owner.txt" 2>/dev/null && rm -rf "$LOCK"
