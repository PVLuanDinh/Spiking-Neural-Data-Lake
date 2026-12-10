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
