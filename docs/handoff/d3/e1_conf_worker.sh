#!/bin/bash
# one E1 confirmatory seed per invocation, one file per seed; a finished seed (its .done marker) is skipped
w=$1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
source /home/claude/Spiking-Neural-Data-Lake/.venv/bin/activate 2>/dev/null
cd /tmp/e1/conf
seeds=($(seq 212 227) $(seq 47100 47189))
for i in "${!seeds[@]}"; do
  [ $((i % 4)) -eq "$w" ] || continue
  s=${seeds[$i]}
  [ -e "seed_$s.done" ] && continue
  python -I /home/claude/Spiking-Neural-Data-Lake/docs/handoff/d3/e1_run.py confirm "seed_$s.jsonl" /home/claude/Spiking-Neural-Data-Lake/docs/handoff/d3/e1_selection.json "$s" > "seed_$s.log" 2>&1 && touch "seed_$s.done"
done
