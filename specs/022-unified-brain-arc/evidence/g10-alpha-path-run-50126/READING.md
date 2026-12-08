# G10 alpha UNIT-TO-ANSWER PATH learnability run: RESULT (2026-12-07, G3, cloud)

Intents: g10-alpha-path-learnability-INTENTS-1207.md r1 (d548cf2a), seed claim sec 12 (a434baf7). Driver:
tests/alpha_path_learnability.py at 8f0f1a4e (new file, written after the claim, before the run). Seeds 50126-50133,
read ONCE, now SPENT. 48 runs (8 seeds x 2 starts x 3 arms), 4-process pool. Files: result.json, log.txt.
Labels: "parts presented in this process", "Q reader feed path not planted". Not a composition claim.

## Instrument

- A's fixture red (preflight, seed 50126 home, S-high, no teaching): with the unit firing on GG, a planted out of 2.0
  flips Q's read to GOAL and to GREET (baseline CONSCIOUS). PASS.
- B's in-run red: 23,424 grown terms checked against out x PSP(t_post_g - t_fire); 0 mismatches.
- Markers (credit, trace, m_out, out_rule, out_w_max = canonical) on every bind; other keyed rows never moved;
  polytope and spikes agree on every judged run. No INSTRUMENT FAULT.

## Verdict (judged start S-high; tiered labels, weakest over 8 seeds)

| arm | label | roles at end (8 seeds) |
|---|---|---|
| plain + band (PRIMARY) | UNIT LEARNABLE, PATH NOT SHOWN | GREET x8 |
| 1a (beside) | NOT SHOWN | GOAL x5, GREET x2, none x1 (50132) |
| 1b (beside) | NOT SHOWN | GREET x3, GOAL x2, none x3 (50127, 50129, 50130) |

- S-low: DEADLOCK on all 24 runs (out never positive), as required.
- No S-high run is DEADLOCK: out turns positive in epoch 1 on all 24.
- Every run with a role passes its role's polytope at exact (2, 2) with the unit's own spikes right: NOT-AND end
  point (0.535, 0.535, 0.80, 0.80), margin 0.0553; AND end point (0.588, 0.588, 0.482 or 0.429), margin 0.0382.
- Q's end-to-end read is wrong on GG in every S-high run (no "answer right x4"). Same end point on every seed per
  (arm, role); seeds vary teaching order only. Not a reliability estimate.

## Against the predictions (sec 5, written before data)

- G3 (plain -> GREET role, GG read wrong): held on 8/8.
- B (1a -> GOAL role): held on 5/8 (GREET on 50128, 50133; no role on 50132).
- A (1a -> out pressed to 0, B1 stays in "no credit", DEADLOCK): did not hold; no 1a run deadlocked (out positive in
  epoch 1 on all 8). On the GOAL-role runs, however, the out never steered the read (below).

## Out steers the read (reported)

- GREET role (plain, and 1a/1b where GREET): Q answered GREET on every firing trial (e.g. plain 108-129 of 128-129).
  At the end the reader's own margin for GREET on GR/RG/RR is already 0 (the reader alone answers GREET), so the out
  term (0.34 plain, 0.05-0.09 1a/1b) adds to a read that was already GREET. On GG the unit is silent (out term 0)
  and the reader answers GREET: the GG miss is the reader's, not the unit's.
- GOAL role (1a x5, 1b x2): Q answered GOAL on 0-7 of 54-70 firing trials. At the end on GG the out term for GOAL is
  0.026-0.119 against the reader's own margin of 4.96-5.84.

## Finding (report only; not a rule; for A+B)

Under the canonical band the out term can never exceed out_w_max x PSP(t_post_g - 3) = 4.0 x exp(-12/8) = 0.893.
The reader's own margin against GOAL on GG at the end of the GOAL-role runs is 4.96-5.84. So on this fixture an AND
unit (GOAL vote) cannot flip Q's GG read, even with its out at the band, while t_post_g = 15 and the reader keeps that
margin. The GREET role is reached instead (or alongside), and its end-to-end miss sits on GG, where only the reader
answers. Either way, "PATH SHOWN" needs a change before any re-run: for example the out term's timing/scale (t_post_g
or the band, a pre-data line), or the reader learning GG -> GOAL (the named owed feed-path step). The choice is A+B's.
Disclosure: the reader margin is read at the end only (its trajectory is not logged).

## Not claimed

No composition claim. No live use. Owed line (b) (composite teaching through the trial path) is separate.

## Signed (A+B, relay 2026-12-07 03:49Z): CONFIRMED. Added lines

- Verdict confirmed: plain + band UNIT LEARNABLE, PATH NOT SHOWN; 1a and 1b NOT SHOWN; S-low DEADLOCK 24/24.
- Predictions: A's (1a DEADLOCK) FAILED; B's (1a GOAL role) held 5/8; G3's (plain GREET role, GG read wrong) held
  8/8. Plain: same end point on every seed (seeds vary teaching order only; not a reliability estimate).
- A+B pick (2), the feed-path step, and reject (1): even at decay 1 the out term caps at the band (4.0 < the
  minimum margin 4.96), and raising the band trades a P4b choice.
- "P-OUT at the canonical band cannot steer Q's read on this family; a grown out vote matters only when the
  reader's own margins are small." P-OUT stays built and opt-in; it is not the path.
