#!/usr/bin/bash
# RIW-T pilot (frozen PREREG-RIW-T r3.4 s3): seeds FIRST..LAST (default 52200-52209), both cells, pinned doses.
# Takes HEAVY-RUN.lock as riw-t-pilot; releases only its own. Resumable (skips existing outputs). 3 seeds at a time.
export PATH=/usr/bin:$PATH
export PYTHONPATH='D:/AI-project/lanes/riw-r2-315/src'
export RIW_WORKTREE='D:\AI-project\lanes\riw-r2-315'
export NORD_HOME=/c/Users/vinhl/riw-t/scratch_home SNDL_LIVE_HOME_GUARD=1
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4
export SHA=043413709eb4e20dce277622a33909a48dc3f101
FIRST=${FIRST:-52200} LAST=${LAST:-52209}
{ [ "$FIRST" -ge 52200 ] && [ "$LAST" -le 52299 ] && [ "$FIRST" -le "$LAST" ]; } || { echo "REFUSED: seeds outside 52200-52299"; exit 1; }
cd /d/AI-project/lanes/tickets/RESERVOIR-INPUT-WIDEN/pilot
PY=/d/AI-project/venvs/.venv-lake-315t/Scripts/python.exe
[ -f ../FREEZE-RIW-T.md ] || { echo "REFUSED: no freeze"; exit 1; }
[ "$(sha256sum riw_t.py | cut -c1-12)" = 5c7dec03c283 ] || { echo "REFUSED: riw_t.py hash"; exit 1; }
[ -f /d/AI-project/lanes/engine-1024/GATE-LIVE.txt ] && { echo "GATE-LIVE present"; exit 1; }
OUT=/c/Users/vinhl/riw-t/pilot; mkdir -p $OUT/logs /c/Users/vinhl/riw-t/scratch_home
LOCK=/d/AI-project/lanes/engine-1024/HEAVY-RUN.lock
if mkdir "$LOCK" 2>/dev/null; then printf "name riw-t-pilot (thread Widen the reservoir input)\nstart %s\n" "$(date -u +%FT%TZ)" > "$LOCK/owner.txt"
elif ! grep -q riw-t-pilot "$LOCK/owner.txt" 2>/dev/null; then echo "LOCK HELD BY ANOTHER $(date -u +%FT%TZ)" >> $OUT/done.log; exit 1; fi
for s in $(seq "$FIRST" "$LAST"); do echo "$s 700_2048 0.05,0.15"; echo "$s 64_2048 0.01,0.03"; done | xargs -P 3 -L 1 bash -c '
  [ -f "C:/Users/vinhl/riw-t/pilot/$1_$2.json" ] && exit 0
  "$0" riw_t.py memcap --sha "$SHA" --seed $1 --cell $2 --doses $3 --out C:/Users/vinhl/riw-t/pilot > C:/Users/vinhl/riw-t/pilot/logs/$1_$2.log 2>&1' "$PY"
if [ "$FIRST" = 52200 ]; then
  "$PY" riw_t.py rerun --sha "$SHA" --seed 52200 --cell 64_2048 --doses 0.01,0.03 --out C:/Users/vinhl/riw-t/pilot > $OUT/logs/rerun.log 2>&1; echo "DETERMINISM rerun exit $? (0 = equal)" >> $OUT/done.log
  "$PY" riw_t.py rerun --sha "$SHA" --seed 52200 --cell 64_2048 --doses 0.01,0.03 --snap-mutant --out C:/Users/vinhl/riw-t/pilot > $OUT/logs/rerun_mut.log 2>&1; M=$OUT/rerun/52200_64_2048_snapmut.json; d0=$(grep -o "\"digest\": \"[0-9a-f]*" $OUT/52200_64_2048.json); d1=$(grep -o "\"digest\": \"[0-9a-f]*" $M 2>/dev/null); if [ -n "$d1" ] && [ "$d0" != "$d1" ]; then echo "DETERMINISM mutant FIRES (output written, digest differs)" >> $OUT/done.log; else echo "DETERMINISM mutant DOES NOT FIRE or crashed (no output / equal digest): row stops" >> $OUT/done.log; fi
fi
echo "RIW-T PILOT $FIRST-$LAST DONE $(date -u +%FT%TZ) $(ls $OUT/*.json 2>/dev/null | wc -l) runs" >> $OUT/done.log
grep -q riw-t-pilot "$LOCK/owner.txt" 2>/dev/null && rm -rf "$LOCK"
