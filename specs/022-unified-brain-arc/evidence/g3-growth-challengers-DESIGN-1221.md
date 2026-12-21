# G3 growth challengers from the 12-21 research (SCA-SNN, SANE, HLOP): DESIGN r0, 2026-12-21

**Status:** r0. Lenses A and B NOT run on this note: the builder that wrote it cannot start reviewers, so the owner
runs them. No seed is claimed, run or read. The only runs are fixture reds on the exposed dev seed 9000. Built
behind this note, dormant: the CLONE and CLONE_PERM challenger arms (D2; build record in D2.12). Not built: (a) is DESIGN ONLY (D1), and
(c) is REJECTED for G3 (D3). This note is not a pre-registration: it registers no run (D2.8 names what a
pre-registration of the challengers must do).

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
- Never-forget holds by REFUSAL. On the arm path the port holds one problem. In the held cells, trial-then-commit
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
3. It is degenerate on every runnable cell. On the arm path the port holds one problem, and each (seed, arm) starts
   from a fresh learner. There is no old population, so A has nothing to compare against. This is ARGUED from the
   code paths, not measured.
4. P2. `growth/similarity_sized_growth.py` already holds this lever (`recruit_cap(novelty)`). Its rate `k` is
   1/(running mean novelty), so its first use reads about 63% of `cap_max` whatever the novelty is (its own
   docstring). A count cap would also be a second stop rule or a second budget rule. Budget values are G2's, and the
   stop rule has one door (`GrowthLoop(stop_rule=...)`, `STOP_RULES`).
5. Luan's constraint. `alpha` (or `M`) would be a free constant set on the benchmark problems.
6. P7. SCA-SNN trains by surrogate-gradient BPTT, so only its structure rule could be taken (research B2's risk).

**What would unblock it (the named hook).** First the multi-problem port (amendment (h) item 5) and (g)'s separating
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
the same currency). The parent rule adds no constant.

**D2.3 The control CLONE_PERM.** It uses the same parent for each slot, but the parent's row is permuted over the
input lines by the parent's own stream, `_unit_stream("clone-perm", seed, parent_id)`. The permutation is fixed per
parent, so wherever "best" would reuse a parent, "perm" reuses the same twin. The multiset, norm and magnitude of the
weights are kept; which lines carry them is destroyed. TARGETED is the research's "zero-init" comparator (V5's flat
start). A "random eligible parent" arm is named here but NOT built.

**D2.4 Identical by construction.** On the same learner state, a draw whose segment holds no eligible parent gives
the same units as TARGETED's draw. Its evaluations are the same too when the segment is empty. The arm path starts
with an empty segment, so every first batch is TARGETED's, byte for byte. Every door is TARGETED's: the pose, the
admission ticket, guard 2, `kept != before`, the budget and the certificate.

**D2.5 Never-forget (P4b).** The clone rule READS a parent at the draw and never writes it. The clone is a new unit
admitted through the same door. Its `out` is born at zero, so at admission the label drives are unchanged
(`retention_read`: "this read cannot move across an admit alone"). After admission the parent is exactly as plastic as
any incumbent unit under TARGETED: its `out` keeps learning by the deposit. Guard 2 and `kept != before` still refuse
any change to an incumbent unit during an admission.

**D2.6 What the clone does NOT give (disclosed).**
- The research's "carries information on its first tick" is only HALF met. The clone's feature is informative from
  birth, but its readout weight is zero, so it moves no drive until `out` learns. Copying `out` would double the
  parent's drive at birth. A Net2Net halving (`function_preserving_growth.duplicate_unit`) writes the parent, which
  guard 2 refuses. SENN's function-preserving growth is therefore not taken.
- On the arm path the parents are the SAME problem's earlier units. That is SANE's mechanism, not its purpose (old
  settings kept apart from new ones). The cross-problem form waits on the multi-problem port.
- In the carried form, `silent_source` would refuse every clone that still fires on a held text. A clone inherits
  its parent's biases (research B3's risk), so the clones of shared units are exactly the ones refused.
- Where no unit is selective (the RSI finding: about 98% of units fire on all four items or on none), CLONE
  degenerates to TARGETED. `clone_parents` on the spend rows records how often a parent was used.
- SANE's merge is never taken (it breaks P4b).
- Construction observation from the fixture loop of red 10 (ii.xor, exposed dev seed 9000, fixture TRAIN with
  2 epochs, k = 1; not a reading, and no outcome was looked at). No admitted unit was ever an eligible parent.
  Each was either dead or fired at one latency on all 16 validation presentations (a constant feature scores 0).
  So every slot of every batch started flat, and CLONE equalled TARGETED there. Whether the registered TRAIN
  (20 epochs, K = 4) admits any selective unit is NOT looked at. A pre-registration's dev smoke should report it
  first, from the spend rows' `clone_parents`.

**D2.7 The code** (`instruments/growth_campaign.py` only; no new module, no new import).
- `targeted_source(..., clone=None)`. None keeps today's source byte for byte. "best" is CLONE and "perm" is
  CLONE_PERM. Any other value is refused. Combining clone with `shuffle` (C10), `masked` (cell a) or `negatives`
  (cell b) is refused: none of those is registered. `source.parents` holds each draw's parent id per slot (None =
  flat start). It is set on every source, as `agreement` is, and appended only under clone. The source still returns
  `(units, evaluations)`.
- `CHALLENGERS = {"CLONE": "best", "CLONE_PERM": "perm"}`. The names are not in `ARMS`, so `run_arm` and `arm_home`
  refuse them. Both are unchanged.
- `CHALLENGER_RECORDS = {"CLONE": None, "CLONE_PERM": None}`. An entry is the dated pre-registration that registers
  the arm (a non-empty string, as `GO`). It is entered only by that pre-registration, never by hand.
- `run_challenger(name, arm, ledger, ...)`. It refuses an unknown name (ValueError) and an unregistered one
  (PermissionError) before anything is written. It then runs `run_arm("TARGETED", ..., source=...)` with the clone
  source wrapped so that every spend row carries `challenger` and `clone_parents` (fields no rule reads). It returns
  run_arm's outcome. `train` and `k` default to V5 and V3; fixtures pass smaller ones. `run_arm`'s docstring
  "(fixtures only)" names run_challenger as its one other caller.

**D2.8 The registration hook (no seeds registered here).** A dated pre-registration does four things. It enters
`CHALLENGER_RECORDS[name]`. It claims a fresh seed block on the board. It widens `arm_home`'s arm check to registered
challengers; that is owed and not built, and 2.12a's per-arm child driver is not built for the six registered arms
either. It fixes the contrasts, for example `D_clone = R(TARGETED) - R(CLONE)` and
`D_struct = R(CLONE_PERM) - R(CLONE)` (superiority, ruling 9, mean >= one batch), with admitted counts disclosed
beside each contrast ((g) r2). The gates owed before any run are the ones TARGETED owes. They are G2's stack repair
(#2135) and C16's re-run on it, and the eligibility screen re-run under whichever reader the T131 contest adopts
(the named dependency of 2026-12-05). The last is (g)'s separating reading: no further confirmatory grown-arm seed
is spent until it is registered. The held-cell form (`silent_source` over a clone source, `run_held_arm(clone=)`) is
owed and not built.

**D2.9 Dated P3 row.** CLONE and CLONE_PERM are dormant by design. Owner G3. Reason: "awaiting a dated
pre-registration (seeds, contrasts, the gates owed)". Dated 2026-12-21, expires 2027-03-31
(`CHALLENGER_P3_EXPIRES`): by then they are registered or deleted.

**D2.11 P2 (one source, one survivor).** CLONE adds no source and no trainer. It is one keyword on
`targeted_source`, and its candidates are trained by the same `trace_train`. The keyword is the A/B instrument that
P2's honesty guard asks for; it is not a merge. Exactly one start survives the contest. Either CLONE is adopted by a
dated amendment (the flat start then lives on only as CLONE's no-parent case, and `clone=None` is deleted), or the
clone code is deleted. The unit-source row (`g3-unit-source-row-DESIGN-1207.md`: `selective_w0` and the witness form
in `trace_train`) answers the same RSI finding with another start, and its counted read stands INCONCLUSIVE (not
sized). The two are rivals for the start row, and a contest decides between them, never a flag. Composing them
(clone a parent, then train in the witness form) is not built.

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
    parent entry per slot, and the first batch has none. No outcome is read.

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
   is BLOCKED by the one-problem port.
5. **P2.** Protection of solved reads already has its designed homes: trial-then-commit on the arm path, and frozen
   scopes on the posed path (unit-output-path DESIGN r1, R-SCOPE-FROZEN). A projection would be a third.
6. **Evidence depth and P7.** The source was read at abstract depth only. Its evidence is for HLOP combined with
   gradient-trained SNNs, and surrogate-gradient training is outside P7. HLOP on R-STDP deposits is untested as far
   as this read goes. The Hebbian projection itself is local and not forbidden.

This is not a verdict on HLOP as a readout rule. That question belongs to G5's G-R5 contest, after a full read of the
method. Nothing is written there.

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

## D2.12 Build record (2026-12-21; lenses A and B NOT run, owed)

Built as D2.7 in `instruments/growth_campaign.py`: `_clone_starts`, `targeted_source(clone=)`, `CHALLENGERS`,
`CHALLENGER_RECORDS`, `CHALLENGER_P3_EXPIRES` and `run_challenger`, plus `run_arm`'s docstring. Red 10 also
checks that every loop draw paid for scoring the whole admitted segment, which shows the loop reaches the parent
rule. The pre-existing red `test_r_band_sites_every_out_write_site_is_bounded_or_exempt_with_a_reason` (unlisted
site `growth_campaign:c16g_units`) fails at d4829a963 too. It is not touched here.
