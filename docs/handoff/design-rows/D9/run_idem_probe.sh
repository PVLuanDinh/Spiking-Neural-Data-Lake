#!/usr/bin/env bash
# D9 idempotence probe as a LIGHTRUN (D-389). Lock check, guard, board start/end, probe log in this folder.
PY=D:/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe
BOARD_PY=C:/Users/vinhl/.claude/skills/agent-fleet/scripts/board.py
BOARD=C:/Users/vinhl/.claude/projects/D--AI-project/memory/archive/sndl-board-live
D9=D:/AI-project/lanes/tickets/DESIGN-ROWS-1106/D9
WT=D:/AI-project/lanes/b2-d9-1106
L=D:/AI-project/lanes/engine-1024
for f in HEAVY-RUN.lock GATE-LIVE.txt; do [ -e "$L/$f" ] && { echo "LOCK: $f present"; exit 8; }; done
bash C:/Users/vinhl/AppData/Local/Temp/claude/1808d3456aab7b9a/001f29aa-fcab-4bd7-82df-3700e823122d/scratchpad/lightrun_guard.sh || exit 7
export PYTHONUTF8=1 CUDA_VISIBLE_DEVICES=
"$PY" "$BOARD_PY" --board "$BOARD" post --as g5-builder-2 --thread LIGHTRUN "start D9 idem probe pid $$"
cd "$D9" || exit 9
PYTHONPATH="$WT/src" "$PY" -I -c "import sys; sys.path.insert(0, r'$WT/src'); import snn_data_lake; print(snn_data_lake.__file__)"
PYTHONPATH="$WT/src" "$PY" idem_probe.py > idem_probe.log 2>&1
rc=$?
"$PY" "$BOARD_PY" --board "$BOARD" post --as g5-builder-2 --thread LIGHTRUN "end D9 idem probe rc=$rc"
cat idem_probe.log
echo "rc=$rc"
