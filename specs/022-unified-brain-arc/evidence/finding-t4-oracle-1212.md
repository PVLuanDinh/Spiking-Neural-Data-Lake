# FINDING T4-ORACLE (2026-12-12)

Ruling: reviewers A+B, relayed by the coordinator 04:27Z. Owner of the follow-up: PR 23's owner,
design row (b) (BATTERY-OWED-PR23, 2026-12-12 ~03:00Z line).

## What was seen

tests/test_real_percept_stream.py (pool) on win32, main 6380fd807 vs the landing fix 096afc3e4
(PR 23 through e04b7b2b2, with T4 (a) `decide` all-tie fix), as relayed by the coordinator:

| read | main | landing fix 096afc3e4 |
|---|---|---|
| CAP1 seeds DEAD (readout answered the prior on every held-out row) | 0 of 8 | 3 of 8 (seeds 2, 5, 6) |
| CAP1 mean accuracy | 0.650 | 0.593 |
| CAP1 accuracy, fix minus main, live seeds | | seed 0 -0.083, seed 1 +0.119, seed 3 -0.211, seed 4 -0.283 |
| L-R1 oracle mean (acc - persistence) | -0.018 | -0.043 |

The per-seed win32 rows (all 8 seeds, both trees) are the landing lane's output; they are to be
attached here from that lane, not re-typed.

Cloud cross-check (synthetic stream, no perception packs; /tmp/rps cells, PR 23 e50b20b9f vs main):
the lone CAP1 / NEUTER_PERCEPT unit is drawn I (-1) on seeds 2, 5, 6; its readout row is all zero
after the bounded solve; every held-out row of those seeds' last refit ties (tied 19/24/27 CAP1,
60/60 NEUTER). With `_signed` False (the unconstrained twin) the same cells match main's signature.

## Cause (UNVERIFIED)

Lone I-signed units: one-grower T4 (10bd17fc0) binds each percept unit's readout row to the Dale
sign of its placement draw. A unit drawn I cannot carry a positive one-hot target, so its row is
clipped to zero and the unit is readout-dead. Not verified on the real stream (the oracle and the
live-seed moves may have further causes).

## Disposition

- The T4 sign draw is DORMANT BY DEFAULT: `neurogenesis_engine.T4_SIGN_LIVE = False`, read at
  engine construction (`_signed`). Off = the pre-T4 readout (no signs on the model, the
  unconstrained solve). Reds: tests/test_t4_sign_dormant.py (intents 3ec64c8c5, build 6fd07a007).
- Switching it on is a DATED step, only after design row (b) (sign units by function, or Dale's
  rule at the population level, with a scale note) passes.
- `decide`'s all-tie fix (a) (e50b20b9f) STAYS: it is correct whatever the sign layout.
- The landing lane re-runs the oracle, CAP1 and the pins on win32 expecting main's numbers.

## Amendment 2026-12-12 ~07:00Z (reviewers A+B, relayed): the oracle loss is PR 23-wide, NOT T4

With T4 off (the default since 6fd07a007), clean PR 23 866e2e9d2 and the landing tree d01624ad7 read
IDENTICALLY on win32 (landing lane, relayed 06:56Z). So the difference is platform-independent of the
composition and belongs to PR 23 itself.

| read (win32) | main 6380fd807 | T4 on (landing fix 096afc3e4) | T4 off (PR 23 866e2e9d2 = landing d01624ad7) |
|---|---|---|---|
| L-R1 oracle mean (acc - pers) | -0.018 | -0.043 | -0.056 (t -3.745) |
| oracle per seed 0..7 | owed (landing lane, driver below) | owed | -0.100, -0.072, -0.017, -0.042, -0.014, -0.028, -0.044, -0.133 |
| CAP1 DEAD seeds | 0 of 8 | 3 of 8 | 0 of 8 |
| CAP1 acc seeds 0, 1, 3, 4 | 0.825, 0.567, 0.714, 0.694 | 0.742, 0.686, 0.503, 0.411 | 0.742, 0.686, 0.503, 0.411 (unchanged) |
| CAP1 acc seed 2 | 0.664 | DEAD | 0.561 |
| CAP1 mean | 0.650 | 0.593 | 0.580 |

- What T4 explains: the lone I-signed units and the DEAD CAP1 seeds, and nothing else. With one unit
  and rates >= 0 the least-squares readout is already >= 0, so an E-signed lone unit gives exactly the
  unsigned answer; that is why CAP1 seeds 0, 1, 3, 4 keep their T4-on values (cloud: CAP1 T4 on == off
  on all 8 seeds).
- The ORACLE LOSS against main (and the CAP1 live-seed moves) is PR 23-wide. Its cause is
  UNVERIFIED and it is NOT T4. Seed 7 is 0.133 below persistence, worse than main by more than 0.1
  (A's block condition): landing is blocked until a win32 bisect with T4 forced off names the cause.
- Bisect driver (read-only, real packs, T4 forced off at every commit, refuses off the packs):
  /mnt/project-files/g3/oracle-bisect-win32-1212/oracle_cell.py. Points (ancestry order, all on PR 23's
  first line): main 6380fd807 (baseline), 490de9a3a (GAP4 steps 2-3), 4fb27341d (T2+T3 admission),
  c2418a746 (per-batch refit seed), e0478c561 (T5 commit), 3f3bacb35 (T5 gate once; = 10bd17fc0^,
  which equals 10bd17fc0 with T4 off), d2d3d2040 (opt-in a3 stop), eee976b72 (= bf9ca4581^),
  bf9ca4581 (tie order), a31304583 (full_history, dormant), 968a849e5 (R4 width), e50b20b9f
  (decide all-tie), 866e2e9d2.
- Regression floors: tests/test_real_percept_stream.py ORACLE_WIN32_T4OFF_FLOORS (win32 only), a
  guard against falling further, never a statement that these values are acceptable.
- rb6 (memory_diagnostic) moved with T4 dormancy too (0.5551/0.5519 -> 0.6208/0.6451, equal on linux
  and win32); re-pinned on the signed line; both accuracies are higher, the e1 - e1-0 margin fell.

### FINDING RB6-HISTORY-MARGIN (A+B, 2026-12-12 07:16Z): history now costs the grower accuracy

- RB6-HISTORY-MARGIN: the grower's unseen-order margin e1 - (e1-0) on the rb6 fixture (seed 4242)
  went +0.0032 (0.5551 - 0.5519, T4 on) -> -0.0243 (0.6208 - 0.6451, T4 off; linux = win32): the
  margin FLIPPED SIGN, so with T4 dormant history now COSTS the grower accuracy here (the
  history-free arm reads higher). A finding, not a re-pin footnote. Both levels
  rose, so this is not a level cost; it bears on never-forget (P4b) because the history arm is the one
  that carries what came before. No re-test is owed now; it is read beside the oracle bisect (same
  win32 driver points), and any claim about history benefit on the grower names this item.

### Win32 bisect, T4 off (landing lane, relayed 2026-12-12 07:54Z) -- oracle and RB6-HISTORY-MARGIN

- Oracle (8 seeds) moves at three commits: c2418a746 (per-(seed, batch) refit reseed) mean -0.0181 ->
  -0.0431 (seed 4 0 -> -0.067, seed 7 0 -> -0.136; 176b3a9ea reads the same); e0478c561 (T5
  commit/prune at a later sleep) -0.0344 (seeds 0, 4 back to 0, seed 6 -0.050, seed 7 -0.153);
  39d750a9a (T5 write-ahead commit) seed 3 -0.011 -> -0.106; 3f3bacb35 seed 3 -0.111, mean -0.0469.
  Seeds move both ways, so A+B ruled a fresh paired block decides (ORACLE-BLOCK-PREDATA-1212.md); the
  per-seed floors stay a tripwire only.
- RB6-HISTORY-MARGIN, DATED CORRECTION of the cause line above and of the rb6 re-pin comment: the
  margin FIRST flips at c2418a746, before T4 existed: parent 0c99e9c8a +0.003178 (exactly the old
  pins 0.5551/0.5519), c2418a746 -0.147246 (e1 0.588983, e1-0 0.736229), far larger than the -0.0243
  at 866e2e9d2. So the move is NOT "caused by the T4 sign draw going dormant" alone: the reseed
  flipped it, and later commits (T4 on then off among them) moved it back toward zero. The rb6 pin
  values stand (they are what the tree reads); their cause line is corrected here, and any re-pin
  names this bisect. Asked A+B whether rb6 becomes a reported cell with its own read on the 48-seed
  block (the driver already prints it per side, report-only).

**Dated line 2027-01-02 (owner G3): CLOSED by removal.** The sign draw left the code; see the dated line in
one-grower-t4-sign-1205.md.
