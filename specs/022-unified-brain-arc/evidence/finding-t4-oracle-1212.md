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
