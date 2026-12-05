# PILOT-EXPECTED: pre-registered expectation per case for the pilot.py REAL-BRAIN selfcheck run (builder-2)
Written 2026-11-07 16:13:01 -06:00 (read from the clock), BEFORE any real-brain data on this pilot. D-239: the run is read against this text; a change to an
expectation after the data is a new amendment with its own time, never an edit. Harness under test: `pilot.py` sha12 `f49a8c5d5f0a`; PREREG `f21474aa49f6`; run vehicle
`run_selfcheck.ps1` (WT `--selfcheck`, then CTL `--selfcheck-ctl`, one LIGHTRUN). Trees: WT = `b2-d10-1106` (2f5a9c22 + apical 5ef593a7, d2d2ae16), CTL = `b2-d10ctl-1106` (2f5a9c22).
Vocabulary: **PASS** = the selfcheck line prints `OK` with no Void; **VOID** = the planted run raises `Void` AND the message names the stated rule (the harness's `need()` requires the
rule tag in the message, so a WRONG rule firing prints `FAIL`); **FAIL** = a `FAIL` line.

## What this run is, and is not
It checks the HARNESS (items 17-19, A8.9, A8.3, P3-1 words) on the 2f5a9c22-era trees. It is NOT a pilot, produces no gap, no E1/E2/harm reading and no claim about D10. It does not stand
for the ARC8 base (RELAND-PREREQUISITES row 3 / A9 repeats it there).

## A. Synthetic cases (no brain; already run once on f49a8c5d5f0a, 22 OK lines / 13 RED fired / 0 FAIL; they run again inside `--selfcheck`)
Each expected exactly as listed, clause in brackets:
| Case | Expected | Clause |
|---|---|---|
| context owner = another problem / missing context | VOID `A8.9(i)` (2 reds) | A8.9 (i) |
| the cell's own context | PASS | A8.9 (i) |
| a 1e-17 return-weight change | VOID `A8.9(ii)` | A8.9 (ii) |
| unchanged return weights | PASS | A8.9 (ii) |
| actor out 0 vs context out 0.02 | VOID `A8.9(iii)` | A8.9 (iii) |
| equal outs | PASS | A8.9 (iii) |
| KP-out with (0 calls, out 0) / (3 calls, out 0) / (0 calls, out 0.5) | VOID `A8.4` (3 reds) | A8.4, A8.5 |
| KP-out with (1 call, out 0.02834) | PASS | A8.4 |
| born out 10000.0 / born out 1e-300 | VOID `A8.3` (2 reds) | A8.3, D-411 item 7 |
| born out exactly 0.0 | PASS | A8.3 |
| per-arm out digest perturbed by 1e-17 | VOID `A8.2` | A8.2 (item 19) |
| per-arm out = 0 | VOID `A8.5` | A8.5 (out = 0 is VOID, never REVERT) |
| a bare "SHIP" decision / a positive without the harness-taught words | VOID `P3-1` (2 reds) | reviewer-2 #9372 P3-1(a) |
| a positive gap reads the P3-1 restricted words; a non-positive gap reads REVERT; PILOT_NOTE carries the sentence | PASS (3 greens) | P3-1(a) |

## B. Real brain, WT tree (`pilot.py --selfcheck`)
| Case | Expected | Clause |
|---|---|---|
| WT KP-out through the A8.1 route on the pilot fixture (ii.xor, seed 9048): born_out_max == 0.0, deposit_calls >= 1, out_max > 0 | **PASS** | A8.1, A8.3, A8.4 (B5 "shown before data"), D-411 item 7 |
| out moved from 0.0 to > 0.0 by TEACHING (out_max > born_out_max) | **PASS** | D-411 item 7 |
| plant: a born-nonzero out (0.5 on every unit) | **VOID** `A8.3`, raised before the first teach episode | A8.3 |
| plant: the A8.1 call removed (`chat_teach=None`) | **VOID** `A8.4` (0 deposit calls, out_max 0) | A8.4, item 18 |
| plant: the chat context carries another problem id (`ii.twin`) before the learn_turn | **VOID** `A8.9(i)` | A8.9 (i) |
| plant: a return-weight change (+0.25 on weights[0]) inside the A8.1 learn_turn calls | **VOID** `A8.9(ii)` | A8.9 (ii) |
| plant: `_g9_sync_context` replaced by a no-op | **VOID** `A8.9(iii)` (NOT `A8.4`: (iii) is checked first) | A8.9 (iii) |
| every older real-brain check (C1, 437 fixture, A4.4 regimes, plant gain) | PASS as in the earlier WT log (`selfcheck_wt.log`: 58 OK, 20 RED fired, 0 FAIL) | A4.x / A7.x |
Counts expected for the WT log: **OK lines 87** (58 old + 22 synthetic + 7 new real-brain: 2 greens + 5 reds), **`RED fired` lines 38** (20 + 13 + 5), **FAIL lines 0**, last line
`{"selfcheck": "OK", "fails": []}`, rc 0. A count that differs while FAIL = 0 is read as "the harness changed in a way the older counts do not cover", reported, not as a pass or a fail by itself.

## C. Real brain, CTL tree (`pilot.py --selfcheck-ctl`)
| Case | Expected | Clause |
|---|---|---|
| CTL has no `_apical_gain`; the old per-arm read raises AttributeError; non-plant arms enter without touching it | PASS (as `selfcheck_ctl.log`: 4 OK, 1 RED fired) | item 3 |
| CTL KP-out through the A8.1 route on the pilot fixture, tree label CTL: born_out_max == 0.0, deposit_calls >= 1, out_max > 0 | **PASS** | A8.4 "on BOTH trees", A8.3 |
| plant on CTL: the A8.1 call removed | **VOID** `A8.4` | A8.4, item 18 |
Counts expected for the CTL log: **OK lines 6** (4 + 1 green + 1 red), **`RED fired` lines 2**, **FAIL lines 0**, last line `{"selfcheck_ctl": "OK", "fails": []}`, rc 0.

## D. How a deviation is read (fixed now)
1. **A plant that does NOT fire**, or fires with ANOTHER rule's tag: the instrument is not reaching the code it claims to test. Reported as an instrument defect; the plant or the
   check is fixed on a NEW pilot.py sha and the whole run repeats; the expectation above is not loosened.
2. **A non-Void exception** (AttributeError, ValueError from `learn_turn` on a label that is None, KeyError on `_g9_context`): a harness defect, not a VOID. It FAILs the run; fix on a new sha and repeat.
3. **CTL KP-out does not PASS** (A8.4 VOID on CTL): that is exactly the case A8.4 pre-registers: the PILOT would be VOID on that tree ("no fallback to (A)"); if it also fails on WT the
   disposition is (C), a design-stop (reviewer-4 #9297). It is reported as that, NOT patched away; no pilot.py change may make it pass without a new PREREG text.
4. **WT KP-out does not PASS**: same reading for WT. The earlier probe (out_probe_wt.json: one deposit call, out 0 -> 0.02834 on WT) is context only; NO magnitude is pre-registered here.
5. **Extra passes are not evidence of D10.** A green run here says the harness can see its known positive and refuse its plants; nothing else.
6. The run and its logs are posted with `status[LIGHTRUN]` start/end; the log sha12s and the counts above are quoted next to this file's sha12.

## E. Resources
One LIGHTRUN: WT then CTL sequentially, one process at a time, est 3,000 MB each (cap 4 GB), admit only if avail - est >= 6,144 MB, no HEAVY-RUN.lock / GATE-LIVE.txt, and only after the
integrator's D9 compose END line with no compose WAIT/START open (D-423).


## AMENDMENT 1 (appended 2026-11-07 16:20:21 -06:00, builder-2; BEFORE run 2 data; pure append: the 6,320 B above (sha12 f4b575daeea3, 0 CR) is an exact prefix)
Run 1 (pilot.py f49a8c5d5f0a; logs WT de4d70149c13, CTL 2b1071fd89fe) read as: CTL as expected; WT = harness defect per D.2 (plant (ii) installed a function as an instance attribute; the R2 snapshot refused it).
Run 2 is the whole run (WT then CTL) on pilot.py sha12 `9be6012b179d` (= 29f3c2f2ae0b + 'restored: original' identity lines, reviewer-4 #9770, + the E-ID counter, g5-reviewer #9782). Exact bytes of every sha that produces a posted log
are kept under `evidence/pilot.<sha12>.py` (f49a8c5d5f0a and 29f3c2f2ae0b reconstructed and hash-verified; diffs in `evidence/diff_*.txt`).

### A1.1 Instrument counts (named patterns, reviewer-2 #9769 LOW, g5 #9766)
`RED fired (anchored)` = lines matching `^OK   RED fired` (the pattern the expected counts above use). `reds-all` = `^OK .*RED (fired|shown)` (adds the older 'RED shown' lines; reported beside, never instead). A run is PASS only when ALL of:
rc 0; FAIL lines 0; the final summary JSON line present exactly once and `OK`; `Traceback` count in the .err = 0; `R2 closed` count in the .err = 0 (reviewer-4 #9770). A crash (Traceback) is reported as CRASH, not as FAIL.

### A1.2 New cases and the new expected counts for run 2
| Case | Expected | Clause |
|---|---|---|
| after the (ii) cell and after the (iii) cell: the very same original `learn_turn` / `_g9_sync_context` function objects are back (class-level plants undone) | **PASS** x2 | reviewer-4 #9770 |
| E-ID counter known positive, WT and CTL trees (the counter must read |A| > 0 on a planted 1-arrival queue, be a pass-through, read A = 0 on an empty queue, and restore `_drive`) | **PASS** x4 per tree | g5 #9782 |
| E-ID drive stats line for the KP-out cell, WT and CTL (records calls, with_aff, nonempty, max_abs_A, t1, t1_basal_cross) | printed (PASS = the counter saw >= 1 call); read per A1.3 | g5 #9782 |
Expected counts, run 2: **WT OK 94** (87 + 2 restored + 4 known-positive + 1 stats), RED fired (anchored) **38**, FAIL 0, Traceback 0, R2 closed 0, final JSON 1, rc 0. **CTL OK 11** (6 + 4 + 1), RED fired (anchored) **2**, FAIL 0, Traceback 0, R2 closed 0, final JSON 1, rc 0.
Determinism: on each tree the KP-out cell's `{born_out_max, deposit_calls, out_max, return_weight_max, out_digest}` must EQUAL run 1's (deposit_calls 8, out_max 0.029286306257381104, return_weight_max 0.05157086343482485, out_digest c2afe3ef82b7310e539f4a6d8e91fdbf7a43947dc290d6473b6a43bbc31fd98d). A difference = nondeterminism = instrument defect (D.1 path).

### A1.3 E-ID: the pre-registered expectation for the WT-vs-CTL KP-out identity (orchestrator #9771, reviewer-2 #9769 item 5, g5 #9782)
Observed in run 1 (unregistered then): WT and CTL KP-out report byte-identical out_max, return_weight_max and out_digest. A8.2 said out 'is not the same across trees'. PREDICTION (mine, from code, stated before the counts): the identity is BY CONSTRUCTION, through FIRST-STEP SATURATION, not by an
empty return queue: the return port's `pending` list is appended on every apply and never trimmed (grown_code.py:497), so the context queue is non-empty after the first teach episode and A > 0 once a return weight is > 0; but the fixture's grown units (`bind`: w_in 0.1 x 52, threshold 0.5) cross threshold on the BASAL drive at the first step, so the integer first-crossing latency
(the only quantity `chat_grown_deposit` and the port learning read) is 1 with or without A, under both the apical gain (WT) and the additive rule (CTL). Predicted counts on BOTH trees: `nonempty` > 0 and `max_abs_A` > 0, and `t1_basal_cross == t1` > 0.
Decision table, fixed now (read from the counters of the KP-out cell on each tree, never from the digests alone):
| Counters | Reading | Consequence |
|---|---|---|
| max_abs_A == 0 on both trees | identical by construction: NO treatment on the KP-out path | KP-out is a harness positive only |
| max_abs_A > 0 AND t1_basal_cross == t1 (> 0) on both, digests identical (my prediction) | identical by FIRST-STEP SATURATION: the apical/additive coupling cannot move the integer latency on this fixture | KP-out is a harness positive, NOT a treatment reader; train-time out and return learning are tree-independent on this fixture; result words may not cite the KP-out as evidence of D10's coupling (reviewer-2 #9769 item 5); D10's treatment acts at READ time; A8.2's 'not the same across trees' does not hold here and an A8.10 amendment text is written BEFORE any pilot data |
| max_abs_A > 0 AND some t == 1 call does NOT cross on basal alone, digests identical | UNEXPLAINED identity (g5 case 2): the KP is not reading the treatment by a route I cannot name | HALT: no pilot, no further run; post to reviewer-4 for the ARC8 A-section; do not append an explanation |
| digests differ across trees | A8.2 stands as written | no flag |
The counter is believed only if its known positive is green (A1.2); an all-zero reading with a red known positive is an instrument defect.

### A1.4 What this amendment does not do
It changes no bar, no arm, no endpoint of PREREG f21474aa49f6. It is about how the SELFCHECK run is read; the pilot itself is not started.


## AMENDMENT 2 (appended 2026-11-07 16:25:30 -06:00, builder-2; BEFORE run 2 data; pure append: the 11,582 B above (sha12 6e5d79b6a2c1, 0 CR) is an exact prefix)
Answers reviewer-4 #9809 (T1 HIGH, T2 MED, T3 HIGH) and reviewer-2 #9819 (the counter's consistency case). It changes how run 2 is read, adds three counter fields and one eval-read cell per tree, and RETRACTS one sentence of Amendment 1 (A2.0).

### A2.0 Retraction (mine, found while reading `grown_code.py:162-168` for T3)
A1.3's consequence row said "D10's treatment acts at READ time". That is WRONG as written: the read observable, `chat_grown_drives`, calls `segment_psp`, which takes each unit's INTEGER first-crossing `latency(...)` and returns `_psp(t_post_g - t, tau)`. So the read path is latency-based exactly like the deposit path: whatever saturates the deposit at t = 1 can saturate the read. The apical/additive coupling reaches the answer only by moving an integer latency. A1.3's row 2 consequence is replaced by A2.2 below.

### A2.1 Counters (pilot.py `count_drive`, all pass-through; known positives in the selfcheck on BOTH trees)
Adds to the A1.3 fields: `min_signed_A`, `max_signed_A` (the SIGN of A, T1), `t1_cross_actual` (t == 1 calls whose RETURNED value, under the tree's own rule, is >= threshold), `basal_mismatch` (the counter's own recomputed basal sum vs `_drive`'s afferents=None result, bit for bit; must be 0; reviewer-2 #9819). New known positives per tree: a unit whose basal drive crosses at t=1 and a planted strongly NEGATIVE return makes `t1_cross_actual` 0 while `t1_basal_cross` stays 1 (the T1 hole is visible to the counter); a positive A keeps the crossing; no-return t=1 calls score basal == actual with 0 mismatch (2 of 4 cross).
**Condition S** (first-step saturation under the tree's own rule): `t1 > 0` and `calls == t1 == t1_cross_actual`. **Condition S\*** (adds the basal side): S and `t1_basal_cross == t1`.

### A2.2 E-ID decision table, replacing A1.3's table (T1 + T2)
Read per tree from the KP-out cell's counters, never from the digests alone. Requires `basal_mismatch == 0` and a green known positive on both trees, else instrument defect (D.1).
| Counters (KP-out cell) | Digests | Reading | Consequence |
|---|---|---|---|
| max_abs_A == 0 on both trees | identical | identical by construction: no treatment on the path | KP-out is a harness positive only |
| max_abs_A > 0 on both, S\* holds on both | identical | identical by FIRST-STEP SATURATION (every latency evaluation ended at t = 1 under its own rule, and the basal drive alone also crosses at t = 1) (my prediction) | KP-out is a harness positive, NOT a treatment reader; result words may not cite it as D10-coupling evidence (reviewer-2 #9769 item 5); go to A2.3 |
| max_abs_A > 0 on a tree, but calls > t1, or t1_cross_actual < t1_basal_cross, or S fails | identical | UNEXPLAINED identity (g5 case 2) | HALT: no pilot, no further run, post to reviewer-4; no explanation appended |
| max_abs_A == 0 on ONE tree and > 0 on the other | identical | MIXED (T2a): both trees build the same return queue | HALT as above |
| max_abs_A == 0 on BOTH trees | DIFFER | the treatment cannot act, so a difference is an instrument or nondeterminism defect (T2b), NOT 'A8.2 stands' | D.1 path: fix on a new sha, repeat |
| max_abs_A > 0 on a tree | DIFFER | A8.2 stands as written | no flag |

### A2.3 T3, the consequence that decides the pilot (pre-registered before ANY pilot data)
If the KP-out fixture is first-step saturated, the PILOT's eval reads may be too, and then the primary gap would be 0 BY CONSTRUCTION: blocker #9265's shape one level up. So the selfcheck also runs ONE intact eval read cell per tree: `brain_answer(brain, actor, text, neutered=False)` for each of the 4 on-target texts (rolled back, trained state unchanged), through the same counters, logged as `T3 eval-read stats`.
PREDICTION (stated now, from the same fixture): S\* holds on the eval-read cell of BOTH trees.
Rule: if S\* holds on the WT eval-read cell, the intact answer equals the neutered answer by construction (the neutered read has A = 0 and the basal drive already crosses at t = 1), the pilot's primary gap is 0 by construction, and the disposition is **(C), a design-stop** (A8.4's own disposition): the pilot is NOT run, the result is posted, and no fixture change is tried inside this amendment (a different fixture needs its own PREREG A-section before any data). If S\* fails on WT (at least one latency evaluation ended at t > 1, or a crossing was lost under the tree's own rule), the pilot may proceed subject to its other gates, with the counters logged beside it. The CTL eval-read stats are reported beside, for context, and do not decide.
This does not use A4.6's 437-fixture observable, which shows SOME reads move; it says nothing about the pilot fixture.

### A2.4 New expected counts for run 2 (replaces A1.2's totals; everything else in A1.1-A1.2 stands)
New checks per tree: T1 known positive 1, positive-A case 1, consistency case 1 (+3 each tree) and one T3 stats line (+1 each tree).
**WT: OK 98** (94 + 3 + 1), RED fired (anchored) **38**, FAIL 0, Traceback 0, R2 closed 0, final JSON 1, rc 0. **CTL: OK 15** (11 + 3 + 1), RED fired (anchored) **2**, FAIL 0, Traceback 0, R2 closed 0, final JSON 1, rc 0.
KP-out determinism (A1.2) unchanged: equal to run 1's values on each tree.

### A2.5 Not done by this amendment
No bar, arm or endpoint of PREREG f21474aa49f6 changes. The pilot is not started; run 2 is a selfcheck that now also measures whether the pilot fixture can show a gap at all.


## AMENDMENT 3 (appended 2026-11-07 16:29:00 -06:00, builder-2; BEFORE run 2 data; pure append: the 17,168 B above (sha12 877f8e4e09f0, 0 CR) is an exact prefix)
Answers reviewer-4 #9829 (T4 MED + the ii.twin LOW) and reviewer-2 #9828 (the counter's second `original()` call). It moves the A2.3 decider from the train brain to the EVAL CHILD.

### A3.1 The decider is the eval-child cell, on BOTH pilot problems (T4)
A2.3 measured the intact reads on the TRAIN brain right after `teach_cell`. The pilot reads its gap in a different place: `child_eval` -> `_eval`, a FRESH `make_brain(seed)`, the trained actor transplanted with `PosedActor.restore`, every item read through `make_reader`; its return context (the pending queue, hence A) is the TRANSPLANTED one. S\* has an A-dependent half (`t1_cross_actual`), so saturation on the train brain does not establish it in the eval child. Therefore, from now on:
- DECIDER cells (pilot.py `kp_and_eval_child_stats` -> `eval_child_stats`): for each of `ii.xor` and `ii.twin`, on each tree: train the pilot fixture (seed 9048) through the A8.1 route (KP-out + A8.9 rules hold or Void), transport the state exactly as `child_train` does (pickle round trip), then in a FRESH `make_brain(9048)` in its own throwaway home restore the actor and read EVERY on-target item (`on_items(problem(pid), 9048)`) through `make_reader` (brain answer and the actor's own read), intact arm, with the `count_drive` counters spanning exactly those reads. Printed as `T4 EVAL-CHILD stats (<tree>, <pid>; S*=<bool>; ...)`.
- The A2.3 train-brain `T3 eval-read stats` lines stay in the log as CONTEXT ONLY; they decide nothing.
- RULE (replaces A2.3's trigger, same disposition): if S\* holds on the WT EVAL-CHILD cell of EITHER `ii.xor` OR `ii.twin`, the pilot's primary gap on that problem is 0 by construction (the intact answer equals the neutered one: neutered A = 0 and the basal drive already crosses at t = 1), the disposition is **(C), a design-stop** (A8.4), the pilot is NOT run, the result is posted, and no fixture change is tried inside this amendment (a different fixture needs its own PREREG A-section before any data). If S\* fails on BOTH WT eval-child cells, the pilot may proceed subject to its other gates, counters logged beside. The CTL eval-child cells are reported beside for context and do not decide.
- PREDICTION (stated now): S\* holds on the WT eval-child cell of both problems (same unit fixture `bind`: w_in 0.1 x 52, threshold 0.5; the on-target texts are the 4 `im.TEXTS`).

### A3.2 Counter purity (reviewer-2 LOW)
At t == 1 `count_drive` calls the real `_drive` a second time, with afferents=None, for the basal consistency check. `_drive` (grown_code.py:102-113 on WT, :78 on CTL) is a pure function of its arguments (a sum of `_psp` terms and a gain; no state, cache or rng), so the extra call cannot perturb the run. Guard unchanged: the KP-out determinism check of A1.2 (values equal run 1's).

### A3.3 New expected counts for run 2 (replaces A2.4's totals)
Per tree the decider adds, for each of the two problems, one KP-out line and one `T4 EVAL-CHILD stats` line (+4 per tree).
**WT: OK 102** (98 + 4), RED fired (anchored) **38**, FAIL 0, Traceback 0, R2 closed 0, final JSON 1, rc 0. **CTL: OK 19** (15 + 4), RED fired (anchored) **2**, FAIL 0, Traceback 0, R2 closed 0, final JSON 1, rc 0. KP-out determinism for `ii.xor` (A1.2): the decider-cell KP-out line must EQUAL the first KP-out line of the same tree (same fixture, same seed, two private brains). `ii.twin` KP-out is expected to PASS (calls >= 1, out_max > 0, born_out_max 0.0); a Void there is the A8.4 reading for that problem, reported as such.


## AMENDMENT 4 (appended 2026-11-07 16:31:34 -06:00, builder-2; BEFORE run 2 data; pure append: the 20,846 B above (sha12 64071a8fae7f, 0 CR) is an exact prefix)
Answers reviewer-4 T5 (#9833): A3.3 promised that a Void in an `ii.twin` decider cell is "reported as the A8.4 reading for that problem", but the code let it abort the run. Fixed in pilot.py (`_decider_cells`, called LAST on each tree):
- A Void in a decider cell prints ONE OK line `A8.4 VOID on <tree>/<pid> (decider cell, reported per A3.3; this problem's decider is VOID): <reason>` and the run continues. That problem's decider is VOID for the pilot (read as A8.4: a KP-out failure on a tree VOIDs the pilot, no fallback to (A); if it fails on both trees, disposition (C)).
- Any OTHER exception in a decider cell prints a FAIL line `CRASH in decider cell <tree>/<pid>: <type>: <msg>` (D.2: a harness defect) and the run continues, so no plant after it is hidden.
- The decider cells now run AFTER every plant and identity line on each tree, so nothing in them can hide a plant (run 1's failure shape).
Counts: unchanged when no decider cell voids (WT OK 102, CTL OK 19). Each VOIDED decider cell prints 1 OK line instead of 2, so the expected OK total drops by 1 per voided cell; a CRASH adds a FAIL line (run FAILS). Everything else in A1-A3 stands.


## AMENDMENT 5 (appended 2026-11-07 17:13:56 -06:00, builder-2, transcribing reviewer-4 #9871 and adding reviewer-2 #9875 ADD 1 and ADD 2; BEFORE the one run; pure append: the 22,167 B above (sha12 01ba2d03a865, 0 CR) is an exact prefix)
ARC8 work (D-436); D10 stays OUT of ARC7. This is PREREG text for the NEXT PROBE after run 2 (#9858) halted on A2.2 row 3. Nothing in A5 is run until the ARC8 window; the ONE run (WT then CTL) is read against this text only. The pilot.py that implements A5 is a separate sha, archived under evidence/ with its diff posted, ruff check + ruff format --check first (#9602).

### A5.0 Inputs from run 2 (#9858)
A <= 0.040 against theta 0.5 (A/theta <= 0.08); 0 of 40 first-step basal crossings; 9 `_drive` calls per latency evaluation; WT == CTL byte-identical in every counter and digest; ii.twin return_weight_max ~2.3e-15.

### A5.1 Working hypothesis (reviewer-4's, stated so it can be falsified): LATENCY QUANTIZATION
Every downstream quantity (deposit, port learning, out, the read via `segment_psp`) sees only the INTEGER first-crossing step. A changes the drive by at most ~8% (WT gain 1 + tanh(A/theta) <= 1.08; CTL adds <= +0.04). If at every evaluation the drive crosses theta with a margin larger than that change, neither rule moves any integer latency, so WT == CTL by construction at the learned magnitude.

### A5.2 P1 SHADOW (explains the identity; no plant)
In the KP-out cells and the A3.1 eval-child cells, for EVERY latency evaluation, compute on the SAME (unit, ranks, tau, afferents) three integer latencies with the counter's own copies of the three rules: `L_basal` (afferents None), `L_apical` (D = B * (1 + tanh(A / theta)), WT grown_code.py:109-113), `L_additive` (D = B + A, CTL grown_code.py:78). Record `n_eval`, `n_diff_rules` (L_apical != L_additive), `n_moved_apical` (vs L_basal), `n_moved_additive`, and per evaluation the margin m = min over t < L_basal of (theta - B(t)) / theta, plus A at that step. Known positive: on each tree the shadow of THAT tree's rule must equal the tree's actual latency on every evaluation (mismatch count 0), else instrument defect. PREDICTION (reviewer-4's): `n_diff_rules == 0` and `n_moved == 0` on every cell, with min m > max |A| / theta.

### A5.3 P2 FORCED DIFFERENCE (the positive control the halt needs)
A test-only plant that scales the actor's return-port weights by a FIXED factor K = 12.5 (= theta / 0.040, so the forced A/theta ~ 1 at run 2's maximum), applied on BOTH trees at the same point (right after teach, before the KP-out log and before transport to the eval child). Quantities: (a) KP-out `out_digest` and `out_max`, (b) a NEW `latency_digest` = sha256 of the integer latency vector over all evaluations, (c) P1's `n_diff_rules`. EXPECTED SPLIT: WT != CTL on `latency_digest`, with `n_diff_rules > 0`, AND WT's eval-child intact answers differ from the neutered answers on at least one on-target item. Second, a tree-local positive: a plant of K = -12.5 on WT (negative A, gain -> ~0) must LOSE crossings (`n_moved_apical > 0`, `latency_digest` differs from the unplanted WT cell).

### A5.4 OUTCOMES, fixed now (reviewer-4 rows 1-4, plus reviewer-2's row 5)
1. P2 moves (WT != CTL, intact != neutered) AND P1 `n_diff_rules == 0` at the learned magnitude: the treatment reaches the measured quantity only when forced; at its own learned scale it cannot move an integer latency. That is a P3 SHAPE (treatment does not reach the measured quantity) on THIS fixture. The pilot on this fixture is (C), design-stopped; what comes next (another fixture, or a learning scale that moves latencies) is a NEW PREREG A-section ruled by reviewer-2 + the orchestrator, never a re-read of this run.
2. P2 does NOT move (WT == CTL and intact == neutered even at K = 12.5 and K = -12.5): the CELL IS BLIND, an instrument defect. HALT and fix the harness; nothing about D10 is read.
3. P1 `n_diff_rules > 0` at the learned magnitude but digests identical: the out/latency digests are blind to latency changes, an instrument defect, HALT.
4. P1 known positive fails (shadow != actual): instrument, HALT.
5. (reviewer-2 ADD 1, exhaustiveness) ANY combination not named above, for example P2 moves `latency_digest` WT != CTL but intact == neutered on every eval-child item (the read path blind to a latency change), or P2 moves on one tree and not the other with `n_diff_rules > 0`, is UNCLASSIFIED: HALT, post to reviewer-4, NO reading appended. Nothing is classified after seeing the log.

### A5.5 ii.twin floor
`return_weight_max` 2.3e-15 on ii.twin passes A7.2's "> 0" learning assert VACUOUSLY. Pre-registered now: a cell whose `return_weight_max < 1e-9` is "not learning"; its decider is VOID for the pilot (not REVERT), and its A (~1e-15) is reported, not read. The same floor lands in A7.2 of D10's PREREG f21474aa49f6 as its OWN dated A-section BEFORE any later pilot data (A7.2 is not in this file; reviewer-2 ADD 2(b)); this append does not amend it.

### A5.6 Scope of the plants (reviewer-2 ADD 2(a))
The K = +12.5 and K = -12.5 plant cells are DIAGNOSTIC: no number from a planted cell enters any pilot reading or the A3.1 decider. Disclosed: K was derived from run 2's max A (0.040), so it is a CONTROL magnitude chosen to make the forced A/theta about 1, not an analysis threshold and not a tuned value.

### A5.7 Execution
ONE run (WT then CTL, one LIGHTRUN), outside any compose WAIT/START or quiet window, and only in the ARC8 window (D-436). The log is read against A5 only (reviewer-2's enforcer read). A1.1's PASS rule (rc 0, FAIL 0, one final JSON, Traceback 0, R2 closed 0) still applies to the run as an instrument.

## AMENDMENT 6 (appended 2026-11-08 00:08:44 -06:00, builder-2; BEFORE the one run; pure append: the 27,815 B above (sha12 4bf87deae3d0) is an exact prefix)

### A6.1 CORRECTION of A5.3: the K = -12.5 plant, and the two LOCI of the plants
A5.3 says the K = -12.5 plant scales the return-port weights on WT. That is not executable: `GrownReturnPort._validate_state` (grown_code.py :545 at int3 53895374) requires weight x row sign >= 0, and `clip_to_sign` (:510-511) clamps, so a sign +1 return row cannot hold a stored negative weight. The K = -12.5 plant is therefore a CONTEXT-LEVEL plant: the afferent weights returned by `GrownReturnPort.context` (grown_code.py :390-403) are multiplied by -12.5 inside that cell's eval-child reads only (a CLASS-level wrap, restored in `finally`; `context` is read-only, so it does not touch learning; `neutered=True` returns empty queues, so it is a no-op on the neutered read). The K = +12.5 plant scales the STORED weights after teach, as A5.3 says (valid: the row sign is unchanged).
The two plants have DIFFERENT LOCI. +12.5 changes the stored weights, so it reaches the KP-out cell AND the eval child. -12.5 changes the eval-child reads ONLY. Therefore every comparison involving the -12.5 plant is the plant's eval-child cell against the UNPLANTED WT eval-child cell, never against a KP-out cell. Arithmetic check (A5.0 margins): a forced A of about -0.5 against theta 0.5 gives tanh(-1) = -0.76, gain 0.24, so crossings are lost.

### A6.2 Row 2 of A5.4, pinned (it was undefined at -12.5, which runs on WT only)
Row 2 ("P2 does not move; the cell is BLIND") holds iff BOTH: (a) at K = +12.5 the `latency_digest` of WT equals the `latency_digest` of CTL AND WT intact answers equal WT neutered answers on EVERY WT eval-child item; (b) at K = -12.5 the WT `latency_digest` equals the unplanted WT eval-child cell's `latency_digest`.

### A6.3 Row 1 of A5.4 is stated exactly as A5.4 states it
The classifier may not be tighter than A5.4. Row 1 holds iff: P2 moves (at +12.5 WT != CTL on `latency_digest` with `n_diff_rules > 0`, AND, at K = +12.5 (A5.3's expected split), WT intact != neutered on >= 1 on-target item (so a learned-scale difference cannot satisfy it), AND the -12.5 plant loses crossings: `n_moved_apical > 0` and a `latency_digest` different from the unplanted WT eval-child cell's) AND P1 `n_diff_rules == 0` at the learned magnitude. `n_moved_apical` / `n_moved_additive` at the learned magnitude are REPORTED and are NEVER read for a row: "n_moved == 0" is A5.2's PREDICTION, not a condition of row 1 (a cell where both rules move a latency versus basal IDENTICALLY has `n_diff_rules == 0`, hence WT == CTL at the learned scale, which is row 1's claim).

### A6.4 The classifier prints EVERY row whose condition holds
`--classify-a5` first prints one line `A5 rows true: <list>` naming every row (1-4) whose condition holds, then one line `A5 OUTCOME: <n>`. If row 4 (instrument) holds, A5 OUTCOME = 4, whatever else holds (the rows-true line still lists the others). Otherwise, rows 2 and 3 both true, or no row true, = row 5 UNCLASSIFIED -> HALT, post to reviewer-4, no reading appended. Rows 1/2 and 1/3 are exclusive by construction. So an overlap is visible in the log, not only its class, and the outcome number is SINGLE-VALUED before data. A PLANTED classifier input has row 4 and row 2 both true: it must print `A5 rows true: 2,4` and `A5 OUTCOME: 4`.

### A6.5 Execution semantics
The A5 outcome is computed by a PURE classifier over the two trees' cell JSON files; outcome 1 exits 0 and is a RESULT (a P3 shape on this fixture: the treatment reaches the measured quantity only when forced, so the pilot on this fixture is (C) design-stopped, A5.4 row 1; D10 is an owner-drawn P4d part, so that reading is a DISPOSITION: revert from the live path and tell the owner, never delete, POLICIES P4d); outcomes 2-5 exit VOID_RC (3) with summary `HALT`. The WT and CTL runs are an instrument PASS under A1.1 only if their logs pass it; the classification is read separately and is never averaged into that verdict. The plant cells (K = +12.5, K = -12.5) are DIAGNOSTIC (A5.6): their lines carry a `[DIAG]` prefix and their JSON a `diag` flag; no planted number enters any pilot reading or the A3.1 decider.

### A6.6 Coverage identity and the shadow's rule copies
In every cell the shadow's `steps_total` must equal `count_drive`'s `calls` for the same block; a difference is A5 row 4 (instrument: some `_drive` calls bypassed `latency`). The shadow's three rule copies (L_basal, L_apical, L_additive) compute B and A with `gc._psp` DIRECTLY and never call `gc._drive` (else they would inflate `count_drive.calls` and break the identity spuriously); a planted check shows that with the shadow ON and NO actual `latency` call `count_drive.calls` stays 0.

### A6.7 Counts
The expected OK / RED line counts of the A5 run are NOT fixed by this text: they are recomputed from the final harness, and appended as their own dated line BEFORE the run. (The derivation in A5-PILOT-CHANGES v3 1f2503a2ebb8 section 3, WT 120 / CTL 35 / classify 9 OK lines with 38 / 2 / 2 anchored reds, is a derivation to check against that harness, not a pre-registration.)

### A6.8 What this amendment does not do
It changes no bar, arm or endpoint of PREREG f21474aa49f6 and no reading rule of A1-A5 except where A6.1-A6.3 state a correction. The A7.2 floor (return_weight_max < 1e-9) and its consequence for replacement seeds belong to their OWN dated A-section of PREREG f21474aa49f6, not to this file. Which A5.4 row will occur is NOT predicted here.

## AMENDMENT 7 (appended 2026-11-08 00:18:25 -06:00, builder-2; BEFORE the one run; pure append: the 33,415 B above (sha12 aa39144236b0) is an exact prefix)

### A7.1 CLARIFICATION of A6.5's last clause (no bar, arm, endpoint or reading rule changes)
A6.5 says "D10 is an owner-drawn P4d part" for the disposition of a row-1 "(C) design-stopped" reading; the owner-drawn part is the RETURN PATH, and D10 (the apical-compartment return, D = B x (1 + tanh(A / theta))) is a VARIANT of it, so the return path is never deleted (POLICIES P4d); the D10 variant is reverted from the live path and the owner is told; whether the variant is ever deleted is not decided by this pilot (the P8 amendment governs: a null names its scale and deletion waits for one 10x re-test, except HARM or STRUCTURAL findings).
