#!/usr/bin/bash
# RIW r2 pre-freeze calibration on dev seed 9599 only: smokes, primal/dual agreement, leak-amp sweep under ridge
# (r1 s5 grid), determinism red + mutant, timing. Takes HEAVY-RUN.lock (refuses another holder), releases its own.
export PATH=/usr/bin:$PATH
export PYTHONPATH='D:/AI-project/lanes/riw-r2-315/src'
export RIW_WORKTREE='D:\AI-project\lanes\riw-r2-315'
export NORD_HOME=/d/AI-project/lanes/tickets/RESERVOIR-INPUT-WIDEN/pilot/scratch_home SNDL_LIVE_HOME_GUARD=1
export SHA=043413709eb4e20dce277622a33909a48dc3f101
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
cd /d/AI-project/lanes/tickets/RESERVOIR-INPUT-WIDEN/pilot
PY=/d/AI-project/venvs/.venv-lake-315t/Scripts/python.exe
mkdir -p out_r2_315b logs_r2_315b
[ -f /d/AI-project/lanes/engine-1024/GATE-LIVE.txt ] && { echo "GATE-LIVE present $(date -u +%FT%TZ)" >> logs_r2_315b/done.log; exit 1; }
LOCK=/d/AI-project/lanes/engine-1024/HEAVY-RUN.lock
if mkdir "$LOCK" 2>/dev/null; then printf "name riw-r2-cal2-315 (thread Widen the reservoir input)\nstart %s\n" "$(date -u +%FT%TZ)" > "$LOCK/owner.txt"
elif ! grep -q riw-r2-cal2-315 "$LOCK/owner.txt" 2>/dev/null; then echo "LOCK HELD BY ANOTHER $(date -u +%FT%TZ)" >> logs_r2_315b/done.log; exit 1; fi
S="--seed 9599 --dev --out out_r2_315b --sha $SHA"; mkdir -p scratch_home
# 1. smokes (tiny)
$PY riw_r2.py selfcheck $S --cells 64_256 --limit 4 --readout ridge > logs_r2_315b/smoke_sc.log 2>&1 || { echo "SMOKE FAIL selfcheck" >> logs_r2_315b/done.log; }
# 2. full-size per-arm runs (features cached; timing), then agreement and determinism on the cached features
{ for c in 64_256 64_2048 700_256 700_2048; do for a in POOL POOL-FF IDENTITY WIDTH-COPY INPUT-ONLY LIN-EXP; do echo "$a $c"; done; done; } |
 while read a c; do case "$a:$c" in IDENTITY:700_256|WIDTH-COPY:700_256|LIN-EXP:*_256|INPUT-ONLY:*_2048) continue;; esac; echo "$a $c"; done |
 xargs -P 12 -L 1 bash -c '"$0" riw_r2.py run --sha "$SHA" --seed 9599 --dev --out out_r2_315b --arm $1 --cell $2 --readout ridge > logs_r2_315b/run_$1_$2.log 2>&1' "$PY"
$PY riw_r2.py agree $S --arm POOL --cell 64_2048 > logs_r2_315b/agree.log 2>&1; echo "agree exit $?" >> logs_r2_315b/done.log
$PY riw_r2.py rerun --sha "$SHA" --seed 9599 --dev --arm POOL --cell 64_256 --out out_r2_315b --readout ridge > logs_r2_315b/rerun.log 2>&1; echo "rerun exit $?" >> logs_r2_315b/done.log
$PY riw_r2.py rerun --sha "$SHA" --seed 9599 --dev --arm POOL --cell 64_256 --out out_r2_315b --readout ridge --mutant > logs_r2_315b/mutant.log 2>&1; echo "mutant exit $? (1 = red fired, correct)" >> logs_r2_315b/done.log
# 3. leak-amp sweep under ridge (cached features make this cheap)
for c in 64_256 64_2048 700_256 700_2048; do for q in 0 0.02 0.05 0.1 0.2 0.4; do echo "$c $q"; done; done |
 xargs -P 12 -L 1 bash -c '"$0" riw_r2.py selfcheck --sha "$SHA" --seed 9599 --dev --cells $1 --leak-q $2 --readout ridge --out out_r2_315b/q > logs_r2_315b/sc_$1_$2.log 2>&1' "$PY"
echo "R2 CAL DONE $(date -u +%FT%TZ)" >> logs_r2_315b/done.log
grep -q riw-r2-cal2-315 "$LOCK/owner.txt" 2>/dev/null && rm -rf "$LOCK"
