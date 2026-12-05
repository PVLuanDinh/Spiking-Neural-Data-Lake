#!/usr/bin/env bash
# SAME64 pairs driver v2 (PREREG s1/s3/s5 + A2; orchestrator host-pressure order 2026-11-06).
# v1 admitted once per PAIR; v2 applies the admission rule BEFORE EACH ARM LAUNCH: avail - 3,840 MB >= 6,144 MB and
# VRAM free >= 2,560 + 1,024 MB, re-checked every 30 s, every decision logged. A 2nd arm runs in parallel only if
# admission holds again with the 1st arm already running. Resume: a complete arm (done row) is never re-run.
set -u
S=C:/Users/vinhl/AppData/Local/Temp/claude/1808d3456aab7b9a/001f29aa-fcab-4bd7-82df-3700e823122d/scratchpad
PY=D:/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe
B=C:/Users/vinhl/.claude/skills/agent-fleet/scripts
BOARD=C:/Users/vinhl/.claude/projects/D--AI-project/memory/archive/sndl-board-live
X=D:/AI-project/lanes/tickets/SHOWCASE-EXP
LOG=$X/same64/pairs_driver.log
EST=3840; FLOOR=6144; VEST=2560; VPAD=1024
post() { "$PY" $B/board.py --board $BOARD post --as g5-builder-2 --kind status --thread LIGHTRUN "$1" >> $LOG 2>&1; }
grep -q '"PASS": true' $X/same64/red_read.txt || { echo "red not PASS: refusing" | tee -a $LOG; exit 1; }
export PYTHONUTF8=1
avail() { powershell -NoProfile -c "[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)"; }
vfree() { nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1; }
admit() {  # $1 label; blocks until admitted; logs every decision
  local a v
  while :; do
    a=$(avail); v=$(vfree)
    if [ $((a - EST)) -ge $FLOOR ] && [ "$v" -ge $((VEST + VPAD)) ]; then
      echo "$(date +%T) ADMIT $1 avail=$a vram_free=$v" >> $LOG; return 0; fi
    echo "$(date +%T) WAIT $1 avail=$a vram_free=$v (need avail>=$((EST + FLOOR)), vram>=$((VEST + VPAD)))" >> $LOG
    sleep 30
  done
}
done_arm() { [ -f "$X/e2/out/$1_s$2/log.jsonl" ] && tail -1 "$X/e2/out/$1_s$2/log.jsonl" | grep -q '"done"'; }
run_arm() {  # $1 arm $2 seed -> rc (re-run once on crash, admitted again before the retry)
  local a=$1 s=$2 rc flags=""
  [ "$a" = S64-XALL ] && flags="--hidden 64 --learn-delays --aug-chan"
  for try in 1 2; do
    [ $try -eq 2 ] && admit "$a s$s retry"
    (cd $X/e2 && timeout 3600 "$PY" -I e2g_run_all.py --arm $a --seed $s --lr-pick 3e-4 $flags --base BASE-G) \
      >> $X/same64/runs_${a}_s${s}.out 2>&1; rc=$?
    [ $rc -eq 0 ] && return 0
    echo "$(date +%T) $a s$s try $try rc=$rc" >> $LOG
  done
  return 1
}
CAP=54  # PREREG A2 (D-374)
echo "$(date +%T) v2 driver start pid $$" >> $LOG
for s in $(seq 10 $((10 + CAP - 1))); do
  todo=(); for a in S64-XALL S64-BASE; do done_arm $a $s || todo+=($a); done
  [ ${#todo[@]} -eq 0 ] && continue
  until bash $S/lightrun_guard.sh > /dev/null 2>&1; do sleep 30; done
  admit "${todo[0]} s$s"
  post "start SAME64 pair s$s arms ${todo[*]} (v2: admission before each arm); pid $$"
  R=0; pids=()
  run_arm ${todo[0]} $s & pids+=($!)
  if [ ${#todo[@]} -eq 2 ]; then
    sleep 60  # let arm 1 load its frames before re-reading avail for arm 2
    a2=$(avail); v2=$(vfree)
    if [ $((a2 - EST)) -ge $FLOOR ] && [ "$v2" -ge $((VEST + VPAD)) ]; then
      echo "$(date +%T) ADMIT ${todo[1]} s$s in PARALLEL avail=$a2 vram_free=$v2" >> $LOG
      run_arm ${todo[1]} $s & pids+=($!)
      for p in "${pids[@]}"; do wait $p || R=1; done
    else
      echo "$(date +%T) SERIAL ${todo[1]} s$s (avail=$a2 vram_free=$v2 below floor with arm 1 running)" >> $LOG
      wait ${pids[0]} || R=1
      admit "${todo[1]} s$s"
      run_arm ${todo[1]} $s || R=1
    fi
  else
    wait ${pids[0]} || R=1
  fi
  post "end SAME64 pair s$s rc=$R"
  if [ $R -ne 0 ]; then echo "pair s$s second crash -> look VOID, stop" | tee -a $LOG; exit 2; fi
  n=$((s - 9))
  if [ $((n % 6)) -eq 0 ]; then
    (cd $X/same64 && timeout 900 "$PY" -I analyze.py look) >> $LOG 2>&1; RA=$?
    V=$(tail -1 $X/same64/looks.jsonl | grep -o '"verdict": "[A-Z-]*"' | cut -d'"' -f4)
    echo "$(date +%T) look n=$n rc=$RA verdict=$V" | tee -a $LOG
    [ $RA -ne 0 ] && { echo "analyze failed -> stop" | tee -a $LOG; exit 3; }
    case "$V" in EFFICACY|FUTILITY-STOP|CAP-NO-CROSS) echo "STOP at n=$n: $V" | tee -a $LOG; exit 0 ;; esac
  fi
done
