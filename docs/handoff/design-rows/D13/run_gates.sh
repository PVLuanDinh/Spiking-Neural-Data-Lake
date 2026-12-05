#!/usr/bin/env bash
# D13 phase 2: ROW-AGENT-RULES gate list, run ONCE on the untouched worktree (A1.6 no-change baseline).
# Full output + rc of every gate into log_gates.txt (never tailed). Checks the D-20b locks before each gate.
WT=/d/AI-project/lanes/d13-1106
PY=/d/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe
LOG=/d/AI-project/lanes/tickets/DESIGN-ROWS-1106/D13/log_gates.txt
export PYTHONPATH='D:\AI-project\lanes\d13-1106\src' CUDA_VISIBLE_DEVICES= PYTHONUTF8=1
cd "$WT" || exit 99
: > "$LOG"
echo "worktree $(git.exe rev-parse HEAD) porcelain:[$(git.exe status --porcelain)]" >> "$LOG"
"$PY" -c "import snn_data_lake;print('import path', snn_data_lake.__file__)" >> "$LOG" 2>&1
run() {
  while [ -e /d/AI-project/lanes/engine-1024/HEAVY-RUN.lock ] || [ -e /d/AI-project/lanes/engine-1024/GATE-LIVE.txt ]; do
    echo "LOCKED $(date +%T), waiting" >> "$LOG"; sleep 120
  done
  echo "===== $* (start $(date +%T))" >> "$LOG"
  "$PY" "$@" >> "$LOG" 2>&1
  echo "===== rc=$? $* (end $(date +%T))" >> "$LOG"
}
run -m snn_data_lake.gates.dormancy_gate --assert
run -m snn_data_lake.gates.method_dormancy_gate --assert
run -m snn_data_lake.gates.import_manifest --assert
run -m snn_data_lake.gates.replication_guard
run tools/p4c_ratchet.py --assert
run -m snn_data_lake.gates.p5b_gate --assert
run tools/p6_gate.py --assert
run tools/dependency_ledger.py --assert
run tools/red_reachability.py --assert
run -m snn_data_lake.gates.null_scale_gate
run -m snn_data_lake.gates.eprop_transport_gate
run -m snn_data_lake.gates.gradient_claim_gate
run -m snn_data_lake.gates.determinism_gate --assert
run -m snn_data_lake.gates.replay_gate --assert
echo "worktree after: porcelain:[$(git.exe status --porcelain)]" >> "$LOG"
