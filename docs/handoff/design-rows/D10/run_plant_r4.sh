#!/usr/bin/env bash
# D10: (1) gain=1 plant RED on the replacement live-brain positive (worktree b2-d10-1106);
#      (2) R4 = the additive-era test 437, run unchanged on the 2f5a9c22 control worktree.
# Caller runs the HEAVY-RUN/GATE-LIVE check and lightrun_guard.sh first, and posts LIGHTRUN start/end.
PY=D:/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe
D10=D:/AI-project/lanes/tickets/DESIGN-ROWS-1106/D10
WT=D:/AI-project/lanes/b2-d10-1106
CTL=D:/AI-project/lanes/b2-d10ctl-1106
export PYTHONUTF8=1

echo "=== PLANT (gain=1) on $(git.exe -C $WT rev-parse HEAD) + working tree"
cd "$WT" || exit 9
PYTHONPATH="$WT/src;$D10" "$PY" -c "import snn_data_lake;print(snn_data_lake.__file__)"
PYTHONPATH="$WT/src;$D10" "$PY" -m pytest --no-cov -p no:cacheprovider -p plant_gain1 -q -s \
  "tests/test_g9_posed_actor.py::test_apical_return_changes_brains_own_next_answer_untrained_and_random_do_not"
echo "PLANT rc=$?"

echo "=== R4 (additive-era 437) on control $(git.exe -C $CTL rev-parse HEAD)"
cd "$CTL" || exit 9
PYTHONPATH="$CTL/src" "$PY" -c "import snn_data_lake;print(snn_data_lake.__file__)"
PYTHONPATH="$CTL/src" "$PY" -m pytest --no-cov -p no:cacheprovider -q \
  "tests/test_g9_posed_actor.py::test_learned_return_changes_brains_own_next_answer_untrained_and_random_do_not"
echo "R4 rc=$?"
