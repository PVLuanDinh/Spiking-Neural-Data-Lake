#!/usr/bin/bash
# CI1 calibration block (seeds 741_001-741_004; NEVER counted). NOT READY: cases 2.15, 2.18 and 2.20 (lock-turn runs),
# LT2 on 741_001, the s2/s3 ORDER (seed-1 gating before seeds 2-4) and both reviewer acks are owed. Resumable.
# Phase 1: E_SCOPED + E_DEFAULT on all four seeds. Phase 2: LP / LP_D = max peaks over the seeds -> presized arms;
# every other arm in parallel. OPEN (r4 R4.13): two-phase sizing needs all four seeds before s3 can gate on seed 1.
export PATH=/usr/bin:$PATH PYTHONPATH='D:/AI-project/lanes/ci-in-build-1201/src' OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
export PYTHONHASHSEED=0 CI1_HEAD="${CI1_HEAD:?set CI1_HEAD to the frozen build sha}" CI1_PYD_SHA12="${CI1_PYD_SHA12:?set CI1_PYD_SHA12 (r4 pin)}"
cd /d/AI-project/lanes/tickets/CI1-CLASS-INCREMENTAL
PY=/d/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe
OUT=out_calibration; mkdir -p $OUT/logs
SEEDS="741001 741002 741003 741004"
run() { [ -f $OUT/$1_$2.json ] || $PY run_ci1.py arm --seed $1 --arm $2 ${3:+--l-peak $3} --out $OUT > $OUT/logs/$1_$2.log 2>&1; }
export -f run; export PY OUT
for s in $SEEDS; do for a in E_SCOPED E_DEFAULT; do echo "$s $a"; done; done | xargs -P 8 -L 1 bash -c 'run $0 $1'
peak() { $PY -c "import json,sys;print(max(json.load(open(f'$OUT/{s}_$1.json'))['l_peak'] for s in sys.argv[1:]))" $SEEDS; }
LP=$(peak E_SCOPED); LP_D=$(peak E_DEFAULT); echo "LP=$LP LP_D=$LP_D" | tee $OUT/logs/peaks.log
for s in $SEEDS; do
  for a in P_NAIVE R P_SCOPED; do echo "$s $a $LP"; done; echo "$s P_DEFAULT $LP_D"
  for a in E_REFIT F PERMUTED; do echo "$s $a"; done
done | xargs -P 12 -L 1 bash -c 'run $0 $1 $2'
# s3 plant cells on EVERY seed (CALIBRATION-EXPECTED 3.3/3.5): 3.3 E_NOGROWTH; 3.5 R-P1 = E_SCOPED reopened at
# task 2 without its growth records. 3.4 (phi') has no cell: the reservoir is off CI1's decision path (r4 R4.8).
prun() { [ -f $OUT/$1_E_SCOPED_r_p1.json ] || $PY run_ci1.py arm --seed $1 --arm E_SCOPED --plant r_p1 --out $OUT > $OUT/logs/$1_E_SCOPED_r_p1.log 2>&1; }
export -f prun
for s in $SEEDS; do echo "run $s E_NOGROWTH"; echo "prun $s"; done | xargs -P 8 -L 1 bash -c '$0 $1 $2'
# 0a row J (offline ceiling) on every seed: the task-1 front end, then one joint fit of all ten tasks at L = LP.
for s in $SEEDS; do echo "$s"; done | xargs -P 4 -I{} sh -c "[ -f $OUT/{}_J.json ] || $PY run_ci1.py arm --seed {} --arm J --tasks 2 --l-peak $LP --out $OUT > $OUT/logs/{}_J.log 2>&1"
# 2.5 inflation red on the gating seed (E_LEAK = E_SCOPED fed R's store as live pairs; read against E_SCOPED's ACC_final),
# and the s4 determinism repeat: every arm's 2-task slice run twice; a differing field HALTs (DIR/det/S_A.determinism.json).
run 741001 E_LEAK
for a in E_SCOPED E_DEFAULT E_REFIT F PERMUTED E_NOGROWTH; do echo "$a"; done | xargs -P 6 -I{} $PY run_ci1.py determinism --seed 741001 --arm {} --tasks 2 --out $OUT/det
for a in P_NAIVE R P_SCOPED; do echo "$a"; done | xargs -P 3 -I{} $PY run_ci1.py determinism --seed 741001 --arm {} --tasks 2 --l-peak $LP --out $OUT/det
$PY run_ci1.py determinism --seed 741001 --arm P_DEFAULT --tasks 2 --l-peak $LP_D --out $OUT/det
echo "CALIBRATION PHASES DONE $(ls $OUT/*.json | grep -vc state)" >> $OUT/logs/done.log
