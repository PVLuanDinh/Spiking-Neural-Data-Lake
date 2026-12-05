#!/usr/bin/bash
# RIW pilot (PREREG-RIW frozen text; seeds 9600-9604): 15 arms per seed + the planted reds per cell at the frozen amps
# (leak_amps.txt: one "CELL AMP" line per cell, written by the freeze). Takes HEAVY-RUN.lock, releases only its own.
# Resumable: skips outputs already written. Heaviest jobs first so the tail is short.
export PATH=/usr/bin:$PATH
export PYTHONPATH='D:/AI-project/lanes/res-widen-1203/src'
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
cd /d/AI-project/lanes/tickets/RESERVOIR-INPUT-WIDEN/pilot
PY=/d/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe
[ -f leak_amps.txt ] || { echo "REFUSED: leak_amps.txt missing (freeze first)"; exit 1; }
[ -f ../FREEZE-RIW.md ] || { echo "REFUSED: FREEZE-RIW.md missing"; exit 1; }
mkdir -p out_pilot logs_pilot
LOCK=/d/AI-project/lanes/engine-1024/HEAVY-RUN.lock
if mkdir "$LOCK" 2>/dev/null; then printf "name riw-pilot (thread Widen the reservoir input)\nstart %s\n" "$(date -u +%FT%TZ)" > "$LOCK/owner.txt"
elif grep -q riw-pilot "$LOCK/owner.txt" 2>/dev/null; then echo "reusing own lock $(date -u +%FT%TZ)" >> logs_pilot/meta.log
else echo "LOCK HELD BY ANOTHER $(date -u +%FT%TZ)" >> logs_pilot/done.log; exit 1; fi
echo "concurrency 12 start $(date -u +%FT%TZ)" >> logs_pilot/meta.log
{
for s in 9600 9601 9602 9603 9604; do
  for c in 64_2048 700_2048; do for a in POOL POOL-FF LIN-EXP WIDTH-COPY; do echo "run $s $a $c"; done; done
  while read c amp; do case $c in *_2048) echo "sc $s $c $amp";; esac; done < leak_amps.txt
done
for s in 9600 9601 9602 9603 9604; do
  for c in 64_256 700_256; do for a in POOL POOL-FF INPUT-ONLY; do echo "run $s $a $c"; done; done
  echo "run $s WIDTH-COPY 64_256"
  while read c amp; do case $c in *_256) echo "sc $s $c $amp";; esac; done < leak_amps.txt
done
} | xargs -P 12 -L 1 bash -c '
  if [ "$1" = run ]; then [ -f "out_pilot/$2_$3_$4.json" ] && exit 0
    "$0" riw.py run --seed $2 --arm $3 --cell $4 --out out_pilot > logs_pilot/run_$2_$3_$4.log 2>&1
  else [ -f "out_pilot/sc/selfcheck_$2_$3.json" ] && exit 0
    "$0" riw.py selfcheck --seed $2 --cells $3 --amp $4 --out out_pilot/sc > logs_pilot/sc_$2_$3.log 2>&1; fi' "$PY"
echo "PILOT DONE $(date -u +%FT%TZ) $(ls out_pilot/*.json 2>/dev/null | wc -l) runs" >> logs_pilot/done.log
grep -q riw-pilot "$LOCK/owner.txt" 2>/dev/null && rm -rf "$LOCK"
