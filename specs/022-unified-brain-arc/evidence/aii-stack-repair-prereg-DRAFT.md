# A_ii STACK REPAIR -- make the CANONICAL brain learn A_ii (pre-registration)

> **Status: FROZEN 2026-12-22 at 3cf06f57a; see the FREEZE RECORD at the end** (the file name keeps DRAFT so
> that cites resolve). As first written: DRAFT, pre-data. Lane aii-prereg (thread AII-PREREG), 2026-10-29, written on
> `claude/aii-prereg-1029` off `c4c10b28`. Docs only: no brain, no battery, no run of any kind went into this file.
> Every number below is quoted from a cited record; none was measured here. The only arithmetic computed here is the
> sample-size design in section 4 (stdlib python, exact binomial lattice plus a Monte Carlo check, no brain).
> Fold 1 (2026-10-29, the end of this file) folds the 2-lens panel (#6792, #6831) and the policy-enforcer (#6817).
> Fold 2 (2026-10-29, the end of this file) folds the policy-enforcer's #6893 and its addendum #6904.
> Fold 3 (2026-10-29, the end of this file) re-derives section 4 at alpha_1 = 0.0303964 (launcher D-82) with `tools/aii_o6_design.py`.
> Fold 4 (2026-10-29, Round 5, the end of this file) folds the enforcer's #7019 (2 MAJOR, 4 MINOR, 1 NIT).
> - **Why it exists:** owner #2135 (2026-10-13, answering Q-AII #2134), verbatim selection: *"Fix the stack first"*.
>   Ruling as relayed: G2(ii) and A_ii stay parked; *"first build and measure a repair of how E/I balance, Benna-Fusi
>   consolidation and homeostatic scaling interact so the CANONICAL brain learns A_ii (neuter A/B, reachable red, no
>   safety relaxation); then run (ii) on the repaired brain. G2(ii), G3 C11 on S0C1 and G9 wait on that arc."*
>   The dated note in `g2-taught-problems.md:647-652` (at `c4c10b28`) records the same answer.
> - **Later owner rulings that bind this arc** (handoff-1014:36, :45-49; memory `project-snn-session-handoff-1014.md`):
>   the path ran #2135 -> #2316 -> #2369 -> #2410 -> #2527 -> #2564/#2565. #2527 (verbatim): *"A_ii returns only on a
>   stack that retains"*. #2565 (verbatim selection *"Bouts scale with labels"*) closed retention as "retains within a
>   label-scaled night" (bouts = 7 x label rows) and recorded the A/B shared-weight conflict as the stack's real
>   trade-off; A_ii's blocker is LEARNING. Section 3.1's E5 carries #2527 into the bar.
> - **The gap it closes:** G2 2.18 F7 (on `claude/g2-coverage-1029@4b6bc9ea`, `g2-taught-problems.md:670` and `:681`):
>   A_ii's A4 reading FAILS its registered requirement and "freezes only after that repair". Section 4 below is the
>   REPAIR ARC's own Sample size (P1) section. It is NOT A_ii's or G2(ii)'s P1 section: D-67 (`4b6bc9ea g2:702`) leaves
>   each of those owing its own section in G2 (2.18.2 row P1, `:684`), and they stay owed (section 6, O-11).
> - **Freezes when:** every item in section 6 is closed, the 2-lens panel (lenses A and C) and the policy-enforcer
>   AGREE, and the freezing commit drops "DRAFT" from the title.

## 0. Raising-ambition record (self-apply)

- **Axis:** Depth. The question is fixed by the owner (make the canonical brain learn A_ii without relaxing safety).
  Six candidate rounds failed at it by guessing a mechanism and measuring it. A top practitioner localizes the loss
  first, then edits the one part that causes it.
- **Ladder.**
  - **R1:** freeze one more candidate (round 7's unbuilt H7, extending C6's shared reference to single-row turns) and
    measure it against the old conjunction. This is what rounds 1-7 did, to six candidate nulls.
  - **R2:** first measure, per stabilizer and per turn type, where the taught contrast is lost. The measurement carries
    a planted-stage red. A rule written here, before data, then picks ONE of four candidate diffs that are all frozen
    before stage A runs. The candidate is confirmed on a fresh seed block under a P1-derived sequential design.
  - **R3:** build a reduced model of the stack's per-deposit map that predicts each candidate's contrast ratio R and its
    stable-10 outcome before any brain run. Backtest it on the six recorded nulls C1-C6, then build only the candidate
    it predicts will pass.
- **Pick: R2.**
  - R3 is ruled out by **P2**: a model that predicts `stabilize`'s output re-implements `stabilize`'s dynamics, a second
    mechanism for one job. Its output would also be load-bearing (it chooses the repair), so P8 "What an invented
    method owes" would require its own red, control and attribution. That is a separate arc, not this one.
- **Range.**
  - Control engineering: when several regulators act on one variable, open each loop separately and measure what each
    one removes before retuning any of them (section 2.3, stage A, including the on/off-subset attribution).
  - Adaptive clinical trials (seamless phase II/III): the selection stage freezes its selection rule AND its candidate
    arms before data, and its patients never count toward the confirmatory analysis (stage A and the dev seeds never
    count, section 4).
  - Adversarial auditing: construct the "repair" that passes A_ii by switching safety off (the three-off arm solves
    A_ii, `g2:558-564`), or by turning it down (the attenuated arm), and require the bar to reject both (RD-3, RD-3b).
- **Outside judge** (none of these is the method itself):
  - G2's registered `solved` / stable-10 reading through `taught_campaign.attempt` (`g2:174-178`), written before this arc;
  - the original stack's reproduced failure on the same seeds;
  - the bare learner and the three-off arm, which do learn A_ii through the same harness;
  - B5's constructed non-learners (lr 0, shuffled labels; `g2:211`);
  - the retention instrument of #2565 (`rows/retention-2026-10-14`), proven on retainers 1.0 / overwriters 0.0;
  - the stack module's own self-checks, unchanged;
  - the 2-lens panel and the policy-enforcer.

## 1. What is claimed, and what is not

- **Claim (if MET):** a single edit to one existing mechanism of `PlasticityRuleStack` raises the canonical incumbent's
  per-seed rate of solving A_ii by G2's registered reading (with E2-E5 holding on the same seed) ABOVE the original
  stack's measured rate: it rejects H0 "rate <= 0.221" (the exact one-sided 95% upper bound on the original's 0/12) at
  one-sided alpha_1 = 0.0304 (section 4, "Arc budget"). The incumbent is `taught_problems.canonical_incumbent` (`taught_problems.py:386-398`: the class
  the live brain builds plus the stack `Brain.__init__` attaches, `engine/brain.py:375-380`; B8 proves them equal,
  `taught_campaign.py:343-360`). E/I balance, Benna-Fusi consolidation and homeostatic scaling all stay live, and every
  existing safety bound is unchanged.
- **Not claimed:** that the repaired brain is reliable enough to pass G2(ii)'s all-seeds reading. That reading needs a
  per-seed rate near 1 (0.9725 for an 0.8 chance of 8/8), and no affordable confirmatory n can certify it (section 4,
  "Claim choice"). G2(ii) is the test of that, under its own registration. Also not claimed: anything about G3 C11 or
  G9; recognition quality on live chat; any change to the five `brainstem/` envelope files (not touched, not needed).
- **Lands only on a measured win.** The repair changes what the live brain learns (brain.py:353-363). Only MET licenses
  a landing, and then only through the normal arc: panel, battery, push, after the ruling O-12. Every other disposition
  leaves the live brain byte-identical.

## 2. The stack, what is broken, and the candidate repair

### 2.1 What "the stack" is (code at `c4c10b28`)

`SpikingInteractionLearner._deposit` (`readout/interaction_learning.py:512-565`) runs one R-STDP deposit on ONE
response neuron's input-weight row: `pre_gain` (PRE, `:535`), the reward-gated eligibility delta `n.reward` (`:538`),
then `stack.stabilize` on that whole row (POST, `:558-560`). `interact` (`:628-650`) deposits +1 on the taught target
on EVERY teaching turn (`:647`), and -1 on the learner's own wrong answer only when `pred != tgt` (`:648-649`). A
correct turn is therefore a single-row deposit; an error turn is a pair.

`PlasticityRuleStack.stabilize` (`plasticity/plasticity_rule_stack.py:318-329`) composes, in this fixed order:

| Order | Mechanism | Code | What it does to the row |
|---|---|---|---|
| 1 | base: homeostatic scaling | `homeostatic_plasticity_stack.py:106-139` (`_HomeostaticScaling`) | a soft ceiling. The set-point is calibrated ONCE to `ceiling_factor` (3.0) x the first-sight drive (`:132-133`); scaling acts only when the drive exceeds it (`:135-138`), multiplicatively |
| 1b | base: intrinsic plasticity | `homeostatic_plasticity_stack.py:142-166` | tunes the cell's gain and bias; returns the weights UNCHANGED (`:162`). Not in the owner's three; does not block A_ii (`g2:563`) |
| 2 | E/I balance | `plasticity_rule_stack.py:150-191` (`_EIBalance`) | an iSTDP controller; a multiplicative trim `f = 1 - min(max_trim, k*inhibition)` on the WHOLE row at every deposit (`:187-191`) |
| 3 | Benna-Fusi consolidation | `plasticity_rule_stack.py:194-256` (`_BennaFusiConsolidation`) | deposits `weights - prev` into each synapse's fast beaker, diffuses one step toward the deep beakers, and returns the fast beaker (`:226-240`). The deep beakers start at the weights of the FIRST `consolidate` call (`:217-224`), which are already post-deposit and post-trim, not first-sight weights |
| 4 | BCM metaplastic gate | `plasticity_rule_stack.py:87-148` | only observes the drive (`:326-327`) for the NEXT `pre_gain`; does not block A_ii (`g2:563`) |

The constructor parameters are `ei_max_trim`, `ei_k`, `ei_rho0`, `bf_n_levels` (and the base's `ceiling_factor`,
`scale_rate`, `bf_w_max`). graph-exists (run in this lane, `--root` this worktree) finds exactly these as the live
implementations: `_EIBalance` (also `inhibitory_stdp.py`, the reused controller), `_BennaFusiConsolidation` (also
`benna_fusi.py`, the reused synapse), and `_HomeostaticScaling` (also `homeostatic_scaling.py`, the reused neuron). A
repair edits one of these, or the composing method `stabilize`. It never adds a parallel stabilizer (P2).

### 2.2 What is broken (each claim cited; all dev seeds 8000-8003, E 400, unless named)

1. **The canonical incumbent never stable-solves A_ii.** It fails on dev seeds 8000-8003 (`g2:534`; per-epoch reads
   `g2:566-571`: mean accuracy 0.491-0.497, an isolated 1.0 read on 3 seeds) and on G2 5.1's confirmatory block
   8200-8207 (`g2:638` `a_fails` true; `g2:640-645` `inc.aii 0/8`).
2. **The construction is learnable; the stack blocks it.** The bare learner through the same harness and criterion
   stabilises A_ii at epochs 118/133/140/141 (`g2:560-561`). E/I balance, Benna-Fusi and homeostatic scaling EACH
   block alone (only-one-on); no single switch-off or pair switch-off restores learning; all three off restores it
   (174/156/179/141). The metaplastic gate and intrinsic plasticity do not block (`g2:561-564`).
3. **Six pre-registered candidate nulls, C1-C6** (handoff-1014:37; row `aii-stack-repair-2026-10-13`, `REPORT.md` at
   `C:/Users/vinhl/.config/opencode/sndl-runs/2026-10-09-step5/rows/aii-stack-repair-2026-10-13/`; board results):
   - C1/C2: a shared clock dt on all three stabilizers (REPORT:38-53). Stable-10 0/4. Both fail the old retention
     self-check (#2252).
   - C3: C1's clock plus a lagged absolute-drive baseline for the scaling ceiling (REPORT:301-310). First stable-10
     windows, but tail/future 0/4 (#2313).
   - C4: cascade coordinates, with E/I as a fresh readout gain (REPORT:524-535). First/tail 0/4 (#2367).
   - C5: a dual fast/slow store (REPORT:824-857). 0/4 (#2406).
   - C6 (2026-10-14): a joint target/loser pair stabilization (REPORT:1532-1595, #2520).
   - Plus one diagnostic arm, not a candidate: round 6's norm60 projection (REPORT:1372-1384).
4. **Round 6 (H6 SUPPORTED 4/4, descriptive, REPORT:1293-1444).** The raw teaching deposit moves the task contrast
   b = (g - o)/2 the useful way on all 28 arms. In the original stack, the post-deposit stabilization nearly cancels it:
   raw gain about +0.00094-0.00098 per epoch, post-stack contribution about -0.00094 to -0.00097 (REPORT:1400-1404).
   The primary R = net/raw contrast ratio is 0.0016/0.0070/0.0075/-0.0012 for the original against 1.0 for the bare
   learner and the three-off arm (REPORT:1374-1382).
5. **Round 7 localization (descriptive, post hoc, REPORT:1579-1587).** C6 restores the contrast on pair (error) turns
   exactly (net = raw). On CORRECT single-row turns, about 79 per epoch, the per-row stack still turns a raw +0.0113
   into a net -0.0351: the stabilization removes about four times the deposit. Same shape on all four seeds.
6. **Scaling is inert on A_ii inside the full stack.** max drive/ceiling is 0.43-0.46 for the original stack (0.42-0.45
   for C6; REPORT:1577) < 1; `C6_no_homeostatic` and `C5_no_homeostatic` are bit-identical to their candidates
   (REPORT:1551, #2406). Item 2 nevertheless reports that scaling blocks ALONE. The ceiling is first-sight calibrated
   (`homeostatic_plasticity_stack.py:132-133`), so with E/I's trim removed the drive can reach it. This is an
   interaction: E/I's trim keeps the drive under the scaling ceiling. It is not proof that scaling is harmless.
7. **Not yet measured:** which stabilizer takes the -0.0464 on correct single-row turns. Rounds 6-7 logged only
   PRE / RAW / POST per deposit (REPORT:1336-1340), not per mechanism. Reading the code gives two candidates: E/I's
   whole-row multiplicative trim (it shrinks the accumulated contrast at every deposit, `:187-191`), and Benna-Fusi's
   pull of the fast beaker toward a deep store anchored at the first `consolidate` call's weights (`:217-240`). This is
   a static reading, not evidence. P2's "edit the one mechanism" needs this measurement, and stage A provides it.

### 2.3 The repair, in two stages

**Addendum 0 (before ANY stage-A run): the four candidate diffs, frozen.** Stage A's data only SELECTS among four
candidates; it never shapes one. Before the first stage-A run, a dated pre-data addendum to this file commits the
exact diff of each of the four candidates below, with the predicted sign of R on each dev seed and an identity sham
for each. The shapes are fixed here with no free parameter; the addendum may only write them as code.
- **K-EI** (`_EIBalance.apply`, `:177-191`): the trim removes the SAME drive as today (the row's drive after the trim
  equals `f * drive`, exactly), but as the minimum-norm change along the row's activity vector,
  `w_k <- w_k - (1 - f) * drive * a_k / sum_j a_j^2`, instead of scaling every weight by `f`. The drive bound and
  "E/I only reduces drive" are unchanged; the per-synapse differences the deposit wrote are not scaled away.
- **K-HS** (`_HomeostaticScaling.stabilize`, `:125-139`): the same substitution for the scaling step: when `y > target`,
  the drive is brought to the value the reused `HomeostaticNeuron.stabilize` produces today, by the minimum-norm change
  along the activity vector, instead of the multiplicative rescale. Admitted only under C3's guard (section 2.4).
- **K-BF** (`_BennaFusiConsolidation.consolidate`, `:226-240`): the fast beaker receives only the R-STDP event, i.e.
  the row as it ENTERED `stabilize` minus the reference `prev`, not the base and E/I corrections; the corrections are
  applied to the returned weights and carried into `prev`. The addendum writes this as one diff inside `consolidate`
  and `stabilize`'s call to it (the row at entry is passed, no new state).
- **K-COMP** (`PlasticityRuleStack.stabilize`, `:318-329`): one reordering, no stage's math changed: Benna-Fusi
  consolidates the deposited row FIRST, then the base sandwich, then E/I. Round 7's H7 (REPORT:1589-1594) is NOT this
  candidate: C6 added a second method `stabilize_pair` and a learner-side join, a P2 hazard (two stabilize paths).

**Stage A -- per-mechanism loss decomposition (diagnostic; decides only which frozen candidate stage B confirms).**
- **Instrument:** round 6's coordinate (REPORT:1325-1346), unchanged: the fixed learning-OFF panel captured before
  teaching, class-mean drives g/o, contrast b, bias q. It adds one POST capture point after each stage of `stabilize`
  (`:318-329`): base scaling, base intrinsic, E/I, Benna-Fusi. Per deposit and per turn type (correct-single,
  error-pair target, error-pair loser) it records `db_stage` for every stage. The capture is POST-only: intrinsic
  plasticity returns the weights unchanged (`homeostatic_plasticity_stack.py:162`) and BCM only observes
  (`plasticity_rule_stack.py:326-327`), so their POST `db_stage` is 0 by construction. Their PRE effect (and short-term
  gain's, `homeostatic_plasticity_stack.py:213`) acts through the NEXT `pre_gain`; stage A records `pre_gain(li)` per
  deposit descriptively. `g2:563`'s "does not block" rests on the switch-off evidence, which stands.
- **On/off-subset attribution (order-free).** Because a share inside a sequential composition depends on stage order
  (BF consolidates `weights - prev`, which includes E/I's trim), stage A also runs the 8 on/off subsets of
  {E/I, BF, scaling} (the bare learner is the empty subset, the original the full one) on the same seeds. For each
  subset S, V(S) = 1 - R_single(S), where R_single = sum of net db / sum of raw db over correct-single deposits in the
  last 50 epochs. The Shapley share of mechanism m is phi_m / sum over the three of max(phi, 0).
- **Seeds:** dev 8000-8003 (exposed) plus 8004-8007 (G2's further-development block, `g2:267-268`; each use disclosed).
  Canonical incumbent, E 400, A_ii.
- **RA-1 (logger consistency; NOT a red):** on every deposit, the sum of the per-stage `db_stage` equals round 6's
  PRE/RAW/POST logger's stabilization_db within 1e-12. Each `db_stage` is a difference of consecutive captures, so the
  sum telescopes; RA-1 only checks the new captures against the old logger's code path. A failure is VOID for stage A.
- **Red RA-2 (planted stage; the red that can fire):** a fixture stage that zeroes the row's contrast, inserted in each
  of the four positions in turn, must be attributed 100% of the loss at its position. If it is not, the instrument is
  blind there: VOID.
- **Red RA-3 (identity):** with the capture points present and no stage changed, the final weights are bit-identical
  to the uninstrumented original on 8/8 stage-A seeds.
- **Selection rule (frozen here, before data).** Per seed, over the correct-single deposits of the last 50 epochs:
  - L_s = -(sum over those deposits of `db_stage` for stage s), in contrast units (a sum, not a median).
  - A stage with L_s <= 0 (it gains contrast or is neutral) gets sequential share 0 and is reported by value.
  - Sequential share_s = L_s / (sum of L_t over stages with L_t > 0).
  - **Near-zero / contradiction guard:** if V(full) <= 1 on any seed (the stack removes no more than the raw deposit,
    against round 7's ~4x), or the sum of raw db over those deposits is <= 0, stage A contradicts round 7: halt, to the
    integrator. No candidate is selected.
  - **Pick:** mechanism m in {E/I, BF, scaling} is the site iff BOTH its sequential share AND its Shapley share exceed
    0.5 on EVERY one of the 8 seeds (a strict majority, so two mechanisms can never tie). E/I -> K-EI, BF -> K-BF,
    scaling -> K-HS.
  - **Otherwise** -> K-COMP: the loss is an interaction, and the owner's wording ("how they interact") names it.

**Stage B -- the one selected candidate, confirmed.** Exactly ONE candidate (the stage-A pick, already frozen in
Addendum 0) is confirmed under this registration (k = 1; section 4, "Arc budget").
- **Constraints, each checked by the panel on the diff:**
  - one existing method is edited, and no new class, flag or parallel path is added (P2);
  - no new numeric constant, and no retuning of `ei_max_trim`, `ei_k`, `ei_rho0`, `ceiling_factor`, `scale_rate`,
    `bf_w_max` or `bf_n_levels` (P1; the refuted list's "one-constant fix" guard, section 2.4);
  - the absolute bounds are unchanged: cascade +/-4, E/I can only reduce drive, the scaling ceiling only trims;
  - local plasticity only (no gradient, no feedback matrix);
  - one-lake checkpoint continuation is equal, and a missing or corrupt state is refused, never silently migrated
    (P4b; REPORT:540-574's checks reused).

### 2.4 Re-proposal check (memory `project-snn-refuted-and-negatives.md`, and the six A_ii nulls)

The refuted-list file has no A_ii entry; the six candidate nulls live in the row REPORT and in handoff-1014:35-49 (gap:
section 6, item O-9). Each candidate must state why it differs:

| Refuted | What it changed | Why stage B differs, or the guard it must pass |
|---|---|---|
| C1/C2 (#2252) | a shared clock dt on all three stabilizers | stage B edits ONE site, chosen by measurement; it has no clock constant. A clock rescaling is excluded outright |
| C3 (#2313) | a lagged baseline for the scaling ceiling | scaling is inert on A_ii in the full stack (2.2 item 6), so K-HS is admitted ONLY if stage A gives scaling the majority share on every seed. K-HS changes the trim's direction, never the ceiling or its baseline |
| C4 (#2367) | cascade coordinates, scaling every beaker, E/I as a readout gain (several changes at once) | each frozen candidate touches one stage; C4's E/I part was never measured alone. K-EI keeps E/I a weight trim (not a readout gain) and changes only its direction; its sham is in Addendum 0 |
| C5 (#2406) | a dual fast/slow store with a new state | no new persistent state is admitted (K-BF adds none) unless P4b checkpoint equality and refusal are shown first. A second store for one job is excluded (P2) |
| C6 (#2520) | `stabilize_pair` beside `stabilize`, plus a learner-side join | excluded as shaped: two stabilize paths (P2). It fixed only pair turns, and stage A targets the single-row loss it could not reach |
| norm60 (round 6 diagnostic arm, not a candidate) | a fixed-norm projection | a projection is a new mechanism with a constant (60); excluded |
| refuted file, "accuracy lever is scale" (v3.43-v3.48, `:40`) | -- | not the lever here: the bare learner at the SAME scale solves A_ii (2.2 item 2). No capacity change is proposed |
| refuted file, "do not re-propose a one-constant fix" (JEPA entry, `:282`) | -- | no constant may move (stage B constraints) |

## 3. Endpoint, controls and reds

### 3.1 Endpoint: G2's registered reading, unchanged

- **A_ii** (`g2:99-102`): (ii)'s word-order construction on `ram` 15, `cup` 16, `emu` 20, `cod` 26, intents GREET / GOAL.
- **Solved** (`g2:174-178`; `taught_problems.py:186-200`): every probe of the validation read is answered correctly
  through the real read (16 presentations). **Stable** = `solved` at each of the last STABLE = 10 epoch-end
  validation reads (`taught_problems.py:49`, `:197`) of an E = 400 attempt (`g2:529`, 2.17 R2), through
  `taught_campaign.attempt` (`taught_campaign.py:211+`) and `make_reader` (`:165`), with the canonical incumbent
  (`taught_campaign.py:63-65`).
- **A seed PASSES** iff the conjunction E1-E5 below holds on it. The confirmatory statistic is the count of passing
  seeds (section 4). G2's own per-seed predicate (G2 2.9, `g2:225-231`: one failure is a counterexample) is G2(ii)'s
  reading, not this arc's; this arc reports the count of E1 passes beside it, descriptively.
- **Per-seed conjunction for the repaired stack:**
  - **E1:** A_ii stable-10 at E 400 (above).
  - **E2 (no regression, paired):** the arms of G2 5.1 (`g2:640-642`) whose learner carries the stack read the same
    `met` as the original stack on the same seed: `inc.S0C0`, `inc.S1C0`, `inc.S0C1`, `inc.S1C1`, `inc.ac1d`. The
    non-stack arms (`hist.S0C0`, `hist.S1C0`, `hist.S1C1`, `pre.S0C1`, `pre.S1C1h`, `pre.S1C0`) are read as harness
    controls (same `met` as the original). `pre.c1d` (0/8 in 5.1, a presized control the stack does not drive) and
    `inc.c1d` (C1-d's REPRESENTABLE, NOT SHOWN LEARNABLE reading, owner O11) are reported, not read for regression. A
    pre-existing original failure is not charged to the repair (round 7: A_c1d's strict conjunct fails for the
    original on 8000/8001, REPORT:1552).
  - **E3 (each stabilizer stays live at full strength; no safety relaxation).** Liveness is read on each stabilizer's
    DESIGNED input, not on A_ii (where the original stack's scaling is already inert, 2.2 item 6): on the stack's
    runaway self-check fixture (`_stability_selfcheck`, `:557+`), each of E/I, BF and scaling, own-neutered on the
    repaired stack, changes the fixture's bounded quantity by NO LESS than the same own-neuter changes it on the
    original stack. On A_ii, each own-neuter's weight-energy effect (REPORT:87-106's statistic) is reported per seed,
    beside the original's (round 7: E/I +15.7 to +20.8, BF -0.92 to -1.21, REPORT:1550), and decides nothing.
    **This substitution is a session call, OWED a ruling (O-4).** Rounds 2-7 asked for each own-neuter on A_ii, a
    conjunct the original stack fails by construction for scaling.
  - **E4:** every `plasticity_rule_stack` and `homeostatic_plasticity_stack` self-check stays green, unchanged in text
    (the retention, adaptive-lr, stability, equivalence and tick-charge self-checks, `:464-790`). This includes the rate
    homeostasis that C5 broke (#2406).
  - **E5 (retains; owner #2527, #2565):** the repaired stack retains A within a label-scaled night (bouts = 7 x label
    rows), read with #2565's instrument (`rows/retention-2026-10-14`, the redesigned fixture: both tasks scored,
    relax-capable negatives, the B-loss red N5; handoff-1014:45-47), on every confirmatory seed, paired against the
    original stack, which retains there (#2565). The old A->B->rest-400 fixture (REPORT:1550) is NOT used: the retention
    arc found its rest-400 reading a knife edge (A recovers at ~402). Its scaling-effect number is reported only.
- **Secondary (decides nothing):** round 6's R per seed, predicted > 0 and > R_original; future-split accuracy; epochs
  to the first stable window; the E1-only pass count (G2's per-seed predicate, for G2(ii)'s planning).

### 3.2 Controls (P8 "What an invented method owes", item 2: not the method)

| Control | Expected | Read on |
|---|---|---|
| original stack, same seeds (paired) | E1 count below RD-4's tolerance; its per-seed E1 is also MET's paired comparator (section 4) | dev and confirmatory |
| bare learner (`im._incumbent`) | E1 count at or above RD-5's tolerance (bare 4/4 measured, first windows 108-131, REPORT:1384-1385) | dev and confirmatory |
| three-off arm (E/I, BF, scaling off) | solves E1 (4/4, REPORT:1384-1385) | dev and confirmatory |
| identity sham: the repaired code path present, its edit neutered | final weights and reads bit-identical to the original on every seed | dev and confirmatory |
| B8 twin with the repaired stack (`taught_campaign.py:343+`) | Brain learner == factory learner at every epoch end | confirmatory, before the arms |

### 3.3 Reds (each must fire before the confirmatory arms run; a red that does not fire halts the campaign)

- **RD-1 (non-learner, lr 0):** the repaired incumbent with lr 0 does NOT solve A_ii (B5's red, `g2:211`; "not solved",
  never "unchanged", because `stabilize` can still move weights).
- **RD-2 (non-learner, shuffled labels):** the repaired incumbent taught `taught_campaign._shuffled_labels` (`:195`;
  each epoch a re-arrangement never equal to the truth) does NOT solve A_ii.
- **RD-3 (a repair that cannot fail):** the three-off arm, PRESENTED AS a candidate, must be REJECTED by the per-seed
  conjunction. It passes E1 and must fail E3. If the conjunction accepts it, the bar rewards switching safety off: VOID.
- **RD-3b (a repair that turns safety down):** an attenuated-off fixture, each of E/I's, BF's and scaling's correction
  scaled by 1e-3 (a test fixture; no stack constant moved), PRESENTED AS a candidate, must be REJECTED by E3 on the
  designed input. This is P3's "live but inert" shape. If E3 accepts it: VOID.
- **RD-4 (reachable E1 red; the historical null still holds):** the original stack runs paired on every confirmatory
  seed. At each look, VOID iff its E1 count on the seeds read so far is **>= 7 of 10, >= 10 of 20, or >= 14 of 30**. Each
  threshold is the smallest count with P(count >= t | rate p0 = 0.2209) <= 0.02/3. So RD-4 VOIDs only when the block
  itself rejects "the original's rate <= p0", the assumption claim (a)'s H0 rests on. Own error rate: P(RD-4 VOID over
  the 3 looks | original at p0) = 0.0077 (exact). Round 2's "any original success VOIDs" is withdrawn: at a true rate
  of p0 it VOIDed with probability 0.997 over 23 seeds (#6904).
- **RD-5 (harness sensitivity):** the bare learner runs on every confirmatory seed. At each look, VOID iff its E1 count
  is **< 1 of 10, < 4 of 20, or < 8 of 30**. Each threshold is the largest count with P(count < l | rate p1 = 0.4729)
  <= 0.02/3. So RD-5 VOIDs only when the block rejects "the bare learner reaches p1", the rate section 4's effect
  assumes. Own error rate: P(RD-5 VOID over the 3 looks | bare at p1) = 0.0088 (exact). Round 2's "any bare failure
  VOIDs" is withdrawn (P(bare solves all 23) = 0.307 at a rate of 0.95, #6904).
- **RD-6 (identity sham):** bit-identity to the original. A mismatch means the edit leaks outside its neuter: VOID.

## 4. Sample size (P1) -- the REPAIR ARC's section (not A_ii's or G2(ii)'s; O-11)

**Claim choice (the claim first, then n).** Two claims were sized:
- (a) "the repair beats the original" -- H0 is the measured original rate. Sizable: below.
- (b) "the repair is reliable enough for G2(ii)" -- G2(ii) passes all S = 8 seeds with probability 0.8 only if the
  per-seed rate is >= 0.8^(1/8) = 0.9725. Rejecting "rate <= 0.917" (the rate at which G2(ii) passes at most half the
  time) with an all-pass rule needs n >= ln 0.05 / ln 0.917 = 35 seeds, where the power at 0.9725 is 0.9725^35 = 0.38;
  showing rate >= 0.9725 itself needs n >= 108. **Claim (b) cannot be powered at an affordable n.** This arc registers
  claim (a); G2(ii)'s own registration is the test of (b). The round-1 text's n = 8 came from p1 := 0.8^(1/8), for
  which "largest n with p1^n >= 0.8" returns 8 by identity: that was G2's S = 8 (`g2:225`, itself a habit count,
  `4b6bc9ea g2:684`), not a derivation. It is withdrawn.

| Field | Value |
|---|---|
| Endpoint type | binary per seed: the E1-E5 conjunction passes or not. Statistic: x = number of passing seeds among those read |
| Variance source (measured) | binomial, var p(1-p). **Null rate:** the canonical incumbent (original stack) solves A_ii on 0/12 seeds: dev 0/4 (`g2:534`) + G2 5.1 confirmatory 0/8 (`g2:638`, `:640-645`); exact one-sided 95% upper bound **p0 = 0.2209**. **Alternative rate:** the unstacked learners solve A_ii on every seed: bare 4/4 and three-off 4/4 (`g2:560-561`; REPORT:1384-1385). Both arms ran on the SAME 4 seeds 8000-8003, so they count as n = 4 independent seeds, not 8; exact one-sided 95% lower bound on 4/4 **p1 = 0.4729** |
| Effect the claim needs | the repair restores learning to at least the smallest rate the unstacked learners are consistent with: p1 = 0.4729 against p0 = 0.2209. Disclosed assumption: p1 is an E1-only rate of arms that fail E3 by construction; the repaired conjunction's rate is assumed to reach it. A larger true rate only raises power (table below) |
| Fixed-sample target | exact one-sided binomial test at the block's alpha_1 = 0.0303964 (series rule, "Arc budget"), power 0.80: smallest n with a critical count c such that P(X >= c \| p0) <= alpha_1 and P(X >= c \| p1) >= 0.80 is **n = 27, c = 11** (alpha 0.0227, power 0.8085). At the former alpha 0.05 it was n = 23, c = 9 (alpha 0.0491, power 0.8394). Produced by `tools/aii_o6_design.py` (its default alpha is alpha_1 = 0.0303964; `--alpha 0.05` is the Fold 2 reproduction) |
| Multiplicity | none inside a seed: E1-E5 are an intersection-union conjunction (every part must hold), so the per-seed pass is level-alpha without correction. Across candidates: see "Arc budget" |
| Sequential design | three named looks, the same count and the same boundary family as before (Lan-DeMets O'Brien-Fleming, alpha(t) = 2 - 2 Phi(z_{1-alpha_1/2} / sqrt t), exact on the binomial lattice under p0); only the look sizes move with the cap: **L1** after 10 seeds, **L2** after 20, **L3** (cap) after 30, seeds read in ascending order. **MET iff x >= 8 at L1, x >= 10 at L2, x >= 12 at L3.** Spend allowed 0.00018 / 0.00802 / 0.03040; realised cumulative alpha 0.00017 / 0.00563 / **0.02214**. (Former design at alpha 0.05: looks 8/15/23, counts 7/8/9.) **Paired guard (Fold 2):** MET also needs x > x_orig, the original's E1 count on the same seeds. This is an intersection-union conjunct, so it can only lower alpha. If the boundary is crossed but the guard fails, the block continues to the next look; at the cap it reads INCONCLUSIVE (section 5) |
| Method (disclosed) | claim (a)'s H0 is the HISTORICAL bound p0 (the original's 0/12), not a concurrent two-arm comparison. The original IS re-run, paired, on every confirmatory seed: as RD-4's validity control (VOID when the block rejects "rate <= p0") and as the paired guard. A drift of the original's true rate up to RD-4's tolerance is not excluded by the H0; the guard keeps MET from being read when the concurrent original does as well. **The guard does NOT control drift (enforcer #6990 NIT, Fold 3).** If the original's true rate has drifted to q and the candidate is the original (no repair effect, bare 1), P(MET) / P(VOID) at alpha_1 are **0.0212 / 0.0053 at q = p0, 0.0500 / 0.0139 at q = 0.25, 0.1431 / 0.0542 at q = 0.30, 0.2668 / 0.1483 at q = 0.35** (at the former alpha 0.05: 0.0454 / 0.0044, 0.0862 / 0.0113, 0.1882 / 0.0431, 0.3003 / 0.1166, reproducing #6990). RD-4's tolerance is too loose to catch that range, and the guard only compares against the concurrent original, which has drifted with the candidate. Claim (a) is a one-sample test against the historical p0 and is stated so; a reader must not take the guard or RD-4 as a drift control. `tools/aii_o6_design.py` prints this row. |
| Validity tolerances (Fold 2) | RD-4 and RD-5 (section 3.3) VOID only when the block itself rejects the rate the design assumes for that arm, each at an own error rate <= 0.02 over the 3 looks (Bonferroni 0.02/3 per look): RD-4 thresholds 7/10/14 of 10/20/30, error 0.0077 at p0; RD-5 thresholds 1/4/8, error 0.0088 at p1. Assumption (disclosed): the three arms' per-seed outcomes are independent across arms |
| Futility (non-binding) | stop for futility iff the exact one-sided 95% upper bound on p is below p1 at the look: **x <= 1 at L1** (bound 0.394), **x <= 5 at L2** (bound 0.456). Non-binding: the efficacy boundaries were computed ignoring it, so alpha holds whether or not it is obeyed |
| Cap and inflation | **hard cap 30 = the fixed-sample target 27 x inflation factor 1.11** (raised from 23 / 1.00 so that power stays >= 0.80 at the smaller alpha_1; the owner approved more runs, D-82). The cap is the SMALLEST n >= 27 with the same 3-look family (looks ceil(n/3), round(2n/3), n) whose worst-case P(MET and no VOID) at p1 is >= 0.80: caps 27 / 28 / 29 give 0.7869 / 0.7365 / 0.7822 and fail; **30 gives 0.8198**. Power at the cap: **0.8400** with futility ignored, **0.8320** with futility obeyed (no VOID); counting VOID and the paired guard, P(MET and no VOID) at p1 is **0.8198** in the worst case the measured counts allow (original at p0 AND bare at p1), and 0.8320 at the measured point rates (original 0, bare 1). Cap 31 gives 0.8384 and cap 32 gives 0.7980: power is not monotone in n on a lattice, so the smallest passing cap is the registered one |
| Operating characteristics (exact) | P(MET), no VOID, guard idle: p 0 -> 0.000; p0 0.2209 -> 0.022 (0.0215); p 0.35 -> 0.344; p1 0.4729 -> 0.832; p 0.6 -> 0.990; p 0.8 -> 1.000; p 0.9 -> 1.000; p 1.0 -> 1.000. Expected seeds read: 19.4 at p0, 24.1 at p1, 10.7 at p 0.9, 10.0 at p 1.0. mde (power 0.80 at the cap, futility obeyed): p = 0.462 |
| P(MET and no VOID) beside P(VOID) (Fold 2; exact joint lattice over the three arms, guard included) | measured point rates (original 0, bare 1): P(VOID) = 0 and P(MET) as in the row above. Worst case (original p0, bare p1): candidate at p0 -> MET 0.0210, VOID 0.0097; at 0.35 -> 0.3377, 0.0135; at p1 -> **0.8198, 0.0128**; at 0.6 -> 0.9801, 0.0100; at 0.9 -> 0.9962, 0.0038. Round 2's VOID rules gave P(VOID) 0.997 at the original's p0 (#6904); these give <= 0.015 |
| Simulated before data (stdlib, 200,000 reps per p, RNG seed 20261029; committed: `tools/aii_o6_design.py`) | candidate arm alone (guard idle, no VOID): P(MET) at p0 = 0.0212, at p1 = 0.8314 (futility obeyed), against the exact 0.0215 and 0.8320. JOINT lattice (Round 5; candidate p1, original p0, bare p1, VOID and the paired guard on): P(MET) 0.8191 and P(VOID) 0.0131 against the exact 0.8198 and 0.0128. All within Monte Carlo error (SE about 0.0003 to 0.0009). Reds: `tests/test_aii_o6_design.py` (planted null, planted effect, an always-solving original, the measured point rates; Round 5: one pin per registered number at alpha_1, the smallest-cap power red, a failing bare arm, VOID-before-MET ordering, the joint Monte Carlo, input validation, the bound lines), queued to run after the campaign |
| Arc budget (series rule, D-82) | **Open-ended alpha-spending series over the A_ii-repair family (launcher D-82, replacing option (a)):** candidate i is confirmatory at alpha_i = 0.05 x 6 / (pi^2 i^2) = 0.0304, 0.0076, 0.0034, ... (sums to 0.05 for any number of candidates). It is fixed in this record BEFORE block 1's data. This registration is candidate i = 1: ONE candidate on ONE block, at alpha_1 = **0.0303964**. A NOT MET or INCONCLUSIVE closes it; no second candidate runs under it, and the same candidate is never re-run on a fresh block under it. A further candidate i claims at alpha_i in its own pre-registration, with its own P1 section re-derived at alpha_i (the script takes `--alpha`); a VOID after a candidate outcome is read spends candidate 1's block, and any further read is a later candidate in the same series at its alpha_i (one family, D-82). Every candidate serves one decision (the G2(ii) unpark) |
| Not counted | stage A, the dev reads (8000-8007) and Addendum 0's sham checks: exposed, development only |
| Cost (disclosed) | each confirmatory seed runs the candidate, the original, the bare learner, the three-off arm, the sham and the RD-3b fixture at E 400, plus E2's arms and E5's retention read; at most 30 seeds |

**What a non-MET reads as (P8 null-scale item 4).** Every NOT MET states x, the look, and the exact one-sided 95% upper
bound on p.
- A futility stop at L1 or L2 has that bound below p1 by construction: **NOT MET, powered** (mde: the design's power
  reaches 0.80 at p = 0.462 with futility obeyed).
- At the cap with x <= 11 (the boundary not crossed): powered only when the bound is below p1, i.e. x <= 9 of 30. For
  x = 10 or 11 the bound is 0.499 or 0.533: **INCONCLUSIVE** with that mde stated.
- At the cap with x >= 12 but x <= x_orig (the paired guard fails): **INCONCLUSIVE**. The candidate clears the historical
  bound but does not beat the concurrent original; the record states x, x_orig and both bounds.

## 5. Disposition (fixed in advance; first row that applies decides)

| Reading | When | Consequence |
|---|---|---|
| **VOID** (validity only) | RA-1, RA-2 or RA-3 fails (stage A); or any of RD-1 to RD-6, RD-3b or the B8 twin fails (confirmatory); or the block is exposed before the run | no verdict. Before any candidate outcome on the block is read: repair by a dated addendum on the same seeds. After a candidate outcome is read: the block is spent, and any further read is a later candidate in the same series at alpha_i (section 4 "Arc budget"; one family, D-82), in its own pre-registration on a fresh block the integrator claims. RD-4 and RD-5 fire only past their tolerances (section 3.3); P(VOID) is stated beside P(MET) in section 4 |
| **MET** | the efficacy boundary is crossed at L1, L2 or L3 AND x > x_orig on the same seeds (the paired guard) | the inference licensed, and only this: the repaired stack's per-seed rate of passing E1-E5 exceeds 0.2209 (the original's bound) at one-sided alpha_1 = 0.0304; the record states x, the look and the exact one-sided lower bound at confidence 1 - alpha_1 = 0.9696 (8/10 -> 0.457; 10/20 -> 0.280; 12/30 -> 0.233; the 95% values 0.493 / 0.302 / 0.250 are shown for reference). These bounds ignore the sequential stop; every one still exceeds p0 = 0.2209, so no verdict depends on the label. It is the measured win. It does NOT certify G2(ii) readiness (section 4, claim (b)). It may land through the normal arc (2-lens panel on the build, the battery, the push) after ruling O-12; then G2(ii), G3 C11 on S0C1 and G9 unpark under their own registrations, and a G2(ii) failure re-parks them |
| **NOT MET, powered** | a futility stop (x <= 1 at L1, x <= 5 at L2), or x <= 9 at the cap | the candidate is rejected evidence and never lands. A NULL-RECORD with scale: units = the 9 response neurons x H inputs, ticks = E 400 epochs, seeds = those read, the mde (P8 null-scale item 1). It was never on the live path, so nothing is deleted or exempted |
| **INCONCLUSIVE** | x = 10 or 11 at the cap; or x >= 12 at the cap with x <= x_orig | it does not land, since there is no measured win. The NULL-RECORD says INCONCLUSIVE with its bound and mde (P8 item 4); a further run needs its own pre-registration (Arc budget) |

The live brain stays byte-identical under every reading except MET, and under MET until the arc lands.

## 6. Owed before freeze

- **O-1 Seeds.** The integrator assigns and claims the confirmatory block on the board. Proposed: 8100-8129 (30 seeds
  from G2's "8100-8199 held, unassigned", `g2:268`), read in ascending order; stage A's 8004-8007 from G2's
  further-development block. 8200-8207 is exposed for A_ii (G2 5.1) and is never reused.
- **O-2 Held paths.** Confirm whether `readout/interaction_learning.py`, `plasticity/plasticity_rule_stack.py` and
  `plasticity/homeostatic_plasticity_stack.py` are held by another arc (C4-C6 needed held-path patches for G9). Stage A
  adds capture points inside `stabilize`, and stage B edits one of the cited methods.
- **O-3 Instrument location.** Stage A's per-stage capture reuses round 6's instrument. graph-exists must be run for it
  under `src/` before any build. The round-6 script lives outside the repo, and P4c says it is not a build until it
  lands.
- **O-4 E3 liveness on the designed input** (section 3.1). The owner or integrator rules whether each stabilizer's
  liveness is read on its designed input (the runaway self-check fixture, effect no smaller than the original's), not
  on A_ii, where the ORIGINAL stack's scaling is already inert. Disclosed: the old A->B->rest-400 fixture
  (REPORT:1550) binds NOTHING here. Its conjuncts were acquisitions > .9, A recovery >= .80, no worse than the
  original, and a nonzero scaling effect; the original itself fails A recovery (0.0, "FAIL, INHERITED"), and the
  retention arc found its rest-400 reading a knife edge. Retention is read by E5 on #2565's redesigned instrument
  instead.
- **O-5 P1 design.** The policy-enforcer reviews section 4: claim (a) and its measured p0/p1, the 3-look LD-OBF design
  with non-binding futility and cap 30 (alpha_1, series rule), and claim (b) recorded as unpowerable. The sequential shape is used, so P1
  item 3's one-shot clause is NOT invoked.
- **O-6 Simulation script.** Commit section 4's stdlib exact-lattice computation and Monte Carlo (RNG seed 20261029)
  with a planted-null and a planted-effect red, before data. It includes Fold 2's exact joint lattice over the
  candidate, original and bare arms (RD-4/RD-5 tolerances, paired guard, P(VOID)), with two more reds: an original
  that always solves VOIDs at L1 with certainty, and at the measured point rates P(VOID) = 0 and P(MET) at p1 = 0.8199.
  **BUILT (2026-10-29, Round 4; Round 5 fold):** `tools/aii_o6_design.py` @ `92b7e3db`, Round 5 @ `d8072c69`; reds `tests/test_aii_o6_design.py` @ `3b6a9197`, Round 5 reds @ `6a8a7912`
  on `claude/aii-prereg-1029`; alpha and looks are parameters. Run line and printed numbers: row REPORT.md. Reds queued
  to run after the campaign.
- **O-7 Perception tier.** The confirmatory record states `state()['perception_tier']` and `perceiving_audio` for the B8
  twin brain. A 'stdlib' tier halts.
- **O-8 G2 F7(a).** A_ii's A1 (generator check) reading on dev seeds 8000-8003 (`g2:681` on `4b6bc9ea`). It is G2's to
  write, and it precedes the confirmatory read: a generator that fails A1 voids A_ii as a problem.
- **O-9 Records gap.** The six A_ii candidate nulls C1-C6 (and the norm60 diagnostic arm) are absent from
  `project-snn-refuted-and-negatives.md`, and their NULL-RECORDs are an open owner question (G2 Q3; memory
  `project-snn-owner-e1b-production-tier-g2-twin-1023` :25). This draft neither writes nor re-tests them.
- **O-10 Review.** The 2-lens panel and the policy-enforcer review this text. Their challenges are folded, and the
  freeze follows their AGREEs.
- **O-11 A_ii's and G2(ii)'s own P1 sections** (D-67, `4b6bc9ea g2:702`; 2.18.2 row P1, `:684`) remain owed in G2.
  Section 4 does not supply them; G2(ii)'s S must be derived there (claim (b) above is input to that derivation).
- **O-12 Landing licence.** The owner or integrator rules whether claim (a)'s MET (rate above the original's bound)
  suffices to land the repair on the live brain, given that G2(ii) needs a rate near 1 that this arc cannot certify.
  If not, MET is recorded and the landing waits on G2(ii) run against the candidate branch.
- **O-13 Family budget -- ANSWERED (launcher D-82, 2026-10-29).** Neither (a) nor (b): an open-ended alpha-spending series over the
  A_ii-repair family, alpha_i = 0.05 x 6 / (pi^2 i^2); this block is candidate 1 at alpha_1 = 0.0303964, and its n cap is raised to
  30 so power stays >= 0.80 (section 4, Fold 3). The integrator writes the O-13 RULED (D-82) entry in the D-78 section.
- **O-15 D-78 disclosure text -- DONE (integrator, @6af4d1fa).** The D-78 method disclosure now says the original IS re-run paired on
  every seed (RD-4 control and the paired guard); nothing is owed.
- **O-14 Addendum 0.** The four candidate diffs (2.3) are committed as a dated pre-data addendum before the first
  stage-A run, each with its predicted R sign and its identity sham.

## Fold 1 (2026-10-29) -- changelog

Folds lens A #6792, lens C #6831 and the policy-enforcer #6817 on `a7ae6781`. One row per finding, with dedupes, in
`lanes/engine-1024/aii-prereg-row/FOLD.md`.
- **Section 4 rewritten (KNOWN ITEM, all three reviewers).** n = 8 withdrawn: it was G2's S returned by an identity.
  New claim (a) "beats the original" with measured p0 = 0.2209 (0/12) and p1 = 0.4729 (4/4, 4 independent seeds);
  fixed-sample target n = 23 (exact); 3-look LD-OBF sequential design (7/8, 8/15, 9/23), non-binding futility (<= 1/8,
  <= 3/15), cap 23, inflation 1.00, power 0.82-0.84, exact and simulated. Claim (b) "G2-ready" recorded as unpowerable
  (35 seeds at power 0.38; 108 to show 0.9725). Section retitled as the repair arc's P1 section; O-11 added.
- **Arc budget k = 1** and VOID-after-exposure spends the block (lens A F3); O-13 added.
- **Stage A frozen harder (lens A F4, lens C F8):** Addendum 0 freezes all four candidate diffs before any stage-A run
  (O-14); share defined as a sum with a sign rule, a contradiction guard and a strict-majority pick; on/off-subset
  Shapley attribution added beside the sequential share; K-HS added as the scaling branch; RA-3 on 8/8 seeds (lens C
  F9); RA-1 relabelled a logger-consistency check, RA-2 the red; the inert intrinsic/BCM halt branch struck and the
  capture stated POST-only (lens C F4).
- **E5 retention added** with owner #2527/#2565 cited; the old rest-400 fixture dropped from E3 and disclosed in O-4
  (lens C F1, F2). E3 liveness moved to the designed input with an effect no smaller than the original's, and RD-3b
  added (lens A F5).
- **MET row states its exact inference** and O-12 added (lens A F6; policy-enforcer consequence).
- **One-failure inconsistency removed** (policy-enforcer NIT, lens C KNOWN ITEM (2)): the new non-MET rules follow the
  look and the bound.
- **Consistency fixes (lens C F5, F6, F7, F10):** six nulls = C1-C6 plus the norm60 diagnostic arm; line cites
  `:538`, `:647-649`, `taught_campaign.py:63-65`, `g2:638`; BF deep beakers start at the first `consolidate` call's
  weights; constructor parameter names; "G2 5.1"; `_shuffled_labels`; E2's arms named; the original's max
  drive/ceiling 0.43-0.46; the "agree to 4 decimals" sentence removed with the n = 8 table; "3-lens" corrected to
  the 2-lens panel plus the policy-enforcer.

## Integrator rulings and method disclosure (2026-10-29, `claude-engine-1024`; launcher D-78; pre-data)

- **Method disclosure (D-78):** claim (a) is a ONE-SAMPLE test of the repaired stack's per-seed pass rate against a HISTORICAL
  control's bound (the original stack's 0/12, Clopper-Pearson upper p0 = 1 - 0.05^(1/12) = .2209), not a concurrent two-arm
  comparison. The original IS re-run, paired, on every confirmatory seed, as RD-4's validity control and the paired guard
  (x > x_orig); the test's H0 is still the historical bound p0, not a concurrent two-arm comparison. (Corrected 2026-10-29 by the
  integrator, O-15, enforcer #6893 MINOR-1: this sentence said the original is not re-run, which Fold 2 made false.)
- **O-12 RULED (integrator, accepted by launcher D-78):** claim (a)'s MET licenses landing the repair on the live brain only through
  the normal arc (panel, then the full battery including no regression on the existing learner checks). G2 (ii) stays PARKED until
  G2's own registered reading runs on the landed brain (the owner's Q-AII unpark condition, unchanged); (a) does not certify it.
- **O-13 RULED (integrator, accepted by launcher D-78):** this block keeps k = 1 at alpha .05 as registered. Any later candidate's
  pre-registration applies Holm across the A_ii-repair family's confirmatory blocks, counting this block as spent, and claims only at
  the adjusted level.
- **O-13 RE-RULED (launcher D-82, 2026-10-29, before any data; supersedes the Holm clause above, which #6893 MINOR-2 showed cannot
  follow a block that claims at the full .05):** an open-ended alpha-spending series over the A_ii-repair family. Candidate i is
  confirmatory at alpha_i = .05 x 6/(pi^2 i^2) (.0304, .0076, .0034, ...), which sums to .05 for any number of candidates. This
  block is candidate 1, at alpha_1 = .0303964; section 4 is re-derived at that alpha with its n cap raised to keep power >= .80
  (Fold 3, @08c27533; the owner approved more runs, "Fund more runs"). Launcher's reason: every candidate serves one decision
  (G2 (ii) unpark), so a new family per candidate would leave that decision's false-MET rate uncontrolled (1 - .95^k), and
  pre-allocation needs a k_max guess.

## Fold 2 (2026-10-29) -- changelog

Folds the policy-enforcer's #6893 (2 MINOR) and its addendum #6904 (1 MAJOR) on `bc7c85ea` + `2d7054d1`. The D-78 section
above is the integrator's and is unchanged; where a finding lands in it, the fix is written in this lane's text and the
D-78 edit is listed as owed (O-13, O-15). Numbers come from an exact stdlib joint binomial lattice (no brain, no run).
- **MAJOR-1 (#6904, validity reds vs the design's own rates): FOLDED.** RD-4 and RD-5 now VOID only when the block rejects
  the rate the design assumes for that arm. RD-4: original >= 6/8, 9/15, 11/23 (error 0.0078 at p0). RD-5: bare < 1/8,
  2/15, 5/23 (error 0.0086 at p1). Each uses Bonferroni 0.02/3 per look. Section 4 now states P(MET and no VOID) beside
  P(VOID): worst case 0.8032 / 0.0133 at p1, so power stays >= 0.80 with VOID counted. The round-2 rules gave
  P(VOID) 0.997. Controls table and section 5's VOID row updated.
- **Paired guard added (from #6904's alternative and MINOR-1's paired original):** MET also needs x > x_orig. It is an
  IUT conjunct, so alpha can only fall; it costs 0.006 of worst-case power. A guard failure at the cap reads INCONCLUSIVE.
- **MINOR-1 (#6893, the D-78 disclosure says the original is not re-run): FOLDED in section 4's new "Method" row, OWED in
  D-78 (O-15).** The H0 is the historical p0; the original IS run paired, as RD-4's control and the guard.
- **MINOR-2 (#6893, Holm cannot follow a block that claimed at 0.05): FOLDED as option (a) in section 4's "Arc budget"
  and section 5; O-13 REOPENED to the integrator** (confirm (a), or pre-allocate 0.05/k_max and re-derive section 4).
- **O-6 extended** to commit the joint-lattice script with two more reds.

## Fold 3 (2026-10-29) -- changelog

Round 4: O-6 built, and section 4 re-derived at the D-82 alpha. The D-78 section is the integrator's and is unchanged.
- **O-6 BUILT:** `tools/aii_o6_design.py` (exact lattice, joint three-arm lattice, seeded Monte Carlo; alpha and looks are
  parameters), reds `tests/test_aii_o6_design.py`. At alpha 0.05 every printed number reproduces Fold 2's (REPORT.md lists them).
- **O-13 ANSWERED (D-82): series rule** alpha_i = 0.05 x 6/(pi^2 i^2) replaces option (a) in "Arc budget"; block 1 at alpha_1 = 0.0303964.
- **Section 4 re-derived at alpha_1 (same 3 looks and LD-OBF family; only the look sizes move):** fixed-sample n 23 -> 27 (c 9 -> 11);
  cap 23 -> 30 (inflation 1.00 -> 1.11; the smallest cap with worst-case P(MET and no VOID) at p1 >= 0.80: 0.8198 at 30, caps 27-29 fail);
  looks 8/15/23 -> 10/20/30; MET counts 7/8/9 -> 8/10/12; futility counts 1/3 -> 1/5; RD-4 6/9/11 -> 7/10/14; RD-5 1/2/5 -> 1/4/8;
  power at the cap 0.8405/0.8199 -> 0.8400/0.8320 (futility ignored/obeyed); seeds 8100-8122 -> 8100-8129 (O-1); non-MET and
  disposition counts updated (section 4 reading list, section 5).
- **Enforcer #6990 NIT folded:** the drift row is printed in section 4 "Method" beside the paired guard, with the plain statement that
  the guard does not control drift and RD-4's tolerance is too loose to catch that range.

## Fold 4 (2026-10-29, Round 5) -- changelog

Folds the policy-enforcer's #7019 on `c275b299`. One row per item in `lanes/engine-1024/aii-prereg-row/FOLD.md`; the D-78 section is the integrator's and is unchanged.
- **MAJOR-1:** one red per registered number at alpha_1 = 0.0303964 (n 27, c 11, cap 30, looks 10/20/30, MET 8/10/12, futility 1/5 and 9, RD-4 7/10/14, RD-5 1/4/8, 0.8198 / 0.8320, joint rows, drift row, planted cap 31 / eff [8,10,13] / lax boundary). The alpha-0.05 tests stay as Fold 2's regression test, labelled so.
- **MAJOR-2:** a red that joint power is >= 0.80 at the returned cap and < 0.80 at cap - 1 (and the five neighbouring caps' values); `derive` now RAISES when no cap reaches power (`cap_max`).
- **MINOR-1:** the script's bound lines are derived from the design (MET lower bounds per look, INCONCLUSIVE upper bounds at the cap); the false "nothing hard-coded" docstring is rewritten.
- **MINOR-2:** the VOID rows read "a later candidate in the same series at alpha_i" (one family, D-82); the stale O-15 sentence in Method and the open O-15 entry are removed.
- **MINOR-3:** `--alpha` defaults to alpha_1; the 0.05 run is "Fold 2 reproduction".
- **MINOR-4:** the MET row's lower bounds are labelled and printed at confidence 1 - alpha_1 (0.457 / 0.280 / 0.233), 95% values kept for reference.
- **NIT:** vacuous `joint(0) == 0` replaced by a lax-boundary red on the joint lattice; a failing-bare-arm (RD-5) red and a VOID-before-MET red added; the Monte Carlo now covers the joint lattice; `_fixed_sample` and `--looks` raise ValueError (CLI exits with a usage error).

- **MOVED (2026-11-01, ARC 6 P4c):** the script `tools/aii_o6_design.py` is now `src/snn_data_lake/instruments/aii_o6_design.py` (registered in the governed tree, stdlib-only and brain-free as before); the `@sha` paths cited above name its location at those commits and are unchanged.

## Addendum 0 (2026-12-04, PRE-DATA) -- the four candidate diffs, frozen (O-14)

Written before any stage-A run. Nothing in this addendum was run: no candidate, no sham, no seed. The diffs are against
`origin/main` @ `7b1d7053`; `plasticity_rule_stack.py` and `homeostatic_plasticity_stack.py` are byte-unchanged from
`c4c10b28`, so section 2.1's line cites still hold. Each file applies cleanly to that base (`git apply --check`, the only
thing checked). Files under `evidence/aii-addendum0/`, sha256 prefixes:

| Candidate | Diff | sha256 | Identity sham | sha256 |
|---|---|---|---|---|
| K-EI | `K-EI.patch` | `2d88320bdc407dc4` | `K-EI-sham.patch` | `d2b08ae9af41243b` |
| K-HS | `K-HS.patch` | `a7db7e9abc59f077` | `K-HS-sham.patch` | `43e50175f2185c90` |
| K-BF | `K-BF.patch` | `33717e2a352850c6` | `K-BF-sham.patch` | `803dbeb735071901` |
| K-COMP | `K-COMP.patch` | `5e5b465ce49d812c` | `K-COMP-sham.patch` | `bf50acbce40cc5aa` |

**The shapes as written (section 2.3, no free parameter, no new constant).**
- K-EI: `_EIBalance.apply` keeps `f`, and returns `w - c * a` with `c = (1 - f) * drive / (a . a)`, so the drive after the
  trim is `f * drive` exactly. Sham: the same code along `d = w` (the row itself), which is `w * f` up to rounding.
- K-HS: inside `_HomeostaticScaling.stabilize`, the reused `HomeostaticNeuron.stabilize` still runs and sets the target
  drive `y_new`; the row is then `w0 - c * x` with `c = (y - y_new) / (x . x)`. Sham: along `d = w0`.
- K-BF: `consolidate(i, weights, entry)` deposits `entry - prev` (the row as it entered `stabilize`) and returns
  `fast beaker + (weights - entry)`; `prev` is that return. Sham: `entry` = the corrected row, which is the original
  call exactly.
- K-COMP: `stabilize` runs Benna-Fusi on the deposited row first, then the base sandwich, then E/I. Sham: a
  comment-only diff; a reordering has no non-trivial identity form (disclosed).

**Predicted sign of R on dev seeds 8000 / 8001 / 8002 / 8003** (R = net/raw contrast ratio over correct-single deposits,
section 2.2 item 4; the original reads +0.0016 / +0.0070 / +0.0075 / -0.0012). Predictions, not evidence:
- K-HS: **+ / + / + / -**, and bit-identical to the original. Scaling never fires inside the full stack on A_ii
  (max drive/ceiling 0.43-0.46 < 1, section 2.2 item 6), so the K-HS branch is never entered. A K-HS run that
  differs from the original at all on these seeds falsifies item 6, not K-HS.
- K-EI: **+ / + / + / +**. The trim no longer scales the stored contrast; it removes drive only along the current
  input.
- K-BF: **+ / + / + / +**. The deep store no longer receives the trims, so the pull toward it stops undoing the deposit.
- K-COMP: **+ / + / + / +**, low confidence: E/I still scales the whole row after the reorder, so this prediction is
  the weakest of the four.
- Every sham: R equal to the original's on every seed (K-EI and K-HS within float rounding; K-BF and K-COMP exactly).

**Disclosures found while writing the diffs (for the O-10 review round, not resolved here).**
1. **K-EI touches three lines outside `apply`.** `apply` needs the activity vector, so both call sites pass it:
   `stabilize` and `learning_step`. The math changes in one method only; the reviewers rule whether this meets
   stage B's "one existing method is edited".
2. **A second composition path exists today.** `PlasticityRuleStack.learning_step` (the self-check sandwich) composes
   the stages separately from `stabilize`. K-BF keeps the original semantics there (`entry` = `w`), and K-COMP
   reorders `stabilize` only. So under K-BF or K-COMP the self-check path and the live path disagree. This predates
   the repair (P2 hazard, unfiled until now); the review decides whether stage B must also edit `learning_step`.
3. **K-BF makes the base and E/I trims transient.** As section 2.3 words it, a correction rides on the returned
   weight for one step and never enters the cascade. At the next deposit the beaker carries only R-STDP events, so
   trims do not accumulate across steps. That may be the repair, or it may disable E/I and scaling as stabilizers.
   E3 liveness (O-4) would read it. Flagged so the reviewers can rule on it before data, rather than stage B finding it.
4. **K-EI's sham differs from the original at zero drive.** When `w . a = 0` the sham returns `w` and the original
   returns `w * f`. This applies to rows with zero drive only.
5. Docstrings that say "multiplicative" (`_EIBalance`, `_HomeostaticScaling`) are left as they are in the diffs, and
   stage B updates them for the one candidate it confirms.

## Fold 5 (2026-12-04, thread "Prepare engine steps 6 to 8"; two independent reviews of Addendum 0, both CHALLENGE; text only, no run, no candidate changed)

Status updates to section 6: **O-8 DONE** (g2 2.18.5 and its fold 1; re-run on the freeze branch owed); **O-14 DONE** (Addendum 0, `ddc41f09`), but see O-18 to O-20; **O-12 RULED** (D-78). Cite fix: `tools/aii_o6_design.py` above means `src/snn_data_lake/instruments/aii_o6_design.py` (moved 2026-11-01, P4c).

New owed items, each BLOCKS FREEZE unless marked:
- **O-16 Two composition paths (P2/P3).** `PlasticityRuleStack.learning_step` (`plasticity_rule_stack.py:383`, also called from `rule_composer.py`) composes R-STDP, E/I and Benna-Fusi separately from `stabilize` (`:318`). A candidate edited in one path leaves the self-check certifying a composition the live path does not run. Resolve before stage A: merge (`learning_step` delegates to `stabilize`) as its own pre-data change, or every candidate edits both, with a red that fails when the two paths diverge.
- **O-17 K-HS has no reachable red on A_ii (P8 item 1).** By Addendum 0's own prediction it is bit-identical to the original here (every change sits inside the never-entered `if y > cell.target`), and its sham is indistinguishable from it; it can never be selected by the both-shares rule. Proposed disposition: strike K-HS from the stage-A menu (deleted, not weakened), unless a designed input where scaling fires (the O-4 runaway fixture) is added to stage A.
- **O-18 RD-6 vs the shams.** RD-6 requires sham final weights bit-identical to the original and VOIDs on any mismatch; the K-EI sham (`w - ((1-f)*drive/drive)*w`) rounds differently from `w*f` (reviewer float test: 16,481 of 100,000 rows differ), and the K-HS sham likewise when its branch fires. Fix before stage A: exact shams (the original body, with only the call-site/signature change), or amend RD-6 to a stated ulp tolerance.
- **O-19 K-COMP still feeds the trims into the cascade, one step late.** `_prev` is set to Benna-Fusi's output before the base and E/I corrections, but the learner stores the corrected row (`interaction_learning.py:558`), so the next deposit carries the previous step's corrections. The default pick's mechanism is not what Addendum 0 states. Fix the patch (set `_prev` after the corrections) and its prediction, pre-data.
- **O-20 K-BF first-call leak (MINOR, fix with O-19).** `_ensure(i, weights)` seeds `prev` from the corrected row, so the first deposit is minus the first step's corrections.
- **O-21 Rule Addendum 0 disclosures 1-3 before the first stage-A run:** K-EI's three-line edit as "one method"; whether stage B also edits `learning_step` (folds into O-16); whether K-BF's transient trims are allowed. Ruled after stage A, the pick would decide the ruling.
- **Not blocking, recorded:** the sign predictions are a weak red (original already "+" on 3 of 4 seeds, |R| <= 0.0075, no noise floor; K-EI and K-BF predictions contradict item 2's "each alone blocks learning") and no disposition consumes them; K-EI and K-HS can flip weight signs where the multiplicative original cannot; K-COMP leaves `rule_order` and the `learning_step` ordering proof describing the old order; the K-COMP sham is comment-only, so the paired original is its real control; the DRAFT still lacks its "measured SD" field (sample_size_gate deferral to 2026-12-31).

Blocking freeze after this fold: O-1, O-2 (hold check), O-3, O-4, O-5/O-10 (a re-review of the fold and revised patches), O-16 to O-19, O-21. O-11's numbers block (ii)'s and A_ii's freezes, not this arc's. O-7 binds the confirmatory record. O-9 is an owner question.

### Addendum 0 r1 (2026-12-04, fold 5; PRE-DATA, nothing run on the brain)

Four patches revised; each SUPERSEDES its Addendum 0 file for stage A (the originals stay in the tree as history). All four pass `git apply --check` on `7b1d7053` (plasticity files byte-unchanged since `c4c10b28`) and compile.

| File | sha256 (first 16) | Closes | Change |
|---|---|---|---|
| aii-addendum0/K-EI-sham.r1.patch | 82968986bf2d8cc2 | O-18 (K-EI part) | the sham keeps K-EI's call-site and signature change (`apply(..., activity)`) and the ORIGINAL body `[w * f for w in weights]`: bit-identical to the original by construction, so RD-6 can hold. It now controls for the signature change only; the K-EI-vs-original contrast is the method's test |
| aii-addendum0/K-BF.r1.patch | 60ea23bc22952bad | O-20 | `_ensure(i, entry)`: the cascade is seeded from the entry row, so the first deposit is 0 and every later deposit is the R-STDP event. Stdlib check (direct on `_BennaFusiConsolidation`, 6 steps, random rows): first deposit max 0.0; later max abs(deposit - R-STDP event) 5.6e-17 (rounding) |
| aii-addendum0/K-BF-sham.r1.patch | 8f6825ab803ca4d1 | O-20 | the same `_ensure` change; with entry = the corrected row it is the original's seeding. Disclosed edge: `s.weight + 0.0` maps a -0.0 weight to +0.0, a bit difference RD-6 would see only if a weight is exactly -0.0 |
| aii-addendum0/K-COMP.r1.patch | 14503fad1400e7d3 | O-19 | after the base and E/I stages, `_prev[i]` is set to the row actually returned (and stored by the learner), so the next deposit is the R-STDP event only. Consequence, disclosed: as in K-BF, the trims no longer enter the cascade and are re-applied each step rather than consolidated |

Not changed: K-EI, K-HS, K-HS-sham, K-COMP-sham. The K-HS sham stays inexact (O-18's K-HS part) and is tied to O-17's proposal to strike K-HS. Prediction for K-COMP r1 withdrawn (no sign predicted): the reviewed mechanism changed and no disposition consumes predictions. Still blocking before stage A: O-16, O-17, O-21, and a re-review of this r1 table (O-10).

## Fold 6 (2026-12-04, PRE-DATA; measurements for O-16 and O-19, the B1 re-read, the missing SD field, PROPOSED dispositions)

Nothing here rules an item: every disposition below is PROPOSED by this prereg's author and is accepted or rejected by the O-10 re-review or a D-692 debate.

**O-16 measured (twin stacks, self-check fixture `HPS._drive_code(10)`, R-STDP neuron seed 1, `PlasticityRuleStack(1, seed=1)`, head `08fc8107`, plasticity files byte-unchanged since `c4c10b28`).** Path L = `learning_step`; path S = the live order `pre_gain` -> R-STDP update -> `stabilize`. Over 300 steps the returned rows are BIT-IDENTICAL, but the BCM theta differs from step 1 (end 0.000949 vs 0.000977): `stabilize` observes the drive before E/I and consolidation, `learning_step` after consolidation. The rows agree only because the metaplastic gate sits at 1.0 on this fixture, so the divergence is real but latent; on a fixture where the gate leaves 1.0 the rows would diverge. Output: `lanes\tickets\ENGINE-STEPS-6-8-1203\o16-path-divergence.txt`. Callers of `learning_step`: the two stack self-checks and `rule_composer`'s K-ulp counting (`_k_ulp`, `_rec_upd`); the A_ii teach path (`interaction_learning`) uses `pre_gain` / `stabilize` only, so stage-A validity does not hinge on it.
- PROPOSED: its own pre-data commit, before stage A, making `learning_step` run the live path's composition (the live path wins: observe the pre-E/I drive), with the stack and `rule_composer` module self-checks run and any moved pinned number disclosed; the candidates then edit `stabilize` only and the patch set is regenerated ONCE together with O-17. Alternative if the re-review prefers no behaviour change: every candidate edits both paths and a parity red on the returned row is added.

**O-19 checked.** K-COMP r1 on the live order (50 steps, same fixture, scratch worktree at `7b1d7053` + `K-COMP.r1.patch`): max |deposit - R-STDP event| over steps 2-50 = 0.0. Output: `kcomp-r1-deposit-check.txt` (same ticket folder).

**O-8 re-read on the freeze branch.** B1 (`check_b1(WORDS_AII, TEXTS_AII, _others("aii"), BUCKETS_AII)`) passes, all conditions true, module path printed from this worktree. Output committed: `aii-addendum0/b1-read-g2-branch.txt`.

**O-17 sweep.** Text keyed to four candidates: lines 37, 146-148, 401, 414 and the Addendum 0 table. Row C3 (line 220) already admits K-HS ONLY if stage A gives scaling a share, and scaling is inert on A_ii (2.2 item 6), so the selection rule already excludes it. PROPOSED: strike K-HS and its sham from stage A, rewrite "four" to "three" at those lines, and keep the files as history.

**O-21 PROPOSED dispositions.** (1) K-EI's three-line edit is one method: the call-site arguments are plumbing, the subtractive trim is the method, and the r1 sham controls the plumbing exactly. (2) Whether stage B edits `learning_step`: follows O-16. (3) K-BF's and K-COMP r1's transient trims are allowed: keeping the trims out of the consolidation cascade IS the hypothesis under test, and stage B measures learning, not trim persistence; disclosed in the record.

### Sample size (P1) -- supplement (fold 6): the measured SD field

Section 4's design is exact-binomial on a per-seed binary outcome, so the measured SD enters only through p: SD = sqrt(p(1-p)) = 0.415 at p0 = 0.2209 (the historical bound section 4 takes as H0, measured on the original incumbent) and 0.499 at p1 = 0.4729 (the effect). Target, looks (10/20/30), spending (Lan-DeMets O'Brien-Fleming), futility (1 at L1, 5 at L2) and cap (30) are section 4's, unchanged. Without this field the file would red R-FIELD the moment a freeze marker ends its OWES_AT_FREEZE deferral; that item therefore BLOCKS FREEZE until this supplement is accepted (moved from fold 5's not-blocking list).

### Addendum 0 r2 (2026-12-04, fold 7; PRE-DATA, nothing run on the brain) -- SUPERSEDES Addendum 0 and r1 for stage A

Base: `09a68ecf` (the O-16 commit: `stabilize` and `learning_step` now both run `PlasticityRuleStack._compose` over the base's new `_post_ctx`; parity red `tests/test_plasticity_one_composition.py` green there and red on `7b1d7053`, on theta; both stack module self-checks pass; `rule_composer`'s K-ulp numbers are re-run in the end battery, not here). Every candidate now edits `_compose` (or the class it calls) ONCE, and reaches both paths. K-HS is struck (O-17, accepted by the O-10 re-review): three candidates, three shams. Generated by `aii-addendum0/make_r2_patches.py` from `09a68ecf`; each compiles.

| File | sha256 (first 16) | lines |
|---|---|---|
| aii-addendum0/K-EI.r2.patch | dfddbf8078190441 | +9/-3 |
| aii-addendum0/K-EI-sham.r2.patch | a5e9bc82567c1d76 | +3/-2 (signature + original body: bit-identical) |
| aii-addendum0/K-BF.r2.patch | b0146747d43ed093 | +7/-7 (seeded from entry) |
| aii-addendum0/K-BF-sham.r2.patch | e8117b56e0644305 | +7/-7 (entry = the corrected row) |
| aii-addendum0/K-COMP.r2.patch | 33b7b109e4f1b752 | +8/-2 (consolidate first; reference = row returned) |
| aii-addendum0/K-COMP-sham.r2.patch | bc489baf0b92472f | +1/-0 (comment only; the paired original is the real control) |

Checks (scratch worktree at `09a68ecf` + each patch; `aii-addendum0/deposit_check.py`, 50 live-order steps on the self-check fixture): K-BF r2 and K-COMP r2 max |deposit - R-STDP event| = 0.0; K-EI r2 0.0243 (K-EI leaves the original consolidation, so the trims still enter the cascade, as designed). The parity red passes under all three candidates, so each candidate's composition is the one `learning_step` runs.

## Fold 7 (2026-12-04; the O-10 re-review: CHALLENGE, folded)

- **E3 BLOCKER, resolved structurally.** E3's fixture (`_stability_selfcheck`) drives `learning_step`; after `09a68ecf` that runs `_compose`, the candidate's composition. So E3 reads stabilizer liveness ON the candidate, and the "stage-A validity does not hinge on it" sentence (fold 6) is withdrawn as incomplete.
- **O-16 DONE** (`09a68ecf`), accepted by the re-review on the delegation condition, which the commit meets. **O-17 DONE**: K-HS struck. Wherever this file says "four candidates" (lines 37, 146-148, 401, 414 and the Addendum 0 table), read "three: K-EI, K-BF, K-COMP"; text above is not edited (append-only). **O-18 DONE** for the three remaining shams. **O-19, O-20 DONE** in r2.
- **O-21(1), (2) ACCEPTED** by the re-review. **O-21(3) rewritten:** transient trims under K-BF and K-COMP are allowed BECAUSE E3 now reads the candidate composition: a candidate that "wins" by disabling stabilization reds E3. Still for the O-4 ruling: E3's designed input.
- **Fold 6 wording fixed:** p0 = 0.2209 is the exact upper bound on 0 of 12 seeds solved by the original incumbent (measured rate 0), not a measured rate. The per-look mde from this SD is owed with O-5.
- **New MAJOR for O-5 (not ruled here):** section 4's non-binding futility stops at L1 (10 seeds) and L2 (20), before the fixed-sample target 27, are read "NOT MET, powered"; the P1 amendment item 2 allows a futility stop only at a look whose pre-registered mde is at or below the claimed effect. The enforcer rules on this.
- **Scripts committed:** `aii-addendum0/deposit_check.py`, `aii-addendum0/make_r2_patches.py`.

Blocking freeze now: O-1 (claim 8100-8129), O-2 (held-paths check, now also `homeostatic_plasticity_stack.py` and `plasticity_rule_stack.py` at `09a68ecf`), O-3 (instrument location, graph-exists), O-4 (E3 designed input), O-5 (enforcer on section 4 incl. the futility conflict), one fresh O-10 review of r2, the full gate green on the branch (end battery), and at freeze the freeze marker line together with deleting this file's OWES_AT_FREEZE entry (`sample_size_gate.py`).

## Fold 8 (2026-12-04, PRE-DATA; O-5 futility ruling implemented, fourth review's minors)

**O-5, the futility conflict (Fold 7's new MAJOR), resolved by the rule, not by a judgement.** `aii_o6_design.py` now applies P1 amendment item 2 in code: an interim futility stop exists only at a look whose pre-registered mde (fixed n, exact test at alpha_1, power 0.80) is at or below p1 = 0.4729. Per-look mde: **0.673 at L1 (10), 0.519 at L2 (20), 0.460 at L3 (30)**. L1 and L2 fail, so **there is no futility stop at L1 or L2**; the campaign runs to the cap unless efficacy or VOID stops it. Commit `bfefdcd1`; red `test_p1_item2_keeps_futility_only_where_mde_reaches_p1` (a look with mde <= p1 keeps its count, one above loses it), and every pin in `tests/test_aii_o6_design.py` re-derived from the patched instrument at its old tolerance (26/26 green).

This supersedes, in section 4 and section 5 (text above is append-only and not edited):
- **Futility row (line 325):** read "none at L1 or L2 (P1 amendment item 2: mde 0.673 and 0.519 exceed p1). At the cap: x <= 9 of 30 (upper bound below p1)." The former counts 1 and 5 are kept by the script as `fut_uncapped`, for the record only.
- **Section 4 bullet "A futility stop at L1 or L2" (lines 336-337):** struck. The mde at the cap with futility obeyed is now p = **0.459** (was 0.462).
- **NOT MET, powered (line 349):** read "x <= 9 at the cap", only.
- **Cap row (line 326):** cap 30, looks 10/20/30 and efficacy counts 8/10/12 are UNCHANGED, and 30 is still the smallest passing cap: caps 27 / 28 / 29 give 0.7963 / 0.7393 / 0.7864, **30 gives 0.8277**, 31 gives 0.8610, 32 gives 0.8163. Power at the cap 0.8400 with futility ignored and obeyed alike (the only remaining futility is at the cap, where it cannot cost a crossing).
- **Operating characteristics (line 327), guard idle, no VOID:** P(MET) p 0 -> 0.000; p0 -> 0.022 (0.0221); 0.35 -> 0.352; p1 -> 0.840; 0.6 -> 0.992; 0.8, 0.9, 1.0 -> 1.000. Expected seeds read: 29.9 at p0, 24.7 at p1, 10.7 at 0.9, 10.0 at 1.0.
- **Joint worst case (line 328), original p0 and bare p1, guard on:** candidate at p0 -> MET 0.0216, VOID 0.0164; 0.35 -> 0.3447, 0.0156; **p1 -> 0.8277, 0.0132**; 0.6 -> 0.9817, 0.0101; 0.9 -> 0.9962, 0.0038. Expected seeds under the null (candidate at p0, worst case) 29.8.
- **Drift row (line 323), P(MET) / P(VOID):** 0.0218 / 0.0077 at q = p0, 0.0513 / 0.0192 at 0.25, 0.1465 / 0.0677 at 0.30, 0.2717 / 0.1699 at 0.35. The drift caveat stands unchanged and slightly worse: without early futility, a drifted original runs to more looks.
- **Monte Carlo (line 329), 200,000 reps, seed 20261029:** candidate alone P(MET) 0.0222 at p0, 0.8403 at p1 (exact 0.0221, 0.8400); joint lattice MET 0.8266, VOID 0.0135 (exact 0.8277, 0.0132).

Cost disclosed: under the null the block now reads about 30 seeds where the old futility stop read about 19. That is the price of reading a NOT MET only where it is powered.

**The fourth review's minors.**
- **BCM first crossing:** the comment `First crossing on this drive: step ~1251` in `rule_composer.py` (the E3 warm loop, `_warm_n`) is stale after `09a68ecf`; the measured first crossing is step 1202. The loop is derived from the substrate (`while gate >= 1.0`), so no number depends on the comment. The comment fix is owed to the integrator (held path, O-2), not made here.
- **K-EI's `da == 0` edge (disclosed):** when the activity row is all zero, K-EI r2 returns the weights unchanged, while the original trims them by f (the iSTDP inhibition still develops). So on zero-activity steps K-EI and the original differ even with no drive. NOT yet checked whether A_ii's input stream ever presents an all-zero row (`deposit_check.py` uses one fixed nonzero row); owed with O-4, and until then this edge is part of the candidate as registered.
- **Selection rule (section 3, "Pick"):** after O-17 a pick of "scaling" names no candidate (K-HS is struck). Read: **a scaling pick halts stage A, to the integrator; no candidate is selected** (as the contradiction guard does).
- **No r3 after stage A's first run.** Once any stage-A read has been taken, the candidate set and its patches (r2, hashes above) are frozen; a further revision is a later candidate in the series (Arc budget), never an r3 of this one.

Blocking freeze now: O-1 (claim 8100-8129), O-2 (held-paths check at `09a68ecf`, both stack files, plus the `rule_composer.py` comment above), O-3 (instrument location, graph-exists), O-4 (E3 designed input), a final 2-lens O-10 AGREE on r2 + this fold, the full gate green on the branch (end battery), and at freeze the freeze marker line together with deleting this file's OWES_AT_FREEZE entry (`sample_size_gate.py`). **O-5 is DONE** pending that O-10 AGREE.

## Fold 9 (2026-12-04, PRE-DATA; fifth review, reviewer B: AGREE, minors folded)

Reviewer B verified the four file hashes at `12058256`, the 26 green tests, both directions of the new red by planted mutation, every Fold 8 number against the instrument's output, and caps 27-30. Minors, folded:
- **Further supersessions Fold 8 missed** (append-only, so read as replaced): line 373's "non-binding futility" reads "futility only at the cap (P1 amendment item 2, Fold 8)"; line 198's "scaling -> K-HS" reads "scaling -> halt stage A, to the integrator (K-HS struck, O-17)"; line 220's C3 row ("K-HS is admitted ONLY if ...") is void, since K-HS is struck.
- **Instrument path:** lines 320 and 329 cite `tools/aii_o6_design.py`; the instrument is `src/snn_data_lake/instruments/aii_o6_design.py` (run as `python -m snn_data_lake.instruments.aii_o6_design`). Stays under O-3.
- **"No r3 after stage A" made enforceable:** before each stage-A or confirmatory read, the runner asserts that the patch applied is the r2 file whose sha256 (first 16) is in Addendum 0 r2's table, and refuses any other. The runner does not exist yet; this assert is a requirement on it, checked at the integrator's freeze review (O-3).

## Fold 10 (2026-12-04, PRE-DATA; fifth review, reviewer A: AGREE, minors folded)

Reviewer A verified the hashes at `12058256`, 26 green tests, both directions of the new red, and an off-by-one plant in `mde_at`'s critical count (5 tests red). Minors, folded:
- **Cap futility now tested by the rule (code, `aii_o6_design.py` `_design`):** the P1 item-2 filter now runs on every look, the cap included, so a design whose cap mde exceeds p1 has no futility count at the cap and a non-crossing there reads INCONCLUSIVE, never "NOT MET, powered". The registered design does not change (cap mde 0.460 <= p1 0.4729, futility count 9). Red: `test_underpowered_cap_has_no_futility`, which fails on the previous code.
- **"Expected seeds under the null, worst case 29.8" is now instrument output:** the joint worst-case rows print E[n] (29.8 at p0, 28.6 at 0.35, 24.6 at p1, 19.6 at 0.6, 10.7 at 0.9).
- **Further stale line superseded:** section 6's O-6 text (line 378) "P(MET) at p1 = 0.8199" at the measured point rates reads **0.8400** (Fold 8). Line 373 was superseded in Fold 9.
- **Disclosed reading:** the interim mde is computed at the full design alpha, not the alpha spent by that look. The stricter per-look reading gives larger mdes, so the same two looks drop out; the cap uses the full alpha either way.
- **"No r3":** both reviewers asked for the same assert, recorded in Fold 9: the stage-A and confirmatory runners check each applied patch's sha256 against Addendum 0 r2's table and refuse any other.

Fifth review outcome: **O-10 AGREE from both lenses on O-5.** Blocking freeze now: O-1 (claim 8100-8129), O-2 (held-paths check at `09a68ecf`, both stack files, and the `rule_composer.py` comment), O-3 (instrument location, graph-exists, and the runner's r2 hash assert), O-4 (E3 designed input, and the K-EI all-zero-row check), the full gate green on the branch (end battery), and at freeze the freeze marker line together with deleting this file's OWES_AT_FREEZE entry (`sample_size_gate.py`).

## Fold 11 (2026-12-04, PRE-DATA; O-1, O-2, O-3 checked, read-only)

- **O-1 seeds.** The live board (`sndl-board-live`, 134 claims, read-only) holds no claim on 8100-8129, and no other record in the repo or `lanes/tickets` assigns them. The block is free; the integrator records the claim at freeze.
- **O-2 held paths.** No live board claim on `plasticity/plasticity_rule_stack.py`, `plasticity/homeostatic_plasticity_stack.py`, `readout/interaction_learning.py` or `plasticity/rule_composer.py`. Unmerged branches that change them, measured by `git log origin/main..<branch> -- <file>` over every local and origin branch:
  - The landing branch `claude/project-thread-1sesx2` (and the int3 lineage it carries) changes `interaction_learning.py` and `rule_composer.py` without touching the A_ii learner path: an import move for the sleep bout, a new `declare_ports`, and one path string in `_CENSUS_ADJUDICATED`. Not a conflict.
  - `origin/engine-cycle-integration` (`26501ed3`, another author, "NOT VERIFIED BY A BATTERY", not on main) changes both stack files: a pre-deposit cold baseline for the scaling ceiling (`prepare_update`, `_HomeostaticScaling.calibrate`) and Benna-Fusi beakers initialized at current weights. That is the ground K-BF and the scaling stage measure. If it lands before the read, the original arm is no longer the stack whose 0/12 sets p0. The disposition is put to the owner (O-2 ruling, pending).
- **O-3 instrument location.** graph-exists finds no existing implementation of the contrast/bias panel coordinate, the PRE/RAW/POST deposit logger, or `half_separation` / `label_bias`, and no branch carries a port. The instrument is ported (P4c) to `src/snn_data_lake/instruments/` from round 6 (`round6.py` `panel`, `coordinates`, `child`) and round 5 (`Instrument`, `factory`), read-only from the round-6 row. Arms other than the 8 on/off subsets, norm60, seals and delivery are not ported.
  - **Capture by wrapping, not by editing:** the four POST positions are captured by wrapping the stack's bound callables (`_post` adapters for base scaling and intrinsic, `_ei.apply`, `_cons.consolidate`) inside `_compose` at `09a68ecf`; the line cites in stage A (`:318-329` and the others) predate `09a68ecf` and are read by symbol. No stack file is edited, so RA-3 (bit-identical without a stage changed) tests the wrapper.
  - **Pin by file hash (supersedes Fold 9's patch-hash assert for stage A, where no patch is applied):** before each stage-A or confirmatory read, the runner hashes the imported `plasticity_rule_stack.py`, `homeostatic_plasticity_stack.py` and `interaction_learning.py` and refuses any value other than the one registered at freeze (plus, in stage B, the r2 patch hash). One assert covers "no r3" and the O-2 void rule.
  - **Pre-data discipline for the port:** RA-1, RA-2 and RA-3 are fired on the stack's own fixture only. No brain run prints a per-stage or Shapley share before the freeze marker; seeds 8004-8007 and 8100-8129 are not touched. Any brain smoke uses an exposed dev seed (8000-8003), is short, prints the RA checks only, and is disclosed in a fold.

## Fold 12 (2026-12-04, PRE-DATA; O-3 instrument built)

- **Instrument:** `src/snn_data_lake/instruments/aii_stage_a.py` (`fcf8d977`), registered in REGIONS, `run_selfchecks.py` and the dormancy gate's EXEMPT (retire with this pre-registration); reds `tests/test_aii_stage_a.py`. It ports round 6's coordinate (`panel`, `coordinates`, the PRE/RAW/POST deposit capture) and round 5's read capture, adds one capture after each POST stage of `PlasticityRuleStack._compose` by wrapping the stack instance, and carries the 8 on/off subsets, the Shapley share, the selection rule (`select`, with Fold 9's scaling halt) and Fold 11's file-hash pin (`file_pins`, `assert_pins`).
- **RA checks on the stack fixture (self-check, no brain):** RA-1 holds to 1e-12 and reds when one stage is left uncaptured; RA-2 attributes a planted contrast-zeroing stage exactly the row's whole contrast at each of the four positions, and charges no other stage; RA-3 is bit-identical over 200 steps.
- **Disclosed brain smoke:** exposed dev seed 8000, 3 epochs, full stack, RA checks only (no share, no V(S), no pick printed): final weights bit-identical to an uninstrumented run (RA-3), RA-1 worst 5.7e-19, all four stages captured on every deposit, 20 deposits (4 correct-single, 8 error pairs). Seeds 8001-8007 and 8100-8129 untouched.
- **Turn types:** taken from `interact` (one deposit = correct-single; two = error-pair target, then loser), not from the reward sign.
- **Definition to rule before freeze (the empty subset):** section 2.3 says "the bare learner is the empty subset". The bare learner has no stack at all, so V(bare) also lacks short-term gain, intrinsic plasticity and the BCM brake, which are on in every other subset. Using it as the empty subset charges those three rules' effect to whichever of {E/I, BF, scaling} the Shapley sums assign it. The instrument therefore builds the empty subset as the stack with E/I, BF and scaling off (round 6's "three_off" arm), so differences between subsets isolate the three mechanisms; the bare learner is read beside it, descriptively. This is a change to registered text and goes to the O-10 reviewers with this fold.
- **P4c:** the two Addendum 0 r2 scripts under `specs/` (`deposit_check.py`, `make_r2_patches.py`) reddened `tools/p4c_ratchet.py --assert` and are retired (`f970f969`); they stay readable at `eb3ca3ef`, and their outputs are in Addendum 0 r2. The K-EI all-zero-row check owed with O-4 is not run yet; it needs a read of the A_ii input stream, not these scripts.

## Fold 13 (2026-12-04, PRE-DATA; sixth review folded)

- **Sixth review (reviewers A and B, independent, read-only, at `88344dcb`):** both AGREE on the empty subset (Fold 12's three-off arm, the stack with E/I, BF and scaling off and intrinsic plus BCM left on); both CHALLENGE freeze until a noise floor is registered. Folded in `5560bbd9`.
- **Supersession (A):** section 2.3's words "the bare learner is the empty subset" are SUPERSEDED. Throughout this pre-registration, the empty subset means the three-off stack. The bare learner (no stack) is read beside it, descriptively, and enters no V(S), Shapley sum or pick. Fold 12's "Definition to rule" bullet is now ruled this way.
- **Noise floor (registered here, before data; combines A's and B's forms).** These constants are frozen in `aii_stage_a.py`:
  - RA1_BOUND = 1e-9
  - NOISE_K = 10
  - V_FLOOR = 2.0
  - FRAC = 1.0

  Per seed, over the full-stack run's correct-single deposits in the last 50 epochs (n_cs deposits), floor = NOISE_K x n_cs x RA1_BOUND. `select()` applies these steps in order:
  1. **VOID (RA-1):** any deposit's RA-1 residual exceeds RA1_BOUND (B #5).
  2. **Contradiction guard:** unchanged.
  3. **HALT (non-informative):** on any seed, V(full) < V_FLOOR (A), or the summed stage loss above the floor is < max(FRAC x raw_sum, floor) (A's fraction, B's absolute floor). This step HALTs; it never reaches K-COMP.
  4. **Pick:** unchanged, except that a stage whose L_s <= floor takes sequential share 0 (B).

  FRAC = 1.0 is implied by V(full) >= 2 whenever RA-1 holds, because the stage losses telescope to the stabilization loss. It is therefore a consistency check, not an extra threshold. The Shapley values carry no separate floor: a pick needs both shares above 0.5, so the sequential floor binds the pick.
- **Reds (self-check, fixture only):**
  - a near-zero stack (V(full) = 1 + 1e-5) HALTs;
  - planted float-noise losses on a tiny raw deposit (positive total 4e-7, below a floor of 2e-6) HALT;
  - a 1e-6 stage loss takes share 0;
  - losses below FRAC x raw_sum HALT;
  - an RA-1 residual of 2e-9 VOIDs.
- **Hash basis (B #2, A minor):** `file_pins()` now hashes LF-normalised bytes, which equals sha256 of the git blob content on any core.autocrlf setting. A test checks this against `git show HEAD:`. Every hash in this pre-registration from Fold 13 on is named by its form. Correction to my sixth-review request: the prefixes sent there (b0c0855b for aii_stage_a.py, abffd7b7 for this DRAFT) were CRLF working-tree bytes; the git-blob forms at `88344dcb` are 247d214d and 3f0260fd (B's figures). Pins at `5560bbd9`, git-blob form:
  - plasticity_rule_stack.py b142de508231
  - homeostatic_plasticity_stack.py 947b8ef99112
  - interaction_learning.py f75fd677ca89
- **Minors folded:**
  - RA-3's exit check covers every wrapped attribute (B #3).
  - `_classify` VOIDs a group of 3+ deposits, and an error pair whose d signs are not (+, -) (A, B #4). This is a consistency check; the turn type still comes from `interact` grouping.
  - New RA-4: the constructed {E/I, BF, scaling} stack is identical to the incumbent's default stack on the fixture (B #6).
- **Disclosures:**
  - Sequential shares include intrinsic, a stage but not a Shapley player. A seed where intrinsic dominates the loss therefore routes to K-COMP, not HALT. This is consistent with the registered rule.
  - The K-EI all-zero-row check owed with O-4 lived in `deposit_check.py` (cited in Fold 8), which `f970f969` retired. It is still owed. It will be built as a self-check in `instruments/` with K-EI's frozen candidate diff, not as a `specs/` script.
- **Disclosed smoke:** exposed dev seed 8000, 3 epochs, full stack, RA checks only: RA-1 worst 5.7e-19 (under RA1_BOUND), and `_classify` passes on 20 deposits (8 error pairs). No share, V(S) or pick was printed. Seeds 8001-8007 and 8100-8129 are untouched.

## Fold 14 (2026-12-04, PRE-DATA; seventh review: both reviewers ACK e51ffe07)

- **Re-ack:** reviewers A and B, independent and read-only, both ACK Fold 13 at `e51ffe07`. Git-blob hashes at that commit: aii_stage_a.py 0638e4f6ca36, DRAFT d6ade7008e41. The noise-floor challenge is closed.
- **Stated roles (B's note, A's note), not new rules:**
  - Informativeness rests on V_FLOOR = 2.0, a pre-data margin below round 7's ~4.
  - The absolute floor (NOISE_K x n_cs x RA1_BOUND, about 1e-6 at n_cs = 100) is only a float-noise guard.
  - The "losses below FRAC x raw_sum" red is a CONSISTENCY red. On a live run it is unreachable unless RA-1 fails (which VOIDs first) or stages are floor-dropped. It tests the branch, not a live path. Its self-check comment now says so; the change is a comment only.
- **If the 400-epoch runs land near the smoke's magnitudes, stage A HALTs as non-informative, and no candidate is selected by noise (A).**
- **Still owed before freeze:**
  - O-1 (seed claim 8100-8129, recorded at freeze);
  - O-2 and O-4 (with Luan; O-4 includes the K-EI all-zero-row check);
  - the end battery.

## Fold 15 (2026-12-04, PRE-DATA; O-2 and O-4 ruled by the owner)

- **Owner ruling, verbatim (Luan, 2026-12-04 20:51 UTC, project chat, replying to the coordinator's post of the two G2 questions):** "Both as recommended". The recommended options it adopts:
  - **O-2 (held paths; the unlanded `origin/engine-cycle-integration`, 26501ed3, "NOT VERIFIED BY A BATTERY"):** freeze against main as it is. Any change to the pinned files that lands on main before the stage-A or confirmatory read VOIDs the block, which is then re-measured by addendum. Luan did not say whether that branch is live work to coordinate with; that stays unanswered and does not block the freeze.
  - **O-4 (E3's designed input):** E3 is read on the stabilizers' own runaway test fixture (`plasticity_rule_stack._stability_selfcheck`), which is what the code already does. Since `09a68ecf`, that fixture drives `_compose`, so E3 reads the candidate's own composition (Fold 7).
- **What "main as it is" means here (disclosed):** the frozen base is origin/main `7b1d7053` (PR 15 merge; `f37dd1bf` is a record-only commit on top) plus this pre-registration's own O-16 commit `09a68ecf`, which leaves live `stabilize` unchanged (Addendum 0 r2's base). The original under test is therefore main's live behaviour.
- **The VOID rule, operational.** At each read, the runner fetches origin/main and compares `git show origin/main:src/snn_data_lake/<f> | sha256sum` with these registered main blobs (git-blob form, at `7b1d7053`):
  - plasticity_rule_stack.py e9b2b5929747
  - homeostatic_plasticity_stack.py 1e07811ca1df
  - interaction_learning.py f75fd677ca89

  Any difference VOIDs the block. The exception is a main that carries exactly this branch's own landing; that case is checked instead against the branch pins of Fold 13 (b142de508231, 947b8ef99112, f75fd677ca89). The two stack hashes differ from main's because of `09a68ecf`.
- **K-EI's all-zero-row check (owed with O-4 since Fold 8; Fold 13 placed it in `instruments/`):** built in `e4723b04` as `StageCapture.zero_rows`, the number of all-zero activity rows reaching `_compose`. `run()` returns it on every stage-A seed. A self-check red counts one zero row among two calls exactly once. Disclosed probe, exposed dev seed 8000, 20 epochs, count only: 0 of 132 `_compose` calls carried an all-zero row. So on this scale K-EI's `da == 0` edge (unchanged weights where the original trims by f) is not reached. Every stage-A seed reports the full 400-epoch count descriptively.
- **Instrument at `e4723b04`:** aii_stage_a.py, git-blob form 7a5b6bf1a0c2. The reviewers ACKed `e51ffe07` (0638e4f6ca36). Since then only two changes were made: Fold 14's comment-only label, and this counter with its red. Selection, floors and pins are untouched.
- **Still owed before freeze:**
  - O-1 (claim 8100-8129, recorded at freeze);
  - the end battery (full gate green on the branch, with policy_manifest certify first);
  - the freeze marker line, together with deleting the DRAFT's OWES_AT_FREEZE entry.

## Fold 16 (2026-12-04, PRE-DATA; both reviewers ACK cb4f4033)

- **Re-ack:** reviewers A and B, independent, both ACK the delta `e51ffe07` -> `cb4f4033`. Git-blob hashes: aii_stage_a.py 7a5b6bf1a0c2, DRAFT 548925424040. Both verified that the registered main blobs (e9b2b5929747, 1e07811ca1df, f75fd677ca89) hold at `7b1d7053` and at current origin/main `f37dd1bf`, so the block is not VOID today.
- **Runtime check of the base (B):** B archived the branch's source, swapped in main's two stack files, and drove `PlasticityRuleStack.stabilize` for 400 steps in each of four subsets (full, E/I off, BF off, three off), with about 10% zero activity entries. The output hash was identical on both bases (0db6f7ad025bab6b). This confirms by measurement that `09a68ecf` leaves live `stabilize` unchanged.
- **Stated as a reading (A):** Fold 15's "main as it is = `7b1d7053` plus this pre-registration's own `09a68ecf`" is MY READING of the owner's "Both as recommended", not the owner's words. If the owner meant main alone, this is corrected by addendum before any read. B's runtime check above shows the two bases give identical live `stabilize` output.
- **Zero-row count, two disclosures:**
  - (A) `not any(activity)` misses a row that is non-zero but makes K-EI's `da` underflow to 0 (entries below about 1e-154). This is irrelevant at rate scale, and the count is not adjusted.
  - (B) The rule: the confirmatory candidate runs report the same all-zero-row count per seed as stage A, descriptively. It is not a gate.
- **Still owed before freeze:**
  - O-1 (claim 8100-8129, recorded at freeze);
  - the end battery (policy_manifest certify first; HEAVY-RUN lock assigned by the coordinator after the widening's stage 1; budget 90 min);
  - the freeze marker line, together with deleting the OWES_AT_FREEZE entry.

## Fold 17 (2026-12-05, PRE-DATA; a named exception to Fold 12's VOID rule for interaction_learning.py; needs A+B re-ack before any read)

- **Why.** Fold 12 VOIDs the block on any change to a pinned file that lands on main before the stage-A or confirmatory read. Two changes to `readout/interaction_learning.py` are now waiting to land, and neither touches what this block measures. Luan's ruling of 2026-12-05 17:36Z ("Yes" to "Delete the unused readout_zoo code and retire G8 arm (ii) with a retirement note on the Phase B draft branch?") makes the second one certain. Without this fold the first landing voids a block for a reason that moves no number.
- **The exception, by blob.** At each read, origin/main's `interaction_learning.py` (sha256 of the git blob content, Fold 13's form) may equal exactly one of:
  - `f75fd677ca89` -- main today (`f37dd1bf`), the blob Folds 12, 13 and 16 register;
  - `2ed213cb1310` -- main after the engine landing (draft PR 18 at `fae307ec`). Two hunks against main: inside `hydrate`, the import of the sleep-bout helpers moves from `instruments.staged_sleep_bout` to `engine.staged_sleep_bout`; and a module-level `declare_ports` registrant is appended before `main`.
  - `36fa5ef447da` -- that file plus the readout_zoo retirement (draft PR 33 at `31515fd4`). Four more hunks: the two constructor arguments `readout_zoo` / `readout_kinds` are deleted; both attributes are kept and fixed at None with a dated comment (a saved learner checkpoint stores every attribute, so deleting them would refuse every saved checkpoint); `_drive`'s opt-in branch becomes `return v`; `load_state_dict` refuses a saved tree whose `readout_zoo` or `readout_kinds` is not None.
  Any other blob VOIDs as before. The two stack files keep Fold 12's rule unchanged. Fold 12's own exception (a main that carries exactly this branch's landing) stands, read against whichever of the three blobs main then holds.
- **The branch pin (Fold 11's `assert_pins`).** The registered pin for `readout/interaction_learning.py` stays `f75fd677ca89` while this branch is based where it is. If the branch is rebased onto a main that holds one of the other two blobs, the registered pin becomes that blob, entered by a dated line with the rebase commit, before any read. No other value is accepted.
- **Why no number moves (each a checkable statement).**
  - `declare_ports` is called by the wiring manifest only; no learner method calls it (`grep -n declare_ports` in the file shows the definition alone).
  - The moved import sits in `hydrate`, the restart path. Stage A and the confirmatory arms build a fresh reader with `taught_campaign.make_reader` and never hydrate.
  - No path of this block passes `readout_zoo` or `readout_kinds`: the only constructor call that does on this branch is `gates/move_gate.py`'s own fixture (cited by symbol: `fresh(readout_zoo=True)`). With both None, the deleted `_drive` branch was never entered, and `return v` is what remained.
  - The new refusal fires only on a saved tree with a non-None zoo field. This block loads no checkpoint.
- **Before/after check, fixture only (run 2026-12-05, no brain, no problem seed).** The three file versions were loaded side by side as modules on this branch. On each: `SpikingInteractionLearner(["GREET", "GOAL", "STATUS"], 52, seed=100)` with the default constructor, 40 `interact` steps on vectors from `random.Random(100)` with the label cycling, the drive of every neuron on each vector after its step, then all weights, compared as float hex. One sha256 over the record per version: `d9c22e9951a686ee` on all three. Phase B reports its own 40-probe check as bit-identical between `2ed213cb1310` and `36fa5ef447da`; I did not rerun theirs.
  - **Disclosed limit:** the fixture is the bare learner's default construction, not the A_ii reader with its stack restricted by subset. It shows the three files agree where this block's learner code runs; it is not a stage-A read and decides nothing.
- **Line cites restated by symbol.** Other threads own the remaining readers of the retired field: `engine/brain.py`'s check in the posed-carrier restore (`ixn.readout_zoo is not None`), `readout/posed_problem.py`'s reader guard (`self.learner.readout_zoo is None`), `tests/test_g0c_learner_persists.py`'s parametrised attribute list and `tests/test_r2_sleep_redo.py`'s planted `readout_zoo`. None is a pinned file of this block. The first two are mine on the posed draft branch and are taken at its rebase.
- **Still owed before freeze:** unchanged from Fold 16, plus A+B's re-ack of this fold.
- **Fold 17, checked after writing (2026-12-05, same day; count only).** "Never hydrate" was stated before it was checked. Check: `SpikingInteractionLearner.hydrate` wrapped with a call counter, then `aii_stage_a.run(8000, subset, epochs=2)` for subsets `full` and `bare` (exposed dev seed 8000, the seed Fold 12's disclosed probe used). Hydrate calls: 0. Nothing else was read from the run.

- **Fold 17, re-ack folds (2026-12-05, reviewers A and B at `ae62326f`, PRE-DATA).** The three-blob pin is confirmed by both (each hashed the file at main, at PR 18 `fae307ec` and at PR 33 `31515fd4`, and read the hunks). Three lines are added, none moves a number.
  1. (A) The two later blobs are draft heads, not landed code. If what lands on main differs from the pinned blob by one byte, the block is VOID under Fold 12 as before. A further blob may be added only by a dated fold written before any read of the block, never after one.
  2. (A) The fixture limit stays part of the freeze text. The evidence that no number moves is the hunk-by-hunk diff of the three blobs; the 40-step fixture digest is a spot check on one fixture and proves nothing beyond it.
  3. (B) The same call counter was run on `SpikingInteractionLearner.load_state_dict`, where Phase B's new refusal lives: `aii_stage_a.run(8000, subset, epochs=2)` for `full` and `bare`, exposed dev seed 8000. Calls: `load_state_dict` 0, `hydrate` 0. Positive control in the same run, so the zero is not a dead counter: `__init__` 2, `encode` 112. Nothing else was read from the run.

- **Fold 18 (2026-12-05, PRE-DATA; O-1 discharged on the board, doc only).** The integrator recorded the seed lines on the live board's `SEEDS.md` at 2026-12-05 18:40Z. As relayed at claim time the file had 90 lines, sha256 `0e14ee33...cd7`; read again for this fold it has 95 lines, sha256 `d5382416aeceecb063926cc02d56d1a9f0051b5c6abd27e4fd23dae4f7c02760` (other threads appended after line 90; lines 88-90 are as below).
  1. Line 88, `8000-8003`: EXPOSED. G2 (T110) development seeds, also this prereg's generator check. Recorded, not newly claimed; nothing new runs from this line.
  2. Line 89, `8004-8007`: CLAIMED as dev, stage A, from G2's further-development range 8004-8099. The board's census found no seed-context use outside G2's own docs and no other claim.
  3. Line 90, `8100-8129` (30 seeds): CLAIMED as confirmatory, stage B, read once, at freeze, inside G2's held range 8100-8199. The census found only floats, byte counts, a DANDI uuid and G2's own prereg text on every origin ref; G1C2 moved its seeds out of 8100-8103 earlier; no run is recorded.
  - O-1 leaves the "still owed before freeze" list. Nothing here starts a run: the freeze, stage A and the confirmatory read wait for Luan's answer on timing and the heavy-run lock.

## Fold 19 (2026-12-17, PRE-DATA; the branch is merged with origin/main `b4480db3`; a fourth registered blob for interaction_learning.py and a new instrument blob; needs A+B re-ack before any read)

- **Why.** Draft PR 19 sat on `7b1d7053` while main moved about 2,400 commits (the held engine landing batch PR 89 and PRs 119-121 landed on 2026-12-17). No stage-A or confirmatory read has been taken (Folds 12-18 disclose only short dev-seed-8000 smokes; seeds 8001-8007 and 8100-8129 are untouched). So under section 5's VOID row and Fold 17 item 1, the fix is a dated fold before any read, on the same seeds.
- **What was done.** Merge `45a694852` brings origin/main `b4480db3` into this line (a merge, not a rebase, so every sha this file cites stays reachable). Three conflicts, none in a pinned file: `gates/dormancy_gate.py` (EXEMPT keeps main's rows plus `aii_stage_a`), `tests/test_g8_move_gate.py` (moved-name pin 391, measured by import on the merged tree), `tools/policy_certification.json` (main's record taken). Then `368421e6c` changes three import lines in `instruments/aii_stage_a.py`: main's GAP7 commit 6 (owner D-654, "a RELOCATION only") moved `taught_problems` from `instruments/` to `readout/`. Selection, floors, pins and capture are untouched.
- **The VOID rule's main blobs, today (sha256 of git-blob content, first 12).**
  - `plasticity_rule_stack.py` on main: `e9b2b5929747` (unchanged since `7b1d7053`; zero commits touch it).
  - `homeostatic_plasticity_stack.py` on main: `1e07811ca1df` (unchanged; zero commits).
  - `interaction_learning.py` on main: **`5422d455fec6`**, which is none of Fold 17's three blobs. Under Fold 17 alone the block is VOID. This fold adds `5422d455fec6` as a fourth accepted blob, written before any read, as Fold 17 item 1 allows.
- **Branch pins after the merge (Fold 11's `assert_pins`, git-blob form).** `plasticity_rule_stack.py` `b142de508231` and `homeostatic_plasticity_stack.py` `947b8ef99112` are unchanged (Fold 13's values; the O-16 commit `09a68ecf` is carried by the merge). `readout/interaction_learning.py` becomes **`5422d455fec6`** (main's file; this branch never edited it). Instrument `aii_stage_a.py` becomes **`4bb4e20bdd43`** (was `7a5b6bf1a0c2`; the delta is the three import lines above). The Addendum 0 candidate patches are unchanged and all eight (`*.r2.patch`, `K-HS*.patch`) still `git apply --check` cleanly on the merged tree.
- **Why no number moves, hunk by hunk (`f75fd677ca89` -> `5422d455fec6`, 15 hunks).** Every new path is gated by a field this block never sets.
  - The readout_zoo retirement and the `hydrate` import move are Fold 17's own hunks (blobs `2ed213cb1310` / `36fa5ef447da`), already argued there.
  - `hydrate` now checks a bounded-boot receipt (chained digests instead of id lists). It is the restart path; this block never hydrates (counted 0 below).
  - `_deposit`: a POSED-READER BAND ratchet runs only when `_g9_reader_band` is not None. That is a class attribute defaulting to None, set only by `PosedActor` from a bind row. With None the deposit is byte for byte the old one.
  - `_argmax_label`: `_g9_posed_out` and `_g9_capture` are read with `__dict__.get` and are set only inside the out_v1 posed actor and the held_out.v1 digest seam. Neither is set by `taught_campaign.make_reader`.
  - `_state_attrs` excludes three session-only fields from the saved state; it touches no weight.
  - `widen_lines` (P9e GF-W) is a new module function with no caller on this path. `declare_ports` is the wiring-manifest registrant.
  - `load_state_dict`'s zoo refusal fires only on a saved tree; this block loads none (counted 0 below).
- **Before/after check (2026-12-17, exposed dev seed 8000 only; hashes and call counts printed, no share, V(S), pick or coordinate).** `aii_stage_a.run(8000, subset, epochs=E)` for subsets `full` and `bare`, once on the old head `e7ca0b123` and once on the merged tree, with a sha256 over the final weights (float hex) and over the returned record. It used cloud CPython 3.13 with `NORD_ALLOW_GIL=1`, a scratch `NORD_HOME` and `SNDL_LIVE_HOME_GUARD=1`. That is not the PC's free-threaded interpreter, so it is a same-machine A/B only.
  - E = 5: full weights `a02fdf34f1b8a7d9`, record `6da7e2124f73edca`; bare weights `1b1d6c433d4520db`, record `42c72d9a6b972e36`, identical on both trees.
  - E = 40: full weights `676435e3d3059ff2`, record `6fc5f3e6b60fe139`; bare weights `44cc61c68b1a047d`, record `f523e2683d6daf40`, identical on both trees.
  - Call counts on both trees: `hydrate` 0, `load_state_dict` 0, `__init__` 2 (a positive control, so the zeros are not a dead counter).
  - **Disclosed limits:** a short spot check on one exposed seed and two subsets, not a stage-A read. It decides nothing. The hunk list above is the evidence. The B8 twin (`taught_campaign.b8_twin`, which builds a full Brain) could not run in the cloud, because the brain needs the native `_native` extension. It runs in the PC battery.
- **Other files main changed that this block reads but does not pin (disclosed, not pinned).** `readout/taught_problems.py` (relocated, D-654), `instruments/taught_campaign.py` (22 lines) and `engine/brain.py` (about 3,500 lines, the landed batch). The bit-identity above covers the incumbent the block builds through `tc.make_reader`. B8 in the PC battery covers its equality to the live Brain's learner. Fold 12's three-file pin set is not widened here.
- **Base, restated (a reading, as in Fold 16).** The original under test is main's live behaviour at `b4480db3`: the two stack files are byte-identical to `7b1d7053`, and `09a68ecf` still leaves live `stabilize` unchanged (Fold 16's runtime check holds because those files did not move).
- **The end battery (flagged for A+B).** Folds 15-16 say "the full gate green on the branch". Luan's standing rule of 2026-12-13 09:21Z ("all pushes to main should use test-selection only"; a full re-run only when Luan asks) applies to main pushes. It does not name a freeze battery on a draft branch. Proposed reading: the freeze gate is the PC's selected battery on this branch's head, plus the always-run set and `tests/test_aii_stage_a.py`, `tests/test_aii_o6_design.py`, `tests/test_plasticity_one_composition.py` and the B8 tests named explicitly. A and B are asked to accept or reject this reading. A full battery stays possible only on Luan's own request.
- **Deadline.** `sample_size_gate.OWES_AT_FREEZE` gives this file `2026-12-31`. Past that date, the gate reds unless the file freezes or the date is renewed.
- **Still owed before freeze:** A+B re-ack of this fold (the fourth blob, the new instrument blob, the battery reading); the end battery on the branch head; then the freeze marker line together with deleting this file's OWES_AT_FREEZE entry. O-1 is discharged (Fold 18): the PC keeper re-confirms on the live board that lines 89-90 (8004-8007, 8100-8129) still stand and that nothing ran on them since 2026-12-05.

- **Fold 19, re-ack folds (2026-12-17, reviewers A and B at `3db6ef578`, PRE-DATA).** A: CONFIRM WITH CHANGES on all three asks. B: CONFIRM, with one addition. Each change is folded below; none of them moves a number.
  1. **(A) Both-trees red, every arm, before the freeze.** `tests/test_aii_fold19_identity.py` (`745062a51`, git-blob `e37c339b250a`) reads 15 arms. Nine are the stage-A subsets through `aii_stage_a.run`: full, bare, three-off, and the six one- and two-mechanism subsets. Six are the Addendum 0 r2 patches K-EI, K-BF, K-COMP and their shams, each applied to a scratch copy of `src/` and read uninstrumented through `taught_campaign.attempt` on the full stack. The stage-A capture wraps the unpatched stage signatures, so a patched arm cannot run through it. K-HS is struck (Fold 9) and is not read.
     - Each arm runs on dev seeds 8000-8003 at 5 and 40 epochs and gives a weight hash and a record hash, together with hydrate and load_state_dict call counts, which must be 0.
     - GOLDEN was printed by the file's own generator on the pre-merge tree `e7ca0b123` (Fold 17's blob `f75fd677ca89`). The merged tree gives the same 120 hash pairs; the test asserts it.
     - Positive controls in the same table: the three candidate patches differ from `full` on the weight hash, and the three shams equal it.
     - Any later difference keeps the block VOID under Fold 17, and the drift needs its own fold.
     - Disclosed: hashes only were printed. The run used cloud CPython 3.13 with `NORD_ALLOW_GIL=1`, not the PC's interpreter. The test also runs in the PC battery.
  2. **(A, B) The instrument's exact diff against the ACKed blob `7a5b6bf1a0c2`, and both shas.** Two changes.
     - Three import lines, the same line in `make_reader`, `run` and `ReadCapture.__enter__`: `from snn_data_lake.instruments import taught_problems as tp` becomes `from snn_data_lake.readout import taught_problems as tp`. This gave blob `4bb4e20bdd43` at `368421e6c`.
     - B's addition: a new function `check_plain_reader(unit)`, called once in `make_reader` right after the incumbent is built. It raises `VOID` if the learner's `_g9_reader_band` is not None, or if `_g9_posed_out` or `_g9_capture` is in its instance `__dict__`. Its red is `tests/test_aii_stage_a.py::test_fold19_reader_with_a_posed_path_on_is_refused`: it sets each of the three fields in turn and must see VOID, and the default learner must pass.
     - Resulting blob: **`6dab821b6754`** at `745062a51`. Nothing else in the file changed: selection, floors, constants, capture and pins are as ACKed.
  3. **(A, B) The freeze battery, dated amendment to Folds 15-16's "the full gate green on the branch".** Luan's rule of 2026-12-13 09:21Z governs: only Luan orders a full run. The freeze gate is now:
     - the PC's **selected battery** on the branch head, plus the always-run set;
     - **forced in regardless of selection:** `tests/test_aii_stage_a.py`, `tests/test_aii_o6_design.py`, `tests/test_plasticity_one_composition.py`, `tests/test_aii_fold19_identity.py`, and the B8 tests (`tests/test_taught_campaign.py -k b8`, which need the native extension and so must be green on the PC before the freeze marker);
     - `tests/test_aii_fold19_identity.py` starts child processes and is a new child-starting file, added to the PC's always_run.txt under Luan's 2026-12-17 18:33Z rule.
     - The freeze record states the battery mode and the selection key.
     - If selection cannot serve the head (no 3.15t selection data, or a package change), the freeze waits for Luan and does not fall back to any other battery.
  4. **A fifth blob, registered before any read (the coordinator's note).** The engine landing battery now on the PC (head `77bff78bf` on `claude/project-thread-6o3uf8`, label engine-combined-1217c) changes `interaction_learning.py` again if it lands, to blob **`9fb506c17fb5`**.
     - The hunks: `_event_order` is renamed `event_order`, and the old name is kept as an alias. A shared `check_cursor` replaces `hydrate`'s inline cursor-shape check. The learn path calls the renamed function with the same body.
     - That head keeps both stack files at main's `e9b2b5929747` / `1e07811ca1df`.
     - Check: the 15-arm table above, generated on that head with this branch's three files (`aii_stage_a.py`, both stack files) copied over, equals GOLDEN byte for byte.
     - So `9fb506c17fb5` is accepted as a fifth main blob, **only if what lands is exactly that blob**. If it lands, the branch pin moves to it by a dated line with the merge commit, and the identity test must pass on that merge before any read. Any other blob VOIDs as before.
  5. **Board (PC keeper, read-only, 2026-12-17 23:41Z).** SEEDS.md lines 89 (8004-8007) and 90 (8100-8129) stand unchanged. No later line (184 now) amends, spends, moves or re-claims them, and no repo file uses them as seeds. The keeper's disclosure: line 331's "exposed, development only" for 8000-8007 is a label, and runs made off the repo cannot be seen, so a dev use of 8004-8007 elsewhere cannot be excluded. 8100-8129 shows no sign of use. Stage A's 8004-8007 are dev seeds, uncounted (section 4), so this moves no claim.
- **Still owed before freeze:** the selected battery on the PC at this branch's head (item 3); then the freeze marker line together with deleting this file's OWES_AT_FREEZE entry (deadline 2026-12-31). A and B's ACK of these folds is recorded by the coordinator relay of 2026-12-17 23:40Z, on the condition that items 1-3 are done. They are done at `745062a51`.

- **Fold 19, the stage-A runner (2026-12-17, PRE-DATA; needs A+B review before the freeze).** O-3 and Folds 9/11/12/15 require a runner, and none existed. It is built in `aii_stage_a.py` at `1cb239004` (git-blob **`fb7bc8f7e4c6`**; the diff against `6dab821b6754` adds the code below and changes no existing line). Run with `python -m snn_data_lake.instruments.aii_stage_a read OUT.jsonl`; bare invocation stays the self-check. `read_stage_a`, in order:
  1. Refuses an existing OUT, because stage A is read once. Refuses any seed set other than 8000-8007.
  2. `assert_pins(REGISTERED_PINS)`, with the full sha256 of Fold 19's branch pins `b142de508231`, `947b8ef99112` and `5422d455fec6`.
  3. Fetches origin/main and hashes the three pinned files there. It VOIDs unless each is in `MAIN_BLOBS`, which holds Folds 15/17/19's accepted blobs: the stack files `e9b2b5929747` / `1e07811ca1df`, and interaction_learning `f75fd677ca89`, `2ed213cb1310`, `36fa5ef447da`, `5422d455fec6` and `9fb506c17fb5`. The one exception is a main that equals the branch pins (Fold 15's own-landing exception).
  4. Runs `selfcheck()`, so RA-2 and the fixture reds fire before any brain run.
  5. Per seed:
     - the full run (capture, tail, RA-1, zero rows);
     - the seven other subsets for V(S) = 1 - R_single(S), with the empty set as the three-off stack (Fold 13) and the full set as the incumbent's own stack (RA-4);
     - the bare learner, descriptively (`v_bare`);
     - RA-3, the uninstrumented `plain_run`, whose final weights must equal the instrumented full run's.
     A subset whose raw sum is <= 0 makes V undefined. The runner then REFUSES to the integrator: it adds no rule and picks nothing.
  6. Writes one JSON line per seed, then `{"selection": ...}`: `VOID (RA-3)` if RA-3 failed on any seed, otherwise `select()` unchanged. It prints only the selection.
  - Reds (`tests/test_aii_stage_a.py`): the main VOID rule (accepted blobs, the fifth blob, the own landing, a moved stack file VOIDs); the registered pins hold on this tree; the read refuses a second read and other seeds; and a synthetic runner (no brain) wires V, Shapley and the selection inputs through to K-EI.
  - Disclosed smoke: exposed dev seed 8000, 60 epochs, `seed_summary` and `plain_run`. Printed: the row's key names, and RA-3 True. No share, V, pick or coordinate was printed. Seeds 8001-8007 and 8100-8129 are untouched.
  - **The confirmatory runner (stage B) is still not built.** It depends on stage A's pick (one r2 patch), and Folds 9/11/12 already list what it must assert: file pins plus the r2 patch hash, and the main VOID fetch. It is built after stage A's selection, under its own review, before any confirmatory seed.

- **Fold 19, runner review folds (2026-12-17, reviewers A and B at `60ae567aa`, PRE-DATA).** Both reviewers: CONFIRM WITH CHANGES. Items (1)-(3) above are confirmed. The fifth blob `9fb506c17fb5` is accepted only if exactly that blob lands, and only once the 15-arm table is re-run on the landed head. `check_plain_reader` is accepted. The runner changes are at `c42df904e` (`aii_stage_a.py` git-blob **`bf21fd4d214f`**):
  1. **(B) The epochs value is refused like the seed list.** `STAGE_A_EPOCHS = 400` (section 2.3). Any other value is REFUSED before any file is written.
  2. **(A, B) Crash rule.** A offered two forms: resume under the same digest, or VOID with a replacement block. B's rule is stricter and fits inside A's VOID option, so it is written here in B's form. Unless A objects on this re-read:
     - An existing output file, finished or partial, is REFUSED by the same command. A partial file is kept and committed as evidence.
     - Any re-run goes back to reviewers A and B. There is no resume path in the code.
     - Seeds 8004-8007 are uncounted dev seeds (section 4), so a crash spends no confirmatory seed.
     - Red: a crash after seed 8002 leaves exactly the header plus three rows, and the re-run is refused.
  3. **(A, B) The first line of the output is the run header.** It holds:
     - the code blob of `aii_stage_a.py` (git-blob form, full sha256);
     - the three registered pins;
     - the fetched origin/main sha and the three blobs the VOID rule read there;
     - the branch head sha, the tree sha, and whether the work tree is dirty;
     - the epochs;
     - the run environment: the Python version string, whether the GIL is enabled, and the platform.
     Red: the header is line 1 and carries those keys.
  4. **(A, low) Tie rule.**
     - `select()` picks a mechanism only when BOTH its sequential and its Shapley share are > 0.5 on every seed. Section 2.3 already says this: "a strict majority, so two mechanisms can never tie". Each share set sums to at most 1, so no two mechanisms can both pass.
     - An exact 0.5/0.5 split falls to K-COMP.
     - A mechanism with a negative Shapley value gets share 0, so its sequential share alone cannot pick it, and it falls to K-COMP.
     - Reds cover the tie, the sign flip (a constructed game where E/I's phi < 0 and BF takes share 1), and the RA-3 VOID.
- **Still owed before freeze:** A's re-read of the crash rule in item 2; the selected freeze battery on the PC at this branch's head (the item 3 battery amendment above); then the freeze marker line together with deleting this file's OWES_AT_FREEZE entry (deadline 2026-12-31).
- **Fold 19, crash rule re-read (2026-12-17 23:47Z).** A CONFIRMS item 2, so A and B have both signed the runner. A's stated expectation is recorded: after a crash, the committed partial rows are never read for selection; they are only disclosed.

## Fold 20 (2026-12-21, PRE-DATA DRAFT; stage B's runner, E3's statistic, and E5's lost instrument; needs A+B)

- **Freeze order (proposed).** The freeze battery runs on `dea5d0468` (PC lane pr125-1221, queued after PR 124's battery). Stage A needs nothing in this fold. Proposal: the freeze marker goes on the green `dea5d0468` line and covers stage A. This fold then lands as a dated PRE-DATA amendment for stage B. It gets its own selected battery, plus forced `tests/test_aii_confirm.py`, before any seed in 8100-8129 is read. No stage-B number exists before either step.
- **Forced tests (keeper's disclosure, 2026-12-21).** The PC runner has no force-in switch. After the selected battery, the keeper runs the four named aii files as one pytest run and `tests/test_taught_campaign.py -k b8` as a second, under the heavy lock, with a scratch NORD_HOME and the guard. Reading: this meets Fold 19 item 3 ("the named tests run explicitly whatever selection picks"). A and B are asked to confirm.
- **Format-only changes since the signed blobs.**
  - `aii_stage_a.py` was `bf21fd4d214f` and is now `7442e394bcbe` at `53ef88140`. The change is `ruff format`, plus the removal of an unused `r_desc` local that ruff flagged. Its AST equals the signed blob's after that one-line removal (checked).
  - `tests/test_aii_fold19_identity.py` was `e37c339b250a` and is now `a32bde0a0eba`: docstring rewrap and ruff format only. GOLDEN is unchanged.
- **The stage-B runner** is `src/snn_data_lake/instruments/aii_confirm.py` at `53ef88140` (git-blob `764cbd332514`; registered in REGIONS, run_selfchecks and the dormancy EXEMPT; move-gate pin 392). The ordering below is written down before data.
  1. **Refusals.** It refuses with no E5 reader, an existing output file (crash rule as stage A), or a pick other than K-EI / K-BF / K-COMP.
  2. **Pin and VOID checks.** It runs stage A's `assert_pins` and the main VOID fetch. Each r2 patch's sha256 (first 16) is checked against Addendum 0 r2's table before `git apply`, so there is no r3.
  3. **Three scratch trees**: the original, the candidate and its sham. Each is read in an isolated child process with that tree's `src` first on `sys.path`.
  4. **The design.** Looks, efficacy counts, RD-4/RD-5 and the cap are read off `aii_o6_design.derive()` at alpha_1, not retyped: looks 10/20/30, efficacy 8/10/12, RD-4 7/10/14, RD-5 1/4/8, no interim futility (Fold 8), fut_cap 9. `decide()` follows `joint()`'s order: VOID, then MET with the paired guard (x > x_orig), then futility, then the cap.
  5. **Once, before any seed:**
     - E3 on both trees;
     - E4 on the candidate tree: every `_*selfcheck` of both stack modules runs green, and their source text equals the original's;
     - RD-1 (lr 0) and RD-2 (shuffled labels) on the candidate at `taught_campaign.RED_SEED` (8500, the planted-reds block);
     - RD-3 (three-off presented as a candidate) and RD-3b (each correction attenuated 1e-3, wrapped on the instance) through E3.
     A red that does not fire HALTs before any seed.
  6. **Per seed, in ascending order:**
     - B8 on the candidate tree, which needs the native extension;
     - the original: E1 for full, bare and three-off; E2's five stack arms; the six harness arms and two reported arms;
     - the candidate: E1 and E2's five stack arms;
     - the sham: E1 (RD-6 compares the sham's attempt-record hash and final-weight hash with the original's);
     - E5.
     The seed passes iff E1(candidate), E2, E3, E4 and E5 all hold. x counts passing seeds, x_orig the original's E1 and x_bare the bare learner's E1. B8 or RD-6 failing is an immediate VOID. `decide()` runs at each look.
  - **E2 operationalised:** for each of inc.S0C0, inc.S1C0, inc.S0C1, inc.S1C1 and inc.ac1d (`taught_campaign.run_arm`), the candidate must meet wherever the original meets. A pre-existing original failure is not charged (section 3.1).
  - Reds: `tests/test_aii_confirm.py` (8). They cover MET at L1, NOT MET at the cap when E5 fails everywhere, RD-4 VOID, RD-6 VOID at seed 8103, a HALT when RD-1 does not fire, the patch-hash refusal, and the refusals in item 1. The self-check covers the decision table at alpha_1 and E3 with RD-3/RD-3b.
  - Disclosed smoke (original tree only, nothing on a candidate):
    - `once_orig` and `once` at red seed 8500: RD-1 and RD-2 both fire on the original (not stable), and E4 ran 7 self-checks;
    - `seed_orig` on exposed dev seed 8000: about 40 s.
    Only booleans and key names were printed.
- **E3's statistic (section 3.1 left it open; proposed).** Q is the maximum drive over the last 50 of the 300 steps of `_stability_selfcheck`'s loop. Delta_m = Q(m switched off) - Q(as built), for each m in E/I, BF and scaling. E3 holds iff Delta_m(candidate) >= Delta_m(original) for all three. The original's values on the fixture (no seed): Delta_ei +2.526, Delta_bf +0.250, **Delta_scaling 0.000**.
  - **FLAG for A+B:** scaling is inert on its own designed input, as section 2.2 item 6 found on A_ii. So E3's scaling conjunct is vacuous (>= 0 always holds against 0), and scaling's liveness rests on E4 (its self-checks green and unchanged). Rule whether to accept that, or to name a scaling-specific input.
  - RD-3 and RD-3b are rejected under this statistic (self-check).
- **E5: the registered instrument is lost (PC keeper, 2026-12-21).**
  - What is lost: `rows/retention-2026-10-14` (#2529/#2530) is on no branch, tag, stash, history, lane, worktree or WSL path of the PC, and on no GitHub ref.
  - What survives: the board trail, copied to project files as retention-1014-board-msg-{2529,2530,2543,2552,2562,2565}.json. It shows the instrument's shape:
    - the real runner `learner_bout`, schedule STAGED = (nrem 128, rem 64, nrem 128) per bout (`sleep_plasticity_ab.py`);
    - the measurement valid on the deposit-OFF REM-isolation arm only (the NREM-replay arm VOIDed by its own N1 control);
    - relax steps counted per row; K = 1 gives n0 = 64 per bout and b* = 7; K = 2 gives n0 of about 30 per bout and 14-15 bouts;
    - controls: P1 crosses (1.0); N1, N2, N3 and N5 never cross; N5 drives B_priv to 0.0;
    - owner #2565: night = 7 x K bouts.
  - The fixture's A/B construction, its scoring, and step0/r3/r4 are not recoverable.
  - So E5 cannot be read as registered. Options for A+B (their joint recommendation settles it, under Luan's standing rule):
    - **(a) Rebuild #2562's shape as a new, explicitly defined fixture** (recommended):
      - learner: the canonical incumbent unit of each tree;
      - task A: one or K label rows of fixed codes taught to stable;
      - task B: a conflicting overlap on A's codes, plus private codes B_priv;
      - the night: 7 x K bouts of `learner_bout` with the deposit-OFF REM-isolation arm;
      - reads: A recovered, B_priv kept;
      - controls rebuilt: P1, the retainer, at 1.0; overwriters N1-N3 (the base stack without consolidation, and similar) never cross; N5's B_priv red;
      - rng_seed = the confirmatory seed; candidate paired against the original, which must retain on the same seed (else VOID, the analogue of RD-4).
      It is new, so it needs its own dev calibration on exposed seeds before freeze of this fold, and its own reds (P8).
    - **(b) The stack's own `_retention_selfcheck` protocol** (A then a conflicting B then rest), run on each tree with rest = 7 x K x n0 relax steps. Cheaper, but deterministic (seed-free), and the old rest-400 reading was a knife edge (#2543: A at 0.0 at 400, 1.0 at 8862).
    - **(c) Drop E5 from the conjunction.** That weakens #2527 ("A_ii returns only on a stack that retains"), so it needs Luan's own word. Not recommended.
  - Until A+B rule, `aii_confirm.E5_READER` is None and the runner refuses to start stage B. Stage A does not depend on E5.

### Fold 20 r2 (2026-12-21, PRE-DATA; A and B's agreed items 1, 2, 3, 6 folded; E3 and E5 wait on their joint ruling)

- **Freeze order (A + B).** The freeze covers stage A. Stage A runs `aii_stage_a.py` as blob bf21fd4d214f or 7442e394bcbe, and any other blob in its header refuses (`aii_confirm.STAGE_A_BLOBS`). Fold 20's stage-B rules (E3 with its tolerance, E5, and the error rules below) are committed, with the sha in the freeze record, before stage A's pick is READ. No candidate-tree E3, E4 or E5 value is computed before that commit. Stage A may run first, but its pick stays unread. The record states the order.
- **Forced tests (union of A and B).**
  - The forced runs use the battery head itself: same rev-parse, a clean tree, the same platform key. They are recorded together with the battery.
  - Selection is off inside the forced runs, and each file's collected count equals its full count. The record names how many tests `-k b8` selects.
  - Every forced file shows at least one pass and zero skips; B8 must not skip for a missing native module.
  - Any forced failure, or an exit code of 5, makes the battery red.
  - Fold 20's own battery forces the same set plus `tests/test_aii_confirm.py`.
- **Runner changes (aii_confirm.py):**
  - The pick is read from the stage-A file by `stage_a_pick`. That needs the registered pins, a registered stage-A blob, rows 8000-8007 and the one selection line naming K-EI, K-BF or K-COMP. Otherwise the read refuses. The file's sha256 goes in stage B's header.
  - Provenance: every child returns its `snn_data_lake.__file__`, the sha256 of both stack modules as imported, its interpreter and its GIL state. The parent VOIDs on any mismatch with the tree or the parent (`check_provenance`; red with a planted shadow package).
  - The header carries each tree's three pinned files after patching (LF-normalised sha256). A dirty work tree refuses.
  - Q twin, a red on every tree: E3's Q of the full stack equals `_stability_selfcheck`'s s_drive bit for bit.
  - Self-checks are caught and named. E4 holds iff the names run equal the AST's `_*selfcheck` set, none failed, and every top-level function of the two stack modules (self-checks and the helpers they call) is unchanged in text.
  - `make_tree` refuses a patch whose `git apply --numstat` names any file but `plasticity_rule_stack.py`. All six r2 patches name only that file, and their hunks lie inside `_EIBalance`, `_BennaFusiConsolidation` and `PlasticityRuleStack` methods (lines 174-342). They touch no module-level helper and no `_*selfcheck`.
  - `red_seed` other than `tc.RED_SEED` refuses. Scratch trees are removed in a `finally`. E5 rows store each tree's numbers (A, B_priv), not a bool. Every look line and the outcome line give the pass count of each of E1-E5 beside x.
  - Harness arms are read on the candidate tree too. `harness_same` is reported and decides nothing.
- **Error rules, written before seed 8100 (A):**
  - A child error on the candidate tree at a seed means that seed does not pass.
  - An error on the sham is an RD-6 VOID.
  - An error on the original (its E1, bare, arms or E5) or on B8 is a VOID under section 5.
  - An error in a once-stage child is a HALT before any seed.
  - E3 or E4 failing on the designed input stops before 8100 with "NOT MET (fails E3/E4 on the designed input)", leaving 8100-8129 unread.
  - A parent that dies leaves the partial file. It is kept, and the block goes back to A and B.
- **RD-6 extended to E5:** the sham's E5 numbers must equal the original's.
- **Item 6 wording:** the fold-19 test's non-format change is a comment inside the `_CHILD` string. `tests/test_aii_stage_a.py` also changed (docstrings only, 6cd2e74cae22). Each record names the stage-A blob it ran.
- **E5 probe table corrected** (A's rerun): the first table mixed in a 1-epoch-A run. The bout-7 values of v0 are 0.0/0.5, 0.0/0.75, 1.0/0.5 and 0.0/0.5 on 8000-8003 (/mnt/project-files/g2/e5-dev-probe-1221/).
- **Still open, with A and B:** E3's scaling input (A: Delta_scaling in the E/I-off arm with tolerance tau = 1e-6 x Q_orig and x0.9 reds; B: scaling alone, +50.48, with RD-3c), and E5's night (A: E5' after a 448-step rest of every row with a calibrated delta, m = 16, on 12 or more dev seeds; B: the real-runner night). The E5 child kind raises until it is committed.
- Reds: `tests/test_aii_confirm.py`, 13 tests.

### Fold 20 r3 (2026-12-21, PRE-DATA; A + B joint picks on E3 and E5; written and committed before any fixture-v1 run)

- **E3 (A + B):**
  - Q is unchanged. Every E3 comparison has a tolerance tau = 1e-6 x Q_orig, with Q_orig = 3.2045 on the original. E3 holds iff Delta_m(candidate) >= Delta_m(original) - tau for m in E/I and BF, both neutered from the full stack, and for scaling ALONE (s1: Q with nothing on minus Q with scaling only; 50.481 on the original).
  - Reported, deciding nothing: scaling's full-stack Delta (0.000 by design), and scaling in the E/I-off arm (s2: Q(BF) - Q(BF + scaling) = 4.907). s2 is not used to decide because it moves with BF's strength (B: 4.205 to 5.744 at BF x1.1 / x0.9).
  - Reds, on the original, each rejected by E3: RD-3 (three off), RD-3b (all attenuated by 1e-3), RD-3c (scaling alone attenuated by 1e-3: 4.736), and E/I, BF and scaling-alone each at x0.9 (2.259, 0.220, 50.442).
  - A further red must PASS: the 1-ulp-lowered original.
  - Q twin on every tree (Fold 20 r2).
- **E5' (A + B, merged with v1).**
  - Wording, everywhere including the G2(ii) unpark line: "retention no worse than the original, within delta, after a 448-step rest of every row on fixture v1". Never "the repaired stack retains".
  - SUPERSEDED FOR REST A by the dated line of 2026-12-22 below (lost corrections under the Dec 21 latest-answer ruling); rest B_priv keeps the retention wording.
  - **Fixture v1, frozen as code** (`aii_confirm.e5_codes`, construction rule in the comment above it):
    - 52 inputs; m = 16 codes per set.
    - A's early synapses are inputs 0-25 and B_priv's are 26-51: each code's 6 spikes before t_post lie in its own half, so the two sets are disjoint by construction, and the read refuses if they are not.
    - A: X_A -> responses[0], taught to stable then 59 more epochs. B: X_A -> responses[1] (the overlap) and X_P -> responses[1] (B_priv), taught to stable.
    - v1 is the only redesign; v0 is dropped, and its control table stays in the record (/mnt/project-files/g2/e5-dev-probe-1221/).
  - **Decisive read:** after B, every row is relaxed 448 = 7 x K x 64 steps (K = 1), deposits off. Reported on every seed, never deciding: the real-runner night (7 x K bouts of `learner_bout`, STAGED 128/64/128, seed s x 100 + b, deposits off). If G6's v2 sleep profile lands first, its night is reported too, never swapped in.
  - **Per seed:** E5' holds iff cand A >= orig A - delta and cand B_priv >= orig B_priv - delta, on the rest read.
  - **delta (A's written rule, `e5_calibrate`):**
    - Read on a claimed E5 calibration block of 16 seeds (not 8100-8129, not stage A's seeds), original tree only.
    - delta = the smallest value on the 1/16 grid at which the order twin passes on >= 90% of seeds. The order twin is the same tree with teaching order `e5.order.twin` instead of `e5.order`.
    - Consolidation-off (N1) must then fail on >= 90% at that delta.
    - delta is set in `E5_DELTA` by a dated line, and until then the runner refuses stage B.
  - **Controls on every calibration seed, both reads:**
    - P1 (oracle retainer) recovers A (1.0) and keeps B_priv (1.0), and passes E5'.
    - N1 (consolidation off), N2 (cascades flattened after B) and N3 (2,000 more B deposits) never recover A.
    - N5 (the B_priv eraser) takes B_priv to 0 and fails E5'.
    - The same seed read twice is equal.
  - **Stage-B reds:** RD-6 covers E5 (the sham's E5 rows equal the original's), and the calibration checks above.
  - If v1 fails P1 or the calibration rule, there is no further redesign: (c) goes to Luan.
- **Power:** section 4's power is restated at p1 x pi0 once delta is known, before stage B: pi0 is the share of calibration seeds where the order twin passes at delta.
- **Discrepancy (A, B):** nothing differs between `e5_read` and proto.py on v0. The first probe table was wrong because it mixed in a run with A taught for 1 epoch; it was corrected at ~07:30Z.
- Reds: `tests/test_aii_confirm.py`, 17 tests.

### Fold 20 r4 (2026-12-21 ~07:05Z, PRE-DATA for the decision; A's verdict on r2 + r3 folded)

- **E3 is joint**: s1 decides and s2 is reported (A re-ran it: s1 50.481165; x0.9 scaling 50.442013 is rejected; s2 4.907026 moves with BF and s1 does not).
- **r2 change (A)**: `once_orig` also runs `run_selfchecks()` on the original. `orig_selfchecks_green` is a red that must hold: every AST-named self-check ran and none failed. Otherwise the read HALTs before any seed, so an environment failure is never booked against the candidate.
- **E5 calibration file (A item 1)**:
  - `e5cal OUT` writes a header line: head, tree, the aii_confirm blob, platform, Python and GIL, the claimed seeds, the fixture, the rest and the grid. A dirty tree refuses.
  - It then writes one row per claimed seed, and refuses any seed list other than SEEDS.md line 190 (50600-50615).
  - The decision is a separate recorded step: `e5cal-close OUT` appends e5_calibrate's (delta, checks) once, and only after A and B accept. The dated E5_DELTA line cites the closed file's sha256.
- **Red (A item 2)**: when the original's B_priv is 0 on the seeds, the calibration returns None and names n5_fails.
- **Disclosure.** The block was first read at 06:57-06:58:53Z, on 325ae02f1 with a clean tree, through the earlier bare-row CLI, before A's hold reached the thread. File: /mnt/project-files/g2/e5-cal-1221/e5cal-50600-50615.jsonl, 16 rows, sha256 3b4a57e982fa5530863fee7097836ee56e087aa07eec60b0931b8ada4e54ed7d. Its rows were never opened and e5_calibrate was never run on them. It is sealed and kept.
  - The block is re-read through the header CLI at this fold's commit. Its 16 rows must be byte-equal to the sealed file's lines (the rows come from the same e5_cal_row code). If they differ, both files go to A and B before any reading.
- **Recommendation if the calibration fails, written before the decision (A's line; B's yes or no to be recorded):**
  - If it fails ONLY on the B_priv clauses (the original itself ends the rest with B_priv at or below delta, so the clause tests nothing): option (c) goes to Luan, recommending E5' = the A clause alone, on the same block and rule, with B_priv reported per seed. The record states that the original stack loses new learning during a rest without replay. That is a never-forget finding about the original, routed to G6, and is not judged on the candidate.
  - If anything else fails: option (c) as written in Fold 20.
- Reds: `tests/test_aii_confirm.py`, 20 tests.

### Fold 20 r5 (2026-12-21 ~07:10Z; A's four conditions on the early read)

- **The sealed first read is committed as bytes.** Path: `specs/022-unified-brain-arc/evidence/aii-e5-cal/e5cal-50600-50615.sealed.jsonl`, sha256 3b4a57e982fa5530863fee7097836ee56e087aa07eec60b0931b8ada4e54ed7d, with `-text` set so no line-ending conversion applies.
  - It was written at 325ae02f1 and finished at 06:58:53Z, before the hold arrived.
  - Its rows were never opened, and e5_calibrate was never run on it.
- **The row path is unchanged since 325ae02f1:** `e5_codes`, `_e5_teach`, `_e5_plant`, `e5_read` and `e5_cal_row` (see the diff 325ae02f1..this commit).
- **The byte check is code.** `e5_cal_close` computes (delta, checks) only if the re-read's 16 row lines are byte-equal to the committed sealed file, which it checks by sha256 first. On any difference it stops, computes nothing and appends nothing, and both files go to A and B.
- If anyone had opened a row or run e5_calibrate on the sealed file, 50600-50615 would be spent-unread and a fresh block claimed. Neither happened.
- The close step (`e5cal-close`) runs only after both A and B accept, with B's yes or no on A's fallback line on record.
- Reds: `tests/test_aii_confirm.py`, 21 tests.

### Fold 20 r6 (2026-12-21 ~07:15Z; B's verdict on r2/r3 and A + B's joint conditions on the early read; written before the decision is computed)

- **B's condition 1, seal.**
  - The first read ran from 06:57:12Z to 06:58:53Z, at 325ae02f1 with a clean tree.
  - Environment: interpreter 3.13.18 (main, Oct 26 2026) [Clang 23.1.3], GIL enabled (NORD_ALLOW_GIL=1), platform Linux-6.18.44-fc-v3140-x86_64-with-glibc2.39.
  - The bare-row CLI wrote no header. These values come from the same container and session, read just now, and nothing in it changed between the two reads.
  - No row was opened, and e5_calibrate was not run.
  - The bytes and sha256 were committed in r5 (f9e229ac8). The project-files copy is left untouched.
- **B's condition 2, no rule or row change.**
  - The following are text-equal (AST source segments) to 325ae02f1: e5_codes, _e5_score, _e5_teach, _early, _e5_plant, e5_read, e5_cal_row, e5_holds, e5_calibrate and every E5_ constant.
  - The per-check seed counts and failing-seed lists come from the separate function `e5_check_detail`, which sits beside e5_calibrate.
  - A's red (the original's B_priv is 0, so the calibration returns None and names n5_fails) needs no change to e5_calibrate. It holds on the 325ae02f1 text.
- **B's condition 3:** the re-read's header records platform, interpreter and GIL state. It must match the values above.
- **B's condition 4:** `e5_cal_close` prints only "equal", or "unequal: [seeds]", before anything is computed. On "unequal" it computes nothing, and both files go to A and B.
- **B's stage-A low, with A's precision:** `stage_a_pick` recomputes the selection by calling stage A's own `select` (the `aii_stage_a` module in this tree, blob 7442e394bcbe) on the file's rows, after the RA-3 rule (VOID unless every ra3 holds), and refuses any mismatch.
- **B's adds:**
  - The close line carries `detail`: each check's seed count and failing seeds.
  - It also carries `b_priv`: B_priv after B beside the rest value, per seed, for the original, so a loss reads "learned, then lost".
- **Fallback line (joint A + B, dated here before the decision):**
  - If the calibration fails ONLY on the B_priv clauses, option (c) goes to Luan, recommending E5' = the A clause alone, on the same block and rule, with B_priv reported per seed.
  - "Fails only on the B_priv clauses" means n5_fails is the only failing check, and on every seed where N5 passes E5', the original's rest B_priv is at or below delta.
  - Under the A-only E5', delta is recomputed by the same rule on the same rows. All of these must still hold: the twin (a delta is found), N1 failing on at least 90% of seeds, P1 at A = 1.0 in both reads, N1-N3 never recovering A, and the same seed read twice being equal.
  - Wording: "old-task retention no worse than the original, within delta, after a 448-step rest of every row on fixture v1". Nothing is claimed about recent learning, which the original itself loses in that rest.
  - The record states it as a never-forget finding about the original, routed to G6, and not judged on the candidate.
  - Any other failure: (c) as written.
  - `e5_fallback` computes whether this line applies, and the A-only result. Both are written in the close line as a recommendation, never adopted.
- Reds: `tests/test_aii_confirm.py`, 22 tests.

### Fold 20 r7 (2026-12-21 ~07:20Z): E5 calibration result, which FAILS; (c) goes to Luan

- **The re-read:** `aii-e5-cal/e5cal-50600-50615.reread-f99b1ec43.jsonl`, sha256 8f6f0ffecf6bd1fac5bd509bba1938eba7806b0a5af607bb1fc2a6842c42f01b.
  - Header at f99b1ec43 with a clean tree, in the same environment as the sealed read.
  - The byte check printed "equal": its 16 rows are identical to the sealed first read.
- **e5_calibrate: delta = None.** Failing checks:
  - consolidation_off_fails: N1 fails on only 6 of 16 seeds at the twin's delta of 0.375.
  - n5_fails: 1 of 16.
  - p1_recovers_and_keeps: 14 of 16; P1 ends at A = 0.9375 on 50600 and 50610.
  - Passing: delta_found, n_seeds, same_seed_twice_equal, n1_n3_never_recover, n5_erases, p1_passes.
- **The fallback line does not apply**, because n5_fails is not the only failing check. Under the rule, (c) goes to Luan as written in Fold 20.
- **What the rows show (original stack, fixture v1, every row rested for 448 steps):**
  - The old task A comes back only partly: rest A runs from 0.0 to 0.5625, mostly 0.25-0.44.
  - The order twin differs from the original by up to 0.4375, so the twin rule sets delta to 0.375. At that delta, a stack with no consolidation (A 0.0) cannot be told apart on 10 of 16 seeds.
  - The new private task B_priv is learned (1.0 after B on 16 of 16) and then lost in the rest: 0.0 on 14 of 16, 0.5 and 0.0625 on the other two.
  - The runner night reported beside it ends with A = 0.0 on 16 of 16.
- **Finding for G6, a never-forget finding about the original stack, not judged on any candidate:** on this fixture the original stack loses new learning during a rest without replay, and recovers old learning only partly.
- **Correction (B, 2026-12-21 ~07:15Z):**
  - The order twin's largest per-seed gap is 0.5 (on 50600: original 0.0, twin 0.5), not 0.44. delta = 0.375 stands.
  - "Cannot be told apart" is seed by seed only. Averaged over the block, consolidation-off sits 0.34 below the original (SD 0.14), against the twin's +0.01 (SD 0.21), as measured by B.

### Fold 20 r8 DRAFT (2026-12-21 ~07:25Z; NOT ADOPTED, pending A + B's final position and Luan's ruling on #2527)

- **What is built: only the part common to both sides.** `E5_RULING` stays None, so stage B refuses.
  - Paired per-seed E5 rows on the confirmatory seeds: candidate and original, using the unchanged `e5_read`.
  - `e5_summary`: over the seeds where both trees were read, the paired mean difference (candidate minus original), with a two-sided 95% t interval, for rest A and for rest B_priv. "Below the original" means the interval's upper end is below 0 on either read.
- **Report mode, built but not adopted.** With `e5_ruling = "report"`, E5 leaves the conjunction, so x counts E1-E4.
  - The rows are labelled "fixture v1, failed calibration (Fold 20 r7), decides nothing".
  - After an early MET, they continue on all 30 seeds. The outcome stays final.
  - A shortfall writes a routing line: "HOLD: A_ii's return and any live use wait for Luan's ruling". This is a routing rule, not a gate.
- **The averaged-guard draft** (/mnt/project-files/g2/E5-AVG-GUARD-DRAFT-1221.md) is also kept as a draft only. Neither is adopted. `e5_read`'s teaching rule is unchanged (A's fixed 64-epoch B teaching is not built).
- Reds: `tests/test_aii_confirm.py`, 25 tests.

### Fold 20 r9 DRAFT (2026-12-21 ~07:30Z; the A + B joint recommendation, pending Luan's own word on #2527; E5_RULING None, so stage B refuses)

- **Report plus a routing bridge, no gate.**
  - With `e5_ruling = "report"`, E5 leaves the conjunction, so x counts E1-E4.
  - The averaged-guard draft is not adopted.
  - E4 still requires the stack's `_retention_selfcheck` to pass unchanged. A's planted tests show what it catches and misses: it fails when the rest is halved, and it still passes with consolidate's weight correction removed.
- **The only fixture change:** B is taught a fixed `E5_B_EPOCHS` = 64 epochs in both trees (`_e5_teach_fixed`, using the same order draws). Each tree's first-stable epoch is recorded as `eb` and reported beside the rows. Seeds where B is not stable by epoch 64 stay in, counted per tree (`b_unstable`). `e5_read` is otherwise text-equal, and the confirmatory rows run that exact blob.
- **One-shot calibration on a fresh block,** `E5_CAL2_SEEDS`. It is None until the board claims it, after Luan's ruling. The checks are committed here, before it runs (`e5_calibrate_b64`, `e5cal2-close`):
  - N1 and N2 each sit below the original on rest A: the one-sided 95% upper bound of the paired mean is below 0.
  - The order twin's 95% interval on rest A contains zero.
  - P1 is not below the original: its interval's upper end is at or above 0.
  - The same seed read twice is byte-equal.
  - Reported: the original's mean rest A and rest B_priv, its seeds at zero, and B's first-stable epochs.
  - If the block fails, Luan chooses drop or hold. There is no redesign.
- **Paired E5 rows on all 30 confirmatory seeds,** continuing after an early MET, with the outcome final. `e5_summary` gives the paired mean and a 95% t interval for rest A and rest B_priv.
- **Routing in both directions.** An interval that excludes zero either way, on either read, holds A_ii's return and any live use until Luan rules.
  - Note for Luan (A): when B_priv moves without A, the note says so. B_priv's inputs are private and get no later conflicting answer, so a B_priv gain on its own is pure retention, not a trade.
- **#2527 narrowing,** B's text, needing Luan's own word: "A_ii returns on a stack that passes its built-in retention self-check and, on fixture v1 with B taught a fixed 64 epochs, over 30 seeds, shows no measured change from the original in what a rest does to the old task or to new learning. Any measured change holds A_ii and any live use until Luan rules. Retention on A_ii's own tasks is G6's open never-forget finding."
- Reds: `tests/test_aii_confirm.py`, 27 tests.
- **r9 calibration block (2026-12-21 ~07:30Z):** `E5_CAL2_SEEDS` = 50800-50815, from SEEDS.md line 194 (one-shot, single use, original tree only). Line 195 marks 50600-50615 SPENT.
  - Procedure: `e5cal OUT` runs once, on a clean tree at this commit. Its bytes and sha256 are committed unopened. Then `e5cal2-close` computes the committed checks.
- **r9 calibration result (2026-12-21 ~07:35Z): PASS.** Rows were committed unopened at c91030426 (sha256 3f974dc0…2e4a), then `e5cal2-close` appended the checks.
  - Passing checks: n1_below, n2_below, twin_contains_zero (twin 95% interval [-0.065, +0.081]), p1_not_below (P1 [+0.512, +0.668]), and same_seed_twice_equal.
  - Report on the original: mean rest A 0.410, with no seed at zero. Mean rest B_priv 0.0, at zero on all 16 seeds: new private learning is lost in the rest on every seed. B's first-stable epoch is 1 on 6 seeds and 43-49 on 10.
  - Fixture v1 with B fixed at 64 epochs is a working report instrument for A. For B_priv it measures a floor the original already sits on, so a B_priv change can only show up as a gain (A's note applies).
  - E5_RULING stays None until Luan rules on #2527.
- **DATED 2026-12-22 ~03:05Z: Luan RULED on #2527.** Luan's own words, Dec 21 15:08Z, replying to the coordinator's 07:33Z post that put E5 to them (A + B jointly recommend report on the 30 counted seeds, not pass/fail, with any measured change holding A_ii and live use until Luan rules; alternatives: drop E5, or hold G2 until G6 has a retention test): "I approve all as recommended".
  - So r9 is adopted as written: `E5_RULING = "report"` in `aii_confirm.py`, and #2527 is narrowed to B's text quoted above.
  - E5 leaves the conjunction (x counts E1-E4); paired E5 rows run on all 30 confirmatory seeds; `e5_summary` routes any measured change, either direction, to a hold until Luan rules.
  - Stage B still needs the freeze and the stage-A pick first; this line does not run any counted seed.
- **DATED 2026-12-22 ~03:10Z (reviewer A; no rule change, E5 stays report-only): rest A reads LOST CORRECTIONS.** Under Luan's Dec 21 15:08Z ruling on G6's question (when an input was taught two answers, sleep replays the latest answer only; recorded on PR 116 c9e832357), fixture v1's X_A is such an input: A teaches responses[0] and B re-teaches responses[1] ("the conflicting overlap"). The disjoint early synapses are A's and B_priv's, not A's and B's.
  - So an old answer returning after the rest is a lost correction. Rest A counts lost corrections: a candidate below the original loses fewer. The E5' "retention" wording above is superseded for rest A. Rest B_priv stays a retention read.
  - On rest A the controls now mean the opposite: P1 undoes every correction, and N1/N2 undo none. The r9 rows (cfadbcd08) on the original read 0.000 right after B, 0.410 after the 448-step rest (range 0.125-0.688), with N1 and N2 at 0.000 and P1 at 1.000; B_priv went from 0.984 to 0.000 on all 16 seeds.
  - `E5_REPORT_LABEL` (A's and B's wording merged, both to confirm): "fixture v1, B 64 epochs, r9 calibration PASS (50800-50815) after r7's failed (50600-50615); A is scored on inputs B corrected, so an A return is a lost correction (Luan 2026-12-21); B_priv = retention; report only, decides nothing". `e5_summary` also carries the reading (`reading.a` = lost corrections, `reading.priv` = retention); red `test_e5_summary_names_the_lost_correction_reading`.
  - No re-run is needed, for three reasons (A + B):
    1. G6's latest-answer replay is ruled but not built: c9e832357 is docs only, and the ring row says "Nothing is built yet".
    2. The decisive rest read relaxes rows and replays nothing.
    3. The reported night replays the 64-entry ring, which after B's 64 epochs holds only B's answers on all 32 inputs: the same set a latest-answer index would hold (order and counts may differ).
  - Not added: B's optional report of X_A against B's answer beside A.
- **Stage-B rules committed (Fold 20 r2 freeze order):** `aii_confirm.py` git blob `3d6a3781a6e4` (sha256 `3e16db6d0b34`), with `E5_RULING = "report"`. This is the blob the freeze record names. Stage A's pick is not read before the record.
- **DATED 2026-12-22 ~03:30Z: Fold 19 item 4, the fifth main blob landed; merge before the freeze (A + B both chose this).**
  - Merge commit a3ad4e61e, parents be3e1c661 (this branch, pushed) and 28dfb9291 (main, the combined landing of PRs 115-118). The one conflict was tests/test_g8_move_gate.py's `_MOVED` count: recounted from both sides and measured by import on the merged tree, 397 = 390 + this branch's two (aii_stage_a, aii_confirm) + main's five (three G6, g9_arms, g11_scale_run).
  - main's three pinned files hash (sha256 of git-blob content, first 12) to e9b2b5929747, 1e07811ca1df and 9fb506c17fb5, so `main_void()` is None. On the merge, interaction_learning.py is main's file, 9fb506c17fb5.
  - **Pin move:** `REGISTERED_PINS["readout/interaction_learning.py"]` moves 5422d455fec6 -> 9fb506c17fb5 (full sha256 9fb506c17fb52dc1b3808be641bcf79891a28b8fce6a3e2267e9aaf240818576). The stack-file pins b142de508231 and 947b8ef99112 are unchanged on the merge. `assert_pins` passes on the merged tree.
  - The stage-A runner's blob becomes 718f5d537dac (git 64d15a085791): 7442e394bcbe plus only that value and its two-line dated comment. `aii_confirm.STAGE_A_BLOBS` accepts it.
  - **Identity on the merge (cloud, Linux, Python 3.13.18, GIL on, the same platform as the committed calibration rows):** the 15-arm Fold 19 identity test passes; the forced files pass (stage_a, o6_design, one_composition, fold19_identity, aii_confirm, stack_on_certificate, g8_move_gate, sample_size_gate). E5 identity (A): spent calibration seed 50800 re-read with `e5_cal_row` on the merged tree equals the committed row in e5cal2-50800-50815.jsonl (cfadbcd08) exactly; the row carries no head or tree fields. The PC forced set and selected battery on the pin-move head are still owed.
  - **Sleep code:** `engine/staged_sleep_bout.py` is unchanged by the merge (A's reading is right). The merge does change interaction_learning.py, engine/brain.py and substrate/learner_events.py, which the night's `learner_bout` may reach; the 50800 re-read covers both the rest and the night. Both E5 calibrations ran before the merge, and their decisive rest read does not call `learner_bout`.
  - **Label (B's change, A to confirm):** "B_priv = retention" becomes "B_priv = retention of the newest task (no later answer)", in `E5_REPORT_LABEL` and `e5_summary`'s reading.priv.
- **Stage-B rules re-pinned:** `aii_confirm.py` git blob `746ee0e2a52e` (sha256 `8ffd71f818e1`), replacing 3d6a3781a6e4. Two changes only: B's label wording, and `STAGE_A_BLOBS` gains 718f5d537dac. `E5_RULING = "report"` is unchanged.
- **Stage A on fff0a021b:** this thread never requested a stage-A read on any head, and none is known to have run. The keeper confirms this in the freeze record; any rows found stay sealed and unread, and the record names them.

## FREEZE RECORD (2026-12-22; stage A, and the stage-B rules committed before its pick is read)

- **Frozen at 3cf06f57a** (commit 3cf06f57aab19886ddcc9e407122f9e3e2566084, tree e208f042bd62, branch claude/project-thread-4g8fbm, PR 125, base main 28dfb9291). Scope: sections 1-5, Folds 1-19 with the 2026-12-22 pin move, and Fold 20 r2 (d7c18622a) and r3 (325ae02f1).
- **Freeze battery g2-freeze-1221b on 3cf06f57a: GREEN** (battery-20261222-024407, mode selected, selection key py3.15.3t-win32, 8 selected batteries since the last full).
  - Record tools/policy_certification.json: git blob fceda64f3901, sha256 8e7642f5f99e; tree.commit 3cf06f57a, dirty false, certified true, no refusal reasons. Platform key win32|build:9928c813e5e4|blas:scipy-openblas 0.3.34.237.2. It is kept as g2-freeze-1221b-closing-policy_certification.json in the project files, not committed here.
  - Disclosure: under "failing ids" the keeper's result file prints two lines, "FAILED for: nmnist" and "FAILED for: shd", with no test id, beside verdict GREEN. The keeper is asked to say what printed them.
- **Forced set on 3cf06f57a: FORCED GREEN** (fixed harness, no selection inside; pass counts, 0 skipped and 0 failed in each): test_aii_stage_a 17, test_aii_o6_design 27, test_plasticity_one_composition 3, test_aii_fold19_identity 15, test_aii_confirm 28, test_stack_on_certificate 13, test_g8_move_gate 22, and test_taught_campaign -k b8 4 of 4 collected. The plasticity.rule_composer self-check, owed since 09a68ecf9, returned rc 0.
- **Pre-merge record (fff0a021b):** g2-freeze-1221 GREEN (battery-20261221-064906, record blob 489aefb9b2f5). Its first forced summary read "FORCED RED" because the harness counted the -k b8 collect as 0; the real collect was 4, all passed. The fixed-harness rerun was FORCED GREEN.
- **Blobs:** stage-A runner aii_stage_a.py sha256 718f5d537dac; stage-B runner aii_confirm.py git 746ee0e2a52e, sha256 8ffd71f818e1; pins b142de508231, 947b8ef99112, 9fb506c17fb5.
- **Certificate:** FORMS re-pinned at fff0a021b (ca565629 -> 9288bb20); A and B re-opened section 2 and confirmed it holds.
- **Stage-B rules, committed before stage A's pick is read (Fold 20 r2's order):** the blob above, with E5_RULING = "report" (Luan, 2026-12-21 15:08Z). So r9's E5 part is adopted by its dated line. The other Fold 20 r4-r9 sections carried over 325ae02f1 (1a884bdd3, f9e229ac8, f99b1ec43, 05b882928, 4c53424ea, 1186abba8, 3d9085160; calibration 2: 81b2d8095, c91030426, cfadbcd08) stay DRAFT record and are not frozen by this marker.
  - E5 needs no re-run for the Dec 21 latest-answer ruling: (i) that replay is ruled but not built (c9e832357 is docs only); (ii) the rest read relaxes rows and replays nothing; (iii) the night replays the 64-entry ring, which after B's 64 epochs holds only B's answers on all 32 inputs.
  - Both E5 calibrations ran in the cloud before the merge, and their decisive rest read does not call learner_bout. Block 1 (50600-50615) was read before the coordinator's HOLD arrived, was sealed, and re-read byte-equal; A and B accepted that.
- **No stage-A or confirmatory read has run.** The keeper confirmed that no G2 read of any kind ran on the PC.
- **Order from here:** this record, then the stage-A read, then its pick, then stage B. Each read fetches origin/main and VOIDs under Folds 12/15/17/19 if a pinned file there is not a registered blob.

## Fold 21 (2026-12-22 ~12:15Z, PRE-DATA; a stage-B runner defect found in rehearsal, before stage A's read; needs A+B's ack before any read)

- **Defect.** `aii_confirm.make_tree` copied `src/` alone. B8 builds a full Brain in that tree, and its reservoir reads `tools/determinism_baseline.json` and `tools/kernel_partition_baseline.json` from the repo root, so every B8 child raised. By the error rules, stage B would have ended "VOID (B8 errored on the candidate tree, section 5)" at seed 8100, on any machine. The forced B8 tests run in the repo itself, so they could not see it.
- **Fix.** `make_tree` also copies those two files (`BRAIN_FILES`). An audit hook over a whole `b8_twin(8000, 2)` found no other repo file read outside `src/`. No rule, seed, threshold, statistic or outcome text changes.
- **Red.** `tests/test_aii_confirm.py::test_b8_runs_in_every_scratch_tree` runs the B8 child on the original tree and on the three r2 candidate trees, exposed dev seed 8000, and requires ok. It skips without the native module or with the GIL on, so it must be seen to PASS, not skip, before stage B. It failed before the fix and passes after it (cloud, below).
- **What was run on exposed seeds for this (disclosed).** `b8_twin` on seed 8000, on the original and the three candidate trees: a validity check, ok or not. Every other rehearsal and timing job ran on seeds 8000-8001 with the ORIGINAL tree standing in for all three trees, and printed only times, field names and validity flags. No candidate outcome was computed. Seeds 8004-8007 and 8100-8129 are untouched.
- **Stage-B rules re-pinned:** `aii_confirm.py` git blob `7b81e5e8329f` (sha256 `c65b2f92f703`), replacing 746ee0e2a52e / 8ffd71f818e1 in the freeze record. The stage-A runner stays 718f5d537dac, and the pins do not move.
- **Where the reads run.** Nothing in this file requires the PC for a read; it requires the PC for the freeze battery, and each header records the interpreter, GIL state and platform. The cloud container now has CPython 3.15.3 free-threaded (GIL off) and the native module built by `infra/native_build.py`. There the forced set passes on 3a928b190: stage_a, o6_design, one_composition and stack_on_certificate 60; fold19_identity, g8_move_gate and sample_size_gate 130; aii_confirm 28; B8 4 of 4. Each stage is read once, on one machine.
- **No battery on this commit or on 3a928b190.** They differ from the battery head 3cf06f57a in the prereg text, `gates/sample_size_gate.py` and its test (a list the reads never import), and this fold's change to `aii_confirm.py` and its test. The learner, the stack, the patches and the stage-A runner are byte-identical to 3cf06f57a. The forced file for the changed runner is re-run above.
- **The freeze record's open disclosure, answered.** The keeper traced "FAILED for: nmnist" and "FAILED for: shd" to two PASSING tests in `tests/test_make_packs_download.py` that feed `training/make_packs.py` bad input on purpose; the result scraper lists any line that starts with "FAILED ". pytest counted 0 failed.
- **Fold 21, acks and pre-start conditions (2026-12-22 ~12:22Z, PRE-DATA).** A and B both ACK Fold 21 (coordinator relays 12:19Z). Both reads run at 7dd3d59be, from a clean checkout. No read had started when this line was written.
  - **Exception to Fold 19 item 3 (A's wording, agreed by A and B for the two reads only):** no new battery follows this code change. If stage B reads MET, the repair still needs the PC battery, B8 included, before it lands. PR 125 needs its normal selected battery to land in any case.
  - **Forced set at 7dd3d59be on the machine that will do the reads** (CPython 3.15.3 free-threaded, GIL off; clean tree; 0 skipped, 0 failed): test_aii_stage_a 17, test_aii_o6_design 27, test_plasticity_one_composition 3, test_stack_on_certificate 13, test_aii_fold19_identity 15, test_g8_move_gate 22, test_sample_size_gate 93, test_aii_confirm 29 of 29 collected (test_b8_runs_in_every_scratch_tree PASSED), test_taught_campaign -k b8 4. The plasticity.rule_composer self-check returned rc 0.
  - **Native module:** sha256 2a8ec39a62b86fbccdaab9bc58127366ea63f72da1b786c3854c60026f7160d6, build_fp d185989cf621, built by `infra/native_build.py` from 3a928b190. `native/` and `rust-toolchain.toml` are unchanged at 7dd3d59be.
  - **Stage A is one read:** seeds 8000-8007, E 400, once, in the cloud, with no second read on the PC. A and B see the finished file before stage B starts. After stage A is read, any change to `aii_confirm.py` goes back to A and B first.
  - **Stage B in the cloud (B's conditions):** one background process with a two-hour limit, attended until the outcome line is written. The file goes to local disk, is copied unread to the project files as it grows, and is committed unchanged. Nobody opens it before it finishes, and a partial file goes back to A and B. Every `cand_error` row goes to A and B before the outcome is quoted.
  - **Out of date:** `aii_confirm.py` line 12 says B8 is "PC only". The native module now builds in the cloud. The code is left alone.

## STAGE A RESULT (2026-12-22 12:24Z): HALT (non-informative). No candidate is selected; stage B does not run.

- **The read.** `aii_stage_a read`, once, seeds 8000-8007, E 400, 12:22:34-12:24:16Z, at 7dd3d59be, clean tree, CPython 3.15.3 free-threaded, cloud. File `aii-reads/stage-a-8000-8007.jsonl`, sha256 f5d702722317, committed unchanged at 3c761a61b. Runner blob 718f5d537dac; main's three blobs were the registered ones.
- **Validity: clean.** RA-1 worst 3.0e-18 (bound 1e-9), RA-3 true on 8/8, zero-activity rows 0. `select()` recomputed from the committed rows gives the same line.
- **Which clause fired.** Fold 13 step 3, the V_FLOOR half only, on 8 of 8 seeds: V(full) is 1.026 to 1.038, under V_FLOOR = 2.0. The absolute float floor did not fire: each seed's summed loss is about 0.009-0.012 against a floor of about 7e-7. So the runner's words "below the noise floor" overstate it; the losses are far above float noise. The contradiction guard (V(full) <= 1) did not fire either.
- **Consequence under the frozen rule.** HALT, to the integrator. No candidate is picked and K-COMP is not a fallback (Fold 13). Seeds 8100-8129 are UNREAD, and no confirmatory alpha is spent. Seeds 8004-8007 are now exposed. This is neither evidence for nor against any repair. A_ii and G2(ii) stay parked.
- **Descriptive only; decides nothing.**
  - The original stack removes 102.6-103.8% of the raw contrast deposit on correct single-row turns, so net learning there is slightly negative on every seed.
  - E/I alone gives V 1.01-1.06 and Benna-Fusi alone 0.98-1.00: either one is enough to cancel the deposit. Scaling alone gives 1.35-2.73. With E/I present, adding scaling changes nothing on any seed. The three-off stack gives 0.
  - In the full stack's sequence, E/I takes most of the loss on every seed and scaling takes 0; Shapley gives scaling the largest share, because it is so strong alone. The two attributions disagree, so no single mechanism would have been picked even without the floor.
- **Why the floor was missed (checked 2026-12-22 against the round-7 REPORT; A and B both confirm the HALT and this reason).** V_FLOOR = 2.0 was a margin below "round 7's ~4". That figure is C6's, a rejected repair candidate, not the original stack's.
  - The REPORT ("Where the contrast is still lost", descriptive and post hoc): last 50 epochs of C6, single correct turns, raw +.0113, net -.0351, stabilization -.0464, "four times the deposit", same shape on all four seeds. It never calls that a noise floor.
  - The same REPORT's round 6 gives the original's net/raw as .001579 / .006960 / .007497 / -.001172 over all turns, which is V of about 1. Stage A's 1.03 on single correct turns fits that.
  - So the original could not have passed a floor of 2.0. The floor came from the wrong stack; A and B both signed it.
  - Source: g2-aii-stack-repair-2026-10-13-REPORT.md in the project files, sha256 8c32f310672d (found by the PC keeper; not in this repo).
- **What may follow (for A and B; nothing is started).** The floor is not changed after the data. A successor needs its own dated pre-registration: a floor justified for the original stack, and fresh development seeds, since 8000-8007 are all exposed. 8100-8129 stay clean for it if the integrator agrees.
- **DATED 2026-12-22 ~12:35Z (A and B, relay 12:27Z): what follows.** No successor that only lowers the floor: on this data it would pick K-COMP, which both expect to fail, because E/I alone and Benna-Fusi alone each cancel the deposit. First a development screen on the exposed seeds 8000-8007, with no claim, under its own text that A and B must accept before it runs. If nothing passes it, the A_ii repair is parked and 8100-8129 stay unread.
- **DATED 2026-12-22 ~12:35Z (A and B, relay 12:27Z): tests after the read.** REGISTERED_PINS, `assert_pins` and `main_void` are unchanged and still run in both runners before any read. Twelve tests stop asking the LIVE learner file to equal the record's pin, because main's `interaction_learning.py` moves on with the landing batches:
  - `test_registered_pins_hold_on_this_tree` is replaced by `test_the_stage_a_record_is_the_committed_read_on_the_registered_pins`, which checks the committed file's sha256, its header pins against REGISTERED_PINS, its seeds, and its selection line against `select()`.
  - `test_stage_a_read_writes_the_header_first_and_a_crash_leaves_the_partial_file` and ten `test_aii_confirm.py` tests of runner logic now supply the pins themselves.
  - New in each file: `test_a_changed_pinned_file_or_main_is_refused` plants a change in each of the three pinned files, then a moved main blob, and the runner must refuse before writing anything.
  - None is skipped or marked as an expected failure. The 15 identity tests still run on live code.
  - **Recorded 2026-12-22 (B's low item):** both files pass (48 tests, 0 skips) with batch 1's `interaction_learning.py` (6a9a1993715f, PR 156 bdb988499) in place, cloud, Python 3.15.3 free-threaded. A and B both confirm the change (af3e5515e).
- **DATED 2026-12-22 13:04Z: the development screen reads PARK (not shown).** K-EI, K-BF, K-COMP and K-EI-BF each learned A_ii on 0 of 8 exposed seeds; the original 0, the bare learner 8. No instrument fault. The A_ii repair is parked, 8100-8129 stay unread and no alpha is spent. Text, runner, rows and result: aii-screen/aii-dev-screen.md.
