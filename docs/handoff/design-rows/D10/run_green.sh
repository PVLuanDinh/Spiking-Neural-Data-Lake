#!/usr/bin/env bash
# D10 GREEN: the section-6 unit tests, the replacement live-brain positive, the rest of
# test_g9_posed_actor.py, and the existing grown_code tests, on worktree b2-d10-1106.
PY=D:/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe
WT=D:/AI-project/lanes/b2-d10-1106
export PYTHONUTF8=1 PYTHONPATH="$WT/src"
cd "$WT" || exit 9
"$PY" -c "import snn_data_lake;print(snn_data_lake.__file__)"
FILES="tests/test_grown_code_apical.py tests/test_g9_posed_actor.py tests/test_grown_code.py \
tests/test_column_batch.py tests/test_g9_growth_adapter.py tests/test_g9_live_home_boot.py"
echo "FILES: $FILES"
"$PY" -m pytest --no-cov -p no:cacheprovider -q -s $FILES
echo "GREEN rc=$?"
