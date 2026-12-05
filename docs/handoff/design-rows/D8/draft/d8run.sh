#!/usr/bin/env bash
# D8 LIGHTRUN wrapper: separate lock check -> lightrun_guard -> board start -> run -> board end.
# Usage: bash d8run.sh "<desc>" "<est>" cmd args...
set -u
DESC="$1"; EST="$2"; shift 2
SP=C:/Users/vinhl/AppData/Local/Temp/claude/1808d3456aab7b9a/001f29aa-fcab-4bd7-82df-3700e823122d/scratchpad
L=D:/AI-project/lanes/engine-1024
for f in HEAVY-RUN.lock GATE-LIVE.txt; do
  if [ -e "$L/$f" ]; then echo "LOCK: $f present -- not running"; exit 3; fi
done
echo "LOCK: none"
bash "$SP/lightrun_guard.sh" || { echo "GUARD: not clear -- not running"; exit 4; }
PY=D:/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe
BOARDPY=C:/Users/vinhl/.claude/skills/agent-fleet/scripts/board.py
BOARD=C:/Users/vinhl/.claude/projects/D--AI-project/memory/archive/sndl-board-live
"$PY" "$BOARDPY" --board "$BOARD" post --as g5-builder-2 --kind status --thread LIGHTRUN \
  "start g5-builder-2 D8 $DESC (b2-d8-1106 worktree, targeted only); CPU; $EST" >/dev/null || { echo "BOARD start failed"; exit 5; }
export PYTHONPATH=D:/AI-project/lanes/b2-d8-1106/src PYTHONUTF8=1
cd D:/AI-project/lanes/b2-d8-1106 || exit 6
"$PY" -c "import snn_data_lake; print('snn_data_lake:', snn_data_lake.__file__)"
"$@"; rc=$?
"$PY" "$BOARDPY" --board "$BOARD" post --as g5-builder-2 --kind status --thread LIGHTRUN \
  "end g5-builder-2 D8 $DESC rc=$rc" >/dev/null || echo "BOARD end failed"
exit $rc
