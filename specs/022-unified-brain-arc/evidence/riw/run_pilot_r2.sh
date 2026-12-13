#!/usr/bin/bash
# RIW r2 pilot (frozen PREREG-RIW r2): seeds 52000-52009 x arms per cell (ridge) + reds at the frozen amps
# (leak_amps_r2.txt) + determinism rerun/mutant on 52000 + report-only bridge at (64, 2048) (online readout, cached
# features). Takes HEAVY-RUN.lock as riw-r2-pilot, releases only its own. Resumable.
export PATH=/usr/bin:$PATH
export PYTHONPATH='D:/AI-project/lanes/riw-r2-315/src'
export RIW_WORKTREE='D:\AI-project\lanes\riw-r2-315'
export NORD_HOME=/d/AI-project/lanes/tickets/RESERVOIR-INPUT-WIDEN/pilot/scratch_home SNDL_LIVE_HOME_GUARD=1
export SHA=043413709eb4e20dce277622a33909a48dc3f101
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
cd /d/AI-project/lanes/tickets/RESERVOIR-INPUT-WIDEN/pilot
PY=/d/AI-project/venvs/.venv-lake-315t/Scripts/python.exe
{ [ -f leak_amps_r2.txt ] && [ -f ../FREEZE-RIW-r2.md ]; } || { echo "REFUSED: freeze r2 first"; exit 1; }
[ -f /d/AI-project/lanes/engine-1024/GATE-LIVE.txt ] && { echo "GATE-LIVE present"; exit 1; }
mkdir -p out_r2p logs_r2p scratch_home
LOCK=/d/AI-project/lanes/engine-1024/HEAVY-RUN.lock
if mkdir "$LOCK" 2>/dev/null; then printf "name riw-r2-pilot (thread Widen the reservoir input)\nstart %s\n" "$(date -u +%FT%TZ)" > "$LOCK/owner.txt"
elif ! grep -q riw-r2-pilot "$LOCK/owner.txt" 2>/dev/null; then echo "LOCK HELD BY ANOTHER $(date -u +%FT%TZ)" >> logs_r2p/done.log; exit 1; fi
{
for s in $(seq 52000 52009); do
  for c in 64_2048 700_2048; do for a in POOL POOL-FF IDENTITY WIDTH-COPY LIN-EXP; do echo "run $s $a $c"; done; done
  for c in 64_256 700_256; do for a in POOL POOL-FF INPUT-ONLY; do echo "run $s $a $c"; done; done
  echo "run $s IDENTITY 64_256"; echo "run $s WIDTH-COPY 64_256"
  while read c amp; do echo "sc $s $c $amp"; done < leak_amps_r2.txt
done
} | xargs -P 12 -L 1 bash -c '
  if [ "$1" = run ]; then [ -f "out_r2p/$2_$3_$4.json" ] && exit 0
    "$0" riw_r2.py run --sha "$SHA" --seed $2 --arm $3 --cell $4 --readout ridge --out out_r2p > logs_r2p/run_$2_$3_$4.log 2>&1
  else [ -f "out_r2p/sc/selfcheck_$2_$3.json" ] && exit 0
    "$0" riw_r2.py selfcheck --sha "$SHA" --seed $2 --cells $3 --amp $4 --readout ridge --out out_r2p/sc > logs_r2p/sc_$2_$3.log 2>&1; fi' "$PY"
$PY riw_r2.py rerun --sha "$SHA" --seed 52000 --arm POOL --cell 64_2048 --readout ridge --out out_r2p > logs_r2p/rerun.log 2>&1; echo "rerun exit $?" >> logs_r2p/done.log
$PY riw_r2.py rerun --sha "$SHA" --seed 52000 --arm POOL --cell 64_2048 --readout ridge --out out_r2p --mutant > logs_r2p/mutant.log 2>&1; echo "mutant exit $? (1 = red fired)" >> logs_r2p/done.log
for s in $(seq 52000 52009); do for a in POOL IDENTITY; do echo "$s $a"; done; done | xargs -P 12 -L 1 bash -c '
  [ -f "out_r2p/bridge/$1_$2_64_2048.json" ] && exit 0
  "$0" riw_r2.py run --sha "$SHA" --seed $1 --arm $2 --cell 64_2048 --readout online --out out_r2p/bridge > logs_r2p/bridge_$1_$2.log 2>&1' "$PY"
echo "R2 PILOT DONE $(date -u +%FT%TZ) $(ls out_r2p/*.json 2>/dev/null | wc -l) runs" >> logs_r2p/done.log
grep -q riw-r2-pilot "$LOCK/owner.txt" 2>/dev/null && rm -rf "$LOCK"
