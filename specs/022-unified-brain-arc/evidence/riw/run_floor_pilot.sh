#!/usr/bin/bash
# REPORT-ONLY (FREEZE-NOTES-RIW.md, reviewer B): the (700, 2048) leak-red floor (amp 1e-6) on pilot seeds 9600-9604,
# run after the pilot's arms, under the pilot's own lock turn (run it before run_pilot.sh releases, or with the lock held).
export PATH=/usr/bin:$PATH
export PYTHONPATH='D:/AI-project/lanes/res-widen-1203/src'
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
cd /d/AI-project/lanes/tickets/RESERVOIR-INPUT-WIDEN/pilot
PY=/d/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe
mkdir -p out_pilot/floor logs_pilot
printf "9600\n9601\n9602\n9603\n9604\n" | xargs -P 5 -I{} bash -c '[ -f out_pilot/floor/selfcheck_{}_700_2048.json ] && exit 0
  "$0" riw.py selfcheck --seed {} --cells 700_2048 --amp 1e-06 --out out_pilot/floor > logs_pilot/floor_{}.log 2>&1' "$PY"
echo "FLOOR DONE $(date -u +%FT%TZ)" >> logs_pilot/done.log
