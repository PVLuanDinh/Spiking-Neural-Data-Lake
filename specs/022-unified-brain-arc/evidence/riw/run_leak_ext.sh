#!/usr/bin/bash
# RIW a6 leak-amp extension sweep on dev seed 9599 (stub gains only). Usage: run_leak_ext.sh "CELL:AMP CELL:AMP ..."
# Takes HEAVY-RUN.lock (refuses if another holder), releases only its own. Resumable: skips outputs already written.
export PATH=/usr/bin:$PATH
export PYTHONPATH='D:/AI-project/lanes/res-widen-1203/src'
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
cd /d/AI-project/lanes/tickets/RESERVOIR-INPUT-WIDEN/pilot
PY=/d/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe
mkdir -p out_s1 logs_s1
LOCK=/d/AI-project/lanes/engine-1024/HEAVY-RUN.lock
if mkdir "$LOCK" 2>/dev/null; then printf "name riw-leak-ext (thread Widen the reservoir input)\nstart %s\n" "$(date -u +%FT%TZ)" > "$LOCK/owner.txt"
elif grep -q riw-leak-ext "$LOCK/owner.txt" 2>/dev/null; then echo "reusing own lock $(date -u +%FT%TZ)" >> logs_s1/leak_ext_meta.log
else echo "LOCK HELD BY ANOTHER $(date -u +%FT%TZ)" >> logs_s1/leak_ext_done.log; exit 1; fi
echo "jobs: $1 ; start $(date -u +%FT%TZ)" >> logs_s1/leak_ext_meta.log
for j in $1; do echo "${j%%:*} ${j##*:}"; done | xargs -P 12 -L 1 bash -c '
  [ -f "out_s1/amp_$2/selfcheck_9599_$1.json" ] && exit 0
  "$0" riw.py selfcheck --seed 9599 --dev --cells $1 --amp $2 --out out_s1/amp_$2 > logs_s1/sc_$1_$2.log 2>&1' "$PY"
echo "LEAK EXT DONE $(date -u +%FT%TZ)" >> logs_s1/leak_ext_done.log
grep -q riw-leak-ext "$LOCK/owner.txt" 2>/dev/null && rm -rf "$LOCK"
