# G3 growth challengers from the 12-21 research (SCA-SNN, SANE, HLOP): DESIGN r3, 2026-12-21

**Status:** r3. Lenses A and B ran on r0 (b18d5d3e3) and both said CONFIRM WITH CHANGES; every point is folded
(section r1, at the end, lists them; overclaiming sentences are corrected in place). The round-2 lenses on r1 both
said CONFIRM WITH CHANGES; section r3 folds them. Lenses on r3 NOT run: the builder cannot start reviewers, so the
owner runs them. No seed is claimed. Disclosed (r3, A7): before r3 the
fixture reds ran on dev seed 9000, a seed of (h)'s setting half (red 10 ran ii.xor's full fixture loop there; see
r3); from r3 every fixture that registers a challenger runs on dev seed 9016, in no family, and reds 1-2 (no
clone) stay on 9000. Built behind this note, dormant: the CLONE and CLONE_PERM challenger
arms (D2; build record in D2.12). Not built: (a) is DESIGN ONLY (D1), and (c) is REJECTED for G3 (D3). This note
is not a pre-registration: it registers no run (D2.8 names what a pre-registration of the challengers must do).

**Sources.** `/mnt/project-files/research-1221/SUMMARY-1221.md` and `G3-G10-growth-selection.md`: B2 SCA-SNN (read
**full**), B3 SANE (read at **passage** depth, sec. 4.1-4.2.3) with SENN (**snippet** only), B4 HLOP (read at
**abstract** depth only). The frozen plan is `g3-growth-loop.md` (2.1-2.16 and amendments A1-A6 through (n)).

**Constraints in force.** P4b never-forget: nothing solved may be lost, and growth must make the brain measurably
more capable. Luan, 2026-12-15 21:58Z: "Do not train the brain for the benchmark but rather refine a solution using
the engine to help it solve problems dynamically". Luan, 2026-12-06 19:18Z: "...pick the neuron sets that would help
solve a new problem set, if the problem cannot be solved with existing neurons then it will grow more neurons to do
so". P2 one mechanism. P3 dated rows. P7: surrogate-gradient (BPTT) trainers are not adopted.

## 0. What G3 does today (the frame for all three)

- The loop diagnoses, grows ONE whole batch, then attempts (E = 400, early end on the first stable-10 run). It grows
  only on a CAPACITY or STATE kind, and it re-diagnoses after every batch. The batch is fixed at the pose: BATCH9 is
  8 E units and 1 I unit (2.7), and SINGLE is 1 unit. The budget is charged per whole batch (first = 52, BETA None).
- A candidate starts from V5's flat row `[0.1] * 52`. It is trace-trained by `trace_train` (local rule, fixed
  random feedback B). K = 4 candidates per slot, and Eq. 6 on the validation residual keeps one (V3).
- A grown unit's `w_in` is frozen at admission. Its `out` is born at zero and learns only through
  `chat_grown_deposit` (R-STDP), clipped to its Dale sign.
- Never-forget holds by REFUSAL. On the solo arm path the port holds one problem; the carried route (r3, A4) is
  blocked by H5 (`CARRIED_CHECK_OPENED` None) and by `taught_problems.BETA` None. In the held cells, trial-then-commit
  needs zero loss item by item; guard 2 refuses any change to an incumbent unit; `GrowthLoop._grow` refuses
  `kept != before`; and `silent_source` refuses a new unit that fires on any held text.
- Amendment (g): unhelpful admitted units can block solves (dilution). A grown-arm NULL reads INCONCLUSIVE AS TO
  CAUSE until the separating reading, owed by 2026-12-31.

## D1. (a) Novelty-scaled growth (SCA-SNN): DESIGN ONLY

**What it is.** New-task data runs through each old population. A scatter statistic A gives the new-neuron count
`NUM = M(1 - e^{-alpha A})`. Old neurons keep their inputs frozen and gain only output synapses. Unrelated old
neurons are disconnected.

**Why it is not built.**
1. G3 already applies the principle, and in a finer form. Growth is zero while the certificate says the current
   code suffices. It is one batch at a time while it does not, and it is re-read after every batch. "Freeze inputs,
   add outputs only" is already the grown-unit contract. SCA-SNN's formula is a guess made before growth about the
   same question that the certificate answers by measurement after each batch.
2. The formula's count can act in only two ways, and neither adds capability. Used as a CAP, it stops growth
   earlier than the certificate would: the problem pauses UNSOLVED while the certificate still says CAPACITY.
   Used as a BATCH SIZE above one batch, it admits units before the certificate has re-read the code, which is
   the dilution that (g) names. The batch is also fixed at the pose (a re-pose with another arm or k is refused).
   The cap's only possible gain is avoiding dilution, and (g) says the separating reading must come first. SINGLE
   (batch 1) already covers the granularity question.
3. It is degenerate on every runnable cell. On the solo arm path the port holds one problem (the carried route is
   blocked by H5 and by BETA, r3), and each (seed, arm) starts
   from a fresh learner. There is no old population, so A has nothing to compare against. This is ARGUED from the
   code paths, not measured.
4. P2. `growth/similarity_sized_growth.py` already holds this lever (`recruit_cap(novelty)`). Its rate `k` is
   1/(running mean novelty), so its first use reads about 63% of `cap_max` whatever the novelty is (its own
   docstring). A count cap would also be a second stop rule or a second budget rule. Budget values are G2's, and the
   stop rule has one door (`GrowthLoop(stop_rule=...)`, `STOP_RULES`).
5. Luan's constraint. `alpha` (or `M`) would be a free constant set on the benchmark problems.
6. P7. SCA-SNN trains by surrogate-gradient BPTT, so only its structure rule could be taken (research B2's risk).

**What would unblock it (the named hook).** First the carried route opened (amendment (h) item 5; r3: blocked by H5's
`CARRIED_CHECK_OPENED` and by BETA, both None) and (g)'s separating
reading. Then a graded statistic that is not the certificate, with its rate fixed by a rule before any data. It
would enter as a third `stop_rule` key, through the same door as "band" (P2, one stop rule), and never as a second
budget. The "disconnect unrelated old neurons" half is routing (G10 rung C). It conflicts with (h) item 6 ("the
problem id never selects units at read time").

## D2. (b) Clone-then-specialise (SANE): BUILD as two unregistered challenger arms

**D2.1 The translation.** A slot's candidates start from an EXISTING unit's input row instead of V5's flat row.
They are then specialised by the same `trace_train` against the current residual, with the same K and the same Eq. 6
selection. Only the start row changes. Threshold, window, tau, eta and epochs stay the source's registered TRAIN
values. The candidate streams stay V7's, `_unit_stream("candidate", seed, uid)`, so CLONE and TARGETED are paired by
common random numbers. A clone keeps its parent's Dale sign: an E slot clones an E parent, and the batch's I slot
clones an I parent (2.7's layout is unchanged). `out` is born at zero, as registered (D2.6).

**D2.2 The parent rule (one draw).** The candidate parents are the segment's active, unlinked units (a linked unit is
evaluated only by the cascade). Each is scored with the candidates' own scorer: the Eq. 6 `contribution` of its
feature on the draw's validation residual. Parents are the units with score > 0, ranked by score, with ties going to
the lowest unit_id. Among the slots of one sign, the j-th slot takes that sign's j-th ranked parent, cycling. A slot
with no parent of its sign starts flat. Every unit scored pays `len(validation)` evaluations (2.6: search is paid in
the same currency). The parent rule adds no constant. Cycling, disclosed (r1, A4): when ONE parent of a sign is
eligible, every slot of that sign clones it. All 8 E slots of a BATCH9 batch then start from one row and differ only
in their K candidate streams; with D2.6's duplicates, one batch can admit up to 8 units with that parent's feature.

**D2.3 The control CLONE_PERM.** It uses the same parent for each slot, but the parent's row is permuted over the
input lines by the parent's own stream, `_unit_stream("clone-perm", seed, parent_id)`. The permutation is fixed per
parent, so wherever "best" would reuse a parent, "perm" reuses the same twin. The multiset, norm and magnitude of the
weights are kept; which lines carry them is destroyed. TARGETED is a FLAT start (V5's `[0.1] * 52`, then
trace-trained), not the research's zero-init comparator (r1); no zero-init arm is built. A "random eligible parent"
arm is named here but NOT built.

**D2.4 Identical by construction.** On the same learner state, a draw whose segment holds no eligible parent gives
the same units as TARGETED's draw. Its evaluations are the same too when the segment is empty. The arm path starts
with an empty segment, so every first batch is TARGETED's, byte for byte. Every door is TARGETED's: the pose, the
admission ticket, guard 2, `kept != before`, the budget and the certificate.

**D2.5 Never-forget (P4b).** The clone rule READS a parent at the draw and never writes it. The clone is a new unit
admitted through the same door. Its `out` is born at zero, so at admission the label drives are unchanged
(`retention_read`: "this read cannot move across an admit alone"). After admission the parent is exactly as plastic as
any incumbent unit under TARGETED: its `out` keeps learning by the deposit. Guard 2 and `kept != before` still refuse
any change to an incumbent unit during an admission. This is ARGUED from construction: no loop test admits a real
clone (D2.6), so those doors are exercised on flat-start admissions only, never on a clone's.

**D2.6 What the clone does NOT give (disclosed).**
- The research's "carries information on its first tick" is NOT met (r1; r0 said "half met"). CLONE changes only
  the start row of the candidates' training. The kept unit's `out` is born at zero, as every grown unit's is, so it
  moves no drive until `out` learns. Copying `out` would double the parent's drive at birth. A Net2Net halving
  (`function_preserving_growth.duplicate_unit`) writes the parent, which guard 2 refuses. SENN's function-preserving
  growth is therefore not taken.
- Duplicates, disclosed (r1, lens B). Specialisation often leaves the clone's feature EQUAL to its parent's. Lens B,
  on planted one-line parents (fixture, exposed dev seed 9000): at input weight 5.0, 9 of 9 kept clones had the
  parent's validation feature; at 1.2 to 2.0, 5 to 9 of 9; CLONE_PERM, 0 of 9. So CLONE can admit units that add no
  feature the segment lacks, which is (g)'s dilution case. Each spend row's `same_as_parent` (per slot) records it.
  r3 (lens B): the comparison is exact (bit-equal validation features); False means "not bit-equal", never
  "distinct" (a clone off by one float step reads False).
- On the arm path the parents are the SAME problem's earlier units. That is SANE's mechanism, not its purpose (old
  settings kept apart from new ones). The cross-problem form waits on the carried route (blocked by H5 and by BETA, r3).
- In the carried form, `silent_source` would refuse every clone that still fires on a held text. A clone inherits
  its parent's biases (research B3's risk), so the clones of units that fire on held texts would be the ones refused.
  That is ARGUED, not shown: the carried form is not built, and no red runs `silent_source` over a clone source.
- Where no unit is selective (the RSI finding: about 98% of units fire on all four items or on none), CLONE
  degenerates to TARGETED. `clone_parents` and r1's `cloned` count on the spend rows record how often a parent
  was used.
- SANE's merge is never taken (it breaks P4b).
- Construction observation from the fixture loop of red 10 at r0 (ii.xor, exposed dev seed 9000, fixture TRAIN
  with 2 epochs, k = 1; not a reading: `solved` and `state` were not read, the spend rows were seen). No admitted
  unit was ever an eligible parent. Each was either dead or fired at one latency on all 16 validation presentations
  (a constant feature scores 0). So every slot of every batch started flat: CLONE drew the same units as TARGETED
  at every draw, and its spend rows differ from TARGETED's only in evaluations (the scored pool) and in the tags.
  No loop test therefore admits a real clone: a clone is exercised at the source (reds 6-9, 16), never through
  `GrowthLoop`'s doors. Whether the registered TRAIN (20 epochs, K = 4) admits any selective unit is NOT looked at.
  D2.8's dev smoke reports it first, from the spend rows' `cloned` counts.

**D2.7 The code** (`instruments/growth_campaign.py` only; no new module, no new import).
- `targeted_source(..., clone=None)`. None keeps today's source byte for byte. "best" is CLONE and "perm" is
  CLONE_PERM. Any other value is refused. Combining clone with `shuffle` (C10), `masked` (cell a) or `negatives`
  (cell b) is refused: none of those is registered. r1: a clone value is also refused (PermissionError, before any
  draw) unless `CHALLENGER_RECORDS[name]` registers that challenger for the arm's seed (`_challenger_record`). The
  mechanism is guarded, not only the name: r0 let `run_arm("TARGETED", source=targeted_source(arm, clone=...))` run
  an unregistered clone with no row tag.
  `source.parents` holds each draw's parent id per slot (None = flat start), and r1's `source.same_as_parent` whether
  the slot's kept unit has its parent's validation feature (None = flat start). Both are set on every source, as
  `agreement` is, and appended only under clone. The source still returns `(units, evaluations)`.
- `CHALLENGERS = {"CLONE": "best", "CLONE_PERM": "perm"}`. The names are not in `ARMS`, so `run_arm` and `arm_home`
  refuse them. Both are unchanged.
- `CHALLENGER_RECORDS = {"CLONE": None, "CLONE_PERM": None}`. r1: an entry is
  `{"prereg": the path of the dated pre-registration that registers the arm, "seeds": the seed block it registers}`,
  a non-empty tuple of int seeds inside G3's block. None, r0's bare string and every other shape are refused, and so
  is a seed outside the block. It is entered only by that pre-registration, never by hand.
- `run_challenger(name, arm, ledger, ...)`. It refuses an unknown name (ValueError), and through the clone source an
  unregistered one or a seed outside its block (PermissionError), before anything is written. It then runs
  `run_arm("TARGETED", ..., source=...)` with the clone source wrapped so that every spend row carries fields no rule
  reads: `challenger`, `clone_parents`, and r1's `cloned` (the batch's count of slots that took a parent),
  `same_as_parent` (per slot) and `overrides` (the `train` and `k` values that differ from V5's and V3's; {} when none
  does). It returns run_arm's outcome. `train` and `k` default to V5 and V3; fixtures pass smaller ones. `run_arm`'s
  docstring "(fixtures only)" names run_challenger as its one other caller.

**D2.8 The registration hook (no seeds registered here).** A dated pre-registration does these things.
1. It enters `CHALLENGER_RECORDS[name]` as `{"prereg": its own path, "seeds": the seed block it registers}` (r1).
   The clone source refuses any other shape and any seed outside the block, so the record is the one key to the
   mechanism.
2. Its first step is a DEV SMOKE (r1; this rule is pre-committed here). CLONE and CLONE_PERM run at the registered
   TRAIN and K (V5's 20 epochs, V3's K = 4) on exposed dev seeds that the record names. From the spend rows it
   reports the share of slots that took a parent (`cloned`), per batch and over all, and the share of cloned slots
   whose `same_as_parent` is True. If CLONE's share is zero (no slot of any batch on any smoke seed took a parent),
   both arms are DELETED (D2.9's "or deleted"; CLONE_PERM is only CLONE's control) instead of registering a
   confirmatory block: a challenger that never clones is TARGETED by construction (D2.4). Only after a non-zero
   share does a later dated line claim a fresh seed block on the board and add it to the record.
3. It widens `arm_home`'s arm check to registered challengers. That is owed and not built, and 2.12a's per-arm child
   driver is not built for the six registered arms either.
4. It fixes the contrasts, for example `D_clone = R(TARGETED) - R(CLONE)` and `D_struct = R(CLONE_PERM) - R(CLONE)`
   (superiority, ruling 9, mean >= one batch), with admitted counts disclosed beside each contrast ((g) r2). PAIRS
   (r1; C10's rule in addendum (f), g3-growth-loop.md, pre-committed here): a seed on which a challenger arm never
   cloned (every spend row's `cloned` is 0) is not a pair for any contrast with that arm, because there the arm drew
   TARGETED's units. Each contrast is computed over its pairs and says so. A minimum number of pairs is fixed by the
   pre-registration from the dev smoke, before any confirmatory read; below it the contrast reads INCONCLUSIVE.
   r3 (lens A): "cloned" is decided before the arms diverge (CLONE runs exactly as TARGETED until its first
   clone), so a contrast over cloned pairs estimates the effect GIVEN a clone, not CLONE's effect over all seeds.
   Dropping zero-share pairs is acceptable only with that pairs minimum fixed before any confirmatory seed, and
   an INCONCLUSIVE contrast is never read as a null.
   Replacement seeds are used only under a rule written beforehand.
5. It names the gates owed before any confirmatory run. They are the ones TARGETED owes: G2's stack repair (#2135)
   and C16's re-run on it, and the eligibility screen re-run under whichever reader the T131 contest adopts (the named
   dependency of 2026-12-05). And (g)'s separating reading. (g) r2's own trigger is a first null: "After a FIRST
   grown-arm null read INCONCLUSIVE under this line, no further confirmatory grown-arm seed is spent until that
   reading is registered." This note's own choice is stricter (r1): no confirmatory challenger seed is spent until
   the separating reading is registered, null or not, because CLONE can admit duplicates (D2.6), which is (g)'s
   dilution case.

The held-cell form (`silent_source` over a clone source, `run_held_arm(clone=)`) is owed and not built.

**D2.9 Dated P3 row.** CLONE and CLONE_PERM are dormant by design. Owner G3. Reason: "awaiting a dated
pre-registration (seeds, contrasts, the gates owed)". Dated 2026-12-21, expires 2027-03-31
(`CHALLENGER_P3_EXPIRES`): by then they are registered or deleted. r1: a test reads the date against today and
reds after it unless every record is set (`test_the_challenger_p3_row_has_not_outlived_its_expiry`).

**D2.11 P2 (one source, one survivor).** CLONE adds no source and no trainer. It is one keyword on
`targeted_source`, and its candidates are trained by the same `trace_train`. The keyword is the A/B instrument that
P2's honesty guard asks for; it is not a merge. Exactly one start survives the contest. Either CLONE is adopted by a
dated amendment (the flat start then lives on only as CLONE's no-parent case, and `clone=None` is deleted), or the
clone code is deleted. The unit-source row (`g3-unit-source-row-DESIGN-1207.md`: `selective_w0` and the witness form
in `trace_train`) answers the same RSI finding with another start, and its counted read stands INCONCLUSIVE (not
sized). The two are rivals for the start row, and a contest decides between them, never a flag. r1 (A8): both
rivals run against ONE shared TARGETED control (the same TARGETED runs on the same seeds), and deleting the losing
start is committed here, whichever it is. Composing them (clone a parent, then train in the witness form) is not
built.

**D2.10 Reds** (`tests/test_g3_challengers.py`; intents committed before the build).
1. The default source's draws equal a sha256 taken on the PRE-BUILD code, with an empty segment and with planted
   eligible parents. The pin is keyed to linux/x86_64; another platform skips, disclosed (port-golden rule).
2. Platform-free: with eligible parents planted, the default source's output equals its empty-segment output.
3. The challenger names are not in ARMS, and `run_arm` and `arm_home` refuse them.
4. `run_challenger` refuses an unknown name (ValueError) and an unregistered one (PermissionError), with nothing
   written and the arm untouched. The records are empty, and the P3 date is pinned.
5. Refusals: an unknown clone value, and clone with shuffle, masked or negatives.
6. CLONE: with a planted segment, the parents follow the rule (sign-matched, ranked, ties to the lowest id,
   dead/silenced/linked never parents, cycling). Every kept unit equals a re-built trace_train from its parent's
   row with V7 streams and the Eq. 6 pick. The evaluations include the scored pool.
7. CLONE_PERM: same parents; each start is the parent's row permuted by the parent's own stream (same multiset).
8. With no eligible parent, the clone's units equal the default's (the first-batch identity), and every slot reads
   None.
9. Parents are read only: the learner's codec digest and its port are unchanged after clone draws.
10. Under a test-only registration, every spend row of a `run_challenger` run carries the challenger name and one
    parent entry per slot, and the first batch has none. No outcome is read. r1: the registration is the dict
    record, and every row also carries `cloned` (equal to its count of parent entries), one `same_as_parent` entry
    per slot (None exactly at a flat start) and `overrides` ({"epochs": 2, "k": 1} for the fixture).

r1 reds (intents committed at 66aadb35a, xfail strict, before the fixes at b0a1530f4). Reds 6-9 now register by
monkeypatch (fixture seed only).
11. The clone source itself refuses an unregistered challenger before any draw:
    `run_arm("TARGETED", source=targeted_source(arm, clone=...))` writes nothing and changes nothing.
12. A record that does not name a pre-registration and a seed block is refused by the source and by `run_challenger`,
    with nothing written: r0's bare string, a missing or empty field, a list, a bool or an out-of-block seed, an extra
    key, an empty dict, 0.
13. A registered challenger refuses a seed outside its block.
14. A registration does not admit an unknown start, shuffle, masked or negatives.
15. The P3 expiry is read against today (passes now; reds after 2027-03-31 unless every record is set).
16. `same_as_parent` per slot equals the recomputed feature equality against the PARENT (never the permuted twin), and
    every flat slot reads None. On red 16's planted fixture it reads True on all 5 CLONE slots and False on all 5
    CLONE_PERM slots, so the red sees both values.
17. This note is in `sample_size_gate.NOT_PREREGISTRATIONS`, and the gate reds nothing on it.

## D3. (c) HLOP: REJECT for G3

1. **What it would protect does not belong to G3.** A grown unit's input row is frozen, so there is nothing to
   project. Its only plastic weights are `out` onto the SHARED label neurons, and they learn by the readout's
   deposit rule. A projection there replaces R-STDP, and "a rule replaces R-STDP only by winning G-R5" (G5's
   contest). (g) states that a readout change enters G3 only as a named challenger, "never as a change to the
   incumbent learner".
2. **It misses the main interference path.** That path is the shared frozen-code readout. Amendment (h) item 6
   records the fixture: "teaching c1d on a learner whose frozen code solved i.S0C0 loses all 8 of its taught items
   through the shared frozen readout". Projecting the grown `out` would leave that path open. Closing it means
   changing the chat learner's own deposit, everywhere.
3. **The local constraints break its premise.** Dale's clip (E >= 0, I <= 0) after a projected update can put back a
   component in the protected subspace. The plasticity stack's writes are not deposits and would not be projected
   (and `plasticity_rule_stack.py` is not to be touched). The projection state would be new learner attributes,
   which the TrialFork's closed list and the learner codec refuse (a schema change).
4. **The guarantee does not fit.** "Nearly zero" forgetting is not G3's zero-loss commit. Never-forget already holds
   by refusal, so HLOP could only be a capability lever (fewer refused trials), and only in the carried form, which
   is BLOCKED by H5 (`CARRIED_CHECK_OPENED` None) and by BETA None (r3; it said "the one-problem port").
5. **P2.** Protection of solved reads already has its designed homes: trial-then-commit on the arm path, and frozen
   scopes on the posed path (unit-output-path DESIGN r1, R-SCOPE-FROZEN). A projection would be a third.
6. **Evidence depth and P7.** The source was read at abstract depth only. Its evidence is for HLOP combined with
   gradient-trained SNNs, including feedback-alignment variants (research B4; r1, A7), and surrogate-gradient
   training is outside P7. HLOP on R-STDP deposits is untested as far
   as this read goes. The Hebbian projection itself is local and not forbidden.

This is not a verdict on HLOP as a readout rule. REFERRED 2026-12-21 (r1, A7) to G5's G-R5 contest as a recorded
suggestion: HLOP as a projected deposit for the shared readout, to be weighed there after a full read of the method
(B4 was read at abstract depth only). "A rule replaces R-STDP only by winning G-R5." This branch edits no G5 file;
the referral reaches the G5 thread through the owner.

## Questions for lens A (claim integrity; P4b first)

- A1. Is BUILD right for (b) when the arm-path parents are the same problem's units (SANE's mechanism without its
  purpose)? Or should (b) be DESIGN ONLY until the carried form exists?
- A2. Is the zero `out` the honest translation, and is "first tick" correctly marked half met (D2.6)?
- A3. Is CLONE_PERM the right structure control? Should the random-eligible-parent arm be built too?
- A4. The parent rule. The bar is score > 0, and uncentred Eq. 6 passes almost any non-constant feature. Matching
  is by sign, with cycling. Would the research's batch-level clone (slot i from the best batch's slot i) be more
  faithful? It needs batch membership, which is on the ledger's birth rows, not on the segment.
- A5. Is D2.5's never-forget argument complete for the arm path, and are D2.6's carried-form limits stated rightly?
- A6. Is 2027-03-31 the right P3 expiry, given the gates owed before any run?
- A7. Do you agree with D1 (DESIGN ONLY) and D3 (REJECT)? Should D3 instead go to G5 as a recorded suggestion?
- A8. P2 (D2.11). Is the keyword acceptable as the A/B's instrument, and is the rivalry with the unit-source row
  stated rightly?

## Questions for lens B (code as built)

- B1. Do reds 1 and 2 prove that the default path is unchanged? The win32 pin is owed from the owner's machine.
- B2. Does every refusal fire before any row, draw or write? (Unknown or unregistered challenger, bad clone value,
  clone with shuffle, masked or negatives.)
- B3. The clone source returns a 2-tuple; run_challenger's wrapper returns a 3-tuple and is never handed to
  `silent_source`, which unpacks two. Is that safe?
- B4. Are the evaluations right (pool x validation added; the default adds 0)?
- B5. Is the docstring change to `run_arm` the only edit to a frozen runner?
- B6. Gates: no learning-verb names, no augmented assignment on weight names, no new module or import. Do the 11
  bookkeeping gates stay green?

## D2.12 Build record (2026-12-21; r0 at b18d5d3e3, lenses A and B on r0 folded in r1; lenses on r1 owed)

Built as D2.7 in `instruments/growth_campaign.py`: `_clone_starts`, `targeted_source(clone=)`, `CHALLENGERS`,
`CHALLENGER_RECORDS`, `CHALLENGER_P3_EXPIRES` and `run_challenger`, plus `run_arm`'s docstring. Red 10 also
checks that every loop draw paid for scoring the whole admitted segment, which shows the loop reaches the parent
rule. The pre-existing red `test_r_band_sites_every_out_write_site_is_bounded_or_exempt_with_a_reason` (unlisted
site `growth_campaign:c16g_units`) fails at d4829a963 too. It is not touched here.

r1 (reds 66aadb35a, fixes b0a1530f4): `_challenger_record`; `targeted_source(clone=)` refuses an unregistered
challenger, a record of another shape and a seed outside the block, before any draw; `_clone_starts` also returns
each parent's validation feature; `source.same_as_parent`; `run_challenger`'s tag adds `cloned`, `same_as_parent`
and `overrides`; the note joins `sample_size_gate.NOT_PREREGISTRATIONS`. The default source is still byte-identical
(red 1; its pin, re-measured on a `git archive` of d4829a963, is unchanged).

`harness_sha()` hashes growth_campaign.py (with growth_loop.py), so this landing, r0's build and r1's alike, moves
the harness sha. Any campaign run resumed across it is VOID through `void_on_crossing` (posed carrier binding rule
D), TARGETED's runs included, not only the challengers'. No challenger run exists: none is registered.

## r1 (2026-12-21): lens folds

Verdicts on r0 (b18d5d3e3): lens A (claim integrity, P4b first) CONFIRM WITH CHANGES; lens B (code as built)
CONFIRM WITH CHANGES. Every point is folded. The reds came first, in their own commit (66aadb35a, xfail strict),
then the fixes (b0a1530f4), then this text. Sentences that overclaimed are corrected in place above, marked r1.

1. **The registry guarded the name, not the mechanism (A and B, MED).** `run_arm("TARGETED",
   source=targeted_source(arm, clone="best"))` ran an unregistered clone with no row tag, so r0's "every runner
   refuses them" was false. Now the clone source itself refuses (PermissionError, before any draw) unless
   `CHALLENGER_RECORDS[name]` is a registration: `{"prereg": the pre-registration's path, "seeds": the seed block it
   registers}`, a non-empty tuple of int seeds inside G3's block, holding the arm's seed (`_challenger_record`).
   r0's bare-string record and every other shape are refused. `run_challenger` relies on the same refusal. Tests
   register by monkeypatch, each for itself, on the fixture seed. Corrected: the module docstring, the registry
   comments and D2.7. ADDED beyond the ask, for A and B to rule on: the seed-block check itself (a registered
   challenger runs only on its block's seeds). D2.8 point 2 says how the dev smoke fits it.
2. **The P3 expiry was only a pinned string (MED).** A test reads it against today and reds after 2027-03-31 unless
   every record is set: the form of `test_band_keyed_stop.py` and `test_grown_output_band.py` (D2.9, red 15).
3. **No rule for a CLONE run that never clones (MED).** Two rules are pre-committed in D2.8: the dev smoke at the
   registered TRAIN and K, where a zero share of CLONE's slots taking a parent deletes both arms instead of
   registering a confirmatory block (point 2); and C10's pairs rule, under which seeds where a challenger never cloned are not pairs and a
   contrast below a pre-fixed minimum of pairs reads INCONCLUSIVE (point 4). Each spend row now carries `cloned`,
   the batch's count of slots that took a parent.
4. **The first tick was overclaimed, and duplicates were not disclosed (MED).** D2.6 now says the first tick is NOT
   met, because CLONE changes only the start row. D2.3 now says TARGETED is a flat start, not zero-init. D2.6
   discloses, with lens B's fixture numbers, that specialisation often leaves the clone's feature equal to its
   parent's, so CLONE can admit duplicates ((g)'s dilution case). Each spend row now carries `same_as_parent` per
   slot (red 16).
5. **sample_size_gate red R-NO-SECTION on this note (LOW-MED).** The status line says the note registers no run,
   and the note is in `NOT_PREREGISTRATIONS` with that reason (the GROWN-CASCADE-DESIGN-1205.md precedent; red 17).
   `sample_size_gate --assert` goes from 8 reds to the 7 R-NO-SECTION reds that pre-exist at d4829a963.
6. **`run_challenger`'s train/k overrides left no trace (LOW).** Each spend row now carries `overrides`: the `train`
   and `k` values that differ from V5's and V3's ({} when none does).
7. **The pin did not record its environment (LOW).** Its comment now names it: linux/x86_64 in the cloud build
   container (/home/claude/venv, CPython 3.14.6 free-threading, torch 2.15.0+cu132, numpy 2.5.5 with scipy-openblas
   0.3.34.237.2, native 62bb43d42ca5). It was re-measured on a `git archive` of d4829a963 and gave the same digest.
   The win32/AMD64 pin is owed from the owner's machine, measured on d4829a963; a pin taken on a later commit would
   test the build against itself. Not a re-pin: the value is unchanged.
8. **harness_sha (LOW).** D2.12 now says it: `harness_sha()` hashes growth_campaign.py, so any campaign run resumed
   across this landing is VOID through `void_on_crossing`.
9. **Wording.** (A5) D2.6: "CLONE equalled TARGETED" is now "the same units at every draw, spend rows differing in
   evaluations and tags"; "no outcome was looked at" is now "`solved` and `state` not read, spend rows seen";
   "exactly the ones refused" is marked argued, not shown. The status line says no REGISTERED seed. D2.8 point 5
   quotes (g)'s trigger ("after a FIRST grown-arm null") and states the stricter rule as this note's own choice.
   D2.5 and D2.6 say that no loop test admits a real clone. (A7) D3's last paragraph is now a dated referral to G5's
   G-R5, and D3.6 adds "including feedback-alignment variants". (A4) D2.2 discloses cycling: one eligible parent of
   a sign starts every slot of that sign. (A8) D2.11: both rivals run against one shared TARGETED control, and
   deleting the losing start is committed.

Questions for the r1 lenses:
- A, B. Keep the seed-block check (fold 1), which goes beyond the ask? It makes the dev smoke a registration of its
  own (D2.8 point 2).
- B. `same_as_parent` is exact float equality of the validation feature on the draw's rows. That matches the
  fixture's duplicates; a tolerance would be a new constant. Is exact right?
- A. The smoke deletes on a share of exactly zero. A small positive share is left to the pairs rule's minimum
  (D2.8 point 4) rather than to a second constant. Is that enough?

## r3 (2026-12-21): round-2 lens folds (lenses A and B on r1: CONFIRM WITH CHANGES)

Order: this section's intents and the reds first (own commit, xfail strict, each run with --runxfail and seen to
fail for its own reason), then the build, then the in-place corrections. Intents:

- **A6 (record seeds).** `_challenger_record` admitted any seed of 9000-9999, so a dev smoke could be registered on
  (h)'s setting and check halves (9000-9015), on the confirmatory family and its reserve (9400-9415) or on another
  registered family. Intent: a record whose seed block touches 9000-9015, any of `FAMILIES` (9400-9415, feed
  9200-9215, T1 9300-9315, retention 9440-9455) or the old block 9100-9115 (`EXPOSED_F32`, `WITHDRAWN`) is refused
  with nothing written. Red: `test_a_record_holding_a_registered_family_or_h_half_seed_is_refused` (15 seeds).
- **A7 (status line).** "No registered seed is claimed, run or read" was untrue: red 10 ran ii.xor's full fixture
  loop on seed 9000, a seed of (h)'s setting half. Intent: move every registering fixture to dev seed 9016 (in no
  family, outside 9000-9015; the A6 refusal would refuse 9000 anyway), keep every assertion, and disclose what ran
  on 9000 before r3. Reds 1-2 stay on 9000: their digest was taken there, and they draw from no clone.
- **A4 (stack-2 part).** "one-problem port" (status of the carried route) is stale: the carried route is now
  blocked by H5 (`CARRIED_CHECK_OPENED` None) and by `taught_problems.BETA` None. Intent: say so in place.
- **B (nit).** `run_challenger` says its refusals fire "before anything is read", but the registration check reads
  `arm.seed`. Intent: "before any draw, row or write".
- **Lens A (estimand).** Record that conditioning on "cloned" happens before the arms diverge, so a contrast over
  cloned pairs estimates an effect GIVEN a clone; deleting zero-share pairs is acceptable only with a pairs minimum
  fixed before any confirmatory seed; INCONCLUSIVE is never read as a null. **Lens B.** Exact `same_as_parent` is
  kept; False means "not bit-equal", not "distinct".

**As built (r3).** Reds 92dfe540d (A6: 15 seeds, each refused by the source and by `run_challenger` with nothing
written; the registering fixtures moved to 9016), build 677ebed11:
`growth_campaign.CHALLENGER_REFUSED_SEEDS` = 9000-9015, every set of `FAMILIES`, `EXPOSED_F32` and `WITHDRAWN`;
`_challenger_record` refuses a record whose block touches it (after the shape check, before the arm's seed check);
`run_challenger`'s docstring now says its refusals fire "before any draw, row or write (the check reads only the
record and `arm.seed`)". A7: red 10 keeps every assertion on 9016 (spend rows tagged, `cloned` equal to the
parent entries, `overrides` {"epochs": 2, "k": 1}, the first batch flat, every draw paid the segment's scoring);
the r1 and r2 notes' fixture numbers (lens B's planted-parent counts, D2.6's construction observation) were taken
on 9000 and are not re-measured. What ran on seed 9000 before r3: red 10's ii.xor fixture loop for CLONE and
CLONE_PERM (TRAIN with 2 epochs, k = 1; spend rows seen, `solved` and `state` never asserted), and reds 6-9 and 16
on planted segments; no grown size at solve was read, so (h)'s setting-half quantity is untouched. Dev seed 9016
is now exposed to these fixtures (no family claims it). The dev smoke (D2.8 point 2) must name dev seeds outside
`CHALLENGER_REFUSED_SEEDS`.

**Dated 2026-12-21 (win32 pin).** The owed win32/AMD64 pin was measured by the PC keeper on d4829a963 (lane
pre102-1221, native key 9928c813e5e4, CPython 3.15.3): empty and planted digests both 466bae71..., byte-identical to
the linux/x86_64 pin. Added as a second PRE_BUILD_DIGEST row (the measured value, not a re-pin of an existing row).
Record /mnt/project-files/g3-pin-measure-1221.txt.

**Dated 2026-12-31 (A+B).** The door named in D1 (`GrowthLoop(stop_rule=...)`, `STOP_RULES`) is retired with the band stop. A
later stop rule brings its own argument, still as the loop's one stop (P2).
