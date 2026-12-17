# Unit-source row: re-cut growth driver INTENTS r0 (2026-12-07, PRE-DATA, TEXT ONLY)

**Status.** Draft r0 for A+B through the coordinator. Nothing is built for this driver yet. No seed is
claimed. It follows A+B's GO at 12:10Z: pick i.S1C0 accepted (8d578a1e), conditions measured (484f33f2),
pick stands. Parents:
- part 1 design (g3-unit-source-row-DESIGN-1207.md r1 sec 13): the source;
- part 2 design (g3-unit-output-path-DESIGN-1207.md r1 sec 11): a2 owner-scoped feed and THE src column
  producer;
- exact certificate design (g3-exact-posed-certificate-DESIGN-1207.md secs 7-10).

## 1. The question

On a problem the existing reader cannot solve within the band (i.S1C0: licensed CAPACITY_IN_BAND, 14/14
re-tests), does growing selective units through the certified source make it **SOLVED-HELD at the D1 floor
under the band**, without moving any solved problem's held answers? Does it do this more often than a SHAM
source and than no growth at all?

## 2. Fixture (fixed by the pick; nothing chosen after data)

- **P = i.S1C0.** Brain seed 0 for the dev smoke. Each judged seed is the problem seed and also seeds the
  draws.
- **Reader marked.** reader_teach label_margin_v1, m_r = D1, teach_cap = teach_cap_for(P) (400 epochs),
  reader_band ratchet_v1 at canonical w_max (4.0). This is the same bind that 484f33f2 measured as NOT SOLVED.
- **Arm RSTDP_D,** the pick's check 3 arm.
- **Solved set (held):** the forced driver's solved actors (ii.xor planted as in 6.4 with the indicator
  drives; ii.twin real; c1d). Their held_out.v1 records are read before and after, compared exactly under one
  platform key.
- **Feed:** a2 owner-scoped (part 2 sec 11). A grown unit's column comes from THE src producer (witness
  sensitivity, L 8, f0 0.5, "chosen, not derived"). The silent seed bind unit stays in place and is named.

## 3. Arms (same seeds, same caps, same schedule)

| arm | source | what it isolates |
|---|---|---|
| **GROWTH** | the certified source: witness target, one-item detectors (part 1 r1, Q6 one-item first), licence = c1-style exact certificate | the row's claim |
| **SHAM** | today's random-feedback form on the residual (part 1 13.7), same caps, same negatives, same column producer | targeting vs any added unit |
| **BARE** (B 3) | no growth: same reader, same teach schedule, same cap | whether teaching alone gets there |

- **Caps (part 1 13.x):** at most |S| admissions and 4|S| draws per problem. A refused draw spends its id and
  ordinal.
- **Licence:** no draw without the licence. An UNRESOLVED or UNRESOLVED-SENSITIVE certificate means "no draw
  licensed", recorded with the reason.
- **Over budget:** the certificate's 600 s budget is unchanged. An over-budget read is counted apart.

## 4. Schedule (pre-written)

1. Bind the solved set, then P. Read the held_out records (before).
2. Loop until P is SOLVED-HELD, or until the teach cap (400 epochs) or the draw cap stops it:
   - teach one epoch;
   - every **checkpoint** (proposed: every 25 epochs; Q2) with P not solved, read P's certificate;
   - if it is licensed CAPACITY, draw under the arm (GROWTH or SHAM) and offer through the shared-admit door;
   - BARE never draws.
3. **Judge** at the stop: P's tier is SOLVED-HELD / SOLVED-THIN / NOT SOLVED, by PR 23's tier rule (every
   lead >= D1 at the judge read and all right after 40 held epochs, when the cap allows them).
4. Read the solved set's held_out records (after) and compare exactly.

## 5. Readings (pre-written; no relabel after data)

- **Primary, per arm:** the number of seeds where P ends SOLVED-HELD **and** the solved set's held_out
  records are unchanged. Growth success is SOLVED-HELD at D1 under the band (A 2 + B 2). A full read alone
  never counts. Transient all-right epochs are reported beside, not counted.
- **GROWTH claim:** GROWTH SOLVED-HELD on at least 6 of 8 seeds, AND above both SHAM and BARE on the same
  seeds. "6 of 8" is proposed and "chosen, not derived" (Q3).
- **Beside, every arm:**
  - units admitted and refused, with the refusal kind (silence / retention items / retention held_out /
    licence / budget);
  - firing-set vs latency-only lift on each admitted unit;
  - jitter cases (enumerated if |S| <= 6);
  - the certificate kind at each checkpoint;
  - min lead per epoch and max |w| per epoch (must stay <= 4.0);
  - band clips;
  - for BARE, the epoch-200 reading.
- **Faults (any one voids that run, recorded):**
  - any solved actor's held_out record moves;
  - max |w| > w_max on P's reader;
  - a draw without a licence;
  - a unit admitted with a non-zero column outside its owner's scope.
- **Labels:** "selective growth on one fixture (i.S1C0), fixture width, dev brain seed 0 binds". Not
  "combines and remembers"; that is still owed by retention (a) on the port.

## 6. Seeds

8 judged seeds per arm, paired (the same 8 for GROWTH, SHAM and BARE): 24 runs. **The held block 50174-50181
stays held** (A+B 11:12Z). It is reserved for the unchanged d9c99be1 re-run, and this is a different driver.
**Proposed:** fresh block 50190-50197, claimed only after A+B confirm these intents and the build shas.
Before claiming, check the board line (Luan's SEEDS.md is reached through the coordinator) and scan the repo
for any use of those numbers.

## 7. Build that must land first (shas to A+B before any run)

1. Part 1 source (reds f33ad00a): source_licensed, witness_target, selective_w0, trace_train(target=),
   judged_lift, jitter, caps, SelectiveDraw, source_arm_spec, SHAM.
2. Part 2 output path (reds 052ce399): scope_of / scoped_feed / replay_scopes / grant refusals, the scope
   tripwire, COLUMN_RULE + column_from_sensitivity, y_source, birth-row column fields, sham_column.
3. This driver: new file tests/unit_source_recut.py. It reuses alpha_retention_port helpers, crash-safe
   jsonl per run, a dev smoke on brain seed 0, and its own reds (bare never draws; caps; licence gate; fault
   list).

## 8. Questions for A+B

- **Q1 (arms):** GROWTH / SHAM / BARE as in 3, paired on the same seeds. Is a fourth arm wanted (GROWTH with
  the column zeroed, which isolates the output path)? Recommended: no, as part 2's sham_column red covers it.
- **Q2 (checkpoint):** a certificate every 25 epochs. Each one costs about 65 s at this size, so 16
  checkpoints cost about 17 min per run, and 24 runs come to about 7 h on 4 cores. Alternatives: every 50
  (about 3.5 h), or only after the reader plateaus (min lead not up in 25 epochs).
- **Q3 (bar):** 6 of 8 SOLVED-HELD and above both controls. Or report counts only and make no claim at n = 8?
- **Q4 (seeds):** fresh 50190-50197 (recommended), or a dated amendment to reassign the held block.

## 9. r1: A CONFIRM WITH CHANGES and B CONFIRM FOR r1 WITH CHANGES (2026-12-07 12:35Z). This section governs; freeze on both confirms

### 9.1 MET needs ALL of the following (A's and B's reading rules, conjoint)

1. **6 of 8.** GROWTH is SOLVED-HELD at D1 under the band on at least 6 of the counted seeds ("chosen, not
   derived"). The bar scales with the counted seeds; see 9.2.
2. **Paired rule vs SHAM and vs BARE (A).** A seed is discordant when one arm is SOLVED-HELD and the other is
   not. GROWTH beats a control when at least 6 discordant pairs favour it and none goes against it
   (one-sided sign test p = 0.016). Fewer than 6 discordant pairs is INCONCLUSIVE, never NOT MET.
3. **SHAM <= 2/8 (B).** The claim "selective source beats random source on this fixture" is made only if
   GROWTH >= 6/8 AND SHAM <= 2/8. Otherwise only the paired per-seed counts are reported, with no
   comparative claim.
4. **No fault on any run** (9.3).

The per-seed counts of every arm are always reported, whatever the reading.

### 9.2 Certificate precondition per seed (A 2)

- At its first checkpoint, every counted seed must license CAPACITY (any CAPACITY kind, all 14 re-tests on
  the side).
- A seed that does not is reported and excluded, never replaced.
- The bar scales (6 of 8 -> ceil(6/8 x n)) only if at least 7 seeds remain. Otherwise the run is UNREAD.

### 9.3 Faults (each voids its run, recorded, reported)

- A solved actor's held_out record moves. Compared exactly on all three arms (A 3).
- max |w| > w_max on P's reader.
- A draw without a licence.
- A column outside its owner's scope.
- **BARE reaching SOLVED-HELD at D1 under the band on a licensed seed.** That is an instrument fault (A 2) and
  a finding against the certificate, which goes back to the reviewers (B 1).

### 9.4 Schedule, stated (A 4, B 3)

- **Checkpoint every 25 epochs** (Q2: both accepted it; plateau-only refused).
- **Teach epochs continue between checkpoints,** inside the 400-epoch cap.
- **Draws per licensed checkpoint:** draw candidates one at a time until one is admitted, or until the
  problem's draw cap (4|S|) is spent. Admissions are capped at |S|.
- **The teach cap does NOT reset after an admit** (A's recommendation). A late admit gets fewer epochs.
  Each seed's admit epochs are reported.

### 9.5 Over-growth reported as harm (B 2)

- Per seed and arm, report **admits minus k\***. It is never netted against a solve.
- **k\* for i.S1C0 is computed pre-data,** after the part 2 build and before the seed claim, by a planted
  read:
  - the smallest number of one-item indicator units (one per support item of the licensed certificate,
    each firing exactly on its item, column from THE producer) whose addition makes the certificate
    SEPARABLE_IN_CONE at margin >= T;
  - "none" if no subset lifts, and then admits minus |S| is reported.
- The value is written into this file before the claim.
- **k\* (i.S1C0) = 1** (2026-12-07, pre-data, before any claim; `tests/unit_source_kstar.py`, evidence
  `unit-source-kstar/`). Licensing read on the base actor: CAPACITY_IN_BAND 14/14, margin 0.1008 < T 0.2112;
  support S = items 1, 3, 6, 7 (texts "elm owl", "oak fox", "oak owl"; items 6 and 7 share "oak owl", so one
  indicator each per distinct text, 3 indicators). Each indicator is the P0-1 selective LP row (fires on its
  text at step 2, silent on every other own text and the solved actors' held texts), sign -1, column from THE
  producer against the licensing read, each alone. Subsets in combinations order: {"elm owl"} stays
  CAPACITY_IN_BAND (margin 0.1019); {"oak fox"} reads SEPARABLE_IN_CONE 14/14, margin 0.3071 >= T: judged lift.
  The run stops at the first lifting size. Harm line: admits - 1.

### 9.6 Q1-Q4 answers recorded

- **Q1: no fourth arm.** sham_column is column-only, with the same law as THE producer: the red
  R-SHAM-COLUMN pins 8 lines at |0.5| inside the keyed set, from the candidate's key (tests/
  test_unit_output_path.py). The draws are matched to GROWTH by `source_arm_spec` (same caps, negatives,
  draw count and seed; R-SHAM-SAME, which passes at the part 1 build). The code cite is sent with the part 2
  build sha.
- **Q2: every 25 epochs,** with the driver crash-safe:
  - a partial seed reruns whole;
  - a completed seed never reruns;
  - before any read, the result bytes are checked against the jsonl;
  - nothing is read until all 24 runs are done.
- **Q3:** keep 6/8 ("chosen, not derived") plus the paired rule and B's SHAM <= 2/8 (9.1). Counts are always
  reported.
- **Q4: fresh 50190-50197.** Dated line (2026-12-07): **50174-50181 stay held** for the forced-growth
  retention re-cut (intents 6.5). That is a different driver and question. They are not reassigned here.

### 9.7 Platform and scale

- Every row carries the platform key (held_out.v1 platform/BLAS key). The claim is keyed to that platform.
- A certificate at every checkpoint is fine for dev. The narrowing row is owed before any live use.
- (A, 2026-12-07 12:59Z) For the narrowing row, beside the certificate cost: the column producer costs 14.3 s per
  candidate at 256 lines (output path design sec 14); worst case 4|S| draws x 14.3 s per problem.

### 9.8 Code cite and wall time (2026-12-07; the wall-time amendment is PROPOSED, pending A+B, before the claim)

- **sham_column cite (Q1):** `growth_loop.sham_column` built at 3331a28f (part 2 layer 1); THE producer
  `growth_loop.witness_column` at 197bf8a7 (layer 2); both apply `column_from_sensitivity`'s law (8 lines,
  |f0| = 0.5). k\* = 1 at de611554 (sec 9.5).
- **Wall time per seed on the cloud box (B, 12:59Z), i.S1C0, |S| = 4** (caps per problem: 4 admits, 16 draws).
  Measured: teaching 0.16 s/epoch (400 epochs about 65 s); one certificate read 65-70 s (14 re-reads
  included); one column 14.3 s. Not measured: the door's judge per draw (assumed a few seconds).

  | part | GROWTH worst | GROWTH no lift | SHAM | BARE |
  |---|---|---|---|---|
  | teaching | 1 min | 1 min | 1 min | 1 min |
  | certificate per unsolved checkpoint (16 max) | 19 min | 19 min | 19 min | 19 min |
  | draws (16 max: column + door) | 5 min | 5 min | 5 min | 0 |
  | judged re-certificate per admit (4 max) | 5 min | 5 min | 5 min | 0 |
  | jitter at the lift: 3^4 = 81 cases x one judged read | 95 min | 0 | 95 min if it lifts | 0 |
  | total | about 2 h 5 min | about 30 min | 30 min to 2 h 5 min | about 20 min |

  The worst case passes the box's ~45-minute life. With k\* = 1 a lift is plausible, so the jitter branch is the
  expected one for GROWTH. SHAM and BARE are not cheap on certificates (about 20 min each); BARE fits one box life.
- **Proposed amendment (resumable in-seed checkpoints; replaces "a partial seed reruns whole" for all arms):**
  1. After every checkpoint, every draw, every admit and every jitter case, one fsynced row is written per
     (seed, arm). It holds what was done, its result, and a STATE DIGEST: sha256 over the actor's snapshot (object
     addresses masked), the pool fingerprint, the population state and the loop state (counts, ids and ordinals
     spent, caps).
  2. Resume = deterministic replay of the cheap part only. It runs a fresh bind and the same teaching epochs,
     re-applies each written admit (unit row + column from its row) and the spent ids. Recorded certificate,
     draw and jitter results are read from their rows, not recomputed. Then the replayed state digest is compared
     BYTE FOR BYTE with the last written row's digest.
  3. If they are equal, the run continues from the next step. If they differ, the seed is VOID-RESUME: it is
     disclosed, never pooled, and rerun whole once from nothing. A second mismatch is a fault.
  4. Reds before the driver runs:
     - kill-and-resume at a checkpoint, after a draw and mid-jitter gives byte-identical rows and digests to an
       uninterrupted dev run;
     - a planted state change between kill and resume is refused (VOID-RESUME).
- **Q (A+B):** jitter costs 95 min because each case is a full judged read (14 re-reads). Keep it as is
  (recommended: the rule is frozen, and resume makes the cost safe), or read jitter cases on the base exact read
  only (about 5 s each, 7 min total) and label it so?
- **A, 2026-12-07 13:15Z: CONFIRMS** the mutants, k\* = 1 and resumable checkpoints. Jitter stays as full judged
  reads; reading only the base would change the frozen rule. Additions folded into the resume design:
  - VOID-RESUME is decided from the digest mismatch alone, before any outcome row of that seed is opened.
  - A second mismatch on the same seed makes it INVALID. It is excluded and never replaced, and it counts toward
    the "< 7 read means UNREAD" rule.
  - Every resume and every VOID-RESUME is listed in the reading, with its seed and checkpoint.
  - Resume is platform-bound: it is refused on a different platform key. A red for this sits beside the
    kill/resume reds.
  - The seed claim is clear on A's side once the resume reds pass. B's answer is pending.
- **B, 2026-12-07 13:15Z: CONFIRMS** all three. Jitter stays as full judged reads. B's resume line matches A's:
  - a second mismatch after the one whole rerun is INVALID, recorded with both digests and never replaced;
  - it counts toward the "< 7 read means UNREAD" rule;
  - it goes back to the reviewers as an instrument finding.

  The kill/resume reds must include a planted mismatch that reaches VOID-RESUME, and one where the rerun also
  mismatches (INVALID), plus A's platform-bound red. Both reviewers clear the seed claim once these reds pass.

### 9.9 PROPOSED, 2026-12-07 (G3, pre-data, no seeds claimed or read): source form, door B, Dale. Waits for A+B.

Dev-informed: every item below comes from dev seed 0 or a red, none from a claimed seed.
1. **gated_v1 target form** (the third source change; ruled by A+B 13:26Z as a candidate with conditions).
   `trace_train(target_form="gated_v1", clamp=4.0)`: per-text tau, potentiate only while the unit is silent on
   the target text, depress only when it fires on another own text or a held negative; 200 epochs, eta 0.05,
   |w| <= 4.0 after each epoch (2.0 = sensitivity line). Identical for GROWTH and SHAM. Reds
   `tests/test_unit_source_row.py::test_r_gated_v1_*` (3); both gate mutants bite
   (`tests/unit_source_gate_mutants.py`). No further change to the source once any seed is read; if it fails,
   the reading is (c) "the output path does not lift on this fixture".
2. **Door B form** (A+B 13:26Z): on a shared admit, step 2 silence is judged only on actors in the unit's a2
   scope; non-owners are protected by step 3's staged held_out read, byte-for-byte. Read-path scope tripwire
   on read/teach ops and held_output_record. Reds `tests/test_unit_source_scoped_admit.py` (7). Finding: at the
   fixture weight 0.2 the warm carried bound alone (~15.3 > theta) makes every unscoped (a1) shared admission
   starve by construction.
3. **Two src fixes found by the driver, each with a red:** (a) a shared admit onto a population holding a
   SOLVED composite refused "factory fields" (composite_solved rode into the staged bind check); (b) a shared
   admit refused "actor segment differs" once a composite's out had learned (out is carrier state; the join's
   segment check now compares every field except `out`; a moved `w_in` is still refused).
4. **Dale (needs a ruling):** see `unit-source-kstar/dale-1207/README.md`. Sign -1 units with Dale-correct
   columns lift on no subset (k* = none); sign +1 lifts at k* = 1 ("oak fox", 0.3049). The de611554 k* = 1
   is corrected: it used +0.5 entries the bind refuses. Options:
   - (i) **recommended:** this row's units are excitatory (sign +1), columns `dale=+1`, both arms. Q3 kept -1
     with step 0 reading both signs; under Dale only +1 lifts.
   - (ii) mixed-sign columns: refused by Dale at bind; not proposed.
   - (iii) keep -1 and record "the output path cannot lift under Dale with inhibitory units" as the reading,
     with no seeds spent.
5. **Pre-claim check (B 13:26Z):** on dev seed 0, the gated draws must pass the judged lift through the
   feed. If none lifts, stop and come back. This runs after the ruling on 4.

**A+B 2026-12-07 14:03Z: 9.9 CONFIRMED** (gated_v1; door B form + 7 reds; fix (a); fix (b) with a red owed;
Dale option (i) by both).

### 9.10 Dated amendment, 2026-12-07 (A+B 14:03Z rulings, pre-data, no seed claimed or read)

1. **Sign (outcome-informed, said in words):** this row's grown units are EXCITATORY (+1) in GROWTH and SHAM
   (`growth_loop.SOURCE_SIGN`, carried by `source_arm_spec["sign"]`, one value for both arms; columns
   `dale=+1`). The choice was made AFTER seeing k* under both signs on dev data (step 0 read both signs, no seed
   claimed). +1 is a **labelled fixture choice, not the live sign rule**. Owed design row (owner G3/H01): does
   a2 lifting need excitatory units, and how does the E/I sign draw interact with growth.
2. **k* of record:** k* = 1 under +1 (commit 92a50f61, `unit-source-kstar/SUPERSEDED-de611554.md`); de611554
   stays on record, superseded by a Dale fault.
3. **Finding (not the reading):** "Under Dale, an inhibitory grown unit on the a2 output path cannot lift this
   fixture: every subset stays CAPACITY_IN_BAND, margins 0.1007-0.1676 < T 0.2112 on head (f775b38f, Dale-correct -f0 probe)." (Corrected A 15:38Z: the earlier "at margin 0.1008" came from 135da84b's +f0 probe, a probe the bind refuses.)
4. **Bind validation (B):** every probe, planted and k* read builds its units through `bind_checked` (the
   bind's sign/finite/Dale checks); a unit the bind would refuse cannot be read. The producer's +f0 probe is
   therefore refused on a sign -1 unit. Reds in `tests/test_unit_output_path.py` (3).
5. **Fix (b) line (B) + red (A):** the join no longer compares a unit's learned `out`; that field is checked by
   the held_out.v1 tripwire on the composite's reads at step 3. Red
   `test_r_planted_out_change_on_a_solved_composite_is_refused_at_step_3[True]` (Q answers by out_v1, unit
   firing): a planted out change during a shared admit is refused at step 3 and the live carrier is
   untouched; `[False]` is the control (the same admit is taken).
6. **Driver fixture fix (dev finding, disclosed):** the forced fixture plants xor's answer on the LIVE
   learner's identity, so a shared admit's staged copy of xor read the real (unplanted) answer, and the judge
   refused every admit ("held items lost" on c1d and ii.xor) even for a silent unit with a zero column. The
   driver now carries the plant to the staged copy by a mark kept off the learner. No src change.

### 9.11 SEED CLAIM, 2026-12-07 (board line; A 15:38Z + B 15:38Z: clear once head resume reds pass)

- **Seeds 50190-50197 CLAIMED** for the unit-source re-cut (arms GROWTH / SHAM / BARE, P = i.S1C0), under
  intents r1 d307feb1 + amendments 9.8-9.10. Not yet run; the run waits for A+B GO after the driver sha, the
  jitter cases and the full dev tier (report-only).
- Condition met: `tests/test_unit_source_recut_resume.py` 6/6 pass on head 29f6ce3a (kill at cert:2, draw:1,
  mid-jitter; VOID-RESUME then whole rerun; INVALID; platform-bound refusal).
- Reading lines folded from the rulings: per-seed table reports every non-lifting admit as HARM, never netted
  against a solve (B); this path scores admits minus k* = 1, so about one harm per seed is expected, not a
  fault (A). Seeds 50174-50181 stay HELD (unchanged d9c99be1 re-run).

### 9.12 DRAFT dated amendment, 2026-12-08 (sleep install; pre-data, 50190-50197 claimed and unread). Waits for A+B confirm; sha committed before any run

Why: on the posed reader no online rule reached the certified margin inside the teach cap (cold-teach
re-test bfc5b6ff, PA-I dev gate c7063882, both signed). Luan approved building the sleep install
(2026-12-07 21:46Z); it is built dormant (PR 23 c9c86e92, folds 809ff6745) and its dev gate read
SOLVED-INSTALLED on dev seed 0 (fb0cd3132, signed by A and B 00:42Z). This amendment changes the
schedule from "online to the cap" to "online to the cap, then install at sleep". Pins below are A's and
B's (00:42Z, relayed), combined.

1. **Loop per seed, all arms alike (A1).**
   - Teach phase, unchanged (9.4): teach epochs with growth checkpoints every 25 epochs, to the 400-epoch
     cap. GROWTH and SHAM draw and offer at licensed CAPACITY checkpoints; BARE never draws.
   - Night phase, then: **N = 16 nights (= 4|S|, |S| = 4), fixed pre-data.** No teach epochs in the night
     phase. Each night, one `Brain.consolidate_posed(P, night=k)` transaction
     (CONSOLIDATE_PER_NIGHT = 1):
     - certificate licenses SEPARABLE_IN_CONE (all 14 perturbation reads, margin >= T, band, guards,
       install confirmed) -> install; P leaves the loop;
     - certificate CAPACITY (any kind) -> GROWTH and SHAM may draw and offer through the shared-admit door
       (9.4 rules: one at a time until one admit or the draw cap); the next night re-certifies;
     - any other refusal is recorded by name and the next night runs.
   - The draw cap (4|S|) and admit cap (|S|) are per seed across both phases; they never reset.
   - The install switch is on only in the run's fixture brains (as in the dev gate). First live use stays
     Luan's (CONSOLIDATE_LIVE), B5.
2. **MET keeps the frozen numbers (A2/B1):** GROWTH >= 6/8, SHAM <= 2/8, the paired sign rule vs SHAM and
   vs BARE, no fault (9.1), and the certificate precondition (9.2) unchanged. The measure is SOLVED-HELD
   counted as installed: "after growth, the certificate licenses and the install is confirmed". It is read
   at a judge read after the last night (every own item right and ahead by D1 over all labels on the held
   read) on the installed reader.
3. **A BARE install is a FAULT** (9.3 as before): a BARE seed that licensed CAPACITY at its first
   checkpoint has no new unit, so a BARE certificate reading SEPARABLE later is a finding against the
   certificate, sent back to the reviewers.
4. **Wording (A2/B2):** every reading reports, per arm, INSTALLED and LEARNED separately (solve-row
   provenance), plus a "learned only" line (seeds solved before any night). No wording says "learned" for
   an install.
5. **Others byte-equal (A3):** every other actor's held_out.v1 record is compared before and after each
   install, on every arm; any move is a FAULT (as well as the transaction's own GUARD_OTHERS refusal).
6. **Harm (A4):** admits minus k* (= 1) stays, never netted; installs are counted on their own line.
7. **Scale line (B3):** install wall time per seed (dev seed 0: 54.2 s, exact core 40.8 s) on the scale line;
   an over-budget certificate is counted apart (9.3 budget unchanged).
8. **Disclosure (A5):** the reader path changed after dev seed 0 was seen (outcome-informed). It is pre-data
   for the counted seeds. The dev gate ran on the posed dev fixture (no a2 feed, no seed bind unit), not on
   this re-cut's fixture; on that fixture P already licensed SEPARABLE_IN_CONE before any teaching. On this
   fixture P licenses CAPACITY_IN_BAND (k* read, 9.5), so an install here needs growth first.
9. **B LOW, record line (dev gate):** step 0's certificate (margin 0.37719, before teaching) and the
   install's (0.38184, after 3,200 teaches) differ in one input only: w0, the reader's current weights, which
   `diagnose_posed` takes as the cone's base point (`capacity_certificate.py:474`). Units are unchanged (no
   growth in the dev run) and keys are unchanged (cold keys, teach key = held key, KEY_MISMATCH 0). Step 0's
   digests were not recorded, so this is read from the code and the run's setup, not from a digest compare.
10. **Process (B4):** this section is committed with its sha before any run, and confirmed by A and B. The
    driver change (night phase) gets its own reds and build sha to A+B before the GO.

Questions for A+B: (Q1) N = 16 nights as A suggested, or another fixed number; (Q2) no teach epochs in the
night phase (recommended: the cap is spent); (Q3) the judge read after the last night with no extra held
epochs (the cap allows none).

#### 9.12.1 Folds (A CONFIRM, B CONFIRM with one cite owed, 2026-12-08 00:45Z, relayed). Pre-data

- **Q1-Q3 answered yes:** N = 16 nights fixed pre-data; no teach epochs in the night phase; one judge read
  after the last night, or straight after the install when P leaves the loop, with no extra epochs.
- **A1:** every run records its install night, or "none" (`install_night`), per seed and arm.
- **A2:** once P is installed, later nights are no-ops for it: no re-install, no further draw on its behalf
  (the loop ends; `night_stop` = "installed: later nights are no-ops"). Red N3.
- **B MEDIUM, the cite: every CAPACITY kind depends on w0.** `diagnose_posed` reads w0 as the reader's
  current weights (`capacity_certificate.py:474`, and :1848/:1882 for the posed path). The base drive is
  `base = psp @ w0.T` (:1701), and every decision reads it:
  - CAPACITY_AT_RESOLUTION: `_resolution_merge(g_rows, base, ys)` (:1702);
  - CAPACITY_IN_CONE: the cone rows' deltas `base[x, y] - base[x, k]` (`_cone_rows`, :1015), checked by
    the exact Farkas over those deltas (`exact_cone_decide`, step 1);
  - CAPACITY_IN_BAND: the same deltas plus the band rows `w_max - w0`, `w_max + w0` (`_bounded_system`,
    :1081, :1089).
  No CAPACITY kind is w0-independent, so **item 3 is split as B wrote it, and only its second branch can
  occur: an install after teaching alone is "cone moved by teaching", reported apart and never counted as
  a solve.** It is not a FAULT. (A w0-independent CAPACITY kind followed by a later SEPARABLE would stay
  a FAULT; none exists in this certificate.) Teaching runs only in the teach phase, so w0 is fixed
  across the nights of a seed that draws nothing.
- **Same rule on every arm (proposed here, pre-data; confirm):** an install on GROWTH or SHAM with zero
  admits is also "cone moved by teaching" and not a counted solve, so no arm counts a solve that growth
  did not touch. (`counted_solve` = SOLVED-HELD and not cone-moved.)
- **B LOW, taken:** the night loop stops early when the night drew nothing and the state digest equals
  the previous night's (nothing can change in later nights: no teaching, no draw, the same certificate
  inputs). The reason is recorded in `night_stop`. Red N5.
- **A3 in the driver:** every other actor's held_out.v1 record is read before each night and compared
  after an install; a move is a FAULT naming the night. Red N6.
- An install whose judge read is not all right and ahead by D1 is a FAULT ("install not held at the
  judge read"); the transaction's own INSTALL_NOT_CONFIRMED makes this unreachable unless something moves
  between the install and the read.
- Driver: `tests/unit_source_recut.py` night phase; reds `tests/test_unit_source_recut_nights.py` N1-N8
  (intents committed first, d9651d4b1). N8 calls the real `consolidate_posed` on BARE with P's teach cap
  shortened to the reds' teach phase.
- Build record: N1-N8 pass; the 6 resume reds pass on the refactored driver (the teach-phase offer loop
  moved into one `offers` function used by checkpoints and nights, behaviour unchanged). Red fixture fix
  after the first build run, disclosed: N4 and N6 used a stub read that was right from the start, so the
  seed solved in the teach phase and never reached a night; they now read wrong until the stub install
  (`_installed_read`). No assertion changed.

#### 9.12.2 Ablation rule (B HIGH + A pin, 2026-12-08 01:31Z, relayed; A and B confirmed the cite and the night driver at fa19a9fe3). Pre-data, before the seed claim. Replaces 9.12.1's "zero admits" rule and its "same rule on every arm" proposal

- **counted_solve = install confirmed AND the ablation certificate reads a CAPACITY kind ROBUSTLY.** The
  ablation certificate is one more `consolidate_certificate` (the install's own decision: base read plus
  the 14 signed perturbations, same budget rules) on the same state with the same w0 (the reader's
  weights before that night's install), with the seed's admitted units removed from the feed (their
  columns zeroed after the a2 scope filter). It journals nothing; live weights are restored.
- **Robust (A):** kind in CAPACITY_ORDER, sensitivity verdict "licenses", 14 reads run. SEPARABLE,
  UNRESOLVED-SENSITIVE, UNRESOLVED (budget) or fewer reads = not proven necessary: the install is
  `cone_moved_by_teaching`, reported, not counted, never a FAULT.
- **Every arm alike.** With no admitted unit the ablation IS the install's own certificate (SEPARABLE),
  so it is not recomputed and the install is cone-moved: every BARE install is cone-moved (no longer a
  FAULT; 9.12 item 3 and 9.3's BARE line are replaced for installs by this rule).
- **Readings:** MET counts and the paired sign rule run on `counted_solve`. Every arm also reports raw
  installs and cone-moved installs. If BARE's cone-moved rate is above zero, the reading says so beside
  the GROWTH count.
- **A, headline row:** the per-arm count of seeds solved through a cone-moved install gets its own row
  beside MET. If it happens on several seeds, the reading also states that "needs growth" held at the
  first checkpoint and not in general.
- Driver fields: `ablation` (record + `removed` unit ids), `cone_moved_by_teaching`, `counted_solve`.
  Reds N9-N12 in `tests/test_unit_source_recut_nights.py`: a robust CAPACITY ablation gives a counted
  solve (and the ablation got the pre-install w0 and the admitted ids); a SEPARABLE ablation gives
  cone-moved; SENSITIVE, budget-UNRESOLVED and short reads give cone-moved; the ablation feed zeroes exactly
  the removed columns and restores the real function. Mutant (`necessary` always true) fails N10.
- Disclosure: the ablation reds and the build were written in the same sitting; the reds were committed
  first.

### 9.13 RUN, 2026-12-08 (A+B GO, relayed 01:48Z, on dd7d28d4a)

- Seeds 50190-50197 (claimed in 9.11) are run under intents r1 + 9.8-9.12.2 at driver head dd7d28d4a plus
  the `--judged` entry point only (one job per seed and arm; a finished job never reruns; a partial one
  resumes under 9.8). 24 jobs, three at a time, out dir /tmp/usr_counted (rows + one json per job).
  Every result carries the guard label "fixture plants by live identity". One read after all 24 jobs and
  the resume check; every re-run is listed.

### 9.14 Launch of 01:52Z VOID; rerun whole on 89d6019ee (A+B ruling relayed 02:02Z)

- **VOID launch:** pin a9c518670 (dd7d28d4a + `--judged`), started 01:52Z, stopped 02:03Z by me. Cause:
  `growth_loop.witness_column` built keys through `posed_keys` on a staged unit with a stub port, and since
  the cold-teach build 7f9c35bc `posed_keys` also takes a held read (KEY_MISMATCH check), which the stub
  port cannot serve (AttributeError `episode_state`). GROWTH and SHAM on 50190 and 50191 crashed inside
  draw:1's compute (no draw row written); the rest were killed. No result json, never read for results.
  Rows kept at /mnt/project-files/g3/usr-void-0152/ (sha256 prefixes): 50190-BARE 7eefc630a36851b4,
  50190-GROWTH 886e3b651e2e5a87, 50190-SHAM 886e3b651e2e5a87, 50191-BARE bdecfd9d57a7934c, 50191-GROWTH
  e2be9622d37d0456, 50191-SHAM e2be9622d37d0456, 50192-GROWTH ad58dbbc7f9e2f94 (partial).
- **Fix 89d6019ee** (A and B confirmed): `posed_keys(held_check=True)` by default; only `witness_column`
  passes False. Disclosed miss: the 3 witness_column reds in `tests/test_unit_output_path.py` had failed
  since 7f9c35bc.
- **Related tests (B), derived by grepping callers of the changed functions** (`posed_keys`,
  `witness_column`; src callers growth_loop.py and posed_problem.py `consolidate_certificate`): ran
  test_exact_posed_certificate.py, test_g10_alpha_route.py, test_gate10_posed_certificate.py,
  test_posed_cold_teach.py, test_unit_output_path.py, test_posed_sleep_install.py on the pin: 158 passed.
  (Other callers are dev scripts, not test files.)
- **Unstubbed licensed draw (A), dev seed 0, real driver at 89d6019ee, stopped after recert:1**
  (/mnt/project-files/g3/usr-devA-0205/): cert:25 CAPACITY_IN_BAND 14/14, margin 0.1008 < T 0.2112,
  support 1,3,6,7; draw:1 candidate on item 6 (fires on support item 6 only), column 21.5 s, 130 nonzero
  sensitivities, door ADMITTED; recert:1 CAPACITY_IN_BAND 14/14, margin 0.1110, support 1,3,5,7 (no lift).
- **Rerun:** all 24 jobs from fresh rows, one pin /home/claude/pin-usr2 at 89d6019ee, out /tmp/usr_counted,
  started 02:09Z. BARE check (B): a watcher compares the new 50190/50191 BARE rows with the VOID BARE rows
  over their common prefix every 30 s; any difference stops the run.

### 9.15 Read script (pre-data; B confirmed abf004abf, A cleared it with fixes, relayed 03:41Z)

- `tests/unit_source_recut_read.py`, run once after all 24 jobs. Folds: (A1) fewer than 6 discordant pairs =
  INCONCLUSIVE; 6 or more with any pair against GROWTH = NOT SHOWN for that comparison, never
  INCONCLUSIVE. (A2) SHAM <= 2/8 counts counted_solve; raw SHAM installs are reported beside it. (B1) the
  SHAM bound is floor(2/8 x n): 2 at n = 8, **1 at n = 7**.
- (A3) Preflight of record: the unstubbed licensed draw on dev seed 0 through draw:1 and recert:1 at
  89d6019ee (9.14, 02:05Z).
- (A4) The BARE byte-check (9.14) compared row bytes only (`cmp` over the common prefix); no outcome
  field of any row or result was looked at. It passed: 50190-BARE equal on all 105 common rows, 50191-BARE
  on all 16.
- (B2) Guard label in full: "fixture plants by live identity" means the solved set's ii.xor answers are
  planted on its live learner (the driver's indicator plant) and reach c1d as a part answer, so
  GUARD_OTHERS (and the per-install held_out compare) proves byte-equality of ii.xor's and c1d's held_out
  against PLANTED answers. B's reading is right for those two; ii.twin's held_out is a learned (RSTDP_D)
  answer, so for twin the guard is against a learned answer.
