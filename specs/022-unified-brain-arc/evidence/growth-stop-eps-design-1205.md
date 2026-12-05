# Percept grower's train-RMSE stop: DESIGN NOTE, PRE-DATA DRAFT r1, 2026-12-05 (~20:45Z commit clock)

Status: design text only, for reviewers A and B. Nothing here is built, measured on the live stream or
in force. Any change on the live path (the percept grower inside the Brain) is Luan's own yes, and so is
the first live restart on it. Owner: the one-grower build thread (PR 23), same owner and expiry
(2026-12-31) as the expected-fail red `tests/test_ngsnn_eps_stop_many_classes.py`.

## 1. What the code does (read at PR 23 b4c86346)

- `growth/ng_snn.py` `NGSNN.fit`, top of the growth loop (line ~664):
  `if E.pow(2).mean().sqrt().item() < self.eps_tol: break`. `E` is the residual over the FITTED rows,
  started as `E = Y[tr_idx].clone()` (line ~588), i.e. the EMPTY predictor's residual, and `Y` is one-hot
  over `m = int(y.max()) + 1` columns. The same stop is copied in `_novelty_control` (line ~838).
- The engine passes `eps_tol = 0.28` (`growth/neurogenesis_engine.py:435`, and its cfg at :1694).
- The fit has a second stop, the earned-capacity stop (held-out patience 48, `l_max=None`), which is the
  one documented as measured (the table in `fit`'s comments).

## 2. The fault, stated exactly

With one-hot rows the empty predictor's RMS over all N x m elements is sqrt(1/m) whatever the data
(each row holds exactly one 1). So:
- STRONG form: from m = 13 up, sqrt(1/m) < 0.28 and the stop fires before ONE unit is grown (red:
  `test_thirteen_separable_classes_grow_at_least_one_unit`, strict expected-fail; m = 12 still grows).
- WEAK form (reviewer A): below 13 the stop still measures absolute RMS, so the fraction of target
  energy it demands falls as m grows: it stops when ||E|| / ||Y|| < 0.28 x sqrt(m), i.e. 0.63 at m = 5,
  0.74 at m = 7, 0.89 at m = 10. On T13's 7-class smoke it ended every arm at 3 to 4 units at held-out
  accuracy 0.50 to 0.73.
- `m` counts ids, not categories: it is the highest prototype id + 1, and the ids are open-ended
  GrowingLearner prototype ids, so an unused high id raises m with no new data.
- Live state, as far as known (lake copy taken 2026-12-05 of a file last written 2026-10-15): m = 5 in
  all 86,095 growth frames; the network sat at 12-15 units for most of a million ticks, last accuracy
  0.667. That fits the weak form; it does not show it (no held-out read at the stop exists).

## 3. Options

(a) RELATIVE STOP (scale by the empty predictor). Stop when ||E||_F / ||Y_fit||_F < rho, i.e. the
    fraction of target energy left. With rho = 0.28 x sqrt(5) = 0.626 the decision is IDENTICAL to
    today's at m = 5 (the threshold equals 0.28 there, so the same E gives the same stop), and it no
    longer depends on m. Cost: one norm per fit. Does not need one-hot targets.
(b) ACCURACY STOP. Stop when train accuracy reaches a bar. Changes the stop's meaning; a bar needs its
    own choice and its own data; train accuracy rises fast on separable data and says little about
    held-out.
(c) NO TRAIN-RMSE STOP when capacity is derived (`l_max=None`): leave the earned-capacity stop alone in
    charge (it is the measured one). Grows much more (T13's smoke: 144 to 402 units at accuracy 1.0 on
    one 7-class seed, against 3 to 4 with the stop) and changes live growth at m = 5 today.
(d) Keep the absolute stop and only refuse to fire before the first unit. Fixes the strong form only;
    the weak form stays.

## 4. Recommendation (the author's; for A and B to challenge)

(a) with rho = 0.28 x sqrt(5), as the minimum fix: it removes the dependence on m (strong and weak form
alike as m grows) and changes NO live decision while m = 5, so today's fingerprints and live behaviour
stay as they are. It does NOT settle whether the stop at m = 5 itself ends growth too early: that is a
separate, measured question (section 6), and its answer may later move rho or bring in (c) by its own
dated amendment. (b) and (d) are not recommended: (b) needs a new value with no data behind it, (d)
leaves the weak form.

## 5. Reds owed (each constructed to fail first)

1. The existing strict expected-fail (13 separable classes grow at least one unit) turns green; its mark
   is removed in the fixing commit.
2. Identity at m = 5: on a fixed 5-class fixture and seed, units, W, b, beta and `stop` reason are
   byte-identical before and after the fix (and the machine-pinned growth fingerprints are re-checked on
   Luan's machine, not re-pinned).
3. m-invariance: the same data with its labels mapped to ids {0..4} and to {0, 3, 7, 11, 19} (empty ids
   in between) stops at the same unit count (today it does not: the empty ids lower the threshold).
4. `_novelty_control` gets the same rule or is named as left on the old rule with a reason.

## 6. Real-stream check (reviewer A's; owed whatever the fix)

On a COPY of the journaled percept stream, on Luan's machine, read-only: refit at the engine's stop and
with the stop off (earned capacity only), and record held-out accuracy and units for each, per refit, by
m. Live m is 5, so the "by m" half needs category subsets (merge or drop ids on the copy) chosen before
the run. Question it answers: does the stop at m = 5 end growth at an accuracy the earned-capacity stop
would beat by more than a stated margin? That margin is fixed in the check's own pre-data line, not here.

## 7. Scale reading (many categories)

The brain is meant to reach millions of neurons and, with them, many categories. At m = 1,000 the
absolute stop's threshold is 8.9x the empty predictor's RMS (sqrt(1/1000) = 0.032 against 0.28), so it
fires at once; under (a) the threshold stays a fixed fraction of the target energy at any m. The
relative norm costs O(N x m) once per fit, the same order as the residual the fit already holds. Note
for later, not designed here: with open-ended prototype ids, m should count the ids present in the fit
window, not the highest id + 1 (empty columns cost memory and the readout solve at large m).

## 8. Not in scope

No change to `neurogenesis_engine`'s eps value, the earned-capacity stop, or any live path in this note.
