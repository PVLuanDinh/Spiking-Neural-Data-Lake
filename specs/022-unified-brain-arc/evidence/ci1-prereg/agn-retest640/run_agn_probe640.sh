#!/usr/bin/bash
# AGN 640 re-test TIMING PROBE (never a result). Only when a lock holder allows; does not touch res-widen-1203's HEAD.
export PATH=/usr/bin:$PATH OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 PYTHONPATH='D:/AI-project/lanes/res-widen-1203/src'
cd /d/AI-project/lanes/tickets/CI-IN-RAW-FRAME-INPUT/pilot
OUT=TIMING-ONLY-NOT-A-RESULT; mkdir -p $OUT
PY=/d/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe
for a in UNT AGN; do $PY agn_probe640.py run --seed 9395 --arm $a --out $OUT > $OUT/$a.log 2>&1; done
PROBE_NIN=64 $PY agn_probe64.py run --seed 9395 --arm UNT --out $OUT/n64 > $OUT/UNT64.log 2>&1
