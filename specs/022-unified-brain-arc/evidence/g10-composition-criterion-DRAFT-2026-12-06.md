# G10 rung C, composition: combine earlier solutions to solve a new problem (DRAFT r1, 2026-12-06)

Status: DRAFT r1 (r0 3aa30784 + the owner's follow-up of 19:18Z folded: section 0, section 2a, section 5), text only. Nothing is built and nothing runs. For reviewers A+B (debate rounds under the owner's
rule of 2026-12-05 08:39Z / 08:47Z). Extends the G10 row (rsi-top-goal-amendment-DRAFT-2026-12-05.md, section 3).
UNCERTIFIED.

## 0. The owner's words (2026-12-06 19:16Z, verbatim, in the project chat)

> "The brain should be able to combine the knowledge from previously solved problems to solve a new one entirely,
> all of the previous knowledge should culminate to solve a new problem"

Follow-up, 2026-12-06 19:18Z, verbatim:

> "So it can pick its collection of neurons, with every loop the neuron count grows, the brain should be able to
> pick the neuron sets that would help solve a new problem set, if the problem cannot be solved with existing
> neurons then it will grow more neurons to do so"

The coordinator's reading of the two together (not the owner's words): two parts, (1) SELECTION: on a new problem
the brain recruits a subset of its existing grown units and solves with zero, or fewer new units than a fresh
learner, at zero loss on earlier problems; (2) GROW ONLY IF NEEDED: new units are admitted only when no selection
from existing units suffices. Earlier reading of the first message: a new problem that no single earlier solution solves, but a
composition of earlier grown units or answers does; the judged read is solving it with no new growth, or less
than a fresh learner needs, with zero loss on earlier problems (P4b).

## 1. What this rung adds, and how it differs from what exists

- G10 rung 1 (compounding vs an amnesic twin) asks whether a carried brain is faster in general. The capacity
  contract's forward transfer (section 3e, pins 1-2) counts sittings where carried units happen to make a later
  problem separable. Neither one builds a problem whose solution is known to be a combination of earlier ones,
  and neither separates "earlier knowledge was combined" from "more units helped".
- Rung C builds that problem on purpose. Each target problem Q has a declared recipe: a fixed set of earlier
  problems (its parts) whose solutions together solve Q, and no part alone does. It also adds a sham whose
  earlier problems hold the same number of units but no recipe for Q.
- The owner's "all of the previous knowledge should culminate" is read as two things, both measured: (i) Q needs
  ALL of its parts (each part is necessary, section 2, proof 3), and (ii) the brain finds and uses the parts among
  many earlier solutions that are not parts (distractors, section 3).

## 2. The class, declared (per target id, proved before any learner reads it)

A composition target Q over parts P1..Pm (m >= 2), in one world, with codes from the capacity family's grammar:

1. **Fresh needs growth.** The fresh-code certificate on Q says CAPACITY (as in the capacity family): a learner
   with no earlier problems cannot solve Q on its frozen code.
2. **The union solves it.** With exactly the parts' grown units carried (each part solved, its units kept), the
   certificate on Q says SEPARABLE **in band** (band_margin > 0: inputs and grown outputs bounded by w_max). A
   box-only SEPARABLE does not count (N-B finding: the box can hold a separator the learner cannot reach).
3. **Each part is necessary.** For every part Pi, the certificate with the union minus Pi's units says CAPACITY.
   This is the "culminate" pin: drop any one earlier solution and Q is out of reach without new growth.
4. **No lookup.** No text of Q's TEACH, validation or future split was taught in any part (exact text check), so
   Q cannot be answered by recall of a taught item.
5. **Witness.** A planted solution (the parts' units planted by hand, readout fitted by LP) reads every Q item
   right with zero new units. This is the positive control that the instrument can see a composition.

Ids that fail any of 1-5 are refused by the generator, never served. Counts of refused ids are reported.

Two forms, declared now:
- **C1, answer composition (depth 1).** Q's answer is a linearly separable function of the parts' answers (e.g.
  part 1 = XOR on slots (a,b), part 2 = XOR on slots (c,d); Q = AND of the two). Proof 2 holds with NO new unit:
  the readout alone, reading the carried units, can solve Q. Judged target: zero new units.
- **C2, deeper composition (depth 2).** Q's answer is not linearly separable on the parts' units (e.g. Q = XOR of
  the two part answers), so it needs one new unit that reads the carried units (a linked unit, PR 45's grown
  cascade). Proof 2 is replaced by: union -> CAPACITY, union plus ONE linked unit (witness) -> SEPARABLE in band.
  Judged target: fewer new units than FRESH, and at most the witness's count.

## 2a. Selection and grow-only-if-needed (the owner's follow-up)

- **The decision rule under test.** On a new problem the loop reads the certificate on the carried learner with
  ALL its existing grown units available, in band (band_margin). SEPARABLE in band = "a selection from existing
  units suffices": the loop admits nothing and the readout must learn the selection. CAPACITY in band = "existing
  units cannot": the loop grows. This is the N-B owed design row (the stop keys on band_margin, not on a box
  SEPARABLE), written here as the rule this rung judges.
- **Selection, measured.** At the end of Q, the recruited set = the carried units whose raw contribution to Q's
  margin (N-B's form) is non-zero on Q's items. Reported: how much of the margin the parts' units carry vs the
  distractors' units, and whether every part contributes. Judged only through co-primary 4 (section 5).
- **Grow only if needed, measured both ways.** (a) Needless growth: on C1 targets (SEPARABLE in band with existing
  units) any admission is counted as "grew when existing units sufficed". (b) Needed growth: on C2 targets and on
  FRESH (CAPACITY in band), the loop must grow and solve within B; not growing there is "stopped while growth was
  needed".
- **"With every loop the neuron count grows"** is read as: over a stream, the unit count rises exactly on the
  problems whose certificate says CAPACITY in band, and stays flat on the others. Reported per problem over the
  whole stream (parts, distractors, Q), not only on Q.
- This is the gap N-A/N-B found: today the loop stops on a SEPARABLE read (box contact on 29 of 42) and the rule
  then does not use the units (2 of 42 solved). Selection is the missing learning step; this rung measures it.

## 3. The stream (one arm's sitting)

- The brain solves N earlier problems in a fixed order, then meets Q. Of the N, m are Q's parts and N - m are
  distractors (solved problems from the same world that are not parts of Q). Distractors are drawn so that adding
  them to the union never changes proof 3's answer (checked per id).
- N and m are fixed before data; first proposal N = 6, m = 2 (C1) and N = 6, m = 2 (C2). A later version raises N
  ("all previous knowledge" at larger scale), by dated amendment.

## 4. Arms (paired by seed, same Q, same tick budget B)

| arm | what it holds when it meets Q | role |
|---|---|---|
| CARRIED | the m parts + N - m distractors, all solved and kept | the claim |
| FRESH | nothing | the cost of Q from scratch |
| SHAM-CARRIED | N solved problems, none a part of Q, total units yoked to CARRIED's | more units, no recipe |
| PARTIAL | the parts minus one (each part left out in turn), plus distractors | proof 3 seen in the learner |
| PLANTED (positive control) | the parts' units planted by hand | the instrument can see composition |

## 5. Endpoints and the judged read

**Co-primaries (all three must hold on the judged seeds):**
1. Q solved within budget B (the G10 solved-rate rule of section 2a) on CARRIED at a rate at least the pre-written
   share, and above FRESH (C2) or with zero new units (C1).
2. New units admitted on Q: CARRIED below FRESH (paired interval wholly below 0 on the difference), and below
   SHAM-CARRIED. C1's target is 0 new units.
3. Zero loss on every earlier problem (parts and distractors), at the end and at the worst epoch (P4b). Any loss
   is NOT MET harm.
4. Grow only if needed (section 2a): on C1, zero needless admissions on CARRIED on the pre-written share of seeds;
   on C2 and FRESH, no "stopped while growth was needed" run that ends unsolved.

Reported beside, never summed in: presentations until Q is solved; which carried units carry Q's margin at the
end (the parts' units vs the distractors'), with N-B's raw-contribution form; PARTIAL's result.

**Labels (fixed before data):**
- "COMBINES EARLIER SOLUTIONS (form C1/C2, at N = ..)": all three co-primaries hold, CARRIED beats SHAM-CARRIED on
  co-primary 2, PLANTED reads Q right, and PARTIAL needs growth (or fails within B) on most left-out parts.
- "MORE UNITS HELP, NOT COMPOSITION": CARRIED beats FRESH but not SHAM-CARRIED.
- "NO COMPOSITION SHOWN": CARRIED does not beat FRESH.
- "SELECTS BUT GROWS NEEDLESSLY" / "STOPS WHEN GROWTH IS NEEDED": co-primary 4 fails in that direction, the
  others hold.
- "BLIND": PLANTED does not read Q right (instrument fault), or SHAM-CARRIED solves Q with zero growth (the
  family leaks).

## 6. Reds (built and seen to fire before any judged read)

1. Planted composition: PLANTED solves Q with 0 new units (proof 5 in a learner).
2. Leak red: a Q built with a deliberate shortcut (one part alone suffices) is refused by proof 3.
3. Lookup red: a Q sharing one text with a part is refused by proof 4.
4. Sham red: SHAM-CARRIED on a planted no-recipe stream needs growth.
5. Forgetting red (G10 D4): a planted overwrite of a part's units shows as loss.
6. Grow-always red: a loop variant that admits on every problem shows needless admissions on C1; a never-grow
   variant shows "stopped while growth was needed" on C2. Both must fire, or co-primary 4 is blind.
7. Box red: a Q whose union is SEPARABLE only with box contact is refused by proof 2 (needs band_margin).

## 7. What may not be said

"Reasons", "understands", "general": this is a built family on the testbed or arm path. "All previous
knowledge": only at the N tested. Nothing about the live brain, the chat learner or the engine until those reads
run on the real binding.

## 8. What it needs that is not built (the honest list)

1. **band_margin (G3).** Proofs 2 and 6 need an in-band read. PR 52 holds the design; not merged into the G10
   stack.
2. **Multi-problem carry of grown units on one learner.** The testbed learner holds one batch per port
   (direct_admit refuses a port holding units), and on the engine side a home refuses a second growing problem
   until G3's beta amendment. CARRIED cannot be built until one of these carries.
3. **A composition generator** in readout/problem_generator (new family "comp", multi-slot codes, parts and
   distractors per world, proofs 1-5 per id, committed served table as for cap4r).
4. **Masked certificate on unit subsets** (union, union minus Pi, distractor-only). masked_reading masks ALL
   grown units; a subset mask is a small extension.
5. **For C2: linked units.** PR 45's grown cascade is built and confirmed, but every linked admission is refused
   today by its gates (stored chain, MEASURED_PLACEMENT_SOURCES empty, silencing sites, um_per_step). C2 can run
   only on a testbed path that admits linked units, or after those gates open.
6. **The learning side (the selection step).** N-A and N-B found that the rule turns usable grown units into an answer bias and does
   not use them (2/42 lift runs solved). The readout must learn to read carried units for Q. If it cannot, C1
   reads NO COMPOSITION SHOWN for a learning reason, and PLANTED vs CARRIED will show it.
6a. **The loop's decision rule on band_margin** (section 2a): today the loop stops on any SEPARABLE, box or
   not. This is the N-B owed design row; it lives in G3's growth loop, not in this thread's files.
7. **Stack-ON carried certificate on the taught learner** (capacity contract gates 9 and 10), for any engine read.
8. Seeds from the board; the solved-share and budget B from a fixture look first.

Proposed order: (a) A+B settle this text; (b) generator + proofs + reds 2-4, 6 on the testbed (needs item 1 for
proof 2; until then proofs 1, 3, 4 and the witness only); (c) a fixture look of C1 on the testbed once item 2 has
a testbed form; (d) judged C1; (e) C2 after item 5.

## Sample size (P1)

Not yet sized; a fixture look comes first.
- Measured SD: none yet (from the fixture look).
- Effect: co-primary 2, new units on Q, CARRIED minus FRESH; smallest effect of interest proposed as one batch
  (k units); C1 target 0.
- Target: seeds set from the fixture look's SD at power 0.8, alpha 0.05, paired; first guess 24 per form.
- Looks: one. Spending: none. Futility: none before the judged read. Cap: 59 seeds per form.
