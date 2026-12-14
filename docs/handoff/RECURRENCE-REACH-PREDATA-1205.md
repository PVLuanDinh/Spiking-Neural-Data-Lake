# Recurrence reach on posed reads: pre-data text (2026-12-05, r2)

UNCERTIFIED, draft PR 31, not to merge. Asked by the coordinator 19:05Z (for C+D), with the
steps 6-8 thread's facts of 19:06Z. Nothing on the measured seeds has been run.

## Question

Does the brain's recurrent wiring reach what a posed reader reads, problem by problem, as built?
If it does not, which of two causes blocks it: the per-event carrier reset, or features read at
T_in = 1 before recurrence can act?

## Code and seeds

- Posed code as built: PR 48 head **9ae29fd4** (PosedActor.read_held, reservoir_fork,
  cells.pool_features), run from a detached checkout; the driver reads the commit from that tree
  and records `dirty`.
- Driver: `docs/handoff/recurrence-reach/run.py` (this commit). Throwaway home, no live home,
  nothing merged. Bind = the born-origin factory of tests/test_g9_posed_actor.py::_bind (n = 2,
  zero w_feed), copied, birth rows filtered to the problem's own units. Disclosed: zero w_feed means
  grown units add no feed, so the pool sees the encoder drive alone (as every posed reader does today).
- Seeds: brain seeds **100-107** (already exposed: D3 k probe, board lines 52/57). Episode seed = brain
  seed. Teaching: 10 epochs of `learn_part_d_episode` per problem. Read material: the first teach
  epoch's episodes, label-free.
- Problems: every entry of taught_problems.PROBLEMS: ii.xor, ii.twin, aii, c1d, ac1d (1 turn per
  event), i.S0C0, i.S1C0, i.S0C1, i.S1C1, U, U_S (3 turns per event, carried within the event).
  A problem that errors at bind is recorded as NOT READ by name and makes the census incomplete.
  Each row records the brain's R2 fault latch before and after it, to show whether an early fault
  closed the latch for later problems.
- The learner seed is 0 on every brain seed (the fixture factory), so answer counts vary by pool
  (brain seed) only.

## Arms (copies of THE reservoir; the brain's pool is never edited)

NEG = every recurrent weight negated (autapse too, if present). ZERO = every recurrent weight 0.
ENC0 = encoder zeroed (control: proves the measure can see a change). Pool config as built:
T_in 1, g 4, k 8, lambda 0.9, w 0.25.

## Cells

- **C0 as built**: `read_held(turns, pool=arm)` against `read_held(turns)` on the intact pool.
  Counted: line values moved (the reader's own line cut at the probe), answers changed, and beside
  them pool spikes moved and membrane values moved after the probe.
- **C1 carried (cause 1, reset)**: every read episode back to back on one fork, no reset, T_in 1.
  Lines moved, answers changed (the taught learner's `respond`), membrane moved.
- **C2 ticks (cause 2, T_in)**: per-event reset as built, T_in raised to 2, 4, 8 on the copy; NEG and
  ZERO against intact at the same T_in. Lines moved only (the learner was taught at T_in 1).
- **C3 magnitude (report only)**: recurrent weights x4 and x16 against ZERO, as built otherwise.

- **Join-sized cell (report, D)**: real joins on copies by the pool's own draw and apply (encoder
  row = row 0's): the six single joins the steps 6-8 thread used (draw seeds 7-12, sign +1) and one copy with 8 joins
  (seeds 1-8, alternating sign). Per event reset as built; counted on the learner's born lines
  (an open learner reads its first n lines; joined lines lie beyond them): lines moved, answers
  changed, params_differ. NEG and ZERO are the largest possible changes; a real join re-points
  only the entries its coin moves (about 8-16 synapses).

C1, C2 and C3 change the pool's regime: they are diagnostics, never "the brain as built".

## What counts

The pool is deterministic, so one moved value is a real difference. Per problem, over seeds 100-107:

- **VOID** on a seed, for a problem, if ENC0 moves 0 line values (the measure cannot see a change),
  OR if NEG or ZERO is not shown to act: its pool fingerprint must differ from the intact pool's
  (`params_differ`, recorded in C0) and it must move at least 1 line value in the C2 T_in 2 cell.
  A seed that fails this is VOID, never BLIND (r1, reviewer C item 1).
- **BLIND** if NEG and ZERO move 0 line values and 0 membrane values on every valid seed: blind as
  built, although the arm acts in a changed regime (T_in 2).
- **REACHES LINES** if NEG or ZERO moves at least 1 line value on every valid seed.
- **REACHES ANSWERS** if, in addition, NEG or ZERO changes at least 1 probe answer on every valid seed.
- REACHES ANSWERS is bound to the reader at 9ae29fd4 (it reads a window of about two dozen lines);
  it is re-read after any readout-encoding change (T131) before it is relied on (r1, C item 2).
- **MIXED** otherwise (reported per seed, counts toward nothing).

Cause reading, for a BLIND problem only: C1 alone restoring REACHES LINES names the reset; C2 at
T_in 2 alone restoring it names the tick count; both restoring it means the block is the first tick
after a reset (no earlier spike for recurrence to deliver), which neither cause carries alone.

## What it decides (proposal for C+D)

Merged C+D (r2): a held read counts as judged only on a REACHES ANSWERS problem, and its
transaction row quotes that problem's join-sized cell. REACHES LINES is reported, not counted
(sensitivity not shown). On BLIND the read is labelled HELD BY STRUCTURE / NOT READ, pinned by a
red. A lost held item holds the join or leave on every label; on BLIND a loss also voids the label
(it should be impossible).

## Disclosure: instrument check before this text

The driver was smoke-run once on brain seed **0** (the tests' fixture seed, excluded from the read)
with 1 teach epoch, to make it run (a birth-row filter was added after its first attempt). Seen on
seed 0: every 1-turn problem moved 0 line and 0 membrane values under NEG and ZERO (ENC0 moved
146-1088); every 3-turn problem moved lines (NEG 220, ZERO 138 of 2048) and some answers; C1 moved
lines on 1-turn problems (ii.xor NEG 71 of 1024); C2 moved lines from T_in 2; C3 moved 0 on 1-turn
problems. So the expected outcome is known from one seed; the eight seeds above test that it holds.
This differs from the steps 6-8 thread's "4 percepts on one fork with no reset move 0". Neither
figure was read as the cause until that thread reran its four percepts with the fingerprint assert
and a direct carried fork and compares, percept by percept, with C1 on fixture seed 0.

Runtime: about 40 s per seed at 1 epoch; at 10 epochs expected a few minutes per seed.

r2 note (19:22Z): the steps 6-8 thread found its probe never installed the negation (`_compile()`
result not assigned to `_syn`); rerun on fixture seed 0 reproduces C1 exactly (71/1024 carried, 0/1024
as built). The difference is the per-event reset. Join cell draws aligned to theirs (seeds 7-12).
