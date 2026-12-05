#!/usr/bin/env bash
# D10 per-commit gate (my own re-run, verify-first) on the worktree content to be committed. Waits for the guard.
set -u
S=C:/Users/vinhl/AppData/Local/Temp/claude/1808d3456aab7b9a/001f29aa-fcab-4bd7-82df-3700e823122d/scratchpad
until bash $S/lightrun_guard.sh > /dev/null 2>&1; do sleep 30; done
[ -e D:/AI-project/lanes/engine-1024/HEAVY-RUN.lock ] && exit 1
PY=D:/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe
RUFF=D:/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/ruff.exe
B=C:/Users/vinhl/.claude/skills/agent-fleet/scripts
BOARD=C:/Users/vinhl/.claude/projects/D--AI-project/memory/archive/sndl-board-live
W=D:/AI-project/lanes/b2-d10-1106
L=D:/AI-project/lanes/tickets/DESIGN-ROWS-1106/D10/GATE-builder2.log
cd $W || exit 9
"$PY" $B/board.py --board $BOARD post --as g5-builder-2 --kind status --thread LIGHTRUN "start D10 per-commit gate (builder-2 re-run: 3 test files, red_reachability, dormancy/method keys, ruff); CPU; pid $$" > /dev/null
export PYTHONUTF8=1 PYTHONPATH=$W/src
{
  echo "status: $(git.exe status --porcelain | tr '\n' ' ')"
  "$PY" -c "import snn_data_lake; print(snn_data_lake.__file__)"
  echo "== pytest"; timeout 1500 "$PY" -m pytest --no-cov -q -p no:cacheprovider tests/test_grown_code.py \
    tests/test_grown_code_apical.py tests/test_g9_posed_actor.py tests/test_method_dormancy_keys.py; echo "rc=$?"
  echo "== red_reachability --assert"; timeout 900 "$PY" tools/red_reachability.py --assert | tail -3; echo "rc=${PIPESTATUS[0]}"
  echo "== dormancy_gate"; timeout 900 "$PY" -m snn_data_lake.gates.dormancy_gate | tail -2; echo "rc=${PIPESTATUS[0]}"
  echo "== ruff check"; "$RUFF" check src/snn_data_lake/growth/grown_code.py src/snn_data_lake/readout/posed_problem.py \
    tests/test_grown_code_apical.py tests/test_g9_posed_actor.py; echo "rc=$?"
  echo "== ruff format"; "$RUFF" format --check src/snn_data_lake/growth/grown_code.py \
    src/snn_data_lake/readout/posed_problem.py tests/test_grown_code_apical.py tests/test_g9_posed_actor.py; echo "rc=$?"
} > $L 2>&1
BAD=$(grep -c '^rc=[1-9]' $L)
"$PY" $B/board.py --board $BOARD post --as g5-builder-2 --kind status --thread LIGHTRUN "end D10 gate nonzero_rc=$BAD" > /dev/null
grep -E '^rc=|passed|failed|OK|^==' $L | tail -16; echo "nonzero_rc=$BAD"
