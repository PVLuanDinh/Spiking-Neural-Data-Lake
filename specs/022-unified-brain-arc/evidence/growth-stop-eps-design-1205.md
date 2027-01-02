# Percept grower's train-RMSE stop: DESIGN NOTE, PRE-DATA r3, 2026-12-05 (~21:00Z commit clock)

r3: (a3) CHOSEN by A and B on r2 (db85dbef); their conditions are section 10, which wins over 1-9.

r1 at 66c20e16: option (a) confirmed by A and B with conditions; r2 folds them in section 9. Where
section 9 and sections 1-8 differ, section 9 wins.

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

## 9. r2 folds (reviewers A and B on r1; design text only)

9.1 (A) Why rho = 0.28 x sqrt(5) = 0.626: byte identity of the stop decision at live m = 5 is the ONLY
    reason. No other property of the stop picked it.
9.2 (A) m stays highest id + 1 for now. Counting only the ids present would break that identity and move
    live behaviour; it is a SEPARATE later item with its own red (section 7's note is that item).
9.3 (A) The real-stream check (section 6) reports HELD-OUT ACCURACY AT THE STOP, beside the unit count
    it stopped at (the item owed since T13's smoke), for the engine's stop and for stop-off.
9.4 (B) Can the network fit a constant before or at its first unit? Read from code:
    - Before the first unit: NO. `E = Y[tr_idx].clone()` (`ng_snn.py` ~588) and the readout is `S @ beta`
      (`_solve_beta`, ~420) with no bias column, so the empty network predicts zero and its ratio
      ||E|| / ||Y|| is exactly 1. Under (a) the stop cannot fire before the first unit on ANY stream,
      balanced or not.
    - AT the first unit: YES. `candidate_lifecycle.draw_and_score` (lines ~59-64) refuses a zero-variance
      (constant) candidate only once a unit exists, and `select_block` (~92) keeps at most one, and only
      as the first unit (L3). A constant first unit gives the readout a bias, i.e. the class-frequency
      predictor. Its empty-relative ratio at two classes is 0.707 (50/50), 0.648 (70/30), 0.424 (90/10),
      0.308 (95/5). So under (a) with rho 0.626, an unbalanced stream (from about 70/30 at m = 2) can stop
      growth after ONE constant unit. Today's absolute rule does the same from about 95/5 at m = 2 (the
      frequency predictor's RMS there is 0.218 < 0.28): the fault exists today, and plain (a) widens it
      for small m.
9.5 Options for B's red, with the cost of each:
    (a1) plain (a), rho 0.626: identical at m = 5 by construction, FAILS the unbalanced red at one unit.
    (a2) relative to the best constant predictor: stop when ||E|| / ||Y - colmean(Y)|| < rho_c. A
         frequency predictor scores exactly 1, so it can never fire on a constant. It is NOT
         decision-identical at m = 5 (the denominator depends on the class frequencies of each fit), so
         live behaviour may move.
    (a3) both conditions: stop only when (a1) holds AND ||E|| / ||Y - colmean(Y)|| < rho_c, with
         rho_c = 0.626 x sqrt(5 / 4) = 0.700 (the value the centred ratio takes when the (a1) ratio is
         0.626 on a perfectly balanced 5-class fit, since ||Y - colmean||^2 = N (1 - 1/m) there). The
         second condition can only BLOCK a stop that (a1), and today's rule at m = 5, would allow, and it
         binds only as the fit's class frequencies move away from balance. Identity at m = 5 therefore
         holds exactly on balanced fits and is NOT guaranteed on the live stream; whether the live
         fingerprints move is read on Luan's machine (red 2), and a move is a live change (his yes anyway).
    Author's recommendation: (a3). It keeps (a)'s identity where the stream is balanced and passes B's red.
    If A and B prefer exact identity over the red, (a1) with the red written as a KNOWN expected-fail.
9.6 Reds added: (5) a heavily unbalanced fixture (two classes, 95/5, and five classes, 80/5/5/5/5) shows
    NO stop before the first unit (holds today and under every option, per 9.4) AND no stop at a network
    whose only unit is constant (fails today at 95/5 and under (a1); passes under (a2) and (a3)). (6) For
    (a3): on a balanced 5-class fixture the stop decisions of (a1) and (a3) are identical at every block.

## 10. r3: (a3) chosen (A and B on r2), and its conditions

Losing positions: (a1) alone (fails the red: stops after one constant unit from about 70/30 at m = 2);
(a2) alone (gives up identity at m = 5).
10.1 The constant is derived, not free. On an exactly balanced m-class one-hot fit,
     ||Y - colmean(Y)||^2 = N (1 - 1/m), so the centred row norm is sqrt(4/5) at m = 5 and the centred
     ratio equals the empty-relative ratio times sqrt(5/4). The centred threshold matching (a1) there is
     0.626 x sqrt(5/4) = 0.28 x sqrt(5) x sqrt(5/4) = 0.28 x 2.5 = 0.700 exactly, written in code as
     eps_tol x 2.5. EXACT identity with today's rule holds only on exactly balanced counts, so the
     identity red uses exactly balanced counts. (B's check: at balanced m = 2 the centred term is the
     stricter one, (a1)'s ratio bar there being 0.885; at large m (a1) binds.)
10.2 (a3) can only BLOCK stops, and a blocked stop grows more units, which cannot be undone. So the read
     on a copy on Luan's machine lists EVERY block where (a3) blocks a stop today's rule takes, and how
     many units each would have added. Zero listed = no live move. Any listed = a live behaviour
     change, and that count goes into Luan's adoption ask.
10.3 Known residue, a PRESENT fault: today's live rule already stops after one constant unit at about
     95/5 (two classes; the frequency predictor's RMS is 0.218 < 0.28). Until (a3) is adopted live, the
     record carries this as a present fault, not a hypothetical one.
10.4 Reds as listed in 9.6: 95/5 two classes and 80/5/5/5/5 five classes (no stop before the first
     unit; no stop at a net whose only unit is constant); (a1) = (a3) on the exactly balanced five-class
     fixture at every block; plus the 13-class red of section 5.
10.5 Build allowed: (a3) as an OPT-IN path with these reds; the default stays today's rule, nothing live
     changes. `_novelty_control` (a label-blind CONTROL inside `ng_snn.py`, not the grower) stays on the
     old rule, named here: it is compared against the grower at the grower's own default.


## 11. As built (opt-in only; nothing live changes)

`NGSNN(stop_rule="absolute" | "a3")`, default "absolute"; `NGSNN._stop_reached(E, yc_norm)` holds both
rules; "absolute" is today's comparison unchanged. "a3": RMSE < eps_tol x sqrt(5 / m) (exactly eps_tol at
m = 5, since sqrt(1.0) = 1.0) AND ||E|| / ||Y_fit - colmean|| < eps_tol x 2.5 (one class: first
condition only). The centred norm is computed once per fit, only under "a3". No engine, Brain or grower
code passes "a3"; the engine's NGSNN calls are untouched. Not carried in saved state (a constructor
setting nobody live sets).
Reds (`tests/test_ngsnn_eps_stop_many_classes.py`, all pass in the cloud; the strict expected-fail of the
default rule at 13 classes stays, owner and expiry unchanged): (a3) grows on 13 separable classes; no stop
before the first unit under either rule at 95/5 and 80/5/5/5/5; on a net seeded with ONE constant unit,
today's rule grows nothing more (the present fault, pinned) and (a3) grows at least one unit; on exactly
balanced five classes (l_max 60, so the eps stop is what ends the fit) W, b and beta are equal under both
rules; an unknown rule is refused. Default path: `tests/test_candidate_lifecycle.py` output identical before
and after (its machine-pinned fingerprint values are computed identically; they fail in the cloud as
before). Owed on Luan's machine (his yes): the copy read of section 10.2 and the fingerprint check.

## 12. P3 line (A and B, on the build d2d3d204; the pending ask does not cover it, an ask has no expiry)

`stop_rule="a3"`, no live caller; trigger = Luan's adoption after the copy read; expires at Luan's answer
on adoption or 2026-12-31, whichever comes first. If adopted it gets its caller (or becomes the default)
under that ask. If not, it is removed, with history kept, never silently kept. The same line sits beside
the option in `growth/ng_snn.py`.


## 13. Copy check status (2026-12-05 ~21:55Z, after Luan's yes at 21:44Z)

NOT EXERCISED on Luan's lake (not "zero blocks"): (1) the GAP4 step 11 count tool, run read-only on the copy of
Luan's lake on his machine earlier on 2026-12-05 (3,456,242,033 bytes, sha256 prefix 695d01cfd0f3ae2c), found ZERO
journaled percept events; the lake was last written 2026-10-15, before percept transitions were journaled.
(2) The 86,095 `_T_GROWTH` frames hold W, b, beta, m_out, n_units and the trajectory tail, no training pairs;
both stop rules need the residual on the fit's own rows. The section 10.2 read therefore runs at the first point
the live home holds journaled percept events (after the first live restart on a build that journals percepts,
Luan's own ask). Its replay driver (journaled transitions through a fresh engine, fit "absolute" vs "a3" at each
refit, every block listed with the units it adds) is built after port step 2d and read by A+B before that ask.

P3 LINE (A+B merged text, 2026-12-05 21:53Z; replaces section 12's trigger and expiry):
"a3: trigger = a home holding journaled percept events. Expires 2026-12-31 or at Luan's answer, whichever comes
first. If the trigger is still blocked then by a named dependency (no home holding journaled percept events, or
the replay driver after port step 2d), both reviewers may re-date it ONCE, with the reason recorded. A second lapse
means removal with history kept. Declined means removed with history kept."
The 95/5 constant-unit fault (10.3) stays recorded as present and unmeasured on the live stream; the count of
blocked stops and units added must exist before any live ask.

## 14. a3 AMENDED to a3' (2026-12-05 23:02Z, A and B, one round; finding from the copy-read driver build)

Finding (accepted by both, each naming it their own error): "a3 can only block a stop" was false for m < 5. Its
first condition, RMSE < eps x sqrt(5/m), is LOOSER than "absolute" below five classes; on a balanced 2-class target
an RMSE of 0.32 stopped a3 (centred ratio 0.64 < 0.7) and not "absolute".
DECIDED: a3' (the option value stays stop_rule="a3"; every description now reads a3').
  B's closed form:  RMSE < eps_tol x min(1, sqrt(5/m))  AND  ||E|| / ||Y - colmean(Y)|| < eps_tol x 2.5 (= 0.700
                    at eps_tol 0.28)
  A's reading, the same rule: today's absolute rule AND the share-of-energy bar (a1) AND the centred ratio < 0.700.
Properties: never stops earlier than "absolute" at any m; identical to "absolute" at m = 5 on balanced fits; at
m >= 13 the share bar implies the absolute one, so a3' = a1 AND centred. Losing: list a3-fewer as EARLIER at m < 5.
The 0.700 constant and the balanced five-class identity red stand. The copy-read driver keeps "a3' with fewer units
than absolute = bug, fails the read" at every m. Any adoption ask to Luan describes a3', not a3.
Reds: test_a3_prime_does_not_stop_the_balanced_two_class_case_the_old_a3_stopped (neither rule stops);
test_a3_prime_never_stops_where_absolute_does_not_for_m_2_to_20 (planted residuals across both bars plus the
class-frequency residual; both directions exercised). The section 13 P3 line covers a3' unchanged (same trigger,
expiry and one re-date).
From 9b71230a on, 'a3' names the amended rule; the un-amended form was never run on any home or recorded in any
result (checked 23:10Z: no result row in the tree names the stop rule).
Signed by A and B at 9b71230a (23:07Z); only an a3'-fewer row fails the copy read, a BLOCK is listed and counted.

## 15. a3' made the standard stop (version 1; prepared 2027-01-01, lands only after the copy read, A and B's recommendation and Luan's yes)

- **Why now.** The strong form of section 2 is no longer a forecast. On a copy of the living brain, with growth opened, 721 fits at 15 category columns
  bore no neuron (step C, 2026-12-30; RESULT-STEP-C-1230.md of the thread "Try the new engine on a brain copy"). The empty reader's error there is
  sqrt(1/15) = 0.258, under the 0.28 stop, so the first check always ends the fit.
- **What changes.** `growth/ng_snn.py` `STOP_RULE = "a3"`; `NGSNN(stop_rule=None)` takes it. Every percept fit from the next one on uses a3',
  also in brains with fewer than 13 columns: on fits that are not balanced it blocks stops the old rule took, so they can grow more units.
  Over a whole run it can also end with fewer: synthetic stream 9000 has 8 units at 200 ticks (was 11), 9002 has 11 at 600 (was 14)
  (reviewer D, 2027-01-01). Within one fit it never stops earlier; the runs part because later fits start from other units.
  Nothing already grown is changed, nothing new is saved, and growth on the living brain stays closed until its own go.
- **What stays.** `stop_rule="absolute"`, only for the tests that compare with numbers saved under it
  (fixture `absolute_growth_stop`). The copy read's tool is deleted: its retire condition is that the stop is decided. `_novelty_control` keeps the old stop, as section 10.5 says.
- **Tests.** The strict expected-fail of 13 classes passes as written; its mark and its date (2027-02-15) are gone. New: an engine fed three
  categories numbered 12 to 14 grows units that answer the next category right on at least 20 of 30 unseen rows (floor 10); under the old rule
  it grows none.
- **Not shown by these tests:** that a3' helps on a real stream. That is the copy read's question.
- **Owed by 2027-05-31 (A and B, 2027-01-01):** at least one percept comparison with numbers recorded under a3' on the PC, so that the rule in use is
  guarded too. On that day `"absolute"` gets a user by name or goes. Owner: the G3 growth thread. It doesn't hold this version up.
- `tests/decision_trace.py` is deleted. It was the cross-platform trace of 2026-12-06, no test or tool runs it, it no longer runs (its
  wrapper doesn't take the later `legacy` argument of `draw_and_score`), and it wraps the stop as it was. Its results stay in topk-tie-order-DESIGN-1206.md and g3-t0-baseline.md.
- **The persistence-oracle test** (`test_real_percept_stream.py`) was a strict expected-fail that needed 5 of 8 seeds off its floor. Under a3' 3 are
  (cloud, seeds 0-7: mean distance to the floor -0.009, was -0.034; units 58 in all, was 29; seed 2 alone
  25 on one cloud machine and 4 on another, 3 under the old rule on both). It is a plain test now with
  the same -0.1 guard and a check that each reader works (A and B, 2027-01-02). Its eight accuracies and unit counts from the PC's slow stage are kept.
- **The block that test file asks for after a percept-path change: MET, 2027-01-02.** 96 fresh seeds (54248-54343, spent), a3' minus the old rule, terms signed
  by A and B first. Oracle cells: mean +0.0225, one-sided 95% lower bound +0.0134 (needed above -0.03), 37 better, 11 worse, 48 the same, no dead
  reader; units at the end 8.5 on average (was 5.5), median 4 (was 3), largest 71 (was 64). Real input, printed only: mean +0.0140, lower bound -0.0051,
  9 seeds lose 0.1 or more; units 3.8 (was 3.0), largest 21 (was 6). One cloud machine. Terms, program and rows:
  /mnt/project-files/g3/dated-items-0101/ORACLE-BLOCK-RESULT-0102.md.
- The two tests of the rule itself (a3' never stops where the old rule doesn't; the balanced two-class case) moved here from the copy read's tests, unchanged.
- If the read fails, Luan says no, or no answer has come by 2027-02-05: version 2 lands instead (a3' removed, history kept here).
