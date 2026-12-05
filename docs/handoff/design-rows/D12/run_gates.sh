# D12 phase-2 policy gates (ROW-AGENT-RULES PHASE 2 list), run in the d12 worktree; full output + rc per gate to log_gates.txt
source /c/Users/vinhl/AppData/Local/Temp/claude/1808d3456aab7b9a/b5edf768-4b92-4fed-85dc-43755f9e295c/scratchpad/d12env.sh
export PYTHONPATH='D:\AI-project\lanes\d12-1106\src'
LOG=/d/AI-project/lanes/tickets/DESIGN-ROWS-1106/D12/log_gates.txt
cd /d/AI-project/lanes/d12-1106 || exit 9
: > "$LOG"
run() {
  local w=0
  until d12pre >> "$LOG"; do w=$((w+1)); [ $w -ge 60 ] && { echo "PREFLIGHT BLOCKED 30 min, skipped: $*" >> "$LOG"; return; }; sleep 30; done
  echo "===== $* (start $(date '+%H:%M:%S'))" >> "$LOG"
  timeout 1800 "$PY" "$@" >> "$LOG" 2>&1
  echo "===== rc=$? :: $* (end $(date '+%H:%M:%S'))" >> "$LOG"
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
run -m snn_data_lake.gates.null_scale_gate --assert
run -m snn_data_lake.gates.eprop_transport_gate
run -m snn_data_lake.gates.gradient_claim_gate
run -m snn_data_lake.gates.determinism_gate --assert
run -m snn_data_lake.gates.replay_gate --assert
echo "ALL GATES DONE $(date '+%H:%M:%S')" >> "$LOG"
