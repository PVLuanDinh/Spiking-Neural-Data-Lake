# Joined vs kept feed-only: pre-registration DRAFT r1 (T117a r3 point 6)

DRAFT, 2026-12-05, cloud thread "Build the join-fed unit live caller". Nothing is frozen and nothing has run. No
seed has been claimed. It goes to the reviewer debate (C and D) under Luan's standing rule of 2026-12-05 08:39Z.
It decides one thing: does a fed unit that JOINS THE reservoir (decided design, JOIN-CALLER-DESIGN-1205.md r3/r4)
do better than the same unit KEPT feed-only? If not, the join is not built into the live path (P8) and the seam is
deleted under dormancy_gate EXEMPT["feed_readout"]'s retire clause. *[SUPERSEDED by r2 item 6: a null writes a NULL-RECORD and owes one 10x retest on m before any deletion proposal.]*

## 1. Why a join could matter (the hypothesis)

A fed unit drives the pool only through its feed column, and only on turns of the problem it was grown for (its
52-code drive). A joined unit is a pool unit: it receives every percept through its encoder row (option (c): its
own 52 input weights zero-padded to 64, scale matched by a fixed rule) and recurrent input, and sends k re-pointed
recurrent edges. So the join's claimed gain is **reuse**: a later problem learns faster or better on a pool that
holds joined units than on a pool where the same units stay feed-only. The cost to rule out is **retention** on
the problem the units were grown for.

## 2. Arms (paired: same seed, same grown population, same teaching stream)

- **FEED** (control, the engine without the join): the solved population keeps its m fed units as feed columns.
- **JOIN**: the same m units joined in unit_id order (`join_fed_unit`, pool tag `contrast`), each with the
  option (c) encoder row; the readout reads the new pool units with zero weight by name (r3 point 3).
- **JOIN-RAND** (the control that is not the method): m joins with seed-law encoder rows
  (`w_in(recording_seed, N + 1)[N]`) and random signs at the same E/I count. It separates "the pool got m more units"
  from "the pool got THESE units".

## 3. Population and problems

- Problem A (grown for): a G3 posed problem that a dev seed solves with grown fed units on F32's fork of the
  reservoir. Candidate: `ii.twin` (the canonical learner without its plasticity stack learns it in 97 epochs on dev
  seed 9000, PR 23 memory). OPEN VALUE V-A.
- Problem B (reuse): a second posed problem, taught after the join on the same pool, with no new growth. Candidate:
  `ii.xor` (same input family, different labelling). OPEN VALUE V-B.
- m: the units A's solve admitted (recorded, not chosen).

## 4. Measures

- **Primary (reuse)**: held-out accuracy on B after a fixed teaching budget E_B, JOIN minus FEED, paired by seed.
- **Guard (retention)**: held-out accuracy on A after B's teaching, JOIN minus FEED; non-inferiority margin
  OPEN VALUE V-M (recommended 0.02, the T4 margin line Luan set for one-grower).
- **Same-process re-read** (r3 point 6): right after the joins and before any B teaching, A's held-out accuracy is
  re-read in the same process; a drop beyond V-M is reported and stops that seed's JOIN arm (recorded as a miss).
- **Secondary**: JOIN minus JOIN-RAND on the primary (is it these units, or just more units?).

## 5. Decision rule

- Build the join into the live path only if the primary is superior (paired t over S seeds, bar from
  `infra/paired_statistic.T_BAR`, degenerate reads NOT MET, the G3 rule 9a) AND the retention guard is
  non-inferior AND JOIN beats JOIN-RAND on the primary.
- Otherwise: NOT MET; the join is not wired live; the seam's deletion is proposed (P8). *[SUPERSEDED by r2 item 6.]* Leave infrastructure stays
  only if another consumer needs it (none known).
- S = 8 seeds (G3's family size), OPEN VALUE V-S; a power check from the dev pilot sets it before freezing.

## 6. Reds (each must be reachable before the freeze)

- R1: a planted reuse effect is detected. Fixture: B's labels made a function of the joined units' input slots;
  JOIN must beat FEED.
- R2: a planted harm is caught. Fixture: joins whose re-pointed entries carry flipped weights; the retention guard
  must fail.
- R3: an identical-arms run (JOIN = FEED by construction, m = 0) reads NOT MET.
- R4: the same-process re-read fires on a planted corrupt join row (unit_crc broken -> REFUSED before the write).

## 7. Seeds, home, scale

- Dev seeds only, from the 9900-9999 build/dev block that `feed_readout._build_seed` accepts; the exact block is
  claimed on the coordinator's board before any run. No registered family is touched.
- One fresh home per (seed, arm) (G3 2.12a isolation); never the live lake; the transaction copy is never flushed.
- Runs in the cloud are fixture-sized; anything that needs Luan's machine (fingerprint pins) is listed, not run.

## 8. Open values (each needs a recommendation and the debate)

| id | value | recommendation |
|---|---|---|
| V-A | problem A | `ii.twin` |
| V-B | problem B | `ii.xor` |
| V-E | B's teaching budget E_B | the registered attempt (E = 400, stable-10 early end), actual epochs recorded |
| V-M | retention margin | 0.02 |
| V-S | seeds | 8, revised by the dev pilot's power check |
| V-R | the encoder-row scale rule | divide the padded 52-row by its norm and multiply by `mean_row_norm` of the born encoder (`recurrent_pool.rescale_rows`), fixed |
| V-W | readout width after a join | the Part D learner gains one input per joined unit at weight 0 (`growable.grow_rows`), by name |

## 9. Dependencies

- F32 landed (posed reads on THE reservoir's fork).
- A posed population that solves A with grown fed units on a dev seed (the G3 posed-path runner; ArmLearner works on
  the chat path, so this may need its own adapter: to be checked before the freeze).
- PR 14 thread's encoder-swap rule (4840fd05): joined rows kept across any swap; until its journal exists, any swap on
  Brain.reservoir is refused, so the contrast never swaps.
- Readout width growth (V-W) touches the Part D learner (readout code owned outside this thread): a one-function ask.

## r2, 2026-12-05: DECIDED by reviewers C and D (two rounds); supersedes r1 above where they differ

Reviewer-level under Luan's standing debate rule (2026-12-05 08:39Z); relayed by the coordinator at 09:16Z. Not frozen:
it goes back to C and D for a confirm before the freeze.

1. **Arms**: FEED, JOIN, JOIN-RAND, and **JOIN-PERM**: the same option (c) rows (`feed_readout.inherited_encoder_row`)
   permuted across the 52 live inputs (same support, same size). Reason (D): seed-law rows spread over 64 inputs while
   inputs 52-63 are always zero, so JOIN-RAND alone gives JOIN about 11% more effective drive.
2. **What is claimed** (D's amendment):
   - JOIN beats FEED, JOIN-RAND and JOIN-PERM, with the guard holding: build the join as designed.
   - JOIN beats FEED and JOIN-RAND but ties JOIN-PERM: the record reads "pool growth with code-aligned rows helps;
     inheritance not shown". The row law goes back to the debate before any live build (P8 attribution).
3. **Guard**: A non-inferior at margin **0.05**, with A's held-out item count stated in the frozen text (one item must
   be finer than the margin, or the margin is restated in items). Zero-spread rule: all paired differences zero reads
   non-inferior. A seed stopped by the same-process re-read counts as a guard failure, and its primary is still read.
4. **Primary**: B held-out accuracy at a teaching budget fixed now by a rule on the pilot block, chosen so FEED sits
   in a sensitive band (neither floor nor ceiling). The band and the rule are written before the pilot; the budget is
   read from it and frozen. Epochs-to-solve on B is secondary. Named minimum effect **0.05**.
5. **Sample size (P1)**: the measured SD from the pilot block, the effect 0.05, the fixed-sample target at power .8
   after the multiplicity correction over the three contrasts (vs FEED, JOIN-RAND, JOIN-PERM), then either named looks
   with an O'Brien-Fleming alpha-spending boundary, non-binding futility and a cap (simulation-checked: a planted null
   keeps the false-positive rate, a planted 0.05 crosses with stated power), or a one-shot count with its stated reason.
6. **P8 branches**: powered null vs INCONCLUSIVE vs measured harm. A null writes a NULL-RECORD with scale axis
   **m = joined units** and owes ONE 10x retest on that axis before any deletion proposal; until then the seam takes
   the `scale-retest` disposition (off any live path, dated). A deletion proposal for a task row (T117a) is reported to
   Luan.
7. **Transaction**: the contrast uses the same commit-only-if-retention-holds transaction as the live join
   (JOIN-CALLER-DESIGN-1205.md r3 point 3): join on a copy, commit only if A's solved predicate and the retention bound
   hold, readout reads the new units at weight 0 by name.
8. **Seeds**: pilot block 9960-9967 (claimed 2026-12-05 09:13Z, SEEDS.md line 54; dev only: growth_campaign.py labels
   all of 9900-9999 RED_SEEDS, so never confirmatory). The deciding block is a different claimed block OUTSIDE
   9900-9999, disjoint from the pilot, claimed before the freeze.
9. **Learner**: problem A runs on the canonical learner through the posed path (`CanonicalGrowthAdapter`, F32's reset
   fork of THE reservoir) with its plasticity stack as registered. Disclosed: on dev seed 9000 the canonical learner
   with its stack did not learn ii.twin in 400 epochs and learned it in 97 without the stack (PR 23 note, #2135 gate),
   so V-A may move to a problem the pilot shows solvable. A result read before G2's stack repair lands may not carry over
   to the repaired learner, and the record says so.

Losing positions, recorded: margin 0.02 (r1); E = 400 as the B budget (r1 V-E); JOIN-PERM as a plain build gate rather
than the attribution branch in item 2; "wait for a larger joined population" (C, for the record).

### r2 wording folds (reviewer D, 09:18Z) and the seed gate

- Item 2 gains its third outcome: **JOIN beats FEED but not JOIN-RAND = NOT MET for the join, "more units, not these
  units".**
- "Ties JOIN-PERM" is tested: the multiplicity-corrected JOIN - JOIN-PERM contrast is not superior AND the run was
  powered for 0.05 (one-sided .05, power .8 minimum detectable effect of JOIN - JOIN-PERM <= 0.05). An unpowered miss
  against JOIN-PERM reads INCONCLUSIVE, not "inheritance not shown".
- Item 8, reviewer D's blocker: `feed_readout._build_seed` admitted only 9000-9099 and 9900-9999. It now carries a
  dated, named widening for the proposed deciding block 772000-772063 (`JOIN_CONTRAST_DECIDING`), with its own red: a
  seed outside the three named ranges still refuses. The block's claim line on the board is pending; the freeze waits
  on it and on reviewer C's confirm.
- The reading is built as `feed_readout.join_contrast_reading` (with `ARMS` and `permuted_row`), red-tested on
  constructed scores in tests/test_join_contrast_reading.py: R1 planted reuse reads BUILD, R2 planted harm fails the
  guard, R3 identical arms read NOT MET (zero-spread guard holds), the attribution, more-units and unpowered branches,
  the stopped-seed rule, refusals, and JOIN-PERM's row law. R4 (a corrupt join row refused before any write) is
  `test_join_row_digest_covers_the_unit_sign_and_encoder_row` in tests/test_join_leave.py.

### r2 pre-pilot text (reviewer C's confirm, 09:20Z): the sensitive-band budget rule, written before any pilot read

- **Band.** With c = chance accuracy on B (1 / the number of B's labels), FEED's B held-out accuracy must lie in the
  middle half from chance to ceiling: **[c + 0.25 (1 - c), c + 0.75 (1 - c)]**. The upper edge leaves room above it for
  the 0.05 effect.
- **Budget rule.** B's teaching budget E_B is the smallest value on the fixed grid **{25, 50, 100, 200, 400} epochs**
  at which the pilot block's (9960-9967) FEED median B held-out accuracy lies inside the band. That E_B is frozen. If no
  grid value lands inside the band, nothing freezes; the prereg goes back to the debate (another B or another grid).
- **Ceiling.** Epochs-to-solve is secondary only; it can't sit at a ceiling because a censored seed takes G3's failure
  penalty at E = 400.
- **Item 5, a stated choice.** The correction covers all three contrasts although the build decision needs all of them
  (an intersection-union test would allow the uncorrected bar on each). It is conservative, kept on purpose because
  the attribution branch reads JOIN - JOIN-PERM on its own.
- **Recorded from the latch decision (owned by the landing thread):** after any join, leave or encoder swap, saved
  posed carriers resume at an episode boundary with a fresh reset fork at the new width (a new unit is a zero column,
  a left unit is masked).

### Seed claims (board, Luan's machine)

- Pilot: 9960-9967, SEEDS.md line 54, 2026-12-05 09:13Z (file sha256 abb9009648d6daa7d18942b3e95c90a3fc852645553ad743126addfabe5768ae), dev only.
- Deciding: 772000-772063, SEEDS.md line 56, 2026-12-05 09:20Z (file sha256 209eb45596253df0ae4a2824b353fcef82c5b4ab79466a6064faf38e9d4baecd), confirmatory, read once; admitted by `feed_readout.JOIN_CONTRAST_DECIDING`.

FROZEN 2026-12-05 by the record docs/handoff/FREEZE-JOIN-CONTRAST-1205.md (both reviewers confirmed r2). Text above this
line is not edited after the freeze; any change is a dated amendment below it.

## DATED PRE-DATA AMENDMENT 2026-12-05 (A1, proposed; no seed run; needs reviewers C and D)

**When the FEED arm never solves problem A (B3, coordinator 09:28Z).** No posed-path population has yet solved a
problem by growth, so the population this contrast compares may not form.
- A seed whose growth loop does not solve A within A's registered budget (G3's attempt and problem budget) has no
  population. It is recorded with its spend and excluded from every arm. Arms stay paired on the seeds where A was
  solved.
- Pilot (9960-9967): if fewer than half the pilot seeds solve A, the contrast is REFUSED as unreadable on the posed
  path ("no grown population"). That is NOT a null for the join and writes no NULL-RECORD. V-A goes back to the
  debate (another A, or a learner setting the pilot shows solvable).
- Deciding block (772000-772063): unsolved seeds are recorded and skipped, never replaced from outside the block. If
  the cap is reached with fewer solved seeds than the P1 target, the reading is INCONCLUSIVE (not a null).

## DATED PRE-DATA AMENDMENT 2026-12-05 (A2, proposed with A1; no seed run; needs reviewers C and D)

**A grown unit's posed-path feed column and return rows (B2).** DECIDED by reviewers C and D over three rounds (sides
swapped in round 2; both signed the merge), relayed by the coordinator at 09:32Z, under Luan's standing debate rule.
The law is ONE growth-loop binding value, to be written once in the growth plan (G3 thread) and cited here and by the
G9 re-cut. Options note: docs/handoff/JOIN-FEED-COLUMN-OPTIONS-1205.md.

1. **Feed column: sparse, by the pool's join law, fixed at admission.** Every pool ENTRY (row i, slot j) whose weight
   has the unit's sign (`np.sign(w) == sign`; a zero weight never matches) tosses the coin `KernelLsmPool.draw_join`
   uses, probability 2/(N+1) (`_retarget_p`). A hit adds |uniform(0, w)| x the unit's sign, divided by the pool's
   input gain g, to entry i of the column; hits on one row add. External drive is multiplied by g before the kernel,
   while recurrent weights are delivered directly, so one hit at full PSP delivers what one synaptic event from a
   joined unit would. Each entry draws coin then weight from a stream keyed by (seed, unit id, row, slot). The admit
   event journals the law name, the stream key, the kept (target, weight) pairs and the column digest: the pairs,
   because re-deriving after a leave would read zeroed rows. The column is fixed at admission; a pool unit added
   later takes a zero entry. Code: `feed_readout.join_law_feed_column`, `feed_column_record`.
2. **Floor guard, before any seed.** The expected out-degree is the bound pool's measured sign-matched entry count x
   2/(N+1) (about k; k is 32 standard, 8 in the small witness configuration; `feed_readout.expected_out_degree`).
   It must be at least k/2 and at least 4. Report the per-unit target count and the mean pool rate per arm.
   **Named fallback** if the guard fails: the dense drive-unit form, |N(0, 1)| x sign with L2 norm matched to the
   mean norm of the encoder's live input columns, the reference norm read once at admission and recorded. The
   fallback is disclosed and REFUSED above a 2,048-unit pool; it reopens if the join is dropped or NOT MET, or if a
   fed column outlives one sleep.
3. **Residuals, disclosed.**
   - A join re-points existing synapses (each target's total input unchanged), while a feed adds drive.
   - A feed delivers a graded PSP held over the percept's ticks, while a joined unit delivers discrete spikes.
4. **Return rows start at zero.** GrownReturnPort's update is additive and can leave zero. **Red:** within the first
   **10 rewarded episodes**, some return weight exceeds 1% of the fallback value in magnitude. Precondition: the
   target crosses threshold at least once in them; otherwise the reading is "targets silent", not a red. One episode
   is not enough: on the first event only the anti-causal branch can fire, and a wrong-sign step clips back to zero.
   **Fallback** if the red fails: every return row starts at the port's own single-step size (R-STDP lr x a_plus),
   carrying its source's sign, disclosed. Code: `feed_readout.return_fallback_weight`, `return_start_reading`.
5. **Void units and seeds.** A fed unit that draws zero targets is counted and reported, never redrawn. A seed with
   any such unit is dropped from every paired FEED comparison and counted (the reading's n is reported with it). The
   layer-blind draw stays in the P4d item for Luan.

Settled by reviewers C and D after the first A2 text (relayed 09:37Z; the law's home is amendment (d) of
g3-growth-loop.md on PR 23): per-entry coin and (row, slot) key, sign match on the entry's own weight, journaled
pairs, zero entry for later units, seed-level void, measured matched share, the 10-episode / 1% red with its
silence precondition, the port-step fallback (replacing the builder's 0.1 x w), and the dense fallback's 2,048 cap.

Losing positions, recorded:
- The dense column matched to the encoder column norm as the PRIMARY law (D round 1, C round 2).
- A per-pool-unit coin with weights from the raw recurrent bound, without the gain correction (C round 1).
- Random non-zero return rows (D round 1).

## A1 + A2 CONFIRMED by reviewers C and D (relayed 09:46Z) with conditions, folded 2026-12-05 (pre-data)

Both reviewers confirmed A1 and A2 at 7e37514 (file sha256 d3171304...), text and code, on these conditions:

1. **A1, one fact for every arm.** "A solved within budget" is read ONCE, from the run every arm shares up to the join
   point, before the arms diverge, so a seed is in or out for every arm by the same fact. **Red:** the arms' runs are
   identical up to that point; each arm reports (solved_a, digest of its run to the join point) and
   `feed_readout.solved_once` REFUSES the seed if any two differ.
2. **A1, what results describe.** Every result describes the seeds where A was solved. The count of excluded seeds
   (A unsolved, and A2 item 5's void seeds, each named) is reported beside every figure.
3. **A1, coverage check after the pilot.** Pilot solve rate x 64 deciding seeds must cover the P1 target n. If it does
   not, the deciding block is enlarged BEFORE the freeze of E_B and P1, never after; a new block needs a board claim
   through the coordinator.
4. **A2, the pin is enforced.** `feed_readout.require_out_degree` REFUSES the bound pool before any seed when either
   sign's expected out-degree is below max(k/2, 4); the pilot driver calls it first. Red: a pool with no
   inhibitory-matched entry refuses.
5. **A2, column and structure (reviewer D, blocking).** The adapter fixes projections at bind time, while the law fixes
   the column at admission. `feed_column_record` therefore carries the pool's size and `params_fingerprint`, and
   `feed_readout.check_feed_record` REFUSES a column drawn on a different structure (red: a join between bind and the
   check refuses). Disclosed: GrowthLoop's admit path is not this thread's file, so the pilot driver runs the check over
   every admitted unit after the growth run and refuses the seed's result; an in-admission check is owed to the
   adapter's owner (logged).
6. **Owed, not blocking.** The law builds one random generator per sign-matched entry: about N x k / 2 per unit (1,024
   on the brain's 256-unit pool, k = 8; millions at a large pool). On the owed list with a trigger: any pool above 2,048
   units, or a per-unit draw above 1 s. A faster form is a new law name, never a silent change of this one.

### Second fold (C and D confirmed the folds at 395ecdd, relayed 09:49Z; lines added before the freeze)

1. **No arm refuses alone (C).** No admission follows the join point in this contrast: A's growth is the shared run
   before it, and B is taught with no growth. A `check_feed_record` refusal therefore excludes the seed from EVERY
   arm, named ("feed_structure") and counted. Growth after the join is not part of this contrast; if it ever were,
   the in-admission check would be blocking, not owed.
2. **Where the check runs (C).** In the driver, right after A's growth run and before any result of that seed is
   opened (research/join_contrast_feed_pilot.py returns only the exclusion), never in analysis.
3. **Counted and owed (D).** This exclusion is named and counted beside the unsolved-A and void-unit exclusions. The
   in-admission check is on the owed list as a condition of ANY live use of the feed law.
4. **What the fingerprint covers (D).** `params_fingerprint` covers recurrent wiring and weights only. The earlier
   docstring claim that a threshold move is caught is withdrawn and nothing here relies on it.
5. **The pin's numbers on the bound pool (C).** The brain's reservoir (`make_reservoir`: N = 256, k = 8, w = 0.25,
   g = 4) gives expected out-degree +1 / -1 of 8.02/7.91, 8.11/7.83, 8.06/7.88, 8.18/7.76, 7.97/7.97, 8.12/7.82,
   8.09/7.84, 7.88/8.06 on pilot seeds 9960-9967, and 7.75/8.19 and 7.94/8.00 on 772000 and 772063. The pin is
   max(k/2, 4) = 4: every value passes by about 2x. Read from pool structure only (no brain, teaching or result);
   condition 6's per-unit generator count is corrected to the k = 8 pool (1,024 per unit).

## DATED DISCLOSURE 2026-12-05 (coordinator 09:59Z, from reviewer B's read of the live adapter; before any pilot result)

- **Growth licence.** The pilot's population on 9960-9967 comes from `CanonicalGrowthAdapter`, whose `diagnose` calls
  the capacity certificate with `units=()` (the frozen 52-rank code alone). Once the frozen code reads CAPACITY the
  gate is constant, so growth past the first admission is licensed by the frozen-only certificate and runs to the solve
  or the budget. Population sizes are therefore upper bounds. The licence is the same in every arm, because A's growth
  is the shared prefix before the join point. The driver records per seed the number of admission batches
  (`admission_batches_a`). Whether the adapter changes now or at T6b is in the A+B debate; whether the pilot re-runs
  after that change is with C and D.
- **Pilot attempt 1 (9ab2dba, 09:57Z), no result read.** All 8 pilot seeds stopped at the first line of
  `GrowthLoop.run` that reaches the learner: `CanonicalGrowthAdapter.diagnose` ->
  `capacity_certificate.separating_witness` deep-copies the brain's live learner, and `Brain._ixn.event_sink` is a
  bound method of `Brain`, which holds an RLock (`TypeError: cannot pickle '_thread.RLock' object`). The crash came
  before any teaching, growth, admission or read: no accuracy, solve state or population exists for any seed. The
  driver cannot run on a real brain until that copy is fixed in the certificate or adapter (not this thread's files).

### Pilot rules on the adapter licence (C and D, relayed 10:00Z; written before any pilot result is opened)

1. **One population commit.** The pilot record pins the commit of the population-building code
   (src/snn_data_lake/growth/growth_loop.py) it ran, and the pilot and the deciding run execute the same commit, named
   in the freeze.
2. **Adapter change before the freeze.** If `CanonicalGrowthAdapter` changes before the freeze, the pilot's sizing
   (solve rate, spread, budget band, block coverage) is void as sizing and kept as a record only. The pilot re-runs on
   the changed adapter, on the same seeds 9960-9967, with the band rule and every other pre-written rule unchanged.
3. **Report-only field.** Per seed, the driver records what the certificate reads with the admitted units passed in
   (`certificate_with_units_a`), so a later reader can see how many admissions the fixed adapter would not have
   licensed. It decides nothing.
4. **Deciding run.** Waits for reviewers A and B's decision on the adapter. If the fix is deferred to T6b, the deciding
   run may go on today's adapter with the result tied to it by name and a re-read owed at the change. The deciding
   block is spent once.
5. **Attempt 1 on record (C and D, relayed 10:04Z).** Pilot attempt 1 ran at 9ab2dba and aborted on every seed with
   `TypeError: cannot pickle '_thread.RLock' object` (above). Each seed wrote only an error file holding that
   traceback; no result was written or opened. The status of 9960-9967 is unchanged (dev seeds, nothing read). The
   second attempt runs on the commit carrying the deepcopy fix, pinned with its adapter build in the freeze, each seed
   in a fresh throwaway home (`home.throwaway_home()`, new per run); attempt 1's homes are not reused.

## RE-DATED 2026-12-05 before any attempt-3 data: population build = PR 23 9e00246c (reviewers A and B, relayed 10:22Z)

- **Population build.** growth_loop.py and capacity_certificate.py are taken byte-identical from PR 23 **9e00246c**
  (confirmed by A and B): on a real Brain with the stack on, the adapter diagnoses the taught items with the learner's
  own grown segment and queue, so growth is licensed only while the exact capacity witness holds on the frozen +
  grown segment (the **"frozen + grown segment licence"**). A population run may end UNRESOLVED with fewer units.
- **Sizing.** Attempts 1 and 2 are superseded for sizing. The pilot re-runs on 9960-9967 on fresh homes (attempt 3),
  and sizing and power come from attempt 3 only.
- **Per-seed report.** How A's population run ended (terminal state) and how many units it admitted, beside every
  figure. The existing pre-read exclusion rules (A1 unsolved A, A2 void units, feed-structure refusal) apply as
  written. If too few seeds are usable, that is a dated pre-data amendment for C and D, not a looser rule.
- **Labels, not results.** The run uses no disposition from the door; a terminal UNRESOLVED is a label, not a result.
- **Underpowered by design.** If attempt 3 shows growth stops so early that populations cannot power the join
  measure, the deciding seeds are not spent and the contrast reads INCONCLUSIVE by design.
- **Cause.** A null in an arm that admitted units reads INCONCLUSIVE as to cause (G3 addendum (g)); the contrast says
  nothing about the growth licence itself.
- **Usability.** C and D rule on whether attempt 3's population is usable before any deciding seed.

## PRE-DATA AMENDMENT A3 r2 (2026-12-05, proposed for C and D's confirm of the text; nothing run): a new problem A

r2 replaces the r1 draft (87c7f33). Both C and D challenged r1, because its screen bound through
`CanonicalGrowthAdapter`, which accepts only ii.xor and ii.twin (growth_loop.py, "registered ii.xor/ii.twin problem
required"). So c1d, ac1d and aii would raise, and the choice would fall to ii.xor by refusal. This text is the joint
ruling of reviewers C and D after three rounds (relayed 10:58Z), under Luan's standing debate rule.

Why: attempts 2 and 3 read REFUSED, "no grown population". ii.twin is SEPARABLE on the frozen code, so no licence
admits a unit (docs/handoff/join-contrast-pilot/).

1. **Option (a): a new A.** Option (b), keeping ii.twin with another learner setting, is refused: ii.twin is
   separable on the frozen code, so no growth is licensed and no population can form.
2. **The certificate-only screen (runs once this text is confirmed).** It runs on all eight pilot seeds 9960-9967,
   each in a fresh throwaway home: `make_brain(seed)`, then the bare canonical learner `owner.brain._ixn`. There is no
   teaching, no growth, no admission and no accuracy or solve read. Per candidate and seed it makes ONE direct call,
   never through `CanonicalGrowthAdapter`:
   `capacity_certificate.diagnose(learner, texts, labels, history_texts=None, units=())`, where
   `texts = tuple(Reader(learner, history=False).text(e) for e in epoch)`,
   `labels = tuple(e[-1].label for e in epoch)`, and `epoch` is the single epoch of
   `problem.teach_epochs(seed, 1)` (built as `feed_readout.screen_candidate`; the pick is `feed_readout.screen_pick`).
   These are the arguments the adapter passes at zero units (growth_loop.py
   `CanonicalGrowthAdapter.__init__` item construction and `diagnose` with no grown context). The record states that
   this is the adapter's reading at zero units. That equivalence is UNVERIFIED; reviewer A or B checks it. Recorded
   per seed: the kind, whether a lift witness exists (`witness is not None`) and its path.
3. **Selection rule.** Candidates are screened in this fixed order: **c1d, S0C1 (`PROBLEMS["i.S0C1"]`), ac1d, aii**.
   ii.xor is excluded as A. The named candidate for A is the FIRST that reads **CAPACITY or STATE+CAPACITY with a
   lift witness on all eight seeds**. STATE alone does not count. DATA (a contradiction) on any seed excludes the
   candidate. ac1d or aii may be A only after a C16-form port control passes on fixture seeds. If no candidate is
   eligible, the contrast is deferred until G2's stack repair (item 6).
4. **B, and why B can leave the floor without growth.** B is taught and read through the reservoir with no new
   growth. Whether B leaves the floor is tested by the frozen band rule on the pilot: grid {25, 50, 100, 200, 400},
   FEED median inside [c + 0.25(1 - c), c + 0.75(1 - c)], c = 1 / B's label count. If no budget puts FEED in the band,
   B moves by debate; it is never loosened. B follows A by a fixed rule, in A's input family, never A itself:
   - A = c1d -> B = ac1d
   - A = ac1d -> B = c1d
   - A = S0C1 -> B = S0C0 (`PROBLEMS["i.S0C0"]`: the same delayed-cue probe words, label = p, not p XOR q)
   - A = aii -> B is not fixed here; it is written by its own amendment with the band-rule reason before any
     attempt 4.
5. **Attempt 4.** It is not run on an adapter change made for this pilot alone. Reviewers A and B are asked whether
   `CanonicalGrowthAdapter` should accept c1d and S0C1 on engine grounds. If they confirm it as its own commit, ONE
   attempt 4 runs on fresh homes at that pinned commit, before G2's repair, with the canonical learner and its
   stack. It carries r2 item 9's expiry line: the result is tied to the pre-repair learner by name, and a re-read is
   owed when G2's stack repair lands. If A and B do not confirm, the contrast is deferred until G2's repair:
   INCONCLUSIVE by design, no NULL-RECORD. This thread does not write the adapter change.
   **Update (10:59Z):** reviewers A and B CONFIRMED on engine grounds that the adapter should accept c1d and S0C1,
   as its own commit written by the G3 runners thread; its sha is pinned here once A and B have read it. Their
   stated limit, carried here: **acceptance is not solvability.** C16 passed with the stack off, and whether the
   stacked learner solves c1d or S0C1 on the posed path is unmeasured.
6. **One attempt.** If fewer than half of 9960-9967 solve A in attempt 4, or no candidate is eligible, the contrast
   is deferred until G2's repair, with no further change of problem.
7. **Sizing and disclosure.** Sizing and the band come from attempt 4 alone. Selecting A on these same seeds is
   disclosed. Attempts 1-3 are on record and count for nothing.
8. **The deciding block.** Spending 772000-772063 is a separate C+D ruling after attempt 4.
9. **Guard resolution.** Once A is named, its held-out item count is written here before attempt 4. If one item is
   coarser than the 0.05 margin, the margin is restated in items (frozen r2 item 3).

Losing positions, recorded: a two-seed screen; defer now with no path to attempt 4; an adapter change for the pilot
alone; S0C1 excluded; ii.xor kept as a candidate; STATE alone counting.

### A3 r2 folds (reviewer C confirmed the text at b17993b, relayed 11:01Z; written before the screen runs)

- **Exactly eight seeds.** `screen_pick` refuses a candidate unless it was screened on exactly 9960-9967 (three rows
  can no longer qualify).
- **Port control marked.** `screen_pick` returns (id, port_control_owed). A pick of ac1d or aii carries True, and the
  screen stops there: it is not A until its C16-form port control passes on fixture seeds.
- **Report only, no effect on the pick.** All four candidates are screened on all eight seeds, and so is the B of
  the chosen A (`B_OF`: c1d -> ac1d, ac1d -> c1d, S0C1 -> S0C0). Their kinds are recorded (`screen_report`). The
  screen reads items with history=False as the adapter does. So if S0C1 (a delayed-cue problem) reads DATA on all
  eight seeds, it is recorded as "not readable without history through this reader", not as a contradiction in the
  problem. It is still excluded from the pick by item 3.
- **C's answers, recorded.** c1d with ac1d as B needs no C16 control, because B does not grow and the band rule is its
  test. S0C1 -> S0C0 is acceptable as a rule. **Risk stated now:** S0C0 (label = p) is probably separable on the
  frozen code and may sit at the ceiling or the floor at every budget. In that case B moves by debate and is never
  loosened.

### A3 r2 code folds (reviewer D confirmed the text, relayed 11:02Z; written before the screen runs)

- **Exactly eight seeds** (D 1, same as C's fix): in `screen_pick` and its red.
- **Item checks and failures** (D 2): `screen_candidate` applies the adapter constructor's item checks first: a
  complete item set (n_teach_codes), distinct texts, and every label a known response. A failure or any exception is
  an INELIGIBLE row with its reason, never a missing row, and is never picked.
- **What the no-history call can read** (D): with history_texts=None the certificate returns DATA for any
  contradiction, labelled "history absent", and can never return STATE or STATE+CAPACITY. That half of item 3 is
  unreachable in this screen. A delayed-cue problem whose no-history texts repeat with different labels reads DATA
  and is excluded. That is correct in effect only if the adapter also diagnoses without history, which is part of
  the unverified equivalence the G3 thread is checking with its adapter commit. The record prints "DATA (history
  absent)" as its own label, so an excluded candidate is never later read as a contradiction in the data.
- **Report only**: every candidate's kinds (ac1d's included) and the chosen B's kinds sit beside the result.
- Board: SEEDS.md line 54 = 9960-9967, EXPOSED, next use this screen and one attempt 4 (board sha256 933ee5b5...,
  68 lines).

### A3 facts from the G3 adapter commit (PR 23 6213f824, under A+B read; relayed 11:03Z), beside the order

- CANONICAL_PROBLEMS = ("ii.xor", "ii.twin", "c1d"). **i.S0C1 is NOT accepted**: its 8 taught episodes read as 4 texts
  twice, failing the adapter's complete-item-set check (pinned refused, A and B ruling). So S0C1 could not run
  attempt 4 through the adapter even if it passed the screen. The order in item 3 is unchanged; the screen's
  INELIGIBLE rows for S0C1 come from the same item check.
- Zero-units equivalence checked by the G3 thread on dev seed 9000: the direct certificate call on the bare learner
  with the taught items gives the same kind and log as the adapter at zero units, apart from the adapter's licence
  label; the learner is byte-identical after. Stack on, zero units, there: ii.xor CAPACITY, ii.twin SEPARABLE, c1d
  CAPACITY. c1d's single construction epoch is its teach split: 32 one-turn episodes, 32 distinct texts.
- Attempt 4 pins 6213f824 (or the head A and B confirm) once the coordinator passes their confirmation.

### A3 before attempt 4 (dated 2026-12-05 ~11:07Z; written before the run)

- **A = c1d, B = ac1d** (the screen's pick at 705bc9a; B by item 4's rule). Reviewer D has no objection; C has the same
  note. Attempt 4's population commit is **PR 23 6213f824**, confirmed by A and B: growth_loop.py is taken
  byte-identical from it (CANONICAL_PROBLEMS = ii.xor, ii.twin, c1d), and capacity_certificate.py, grown_feed.py
  and placement.py are identical there.
- **Other picks cannot proceed** (coordinator 11:04Z, A and B): a pick of S0C1, ac1d or aii could not go on to attempt 4
  without its own reviewed adapter commit. The contrast would then be deferred under item 6. i.S0C1 stays refused by
  the adapter. The screen's record of S0C1's rows stays as signed.
- **Stack-on positive control.** Whether the stacked learner solves c1d on the posed path is unmeasured (C16 ran
  stack-off). Attempt 4 is in effect that read, under the one-attempt cap.
- **Guard resolution (item 9).** c1d's held-out ("future") split is **48 probe items** on every pilot seed (validation
  32, teach epoch 32 episodes, labels GREET/GOAL). One item = 1/48 = 0.021, finer than the 0.05 margin, so the margin
  stays 0.05 (2.4 items).
- **B's band.** ac1d has 2 labels, so c = 0.5 and the band is [0.625, 0.875] for FEED's median B held-out accuracy
  (48 items).
- **B failure is not A failure** (reviewer D). ii.twin was also separable, and the stacked learner never learned it.
  If ac1d behaves the same way, FEED sits at the floor at every budget and the band rule finds nothing. That outcome
  is a B failure, not an A failure: the population result for A stands, attempt 4 is not counted as failed, and B
  goes back to the debate. Any re-run to size a new B needs a ruling from C and D first.

## DECIDED 2026-12-05 11:33Z by reviewers C and D (three rounds, both signed): no JOIN vs FEED on one-turn posed problems (pre-data record)

Trigger: a finding from the landing holder on exposed fixture seed 9000. The posed pool runs one kernel tick per
percept, with delay-1 synapses, from a reset fork, and c1d, ac1d, ii.xor and ii.twin are one turn per episode. So a
joined unit's recurrent synapses never deliver inside a posed read: 0 of 8,192 born feature cells changed in 12 of 12
join configurations, while a two-turn sequence shows 1 to 62 changes. A second finding: the "one input per joined unit
at weight 0" readout rule has no form that is both neutral at widening and learnable on the rank-coding learner.

1. **Pre-data line.** On one-turn posed problems (c1d, ac1d, ii.xor, ii.twin), JOIN can only be "one added readout
   feature per joined unit", never pool membership: there is one kernel tick from a reset fork, and delay-1 synapses
   mean no recurrent synapse delivers before the read. JOIN vs FEED is NOT run there. 772000-772063 stay unspent. No
   NULL-RECORD is written, and a one-turn null never counts toward dropping the join.
2. **Attempt 4 is read as FEED-only.** It answers whether posed growth forms a population that solves c1d, and where
   FEED sits on B (ac1d). Nothing in it speaks to the join.
3. **In plain words.** With the join held back, grown units do not enter the live reservoir at all: fed units get no
   wake-tick feed, and the posed path reads a reset fork. The join is the only designed route for a grown unit into
   the live reservoir, and it is unmeasured, not rejected.
4. **Live path.** The join stays unwired on the live path until a contrast exists. The timing rule stands (join at
   the first sleep review that keeps the unit). The first live join is Luan's own yes.
5. **The contrast, two rungs** (text drafted separately by this thread):
   - **5a. Pool level, on continuous streams**, on D3's E1 harness (memory capacity on rank-1, multi and wake streams;
     firing rate). Arms: the joined pool; a pool born at the larger size (control); the unchanged pool (baseline).
     "Feed-only" on a continuous stream IS the unchanged pool, because fed units get no wake-tick feed, so this is
     two treatments plus a baseline. Throwaway pools only. Dev seeds are claimed on the board through the
     coordinator before any run, and the D3 thread reads the plan. It may report a capacity difference and gates on
     harm; it cannot by itself license the live join as a benefit.
   - **5b. Posed, on the existing three-turn i.\* family**, i.S0C1 first (B = S0C0 by the written rule). It needs,
     first and from others:
     - the adapter diagnosing with history (G3 thread, read by A and B);
     - the landing holder confirming in code that pool state is carried across the turns of one episode, that
       context turns step it, and whether the probe-turn read uses that turn's features alone or the whole episode's.
     If a history-aware read would change the certificate's meaning, a new pinned two-turn problem comes under its
     own amendment.
6. **Readout widening law.** A widening law for the rank-coded learner is its own row (G9's widening needs it); it is
   not this contrast.
7. **G3 amendment (d).** It gets a dated line (the coordinator is asking the G3 thread).

Losing positions: running rule L with a width control now; building the join on the live path before a contrast.

**As built on PR 31 (answer to the coordinator's 11:31Z check):** no JOIN arm reader exists. The pool side is built:
`join_fed_unit`, `join_in_transaction`, the option (c) row `inherited_encoder_row`, and `permuted_row` for JOIN-PERM.
The reader side never was: no readout-widening rule was chosen or coded, and nothing grows a learner neuron's synapse
count, weights, eligibility or spike-time lists. That part was to come from the landing thread's readout-width growth.
So finding 1 bounds a design that was never run, and finding 2's build fact (widening must grow the synapse count) is
open for row 6.

## Re-label (2026-12-06 ~02:00Z)

- RE-LABEL (2026-12-06, A+B on PR 23 9df4b061 / design row 0295aebf): the attempt 2 and 3 readings
  (LEARNING_RULE_DEFICIT with certificate SEPARABLE) and the A3 screen rows, lift witnesses and pick
  are each a "certificate on the chat learner (not the taught learner); see PR 23 design row, gate 10"; details in docs/handoff/join-contrast-pilot/README.md. Outcomes unchanged.
- The zero-units equivalence check above (G3, dev seed 9000: ii.xor CAPACITY, ii.twin SEPARABLE, c1d
  CAPACITY) was also read on the bare chat learner and takes the same label.

## CLOSED 2026-12-23 (reviewers A and B; for C and D to acknowledge, since the freeze was theirs)

- **State.** Frozen on 2026-12-05 in FREEZE-JOIN-CONTRAST-1205.md. The FEED-only pilot ran on dev seeds 9960-9967:
  attempts 2 and 3 were REFUSED and attempt 4 was killed unread. The deciding read never ran. No NULL-RECORD is written.
- **What it says about the join: nothing.** The join's benefit on posed problems stays unmeasured, not rejected. The
  pool-level plan (JOIN-POOL-CONTRAST-PLAN-DRAFT-1205.md) covers harm and memory capacity only, and its rung 5b stays on
  hold. The benefit question has no open row.
- **The amendment of 2026-12-11** (join-dose/NOCOIN-ARM-PREDATA-DRAFT-1211.md, signed by C and D) closes with it, never
  run. Its arms (JOIN-NOCOIN, FEED-KEPT) and its bystander read are kept as design text that a later contrast may adopt.
- **Seeds.** 772000-772063 stay unspent. Any later join contrast needs its own sized pre-registration before it touches
  them. OWED: the code still admits them (feed_readout.JOIN_CONTRAST_DECIDING, growth_loop.JOIN_CONTRAST_BLOCK); close
  both in the first change to those files after landing batch 6 (owner: "Finish the revised SNDL Engine in the cloud").
- **Live join.** No live join until a successor contrast answers the same question, and Luan says yes.
