# DRAFT -- O2, an earned credit gate on the grown-output deposit: design, PR 43 reader amendment text, pre-written measurement (G4 Part D thread, 2026-12-05)

Status: DRAFT for reviewers A and B, owed by their decision of 2026-12-05 (relayed 10:29Z), item 7: "O2 or a fan-in
limit is needed regardless of O1's result ... draft O2's design note, reader amendment text and pre-written
measurement now in parallel; measure after G2's repair." No engine code changes. No seeds claimed. Companion to
docs/handoff/g4-selective-readout-DRAFT-1205.md (O1, the selection challenger).

## 1. Why O2 is needed whatever O1 does

O1 changes which units the loop admits. It cannot touch units that reach a label by another road: T2's ~100 decoys
arrive through W1's afferent draws in the wiring world, and after adoption every admitted unit that turns out not to
help stays in its segment for good (never forget: after adoption the only removal is a journaled silencing with a
ledger row, refused while the unit has active readers). Today `chat_grown_deposit` (readout/posed_problem.py:969-992)
gives every spiking unit whose `out_eligible[k][li]` bit is set the same reward x eligibility update on the chosen
label, and `growth_campaign._install` sets every bit True at install. With one global reward, update noise grows with
the number of co-active units (spatial credit assignment; https://arxiv.org/html/2508.14492v2), which is the R-cell
dilution measured in the selective-readout note, section 2 (1/8 at D = 52 and 104).

## 2. The rule (one option drafted; alternatives listed to be rejected)

**Earned out-eligibility.** For each grown unit u and label neuron k of its segment:
- At admission: `out_eligible[u][k] = False` and out_u,k keeps its admitted value. (To check in the code before the
  amendment freezes: what out value G3's sources give a new unit. If it is not 0, the amendment sets it to 0 for O2's
  arm, so an unearned unit adds no drive. That is an admission-time value, before adoption, so allowed.)
- A per-(u, k) relevance trace r_u,k, updated on every taught trial where u spikes: r <- (1 - 1/T) r + (1/T) * s,
  with s = +1 if label k was the TARGET and u spiked, -1 if k was CHOSEN, wrong, and u spiked, 0 otherwise. Local:
  it uses only u's own spike, the label, and the trial's outcome, which the deposit already reads.
- The bit is EARNED when r_u,k >= theta after at least n_min trials with u spiking. From then on u gets the usual
  deposit on k. Unearned units get no deposit and add no drive.
- Withdrawal: an earned bit is withdrawn ONLY as a silencing under never forget: journaled, with a ledger row, and
  refused while the unit has active readers. O2 adds no automatic withdrawal. Before adoption (inside the admission
  transaction at sleep) an unearned unit may be pruned (allowed pruning).
- Pinned values (frozen plan values, NOT G10 writable settings; G10's writable set does not grow): T, theta, n_min,
  fixed in O2's dated pre-data amendment after a dev pilot on board-claimed dev seeds.

Rejected alternatives, recorded:
- *Divide reward x eligibility by the number of co-active eligible units.* It scales every unit equally, so the
  decoys' share of credit stays the same. It shrinks noise and signal together; it does not select.
- *Use G3's Eq. 6 contribution as the gate.* That needs validation residuals at trial time (not local) and is
  O1's job at admission.

Cost at millions of neurons: one float per (unit, label) pair of a segment, updated only when the unit spikes on a
trial of that segment's problem. A label's fan-in is its segment's units (item 5 of the decision: never the brain's
grown total). Per segment, not per brain.

Never forget: segments of problems not being taught get no deposit and no trace update (true today: the deposit runs
on the current problem's `_g9_context` only). Already-earned units keep learning exactly as today. O2's measurement
carries a P4b retention read on an older segment (section 4).

## 3. PR 43 separability-reader amendment (text, to land in the SAME change as O2)

Proposed dated amendment to g3-separability-reader-DRAFT-1205.md section 7, item 2, bound table (PR 43
claude/g3-separability-reader-1205, head 6c4df7b0):

> **2026-12-xx (with O2).** The row "grown output: eligibility hold | posed_problem.py:983 | out_u,k fixed at its
> current value" reads, under O2's arm, the EARNED mask at the moment of diagnosis: an unearned (u, k) is fixed at its
> current value (0 under O2's admission rule), an earned one is bounded only by Dale's sign. A unit that is unearned
> now but could earn later is NOT treated as free: the reader certifies "expressible under the rule's constraints AS
> THEY STAND at the diagnosis", and the disposition says so. New red **R3-O2**: a segment separable only by moving an
> unearned output reads UNRESOLVED, not SEPARABLE; the same segment with that bit earned reads SEPARABLE. Rows for
> the frozen synapses are unchanged (O2 does not touch the frozen deposit). The relevance trace is not an LP bound
> (slow dynamics are not bounds, item 2).

Consequence to state with it: a null on an O2 arm where some admitted units never earned their bit reads
INCONCLUSIVE as to cause (the standing rule for admitted units that did not help), unless R3-O2's reader returns
SEPARABLE on the earned set alone.

## 4. Pre-written measurement (written before any run; runs after G2's repair)

- Arms: INC-DEP (today's deposit, all bits True at install) vs O2 (earned gate). Same units in both arms, paired by
  seed. Canonical incumbent on G2's repaired stack (stack ON, the configuration after repair), and stack OFF reported
  beside it.
- Units: c1d witnesses + D random expressible units (r6 rule), D in {26, 52, 104}, no selection (so O2 is measured
  apart from O1). i.S0C1 with D random units only (no witnesses), D in {26, 52, 104}.
- Retention read (P4b): before each O2 run, teach a second problem's segment (ac1d with its own random units) to
  solved, then run c1d; after c1d, re-read ac1d's validation. Retention fails if ac1d's validation read drops by more
  than the plan's existing retention margin (the G9 delta, 0.05).
- Seeds: 16 a cell, its own fresh board-claimed dev block (to be asked when G2's repair lands; none now).
- Bars: O2 solves >= 14 of 16 on c1d at every D AND beats INC-DEP on the exact one-sided paired test at 0.05 pooled
  within the decoy source; retention holds on every seed (any retention failure reads NOT MET as harm). i.S0C1 read on
  solved rate with Wilson intervals; a D where both arms solve <= 2 of 16 reads NOT INFORMATIVE.
- Earned-bit counts per seed (witnesses earned? decoys earned?) recorded as the mechanism read; if O2 wins but the
  witnesses did not earn their bits more often than decoys, the mechanism reads UNCONFIRMED.
- After O2 wins (if it does): a dated pre-data amendment replaces the deposit's eligibility rule in
  posed_problem.chat_grown_deposit, lands PR 43's amendment above in the same change, and the old all-True install
  is removed (P2, P3). T2's reads become runnable only after that, and still need the grown-reads-grown port.

## 5. r2 (2026-12-05, after A+B's first positions, relayed 10:34Z): what changes

Both reviewers found the same flaw independently: r1's gate is a per-unit test, the flaw the selection note found in
the incumbent pick. A unit useful only in combination never earns, and an unearned unit adds no drive, so it can never
show its use. r2 replaces the trace and adds the bars and bookkeeping asked for. Where r2 and sections 2-4 differ, r2
wins.

### 5.1 The trace reads the label's ERROR, centred (replaces section 2's trace)

- Per (u, k): s = spike_u x (e_k - ebar_k), where e_k = 1[k is the target] - 1[k was chosen] is the per-label error
  the deposit's reward already signals, and ebar_k is a running mean of e_k over the segment's taught trials (one float
  per label, not per unit). r_u,k <- (1 - 1/T) r_u,k + (1/T) s.
- **Contrastive** (B): a decoy spiking on every item has E[s] = E[e_k - ebar_k] = 0 on every label, so it does not
  earn; r1's trace had no negative term for spiking when k is not the target.
- **Combinations** (A, B): the trace follows the residual, not the label. Once one unit of a useful set has earned and
  its drive is in the read, the remaining error is correlated with its partners, so they earn next: cascade-
  correlation's order, done online with local quantities. Argument that someone always starts: for a balanced binary
  label, a linear read w.x that separates must covary with the label, so at least one unit of any separating set has
  nonzero covariance with the label at the start, when the error is the label itself. Not a proof that every member
  then earns; the exposing case below tests it.
- **Known exposing case (a red and a bar):** XOR built from three planted units {p-unit, q-unit, AND-unit}, separable
  as p + q - 2 AND. The p- and q-units alone have ZERO covariance with the label (P(label | p) = 0.5); only the AND-unit
  does. r1's trace never earns p or q (O2 r1 would fail this case); r2 must earn AND first and then p and q. Built on
  the C16 port as a fixture (no seed until claimed); if r2 fails it, the limit is stated as known and O2 is not
  measured further.
- Locality stated: s uses u's own spike, the trial's per-label reward sign the deposit already has, and one running
  mean per label. No validation set, no optimiser.

### 5.2 Chance earning from a stated rule (A), not a c1d pilot

theta and n_min are fixed by a null computation written now: simulate a unit whose spikes are independent of the
labels (spike probability 0.5, and separately 0.9) under the problem's own label frequencies and the incumbent's
chosen-label frequencies at the start (e_k distribution), and set theta so that P(the unit earns label k within its
first T x 4 spikes) <= 0.01 per (unit, label), with n_min = T. T is pinned at 64 trials (a segment sees 8 taught items
an epoch, so 8 epochs). The script and its output are committed with the amendment before any measurement; no
problem data enters it beyond label frequencies.

### 5.3 S0C1 is a BAR (B), not a reported rate

O2 passes only if, on i.S0C1 with random units (no witnesses), it loses no more seeds than it wins against INC-DEP,
pooled over D, AND the exact one-sided paired test for INC-DEP over O2 is not significant at 0.05. A D where both arms
solve <= 2 of 16 reads NOT INFORMATIVE; if every D does, the bar is unmet (as in the selection note, 8.4 item 2). The
exposing case of 5.1 is a second bar (all three planted units earn on >= 14 of 16 fixtures).

### 5.4 The capacity certificate counts only EARNED units (B)

Unearned units are left out of `current_keys` (branches 1 and 2) and out of PR 43's augmented features; otherwise the
certificate can read CAPACITY satisfied by units the readout cannot use, and growth stops on a problem that still
needs units. When a bit is earned the unit enters the certificate's code at the next diagnosis. New red R-CAP: a
problem whose only separating units are unearned reads CAPACITY (growth licensed), not SEPARABLE.

### 5.5 Earning = entering the active network (A, B)

- An earned bit is the moment a unit enters the active network for that label, so it gets a ledger row, journaled
  before the mask flips. Earning is EVALUATED during wake but COMMITTED only at the next sleep review, inside the
  sleep transaction (the one-grower's admission point, "grown = entered the active network"); until committed the unit
  gets no deposit and no drive.
- The trace, ebar and the earned mask are learned state: saved and restored under the same rules as the grower ledger
  (journal first, restore fails closed on a missing or broken blob, no unit returns after retirement).
- PR 43 dispositions carry the earned mask's digest (sha256 of the mask rows) next to the separator record, since
  "expressible under the rule's constraints as they stand at the diagnosis" changes over time (B).

### 5.6 Why a plain fan-in limit was not drafted on its own (A)

A plain limit says a label reads at most S units, with no relevance rule to get wrong. It still has to say WHICH S
units. Taking them by arrival order makes every later unit of the segment unreadable, which is idle growth (P3) unless
a full segment opens a new one (the decided item 8). But then the label must read several segments. Reading all of
them gives the same total fan-in as no limit, so the dilution comes back. Reading some of them needs a rule to pick
them, which is a relevance rule again. So the limit is the decided segment size (item 8, measured after G2's repair),
and it is a floor that works beside a gate, not a replacement for one. If the segment size measured after G2's repair
comes out at 8 or more, a limit alone may carry the taught readout at today's batch sizes (m = 9). The draft states
that as the comparator: O2's measurement adds an arm **SEG**: no gate, units split into segments of the item 8 size,
and the label reads only the segment the current problem's units were admitted into. That reports what the limit
alone buys.

### 5.7 Measurement deltas (section 4 otherwise stands)

Arms INC-DEP, O2 (r2 trace), SEG. Bars: c1d as in section 4; S0C1 per 5.3; exposing case per 5.1; retention as in
section 4 (any failure is harm). Earned-bit counts per seed, and the order in which bits were earned, are recorded as
the mechanism read.

## 6. r3 (2026-12-05, after A+B's challenges to r2, relayed 10:38Z). Where r3 differs from r2, r3 wins.

### 6.1 Sign (B, high): accepted

The earning test reads sign_u x r_u,k >= theta (sign_u = +1 for an E unit, -1 for an I unit). An inhibitory unit is
useful for label k when it spikes on trials where k is wrongly chosen, which gives a negative trace; multiplied by its
sign it earns. In the exposing case p + q - 2 AND, the AND unit is inhibitory with negative start covariance, so under
r3 it is the one that earns first.

### 6.2 Probation before adoption (B's design for items 2-4): position = ADOPT IT

r3 takes B's probation design. It is also the simplest answer to item 5.
- An admitted unit enters its segment ON PROBATION for a fixed window: W = 64 taught trials of its problem on which
  it spikes, capped at 8 epochs. During probation it adds no drive and gets no deposit; only its trace runs. The
  error trace needs no drive (it reads the unit's spike against the read's error), so a unit can show its use without
  having any.
- At the first sleep review after its window closes, a unit with at least one earned label (sign_u x r_u,k >= theta)
  is ADOPTED: its earned bits are set, and from then on it gets drive and deposit on those labels only. A unit with no
  earned label is PRUNED BEFORE ADOPTION, which never-forget allows. Bits are decided once, at that review. No label
  earns after adoption, so the chance to earn is finite by construction (item 2's ratchet is gone). After adoption the
  only removal is a journaled silencing with a ledger row, refused while the unit has active readers.
- **Over-growth (item 3):** while a segment holds any unit still on probation, growth on that problem is NOT licensed.
  The certificate returns UNRESOLVED ("probation pending"), and the loop counts that turn as one attempt. Probation
  units are outside the certificate's code (r2 5.4) until adopted.
- **Sleep schedule (A):** for this measurement a sleep review runs every 50 epochs of an attempt (8 in E = 400), the
  same for every arm. Sleep work is counted in attempt and matched-epoch accounting. Per unit, the wait between window
  close and the review that decides it is recorded.

### 6.3 Chance earning bounded per segment over the horizon (A+B, high)

theta is set by the null computation (r2 5.2, sign-multiplied) so that the EXPECTED number of chance-earned bits per
segment over a unit's whole probation window is at most 1 at the largest D: D_max x L x P(an independent unit earns a
given label within W) <= 1, with D_max = 104 and L = 9 labels, so <= 1.07e-3 per (unit, label). Probation makes the
horizon W, not the attempt.
**Bar:** decoys earned at D = 104, summed over the 16 seeds, <= 24 (P(Poisson(16) > 24) is about 0.022). Seeds over 3
are reported by seed.

### 6.4 Ledger (A, item 5)

Under probation, earning and adoption are one event: the existing one-grower "entered the active network" admission
row, written at the sleep review, journaled first, and carrying the unit's earned label list. A pruned-in-probation
unit gets the existing pre-adoption prune row. So no second event type is added, but the admission row gains a field
(earned labels) and a unit can now be admitted and later pruned inside probation. That needs its own dated line
against the one-grower record (specs/022-unified-brain-arc/evidence/one-grower-t2t3-admission-1205.md). The guards that
apply are guard 2 (restart subset check) and restore-fails-closed. A brain restarting onto the new row form meets a
new field. **The first live restart on it is Luan's own yes**, like the legacy migration.

### 6.5 Lows

- **Exposing-case precondition (B):** before the earning case reads anything, the three planted units {p, q, AND} with
  all bits ON under today's deposit must solve on >= 14 of 16 fixtures. Otherwise "did not earn" cannot be told from
  "unlearnable", and the case reads NOT INFORMATIVE.
- **Null distribution (A):** the null uses the start-of-training error distribution. That is conservative: e_k takes
  values in {-1, 0, 1} and is non-zero only on errors, so its variance is largest when errors are most frequent, at the
  start. As the read improves, an independent unit's centred trace has smaller variance and a lower chance of crossing
  theta. Shown, not only argued: the null script also runs at a late-training error rate of 10 % and reports both
  crossing probabilities.

### 6.6 Measurement deltas

Arms INC-DEP, O2 (r3: sign test + probation), SEG. Bars: c1d as section 4 (on the future read); S0C1 per r2 5.3;
exposing case per r2 5.1 with the 6.5 precondition; decoy-earn bar 6.3; retention (any failure is harm). Recorded:
probation outcomes per unit (adopted or pruned, earned labels, wait), sleep count per attempt.

## 7. r4 (2026-12-05, A+B CONFIRM probation, relayed 10:41Z; the shared hole folded). Where r4 differs, r4 wins.

The hole both reviewers found: with no drive during the window, every unit of a batch is tested against the
pre-batch residual. In the planted case AND earns, but p and q are pruned at the same review, because their use only
shows once AND's drive is in the read.

1. **Extension rounds.** After a review adopts at least one unit, the batch's unearned units are NOT pruned yet. They
   get a further window with the newly adopted units' drive in the read, and are then adopted or pruned. Rounds are
   capped at R_MAX (a pinned number, to be settled between A and B by the coordinator: A says 1 extension, B says
   rounds until one adopts nothing, capped at the batch size; the text takes the number when it comes). A round in
   which nothing new is adopted ends the batch, and the rest are pruned. The chance-earning bound of r3 6.3 is
   multiplied by the possible rounds: D_max x L x (1 + R_MAX) x P(earn within a window) <= 1. The exposing case puts all
   three planted units {p, q, AND} in ONE batch, and passes only if p and q are adopted in an extension round.
   **Spend:** a unit pruned in probation counts as spend (it was admitted and consumed a ticket and its window).
   Candidates the selection rejected before admission do not count, as in G3 today.
2. **Labels decided once** stays. Added: a read-only SHADOW trace on adopted units' unearned labels. It changes no
   bit, drive or deposit, and reports per unit and label whether and when the label would have earned later. It is
   saved with the run record, not in the lake.
3. **Sparse-firing units.** The window counts the unit's SPIKING trials (W = 64), and the epoch cap is lengthened
   until a truly useful unit reaches it: the null script also simulates a useful unit (spike correlated with the
   label error at the planted case's measured strength) at spike rates of 1/4 and 1/2, and the cap is set to the
   smallest epoch count at which such a unit earns with probability >= 0.9 at rate 1/4. theta is calibrated for the
   spike count actually reached at the cap, not for 64. The planted case uses its units' realistic firing rates (as
   built on the C16 port, reported).
4. **Probation-pending turns do not count toward the loop's idle limit** (A_MAX) that ends a run. A unit can wait up
   to 50 epochs for its review. New red R-IDLE: a fixture whose only units are on probation for longer than A_MAX
   turns does not end UNRESOLVED or LEARNING_RULE_DEFICIT before its review.
5. **T2 case (existing units through a new link).** In T2 the decoys are EXISTING units reached through a new W1
   afferent link. There, probation applies to the LINK: the link carries nothing to the new unit during its window,
   and "pruned" means the link is not formed, while the source unit stays (it has its own readers and its own adoption).
   The ledger row in that case is the link's, and never a silencing of the source unit.

Accepted as written by both (unchanged): sign test, decoy bar <= 24 over 16 seeds, the single admission row carrying
earned labels with its dated line, the exposing-case precondition, the 10 % error null, equal counted sleeps.

### 7.6 R_MAX SIGNED by A and B (relayed 10:42Z)

Probation is capped at **THREE windows in total** (the first window + at most two extension rounds), pinned pre-data.
A batch's rounds also end after a round in which nothing new is adopted. The chance-earning bound is computed for
three windows: D_max x L x 3 x P(earn within a window) <= 1. Reported per batch: rounds used, total probation epochs,
and the count of units pruned at the cap while their batch was still earning. Raising the cap is a dated amendment.
Spend: a unit pruned in probation COUNTS as spend (its evaluation used budget; no free tries), as written in 7.1
unless A objects on reading. Losing positions recorded: A's one extension; B's cap at the batch size. Measurement
stays after G2's repair.

### 7.7 Final CONFIRM by A and B (read at fd1332f9, relayed 10:44Z), with three lines added

- (A) Under O2 the budget counts ADMISSIONS, not units kept. Every O2 result reports both numbers (admitted, kept).
  The comparison arms (INC-DEP, SEG) count spend on the same basis (admissions), so the paired test never compares
  arms with different budgets.
- (B) The "planted case's measured strength" in 7 point 3 (the useful unit's spike-error correlation used by the null
  script) is measured on FIXTURES before any seed of the O2 contest is read, and is committed with the null script.
- O2 is design-complete; measurement stays after G2's repair.
