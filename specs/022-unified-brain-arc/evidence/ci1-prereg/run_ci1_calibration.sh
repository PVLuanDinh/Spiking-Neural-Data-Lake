#!/usr/bin/bash
# CI1 calibration block (seeds 741_001-741_004; NEVER counted). NOT READY: cases 2.15, 2.18 and 2.20 (lock-turn runs)
# and both reviewer acks are owed. Resumable. ORDER (r4 R4.13, enforced below):
#   Phase 1  E_SCOPED + E_DEFAULT on all four seeds (MEASUREMENT only) -> LP / LP_D = max peaks over the seeds.
#   Gate     every gating cell on 741_001 (presized arms, s3 plants 3.3/3.5, 2.5 E_LEAK, 2.6 LT2 leak, 0a J, s4
#            determinism, 0b 2b restored-vs-reset invariance), then the script STOPS (exit 3, GATE-PENDING) until the gate is read and GATE-READ names
#            this CI1_HEAD.
#   Phase 2  every other cell on 741_002-741_004.
# VOID RULE (r4 R4.13): a gate failure that forces a code change touching the E arms, the stream, the driver or the eval
# path VOIDS Phase 1 on all four seeds (delete $OUT/phase1 and rerun); a change touching only presized arms or plants
# keeps it, and the reviewers record that ruling in $OUT/PHASE1-KEEP as one line "OLD_HEAD..NEW_HEAD FILES", FILES =
# every path `git diff --name-only OLD..NEW` reports under the build tree, comma-joined in git's order. The script
# recomputes FILES and refuses unless that exact line is present, so a keep cannot be granted silently or for a
# different change. The runner and this script live OUTSIDE git, so Phase 1 also records their sha12 (the same values
# every run header prints); if either differs now, the keep line must end with " runner:OLD12>NEW12 script:OLD12>NEW12"
# (both fields, unchanged ones as X>X), and a tools change at the same head needs the line too. Gate and Phase 2 cells live under $OUT/h_<head12>, so a new head reruns them from scratch.
export PATH=/usr/bin:$PATH PYTHONPATH='D:/AI-project/lanes/ci-in-build-1201/src' OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
export PYTHONHASHSEED=0 CI1_HEAD="${CI1_HEAD:?set CI1_HEAD to the frozen build sha}" CI1_PYD_SHA12="${CI1_PYD_SHA12:?set CI1_PYD_SHA12 (r4 pin)}"
cd /d/AI-project/lanes/tickets/CI1-CLASS-INCREMENTAL || exit 1
PY=${PY:-/d/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe}
OUT=${OUT:-out_calibration}; P1=$OUT/phase1; G=$OUT/h_${CI1_HEAD:0:12}; mkdir -p $P1/logs $G/logs
GATE_SEED=741001; REST="741002 741003 741004"; SEEDS="$GATE_SEED $REST"

# ---- Phase 1 head check (before any cell is reused)
BUILD=${BUILD:-/d/AI-project/lanes/ci-in-build-1201}
sha12() { sha256sum "$1" | cut -c1-12; }
TOOLS="$(sha12 run_ci1.py) $(sha12 "${BASH_SOURCE[0]}")"  # runner, this script (outside git; in every run header)
if [ -f $P1/head ] && { [ "$(cat $P1/head)" != "$CI1_HEAD" ] || [ "$(cat $P1/tools)" != "$TOOLS" ]; }; then
  RANGE="$(cat $P1/head)..$CI1_HEAD"
  FILES=$(git -C "$BUILD" diff --name-only "$RANGE" | paste -sd, -) || { echo "REFUSED: cannot diff $RANGE"; exit 2; }
  read -r R0 S0 < $P1/tools; read -r R1 S1 <<< "$TOOLS"
  LINE="$RANGE $FILES"; [ "$R0 $S0" != "$TOOLS" ] && LINE="$LINE runner:$R0>$R1 script:$S0>$S1"
  if ! grep -qxF "$LINE" $OUT/PHASE1-KEEP 2>/dev/null; then
    echo "REFUSED: Phase 1 ran at $(cat $P1/head) (runner/script $R0 $S0), now $CI1_HEAD ($TOOLS). Phase 1 is VOID unless the"
    echo "reviewers rule the change touches only presized arms or plants, by writing this exact line to $OUT/PHASE1-KEEP:"
    echo "$LINE"; exit 2
  fi
  echo "PHASE1 KEPT: $LINE" | tee -a $OUT/done.log
fi

cell() { # cell DIR SEED ARM [L] [PLANT] [TASKS]
  local tag=$2_$3${5:+_$5}
  [ -f $1/$tag.json ] || $PY run_ci1.py arm --seed $2 --arm $3 ${4:+--l-peak $4} ${5:+--plant $5} ${6:+--tasks $6} \
    --out $1 > $1/logs/$tag.log 2>&1
}
export -f cell; export PY

# ---- Phase 1: MEASUREMENT on all four seeds
for s in $SEEDS; do for a in E_SCOPED E_DEFAULT; do echo "$P1 $s $a"; done; done | xargs -P 8 -L 1 bash -c 'cell $0 $1 $2'
for s in $SEEDS; do for a in E_SCOPED E_DEFAULT; do
  [ -f $P1/${s}_$a.json ] || { echo "HALT: Phase 1 cell ${s}_$a missing (see $P1/logs)"; exit 1; }
done; done
[ -f $P1/head ] || { echo "$CI1_HEAD" > $P1/head; echo "$TOOLS" > $P1/tools; }
peak() { $PY -c "import json,sys;print(max(json.load(open(f'$P1/{s}_$1.json'))['l_peak'] for s in sys.argv[1:]))" $SEEDS; }
LP=$(peak E_SCOPED); LP_D=$(peak E_DEFAULT); echo "LP=$LP LP_D=$LP_D" | tee $G/logs/peaks.log

seed_cells() { # every non-Phase-1 cell of one seed, one per line: DIR SEED ARM L PLANT TASKS
  for a in P_NAIVE R P_SCOPED; do echo "$G $1 $a $LP - -"; done; echo "$G $1 P_DEFAULT $LP_D - -"
  for a in E_REFIT F PERMUTED E_NOGROWTH; do echo "$G $1 $a - - -"; done
  echo "$G $1 E_SCOPED - r_p1 -"   # 3.5 R-P1: task 2 reopens without its growth records (every seed)
  echo "$G $1 J $LP - 2"           # 0a row J, every seed
}
runcells() { sed 's/ - / "" /g; s/ -$/ ""/' | xargs -P $1 -L 1 bash -c 'cell $0 $1 $2 "$3" "$4" "$5"'; }

# ---- Gate: every gating cell on 741_001, then STOP
{ seed_cells $GATE_SEED; echo "$G $GATE_SEED E_LEAK - - -"; echo "$G $GATE_SEED E_SCOPED - lt2_leak 2"; } | runcells 12
mkdir -p $G/det
for a in E_SCOPED E_DEFAULT E_REFIT F PERMUTED E_NOGROWTH; do echo "$a"; done | xargs -P 6 -I{} sh -c \
  "[ -f $G/det/${GATE_SEED}_{}.determinism.json ] || $PY run_ci1.py determinism --seed $GATE_SEED --arm {} --tasks 2 --out $G/det"
for a in P_NAIVE R P_SCOPED; do echo "$a"; done | xargs -P 3 -I{} sh -c \
  "[ -f $G/det/${GATE_SEED}_{}.determinism.json ] || $PY run_ci1.py determinism --seed $GATE_SEED --arm {} --tasks 2 --l-peak $LP --out $G/det"
[ -f $G/det/${GATE_SEED}_P_DEFAULT.determinism.json ] || \
  $PY run_ci1.py determinism --seed $GATE_SEED --arm P_DEFAULT --tasks 2 --l-peak $LP_D --out $G/det
[ -f $G/det/${GATE_SEED}_E_SCOPED.invariance.json ] || \
  $PY run_ci1.py invariance --seed $GATE_SEED --arm E_SCOPED --tasks 2 --out $G/det > $G/logs/invariance.log 2>&1  # 0b 2b once on real data
if ! grep -qx "$CI1_HEAD" $G/GATE-READ 2>/dev/null; then
  ls $G/*.json $G/det/*.json > $G/GATE-PENDING 2>/dev/null
  echo "GATE STOP: read the 741_001 gate cells (listed in $G/GATE-PENDING: s2 cases, s3 plants, 2.5, 2.6, s4) BEFORE"
  echo "Phase 2. To continue, write the line $CI1_HEAD to $G/GATE-READ and rerun."; exit 3
fi

# ---- Phase 2: the remaining seeds
for s in $REST; do seed_cells $s; done | runcells 12
echo "CALIBRATION PHASES DONE $CI1_HEAD $(ls $P1/*.json $G/*.json | grep -vc state)" >> $OUT/done.log
