#!/usr/bin/bash
# CI1 calibration block (seeds 741_001-741_004; NEVER counted). Per seed: E_SCOPED first (its L_peak feeds the
# fixed-size arms), then the other five arms in parallel. Resumable: a finished arm's DIR/S_A.json is skipped.
# Run only while holding HEAVY-RUN.lock. Build head pinned in FREEZE-CI1-v6.md (A-section r2).
export PATH=/usr/bin:$PATH
export PYTHONPATH='D:/AI-project/lanes/ci-in-build-1201/src'
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
cd /d/AI-project/lanes/tickets/CI1-CLASS-INCREMENTAL
PY=/d/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe
OUT=out_calibration; mkdir -p $OUT/logs
for s in 741001 741002 741003 741004; do
  [ -f $OUT/${s}_E_SCOPED.json ] || $PY run_ci1.py arm --seed $s --arm E_SCOPED --out $OUT > $OUT/logs/${s}_E_SCOPED.log 2>&1
  L=$($PY -c "import json;print(json.load(open('$OUT/${s}_E_SCOPED.json'))['l_peak'])")
  for a in E_REFIT P_NAIVE R P_SCOPED E_DEFAULT; do
    [ -f $OUT/${s}_${a}.json ] || echo "$s $a $L"
  done
done | xargs -P 10 -L 1 bash -c '"$0" run_ci1.py arm --seed $1 --arm $2 --l-peak $3 --out '"$OUT"' > '"$OUT"'/logs/$1_$2.log 2>&1' "$PY"
echo "CALIBRATION DONE $(ls $OUT/*.json 2>/dev/null | grep -v state | wc -l)/24" >> $OUT/logs/done.log
