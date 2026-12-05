# DRAFT -- a selective taught readout: measurement rule, research, options (G4 Part D thread, 2026-12-05)

Status: DRAFT for reviewers A and B. No engine code changes. Evidence that raised it: G4 Part D's dilution sweep
(specs/022-unified-brain-arc/evidence/g4-part-d-amendment-DRAFT-1205.md, RECORD 10:10Z): with the two solving units
present, G3's taught learner (canonical incumbent, plasticity stack OFF) solved c1d on 8/8 seeds alone, 6/8 beside 8
random units, 5/8 beside 26, 0/8 beside 52, 2/8 beside 104. Rates with 95 % Wilson intervals: 6/8 = 0.75 [0.41, 0.93],
5/8 = 0.63 [0.31, 0.86], 0/8 = 0 [0, 0.32]. 6/8 at D = 8 misses the 7/8 bar by one seed; "any dilution breaks it" is
NOT measured. Every number is stack-off and provisional until re-read on G2's repaired stack.

## 1. Step 2 measurement -- rule written before any run (pre-data)

Question: does the real loop's own selection remove the dilution, and is the failure dilution or starting state?

- Problem c1d; canonical incumbent, stack OFF (G3's C16 condition); one attempt of E = 400; G3's ArmLearner with
  allowed_block (10400, 10600). Seeds: random-decoy block 10446-10469 (board line 64; D = 26: 10446-10453, D = 52:
  10454-10461, D = 104: 10462-10469) runs P0, R, RS; loop-produced block 10470-10493 (own claim; D = 26: 10470-10477,
  D = 52: 10478-10485, D = 104: 10486-10493) runs P0, L, LS. Within a block the cells of a seed are paired by seed.
- Cells, per seed:
  - **P0**: the two witnesses alone (the seed's own start-state control).
  - **R**: witnesses + D random expressible decoys (r6 rule), no selection. Labelled "random decoys".
  - **RS**: R's 2 + D units after the loop's selection rule, top m = 9 kept (G3's batch).
  - **L**: witnesses + D candidates the loop itself produces (G3's `targeted_source` with k = 1: trace-trained
    against the bare learner's current residual, nothing selected), no selection. Labelled "loop-produced".
  - **LS**: L's 2 + D units after the same selection, top 9 kept.
  - The selection rule is the loop's: Eq. 6 contribution on the validation presentations against the learner's
    current residual (`targeted_source`'s score), ties to the lower unit_id. The witnesses' ranks are recorded.
- Readings (per D and per decoy source):
  - **Selection dissolves dilution** at D iff its S cell (RS or LS) solves >= 7 of 8.
  - **Dilution vs starting state:** seeds where P0 solves and R (or L) does not count as DILUTION; seeds where P0 also
    fails count as START STATE. Reported as counts; no contrast is read.
  - Rates reported with 95 % Wilson intervals. Nothing here decides T2, a G3 arm, or a design; it informs the note.
- Disclosed before the run: a units-only smoke (no teaching, no read) on G3's exposed dev seed 9000 checked that the
  loop-produced candidates and the selection run (26 candidates in 2.2 s; witnesses ranked 7th and 8th of 28). The
  learner's starting state is not reset or restarted in any cell (restarts would count against G3's attempt cap).
- Not answered here, named: (B) "real admitted units that failed to help" from a full GrowthLoop run, and the loop's
  sleep-time prune, need G3's loop on a problem the incumbent cannot solve; L is the nearest cell the cloud can run
  now. G2's repaired stack: every number is re-read after it lands.

## 2. RECORD -- step 2 measurement (run at head 6ccd8598, 2026-12-05)

Rows: specs/022-unified-brain-arc/evidence/g4-part-d/selection-random-1205.jsonl and selection-loop-1205.jsonl
(72 rows each, one per seed x cell). Solved of 8, 95 % Wilson interval, seeds in order (S solved, U not):

| D | P0 | R (random, no selection) | RS (random, top 9) | P0 | L (loop-produced, no selection) | LS (loop, top 9) |
|---|---|---|---|---|---|---|
| 26 | 8/8 [0.68, 1] | 7/8 [0.53, 0.98] SUSSSSSS | 5/8 [0.31, 0.86] SUSUSUSS | 8/8 | 8/8 [0.68, 1] | 8/8 [0.68, 1] |
| 52 | 8/8 | 1/8 [0.02, 0.47] SUUUUUUU | 3/8 [0.14, 0.69] SUUUSUSU | 8/8 | 8/8 [0.68, 1] | 4/8 [0.22, 0.78] USSSUUSU |
| 104 | 8/8 | 1/8 [0.02, 0.47] SUUUUUUU | 2/8 [0.07, 0.59] UUSUUUUS | 8/8 | 8/8 [0.68, 1] | 2/8 [0.07, 0.59] SUUUSUUU |

Readings under section 1's rule:
- **Dilution vs starting state:** P0 solved 8/8 at every D in both blocks, so every R failure (1 + 7 + 7 = 15
  seed-cells) counts as DILUTION and none as START STATE.
- **Selection dissolves dilution:** RS reaches 7/8 at no D; LS reaches it only at D = 26, where L was not diluted
  anyway. So the loop's selection rule does NOT dissolve dilution at D = 52 or 104, in either block.
- **Why selection fails (recorded witness ranks):** both witnesses were inside the top 9 on 3/8 RS seeds at D = 26
  and 0/16 at D = 52 and 104; on LS, 8/8, 3/8 and 2/8. Every S seed with both witnesses kept solved (3/3 RS,
  13/13 LS); with a witness dropped, 8/32 solved (RS 7/21, LS 1/11). The c1d witnesses (an OR unit and an AND unit) are useful jointly;
  ranked one at a time against the residual, other units outscore them and the top 9 drops them.
- **Loop-produced candidates do not dilute, but read with care (post-hoc diagnostic, not part of the rule, units only,
  no teaching):** on seeds 10470 (D = 26) and 10486 (D = 104), 14/26 and 59/104 loop-produced candidates are silent
  on every validation presentation and the rest give only 6 and 9 distinct responses (random decoys on 10446 and
  10462: 2 and 3 silent, 25 and 89 distinct). So "L is not diluted" mostly means the loop produced few distinct
  active units, not that it produced useful ones. It also explains the adjacent witness ranks on LS: copies of one
  response tie and fill the top 9. This links to the known duplicate-unit finding (NGSNN reseeded with the same seed
  each refit; own fix row after CI1).
- What this is: stack off, c1d only, one attempt of E = 400, 8 seeds a cell. It is NOT a G3 arm reading, does not
  touch T2, and is re-read after G2's repair. Effects of this size at n = 8 have wide intervals; read the direction,
  not the floor.

## 3. Research round (sources)

- Cascade-correlation (Fahlman & Lebiere 1990): a pool of candidates is trained against the current residual, ONE is
  installed, its input weights frozen, the residual is recomputed, then the next. Selection is sequential with a
  residual update, and installed units are never retrained (no forgetting of installed features).
  https://www.cs.cmu.edu/~sef/sefCascor.htm ;
  https://people.engr.tamu.edu/rgutier/web_courses/cpsc636_s10/fahlman1991cascadeCorrelation.pdf
- Reward-modulated STDP and spatial credit assignment: with one global reward, the update noise grows with the
  number of co-active synapses; learning degrades past small bundle sizes. This matches the R-cell dilution under
  chat_grown_deposit, which gives every spiking eligible unit the same reward x eligibility. https://arxiv.org/html/2508.14492v2
- Three-factor rules review (Gerstner et al. 2018): eligibility trace x neuromodulator; credit is shared by all
  eligible synapses unless something local gates them. https://www.frontiersin.org/articles/10.3389/fncir.2018.00053/full
- SpaRCe (Manneschi et al.): sparse reservoir readout with learned per-unit thresholds; only units above threshold
  feed the readout; reports better accuracy and less forgetting. https://arxiv.org/pdf/1912.08124
- Selfless sequential learning (Aljundi et al.): local inhibition keeps representations sparse, so new tasks reuse
  free capacity and old tasks keep theirs. https://arxiv.org/abs/1806.05421v5
- Local competition for continual learning (winner-take-all blocks): https://arxiv.org/html/2407.10758v1
- Developmental pruning (overproduce then prune before use): https://arxiv.org/html/2211.12714v3
- Dendritic branch selectivity (per-branch gating of inputs): https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4698774/

What the sources agree on, and what fits this brain: pick units against the residual left by the ones already kept
(sequential, not independent ranking), freeze what is kept, and if credit must be shared, gate it locally rather
than spreading one reward over everything active.

## 4. Why the existing pieces do not already do this (reviewer item 3)

- `out_eligible` (growth_campaign._install, posed_problem.chat_grown_deposit) is a per-unit, per-label mask that
  chat_grown_deposit checks. Today it is set once at install (all True unless hold_outputs) and nothing earns or
  withdraws it, so it gates nothing in practice. It is the right place to hold a selection result; it is not a rule
  that makes one.
- G2's stabilisers (homeostatic scaling, intrinsic plasticity in the plasticity stack) keep rates and weight norms in
  range. They act on each unit's own activity, not on which of several co-active units gets the reward credit, so
  they do not stop shared-credit dilution. They were OFF in every number here (G3's C16 condition); all numbers stay
  provisional until re-measured on G2's repaired stack, where the stabilisers might change the dilution floor.

## 5. Options

All three enter as NAMED CHALLENGERS, each with its own dated pre-data amendment, against the incumbent (G3's
independent Eq. 6 top-m pick, unchanged deposit). None swaps the incumbent. The winner replaces the incumbent's code
path and the loser's code is removed (P2 one readout, P3 nothing idle).

### O1 -- sequential residual selection with redundancy rejection (selection only; learner and deposit unchanged)

- Rule, per problem segment, at the existing admission point (sleep, before adoption): drop candidates that are
  silent on every validation presentation, or whose response equals an already-kept unit's; then pick greedily: the
  next unit is the one whose Eq. 6 contribution is largest against the residual LEFT AFTER a least-squares fit of the
  units already kept (cascade-correlation's order, without retraining kept units). Stop at m, or earlier when no
  candidate lowers the residual by more than a pre-registered margin.
- Reuses: G3's Eq. 6 scorer, targeted_source's candidates, `out_eligible` (carries the result: unpicked units are
  never installed, so nothing is silenced later). G2's stabilisers untouched.
- Honest limit: greedy residual selection can still miss a pair that is useful only jointly if neither member
  reduces the residual alone. c1d's OR/AND pair is the test case: the amendment's first read is whether O1 keeps
  both witnesses on the RS/LS seeds' generators at fresh dev seeds. If it does not, a pairwise look-ahead (score
  pairs among the top few) is the named fallback, still per segment.
- Cost at millions of neurons: per segment and per sleep, C candidates (C <= K x m = 36 today) x V validation
  presentations to score, plus at most m small least-squares refits of size <= m. Independent of total brain size.
  Each label's fan-in = units kept in that segment (<= m per batch), never the brain's grown total (item 5).
- Never forget: acts before adoption only (allowed pruning). After adoption nothing changes; no silencing is added.
- PR 43 separability reader: deposit unchanged, so no PR 43 amendment needed. G10 writable settings: none added
  (m and the stop margin stay frozen plan values, not self-writable).

### O2 -- credit-gated deposit (learner change)

- Rule: chat_grown_deposit gives reward credit only to units whose `out_eligible` bit was earned (for example by a
  running relevance trace per unit and label, the three-factor "local gate"), or divides reward x eligibility across
  the co-active eligible units.
- Fixes what O1 cannot: dilution from units that are active and admitted but useless, AFTER adoption (the R cells).
- Cost: per trial, O(units active in that segment); per segment, not per brain.
- Never forget: changes how already-adopted units learn, so old problems' weights could drift. Needs a guard that
  units of a segment not being taught get no deposit (true today, since the deposit runs per problem context), and a
  P4b retention read on old segments in its amendment. Withdrawing an earned bit after adoption counts as a
  silencing: journaled, with a ledger row, and refused while the unit has active readers (item 4).
- Needs a PR 43 separability-reader amendment in the same change (item 6). The gate's threshold is a frozen value,
  not a G10 writable setting.

### O3 -- sparse thresholded readout or local winner-take-all (new learner)

- Rule: SpaRCe-style per-unit thresholds, or k-winners within a segment, so only the few strongest units feed the
  label on each trial.
- Strongest literature support for less forgetting; biggest change: a new learner beside the incumbent until the
  contest ends, then one of the two is removed.
- Cost: per trial, a top-k inside a segment, O(segment size). Per segment.
- Never forget: thresholds learned after adoption change which old units speak, so it needs the same P4b guard as
  O2 plus a ledger rule for threshold changes. PR 43 amendment needed (new readout).

## 6. Recommendation

Build and measure **O1 first**. It targets what the measurement found (the independent top-m pick drops jointly
useful units and fills slots with silent or duplicate copies), it changes no learner and no deposit (so no PR 43
amendment, no P4b risk, no new G10 setting), it acts only before adoption, and it costs per segment. Keep **O2** as
the named second challenger, measured only if O1 passes but random-decoy (R-type) dilution of already-admitted units
still blocks G3/T2 reads after G2's repair. **O3** is not recommended now: largest change, and the evidence does not
yet show the incumbent learner itself is the bottleneck once selection is fixed.

How a winner is adopted and read (item 2): O1's dated amendment registers a contest (incumbent pick vs O1) on fresh
board-claimed dev seeds, with the c1d witness-retention and solved-rate reads written first. If O1 wins, it replaces
the selection step inside G3's targeted_source / the growth loop's admission; the live path reads it through the
same taught readout that reads every admitted unit today (the chat port). The incumbent pick is removed in the same
change. Nothing idle remains.

Standing rules carried (items 7 and 8): rates are reported with intervals and the dilution "floor" is not read as a
threshold; any G3 null in an arm that admitted units that did not help reads INCONCLUSIVE, not NOT MET.

Open, named (not decided here):
- The standing percept problem has no lifetime cap (D-1). Item 5 then needs a per-segment cap on kept units (or
  retirement of the segment's weakest units into a new segment) so a label's fan-in cannot grow without bound. Owner-
  level; needs a value.
- The duplicate loop candidates (section 2) are the reseeding bug already on the list; O1's redundancy rejection
  hides its symptom in selection but does not fix the cause.
