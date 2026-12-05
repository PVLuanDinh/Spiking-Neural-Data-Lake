#!/usr/bin/env bash
# D3 phase-2 LIGHTRUN wrapper: refuses on a D-20b lock or < 3 GB free RAM, logs start/end/rc and the full
# output to the row folder (counted, never tailed). Usage: run.sh <label> <python args...>
set -u
ROW="D:/AI-project/lanes/tickets/DESIGN-ROWS-1106/D3"
LOGDIR="$ROW/logs"
mkdir -p "$LOGDIR"
label="$1"; shift
for lock in D:/AI-project/lanes/engine-1024/HEAVY-RUN.lock D:/AI-project/lanes/engine-1024/GATE-LIVE.txt; do
  if [ -e "$lock" ]; then echo "REFUSED: $lock present"; exit 97; fi
done
free_kb=$(powershell.exe -NoProfile -Command "(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory" | tr -d '\r')
if [ "${free_kb:-0}" -lt 3145728 ]; then echo "REFUSED: free RAM ${free_kb} KB < 3 GB"; exit 98; fi
export PYTHONPATH="${SRC_OVERRIDE:-D:\\AI-project\\lanes\\d3-1106\\src}" PYTHONUTF8=1
if [ -z "${KEEP_CUDA:-}" ]; then export CUDA_VISIBLE_DEVICES=; else unset CUDA_VISIBLE_DEVICES; fi
echo "env: PYTHONPATH=$PYTHONPATH CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES-<unset>}" >&2
PY='D:/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe'
log="$LOGDIR/$label.log"
start=$(date '+%Y-%m-%d %H:%M:%S %z')
{
  echo "label: $label"; echo "start: $start"; echo "free_ram_kb: $free_kb"; echo "cmd: python $*"; echo "----"
} > "$log"
cd "${RUN_CWD:-D:/AI-project/lanes/d3-1106}"
"$PY" "$@" >> "$log" 2>&1
rc=$?
end=$(date '+%Y-%m-%d %H:%M:%S %z')
{ echo "----"; echo "end: $end"; echo "rc: $rc"; } >> "$log"
echo "$label start=$start end=$end rc=$rc log=$log sha12=$(sha256sum "$log" | cut -c1-12)"
exit $rc
