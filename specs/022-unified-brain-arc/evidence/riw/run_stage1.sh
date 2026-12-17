#!/usr/bin/bash
# RIW stage 1 (PREREG-RIW a3 s10/s11): dev seed 9599 only -- one timing run per arm x cell, and the per-cell
# graded-leak amp sweep. Resumable: skips outputs already written. Writes seconds and stub gains only (--dev). Releases HEAVY-RUN.lock at the end.
export PATH=/usr/bin:$PATH
export PYTHONPATH='D:/AI-project/lanes/res-widen-1203/src'
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
cd /d/AI-project/lanes/tickets/RESERVOIR-INPUT-WIDEN/pilot
PY=/d/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe
mkdir -p out_s1 logs_s1
LOCK=/d/AI-project/lanes/engine-1024/HEAVY-RUN.lock
if mkdir "$LOCK" 2>/dev/null; then printf "name riw-stage1-dev9599 (thread Widen the reservoir input)
start %s
" "$(date -u +%FT%TZ)" > "$LOCK/owner.txt"
elif grep -q riw-stage1 "$LOCK/owner.txt" 2>/dev/null; then echo "reusing own riw-stage1 lock left by an earlier run $(date -u +%FT%TZ)" >> logs_s1/stage1_meta.log
else echo "LOCK HELD BY ANOTHER $(date -u +%FT%TZ)" >> logs_s1/stage1_done.log; exit 1; fi
echo "concurrency 12 (xargs -P 12, OMP 2) start $(date -u +%FT%TZ)" >> logs_s1/stage1_meta.log
{
for c in 64_256 64_2048 700_256 700_2048; do for a in POOL POOL-FF LIN-EXP; do
  [ "$a" = LIN-EXP ] && [ "${c#*_}" = 256 ] && continue; echo "run $a $c x"; done; done
echo "run INPUT-ONLY 64_256 x"; echo "run INPUT-ONLY 700_256 x"
for c in 64_256 64_2048 700_2048; do echo "run WIDTH-COPY $c x"; done
for k in 1 2 3 4; do echo "probe INPUT-ONLY 64_256 $k"; done
for c in 64_256 64_2048 700_256 700_2048; do for amp in 0.01 0.02 0.03 0.05; do echo "selfcheck x $c $amp"; done; done
} | xargs -P 12 -L 1 bash -c '
  if [ "$1" = run ] && [ -f "out_s1/9599_$2_$3.json" ]; then exit 0; fi
  if [ "$1" = selfcheck ] && [ -f "out_s1/amp_$4/selfcheck_9599_$3.json" ]; then exit 0; fi
  if [ "$1" = probe ] && [ -f "out_s1/probe_$4/9599_INPUT-ONLY_64_256.json" ]; then exit 0; fi
  if [ "$1" = probe ]; then "$0" riw.py run --seed 9599 --dev --arm $2 --cell $3 --probe-sub $4 --out out_s1/probe_$4 > logs_s1/probe_$4.log 2>&1; exit 0; fi
  if [ "$1" = run ]; then "$0" riw.py run --seed 9599 --dev --arm $2 --cell $3 --out out_s1 > logs_s1/run_$2_$3.log 2>&1
  else "$0" riw.py selfcheck --seed 9599 --dev --cells $3 --amp $4 --out out_s1/amp_$4 > logs_s1/sc_$3_$4.log 2>&1; fi' "$PY"
echo "STAGE1 DONE $(date -u +%FT%TZ)" >> logs_s1/stage1_done.log
grep -q riw-stage1 "$LOCK/owner.txt" 2>/dev/null && rm -rf "$LOCK"
