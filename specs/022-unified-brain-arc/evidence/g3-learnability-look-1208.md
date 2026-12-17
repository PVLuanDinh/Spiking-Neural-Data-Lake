# G3 learnability: why grown neurons do not help the reader learn (report-only look, 2026-12-08)

**Status:** a report-only look at the EXPOSED counted run 50190-50197 (unit-source re-cut, rows already
published). No brain was built, nothing was run, and no seed was claimed. Its purpose is to say what the next row
should measure. Luan asked for this row on 2026-12-08. Reviewer B proposed it in the survival-draw closing record
(g3-survival-draw-DESIGN-1208.md sec 11).

**Source:** the per-checkpoint teach rows `[right, min_lead, max |w|]` and the certificates in
`unit-source-recut-counted/<seed>-<arm>.json`, read every 25 epochs over 400 epochs.

## What the rows show

1. **GROWTH: the reader stops at 7 of 8 right after the lifting admit, on every seed.** The certificate reads
   SEPARABLE at margin 0.29-0.39 (T = 0.211), so an in-band solution exists. The night installs it and solves the
   problem, while the reader's own rule never reaches it: GROWTH learned 0/8.
2. **Two stall shapes in GROWTH, both visible in the rows:**
   - **Frozen (3 of 8: 50191, 50193, 50196).** From the first checkpoint after the admit to epoch 400, `min_lead`
     is constant to 2 decimals (-0.70, -0.73, -0.69) and `max |w|` is constant (2.48, 1.88, 1.88), below the 4.0
     clamp. One item stays wrong and the rule makes no visible weight change for 350 epochs.
   - **Creeping or capped (5 of 8).** `max |w|` rises to the 4.0 clamp (50190, 50194) or creeps toward it (50192,
     50195, 50197) while `min_lead` stays between -0.1 and -0.6.
3. **SHAM: the reader learns only when the admitted unit gives a wide margin, and fast.** Lifting admits landed at
   margins 1.65-2.99, about 6-10 times GROWTH's. Four seeds learned within 25-75 epochs of the lift (50192, 50193,
   50195, 50196). Each solved before `max |w|` reached 4.0, and one (50196) at 1.75. The three that did not learn
   hit the 4.0 clamp and stalled:
   - 50190 was then installed;
   - 50194 and 50197 lost their licence (UNRESOLVED) while capped.
4. **BARE never learns.** It wanders between 4 and 7 right with max |w| at 4.0. The fixture without growth is not
   learnable by the rule, as the certificate (CAPACITY) says.

## Reading (a hypothesis, not a claim)

The reader's rule finds a solution when the grown unit makes the problem separable by a wide margin. It does not
find one at the band edge where GROWTH's one-item witness units put it. Three named causes, each testable on
exposed seeds before any counted run:

- **(C1) The error gate is silent on the stuck item.** dw is exactly zero on the stuck item's steps. Eligibility
  cannot be zero: B notes that the rank-code ||phi|| is constant at 1.876, so only the error gate could be silent.
- **(C2) The clamp binds first.** This covers only the 5 creeping or capped seeds (A). It cannot explain the 3
  frozen seeds, whose max |w| stays below 4.0.
- **(C3) Margin scale.** GROWTH's witness target (+1 on one text, -1 on the rest) produces units that lift at the
  band edge. The report-only check is below.
- **(C4) An exact cycle between items (A and B).** The stuck item's step is undone by a rival item's step each
  epoch, so the 25-epoch rows cannot tell it from zero updates. The PA-I gate already showed items 5 and 6 trading.
  B thinks C4 fits the frozen seeds better than C1.
- **(C5) Feature mismatch (A).** The reader may learn on a different input than the certificate reads. Log the
  stuck item's reader input beside its certificate key, and check that the cold-teach key equals the held key.
- **(C6) Newborn units are frozen at birth (Luan, 16:05Z: "Especially when neurogenesis exists").** In the brain,
  adult-born neurons help learning during a plastic, hyperexcitable window of weeks (Schmidt-Hieber 2004; Ge 2007).
  Here `GrownUnit.w_in` is fixed at admission. Logged in the same replay with the output label "unit silent on the stuck item".
  B: that label is NOT a cause until a separate plasticity test. A's condition on any C6 fix: a plastic newborn window is its own pre-registered row. That row
  re-reads the certificate and re-checks held silence every time a young unit's w_in moves, and it closes the
  window before the unit counts toward a solve (never-forget). B adds an exact held_out guard on every solved
  actor during the window, plus dated amendments to the freeze set, PORT-ADMIT-SHARED held silence, the reach
  filter skip proof and staged retention. None of this goes inside the reader-rule fix.

## C3 check (report-only, no run; B's (R/gamma)^2)

R = 1.876 (B). gamma is the lifting re-certificate margin.

| arm | gamma | (R/gamma)^2 | outcome |
|---|---|---|---|
| GROWTH, 8 seeds | 0.289-0.377 | 24.8-42.0 | 0/8 learned |
| SHAM, 7 lifted seeds | 1.647-2.995 | 0.4-1.3 | 4/7 learned |

The predicted step ratio is about 20-100 times, as B expected. But the bound for every GROWTH seed (at most 42
mistakes) sits far under the 400 epochs x 8 items = 3,200 cap, so **margin scale alone does not explain the
stall.** A perceptron-like rule at these margins should have converged within the run.

Caveat: the bound assumes an unclamped perceptron-type update on the certificate's own key. The clamp (C2), a
different input (C5) or a non-perceptron step can each void it. C3 is therefore demoted to a contributing factor;
the replay decides between C1, C4 and C5, and C2 covers the creeping seeds.

## Replay plan (r3, CONFIRMED by A and B 2026-12-08 16:07Z, all changes folded)

1. **Reproduction first.** Replay seed 50193 GROWTH and its BARE twin from the pinned tree. At the first post-admit checkpoint,
   `right`, `min_lead` and `max |w|` must equal the stored row byte for byte, else the replay is VOID (INSTRUMENT FAULT) and stops.
2. **Logging.** Per teach STEP (not per epoch), for at least 2 epochs past that checkpoint, per item:
   - the reader's input beside the certificate key (C5);
   - eligibility and error per output;
   - dw before and after the clamp;
   - a full weight-vector digest;
   - whether the item's text drives the admitted unit (C6).

   A state-digest red shows that the logging overlay changes nothing.
3. **Classification of each frozen seed:**
   - **C1** when dw is zero on the stuck item's steps;
   - **C4** when dw is nonzero but sums to zero over each epoch, with the partner item and the period named;
   - **C2** when the band clip is what stops the step.
4. **Controls.** The main control is SHAM on the same seed 50193. BARE 50193 is the second control.
5. **Reds.**
   - A planted item whose correct output is forced silent must show zero update.
   - A planted item with nonzero error must show nonzero dw before the clamp (A).
   - A planted two-item conflict must read as C4, with its period (B).
6. **Scope.** Exposed seeds only, report-only, no code change. Any fix becomes its own pre-registered reader-rule
   row, because the rule is e-prop-governed. If C4 holds, the candidate fix is the multi-constraint step B listed as "not tried" on Dec 7.

## Replay result, seed 50193 (2026-12-08, report-only)

Scripts: `g3-learnability-replay-1208.py` (overlay plus replay) and `g3-learnability-classify-1208.py` (promoted 2026-12-10 to `snn_data_lake.instruments.g3_learnability_classify`; the copy used here pinned at f517a617fbc7) (classifier
plus reds). All three arms were replayed from the stored rows through teach:52.

**Reproduction.** All three runs came back REPRODUCED: every step's applied outcome (teach right / min_lead /
max |w|, the admit outcome) equals the stored row exactly. This was on a different platform: Windows, numpy
2.5.1, against the rows' Linux numpy 2.5.5. The platform label was overridden so the resume refusal would not
fire; the override is disclosed in the script.

The recorded state digest is NOT comparable across platforms: bind already differs on Windows. That makes the
state-digest overlay red OWED, not done. It needs two local runs, one with and one without the overlay, compared
step by step.

**Reds.**
- Planted silent output reads C1.
- A planted nonzero-error item moves the weights.
- A planted two-item conflict reads a weight period of 1.
- All three are green on a real learner.

**Finding 1: the GROWTH reader is starved, not cycling.** After epoch 32, P's reader receives ZERO learning steps
through epoch 52. The rows show `min_lead` -0.732 and max |w| 1.88 held constant. SHAM and BARE on the same seed
keep receiving 1 to 6 steps per epoch.
- **Not C4:** nothing moves, so nothing cancels.
- **Not C2:** max |w| is 1.88, well under the 4.0 band.

**Finding 2: the reason is the teach-time gate, which reads a different input than the held read (C5).**
- **What the gate does:** in `label_margin_v1` (`PosedActor._reader_label_1a`), a right teach-time answer whose
  lead clears m_r deposits nothing.
- **What the GROWTH reader shows:** from epoch 27 to epoch 52 it answers all 8 teach episodes right, and with
  margin from epoch 33. The held read meanwhile stays 7/8.
- **The input mismatch:** mapping each teach input (encoded) onto the certificate's 8 keys shows that 6 keys are
  taught exactly, every epoch. Keys 0 and 7 are NEVER taught as read; 2 teach inputs per epoch are not any
  certificate key.
- **Which item is stuck:** for the 6 taught keys, a right-with-margin teach answer implies a right read, because
  the weights are frozen. So the stuck item is one of the two untaught keys. This is inferred; the per-item read
  was not logged.
- **So:** the error gate is silent (C1-shaped) because the reader is taught on a different input than the one it
  fails on.

**SHAM on the same seed** has the same kind of mismatch: keys 1 and 3 are not taught as read, and 80 teach inputs
are not keys. It still learned 8/8 by epoch 39. Its wide-margin unit (1.65 against GROWTH's 0.29) let the
solution on the taught inputs carry over to the untaught read keys. This links C3 and C5: a narrow margin does
not transfer across the teach and read gap.

**C6 (unit silent on the stuck item)** was not logged in this pass and is OWED.

**Scope.** One seed (50193). The other two frozen seeds (50191, 50196) and the five creeping seeds are not yet
replayed.

**What this points to (not a claim, not a fix):** the teach path and the held read do not present the same input
for 2 of the 8 episodes. A fix would make the reader learn on what it is read on, so a wrong held read reaches the
rule. That is its own pre-registered reader-rule row, and possibly a teach-key row (A's "cold-teach key == held
key" check fails here for 2 of 8 items). The neurogenesis question (C6) stays open.

## Replay round 2, seed 50193 (all 3 arms through teach:40, held read and real-learner encoder logged)

All three arms came back REPRODUCED, on applied outcomes as in round 1. This round observes the stuck item
directly; nothing here is inferred.

- **Stuck item, observed.** In the held read at teach:40, item k = 7 (probe `oak owl`, wants GOAL) answers GREET
  with lead -0.73; the other 7 are right. The read key for `oak owl` is unchanged by the admit (the cert:25 and
  cert:50 keys are equal), because the GROWTH unit fires only on `oak fox` (draw:1 `fires_on`). So for C6: the
  unit is silent on the stuck item. This is a label, not a cause (B).
- **Teach input versus read input, per item (P's own learner encoder).**
  - The 6 items whose read key the unit leaves alone, or whose read the unit changes the same way it changes the
    teach input, are taught exactly as read: k = 1-6, with teach equal to the cert:50 key.
  - The two `oak owl` items (k = 0 and 7) are taught on an input that differs from their read key in 211-223 of
    256 rank-code dims. It also differs from their pre-admit key. Both differ in every epoch.
- **Control.** BARE (no unit) teaches all 8 items exactly on their keys, with no gap. The gap appears only after
  the admit.
- **Mechanism, as observed.** Because the teach input for `oak owl` is not the read input, the teach-time answer
  is right with margin while the held read is wrong. The `label_margin_v1` gate then deposits nothing, and the
  reader is starved from epoch 33.
- **Teach key.** `teach_key` is None on every call (not the cold-teach form).

**Deviations from plan r3, disclosed:**
1. Reproduction was checked by applied outcomes under a platform-label override, not by state digest. The digests
   are not comparable across platforms.
2. The overlay-inert red (two local runs, with and without the overlay, digest per step) is not done.
3. `classify()` cannot see starvation (zero steps means no stuck rows), so it was not used for the verdict. The
   verdict is read from the counts above.
4. Red 3 asserts a weight period, not a C4 reading.
5. One seed only. 50191 and 50196 (frozen) and the five creeping seeds are not replayed.

**Lead, one seed (not a cause until A and B read it):** the admitted unit opens a gap between what the reader is
taught on and what it is read on, for the items whose context or probe the unit touches. The reader's error gate
never sees the wrong held read. This is a teach-versus-read input inconsistency created by growth, so the open
question is how the teach-time features are built differently from the held key (`_reader_label_1a`'s `features`
versus `posed_keys`).

## Literature Luan sent: Huang et al. 2023, NDSNN (arXiv 2304.12214), read 2026-12-08

**What it does.** "Neurogenesis dynamics" here is drop-and-grow of CONNECTIONS in a sparse SNN, not of neurons.
Every ΔT iterations it:
- drops the weights closest to zero, with a cosine-annealed death ratio;
- grows new connections where the loss GRADIENT magnitude is largest (RigL-style);
- drops more than it grows, so the network gets sparser over training (cubic sparsity schedule).

New connections are trained by the same rule as every other active weight from the moment they appear. Training
is BPTT with surrogate gradients.

**Results.** Higher accuracy than LTH, SET and RigL at 90-99% sparsity on CIFAR-10, CIFAR-100 and Tiny-ImageNet
(for example +20.5 points over LTH on Tiny-ImageNet at 99% sparsity with ResNet-19), at 31-41% of LTH's training
cost.

**What maps onto this row:**
1. **Growth placed by the learning signal.** It grows where the error signal is largest. Our reader's error signal
   is silent on the stuck item (the teach-versus-read gap above), so any error-directed growth would see nothing
   there. The gap has to be closed first.
2. **New units plastic from birth.** Grown connections learn under the same rule from the moment they exist. This
   is the C6 contrast: our `GrownUnit.w_in` is frozen at admission.
3. **Drop smallest, net shrink under a budget.** This matches P4d's "grow while unsolved, pause at a budget, sleep
   prunes".

**What does not map.** Its training rule is backprop (BPTT). Under the e-prop invariant and P7 ("adopt the
library, not its training rule"), only the placement idea could be ported. Its gradient score would be replaced by
a local score: eligibility times the reader's own error on that input. It is evidence about sparse-connection
training on image benchmarks; it says nothing about whether a grown unit becomes learnable by a local rule.

**Disposition.** It is a candidate for a later, separately pre-registered row: local-signal-placed connection
growth with plastic-from-birth newborns and sleep pruning. That row comes after the teach-versus-read gap is
resolved, because without an error signal on the failing item there is nothing to place growth by.

## Round 3: cold-key replay, seed 50193 (report-only, 2026-12-08)

Harness: `g3-learnability-replay-1208.py` MODE `cold` (stored rows through `bind`, then live; the one change is
`teach_key: cold_v1` on P's bind). Logs in the session scratchpad; summariser and step-attribution scripts beside them.

| arm (cold) | first 8/8 | held? | end state (epoch 400 or stop) | gate saw a wrong answer |
|---|---|---|---|---|
| GROWTH | 40 (min lead +0.006) | no | 7/8, item 0 lead -0.17, max abs w 3.38 | every epoch to 400 |
| SHAM | 30 | yes, solved (RAN_TO_END at 75, lead +0.21) | 8/8 | to 46 |
| BARE | 234 (min lead +0.005) | no | cycles 4-8 right; at the band (4.0) from 125 | every epoch to 400 |

Warm GROWTH (same harness, live): no wrong answer at the gate after epoch 28, as in rounds 1-2.

**Read (A and B confirmed):** the warm key explains the starvation, not GROWTH's failure. One seed: a lead until
50191 and 50196 agree.

**Checks asked by A and B:**
- *Per-step item attribution, cold GROWTH, epochs 40-400 (A 2, B 1).* 598 steps: item 0 ('oak owl' -> GREET) 278,
  item 7 ('oak owl' -> GOAL, same probe text, other label) 288, all other items 32. In the learner's own feature
  space (PSP(t_post - t), tau 8, t_post 256; checked: it gives R = 1.8764 on every key), item 0's own steps raise
  its lead by +114.9 and item 7's lower it by -119.1; the others together add +3.8. Net -0.0011 per epoch on item 0.
  (Corrected 2026-12-08: the first version of this line multiplied the deposits by raw rank values, not features;
  the 97% cancellation held either way.) The steps interleave 0 and 7 with no fixed period
  (none of length 12 or less at 90%). This is **C4, a two-item cancellation at fixed step size, below the band**
  (max abs w 3.38 < 4.0, so not the C2 clamp). Cold BARE from epoch 125 trades all eight items at the band.
- *(R/gamma)^2 beside it.* Cold GROWTH's re-certificate is SEPARABLE_IN_CONE, margin 0.289 (T = 0.211), held at
  every later checkpoint (0.2893 at 50, 225, 250): (1.876 / 0.289)^2 = 42.1. A separating solution inside the cone
  exists at all times; the reader's step does not reach it in 360 epochs. C3 does not explain this; C4 does.
- *BARE 8/8 at 234 and GROWTH 8/8 at 40 against the certificates (A 3).* BARE's certificate stays CAPACITY_IN_BAND
  with margin 0.100 < T at every checkpoint, so a lead of +0.005 is consistent: below T, below the certified
  maximum. No INSTRUMENT check is raised. Neither 8/8 counts as a solve: the driver reads only at checkpoints (every
  25 epochs) and requires floors (lead >= T). Epochs 40 and 234 are not checkpoints, and both leads are under T.
- *A's leakage guess:* tested, not supported. The episode before each cold-gate 'oak owl' teach is spread (elm fox
  210, elm owl 199, oak fox 187, oak owl 105). The warm-gap mechanism stays unnamed; the cold key removes it.
- *Identity replay:* live Windows reproduces the counted run's applied outcomes on 60 of 60 warm epochs.
- *Overlay-inert red:* the local digest was unstable run to run (finding below). With case-insensitive masking
  (7a16a390d), three 2-epoch runs (overlay on, overlay off twice) give identical digests. The 60-epoch pair is
  rerunning.

**Digest masking finding (A 4, B 2).** `tests/unit_source_recut.py::state_digest` masks `" at 0x[0-9a-f]+"`, lowercase
only. Windows reprs carry uppercase hex, so on Windows the digest changes run to run (it was also the round-1 bind
mismatch). The one object repr in the digest is `KernelLsmPool` inside P's snapshot (type only once masked; the
pool's state enters through `fingerprint()`). Checks that used the digest in the counted run: the Stepper's resume
compare (never used: `resumed_at` is empty on all 24 records, none VOID) and the night early-stop (11 records stop
on "the state digest equals night k-1's"). All 24 records ran on `x86_64` Linux, where reprs are lowercase and fully
masked, so every digest compare there was on address-free content. None is void. Before any Windows resume, the
counted driver needs the case-insensitive mask plus a red (two reprs differing only in hex case give one digest).

**Next (B):** if 50191 and 50196 show the same two-item cancellation, the next row is the reader rule, with the
Dec 7 multi-constraint step as the first candidate. It also covers cold BARE cycling at the band.

### Round 3, A's objection (17:19Z): C4 is a symptom until the bound break is explained

A: 598 non-converging steps break the ~42-mistake bound with a stable separator, so C4 is not yet a cause.
- *(c) done: context-separating part of items 0 and 7.* Their certificate keys (identical to the cold teach codes,
  checked on item 0) have cos 0.9995 in feature space. The part that separates them, phi0 - phi7, has norm 0.0596;
  the shared part has norm 1.8761; R = 1.8764. **The context that decides items 0 and 7 is 3% of the input.**
  The reader's whole-vector step on one item therefore moves the other almost equally (A's mechanism). With two
  labels, lead0 + lead7 = (w_GREET - w_GOAL) . (phi0 - phi7) <= |w_GREET - w_GOAL| x 0.0596, so both leads at T = 0.211
  need |w_GREET - w_GOAL| >= 7.1 on that 3% direction alone, unless the grown unit's column carries it.
- *(a) and (b) owed:* write the cone separator into the reader (and unit column) and run the held read; if it
  represents, neuter each departure of label_margin_v1 from a plain perceptron (band clip, teach-cap gating, step
  scale, winner/runner-up updates) on this seed. Not run yet.

### Round 3, (a) and (c'): the separator, its norm, and where the pair's progress goes (report-only)

Script: `g3-learnability-separator-1208.py` (cold GROWTH 50193, live to the checkpoint; the cone separator kept
from `diagnose_posed`, planted clipped to the band as in `tests/unit_source_preclaim_checks.py` check 2, real held
read, rolled back). Run at cert:50 and cert:250; the two agree to 3 decimals.

- **(a) It represents.** Planted W* gives 8/8 on the real held read, min lead 0.289 (= the cone margin) on items
  0, 5 and 7, at both checkpoints. Reader and certificate are in the same space.
- **The bound was mis-scaled (B's correction holds).** ||W*||_F = 31.2, max |w*| = 4.0 (at the band edge),
  ||W_now|| = 16.2 (epoch 50) / 17.8 (epoch 250). Normalised: (R ||W*|| / gamma)^2 = 41,000 mistakes
  (Kesler multiclass form 82,000) against a cap of 3,200 teach events. **"C3 does not explain it" is withdrawn:
  at this scale the rule is not expected to converge inside the cap.**
- **Where W* puts the pair's margin.** 30 of 256 lines carry phi0 - phi7 (above 1% of its max). W*'s lead on
  item 0 is +0.350 from those lines and -0.061 from the shared lines; on item 7, +0.229 and +0.061.
  (w_GREET - w_GOAL) . dphi_hat is 9.71 for W*, against 0.29 at epoch 50 and 1.39 at epoch 250 for the live
  reader. The separator is reader weights only (branch K plants on the reader's neurons), so in this cone the
  reader's pair lines carry the margin, not a grown column. A's expectation (the column carries most) is not
  supported here. Not shown: whether any of those 30 lines is driven by the grown unit's afferent.
- **(c') B's split, per epoch, of the change of (w_GREET - w_GOAL) . dphi_hat** (lr 0.06 inferred from an
  unclipped deposit):

| epochs | item 0 steps | item 7 steps | other items | band clip | net |
|---|---|---|---|---|---|
| 1-39 | +0.0019 | +0.0031 | -0.0012 | 0.0000 | +0.0038 |
| 40-100 | +0.0026 | +0.0030 | -0.0005 | 0.0000 | +0.0052 |
| 101-200 | +0.0028 | +0.0028 | -0.0000 | 0.0000 | +0.0056 |
| 201-300 | +0.0028 | +0.0028 | -0.0000 | 0.0000 | +0.0055 |
| 301-400 | +0.0026 | +0.0026 | -0.0000 | 0.0000 | +0.0051 |

  Along the separating direction both items' steps ADD; nothing cancels there and the clip never acts. The
  cancellation seen on item 0's lead (Round 3) is in the shared component. At about +0.0055 per epoch, reaching
  W*'s 9.71 takes about 1,700 epochs, four times the cap. **Reading: slow learning on a near-duplicate pair
  (B), not a fault in the rule.** The band clip, the first departure B asked to neuter in (b), contributes exactly
  0 on this direction, so neutering it cannot change this result; (b) is held pending the reviewers' call.
- **Hypothesis for the next row, not tested:** the GROWTH draw's witness target is per TEXT; items 0 and 7 share
  the probe text 'oak owl' and differ only by context. A text-keyed unit cannot separate them, which may be why
  growth does not help on this pair while SHAM's unit (lift margin 2.3-3.0) does.

### Round 3, per-unit pair check (A and B, report-only, from the stored counted rows)

(b) not run: explained by the normalised bound (A, B). Recorded.

For every admitted unit in all 8 GROWTH and 8 SHAM counted runs: each draw row records the texts the unit fires
on (`fires_on`). Each fixture has 4 conflicting pairs (same probe text, opposite labels, different context).
A unit "separates" a pair when the set of its firing texts present in the two episodes differs.

| arm | pairs any admitted unit separates | learned in the teach phase (counted) |
|---|---|---|
| GROWTH, 8 seeds | 0 of 32 (every admitted unit fires on one text: 'oak fox' x7, 'elm owl', 'oak owl') | 0 of 8 |
| SHAM 50192, 50193, 50195, 50196 | 16 of 16 | 4 of 4 |
| SHAM 50190, 50194, 50197 | 12 of 12 | 0 of 3 |
| SHAM 50191 | 0 of 4 | 0 of 1 |

Across both arms: no run whose units separate no conflicting pair learned (0 of 9); 4 of 7 runs whose units
separate every pair learned. **B's prediction holds at this level: the GROWTH witness unit does not tell the pair
apart, and separating the pair looks necessary but not sufficient.** Disclosed: this is a text-level proxy
(binary "fires on a text"), not B's feature-level measure (the unit line's value on item 0 vs item 7 and its share
of |dphi|). That needs the live state and is the next cheap step if the reviewers want it before choosing.

### Round 3, feature-level pair measure (B, report-only; g3-learnability-pairfeature-1208.py)

Each counted run (8 GROWTH, 8 SHAM) is replayed exactly from its stored rows to just after its last draw step. For
each of its 4 conflicting pairs: |dphi| on the reader's cold keys with every unit's feed on, and with every feed
row zeroed (all units removed, the solved set's included). The fixture's 4 pair types have the same no-unit
separation on every seed: 1.0583, 1.0427 (the reservoir already separates them), 0.0211 and 0.0596 (hard).

| pair type (no units) | GROWTH, with units | SHAM, with units |
|---|---|---|
| 0.0211 | 0.81-0.82 on 8 of 8 (the solved set's units already separate it) | 0.53-0.90 |
| 0.0596 (the stuck pair on 50193) | **0.0596 on 7 of 8 (unchanged); 0.0865 on 50194** | **0.35-0.90 on 8 of 8** |
| 1.04 / 1.06 | unchanged | 0.0068-1.26 (SHAM units sometimes collapse an easy pair: 50191 (1,4) 0.0068) |

- **B's prediction holds at feature level:** the GROWTH unit leaves the hard pair's separation where it was
  (unit share 0 on 7 of 8); SHAM's units raise it 6x to 15x on every seed (unit share 0.83-0.93).
- **The text proxy was wrong once:** SHAM 50191 separates no pair at the text level but raises the hard pair to
  0.73 here. Units feed sub-threshold PSP into the pool (`segment_psp`) even when they do not cross, so the binary
  "fires on" proxy misses part of the effect. The feature-level number is the one to use.
- **Separation is not sufficient:** SHAM 50191 did not learn and has an easy pair collapsed to 0.0068; SHAM 50190,
  50194, 50197 did not learn with the hard pair at 0.82-0.88.
- **R5's premise (context reaches the key) holds empirically:** both members of a pair share the probe text, so any
  unit-made difference between their keys comes from context turns. SHAM's units move the hard pair from 0.0596 to
  0.35-0.90.
- **Proposed pre-data minimum separation (B):** 0.35 on the stuck pair's |dphi|, by the rule "the smallest hard-pair
  separation among SHAM runs that learned in the teach phase" (50193: 0.3508). Plus: no other pair may fall below
  its no-unit value (the 50191 collapse).

### Cold runs 50191 and 50196, and the overlay-inert pair (2026-12-08)

Cold key, cap 400, same pin as cold 50193. Solved = the teach phase ran to its end with the floors met.

| seed | GROWTH (TEXT) | SHAM | BARE |
|---|---|---|---|
| 50191 | no; touched 8/8 at 177, 7/8 at 400, 2 draws | no; 7/8 at 400, 4 draws | no; touched 8/8 at 175, 5/8 at 400 |
| 50193 | no (round 3) | yes, epoch 30 | no |
| 50196 | no; touched 8/8 at 38, 7/8 at 400 | yes, epoch 26 | no; touched 8/8 at 224, 5/8 at 400 |

TEXT reads 0/3 cold, so the TEXT anchor for the power simulation stays 0. SHAM learns 2/3 cold. No run voided
(applied != stored after bind is expected: every later step is live).

Overlay-inert pair, 50193 GROWTH to epoch 60: warm (overlay on) and warm-bare (overlay off) agree read for read
at every logged epoch (same right count, lead and max |w|), and both match the stored outcomes on all 60 epochs.
The overlay changes nothing.

### Context-witness dev gate, cold 50193 (2026-12-08): RED on both clauses

CONTEXT arm (addccb547), cold key, cap 400, same pin. Three draws, all admitted, no fallback, no door refusal:
uid 51 (item 5, partner 1, fires on 'jar'), uid 52 (item 0, partner 7, fires on 'jar'), uid 53 (item 6,
partner 4, fires on 'pen'). Pair measure at the last draw step (units' feed on vs zeroed):

| pair | probe | contexts | dphi | no-unit | share |
|---|---|---|---|---|---|
| 0,7 (stuck) | oak owl | jar box / pen box | 0.2122 | 0.0596 | 0.72 |
| 1,5 | oak fox | pen box / jar box | 0.1304 | 0.0211 | 0.84 |
| 2,3 | elm fox | pen box / jar box | 1.0591 | 1.0583 | 0.00 |
| 4,6 | elm owl | jar box / pen box | 0.7087 | 1.0427 | -0.47 |

- Clause 1 RED: the stuck pair rises 3.6x (0.0596 to 0.2122) but stays under the 0.35 floor. TEXT left it at
  0.0596 (control above), so the context key does move the mechanism the right way, not far enough.
- Clause 2 RED: pair 4,6 falls from 1.0427 to 0.7087. Units 51 and 52 both fire on 'jar', which sits in item 4's
  context, so they pull a pair they were not drawn for.
- Endpoint: not solved. Touched 8/8 at 190; 6/8 at 400, wrong on elm fox GREET and elm owl GREET. Cold TEXT
  ended 7/8. Lead outside the stuck pair got worse.
- Not run: the power simulation. It sizes a seed claim, and the mechanism gate it would size failed.

Status (reviewer A, 18:59Z; B pending): STOPPED AT DEV GATE (mechanism criterion red on both clauses, cold
50193). Not a P8 null and no 10x re-test owed: P8 binds a powered counted read, and this was one exposed dev seed
with no power simulation. No claim at scale. Named flaws: (a) the +1 target text is not exclusive to the witness
item ('jar' is also in item 4's context, so pair 4,6 narrows 1.04 to 0.71); (b) over-growth: units 51 and 52 both
fire on 'jar', 3 admits for 1 pair. The dormant CONTEXT code is retired under P3 unless the next row reuses its
marker, in which case it is kept and that is said. The thin gate sample stays disclosed (cold TEXT 0/3, SHAM 2/3).

### B's report-only look: what cold SHAM units fire on, pair separation and spill (2026-12-08)

Cold rows of the three cold SHAM runs, pair measure at the last draw step (feed on / all units' feed zeroed):

| seed (cold SHAM) | learned | admits | fires on | pairs: dphi (no-unit) | clause 1 | clause 2 |
|---|---|---|---|---|---|---|
| 50193 | yes | 1 | all 7 texts (3 context, 4 probes) | 0,7 0.351 (0.060); 1,5 0.529 (0.021); 2,3 1.255 (1.058); 4,6 1.255 (1.043) | at floor | pass |
| 50196 | yes | 1 | all context texts (jar, box, pen), no probe | 2,3 0.639 (0.060); 6,7 0.641 (0.021); 0,4 1.075 (1.043); 1,5 1.075 (1.058) | pass | pass |
| 50191 | no | 4 | 51, 52, 54 nothing; 53 the four probes | 0,5 0.726 (0.060); 2,3 0.815 (0.021); 1,4 0.007 (1.043); 6,7 0.209 (1.058) | pass | FAIL (2 pairs spill) |

- The learners' units fire BROADLY (all texts, or all context texts) and widen every pair, both hard pairs
  together; none spills. The non-learner grew 4 units, 3 of which fire on nothing, and two easy pairs collapse.
- So clauses 1 and 2, as a filter on what was drawn, sort 3 of 3 cold SHAM runs correctly (2 pass and learned,
  1 fails and did not). n = 3, measured after all draws, not per candidate: which 50191 unit caused the spill is
  not separated here. Evidence for B's "draw several, keep those passing clauses 1 and 2"; not a claim.
- Contrast with CONTEXT: its units fire on ONE context text each, which is what lets a shared text spill.

### Filtered births dev gate, cold 50191 / 50193 / 50196 (2026-12-08)

Build 20d639a9e (+ 184f75957). Planted reds through the real stager (`g3-filtered-births-planted-1208.py`,
cold SHAM rows replayed to just before the draw, the recorded candidate and column planted):

| red | seed, unit | stuck pair | clause 1 | clause 2 | live unchanged (R5) | want |
|---|---|---|---|---|---|---|
| R1 spill | 50191 u53 | 2,3 | pass (0.815) | FAIL (1,4: 1.043 to 0.007) | yes | refuse: OK |
| R2 silent | 50191 u51, u52, u54 | 0,5 / 0,5 / 1,4 | FAIL (no change) | pass | yes | refuse: OK |
| R7 broad | 50196 u51 | 2,3 | pass (0.639) | pass | yes | admit: OK |
| R7 broad | 50193 u51 | 1,5 | pass (0.529) | pass | yes | admit: OK |

R6: FILTERED and POOL draw:1 births (candidate and column) byte-identical on all three seeds.

Correction to design r1's stuck-pair reason: at the draw's checkpoint (epoch 25) the lowest-lead item on cold
50193 sits in pair 1,5, not 0,7. Round 3's 0,7 was read at later epochs. So on this seed the lead rule and B's
smallest-no-unit rule pick the same pair at the draw, and A's 0.0008 knife-edge (0,7 at 0.3508) is not the
clause-1 read there (1,5 reaches 0.529).

Fresh births, report-only (SOLVED-LEARNED under cold teach, exposed dev seeds):

| seed | FILTERED | POOL | (cold TEXT / SHAM / BARE) |
|---|---|---|---|
| 50191 | solved, 8/8 from 61; draw 1 refused all 4 (3 spill like u53, 1 silent), draw 2 admitted j2 | solved, 54; draw 1 admitted a spill unit, draw 2 a passing one | no / no / no |
| 50193 | solved, 30 (held from 37); j0 admitted | solved, 26 (held from 31); 2 admits (1 spill) | no / yes / no |
| 50196 | solved, 26; j0 | solved, 26; same j0 | no / yes / no |

- Draws growing nothing: FILTERED 1 of 4 (25%), under the 50% episode-row trigger. POOL 0.
- FILTERED 3/3 and POOL 3/3 against cold TEXT 0/3: the k = 4 births help on these seeds; the filter shows no
  gain over POOL (50191: POOL solved earlier while admitting a spill unit). FILTERED >= POOL may be unsizable.
- Held silence: the first build logged the UNSCOPED bound, which refused every birth on every seed (c1d,
  ii.twin, ii.xor) including births the door admitted. The door judges a [P]-scoped birth only on P; fixed in
  184f75957, which logs both. The unscoped bound gives no breadth signal here: silent births were refused too.
- Timing: the staged pair measure is 0.06 to 0.08 s per candidate (column build not included).

## POOL-row counted run, seeds 50206-50229 (read once, 2026-12-08 evening)

Driver 98be0f543, amendment e9dfbef66, outputs `out-pool-50206` (72 of 72, 0 VOID/INVALID, 0 faults).
Endpoint: tier SOLVED-HELD with provenance LEARNED.

| arm | solved-learned |
|---|---|
| POOL | 23 / 24 (50209 not solved) |
| GROWTH (= TEXT) | 0 / 24 (20 NOT SOLVED, 4 SOLVED-THIN with no provenance) |
| SHAM (report-only) | 23 / 24 (50226 not solved) |

Rule B, POOL vs TEXT: discordant 23 POOL-only, 0 TEXT-only; exact one-sided McNemar p = 1.19e-7 <= 0.025. **PASS as pre-registered.**

Report-only, disclosed unprompted:
- SHAM (random-feedback reader drive on today's draw) matches POOL at 23/24. So the run does not
  separate random births from any non-text drive: what it shows is that TEXT under the cold key
  almost never holds. The win is POOL over TEXT, not POOL over SHAM. This was foreshadowed by the
  3-seed cold baseline (SHAM 2/3, TEXT 0/3).
- Harm endpoint (an admitted POOL birth with clause 2 False): 9 of 24 seeds
  (50206, 50209, 50211, 50215, 50217, 50220, 50222, 50223, 50224). That is >= 3, so the
  pre-registered comeback rule brings the pair filter back.
- Independence caveat from the power sim stands: seeds share fixture and dev brain seed 0.

### Signatures (2026-12-09 04:37Z, relayed by the coordinator)

- A: PASS, signed sentence, verbatim from `A-sign-pool-births-counted-1209.md` (sha256 prefix FFC7DD07):
  "On 24 fresh seeds of one fixture (i.S1C0, cold-key teaching, no nights in the teach phase, dev brain seed 0),
  growing new neurons from random-feedback births with a random pick let the brain's own reader learn and hold
  the problem on 23 of 24 seeds, against 0 of 24 for today's per-text witness target (exact one-sided McNemar
  p = 1.2e-7). Not shown: that these births beat a single random birth (SHAM, report-only, also 23/24); any other
  fixture or scale; live use."
- B: PASS. SHAM equalled POOL, so the claim is about the birth form (random-feedback target), not the pool or any
  selection. Never "brain-like selection beats random". The 4 SOLVED-THIN TEXT seeds are not solves.
- Both: no TEXT diagnosis; TEXT (per-text witness target) retires as the default draw (P2); the comeback rule
  fired, so the adopted form carries the pair filter (a chosen safety trigger).
- Platform key, identical on all 72 jobs: `AMD64|py3.14|numpy2.5.1|scipy-openblas|blas1`.

## FILTERED spent-seed dev check (r3 fold 5, report-only, never counted; 2026-12-09)

FILTERED replayed on the spent POOL seeds 50206-50229, driver 4ff56ffac, outputs `out-filtered-spent`.
- SOLVED-HELD-LEARNED on 24 of 24. 0 faults. Platform key identical: `AMD64|py3.14|numpy2.5.1|scipy-openblas|blas1`.
- Birth offers 25; grew nothing on 1 (50211 at epoch 25: no birth passed both clauses; it grew at epoch 50).
- Harm 0, as construction requires.
- Disclosed: the first attempt was stopped at 11:22 CST to yield the heavy lock. Six seeds (50206-50211)
  had started, and their resume refused on a bind-digest mismatch (VOID-RESUME files kept beside the rows).
  Each then reran from scratch and finished with no resume. These are spent seeds, so nothing is counted.
- The counted guard row on 50254-50277 is claimed (SEEDS.md) and queued behind the heavy lock.
### Reviewer items on the dev check (A+B ack, 2026-12-10 06:25Z)

- OPEN FINDING (A's check): the counted driver does NOT carry the case-insensitive address mask.
  7a16a390d fixed only the replay harness (`g3-learnability-replay-1208.py`) and is not an ancestor of
  4ff56ffac. `state_digest` in `tests/unit_source_recut.py` masks `" at 0x[0-9a-f]+"` case-sensitively.
  This is the likely cause of the six dev-check VOID-RESUMEs (Windows reprs print uppercase hex), but that is
  not verified. The guard row had already started on 4ff56ffac (lock 00:25 CST) when this was found, so the
  driver is left unchanged for the run. Mixing two drivers inside one counted row would be worse. Effect: a
  resume can refuse spuriously. Resume stays refusable as pre-registered: VOID-RESUME, then a whole rerun from
  scratch, and a second mismatch counts as INVALID. A whole rerun never resumes, so the spurious path can cost
  time but not a seed. The fix (add `re.IGNORECASE`) lands after the row, as its own commit.
- B, census: the hit in `tools/g4_t3_campaign.json` is the float 50259.815..., a computed campaign statistic
  (the gauss-flat and mix-flat entries of one result row). It is a value, not a seed, so the census clear stands.
- B, platform: the counted read will state whether its platform key matches the dev check's
  (`AMD64|py3.14|numpy2.5.1|scipy-openblas|blas1`).
## FILTERED guard row r3, counted, seeds 50254-50277 (read once, 2026-12-10)

Driver 4ff56ffac, outputs `out-guard-50254`, 48 of 48 jobs, finished 02:22 CST. The lock was held through every
job with no yield. The runner then hung idle after its parent session died, and its own thread released the
lock at 03:18 CST.

- FILTERED, SOLVED-HELD-LEARNED: **24 / 24**. The floor is >= 20 / 24 (chosen, a guard set against POOL's
  23/24). **PASS.**
- Grew nothing on 3 of 27 birth offers (11%). Each of those seeds still solved at a later checkpoint (50266 on
  draw 2, 50269 on draw 3).
- Harm 0, as construction requires. Faults 0.
- VOID-RESUME: none. INVALID: none. No job resumed, so nothing is reused from a partial run.
- Platform key `AMD64|py3.14|numpy2.5.1|scipy-openblas|blas1`, identical on all 48 jobs. It matches the dev
  check and the POOL row.
- SHAM (report-only): 24 / 24. As in the POOL row, the single random-feedback birth equals the filtered form;
  the row shows that the filter costs no solves, not that it adds any.
- Still owed before any live use: the breadth-vs-held-silence row and a second fixture. The driver
  digest-mask fix lands next as its own commit.
### Signatures on the guard row (2026-12-10 09:19-09:21Z, relayed by the coordinator)

- A: PASS. The sign file is `A-sign-filtered-guard-counted-1210.md`, sha256 prefix 9CD75C66. A also owes a
  planted yield-and-resume on a spent seed, to check the IGNORECASE mask (253695ed4).
- B: PASS, recomputed independently from the per-job JSONs. Signed wording: "On this fixture and platform key,
  filtered births keep the learned solve on 24 of 24 seeds; SHAM (report-only) also reads 24 of 24, so the
  row shows the filter costs no solves, not that it adds any." Beside it: 3 of 27 offers grew nothing (50266
  at epoch 25; 50269 at epochs 25 and 50), and both seeds solved later. The claim holds on the same platform only.
- Where the rows were read (until the branch is pushed): `/mnt/project-files/g3-counted-jobs-1210.zip`. The
  same JSONs are committed at `evidence/g3-counted-jobs-1210/` (b2ba15165).
- Owed before any live use: the breadth-vs-held-silence row, a second fixture, and the planted resume check.
### Planted resume check of the IGNORECASE mask (A's ask, 2026-12-10)

Spent seed 50206, arm FILTERED, driver 253695ed4, scratch dir `out-resume-check`. The job was killed after
27 rows (planted yield), then rerun with the same command. It **resumed at `teach:25` with no VOID-RESUME**,
which means every replayed step's digest matched, the bind included (the step that refused all six dev-check
resumes on 4ff56ffac). The finished result equals the dev-check reference for 50206 in every field except
timings, `resumed_at`, and the reference's own `void_resume` note: SOLVED-HELD, LEARNED, solved at 50. The mask fix
is verified on one real resume. That supports, without proving, the uppercase-hex cause of the earlier VOIDs.