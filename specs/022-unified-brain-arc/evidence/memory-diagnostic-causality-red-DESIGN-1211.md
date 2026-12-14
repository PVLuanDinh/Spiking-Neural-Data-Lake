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

## 6. A + B confirmed r0 for build (2026-12-11 00:15Z, relayed); built

Folded: phi on both sides over phi[:cut - 1], with the honest phi first difference recorded per cut;
validity precondition (a planted leak equal to the honest tap is INVALID, not a pass); the docstring
states phi equality is exact bytes within one platform and process; the old argmax-only red is named
seed-fragile. Q2 (B, stricter): each arm gets a planted leak that reaches it. pool-act reads only
`grower_activity`, never w@b (`ARMS["pool-act"] = (rp.N, ("grower_activity",))`, memory_diagnostic.py
line 301), so the leaky-W tap cannot reach it; its own planted leak is new, `_leaky_activity_tap`
(each delivery's activity slot holds the NEXT delivery's rates). Both arms report leak_predictions and
leak_phi.

- Reds' intents 4f9917e99 (before the build). Existing exact red-dict asserts updated to the new
  structure in the same commit (the old dict had one key; disclosed).
- Disclosed red edit after the intents: R2b's fault. The intents' sub-flip (1e-6 x the next event's
  feature 0) moved nothing. The grower's rates saturate (at cut 24 the next event's rates are
  [1, 1, 0] honest vs [1, 0, 1] mutated: equal sums, equal feature 0), and the pool ignores inputs below
  about 1e-2. R2b now adds SUB_FLIP x the next event's position-weighted rates to feature 0. Dev
  calibration (scratch, nothing counted): 0.05 and 0.1 move phi at some cuts only; 0.2 moves phi at all
  three cuts and flips no argmax; 0.4 flips an argmax at cut 24. SUB_FLIP = 0.2.
- Results (cloud): the self-check's causality line passes; R1 leak_predictions pool-copy [F, T, T]
  (the old reading, recorded); leak_phi and both arms' reds [T, T, T]; honest phi first differs at
  cut - 1 on both arms at every cut; R2 and R2b fail the check through pool-act's phi; R2b keeps every
  prediction; with the honest phi condition removed (mutant) both pass falsely. tests/
  test_memory_diagnostic.py: 89 pass; 3 fail before the R2b edit, of which rb6 is the known
  cloud-environment red (D-1 record 16a, not PR 23's) and the next item is section 7.

## 7. Second latent red behind it: `check_tap_read_only` (the self-check's next assert)

With causality green the self-check reaches the read-only check, and it fails:
`{'verdict': False, 'numbers': {'grower': all True, 'readout': True}, 'red': False}`. The honest
read-only conditions hold; the RED (`_writing_input_tap`: `_buf_x[-1][0] += 1e-3` at b, the D-1 record
16a ruling of 2026-12-05 ~05:03Z) changes none of GROWER_KEYS. It was masked: the causality assert came
first.

- Cause (measured): the newest buffered row is ALWAYS in the next refit's held-out slice
  (`ng_snn.marginal_holdout`; every refit after the tap on this fixture has n - 1 in its validation
  set), so the write only enters the gate's measurement, never a fit, and 1e-3 flips no gate reading.
- Measured alternatives (scratch): 1e-1 on the newest row moves predictions, fingerprint, refits;
  1e-3 on the OLDEST row moves fingerprint and refits; 1e-3 on feature 0 of EVERY buffered row moves
  predictions, fingerprint and refits.
- Proposal (asked of A + B, Q4): the writing-input tap writes 1e-3 to feature 0 of every buffered row
  at b (a write the next fit must read, whatever the holdout draws). Alternatives: the oldest row only,
  or the newest row the next fit trains on (depends on the holdout draw). Not built; the plant is the
  reviewers' ruling.

## 8. A + B confirmed the causality build f5c6bdd57 and ruled Q4 (2026-12-11 00:28Z, relayed); built

- DATED LINE (2026-12-11), R2b: SUB_FLIP = 0.2 was calibrated on the dev run (this fixture, scratch,
  nothing counted). The intents' 1e-6 moved nothing because the grower's rates saturate (the next
  event's rates at cut 24 are [1, 1, 0] honest vs [1, 0, 1] mutated) and the pool ignores input changes
  below about 1e-2.
- Q4 ruling: the 16a plant is kept unchanged (`_buf_x[-1][0] += 1e-3` at b). `check_tap_read_only`
  now compares a byte digest of the grower's buffer (`_buffer_digest`: one CRC of `_buf_x` and `_buf_y`
  after each event; `replay(..., buffer=True)`, off by default, read only). Honest: the tap-on digest is
  byte-equal to tap-off at every event. Red: the plant flips the digest (first at event index b = 16).
  The downstream keys (GROWER_KEYS) are reported beside it as `downstream`, never the condition. No plant
  change, no re-pin; the fallback (oldest row) was not needed: the digest is read from the engine's
  buffer lists without touching the grower.
- Reds' intents 493d50d04 (before the build): read-only red on the digest with buffer_first_diff == b,
  one digest per event and none by default, and the mutant (red judged on downstream keys alone, the
  pre-fix red) says no with every downstream key unchanged.
- FINDING (beside the grower held-out owed row): `ng_snn.marginal_holdout` picks by recency, so the
  newest buffered row is always in the next refit's held-out slice and a write there never reaches a
  fit. Measured on this fixture: every refit after the tap holds n - 1 out.
- Results (cloud): the full self-check passes ("memory_diagnostic self-check OK"; causality leaky tap
  [T, T, T], leaky activity [T, T, T], argmax-only pool-copy [F, T, T], pool-act [T, F, F]; tap
  read-only OK). tests/test_memory_diagnostic.py + tests/test_pool_selection.py: 217 pass, 1 skipped,
  1 fail = rb6, the known cloud-environment red (its cloud readings today 0.5614 / 0.5636 against
  pinned 0.5551 / 0.5519; not touched here).
- A + B CONFIRMED df80ff841 (2026-12-11 00:32Z, relayed). A's notes, no change now: the buffer digest is
  exact within one platform (as phi); it costs O(buffer) per event, so it is not switched on in a counted
  or long run without a scale line. Any further latent red behind this one goes back to A + B.

## 9. Vacuity precondition on the registered cuts (A + B ruling (i-a), 2026-12-12 05:44Z, relayed); built

- DATED PRE-DATA LINE (2026-12-12): the registered cut 40 becomes 38 under the T4-off default
  (neurogenesis_engine.T4_SIGN_LIVE = False). Evidence: the cut sweep
  /mnt/project-files/g3/memdiag-cut-sweep-t4off-1212.json. The red fires iff the honest pool-act phi
  first differs at c - 1; with T4 off it fires at 21, 25, 27-31, 35, 37, 38, 41, cannot be reached at 34,
  36, 42-47, and the tap-revision refusals are at 19 and 26.
- Rule (built in `select_cuts`, used by the self-check): for each registered cut c, step down through
  c, c-1, ..., c-7 (block CUT_BLOCK = 8, staying above b) and take the first admissible cut. A cut is
  admissible only when the mutated suffix reaches it, the pool-act replay accepts the mutated tap, and
  the HONEST run's pool-act phi first differs from the mutated run at c - 1. The precondition reads the
  honest run only, never the leak's verdict. A refused cut ("tap refused") is inadmissible. An empty
  block raises "REFUSED: no admissible cut in the block". Every run logs the registered and selected
  cuts and the refusals ("registered (24, 32, 40) selected (24, 32, 38) (refused: 40 vacuous, 39
  vacuous)").
- Record line (condition 5): the leaky_activity red was born at df80ff841 on the signed engine, and
  with the flag off it was already [T, T, F] there. Cut 40 was vacuous with T4 off from the start; the
  T4 dormancy did not break it.
- Reds a9ada9426: 40 -> 38 with 40 and 39 vacuous; the mutant bites at 38 (verdict True, leaky_activity
  and leaky_tap [T, T, T]); honest-only (leaks made honest select the same cuts); registered 44 -> 41 with
  44 "did not reach"; `_first_diff` patched to None -> no admissible cut.
- tests/test_memory_diagnostic.py now reads the selected cuts through a module fixture. DATED RE-PIN
  (report-only, for A + B to sign): r1 pool-copy leak_predictions [False, True, True] -> [True, True,
  True], because at 38 the pool-copy argmax red also bites.
- (B, low) Scope: this red only catches a leak whose first difference lands at c - 1. Any broader leak
  claim needs its own owed row (battery-owed log).
- 2026-12-12 (A's question on the r1 re-pin, measured in cloud): leak_predictions entries map to the
  cuts in order (entry i = cuts[i], one replay per cut, appended in the cut loop). The flip is entry 0,
  cut 24, which did not move. Its cause is the T4 sign draw going dormant (FINDING T4-ORACLE), not
  40 -> 38. Pool-copy leak_predictions: T4 on at 24/32/40 [F, T, T] (the old pin); T4 on at 24/32/38
  [F, T, F]; T4 off at 24/32/40 [T, T, T]; T4 off at 24/32/38 [T, T, T]. Entry 0 depends only on the
  flag, never on the other cuts, so there is no cross-talk between cuts. The 40 -> 38 change moves
  entry 2 only (T4 on: T -> F; T4 off: T -> T). The test's dated re-pin line names both changes; this
  line supersedes any reading that the cut change caused entry 0.
- rb6 at ab68701af fails the same as at 06871149d (the pre-(i-a) certified head): grower unseen-order
  {e1 0.6208, e1-0 0.6451} against pinned {0.5551, 0.5519}. It has moved from the 0.5614 / 0.5636
  above since T4 went dormant (0f7e322af), not since (i-a). It is listed as the cloud-environment red in
  BATTERY-OWED-PR23.md (red-test fixes row, PR 23 owner; judged on the owner's machine).

## 10. LP-sensitive red: target row by honest-run admissibility (A+B, 2026-12-12 ~07:00Z, relayed); built

- Win32 finding (landing lane, /mnt/project-files/g3/lp-red-win32-probe-1212/, PR 23 = landing): with
  T4 off the honest gate stays OPEN through refit 20 (event 96) and closes at refit 21 (event 100), so
  LP planted at rows 72/76/80 lands on open refits: no gate flips and no fingerprint move at any target
  from 72 to 96. `_lp_sensitive_red` read False, which failed check_r_a1's verdict, the self-check,
  test_replay_equivalence_mutations_and_ledger_reds and test_lp_sensitive_gate_fixture_flips_verdict;
  the `moded` taps at 84 were byte-identical (crc_W 2009814365). With T4 on, win32 flipped at every
  even target. Linux (both flags) closes the gate at refit 8 (event 48).
- Rule (`select_lp_target`, the (i-a) pattern): start at the registered row (80; f64 92), step by the
  stream's refit_every (4), take the first T whose rows T-8, T-4 and T all land on refits where the
  HONEST run's gate (no LP planted) is closed, with at least two gate reads after T. Only the honest
  run is read. The block is the rest of the stream; an empty block raises "REFUSED: no admissible LP
  target". The self-check logs registered / selected / refusals for (a, live), (a, causal), (f64, live).
  The `moded` fixture plants T-8, T-4, T and taps at T + 4.
- Selected: linux 80 / 80 / 92, no refusals (self-check OK). Win32 predicted 108 for (a, live) from the
  probe's closure at refit 21 (red test simulates it: gate open for 21 refits -> 108, and the fixed 80
  is vacuous); the win32 selection is read from the landing run's self-check log, not assumed.
- Reds: tests/test_memory_diagnostic_lp_target.py (intents 297cc470e).
- Scope (as B's line in sec 9): this red shows one recorded LP change can move gate and learner at an
  admissible row; it says nothing about rows the honest gate leaves open.
- (A, 2026-12-12 07:16Z, confirming 6fd523544) DISCLOSED: the target block runs to the end of the
  stream, so the platforms test DIFFERENT rows: linux tests row 80, win32 is predicted to test row
  108. A pass on one platform does not show the red at the other's row. Each landing run prints the
  selected row beside the result (the self-check's "LP red target" lines).
- DATED 2026-12-12 PER-PLATFORM DISCLOSURE (causality cuts, measured by the landing lane on win32 at
  landing bc0577d8c, T4 off; memdiag 95 passed, self-check rc 0): the cut rule selects (24, 32, 35) on
  win32 and (24, 32, 38) on linux. Win32 refused 40 "vacuous", 39/38/37 "did not reach", 36
  "vacuous". At 24/32/35 on win32: leaky tap [T, T, T], leaky activity [T, T, T], argmax-only pool-copy
  [T, T, T], pool-act [F, F, F] (linux at 38: pool-act [F, F, T]). The verdict reads phi OR
  predictions per arm (leaky_tap / leaky_activity), both [T, T, T] on both platforms, so the red's
  claim is unchanged; the argmax-only pool-act row is report-only (never pinned) and on win32 it
  catches at no cut. As with the LP target, the platforms test different third cuts (38 vs 35); a
  pass on one does not show the red at the other's cut, and each run logs the selected cuts.
- Same disclosure for the LP target, now MEASURED on win32 (bc0577d8c): (a, live) 108 and (a, causal)
  108, each refusing 80-104 "gate open"; (f64, live) 92. Linux: 80 / 80 / 92.
- (A, 2026-12-12 07:49Z) The argmax-only pool-act row differs by platform (linux [F, F, T] at 38, win32
  [F, F, F] at 35): it is NEVER cited as a cross-platform result.
