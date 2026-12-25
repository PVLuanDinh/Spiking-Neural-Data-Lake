#!/bin/bash
# the long wake read (A14 10:59Z / 11:15Z): one seed per invocation, one file per seed, own launch dir
w=$1; dir=$2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
source /home/claude/Spiking-Neural-Data-Lake/.venv/bin/activate 2>/dev/null
cd "$dir"
seeds=($(seq 47200 47330))
for i in "${!seeds[@]}"; do
  [ $((i % 4)) -eq "$w" ] || continue
  s=${seeds[$i]}
  [ -e "seed_$s.done" ] && continue
  python -I /home/claude/Spiking-Neural-Data-Lake/docs/handoff/d3/e1_run.py wakeread "seed_$s.jsonl" 4800 --arms broken,adapt "$s" > "seed_$s.log" 2>&1 && touch "seed_$s.done"
done
