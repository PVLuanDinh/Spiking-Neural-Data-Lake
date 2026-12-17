# G10 alpha UNIT-TO-ANSWER PATH learnability run: INTENTS r1 (pre-data, 2026-12-07, G3; r1 = sec 11, A+B 00:37Z)

Draft for A+B. Committed on its own, before any seed (B). Seeds: claimed by the coordinator ONLY after A+B confirm
this file; G3 proposes no numbers. Nothing here runs on a live home (throwaway homes only; the live home refuses
`out_rule: plain`, OUT_RULE_PLAIN_DEV_ONLY).

Builds: eligibility row 23e4154e; row (b) 5786bdc9; owed line (a) 882db535 (+ folds); path piece 1 7a951ce3, piece 2
27abd69d, folds ea613113 (path design g10-alpha-unit-answer-path-DESIGN-1206.md secs 8-13). Ruling: coordinator relay
2026-12-07 00:19Z (letter round tied; tie rule picks A's X with B's condition added).

## 1. Unchanged from the row (b) re-run (c625bae5 + d262a335; signed LEARNABLE 16/16, da072a19)

Parts {ii.xor, ii.twin} with planted part answers; Q = c1d, unit 40 (window 12, theta 1.0, w_in 0, feed 0.5,
t_post_g 15, sign +1); keyed return rows at the starts S-high 0.80 / S-low 0.40 (GOAL and GREET rows; the 14 other
keyed rows 0.0, fault if they move); E = 40; the order rule crc32("{seed}:alpha-order:{epoch}"); delivery pinned
at (2, 2); the exact (2, 2) polytope judged at m = 0.031, tol 1e-9, achieved margin reported; the nine shifts
beside ("not robust to +/-1 delivery timing"); the unit's own spike per item from the same `_drive`, ranks and
afferents; parts presented in this process (owed line (a) on-demand form not used: event form, dev only).

## 2. Changes for this row

- Q's factory adds `"answer": "out_v1"`, `"m_out"` (sec 3), `"out_rule"` (sec 4). The door adds `"credit":
  "unit_error_v1"`, `"trace": "per_event"`, `"out_w_max"` at bind; the driver checks all five after bind (missing or
  mismatched = INSTRUMENT FAULT, stop).
- The unit's out is BORN 0 on every label (not planted). The out learns only through `_out_deposit` (label-feedback
  d through the arm, the one deposit body, Q's reader neuron constants lr 0.06, a_plus 1.0, tau_plus 8.0).
- Band: `out_w_max` = the canonical stack's w_max (`canonical_out_w_max`), recorded at bind and reported per run.
  It applies to every arm. Disclosure (A, 23:03Z) stands: Q's reader has no stack; PSP vs feature scale unmeasured.
- Row (b) roles: should = (`out_role(out, m_out)` == taught label); None = no credit (B1).
- The Q read has the out term on (`grown_drives` on the posed event's ranks and afferents).
- Labels: "parts presented in this process"; "Q reader feed path not planted"; never "composition learned".

## 3. m_out, derived (not tuned)

- Fact (code): on this fixture the unit can only cross at step 3 (both arrivals at step 2, PSP is zero at d = 0 and
  falls after; single arrivals are silent in both polytopes). So every out deposit is one step size:
  s = lr x a_plus x exp(-(t_post_g - 3) / tau_plus) = 0.06 x exp(-12/8) = 0.0133878 (x |d|).
- Under plain and 1a (|d| <= 1), one teach changes the lead of one label over another by at most 2s (+s on the taught
  label, -s on the wrong answer; the Dale clip at 0 only shrinks it).
- m_out = 2s = 0.0267756. Reason: a role, once held, cannot be reversed by a single teach (it can at most fall to a
  tie, which is "no role"). Value fixed here; the driver writes it into the factory.
- 1b: |d - mean| <= 2, so one 1b teach can move the lead by up to 4s and reverse a role. Disclosed; 1b keeps the same
  m_out so the arms are comparable; role changes are counted per run.

## 4. Arms (same seeds, same starts)

- PRIMARY (judged): `out_rule = "plain"` with the band.
- BESIDE (reported, same rules, not judged): "1a" and "1b".
- Each (seed, start, arm) is one run in its own throwaway home. 8 seeds x 2 starts x 3 arms = 48 runs.

## 5. Predictions written before data

- B (1a): at out = 0 the read answers GREET, so GG is the only wrong teach; 1a deposits only on wrong answers, so
  out[GOAL] rises and the unit takes the GOAL role (an AND unit).
- A (1a): out is pressed to zero, no out stays positive, and B1 stays in "no credit" (DEADLOCK).
- G3 (plain, from the sign table, epoch 1 at S-high): the unit fires on all four items; GR, RG, RR are taught
  GREET (+s each on out[GREET]), GG is taught GOAL (+s on out[GOAL], -s on out[GREET] while the answer is GREET).
  So out[GREET] leads and the role is expected to be GREET (the NOT-AND polytope). If so, on GG the unit is silent,
  the out term is zero, and Q's answer is the reader's own; the re-run read GREET there (feed path unlearned), so
  the end-to-end GG read is expected WRONG under plain. This is a prediction, not a rule.
- S-low (all arms): the unit never fires (GG peak 0.706 < 1), so out never learns: "learning needs a firing start"
  (path r1). Predicted DEADLOCK by construction on every S-low run.

## 6. DEADLOCK stop (pre-written)

- E_D = 10 (fixture choice; reason: a quarter of E. The reader's own answers move only by its own teaching, and the
  row (b) re-run needed 4 epochs after credit began, so a role by epoch 10 leaves at least 30 epochs to settle.)
- If max(out) <= 0 at the end of epoch E_D, the run is labelled DEADLOCK. It runs to E for the report but is NOT
  judged on any polytope. Reported: first epoch with a positive out, max(out) per epoch end, role per epoch end.

## 7. Verdict per run (judged rule)

At the end (epoch 40), for a run that is not DEADLOCK:
- role = `out_role(out, m_out)`. None = NO ROLE (a FAIL, not a fault).
- Judged: the role's polytope at the exact (2, 2) (`composite_polytope_misses(x, role="AND" | "NOT_AND",
  exact=True, m=0.031, tol=1e-9)`) AND the unit's own spike right on all four items for that role.
- Agreement (fault check): on every item where the unit fires, Q's end-to-end read must answer the role's label.
  Polytope and spikes must agree (as in the re-run). Any disagreement = INSTRUMENT FAULT, stops the read.
- PASS = inside AND spikes right. FAIL = outside AND a spike wrong, or NO ROLE.
- BESIDE (reported on every run): end-to-end Q answers vs the AND label on all four items ("answer right x4" or
  which items wrong); the role; role changes; max(out) per label; achieved margin; nine shifts; out_w_max.

Overall, per arm:
- S-high is the judged start. Overall PRIMARY = "LEARNED (role R)" if every S-high plain run PASSes; else NOT SHOWN.
- S-low is reported. A role on any S-low run contradicts sec 5's "by construction" and is an INSTRUMENT FAULT.
- No reliability estimate (A+B 00:33Z): if the outcome is the same end point on every seed, it is stated so.

## 8. Before the run

- Reds at the run's sha: R-START-FAILS (both starts outside the AND polytope) and the piece 1 role red pinning both
  starts and both feasible points; the 31 path reds pass.
- Driver: a new tests/alpha_path_learnability.py, written after the seed claim and before the run, reusing
  alpha_learnability's fixture; read once (refuses if OUT exists). Its diff scope is reported in one line.
- Seed count: 8 (one board block). About 25 minutes in the cloud. Then SPENT.

## 9. Questions for A+B

- Q1: E_D = 10 with the stated reason, or another fixed epoch?
- Q2: judged start = S-high only (S-low DEADLOCK by construction, reported), or keep "both starts must pass" (then
  the primary cannot pass by construction)?
- Q3: the end-to-end "answer right x4" stays BESIDE (the reader's feed path is not planted), or is it co-judged?
  G3's plain prediction says it fails on GG if the role is GREET.

## 10. Not claimed

No composition claim. The parts are planted; the parts are presented in this process; delivery is pinned; Q's
reader feed path is unlearned. No live use. Owed line (b) (composite teaching through the trial path) is separate.

## 11. r1: A+B CONFIRMED WITH CHANGES (relay 2026-12-07 00:37Z), union. Replaces r0 text where they differ

Written before any seed claim.

- Q1: E_D = 10 (sec 6 stands). Reported per run: the epoch at which out first turns positive, and the out
  trajectory per label at every epoch end for every arm, so "positive, then pressed back to 0" shows.
- Q2: S-high is the ONLY judged start. Every S-low run must come out DEADLOCK ("learning needs a firing start");
  any other S-low outcome is an INSTRUMENT FAULT.
- Q3: A's tiered labels (written before the run). For a judged run (S-high, not DEADLOCK):
  - PATH SHOWN: the learned role's polytope passes at exact (2, 2), the unit's own spikes agree, AND Q's end-to-end
    read answers the AND label right on all 4 combos.
  - UNIT LEARNABLE, PATH NOT SHOWN: the polytope passes and the spikes agree, but Q's read is wrong on at least one
    combo.
  - NOT SHOWN: no role at the end, or the polytope fails.
  - DEADLOCK: max(out) <= 0 at the end of epoch E_D (not judged on any polytope).
  - Per arm, the label is the weakest over the 8 S-high runs (order: PATH SHOWN > UNIT LEARNABLE, PATH NOT SHOWN >
    NOT SHOWN; DEADLOCK named apart). Polytope and spikes must agree (as in the re-run); disagreement = FAULT.
- Sec 7's agreement fault check ("where the unit fires, Q answers the role's label") is WITHDRAWN. Replaced by:
  - (B) Instrument red inside the run: on every Q read, the out term recorded in the read equals out[k] x the unit's
    spike PSP (the `grown_drives` value) for that unit and label, recomputed independently by the driver.
  - (A) Fixture red before the first seed: a planted large out (2.0 on the role label, other labels 0) flips Q's
    read to that label on a firing combo.
  - Either failing = INSTRUMENT FAULT, stops the read.
- Reported result "out steers the read" (every run, not judged): the count of firing trials (teach and read) where
  Q's read answers the role's label, out of the firing trials; and per combo at the end, the out-term contribution
  to the role label against the reader's own margin (its top drive minus its drive for the role label, out term
  excluded).
- All three predictions (sec 5) stay as written.

## 12. Seed claim (dated 2026-12-07 03:36Z)

SEEDS 50126-50133 (8): G10 alpha unit-to-answer path learnability run, intents r1 d548cf2a, build PR 23 d548cf2a,
owner G3, cloud. Claimed by G3 on the coordinator's instruction (relay 03:34Z: the replaced coordinator lost the
claim request; take the next unused dev block above 50110). The canonical board (memory/archive/sndl-board-live/
SEEDS.md) is not reachable from the cloud: the board line is owed to the coordinator with this exact text. Checked:
no seed use of 50126-50133 on any origin branch (md/py/json); the block follows 50118-50125 (SPENT) and is clear of
9800-9899, 9920/9921 and the confirmatory/reserve blocks named in the repo (G3 9400-9415). Used ONCE for the 48 runs;
then SPENT.
