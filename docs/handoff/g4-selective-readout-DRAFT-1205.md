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

## 7. DECIDED (reviewers A and B, three rounds, sides swapped in round 2, both signed; relayed 2026-12-05 10:29Z) -- folded as a DATED DRAFT

Losing positions recorded: A's "no seed lost" bar and O2 gated on O1; B's separate force-in step, separate drop cell
and settling a segment size now; O2 first (argued by both, held by neither). Nothing below runs before its seeds are
board-claimed.

1. **Cause test inside the contest**, paired by seed, no separate step. Two cells join the contest: **CEIL**
   (witnesses + seven random units, nine in all, no selection) and **FORCED** (the incumbent's top 9 with both
   witnesses forced in, replacing its lowest-ranked picks; the displaced picks are recorded). Rule, written first:
   **cause confirmed** if FORCED beats the incumbent on the exact one-sided paired test at 0.05 within the decoy
   source; else **cause unconfirmed** and O1 is read on solved rate alone, without the witness-retention explanation.
2. **Contest**: fresh board-claimed dev seeds (10446-10493 are exposed), 16 a cell. Cells: witnesses alone (P0),
   incumbent top 9 (INC), O1, CEIL, FORCED; random decoys at D = 26, 52, 104; stack off; re-read after G2's repair.
   A loop-produced block runs only on a build with the reseeding fix, or is reported apart. Silent and duplicate drops
   are counted per seed. O1's residual evaluations are counted in the budget; its stop margin and m are pinned
   pre-data; witness retention is recorded as the mechanism read.
3. **Bars**: O1 solves >= 14 of 16 at every D, AND O1 beats INC on the exact one-sided paired test at 0.05, pooled
   within a decoy source; seeds lost against INC are reported beside it. The pairwise look-ahead fallback is used
   only if O1 fails and witnesses were dropped.
4. **Blocking before the build**: (i) a second problem with no hand-built witnesses, read on solved rate (else the
   rule is fitted to c1d, which G3 also uses); (ii) the residual must be the learner's own, or least squares and the
   learner's residual must be shown to agree on the contest's cells (the learner reaches only a sign-bounded cone, so
   least squares can over-credit; also the local-rules policy question). Answers proposed in section 8.
5. **Named as unexplained**: 6 of 8 at eight random decoys (dilution sweep) vs 16 of 16 when both witnesses were
   among the nine kept (section 2). 13 of those 16 came from the loop block, where most kept units were silent, so
   the 16/16 mostly measures "witnesses beside silent units", not "beside seven active random units". CEIL measures
   the active case directly.
6. **Adoption**: O1 is a challenger outside G3. If it wins, a dated pre-data amendment replaces the pick in G3's
   targeted_source and removes the old one. G3's confirmatory grown-arm seeds wait for the contest (G3 thread told).
7. **O1 cannot make T2 readable.** T2's roughly 100 decoys arrive through the wiring world (W1 afferent draws), not
   through the loop's pick, so no selection rule removes them. O2 or a fan-in limit is needed whatever O1's result.
   O2's design note, reader amendment text and pre-written measurement are drafted now in parallel
   (docs/handoff/g4-o2-credit-gate-DRAFT-1205.md) and measured after G2's repair.
8. **Segments**: growth is never capped (Luan's "no lifetime cap"); a full segment opens a new one. No number now.
   Procedure for the taught readout only: segment size = at least the largest D at which witnesses plus D unselected
   random units solve 14 of 16 (grid adds D = 9 and 18 to 0, 8, 26, 52, 104), read after G2's repair. It binds
   nothing on the percept path until the percept path's dilution is measured and labels read segments selectively.

## 8. Proposed answers to the two blocking items, and the contest's pre-data rule (DRAFT, for A+B)

### 8.1 (i) Second problem: i.S0C1 with random units only

- **Problem**: `i.S0C1` (label p XOR q on the i-family words). Reasons: the bare learner does not solve it (C16 NONE
  cell 0/8 at seeds 9900-9907), the port can carry a solution (C16 PASS), and one random decoy PAIR already solved it
  in C16 (row in evidence/g3-c16/), so random units sometimes contain a solution without anyone building it.
  Disclosed: S0C1 is G3's secondary problem too, but here no witness is planted; the units are only random expressible
  units (the r6 rule), so nothing is hand-built.
- **Cells** (paired by seed): N0 (no units), INC (incumbent top 9 of D random units), O1 (O1 on the same D), ALL (all D
  unselected). No CEIL or FORCED (no witnesses to force). D = 26, 52, 104.
- **Reading**: solved rate per cell with Wilson intervals, and the same exact one-sided paired test, O1 vs INC, pooled
  over D. A D where ALL and INC and O1 all solve <= 2 of 16 reads NOT INFORMATIVE at that D (random units held no
  solution). **O1 is not adopted** if it passes on c1d but loses to INC on S0C1 pooled (more seeds lost than won):
  that reads "fitted to c1d".

### 8.2 (ii) The residual is the learner's own (recommended), least squares only as a disclosed diagnostic

- **Rule**: O1's residual after picking units S is read from a DEEP COPY of the learner with S installed through the
  real `_install`, taught on the problem's own teach stream for at most E_res = 40 epochs (stable-10 early end, as
  ArmLearner), then read on the validation presentations through the real reader: residual = target - the copy's
  read. The live learner and its stream position are untouched (the copy draws its own `teach_epochs(seed, E_res)`
  stream; checkpoint bytes of the live learner equal before and after, a red). The next candidate is the one with
  the largest Eq. 6 contribution against THAT residual.
- **Why this one**: it is the learner's own reach (the sign-bounded cone and frozen-weight span PR 43's bound table
  writes down, whatever the rule reaches in practice), so no over-credit; and every weight change stays the brain's
  own local rule, with selection only reading outcomes (answers the local-rules question). Least squares would add a
  non-local optimiser to the admission path.
- **Cost, counted in the budget**: at most m teach runs of <= E_res epochs on the copy per selection, each epoch N
  taught items (N is tens). Per problem segment and per sleep; independent of brain size. Reported per seed as
  `o1_teach_presentations`.
- **Least-squares diagnostic** (reported, never decides): the same greedy pick with an unconstrained LS residual is
  logged beside, with the count of seeds where the two picks differ.

### 8.3 Pinned values (pre-data)

- m = 9 (G3's batch). Stop margin: stop early when no remaining candidate has a strictly positive Eq. 6 contribution
  against the current residual (margin 0.0). Ties to the lower unit_id. Redundancy rejection: a candidate silent on
  every validation presentation, or whose validation PSP vector equals (to 1e-9) an already-kept unit's, is dropped
  before scoring; drops counted per seed.
- c1d: P0, INC, O1, CEIL, FORCED; i.S0C1: N0, INC, O1, ALL; one attempt of E = 400; canonical incumbent, stack off.
- **Seeds asked (none run yet)**: 10704-10799 (inside G4's 10600-10999 unallocated range, after the planted-stage
  reserve 10600-10703). c1d: D = 26 10704-10719, D = 52 10720-10735, D = 104 10736-10751. i.S0C1: D = 26 10752-10767,
  D = 52 10768-10783, D = 104 10784-10799. The segment-size grid (item 7.8) and the after-repair re-read get their
  own claim later.
- Exact test: one-sided binomial sign test on the discordant pairs (McNemar exact), alpha 0.05, pooled over the
  three D within a decoy source (48 pairs).

### 8.4 Section 8 CONFIRMED by A and B (relayed 10:34Z), with conditions written in before any run

1. **Bars read on fresh presentations.** O1 selects on the validation presentations, so every bar (O1 >= 14/16, the
   paired tests, FORCED vs INC) is read on G3's ONE future read (fresh presentations); the validation read is
   reported beside it, never used for a bar.
2. **Second-problem requirement.** If i.S0C1 reads NOT INFORMATIVE at every D, the requirement is unmet and O1 is NOT
   adopted on c1d alone. Pre-named next step: the loop-produced block on the build with the reseeding fix (B);
   failing that, another problem named by a dated line (A).
3. **Lake-bytes red** beside the learner-bytes red: the lake is byte-identical after a selection. The copy O1 teaches
   is the reader's detached copy with its sinks removed (no journal, no lake, no ledger reachable from it).
4. **Stable-run report per pick**: whether the copy reached its stable-10 end within E_res = 40 epochs (witnesses
   alone took 17-56 in C16, so 40 will often be short); a pick made on a copy that did not stabilise is counted.
5. **Cost accounting.** If O1 is later adopted into G3, its copy-teaching enters G3's matched-epoch accounting. O1's
   extra teaching (up to 9 runs of <= 40 epochs) is reported beside every O1 result.
6. **FORCED's reading rule** is in section 7 item 1 (cause confirmed iff FORCED beats INC on the exact one-sided
   paired test at 0.05 within the decoy source; else cause unconfirmed and O1 read on solved rate alone). Displaced
   picks recorded per seed.

## 9. RECORD -- the O1 contest (run 2026-12-05 17:20-17:36Z on head e794d00f; Luan's go 17:19Z; SEEDS.md line 66)

Rows: specs/022-unified-brain-arc/evidence/g4-part-d/o1-contest-1205.jsonl (432 cells, 0 refused, each row carries the
head). Rule: sections 7-8 and 8.4, written before the run. Bars read on the ONE future read; validation beside it.

**Readout every cell uses** (C+D's caveat, 17:35Z): G3's canonical incumbent `SpikingInteractionLearner`, stack OFF:
52 inputs, hashed word features (graded, tie-broken), Thorpe rank-order code (one spike per input at its rank
latency), t_post = 6, nine label neurons. The grown units add graded PSP drive (`segment_psp`) through the chat port.
It is NOT the posed pool learner (no binary reservoir-pool features). The witnesses alone (P0) solve 48/48 on c1d,
so the read window does not block c1d. S0C1's N0 (no units) 0/48 could include a read-window effect; this contest
does not test the frozen read.
Limit (G3 author, relayed 17:41Z): that reader ties its 48-50 silent input lines by index, lowest first, so which
silent lines fall inside the t_post window depends on bucket index, not on the input.

Solved on the future read, of 16 (95 % Wilson interval):

| c1d | D = 26 | D = 52 | D = 104 |
|---|---|---|---|
| P0 | 16 [0.81, 1] | 16 | 16 |
| INC (incumbent top 9) | 6 [0.18, 0.61] | 6 [0.18, 0.61] | 0 [0, 0.19] |
| O1 | 12 [0.51, 0.90] | 10 [0.39, 0.82] | 7 [0.23, 0.67] |
| CEIL (witnesses + 7 random) | 14 [0.64, 0.97] | 14 | 15 [0.72, 0.99] |
| FORCED (INC + both witnesses) | 13 [0.57, 0.93] | 15 | 11 [0.44, 0.86] |

| i.S0C1 (random units only) | D = 26 | D = 52 | D = 104 |
|---|---|---|---|
| N0 | 0 | 0 | 0 |
| INC | 13 | 15 | 16 |
| O1 | 13 | 15 | 16 |
| ALL (unselected) | 14 | 16 | 16 |

Readings under the pre-written rule:
- **O1 bar: NOT MET.** O1 solves 12, 10, 7 of 16, under 14 at every D. O1 does beat INC, pooled on c1d: 20 seeds won,
  3 lost, exact one-sided p = 0.00024. Seeds lost against INC: 3 (listed in the rows).
- **Cause: CONFIRMED.** FORCED beats INC 27 won / 0 lost (p = 7e-9). Dropping the jointly useful witnesses is what
  breaks the incumbent pick.
- **S0C1: informative at every D; O1 vs INC 2 won / 2 lost**, so the "no loss" requirement holds. But S0C1 barely
  dilutes: unselected random units solve 46/48. It does not stress selection the way c1d does.
- **Adoption: NO** (the c1d bar is unmet). O1 is not adopted into G3.
- **Fallback qualifies:** O1 failed and dropped a witness on 2, 4 and 7 seeds at D = 26, 52, 104. Seeds where O1 kept
  both witnesses solved 28/35; seeds with a witness dropped solved 1/13. Per section 7 item 3, the named next step is
  the pairwise look-ahead.

Mechanism and cost reports (8.4 items 4-5):
- **Copies often did not stabilise within E_res = 40:** on c1d, 64, 86 and 95 of 144 picks at D = 26, 52, 104; on
  S0C1, 144/144 at every D. So O1's residuals were mostly read on copies that had not stabilised; the 40-epoch pin was
  short, as A warned.
- **Teaching cost:** O1's copy teaching was a median of 8,960 / 10,528 / 10,976 presentations per c1d selection, and
  2,880 on S0C1. A whole 400-epoch attempt is at most 3,200 presentations, so O1's selection cost about 3x its own
  attempt. If O1 or a successor is adopted, this enters G3's matched-epoch accounting.
- **Drops per seed (median):** silent 1/4/8 and duplicate 1/3/15 on c1d; duplicate 9/26/66 on S0C1 (random
  expressible units on the i-family texts repeat few firing patterns).
- Every O1 seed kept 9 units (stop "m"; the margin never stopped early). The least-squares diagnostic picked a
  different set on every seed (48/48), so least squares and the learner's own residual disagree here.
- Even with both witnesses kept, O1's nine solved 28/35 against CEIL's 43/48. The seven other units O1 kept dilute
  more than seven random ones: they were picked for their residual fit, and co-active, fitted units share the R-STDP
  credit. That supports O2, which is needed anyway.
- Validation vs future (bars use future): c1d INC 20 vs 12, O1 38 vs 29, FORCED 45 vs 39, CEIL 45 vs 43.

Stack off, provisional until re-read after G2's repair. Nothing here touches T2 or a G3 arm.
