# Excerpts from other branches, copied byte for byte (2026-12-10)

Why this file exists: the engine design of 2026-12-10 cites project documents that are not on `main` and not in this
folder. Each block below is an exact line range from the named branch and file, so a reviewer can check a claim
without a checkout of that branch. Nothing here is new text. Line ranges are stated per block.

## G2: the presized control, a frozen random expansion

Source: `claude/project-thread-20muvq:specs/022-unified-brain-arc/evidence/g2-taught-problems.md`, lines 51,58 (commit 59a8d09aa).

````text
   - Incumbent readings (factory, 8900): S0C0 solved at the first epoch end; S1C0 plain max 0.5 over 150 epochs;
     S1C0 with explicit history solved after 1 epoch; S0C1 plain max 0.75 over 300 epochs (last 0.5); S1C1 with history
     max 0.75 over 300 epochs.
   - **Presized control, a load-bearing design finding.** An UNCENTERED frozen random expansion (z = W phi, rank-coded,
     read by the incumbent's class) FAILED (ii)'s XOR at H 16, 32, 64 and 128 (2-3 of 4) and (ii)'s twin at H 32 and 64
     (seed 8900). The MEDIAN-CENTERED form (2.4) solved every capacity cell at H 32 and 64 on both seeds (stable within 0-3
     epochs), was marginal at H 16 (S1C1 + history unstable on 8900; (ii) XOR needed 160 epochs on 8901), and stayed at or
     below 0.5 on S1C0 plain. The centering is recorded here, before any dev or check seed, so it cannot be read as
````

## G2: what the presized control must and must not solve

Source: `claude/project-thread-20muvq:specs/022-unified-brain-arc/evidence/g2-taught-problems.md`, lines 130,138 (commit 59a8d09aa).

````text
  different front-end on the same teaching sequence, not the same channel; it proves that A nonlinear layer of size H
  solves the cell, not that a SMALL one does (at H 64 top-6 codes give distinct items near-distinct synapses). It must
  solve S0C1, S1C1 with history, (ii) XOR and (ii)'s twin, and must NOT solve S1C0 plain (no state; exact bound).
  H = **64 [PROJECTION]**, rule in 2.13. **P2 (G3, debate):** the tree already has a frozen random-feature expansion,
  `growth/ng_snn.py`'s feature mode (each LIF driven by the constant current A = W f over T steps). Before the freeze, on
  the dev seeds, NGSNN's feature mode at H units (its own draw, its LIF-rate nonlinearity, the code as f) is run as the
  front-end on every capacity cell; if it meets B7 on all four dev seeds it is ADOPTED (`presized_expansion` becomes a
  thin adapter over it, no second expansion); otherwise the centered expansion stays as a CONTROL instrument with a
  recorded disposition (instrument tier, never wired, exists to win or lose; the `gf.py` MLP.train precedent) and the
````

## Posed reader band row: header

Source: `claude/project-thread-20muvq:specs/022-unified-brain-arc/evidence/g10-posed-reader-band-DESIGN-1207.md`, lines 1,8 (commit 59a8d09aa).

````text
# POSED-READER BAND ROW: a ratchet clip on posed readers' weights at the borrowed w_max (DESIGN r0, 2026-12-07)

Owner: G3 (band owner, PR 23). Draft only; nothing built, nothing run. Raised by the posed-reader rule run (PR 57
02e57627, signed by A and B): on the unsolvable L2 (ii.xor), reader weights grow without bound (16/16; sum |w| about
+0.21 per epoch per moving neuron, max |w| 0.37 -> 5.3 over 200 epochs). Earlier finding (PR 57 cbbdcf57): "posed
reader unclipped; magnitude not bounded by design". A and B asked for the grown band's form: a ratchet at the
borrowed w_max that branch K already uses, so reader states are certifiable in band. A live posed caller of the
rule waits for this row; the rule's code may land dormant once its teach-cap stop is in.
````

## Posed reader band row: what the clip does not do

Source: `claude/project-thread-20muvq:specs/022-unified-brain-arc/evidence/g10-posed-reader-band-DESIGN-1207.md`, lines 60,62 (commit 59a8d09aa).

````text

What the clip does NOT do: it treats the magnitude, not the cause. The cause (PR 57 finding 2) is the uncentred
+1-only thin step on items already right, which never balances on an unsolvable code. Centring that step is a rule
````

## Posed reader band row: the fixed order after the clip

Source: `claude/project-thread-20muvq:specs/022-unified-brain-arc/evidence/g10-posed-reader-band-DESIGN-1207.md`, lines 131,140 (commit 59a8d09aa).

````text
  clipped count.
- Q4, the order, fixed now (D1 stays fixed throughout):
  1. Centre the thin step: +1 on the target and a matching -1 shared over the other labels (-1/(n-1) each). It is
     a NEW rule version `label_margin_v2`, with its own pre-data intents, a dev run on the spent seeds under the
     band, then fresh seeds. Trigger, by dated amendment: L2's measured drift (sum |w| about +0.21 per epoch per
     moving neuron, max |w| 0.37 -> 4.93-5.69 by 200, PR 57 02e57627).
  2. If centring also fails, SOLVED-THIN is accepted and labelled as a code finding: "twin's near pairs cannot
     carry D1 in band". It goes to the encoder/readout rows, with the cost stated.
  3. No reader-specific w_max (B's stricter form). A bound chosen so that L1 passes would be tuning, and it would
     break the one shared w_max that branch K certifies against.
````

## Reader thread: requirements R1 to R7

Source: `origin/claude/t131-machine-rows-1209:docs/handoff/readout-encoding/READOUT-ENCODING-DESIGN-DRAFT-1205.md`, lines 132,150 (commit 3fcbafc00).

````text

Each is written so a test can fail it.

- **R1 Every line readable.** For every line there is an input on which that line's weight changes the drive by more
  than float noise. Red today: a firing line's kernel is about 6e-13.
- **R2 The read window grows with width.** The number of lines carrying 95% of the winning drive grows in proportion
  to the active count. Red today: 12-13 at 256, 1,024 and 2,048.
- **R3 No answer depends on line numbering.** Stated generally so it can extend to the text and chat learners:
  *relabel the input lines in any order, carrying each line's weight with it, and every drive is unchanged, exactly.*
  Two consequences: lines with equal input get equal spike times, and a line with no input emits no spike (an empty
  slot stays empty; it is never filled from silent lines). Red today: permuting lines changes the drives.
- **R4 Neutral under widening.** Adding lines with weight 0 leaves every existing drive byte-identical, whatever the
  new lines carry. Red today: PR 30's rules L and K.
- **R5 The local three-factor rule is kept.** `w[i] += lr * d * e[i]`, eligibility from the pre spike and the post
  spike of that synapse alone, reward as the third factor. No gradient, no least squares.
- **R6 Cost follows spikes.** Work per read and per deposit is proportional to the number of input spikes, and it can
  be vectorised. Red today: a sort over n plus a loop over n per neuron, to read about 24 lines.
- **R7 Never forget at the switch** (hard, from Luan's goal). A learner that solved a problem keeps answering it
  byte-identically after any encoding is added, made default or retired as a birth option.
````

## Reader thread: contest arms, with the ridge ceiling

Source: `origin/claude/t131-machine-rows-1209:docs/handoff/readout-encoding/CONTEST-TEXT-DRAFT-1205.md`, lines 77,86 (commit 3fcbafc00).

````text
- **R**: today's reader, `SpikingInteractionLearner(labels, n, seed=s)` (t_post = n, tau 8). The planted red for T1,
  T3, T5, T6.
- **A**: the rank code with tau = n/32, run ONLY at 256 as the identity check T0.
- **E.S1, E.S2**: event code under each scale option.
- **Eb.S1, Eb.S2**: event code plus the bias line under each scale option.
- **RIDGE** (not a candidate): a ridge fit on the fired mask, fixed strength 1.0, with an intercept that is not
  penalised, targets +1 / -1, fit on the train items. The ceiling reference for T3 and the report cell.
- **VOTE** (not a candidate, report-only): the vote of the planted block with its known polarity (count of active
  polarity-A lines minus active polarity-B lines; a tie counts as wrong). Printed beside RIDGE so a VOID can be told
  apart: planted data too weak, or the ceiling reader at fault.
````

## Join design: options J1 to J3

Source: `claude/project-thread-20muvq:docs/handoff/JOIN-CALLER-DESIGN-1205.md`, lines 154,176 (commit 59a8d09aa).

````text
the unit is judged on the posed feed path and what joins is a new random pool unit with its id. The judged object is
not the saved object. That is not the engine the 2026-12-05 admission ruling describes ("grown = entered the active
network"), so r2 does not defend it.

Options:

- **J1, as built.** The join grows N by one fresh unit per surviving grown unit. Honest name: survival-paced pool
  growth. It carries nothing the unit learned.
- **J2, inheriting join.** Unit N keeps what was judged: its input is the grown unit's own learned drive (its 52-code
  latency drive, B3 / C4 (c)), its output is its feed column turned into recurrent out-edges (A1 in
  G3-FEED-DESIGN-OPTIONS-1204.md), and the join row stores the old source of every entry it re-points, so a leave
  can give them back. Cost: `KernelLsmPool` must carry out-edges beyond the fixed-k per-post table (A1's stated
  need; a recurrent_pool.py change, size M).
- **J3, no join.** Surviving fed units stay feed-only for good; the seam is deleted under its own EXEMPT retire
  clause ("otherwise the seam is DELETED"). This is what G3's fed arm measures today.

**Recommendation: no live join before a deciding A/B, J2 vs J3** (feed-only kept) at matched unit count, on build
or dev seeds only, under its own short pre-registration (answers C's point 5). J1 is not a candidate, because it
judges one object and saves another. If J2 does not beat J3, the seam is deleted (P8: no reachable red, no
criterion; P2: one mechanism survives). Either way the feed has to reach THE reservoir first: today no grown
unit drives `Brain.reservoir` at all. That wiring belongs to the posed-door retirement (steps 6-8 thread, F32).

### R1. Leaving after a join (C point 1, D point 1)
````

## Join design: r3 decided

Source: `claude/project-thread-20muvq:docs/handoff/JOIN-CALLER-DESIGN-1205.md`, lines 237,246 (commit 59a8d09aa).

````text
## r3, 2026-12-05: DECIDED (reviewers C and D, two rounds, each argued the other's side)

Reviewer-level decision under Luan's standing debate rule of 2026-12-05 08:39Z (reported to Luan after). Joint text as
relayed by the coordinator at 08:57Z; it supersedes the recommendations above where they differ.

1. **Join point.** A fed unit joins at the first sleep review that keeps it. tasks.md:258 T117a's "on admission"
   gets a dated amendment citing this record.
2. **Leaving exists.** An append-only "leave" row applies a reversible mask. The join row journals the prior source
   of every re-pointed entry (about k values); a leave restores them, following the chain when later joins re-pointed
   the same entry. A red shows that join then leave restores the earlier pool fingerprint. N never shrinks until a
````

## Join design: r6, the named gap with the wiring rules

Source: `claude/project-thread-20muvq:docs/handoff/JOIN-CALLER-DESIGN-1205.md`, lines 314,323 (commit 59a8d09aa).

````text
## r6, 2026-12-05 09:12Z: option (c) row built; a named gap with P4d's wiring rules

- `feed_readout.inherited_encoder_row(unit, pool)` builds option (c): the unit's 52 input weights zero-padded to 64
  and scaled to the born encoder rows' mean L2 norm (`rescale_rows` to `mean_row_norm` over rows of units that did not
  join; fixed, never tuned). A unit with no input is REFUSED. Fixture red in tests/test_join_leave.py. It is a
  candidate value for the contrast's V-R, not wired into any live path.
- **Named gap (reviewer C, read of the G5 Part C draft, relayed 09:11Z): P4d says wiring follows rules (layer target,
  distance, shared partners), but `KernelLsmPool.draw_join` draws a uniform random row with a sign and no layer.** The
  join design as built and decided does not meet that owner decision. The draw is not changed here: changing it needs
  its own debated design. The coordinator reports the gap to Luan.
````

## Sleep install design: sections 1 to 5

Source: `673d69ebd:specs/022-unified-brain-arc/evidence/posed-sleep-install-DESIGN-1207.md`, lines 1,62 (commit 673d69ebd).

````text
# Posed reader: sleep consolidation that installs the certificate's separator (step 3)

Dated 2026-12-07. Design r0, NOT BUILT, design only. Author: G3 thread (PR 23). A asked for it in parallel
with the PA-I dev gate (21:04Z, relayed). B's five conditions are in `posed-reader-pa1-DESIGN-1207.md`
sec 6. B records this as the losing option. It goes to Luan **framed as a choice**, never built without
both reviewers and Luan's yes.

## 1. Why

Step 0 (PA-I design sec 1) installed the certificate's separator into a reader copy at dev seed 0. The
held read was 8/8 right, 8/8 ahead by D1, min lead 0.37719 and max |w| 4.0. So for that problem the answer
weights exist and the online rules do not find them within the cap (bound about 41,800 steps against
3,200). The fallback is the brain's own sleep. It consolidates by **installing** the separator the
certificate already computed, instead of learning it. That is not learning, and it is labelled so
everywhere.

## 2. When it fires (all must hold, judged at sleep, per posed actor)

1. The reader is unsolved (`reader.solved is None`). Plain actors only: a composite is refused by name
   (`CONSOLIDATE_COMPOSITE`) until designed.
2. The learned path was tried first. The reader's teach count has reached its bind row's `teach_cap`
   (the POSED_TEACH_CAP state; Q1).
3. A fresh certificate on the current state, with the exact code kind **SEPARABLE_IN_CONE**:
   - after the perturbation reads (`sensitivity_split` all SEPARABLE_IN_CONE, and the 4-ulp
     `at_resolution` read not a CAPACITY kind);
   - margin >= T (= max(D1, floor));
   - separator max |w| <= w_max (the canonical band).
   **CAPACITY_IN_BAND, CAPACITY_AT_RESOLUTION, CAPACITY_IN_CONE, UNRESOLVED and every other kind never
   install**, each by a red.
4. A digest check: the certificate's digests (fork, units, feed, afferents, encoding) equal the current
   state. A stale certificate is refused.
5. Budget: one certificate per unsolved reader per night, up to a per-night cap. A reader over the budget
   stays unsolved, counted (`consolidate_over_budget`).

## 3. What it writes

- Only that reader's neuron weights, set to the separator rows. The rows pass through the band: they are
  already <= w_max (condition 3), and the ratchet check is asserted, not applied.
- No unit, feed, port row, other reader or population state is touched.
- **Staged and guarded** (as step 3 of the composite port does). The install is applied on a staged copy,
  and these are judged before commit:
  (a) the installing reader's held read on the staged copy: 8/8 right and ahead by D1, in band. Otherwise
      it is refused and counted (`consolidate_read_failed`). This is a guard against a certificate that does
      not reach the real read.
  (b) every other posed actor's held_out.v1 record is byte-equal on the staged copy (the same platform
      key; an unknown key is unread and refuses).
  (c) the composite probe (`_g9_composite_probe`) is unchanged for every composite that names this
      problem as a part.
  Any failure refuses the whole install. Nothing is written, and the reader stays unsolved.
- The reader's later solve row carries `provenance: "certificate-installed, not learned"`. That label rides
  in every report row that names the problem.

## 4. Journal and replay

- A new posed op `consolidate`, appended through the one posed door, holds:
  - `problem_id`;
  - the installed rows (exact floats);
  - the certificate record (kind, margin, T, digests, `sensitivity_split`, `at_resolution`);
  - the staged guard results;
  - the night id.
- Replay **applies the recorded rows and never re-solves**. It checks the recorded digests against the
  replayed state and refuses by name on a mismatch.
````

## Census of unbuilt engine parts (project library file `census/UNBUILT-ENGINE-PARTS-1206.md`, whole file)

````text
# SNDL Engine: unbuilt parts with no running owner (census, 2026-12-06 ~08:20Z)

Read against: open draft PRs 14-50, docs/handoff/ENGINE-BATTERY-OWED.md (PR 21, s4), design-rows ARC8-ROW-ORDER v15
(claude/design-rows-docs-1205), specs/022 tasks.md on the landing branch (PR 18), project memory (rulings-4 06:38-06:46Z).
Excluded (running owners): G10/RSI (28/44), G3 + fork + one-grower (23), steps 6-8 + G2 + door (18/19/50), readout (46),
join caller (31), D3 (34/49), G5 (25/40), G6 (24/26), GAP5 (18/39), journal piece 2 + piece 3 (22/42), widening (17),
CI-IN/CI1/AGN 640/G9 re-cut (14/29), G4 (36), Phase B (33).
Nothing here was built, run or pushed.

## Ready or nearly ready

1. R2 sleep replay test (T103). OPEN in tasks.md; blocks G6's deciding read, so blocks G9 (row order item 7: "[OWNER]
   priority"). Code (hydration, M1-M4 dispositions r2-m1-dispositions-1123) is on the landing branch; owed per
   evidence/r2-typed-replay-hydration.md D3: instrument re-review at b311e78d, K1g dev-seed run 15000-15007, counted seeds
   15010-15067. claude/r2-instr-fix-1029 and claude/circadian-p4b-1029 (clock flushed first, needed for K1g chronology)
   are NOT ancestors of the landing head. Base: PR 18. Cloud: reconcile owed list + rebase/merge the two branches + review.
   Machine: the seed runs (heavy-run lock). No live brain.
2. Grown output weight bound (+ G3 band_margin report). Owed rows from 06:38Z/07:26Z: grown outputs have no magnitude
   bound (11-72 vs w_max 4.0); band_margin is the precondition for any margin/deficit claim (RSI N-B). Nominal owner G3
   (+ steps 6-8), not started. Design text now in cloud; code after the fork merge is pushed on PR 23. Switching on a live
   learning change = Luan.
3. Fork first-live-use guards: retention read over every solved actor (gap ii, ~40-60 lines + 3 reds), out-of-trial
   deposit guard (gap iii; same hazard as SOLVED-SYNC-GATE, build needs Luan's yes (c)), on-demand seeded-hash projection
   row (binding-schema change + migration rule + read-only count on a lake copy). Nominal owner G3, not started. Base PR 23
   after fork merge push. Lake-copy count = Luan's machine + Luan's go (shares the copy asked in (b)/(d)).

## Blocked, can be prepared

4. Default-path restatements (row order 1a): D11, D4, D5/D5-PRE, D6, D3 owe append-only default-path restatements since
   D14 landed; none found. D4/D5/D6/D11 ticket texts are NOT on the design-rows branch (only D2,D3,D7-D13,DORM-RB):
   need copying from Luan's machine (lanes/tickets/DESIGN-ROWS-1106). D3's own goes to the D3 thread.
5. Step 3 reopen, G1C-NEW carried-vs-settled (frozen v26; paused Dec 2 by Luan until input widening). Instruments on
   claude/g1c-new-build (Nov 10). Waits on the widening pilot cell (PR 17). Prep: port instruments onto the CI line,
   re-check the planted-leak reach through the widened input.
6. R1 (T102) owed runs (PR 27; G5 cloud thread finished): dev audit 14000-14003, design re-take 14901-14903, two W_live
   seeds on D:, deciding 14100-14107; plus "unrestored boot re-forms boot 1" check after B8 (PR 32). Machine only.
7. G5 Part D2 (return path) + Part C build, and the D10 re-land inside G5 (PR 37 designs pre-data; G5 thread finished).
   Needs G3's feed (a solved posed population) and the D10 Path X/Y ruling.
8. Lake-access annealing T105 -> T106 (FR-040; off the G9 chain). T105 prereg r3.6 on claude/t105-anneal-prereg-1205:
   freeze blocked until T106 enumerates the search space. Cloud. T107 needs T073/T074.

## Later or Luan's to prioritise

9. CI2 (bounded growth / prune half of CI1): after CI1 data, G3, G6.
10. Brain.tick single-thread ownership row (D14 A4.3): "[OWNER] priority"; touches brain.py.
11. CI-REPAIR: GitHub CI not run since 2026-08-20; re-enabling the workflow = Luan.
12. EAR-CLEAN -> E2-PORT, E3: parallel lanes, not engine-done; Luan's priority call.

````

## G9 campaign draft (re-cut), pool width lines

Source: `origin/claude/g9-recut-1205`, the re-cut draft as read on 2026-12-10 (scratch copy), lines matching the width rule.

````text
536:| R-WIDTH-FOLLOWS-N | a width check passes on a pool whose N differs from the width it checks | one `join_fed_unit` on the pool, then a 256-wide feed column |
545:the checks read N from the pool, and R-WIDTH-FOLLOWS-N is their red. The code change belongs to the thread that owns
567:16. The width checks of R1.4 read N from `Brain.reservoir`, with R-WIDTH-FOLLOWS-N firing.
592:- **Width after growth (B2).** R-WIDTH-FOLLOWS-N reads N from the per-episode copy, not the live pool. A readout saved
594:  is part of R-WIDTH-FOLLOWS-N's planted case. **R-REBUILD-RECORD extended:** after one `join_fed_unit`, the
635:  truncation, transposition) is refused by name, and R-WIDTH-FOLLOWS-N's planted case checks both.
659:  R-WIDTH-FOLLOWS-N's planted case touches all three. Owed to the same build threads as item 22 (section 6 item 16).
698:### R1.12 Join timing settled (PR 31: a join happens at the first sleep review that keeps the unit)
717:### R1.14 No wake-tick feed for grown units (reviewers C and D, confirmed 2026-12-05)
````

## G9 campaign draft (re-cut): R1.17, one-turn posed problems hide recurrence

Source: `origin/claude/g9-recut-1205:specs/022-unified-brain-arc/evidence/g9-campaign-prereg-DRAFT.md`, lines 747,770 (commit 20a6612ae).

````text
### R1.17 One-turn posed problems make the reservoir's recurrence invisible (reviewers C and D, 2026-12-05; pre-data)

**Fact (C and D read the episode construction, the reset and per-turn call, and the config; the fixture below is the reporting thread's, not re-run by them).** Every pinned one-turn posed problem (c1d, ac1d, ii.xor, ii.twin;
`taught_problems._episode` builds a combo episode as ONE probe turn) resets the fork's carriers and calls
`pool_features` once per turn (`readout/posed_problem.py` about :684-705); the pool config is TUNED with T_in = 1 and
every pool synapse has delay 1. The pool runs one tick from rest and no recurrent synapse delivers before the read.
On those problems the reservoir is a fixed random threshold layer over the encoder. Fixture: 0 of 8,192 born feature
cells changed across 12 join configurations; a two-turn sequence without reset shows changes. The i.* and U families
are three turns.

**What changes in G9.**
- **R1's "RESET means ... test the pool's STRUCTURE" is narrowed:** on a one-turn problem the readable structure is the
  input map only (encoder rows, thresholds, and a joined unit's own encoder row as a new feature cell). Recurrent wiring
  is NOT readable there.
- **Structural-null legs.** Any arm or leg whose difference from A0 lies only in the reservoir's recurrent wiring is a
  structural null on one-turn problems: A8 (rule-grown vs imposed vs random wiring) where the wiring is inside the pool,
  A6/A7 where grown units differ only in their recurrent attachment, and section 3.3's drift reads of pool structure.
  Since R1.16 leaves c1d (one turn) as the only growable posed problem, each such leg either (a) moves to a three-turn
  family (i.* or U), named in its own dated pre-data line, or (b) is declared NOT READ on c1d in that line. Silence is
  not allowed: an unlined leg on c1d VOIDs that contrast. A1 (reservoir removed) and A2 (feed neutered) change the
  one-tick input map and stay readable on c1d.
- **New red R-RECURRENT-VISIBLE** (added to 3.4): before a leg reads recurrent structure on a problem, a planted
  recurrent-only change (one join, wiring only) must move at least one feature cell on that problem's episode. Planted
  case for its red: the same change on a one-turn c1d episode must move none (the fixture's 0 of 8,192).
````

## G9 campaign draft (re-cut): R1.21, the hold behind the reader row

Source: `origin/claude/g9-recut-1205:specs/022-unified-brain-arc/evidence/g9-campaign-prereg-DRAFT.md`, lines 817,828 (commit 20a6612ae).

````text
### R1.21 HOLD, dated 2026-12-05: G9 waits on the posed-problem readout row (reviewers C and D, reversible)

Finding (PR 33 `claude/project-thread-mk8trc` at cd4a1ec5, `docs/handoff/phase-b/widening/RESULT-1205.md`): the
rank-coded learner that reads the reservoir for posed problems gets binary features, so its rank code is almost all
ties broken by index. 12-13 lines carry 95% of the drive after teaching at 256, 1,024 and 2,048 inputs alike (the
highest-index silent units); zeroing weights outside the last 32 ranks changes 0-3 answers of 200. A wider pool cannot
help this readout as configured.
- **G9 does not freeze and spends no confirmatory seed** until the new readout-encoding row ("Redesign how posed
  problems read the reservoir") decides. Its decision reaches G9 only through a dated amendment of these pins (R1.1-R1.20,
  especially R1.4's width rule, R1.17-R1.19's recurrence legs and R1.18's widening law).
- **The c1d population dev check (seeds 9960, 9961) still runs**, and its record carries: *"a problem may be unsolved
  because of the read window, so units grown to fix it may be fixing the reader."*
````

## G9 campaign draft (re-cut): R1.22, the recurrence census ruling and its folds

Source: `origin/claude/g9-recut-1205:specs/022-unified-brain-arc/evidence/g9-campaign-prereg-DRAFT.md`, lines 830,856 (commit 20a6612ae).

````text
### R1.22 Recurrence census ruling, dated 2026-12-05 (reviewers C and D; doc only, nothing run)

Finding (PR 31 at 063b6f3e, posed code 9ae29fd4, seeds 100-107, read by C and D): the reservoir's recurrent wiring
cannot affect any one-turn posed problem as built. ii.xor, ii.twin, aii, c1d and ac1d are BLIND on 8 of 8 seeds,
because the read is the first tick after a reset. On the three-turn problems (i.*, U, U_S) recurrence reaches the read
lines; whether it changes their answers is NOT YET MEASURED, since no learner solved them.
- **A reservoir-crediting arm counts only on a problem labelled REACHES ANSWERS.** So G9 needs at least one multi-turn
  problem with that label before any reservoir-crediting arm can be read.
- **Any leg that needs recurrence or a join to change a one-turn posed answer is NOT YET REACHABLE** and says so in
  the claim sentence (R1.19), beside the legs already NOT READ under R1.20.
- **Second dependency:** the T131 contest showed part of the "needs growth" diagnosis on c1d and i.S0C1 may come from
  the old reader's 13-line window. The c1d eligibility screen is rerun under whichever reader R1.21's readout row
  adopts, and the 9960/9961 dev check record carries R1.21's read-window caveat until then.

**R1.22 folds (reviewers C and D confirmed 0e44ac9b, dated 2026-12-05; doc only):**
1. **"Reservoir-crediting arm" means an arm whose contrast is the recurrent wiring, a join or leave, or carried
   state.** An arm that removes or swaps the whole pool still changes one-turn answers, because on the first tick the
   pool is a feed-forward projection. Such an arm stays readable on one-turn problems, but its claim sentence credits
   the projection, not the recurrence.
2. **NOT YET REACHABLE is a structural not-read.** It carries no null record and deletes nothing (P8's deletion on a
   null does not apply). It re-opens when the read-length row lands or when the three-turn answers are re-read with a
   solved learner.
3. **The BLIND / REACHES labels are bound to the posed reader at 9ae29fd4 and to one-tick reset reads.** Any change to
   the reader, the read length or the carry reopens them. The pinning red is PR 31's
   `test_held_by_structure_is_pinned_to_one_turn_one_tick_reset_reads`.
4. **NOT YET REACHABLE covers reservoir and join legs only.** A leg where a grown unit reaches the owner through its
   feed or return port is outside this census and keeps its own status under R1.20.
````

## Sleep install design: sections 5 to 7 (dormant, reds, scale line)

Source: `673d69ebd:specs/022-unified-brain-arc/evidence/posed-sleep-install-DESIGN-1207.md`, lines 67,98 (commit 673d69ebd).

````text
## 5. Dormant

- `CONSOLIDATE_LIVE`: no live caller, and the live home refuses the op by name. Turning it on is Luan's
  choice, put to Luan as a choice: the brain may install what its certificate proves, labelled "not
  learned", or keep only learned solutions.
- It needs no PR 59 pinned function. The install writes `neuron.w` through a new unpinned helper. The
  guard uses `held_output_record` and `_g9_composite_probe`, which are read-only uses of pinned functions.

## 6. Reds (own commit, before any build)

1. Fires: an unsolved reader at its cap with a SEPARABLE_IN_CONE certificate, margin >= T and in band, is
   installed. Its held read is 8/8 ahead.
2. Never fires: one fixture per kind (CAPACITY_IN_BAND, CAPACITY_AT_RESOLUTION, CAPACITY_IN_CONE,
   UNRESOLVED); a perturbation split; margin < T; separator over band; a solved reader; below the cap; a
   composite.
3. Others guarded: a planted change to another actor's held output makes the staged guard refuse.
   Nothing is written.
4. A planted composite-probe change refuses.
5. Journal: replay in a fresh process gives byte-equal reader weights without calling the certificate (a
   raising certificate survives replay). An older build refuses the op.
6. Stale: a digest mismatch at replay refuses by name.
7. Budget: an over-budget reader stays unsolved and is counted.
8. Label: the solve row and the report rows carry "certificate-installed, not learned".
9. Dormant: the live home refuses (CONSOLIDATE_LIVE).

## 7. Scale line

There is one certificate LP per unsolved, capped reader per night. The dev seed 0 certificate is a
SEPARABLE_IN_CONE read with a 14-read sensitivity split; its seconds are recorded in the PR 58 rows. With
millions of problems the per-night cap bounds the cost, and the rest wait for a later night. The certificate
size grows with labels x lines; the n_in = 256 reader's LP is small. At 2,048 lines it is owed a timing row
before any live use.
````

## G3 pre-registration (frozen on main by commit 1d99ff461; the file's title still reads 'not frozen'): 2.4, the trigger

Source: `origin/main:specs/022-unified-brain-arc/evidence/g3-growth-loop.md`, lines 166,191 (commit 6380fd807).

````text
### 2.4 The trigger: a three-way diagnosis matched to the learner's argmax

Over the problem's taught items, on the learner's CURRENT code (frozen segment + grown segment):
- **k** = the number of taught items whose full current code equals another item's code under a different label (the
  contradiction count). **[Reading of the plan's "k = 0 on clean data"; a session call, owner question O1.]**
- **k > 0, and k = 0 once each item's code is augmented with its explicit episode history** (G2(i)'s explicit-history
  control) -> a STATE deficit: candidates are memory kinds from `growth/neuron_zoo.py` (ALIF, autapse).
- **k > 0 with history too** -> a DATA diagnosis: no growth; the problem is reported "contradictory" and kept OPEN for
  new teaching.
- **Same pass (D-G2-5):** the capacity certificate also runs on the history-augmented code, so a cell needing both
  (G2's S1C1) reads STATE AND CAPACITY and licenses both candidate kinds; no second pass after memory growth.
- **k = 0 and a Farkas witness** -> a CAPACITY deficit, growth licensed. The witness is multipliers lambda >= 0 (sum > 0)
  over the multiclass constraints `w_y.phi_i - w_c.phi_i >= 1` (all c != y_i) whose combination vanishes on the
  (synapse, latency) one-hot lift. Checked independently of the LP that found it, in exact `Fraction` arithmetic. A
  lift witness implies inseparability for ANY PSP kernel (the PSP code is a linear map of the lift), so it is sound;
  when the lift admits no witness the certificate does not fire (conservative).
- **k = 0 and a separating witness** -> NOT a capacity deficit: a weight setting that reads every taught item right
  through the real `route_text` (G2's witness pattern). The certificate-gated loop uses this direction to stop growing.
- **k = 0, no lift witness AND no verified real-reader separator -> UNRESOLVED (Codex b1 G3 #8).** The certificate is
  conservative (no lift witness does not imply a separator exists for the fixed PSP projection), so this branch is
  registered explicitly: growth is NOT licensed, the loop attempts without growth under the attempt cap (2.6, A_max),
  and on reaching it persists the terminal state UNRESOLVED in the ledger (never solved, problem kept OPEN).
- **Every no-growth path is finite and persisted.** DATA ("contradictory": no attempts, OPEN); separating witness
  (attempts without growth, cap -> LEARNING-RULE DEFICIT); UNRESOLVED (attempts without growth, cap -> UNRESOLVED).
  Each terminal state is a ledger row; none reports solved.

````

## G3 pre-registration: 2.6, the loop, its two arms, the attempt cap and the budget

Source: `origin/main:specs/022-unified-brain-arc/evidence/g3-growth-loop.md`, lines 219,247 (commit 6380fd807).

````text
### 2.6 The loop and the budget pause (owner 2026-09-25)

Grow one batch -> freeze growth -> attempt (teach the problem's items, learning ON, matched exposure E per attempt)
-> test `solved` on validation -> solved: stop, record the spend; unsolved: grow again, until the budget.
- **The attempt (G2's values, D-G2-7).** E = 400 epochs of the problem's `teaching_sequence` (G2's one value for every
  problem and arm, a projection there), validation read at every epoch end with learning OFF (G2's B12: a validation
  leaves the learner byte-identical, so reading it often changes nothing). An attempt SOLVES under G2's own definition:
  `solved` at each of STABLE = 10 consecutive epoch-end validation reads; it ends early at the first such run, otherwise
  at E. Growth granularity is set by the batch, not by E.
- **Two loop arms.** LITERAL (grow after every unsolved attempt; the owner's rule) and CERTIFICATE-GATED (grow only while
  the capacity certificate still fires on the augmented code; otherwise attempt again without growth). L2's
  grow-on-plateau null (`evidence/l2-grow-on-plateau.md` 6.5) is disclosed: a literal-loop gain the presized twin
  matches is L2's null again, not a growth gain. G3 does NOT discharge L2's re-proposal debt.
- **Lead read 2026-10-03 -- D3, the attempt cap.** Units are not the only spend: the
  certificate-gated loop, finding a SEPARATING witness, attempts again without growth, and with no cap it would
  re-attempt for ever if the learner's rule cannot reach a separator that exists. Registered: at most A_max = 3
  consecutive no-growth attempts per budget (each a full attempt of E epochs with G2's stable-10 early end). Reaching
  A_max stops the loop with the state LEARNING-RULE DEFICIT: never reported solved, growth not resumed by it, the problem
  kept OPEN, the ledger recording attempts and the witness. The same cap binds the UNRESOLVED branch (2.4), whose
  terminal state is UNRESOLVED. The literal loop never attempts without growth, so the cap binds the gated arm only.
  A_max = 3 is a session call fixed now (matched to K = 3 budgets), disclosed. Its red is C18.
- **Budget: G3 owns the MECHANISM, G2's Problem record owns the VALUES (P2, D-G2-2).** A problem's growth spend (units
  admitted, plus candidate evaluations reported beside it) is capped at `beta * median(spend of SOLVED problems with
  POSITIVE spend)` from a persisted running baseline (P1). A paused problem never enters the baseline (it spends up to
  its budget, D5) and neither does a zero-spend solve (task A solves without growth; counting it would collapse B's budget
  to 0 -- G2's refutation). Values as G2 registers them: first problem (no baseline) = the frozen code's width, 52
  units (spend / n_in = 1, P1 case (a)) [O3]; `beta` **[PROJECTION; fixed on dev seeds]**. At problem open the ledger
  asserts budget >= N_codes (the distinct taught codes: 4 for (ii), 8 for (i), 8 with history), so a pause never
  starves a problem below the size at which a memorizing solution exists.
````

## tasks.md on main: T129, the paused step 3 re-cut

Source: `origin/main:specs/022-unified-brain-arc/tasks.md`, lines 270,270 (commit 6380fd807).

````text
- [ ] T129 [G1C-NEW] 2026-12-02 step 3 re-cut for the brain as built (owner, verbatim: "Re-cut the test for the brain as built"): PREREG-NEW v26 (lanes/tickets/G1C-RETEST, frozen sha256 555fe10d) on the CI-IN stream through the pinned seed-9300 encoder into the live pool (T_in 1, lambda 0.9). Built: instruments/pool_ir.py re-pinned to v26 0a item 4; instruments/g1c_real_pool.py (Carried / Settled / NoRec arms, real-pool POOL-IR zero-start + warmed, ENCODER-IR, section 6 reds (i) and (ii)). Owed: red (a) draw (TAG 222) on the pinned harness, the A-section with both acks, the SD pilot, then the readings and ONE terminal record. Honest prior (0a item 6): a null is expected; it is recorded with its scale and owes one 10x re-test before any deletion. PAUSED 2026-12-02 (owner, verbatim: "Pause step 3 and go to step 4"): red (a)'s planted look-ahead reads NOT MET through the ENC input map (TAG 232, n 26, t 0.270 on 0284f12e) while a category-carrying drive reads MET (t 106.07), so the miss is pin-caused (0a item 2: the encoder output does not carry 1b's raw-frame category) and v26 is not run as written (lanes/tickets/G1C-RETEST/FINDING-LOOKAHEAD-1202.md). No registered datum was read. Re-open after the reservoir / encoder input-widening row, with a new version. OPEN (paused).
````
