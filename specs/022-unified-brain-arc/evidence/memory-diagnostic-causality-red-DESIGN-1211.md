# memory_diagnostic causality red at cut 24: diagnosis and proposed fix (r0)

Date: 2026-12-11. Owner: G3 runners thread (PR 23). Status: DESIGN r0, nothing built. Blocks the G3 landing
(claude/land-g3-main-1210). Instrument: src/snn_data_lake/instruments/memory_diagnostic.py,
`check_transport_causality`, self-check on the 48-event fixture (b 16, registered cuts 24/32/40).

## 1. What fails (reproduced on PR 23 head 1250a5d94, cloud, 1 min 55 s)

```
{'verdict': False, 'numbers': {'cuts': [24, 32, 40], 'reached': [True, True, True],
 'pool-copy': [True, True, True], 'pool-act': [True, True, True], 'tap_crc_unchanged': [True, True, True]},
 'red': {'leaky_tap': [False, True, True]}}
```

Every honest condition holds at every cut: every cut reaches the final W, both transport arms'
predictions before each cut are unchanged, and the tap's W at b is unchanged. What fails is the RED: the
leaky tap (which lists the final W as the weights at b) does not change pool-copy's predictions before
cut 24. So the instrument loses its teeth at cut 24. No arm leaks.

## 2. Cause (dev probe, scratch /tmp/mdiag, nothing counted)

- The red reads only pool-copy's argmax `predictions[:cut]`. The leak enters pool-copy's FEATURES from
  event b (16) on, but whether it flips an argmax depends on how far the mutated stream's final W sits
  from the original's. At cut 24 only 8 predictions (16-23) read the tap, and none flips. At cuts 32 and 40
  some do (25, 31 / 25, 31, 36, 37).
- The leaked features DO differ before cut 24. Per-event feature digests `phi` (exact CRC of the arm's
  features) differ at events 18, 20, 21 (0-based) under the leaky tap. The readout's own predictions differ
  at 21 and 22.
- Why it moved between builds: c2418a74 (each refit seeded from (seed, batch id)) changed every refit's W,
  so which argmax flips changed. At a204eb804 the red missed at cut 40; after the 16a "reached" fold it
  missed at cut 24. An argmax-only red is fragile to any W change. Disabling the refit seed alone does not
  clear it, because the sensitivity, not the seed, is the problem.
- Index note: `mutate_suffix(stream, cut)` changes events numbered >= cut (1-based), i.e. 0-based index
  >= cut - 1. `predictions[:cut]` is still causal because a prediction is made before its event is
  observed. `phi[i]` is computed from event i itself, so the unchanged prefix for features is
  `phi[:cut - 1]`. Measured: honest `phi` first differs at index 23 for cut 24, so `phi[:23]` is equal.

## 3. Proposal (recommended): read the leak where it enters, on both sides

Per reached cut, in `check_transport_causality`:
- Honest side, STRICTER: both transport arms must keep `predictions[:cut]` (as today) AND
  `phi[:cut - 1]` byte-equal under the mutated stream's honest tap. The features an arm computed from the
  prefix plus w@b may not move.
- Red: the leaky tap must change pool-copy's `predictions[:cut]` OR `phi[:cut - 1]`. A leak is caught
  where it enters the arm (its features read the final W), not only once it flips an argmax.
- `numbers` and `red` report both observables separately per cut (`leak_predictions`, `leak_phi`), so the
  argmax-only reading stays visible.
- Nothing is skipped, loosened on the honest side, or re-pinned. The cuts (24/32/40), b (16), fixture and
  seeds are unchanged.

Expected on this fixture (from the probe): honest phi[:cut - 1] equal at all three cuts; leak_phi True at
24/32/40; leak_predictions False/True/True.

Reds (written before the build, own commit):
- R1: the self-check passes with both observables, and reports leak_predictions [False, True, True].
- R2 (honest-side teeth): a planted tap whose per-event activity reads one event past the cut (a
  look-ahead fault) fails the honest phi condition at every cut where it applies.
- R3: a leaky tap still fails `verdict` if `phi` is excluded from the red and the cut is 24 (the old
  reading), so the old fragility stays recorded.

## 4. Alternative considered (not recommended)

- Fixture ruling: treat a reached cut whose leak flips no argmax as "did not bite" and drop it from the red,
  like "did not reach". This would loosen the red (a cut where the instrument cannot see a leak would no
  longer fail). Rejected.
- Changing the cuts, b or the mutation seed: re-pinning, refused by the ask.

## 5. Questions for A + B

- Q1: phi on both sides as in section 3?
- Q2: does the red stay "pool-copy only" (as today), or also pool-act?
- Q3: is R2's look-ahead fault acceptable as the honest-side teeth, or do you want a different planted fault?
