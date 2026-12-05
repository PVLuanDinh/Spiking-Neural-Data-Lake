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
