# G10 rung C, composition: combine earlier solutions to solve a new problem (r3, 2026-12-06)

Status: r3 = r2 (CONFIRMED by A and B 19:23Z) + the scope change both signed with the (b) probe (19:34Z; PR 28
c51d9ecb), section 2b, and B's two pins. Earlier: r2 r1 (3fc04caa) CONFIRMED FOR FURTHER WORK by A and B in round 1 (19:20Z) with changes, folded
here and marked [A1]-[A6], [B1]-[B6]. r0 3aa30784; r1 folded the owner's follow-up of 19:18Z. Text only. Nothing is built and nothing runs. For reviewers A+B (debate rounds under the owner's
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

Which read [A5]: "CAPACITY" below means the box read (no separator even with grown outputs free up to the LP
box). A box CAPACITY implies CAPACITY in band, so it is the stronger proof. "SEPARABLE" means SEPARABLE in band.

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
   right with zero new units. This shows only that a solution exists (it is proof 2 again, made concrete), not
   that anything can learn it [B4].
6. **Sham union cannot [A3][B1].** The SHAM-CARRIED arm's carried units (section 4), for this id and seed's draw,
   read CAPACITY on Q. Otherwise the id is refused before data. (r1 had "SHAM solves Q" as a BLIND label decided
   after data.)

Ids that fail any of 1-6 are refused by the generator, never served. Counts of refused ids are reported.

Two forms, declared now:
- **Answer labels [B2]: Q uses NEW answer labels**, never the parts' labels (pinned for C1 and C2). Teaching Q
  then writes only the new labels' rows, so the parts' own label rows are not written by Q's teaching. Losing
  option: reuse the parts' labels under `combined`, which costs about 7x fresh on reused labels (testbed
  amendment 4) and skews the presentations comparison.
- **C1, answer composition (depth 1).** Q's answer is a linearly separable function of the parts' answers (e.g.
  part 1 = XOR on slots (a,b), part 2 = XOR on slots (c,d); Q = AND of the two). Proof 2 holds with NO new unit:
  the readout alone, reading the carried units, can solve Q. Judged target: zero new units.
- **C2, deeper composition (depth 2).** Q's answer is not linearly separable on the parts' units (e.g. Q = XOR of
  the two part answers), so it needs one new unit that reads the carried units (a linked unit, PR 45's grown
  cascade). Proof 2 is replaced by: union -> CAPACITY, union plus ONE linked unit (witness) -> SEPARABLE in band.
  Judged target: fewer new units than FRESH, and at most the witness's count.

## 2b. REUSE vs COMBINE (A+B, 19:34Z, signed with the (b) probe): scope of each form, written before the generator

- **The (b) probe:** one unit per part ANSWER cannot exist (XOR, at any position). One unit per part ITEM that
  fires in every context and position does exist (exact read). So the witness is the ITEM form.
- **Item-form C1 tests REUSE, not combining.** Item units are per-text detectors. A part's knowledge (its XOR
  mapping from items to its answer) lives in that part's label rows, not in its units, and Q has new labels. So
  Q's readout re-learns AND(XOR_A, XOR_B) from the reused detectors; nothing of the parts' answer mappings is
  used. A C1 pass shows earlier grown units were reused as features (each part's detectors still necessary, by
  proof 3), and that CARRIED saved their growth.
  - **C1's label is "REUSES EARLIER GROWN UNITS (item form)"** (replaces "COMBINES EARLIER SOLUTIONS" for C1 in
    section 5).
- **"COMBINES EARLIER SOLUTIONS" is reserved** for a form where Q reads the parts' ANSWERS:
  - **(d), linked part-answer units:** a linked unit over a part's item units that encodes that part's answer
    (depth 2, PR 45's cascade), with Q reading those. A: (d) is THE route to the owner's goal, not only C2.
  - **(c), B's two-turn posed form:** each part's text arrives in its own turn, at the ranks its units were
    learned on, and the readout combines across turns through the history window (needs the history-aware
    posed form owed from join-contrast 5b). A harness that joins two separate reads is an instrument control
    only, never this label.
  - Order: (d) after (b) (now feasible); (c) second after (b). Each gets its own dated text before any build.
- **Luan's catch-up line must keep the two apart:** "reuses earlier neurons" is what C1 can show; "combines
  earlier solutions", which is what the owner asked for, needs (d) or (c).

**Generator pins (B):**
1. **Context set, written now, before any seed.** For a part P of world w, its contexts are the texts of every
   served cap4 id of world w other than P and other than P's partner in its Q pair. Each context c gives two
   texts per part item t: "t c" (part first, ranks 2-3) and "c t" (part last, ranks 0-1). Size: 4 x (11 - 2) = 36
   contexts per part, so 72 texts per part item. The pairs are fixed: consecutive served ids (i0, i10),
   (i20, i30), (i40, i50), (i60, i70), (i80, i90); i100 is left unpaired and used only as a sham or distractor.
   Excluding the partner keeps proof 4 (no Q text is a taught text).
2. **Proof 2 on CARRIED's real units.** Proof 2 is decided per id on the planted item witnesses. At run time,
   proof 2 is recomputed on the units CARRIED actually holds after solving its parts, and reported beside the
   planted result. If the real-unit proof fails, the run reads **"carried units not reusable"**, never a C1
   result (N-A/N-B lifting units were not item detectors).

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
- **"With every loop the neuron count grows"** is the COORDINATOR'S READING [B5], of a descriptive phrase, read as: over a stream, the unit count rises exactly on the
  problems whose certificate says CAPACITY in band, and stays flat on the others. Reported per problem over the
  whole stream (parts, distractors, Q), not only on Q. This reading goes in Luan's catch-up line so Luan can
  correct it.
- This is the gap N-A/N-B found: today the loop stops on a SEPARABLE read (box contact on 29 of 42) and the rule
  then does not use the units (2 of 42 solved). Selection is the missing learning step; this rung measures it.

## 3. The stream (one arm's sitting)

- The brain solves N earlier problems, then meets Q. **Order [A4]:** the m parts' positions among the N are drawn
  per (seed, id) by a seeded rule fixed now: `random.Random(zlib.crc32(f"{seed}:{id}".encode()))` shuffles the N
  problems; the same order is used by every arm of that seed. "Parts solved last" never stands in for selection. Of the N, m are Q's parts and N - m are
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
| PLANTED (instrument check) | the parts' units planted by hand, readout fitted by LP | proof 5 in a learner: a solution exists |
| PLANTED-TRAINED [A] | the parts' units planted by hand, readout LEARNED by the rule | can the rule learn to read carried units |

CARRIED vs PLANTED-TRAINED separates "did not find the parts" from "could not learn to read them" (A).

**Zero-loss mechanism, named [A2].** Rung C uses the posed trial-then-commit fork: Q is taught on a fork, and the
fork commits only if no held item is lost, with **every earlier problem (parts and distractors) held on every
trial**. With new labels for Q (section 2), Q's teaching writes new rows; the fork's held check is what makes
co-primary 3 a measured result, not a hope. The alternative (separate readouts per problem) is not used here; it
would make C1 trivially loss-free and is noted as the losing option.

## 5. Endpoints and the judged read

**Co-primaries (all FOUR must hold on the judged seeds) [A1][B3]:**
1. Q solved within budget B (the G10 solved-rate rule of section 2a) on CARRIED at a rate at least the pre-written
   share, and above FRESH (C2) or with zero new units (C1).
2. New units admitted on Q.
   - **C1 (tie rule at 0, B):** CARRIED admits 0 on at least the pre-written share of seeds, AND SHAM-CARRIED admits
     more than 0 on at least that share. (FRESH must grow by proof 1; its count is reported.)
   - **C2:** CARRIED below FRESH and below SHAM-CARRIED (paired interval on each difference wholly below 0), and at
     most the witness's count on the pre-written share.
3. Zero loss on every earlier problem (parts and distractors), at the end and at the worst epoch (P4b). Any loss
   is NOT MET harm. Because the fork refuses held-item losses by construction, this checks the guard, not
   forgetting (B, 19:23Z): beside it, report per arm the trials discarded for a held-item loss and the
   presentations they cost.
4. Grow only if needed (section 2a): on C1, zero needless admissions on CARRIED on the pre-written share of seeds;
   on C2 and FRESH, no "stopped while growth was needed" run that ends unsolved.

Reported beside, never summed in: presentations until Q is solved; which carried units carry Q's margin at the
end (the parts' units vs the distractors'), with N-B's raw-contribution form; PARTIAL's result; PLANTED-TRAINED's
result beside CARRIED's.

**Labels (fixed before data):**
- "REUSES EARLIER GROWN UNITS (item form, at N = ..)" for C1; "COMBINES EARLIER SOLUTIONS (form (d)/(c), at N =
  ..)" only for the forms of section 2b: all four co-primaries hold, PLANTED reads Q right, and PARTIAL needs growth (or fails within B) on most left-out parts.
- "MORE UNITS HELP, NOT COMPOSITION": CARRIED beats FRESH but not SHAM-CARRIED.
- "NO COMPOSITION SHOWN": CARRIED does not beat FRESH. With PLANTED-TRAINED also failing: "for a learning reason
  (the rule cannot read carried units)"; with PLANTED-TRAINED solving: "the parts were not found".
- "SELECTS BUT GROWS NEEDLESSLY" / "STOPS WHEN GROWTH IS NEEDED": co-primary 4 fails in that direction, the
  others hold.
- "BLIND": PLANTED does not read Q right (instrument fault). (A SHAM that can solve Q is refused per id by
  proof 6, never labelled after data.)

## 6. Reds (built and seen to fire before any judged read)

1. Planted composition: PLANTED solves Q with 0 new units (proof 5 in a learner).
2. Leak red: a Q built with a deliberate shortcut (one part alone suffices) is refused by proof 3.
3. Lookup red: a Q sharing one text with a part is refused by proof 4.
4. Sham red: SHAM-CARRIED on a planted no-recipe stream needs growth.
5. Forgetting red (G10 D4): a planted overwrite of a part's units shows as loss.
6. Grow-always red: a loop variant that admits on every problem shows needless admissions on C1; a never-grow
   variant shows "stopped while growth was needed" on C2. Both must fire, or co-primary 4 is blind.
7. Box red: a Q whose union is SEPARABLE only with box contact is refused by proof 2 (needs band_margin).
8. Sham-proof red [B1]: a draw whose sham units are planted to contain one part's units is refused by proof 6.
9. Held-on-trial red [A2]: a planted Q teaching step that moves a part's answer is refused by the fork (a lost
   held item), and co-primary 3 shows it when the fork's check is switched off.

## 7. What may not be said

"Reasons", "understands", "general": this is a built family on the testbed or arm path. "All previous
knowledge": only at the N tested. Nothing about the live brain, the chat learner or the engine until those reads
run on the real binding. "The brain picks its neuron sets" only at the N tested [B6].

**Scale [A6][B6].** The decision rule reads one LP over all carried units x labels on every new problem: cost
O(total grown units). It will not work at millions of units. This rung judges the rule only at testbed size. The
amendment that raises N must report the certificate's cost per problem against units held. A sparse, scalable way
to narrow the candidate units before the LP is a later design row, named now.

## 8. What it needs that is not built (the honest list)

1. **band_margin (G3).** Proof 2 and red 7 need an in-band read. PR 52 holds the design; not merged into the G10
   stack.
2. **Multi-problem carry of grown units on one learner.** The testbed learner holds one batch per port
   (direct_admit refuses a port holding units), and on the engine side a home refuses a second growing problem
   until G3's beta amendment. CARRIED cannot be built until one of these carries.
3. **A composition generator** in readout/problem_generator (new family "comp", multi-slot codes, parts and
   distractors per world, proofs 1-6 per id, committed served table as for cap4r).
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

## 9. Order (A+B round 1: the selection step is its own row, FIRST)

1. G3's band-keyed stop row (item 6a; G3's).
2. The band build (item 1) merged into the G10 stack.
3. **Selection-learning design row, its own row.** Weigh the EXISTING rule under the band first (P2; the band
   plan's item 3 already measures part of this) before any new mechanism. **Gate (union of A and B):** on a C1
   fixture look, PLANTED-TRAINED solves C1 targets within B at 0 new units (A), and CARRIED with the step reads the
   Q items right where PLANTED does (B). No judged rung C read before this gate passes.
4. Multi-problem carry on one learner (item 2).
5. Judged C1; C2 after item 5.

In parallel, instrument side only: the generator, proofs 1-6, reds 2-4 and 6-8 (item 3, item 4). Proof 2 and
red 7 wait on step 2.

## Sample size (P1)

Not yet sized; a fixture look comes first.
- Measured SD: none yet (from the fixture look).
- Effect: co-primary 2, new units on Q, CARRIED minus FRESH; smallest effect of interest proposed as one batch
  (k units); C1 target 0.
- Target: seeds set from the fixture look's SD at power 0.8, alpha 0.05, paired; first guess 24 per form.
- Looks: one. Spending: none. Futility: none before the judged read. Cap: 59 seeds per form.

## Dated amendment 1 (2026-12-06 20:05Z): pin 1 = DELTA, written before any fit (A+B 20:00Z)

**Why.** Build finding (PR 44 33b7fb8d): with pin 1's context set (36 contexts, partner excluded), a part-FIRST
item unit (ranks 2-3 in "ta tb") fires on none of the 16 Q texts, while part-LAST units fire correctly on all 16.
The union reads CAPACITY on all 5 w0 AND pairs. The (b) probe passed only because its contexts held the partner,
so Q texts were inside its fit set. A+B ruled DELTA: a wider fit set that never holds the partner, then a held-out
check on the partner.

**D1. The wider fit set (fixed now).** For part P of a w0 pair (P, R):
- w0 contexts: r3 pin 1's 36 texts (every served cap4 w0 id other than P and R, all 4 items, served order).
- w1 contexts: the served cap4 w1 texts in served order (11 ids x 4 = 44 texts), keeping only texts that share
  NO WORD with P or R, and taking the first **28** of those. Measured before any fit: 29 or 30 such texts exist
  for every part, so 28 is the same for all 10 parts. Disclosed: w1 uses the same 44 words as w0 in other
  pairings, so a text-level check alone would let partner words into the fit set. The word-level exclusion is
  stricter than the ruling asked.
- Total 64 contexts. Each gives "t c" and "c t" for every item t of P: 128 fire texts per item unit. The silent
  set is P's other three items in the same 64 contexts, both positions, plus the 64 contexts alone, plus "".
- Exact checks, refusing before any fit: no fit text contains any word of R. That rules out every R text and
  every Q text. No fit text is an R text or a Q text, checked as exact strings too.
- LP and exact read as r3 (window 12, weights in [-1, 1], margin in [0, 1], fire at window end, silent at every
  step). A unit whose LP has zero margin, or whose exact read misses any fit text, refuses the part.

**D2. Held-out check (run once, construction only, no seed).** For each of the 5 w0 pairs and each part, on the
partner contexts the fit never saw:
- Fire, per unit: the unit's item with each of R's 4 items, at the part's Q position. Part-first units read
  "t r" and part-last units read "r t". 4 texts per unit.
- Silent, per unit: P's other 3 items with R's 4 items at the same position (12 texts), and R's items alone
  (4 texts).
- Reported per unit: part position (first or last), fire count out of 4, silent count out of 16.
- Beside it, per pair: the union certificate on Q with band_margin (proofs 1, 2 in band, 3, 4, 6 as r3), and the
  verdict.

**D3. Outcome, written now.**
- **Union SEPARABLE in band on held-out, for a pair:** that pair's item form proceeds. It is reported under the
  narrowed C1 label **"REUSES EARLIER GROWN UNITS (item form)"**, never "combines".
- **Union CAPACITY:** the item form is refused for this family. Finding: **"part units do not carry to unseen
  contexts at this fit, under the frozen code"**. Units that fire on held-out but leave the union CAPACITY are
  reported, not credited.
- **Union SEPARABLE only with box contact (not in band), or no band read:** refused by proof 2 as in r3 red 7. The
  same finding wording applies, with "box only" added.
- Mixed pairs: each pair is served or refused on its own. Refused counts are reported.
- **Fallback after a DELTA failure (A+B 20:00Z): (c) two-read.** Q's parts are presented as two separate reads
  and the brain combines the two answer drives into Q's answer. Label: **"COMBINES EARLIER ANSWERS (parts
  presented separately)"**, never plain "combines earlier solutions". Under (c) the harness supplies the
  decomposition. The brain's share is combining the parts' answers, not finding the parts inside Q.
  (d) linked units stays the C2 route only where the parts' units fire in Q. A's general-fallback position for
  (d) was not adopted, and is recorded here.
- The three PIN1 strict xfails on PR 44 stay until the held-out check reads. They then become reds for whichever
  D3 branch the read selects, in their own commit.

**D4. Family-level rule (A+B 20:02Z), written before any fit.**
- **M = 3 of the 5 w0 AND pairs** must read SEPARABLE in band on held-out for the item form to proceed. Why 3:
  (i) the form must hold on most of the family, not on an exception, so M is a majority of 5. (ii) A judged C1 read
  needs at least 3 distinct Q targets: with fewer, a seed-level result is a claim about one or two Q texts, and
  per-target spread cannot be read. With 3 targets, the r0 first guess of 24 seeds gives 8 seeds per target.
  (iii) Distractors do not constrain M: N = 6, m = 2 needs 4 distractors per stream, drawn from the 9 served w0 ids
  outside the pair, whatever M is.
- Fewer than M pass: the item form is refused with the D3 finding, even if some pairs pass. Passing pairs are
  reported, not served. 0 of 5 is refused the same way. Fallback (c) follows.
- If the form proceeds, only the passing pairs are served. The count is reported as k of 5. A judged C1 read states
  its N (pairs and seeds), and P1 sizing uses only the passing pairs.
- No pair is re-fitted or swapped after the held-out read.
- D2's per-unit fire and silent counts are report-only. The decision per pair is the union certificate.

## Dated amendment 2 DRAFT r1 (2026-12-06 ~20:25Z): form (c) two-read, text only, nothing built or run

r1 = r0 (PR 28 2a38b03e) plus A+B round 1 (20:18Z, CONFIRM WITH CHANGES), folded as C-7 to C-16 below; where
r1 and r0 differ, r1 governs. NO BUILD until G3 answers C-15.

Follows the signed DELTA result (ITEM FORM REFUSED, PR 28 4b63ddb3) and A+B's 20:00Z/20:09Z rulings. Label, the
only one this form may earn: **"COMBINES EARLIER ANSWERS (parts presented separately)"**. The harness supplies the
decomposition. The brain's share is combining the parts' answers into Q's answer, not finding the parts inside Q.

**C-1. The brain-internal signal that carries each part's answer across turns (B, fold 3).** The grown return port
(`growth/grown_code.GrownReturnPort`, PR 23, in PR 44 since the merges): when the readout answers an event, the
SELECTED label neuron's post spike is the packet (source = that label, time) (`apply`: "actual selected readout post
spike required"). Each return row from that source to a grown target puts an arrival at spike + delay into
`pending`. On every later event of the same episode, `context()` hands those arrivals to the targets as afferents,
into the same PSP and latency functions the frozen input uses. `reset_context()` clears them at the episode
boundary. Return weights are plastic under the port's own R-STDP rule with a third factor. So a part's answer
reaches Q only as the label the brain itself chose, carried as a timed spike into grown units. No text, no
expected label (the port takes none: "No expected-answer label is accepted by this input").

**C-2. The episode.** One posed episode per Q item: event 1 reads part A's item, event 2 reads part B's item (both
`read`, the parts' own old labels, nothing taught), event 3 is Q's probe with a FIXED cue text identical on every Q
item (so Q's own input carries no part information; any Q answer must come through the returned answers). Q uses
the NEW labels. Q's grown units have return afferents from the old answer labels (sources GREET, GOAL).

**C-3. Why C1 needs one unit and C2 two (construction).** With the cue fixed, Q's unit sees only arrivals. AND of
the two answers = "two GOAL arrivals": one threshold unit between one and two summed GOAL PSPs (order-free if the
two arrivals' PSPs at the probe are close; see C-6). XOR = "exactly one": two units. Both are proved per id by the
certificate on the arrival keys before data, as r3's proofs:
- proof 1: the fixed cue alone (no arrivals, `neutered=True`) reads identical inputs under different labels = DATA
  (no Q solution without the parts);
- proof 2: correct parts' packets + Q's planted unit(s): SEPARABLE in band;
- proof 3: drop either part's event (one packet): CAPACITY;
- proof 4: no Q item is a taught text (the cue is never taught with a label);
- proof 5: planted return weights and outputs, |out| <= w_max (A+B 19:45Z), read every Q item right;
- proof 6: sham = two reads of non-part problems from the same world: CAPACITY.

**C-4. Reds (written now).**
- **Answer-dependence red (B):** scramble the parts' label rows (each part answers wrong on every item). Q must
  fail. If Q still solves, the result falls back to "REUSES EARLIER GROWN UNITS" and never to "combines".
- Return cut: the same episodes with `neutered=True` on event 3: Q must fail.
- Order red: swap the part events' order; Q's answer must not change for AND (order-free by construction).
- Sham red: proof 6 run in the learner (SHAM-CARRIED arm).

**C-5. Arms, co-primaries, labels:** r2/r3 unchanged (CARRIED, FRESH, SHAM-CARRIED, PARTIAL, PLANTED; four
co-primaries; C1 tie rule at 0 units; zero loss via the posed fork with every earlier problem held), except the
label above and that PARTIAL drops one part's EVENT.

**C-6. Open, to settle before any build (named, not assumed):**
1. Port scope: whether the Q problem's actor can hold return rows whose sources are the readout labels the PARTS'
   reads selected, when parts and Q are different posed problems (the multi-problem port design PR 30, `wiring=`
   hook, owned by G3). If the reader is not shared across the three events, C-1 does not hold.
2. Timing: arrivals decay with (probe time - arrival time). The two parts' arrivals reach the probe at different
   ages, so "order-free" needs the delays and the event clock pinned. Check before the AND proof.
3. Packet source on a wrong-but-firing read: the packet is whatever the readout selected, so the parts' accuracy
   bounds Q's. Report the parts' read accuracy beside every Q result.
4. Gate 10 (posed certificate, `diagnose_posed`) must read the arrival keys. Not checked yet.

**r1 folds (A+B 20:18Z).**

**C-7. One judged read unit (A).** Events 1-3 are ONE judged unit with its own read version (read_v 3, owed):
cold-clear (the r2 judged cold read) at the episode start only, NO clear between events, restore after event 3.
A cold read per event (read_v 2) would wipe the packets before event 3. Reds: a planted part answer packet at event
1 arrives at event 3; a cold clear inserted between events 2 and 3 delivers nothing (Q falls to the cue-only read).

**C-8. Parts read as held (B, HIGH).** Return rows may target ONLY Q's own grown units, never a unit in a solved
part's freeze set or read path. Red: the event 1 and event 2 answers and fire sets are byte-equal to each part's
cold held read, in both event orders.

**C-9. Answer-following red (B, HIGH).** Keep the item texts; flip only the parts' SELECTED labels (the packets'
sources). Pre-written: Q must answer the rule's value on the flipped answers (for AND, the AND of the flips). If Q
still answers the true value, the label falls back to "REUSES EARLIER GROWN UNITS". (This sits beside C-4's
scrambled-rows red; both must pass.)

**C-10. Oracle control (A).** Inject the TRUE part answers as packets (no part read). Q accuracy under the oracle is
reported beside every result.

**C-11. Precondition (B).** A Q item counts only if both part reads match their held answers; otherwise that item
is an instrument fault. Reported: the end-to-end score and the conditional score (items with both parts right).
Any part miss is a finding, reported by part and item.

**C-12. Leak check in the learner (B).** With the return cut (`neutered=True`), the frozen drive into Q's units at
event 3 is byte-identical across all Q items (the cue carries nothing). Any difference refuses the run.

**C-13. Order-free by proof (A+B union).** The event clock, the gap between events and the return delays are pinned
before data (values written into the build's criteria, never tuned after). Proof 2 must read SEPARABLE in band on
the item set holding BOTH orders of every Q item under the same label (B). Proof 5's planted in-band witness must
read AND in both orders (A). No in-band witness under the pinned timing = the form is REFUSED for this family,
never a tuning knob. (C-4's order red stays as the learner-side check.)

**C-14. Retention (A, B).** Parts are held under the posed fork on every Q trial (r2 red 9), and chat deposits stay
masked off the parts. The mechanism that covers this path is named in the build's criteria (expected: the posed
fork's held digest per earlier problem plus `_g9_neuron_mask` on the parts' label rows; to be verified in code, not
assumed). Return plasticity changes only rows into Q's targets (C-8). The zero-loss check covers every earlier
problem's held digest, not only the parts'.

**C-15. Growth path and gate 10 (A; B load-bearing).** Two facts asked of G3 (via the coordinator): (i) does the
grower's candidate draw see arrival keys (return afferents) when it proposes Q's units; (ii) does
`diagnose_posed` read arrival keys. If either is no, the BUILD IS BLOCKED (C2's grow-only-if-needed cannot be
tested on this form); it is not left as a report-only gap.

**C-16. Lows (B).** Proof 6: the sham parts' answers are independent of Q's label on the item set, so it reads "not
SEPARABLE" (CAPACITY or DATA), stated per id. Return fan-in (sources per Q target) is pinned per actor before data.

## Dated line 2026-12-06 ~20:30Z: amendment 2 BLOCKED by C-15 (G3's facts, PR 23 750a04c1); options

**Facts (G3, from code, relayed 20:19Z).** Each posed problem is its own actor with its own reader and its own
episode view (pending, pre, post, clock); only the learned return rows and weights are shared on a population. A
packet is the actor's own answer and lands only in that actor's pending. So A's answer never reaches Q's view: one
episode cannot span A, B and Q. `diagnose_posed` reads only percept and pool keys (`posed_keys` passes
neutered=True), and a read_v 2 judged read clears pending, pre and post. Timing: an order-free AND needs
w < theta' <= w(1 + e^(-L/tau)) with L >= t_post + delay + 1; at t_post 64 and tau 8 the window is about 3e-4 of
theta. Return weights are learned by R-STDP. By C-15 the build is blocked.

**Options.**
- **(alpha) Cross-problem packet route.** Route a part actor's packet into Q's actor view, under a shared clock (the
  interleaved-clock line already owed), with problem-keyed sources, a ruling-H amendment (a judged read unit
  spanning three actors' events, C-7's read_v 3), and `diagnose_posed` plus the grower's candidate draw reading
  arrival keys. Cost: G3's code (posed_problem, grown_code: not mine to author), a port factory change (problem-keyed
  sources change restore compatibility), a ruling amendment, and new reds at each site. Risk: the timing window
  above. At today's t_post and tau an order-free in-band witness may not exist, and C-13 then refuses the form after
  all that build. A cheap gate comes first: compute, on paper and on the planted witness only, whether any pinned
  (t_post, delay, gap) gives an in-band order-free AND witness with margin above LP tolerance.
- **(beta) Parts inside Q's actor.** Rejected. Q's actor has its own reader, untaught on the parts, so its answers
  on the parts would be new learning, not earlier solutions. It reuses nothing, so it cannot earn even the (c)
  label.
- **(gamma) Pause (c): rung C reported "blocked on routing".** Finding, as worded for A+B: "On the engine as built,
  one problem's answer cannot reach another problem's read: each posed problem has its own reader and episode
  view, and arrivals never cross. Earlier knowledge can reach a new problem only through shared grown units, and on
  this family under the frozen recency code that item form was refused (1 of 5)."
- **(epsilon) Re-test the item form under the readout-encoding row's code (PR 46) when that code is adopted.**
  This is the existing DELTA instrument with no new routing. The DELTA finding is about the frozen recency rank code
  (part-first units at ranks 2-3), so a code change is the one thing that could move it. Cost: one held-out read
  under the new code, with criteria written first. It depends on PR 46's adoption, not on routing.

**Recommendation: (gamma) now, plus (epsilon) queued, plus (alpha)'s timing gate only.**
- Report rung C as blocked on routing with the finding above.
- Keep the selection row's S0 logging replay moving. It does not depend on (c), and it is the critical path for
  "pick the neuron sets" (A+B's order: the selection row comes before multi-problem carry).
- Queue (epsilon) behind PR 46's adoption.
- Run only (alpha)'s cheap timing gate (planted witness, no build) before anyone designs the route. If no pinned
  timing gives an in-band order-free witness, (alpha) is dead at today's port semantics and should not be built.
  If one exists, (alpha) becomes G3's design row with the costs listed.
- (beta) is rejected.

**B's folds on r1 (20:20Z), carried into whichever option survives.**
- C-4's scrambled-rows red is DROPPED. When the parts' true answers differ, the AND of the flips equals the true
  AND, so that red could refuse a correct result. C-9's pre-written flipped-value check governs. C-8's byte-equal
  red applies only to the unflipped runs.
- C-10's oracle uses a test-only injection path, with the same source label ids and timing as a real selection. A
  red shows the injection path cannot be reached from the judged arms.

## Dated line 2026-12-06 ~20:35Z: A+B ruling on the options (20:21Z), folded

**Rung C state: BLOCKED ON ROUTING (2026-12-06).** Not "NOT MET". Owed rows: (alpha) timing gate (below, mine);
(alpha) route design row (G3's, only if the gate passes); (epsilon) re-test under PR 46's code (queued);
selection row S0 (running).

**(gamma) finding, final wording.** "On the engine as built, under today's port semantics, one problem's answer
cannot reach another problem's read: each posed problem has its own reader and episode view, and arrivals never
cross. This is how the engine is built (a per-problem reader and episode view), not a failed test. Earlier
knowledge can reach a new problem only through shared grown units, and that item form was refused on this family,
at this size, under the frozen recency code (1 of 5 against M = 3). Luan's composition goal is not met and is not
shown impossible; it waits on a routing design or on the item form passing under a new code."

**(beta), added line.** Q's reader could reach the parts' grown units only through shared units, which is the
refused item form.

**(epsilon) plan line.** It runs when PR 46's code is adopted, as a NEW test, not a re-read. It uses the same DELTA
instrument, the same pairs and M = 3, with M restated by dated line before data. Fresh seeds are used wherever the
instrument draws any (today it draws none: construction on the proof incumbent). The signed 1 of 5 is carried as
prior evidence and cannot be reopened. If PR 46's code is not adopted by 2026-12-31, the line returns to the
reviewers.

## (alpha) timing gate: FROZEN before any read (2026-12-06 ~20:40Z). Planted witness only, no build, no live change

**Question.** Under a hypothetical shared clock (the route alpha would add), is there a planted Q unit whose return
weights, within the band, read AND of the two parts' answers in both arrival orders, with a margin above a pinned
floor, and robust to a +/-1 tick shift on each arrival?

**Timing model, from code (PR 23 750a04c1; G3's facts 20:19Z).** Event k starts at clock C_k. Its packet is
emitted at C_k + t_post (`posed_problem` ~1698) and arrives at C_k + t_post + delay. The event ends at
E_k = C_k + max(t_post + delay, window) + 1 (`posed_problem` ~1702). The next event starts at the actor clock (gap 0
in today's code). Events A, B, Q run on one clock in that order. So, with E = max(t_post + delay, window) + 1 + gap,
the arrivals relative to Q's start sit at a_A = t_post + delay - 2E and a_B = t_post + delay - E. At Q step t
(1..window) an arrival adds w x exp(-(t - a)/tau) (`grown_code._drive`). tau = 8, window = 12.

**Planted unit.** No frozen input (w_in = 0), so the cue carries nothing (C-12). Sources are label strings (G3), so
there is ONE row per source: weight w_G from GOAL and w_R from GREET, the same row for both parts, with one delay.
|w_G|, |w_R| <= w_max = 4.0 (in band). Threshold theta is free. Cases (A answer, B answer): (G,G) must fire, and
(G,R), (R,G), (R,R) must stay silent. The two mixed cases are the two arrival orders.

**LP per cell.** Maximise m subject to:
- fire: drive_GG(1) >= theta + m (the arrivals are in the past, so the earliest step is the strongest when the
  fired case is excitatory);
- silent: drive_X(t) <= theta - m for X in {GR, RG, RR} and every t in 1..12.
**Robust variant:** the same LP with the constraints repeated for every shift of (a_A, a_B) in {-1, 0, +1}^2.

**Grid (finite, from code bounds).**
- t_post in {13, 16, 24, 32, 48, 64}: 13 = window + 1, the code's lower bound (t_post_g > window); 64 = n_in, the
  posed reader's default (G3).
- delay in {0, 1, 2, 4, 8}: an int >= 0 (`grown_code` row check).
- gap in {0, 4}: 0 is today's code. 4 is reported only as "needs a clock change"; a gap only lengthens the
  separation.
- 60 cells. Every cell is reported: m, normalised m / (w_max x 1), w_G, w_R, theta, exact-tick and robust results.

**Pass rule (pinned).** A cell passes only if the ROBUST LP's normalised margin is >= 0.031 / 4.0 = 0.00775. That
is one maximum measured deposit (|0.031|, the PC-A why-look), so a single deposit cannot flip the read. Results:
- Passes exact-tick but fails robust: "fragile at today's port semantics".
- A witness that needs |w| > w_max: "box only", a finding, not a pass.
- No passing cell at gap 0: **alpha is dead at today's port semantics** (finding).
- Passing cells exist only at t_post below 64: reported as "needs a reader t_post change", which is itself a
  ruling-level change, never a tuning knob.
- A passing cell at the code's values: alpha goes to G3 as a design row, with a scale line, a
  restore-compatibility line, the ruling-H amendment, and the return-weights retention answer (G3's owed line
  fe7020af).

Read once, construction only, after A+B confirm this text. Rows go to `g10-composition-alpha-gate/grid.json`.

**(alpha) gate, A+B changes (20:32Z), folded before the single read.** These govern where they differ from the
frozen text above.
- **Q's event boundary (A).** A read_v 2 judged read clears pending, pre and post at each event start, so tails
  from before Q's start do not survive. Two delivery forms are frozen, and both are read:
  - **(i) buffered delivery**, the form alpha would build. The route holds each part's packet and delivers it
    INSIDE Q's window, at offsets a_A, a_B in 1..12 chosen by the route. Under (i), t_post, delay and gap do not
    enter: the route re-times the packets. So (i)'s grid is the offsets: every ordered pair (a_A, a_B) in
    {1..12} x {1..12}, 144 cells, all reported. That covers both arrival orders and equal ticks. Disclosed: this
    replaces the 60 timing cells for (i), because those parameters have no effect under buffered delivery.
    An arrival at offset a acts at steps t > a.
  - **(ii) no clear at event start**: the frozen 60-cell timing model above, labelled **"needs a reader-reset
    change (ruling-level)"**, never "today's port semantics".
- **Silent cases (B; covers A's rest line).** Besides (G,R), (R,G), (R,R): no arrival, A's packet only (G or R)
  and B's packet only (G or R) must each stay silent: drive <= theta - m at every step 1..12. Fire: (G,G) reaches
  theta + m at some step. The LP takes the step just after the later arrival; for (ii), step 1.
- **theta is pinned, not free:** theta = 1.0, the grower's fixed admission threshold (`growth_campaign.TRAIN`
  "threshold": 1.0, line 343; `growth_loop` line 1573 `trace_train(..., 1.0, 12, 8.0, ...)`). `grown_code._check_unit`
  admits any finite threshold, so 1.0 is the value the grower actually uses. The LP variables are w_G, w_R and m.
- **One line (B):** separate GOAL and GREET row delays cannot separate A from B in time (both parts' GOAL packets
  ride the same GOAL row), so per-source delays are left out.
- **Prediction recorded before the read (A and B, not a result):** dead at gap 0; passes, if any, only at t_post
  13-16, labelled "needs a reader t_post change". The pass bar stays 0.031 / 4.0.
- The robust (+/-1 tick per arrival) variant applies to both forms. Under (i) a shift that leaves 1..12 is not
  taken.

**(alpha) gate, A+B lines (20:37Z), added before the single read.**
- **(1) Scope of a form (i) pass (A).** A pass under (i) holds only at the offsets that passed. If alpha goes to G3,
  its design row pins a delivery offset inside the passing set and keeps the +/-1 margin.
- **(2) The recorded prediction covers form (ii) only (B).** B predicts that form (i) passes: two GOAL arrivals at
  close offsets sum past theta while one does not. So a pass under (i) shows only that the port's arithmetic
  allows an AND witness once packets are re-timed. It does not show that the learner finds that witness. If (i)
  passes, alpha's G3 row must carry a learnability check (R-STDP on the return weights reaching the witness on
  fixture seeds) before any claim.
- **(3) Shift count per passing cell (B).** For each passing cell under (i), the result reports how many +/-1 shifts
  it was checked on (`n_shifts`, out of 9). Shifts that leave 1..12 are dropped.

## Dated amendment 3 r1 (2026-12-21): selector accuracy, growth-efficiency curve, router design line. PRE-DATA, text only. amendment 3 r1 (2026-12-21): lenses A+B CONFIRM WITH FOLDS, folded

Source: research weigh /mnt/project-files/g10/research-weigh/G10-RESEARCH-WEIGH-1221.md sec 1, 2 and 4 (items 3-4).
Nothing here is built, run, seeded or counted. Every line below is REPORT-ONLY: no arm, no primary, no alpha, no
seeds, no stop. Section 5's co-primaries 1-4 are unchanged.

**(b1) Selector accuracy (reported beside, never tested).**
- Ground truth = the generator's DECLARED recipe, never the band certificate (a certificate-scored ROC is 1.0 by
  construction): per id, parts vs distractors from `composition_family.proofs` (proofs 1-6), and C1 / C2 / FRESH as
  the grow / no-grow truth.
- Parts' units = carried units whose ledger `problem_id` ∈ {a, b} of a SERVED `proofs` verdict; distractors' units =
  all other carried units. *(fold 2)*
- (ii) is an instrument-consistency check on testbed rows; it is informative only where growth is not
  certificate-driven (the served path). *(fold 6)*
- Until rung C has a served binding, b1 and b2 use s2a's raw-contribution form on the testbed, and the routing-record
  columns print NOT MEASURABLE. *(fold 11)*
- C2 rows print NOT MEASURABLE (linked) by construction; b1 reads C1 only. *(fold 5)*
- Selected = a unit in the CARRIED part of `routing_used`'s `used` (`touch` ⊆ `path` ⊆ units that crossed, so it already
  fired). *(fold 1)*
- Fields that feed it, from the E5.10 routing record (receipt field `routing`, schema `g10.routing.v1`, draft PR 138):
  per solve-window read `touch` (the units named used), `path` and `crossed`; the scorer's `used` (union of `touch`
  over the solve window, split CARRIED / IN-SITTING); top-level `units_present` and `units_admitted` (the grow call:
  `units_admitted` > 0 = grew).
- Printed: (i) |used.carried ∩ parts' units| / |used.carried|; every part contributes = each part has ≥1 unit in
  used.carried *(fold 3)*; (ii) the grow-decision table against C1/C2/FRESH. A ROC is printed only for a scored
  challenger (a challenger registered by a later amendment), from its continuous score. *(fold 7)*
- NOT MEASURABLE wherever the routing record is (prereg N41 item 2: missing or malformed `routing`, `joint_only`,
  `joint_residual`, `joint_cancel`, `baseline_mismatch`, `composite`, `no_capture`, non-empty `linked`, unsolved) and
  `no reused unit named`, which prints as its own count (on CARRIED it may be a selector miss, not missing data)
  *(fold 4)*. It then prints NOT MEASURABLE with the reason, never a number.
- Red (into red 6): the grow-always variant admits >0 on a planted SEEN problem; rows carrying `units_admitted_basis`
  (T6b NOT SHOWN) make this red, (ii) and b2 NOT READABLE. *(fold 8)*

**(b2) Growth-efficiency curve (reported beside, never tested; descriptive only).**
- Curve = units admitted per newly solved problem along the stream (`units_admitted` per sitting, joined to the
  scorer's solved mark), plotted per arm: CARRIED beside rung 1 AMNESIC rows only where already run on the same seed and stream, else NOT
  RUN (no sitting added); SHAM-CARRIED's pre-Q totals are yoked, so only the per-problem shape and the Q row are
  compared *(fold 9)*. A falling curve on
  CARRIED alone is confounded by problem difficulty and by the compute guard's units-admitted margin (G10 s14b), so it
  is never read alone.
- Beside it: the forward-transfer normalised area (AUC - AUC_ref)/(1 - AUC_ref) against FRESH (a small helper, owed). AUC = Q's accuracy versus presentations, over B, scaled to [0, 1]; AUC_ref =
  FRESH, paired by seed; NOT MEASURABLE if AUC_ref = 1. *(fold 10)*
- Flat or rising growth is the label "not compounding", not a red and not a stop. Sharing amounts are never a pass.
- Units named reused by the routing record (CARRIED part of `used`) are printed beside the curve; where the record is
  NOT MEASURABLE, that column prints NOT MEASURABLE.

**(a) Router: a DESIGN LINE only. NOT built, NOT counted, no seeds.**
- Form: greedy union of stored sets, ranked by each set's contribution to Q's margin (not by entropy: Q uses new
  labels, so a stored set's entropy on Q says nothing), added one at a time, stopped by the band certificate (the
  first union that is SEPARABLE in band; s2a's rule). Grow only if no union certifies.
- Control: ROUTER-SHAM, a random union of the same size and order length with the same certificate stop.
- Entropy only as the s7 scale pre-filter, judged by agreement with the certificate (a TOST margin pinned before data).
- **(Superseded 2026-12-23 by amendment 4, section 4.2.)** BLOCKED on: (1) a non-floor control (G3 unit-source row, PR 58; S1's control read 0/64); (2) several carried sets on
  one learner (s8 item 2; one composite per ledger today). Also needs the Q reader to use the composite unit. It is
  registered as an arm only by a later dated amendment after both blockers clear, with its own A+B round.

**Dates.** `composition_family`'s dormancy row reads "RETIRE CONDITION: rung C's gates open or 2026-12-31"
(`gates/dormancy_gate.py:1357` on main); rung C's (epsilon) line also returns to A+B on 2026-12-31. Both need a ruling
before the 31st (renew with this amendment as the consumer, or retire). Renewal: draft PR 144 (into main, 1464549cf,
retire date 2027-01-31), lands via the test-selection battery.

**Ladder L13 pointer (dated note, 2026-12-21).** The engine test ladder's row 13 ("MISSING: no test defined",
`engine-test-ladder-DESIGN-1215.md` row 13, design PR 106 branch) is G10 rung 3: TWO-LEVEL vs LOOP and CHOOSER-SHAM
(G10 s1, s3, s3a, s5 row 3; arms coded in `instruments/g10_arms.py`), status "BUILT on fixture, no read; rung 3 pilot
owed; gated by L11". The 3-generation slope is REPORTED BESIDE only (a new primary after the pilot-protocol freeze
would change s5). The ladder file is on another thread's branch and is not edited here.

### Dated line, 2026-12-28: T147's reader is the exam's own rows; rung C is closed; the (epsilon) line is closed (A 19:06Z, B 19:06Z)
Nothing was run for this line, and no real row has been read.
- **b1 and b2 are read from the rows of G10's exam** (amendment 5), by `picks_and_cost.py` beside `exam.py` in `pick-exam-1228`. The E5.10 routing record is no longer their source, although T147's own words name it. b1's truth is the plan's: which of the five sets solves the new problem.
- **The forward transfer area of b2 is dropped.** The exam keeps no curve of accuracy against lessons; the report prints "not measured". A later wish for it needs a new text.
- **The label "not compounding"** is printed for each new problem by itself, unless PICK spent fewer units in more than half of the pairs that both PICK and FRESH solved; with no such pair it says "not measured". Only the uncovered problem speaks about growing getting cheaper. The five earlier sets' units were paid for before, so "fewer" is about the new problem and not about the whole brain.
- **T147 is ticked** when the reader's tests are green on made-up rows and it is on main with the exam's program. The tick then says that no real row was read yet. A row that grew although an old set solves the problem must show there as "grew", never as a right pick.
- **Rung C is closed.** It was blocked on routing since 2026-12-06. `pairs_group` came after it and joins two old **answers**; rung C's unit was to join two old problems' **units**. That second idea was never tested.
- **`composition_family` goes out with its tests in the commit that ticks T147**, with its name in `snn_data_lake/__init__.py`, its self-check entry and its row in `dormancy_gate`. `test_dormancy_expiry` gets another example, not fewer checks; the module count and the list in `test_grown_output_band` move with it. The evidence files stay. Main at 0b5926467 holds the module; the commit that removes it names the last one that does.
- **The (epsilon) line** (the item form tested again once PR 46's code is adopted, back to A and B by 2026-12-31) **is closed as "not tested again", never as "refuted".**
- **If tests can't run before 2027-01-31,** the task stays open, with the new date 2027-02-28, and then returns to A and B.

## Dated amendment 4 r8 (2026-12-24): the brain tries the neuron sets it already has, and grows only if they fail. PRE-DATA, text only

For reviewers A and B. Nothing here is built, run, seeded or counted, and no arm is registered. Owner: thread "Build a larger G10
problem set". Both signed r5 (Q's exam has 128 texts, not 64) and r6 (1c13894bb, the recount of section 4.6). r7 writes in the two bars of part 2 that both agreed on 2026-12-24 (section 4.5), with their conditions. r8 adds A's one point on the GIVEN arm. Section 4.11 lists each point. It replaces amendment 3's BLOCKED paragraph under (a), and is the exam for
the selection row's step S2. **For this exam only, section 2a's rule (the certificate decides growth) is replaced by the exam below.** Code facts were read at batch 6's head 6235a95f4.

**The ask (Luan, 2026-12-06, in full):** "So it can pick its collection of neurons, with every loop the neuron count grows, the brain
should be able to pick the neuron sets that would help solve a new problem set, if the problem cannot be solved with existing neurons then it
will grow more neurons to do so".

| Part of the ask | Tested by |
|---|---|
| A brain with no grown neurons grows only after failing | G3's grow-on-failure row (PR 172) |
| A brain that holds neuron sets picks useful ones | this exam, part 1 |
| It grows only when those sets fail | this exam, part 2 |

### 4.1 Where it stands
- **No evidence yet that the brain picks useful sets, and no code that picks.** S1 read 0 of 64 in every arm, its control included.
- **An offline look says picking can matter** (2026-12-23, exposed seeds 9900-9907, planted sets, no brain taught; exploratory, never citable as a
  counted result). Files: `/mnt/project-files/g10/pick-first-look-1223/`.

| Look, four-word problems, seeds right of 8 | three-way | M1 | U |
|---|---|---|---|
| no grown units | 0 | 0 | 0 |
| the right set alone | 8 | 7 | 7 |
| the five other sets of the home, each alone | 0 | 0 | 0 |
| **all six sets read together, the right one among them** | **0** | **0** | **0** |
| right set ranked first by refits / by margin / by "most active" | 7 / 8 / 0 | 7 / 8 / 0 | 8 / 8 / 0 |

- **The five-word practice (section 4.6) put the right set first every time, and the third family met every bar, with 32 taught groups, on the fourth look.**
- **This table is the second, post hoc home.** On the first, chosen beforehand, the look's own bar was not met: two "wrong" sets that held two of the
  three needed word positions were right on up to 5 of 8. So a family can be built, but the sets must be chosen with care (section 4.6). The uncovered home is not clean yet either: PICK's whole run solved M1 on 2 of 8 and three-way on 1.
- **Reading every set at once did harm, and the cause is crowding.** The right set changes about 23 of the reader's 256 lines per text; all six change about 128. The reader then fits the taught texts from lines
  that have nothing to do with the answer, and is at chance on new ones. Reviewers A and B and this thread each found this. What does not help: another linear fit, 16 times longer training, more taught
  groups, fewer units, a weaker feed. Six times the units of the right kind does no harm. Giving each set its own lines brings back only 2 to 3 of 8.
- **On test homes that crowding is today's wiring:** a later problem reads every unscoped earlier unit, and nothing chooses. The sets here are the largest allowed (135 units each).

### 4.2 What blocks it, and what clears each blocker
**Both parts need all six.** (r0 said part 1 needs only five. Wrong: the starting brain has itself grown for several problems.)

| # | Blocker today | Cleared when | Owner | Date known |
|---|---|---|---|---|
| 1 | **No growth that solves problems often enough.** This exam needs each earlier problem solved, with its check passed and every held-out answer right, on at least **.75** of tries. PR 169's confirmation is sized for .35, so its pass does not clear this. The read must state how many growth budgets a try may use: 135 units take three, one gives 45, and planted 45-unit sets solved 11 of 48 at 16 taught groups and 30 of 48 at 32 with a 64-text exam, and **25 of 48 with the exam's 128 texts** (section 4.6; 48 cases on eight seeds, not independent). So .75 looks out of reach on one budget | a read on fresh seeds puts that rate at .75 or more, with a one-sided 95% lower bound above .60 | G3 | none |
| 2 | **No tested way to say "solved" or "failed".** The four-refit check passed on 1 of 8 three-way forecasts, where 7 of 8 were right. A 64-text exam errs the other way: on uncovered problems most passes after growth were near-misses, 91 to 95 of 96 held-out texts right (section 4.6). So A and B chose 128 texts, which passed its practice on eight exposed seeds (PR 172, row section 10) | PR 172's 128-text exam passes its own test on fresh seeds | G3 | read by 2027-02-28 |
| 3 | **The problems with enough texts cannot share a brain.** `SOLO_HOME` refuses a five-word id beside any other id | five-word problems can share a home, with every earlier answer unchanged | G3 | design r3 written (`g3-five-word-shared-home-DESIGN-1223.md`, PR 172 4ee61f57e). Open until built |
| 4 | **A new problem cannot be wired to a chosen set.** The op that would widen a unit's scope (`unit_scope_grant`) is refused: "not built" | a per-problem choice of sets is built, with section 4.7's tests | design: this thread. Code: agreed with G3, whose files it touches | design to A and B by 2027-01-31 |
| 5 | **CLEARED 2026-12-23, on planted sets only** (section 4.6). It opens the design work of 3 and 4 and nothing else | a family passes section 4.6's practice on exposed seeds | this thread | done |
| 6 | **A second problem may not grow.** Once a first has grown, opening another is refused while BETA is unset. New units that fire on a solved problem's texts are refused too, unless their scope leaves that problem out. **The first budget is also too small:** a problem with more taught texts than its first budget of 52 is refused before it opens. Q has 128, and the earlier problems meet the same limit | one rule covers both the first budget and later growth: BETA set by its own test does not clear the first budget by itself, so G3's budget rule r2 covers both (`g3-one-budget-rule-PROPOSAL-1223.md`, PR 172 4ee61f57e), or A and B sign a flat budget for this exam only, as (o) did for PR 169; and new units are scoped to the problem that grew them | G3 | rule written. Open until tested and built |

- **No run date can be given.** The latest dated piece is blocker 2's read (2027-02-28); the builds for blockers 3, 4 and 6, and blocker 1, have no date.
- **The practice has passed, so the designs of blockers 3 and 4 may go ahead.** Code still waits for A and B to sign each design.
- **The never-forget check does not stop a new problem from reading older units.** It judges newly added units against solved problems, so it bears on blocker 6 only.
- `N40_8_IN_USE` stays False. It governs carry in G10's TRAIN stream; lifting it is neither needed nor asked for here.

### 4.3 The exam
**Start.** Six kinds of earlier problem, one for each kind of set: p or q, xor (the word at one many-word place is odd). "Odd" means one half of that place's six words; six words have ten different even splits (a split and
its opposite count as one). Q's split is drawn first, and neither it nor its opposite is used for an earlier problem. Each seed's order of kinds and splits is fixed before anything is taught.
- The kinds are posed in turn, each growing its own set. A kind that fails is posed again with another split, until all six are solved (check passed and every held-out answer right) or ten tries are used.
- The six solving sets are the start and the only sets to choose from. They may differ in size. Units of failed tries stay in the brain and are listed.
- The brain is saved, and every arm and both kinds of new problem start from that copy. A seed without six solved after ten tries is no start: it is listed, and never replaced by choice.
- The table assumes that tries are independent.

| Rate per try | Brains with six solved in ten tries | Chance that 72 claimed seeds give 48 starts |
|---|---|---|
| .35 | .10 | .00 |
| .60 | .63 | .32 |
| .70 | .85 | 1.00 |
| .75 | .92 | 1.00 |

**New problem Q**, with new answer labels. Two kinds, both posed to every start:

| Kind | Built so that |
|---|---|
| covered | p or q, xor (word odd): the set of one of the six is enough; that one is drawn uniformly from the six, whatever its size or age. No units are not enough, and no other single set is |
| uncovered | p xor q xor (word odd), one per many-word place: no units, no single one of the same six sets and no pair is enough |

**Texts.** The family of section 4.6 has 216 word groups of 4 texts, dealt from a stream of its own, with no `future_d`. Q takes 32 groups for its exam, 24 held out, and its taught groups. No earlier problem uses any of these, because a start
is kept only if its earlier problems got their own held-out texts right (A). The earlier problems may share texts among themselves, because each has its own reader and labels. So no Q text was ever taught.

| Q's taught groups | Q takes | Left for the earlier problems | Of those, for teaching, after one shared exam and held-out block of 56 |
|---|---|---|---|
| 16 | 72 | 144 | 88 |
| **32** | **88** | **128** | **72** |
| 64 | 120 | 96 | 40 |

**Q is taught 32 groups,** the size on which the family qualified, and the one PR 172 uses. Each earlier problem is taught 32 groups from the pool of 72 (G3's shared-brain design). Not every shuffle can be dealt this way: 195 of G3's 200 made-up ones and 196 of A's 200 could.
One that cannot is redrawn on its texts alone, before any brain runs, and the redraws are reported.
A shuffle is redrawn when a many-place word is in fewer than 5 of the 72 shared groups. If the swaps still fail on a shuffle that meets this, the build stops and reports it.

**The steps, in order:**

| Step | Q's reader reads |
|---|---|
| 0 | no grown units |
| 1 to 6 | each of the six sets alone, in ranked order |
| 7 | only its new units, none of the six sets |

- Each step gets up to 4 attempts, as in PR 172, each a new fit in a new lesson order on a scratch copy.
- An attempt passes when every answer on Q's exam (128 texts, labelled, never taught) is right.
- The first pass ends the run: that step's set becomes Q's set. **Growth is allowed only after steps 0 to 6 have failed all 28 attempts.**
- **The best two sets together are not a step any more.** A and B's rule: that step stays only if the practice finds a pair that passes on 7 of 8 seeds a problem that neither of its sets solves. The third family has none: no pair passed on an uncovered problem. (On one covered problem and seed, P1 + Q1 passed with 95 of 96 held out right after P1 alone had failed four times.)
- The claim is only ever "each set alone failed four times". Two or more sets together might still have worked.
- All six together is not a step: it failed with the answer inside it, so its failure says nothing about the existing neurons. It stays in the report-only ALL arm.
- **Step 7 reads the new units alone**, because old sets beside them do harm. "New units plus the best earlier set" is reported beside it and decides nothing.
- **For a much larger brain**, "each set alone" needs a cap: the first k by rank. Nothing here says what k is.

**Ranking (A and B ruled: refits).**
- Each quarter of Q's taught texts is held out in turn, by whole word groups. The score is the number of right answers on the held-out quarters. The margin only breaks ties.
- Every set gets the same quarters and lesson orders, and every word in a held-out quarter must also be taught in the other three.
- The margin is printed beside it. The ranking never sees the exam or the held-out texts.
- **Cost:** six sets take 24 refits, on top of up to 28 attempts. Fine for six sets; it will not scale to a large brain. The cost is reported.
- B's condition: the practice may overturn this only if refits put the right set first on fewer seeds than the margin does. In section 4.6's practice they tied, 168 of 168 each, so refits stay.

**Truth** is Q's 96 held-out texts, read after the decision is recorded. **Solved means the exam was passed and all 96 are right.** The brain never sees them. All 96 right is not enough alone: in PR 172's practice two readers had that and still missed 8 and 9 of 128 exam texts.

### 4.4 Arms, on the same saved brains

| Arm | Difference | Shows |
|---|---|---|
| PICK | the steps above | the claim |
| RANDOM-PICK | the sets are taken in a seeded random order | whether the choice matters |
| GIVEN (report-only, covered Q only) | step 1 is given the right set, then the others in PICK's order. An uncovered Q has no right set: reported as not applicable | the best score a picker could reach |
| ALL (report-only) | step 0, then all six sets for 24 attempts, then growth beside all six: as many attempts as PICK | today's wiring |
| FRESH (report-only) | a brain with no earlier sets: step 0, then growth | that the covered kind needed units |

RANDOM-PICK has tried the right set by step 2 on one seed in three. It reads as many sets as PICK, though not always as many units, so units read are reported for every arm.

### 4.5 What is judged
**Which seeds count is fixed before any arm runs:** the first 48 starts, in claimed order. **After that no seed is dropped for anything an arm does.** A crash twice on the same code counts as not
passed. Fewer than 48 starts is INCONCLUSIVE and no seeds are added.

**Part 1, picking (covered kind).** Both are needed:
1. **PICK beats RANDOM-PICK** on seeds solved at step 1 or 2 with all held-out answers right. Paired by seed, exact one-sided test at .05.
2. **PICK solves at step 1 or 2 on at least 24 of the 48.** Otherwise a win over chance could still be a poor picker.

**Part 2, growing only on failure:**
1. **Covered: at least 44 of the 48.** Counted: PICK solves Q, all held-out right, and adds no units. The true rate is then above .81 (one-sided 95%). It leaves room for growth although the right set is there: in the third family's practice
   the right set alone failed all four attempts on 1 of 48 (P1, seed 9905). In the recount at 128 texts it never did, but on 1 of 48 it passed only at the fourth.
2. **Uncovered: at least 46 of the 48.** Counted: PICK passes at none of steps 0 to 6 and then adds units. The true rate is then above .87. It is stricter because a miss means the brain kept a reader and never grew. A seed where an existing set did solve Q counts as
   not passed, on purpose.
3. **Audit:** every added unit has all of its arm's failed exams on record before it: 28 in PICK, RANDOM-PICK, GIVEN (covered only) and ALL, 4 in FRESH. One without them is a FAIL.

**Both parts:** every held-out answer of the six earlier problems is the same before and after, on every seed and arm. One change is a FAIL.

**Part 2 passes only if both bars, the audit and the unchanged earlier answers all hold.** About its bars (A, B):
- **They are fixed now and never lowered.** They come from the claim, not from the practice (47 of 48 and 24 of 24, planted sets of 135 units). Another seed count needs new bars with the same two lower bounds (.819 and .875).
- **What they ask for:** with true rates of .95 (covered) and .98 (uncovered) both pass about 85% of the time (.91 and .93 each, if independent). With .95 for both it is about 52%. So the uncovered rate must really be near .98.
- **Before any fresh seed,** both rates are measured on exposed seeds with sets the brain grew itself. That practice needs its own plan first. The plan states its size, that starts from one seed are not independent, and how the chance of passing both bars is worked out, at the observed rates and
  at their lower bounds. Below .80, the size or the design goes back to A and B. A few clean starts alone do not count as .80.
- **Each covered miss is reported with its reason:** units added although GIVEN solved that seed, units added and GIVEN failed too, a wrong pass, or a crash. All count as misses. Uncovered misses are reported by step.

- **Growing is judged as allowed and done, not as solving Q.** Whether new units then solve Q is reported, because that is G3's claim.
- **Lucky passes,** if mistakes are independent: a reader right on 95% of texts passes the 128-text exam about .1% of the time per attempt, and 4% of the time over 28 attempts (66% with 64 texts). At 98% it is 8% and 89%, so near-misses can still pass. So the uncovered
  problems must be far from solvable. In the recount no single set or pair got more than 110 of 128 exam texts on the three uncovered problems. On p xor q one got 127, so p xor q is never a judged problem. A pass with a wrong held-out answer is never a success, and is counted per step.
- **Simple pickers, reported on every seed:** how often the most active, the largest and the newest set was the right one, and how often PICK chose it.

| Result | Label |
|---|---|
| part 1 passes | "picks a useful earlier set, on this family, among six" |
| part 1 passes, but the most active, largest or newest set is the right one on more than half of the seeds | "picks the set that responds most" (or is largest, or newest) |
| PICK does not beat RANDOM-PICK | "no picking shown" |
| ALL solves as many seeds as PICK | added to either: "no benefit shown over reading every set" |
| part 2 passes | "grew only after each existing set alone failed four times (28 attempts with no units)", with both counts, for example "44 of 48 and 46 of 48" |

**It cannot support:** "combines earlier solutions" (one set is enough here; needing two is a later amendment), "cannot be solved with existing neurons", anything beyond six sets, or
anything about the live brain.

### 4.6 Practice first, on exposed seeds only (9900-9907, and 9040-9047 for the fourth look)
The first three looks still had the pair step, so their whole runs are up to 32 attempts. The fourth has 28.

It decides whether a five-word family qualifies, with planted sets, offline, one new problem at a time. **Bars, on whole runs, for every problem of the home:**

| Bar | On 8 seeds |
|---|---|
| 1. Covered: GIVEN's whole run is solved, held-out all right | at least 7 |
| 2. A whole run on the five wrong sets alone passes the exam | at most 1 |
| 3. Uncovered: no units, any single set or any of the 15 pairs passes in its 4 attempts (stricter than one whole run) | at most 1 |
| 4. "Most active" finds the right set. "Largest" and "newest" get the same bar once sets differ in size and age | at most 4 |

- Every wrong set must respond to Q's texts. The earlier problems must themselves be solvable on held-out texts, so a set may use only one of the three many-word places (held-out pairs of those are not all taught).
- If a line fails, the family is refused and the design returns to A and B. Bars are not moved to fit.
- r1's rule that no wrong set may hold all but one of the needed word places is dropped (B): it would have refused the look's own passing home. The measured bars decide.

**First and second homes, 2026-12-23 (words 2, 2, 8, 8, 3): both refused.** Homes, problems and bars were written before any text was recorded. Files: `/mnt/project-files/g10/five-word-practice-1223/`. A first run was void (my planted
units could not hear a text's first word) and is kept there; its three working sets had been seen before the second run. Exploratory: exposed seeds, planted sets, 135 units each, reader bound under the four-word id.

| Right set (words it uses; combinations) | Bar 1 | Bar 2 | Bar 3 | Bar 4 |
|---|---|---|---|---|
| home A: P1, Q1, P2, Q2 (2 x 8 = 16) | **4, 6, 5, 4** | 0 each | 0 each | 0 each |
| home A: P3, Q3 (2 x 3 = 6) | 8, 8 | 0, 0 | **5, 2** | **6**, 2 |
| home B: PQ1, PQ2 (2 x 2 x 8 = 32) | **0, 0** | 0, 0 | 0, 0 | 0, 0 |
| home B: PQ3 (2 x 2 x 3 = 12) | 8 | 0 | **2** | 0 |

- **Picking worked:** refits and margin each put the right set first in 72 of 72 cases (nine problems on the same eight seeds). PICK solved as many as GIVEN, 43.
- **Bar 1 fails where 135 units are spread over too many word combinations.** At 6 or 12 the set solves 8 of 8; at 16 it gets 93 to 96 of 96 held-out texts; at 32, 82 to 95. Twice or four times the taught texts does not fix it.
- **Bar 3 breaks on two pairs:** PQ + Q3 and PQ + P3, which together hold every word the problem needs. In whole runs those passes had all held-out texts right (6 of 6), so they are real solutions, not luck. The other pairs never passed.
- **The exam lets near-misses through:** of 54 passes with the right set, 11 had at least one held-out text wrong. This bears on blocker 2.
- **New units alone or with the best earlier set beside them:** 45 against 34 of 72 right, which supports growing without them.

**Third family, 2026-12-23 (words 2, 2, 6, 6, 6; A and B signed its words, home and bars first): refused, narrowly.** Files: `/mnt/project-files/g10/five-word-family3-1223/`. Words: ace act; add ape; arc ark art ash axe bag; beg bet big bin bit bow;
cue dam den dig doe dry. The same six sets, P1, Q1, P2, Q2, P3, Q3 (12 combinations each), for covered and uncovered problems, and no stand-in.

| 16 taught groups | P1 | Q1 | P2 | Q2 | P3 | Q3 |
|---|---|---|---|---|---|---|
| Bar 1, solved of 8 (at least 7) | **6** | 8 | 8 | **6** | 7 | 8 |
| Bar 2, wrong sets pass (at most 1) | 0 | 0 | 0 | 0 | 0 | 0 |
| Bar 4, "most active" is right (at most 4) | 3 | 2 | 1 | 0 | 2 | 0 |

- **Bar 3:** 0, 0 and 0 on the three uncovered problems. No single set and no pair ever passed.
- **Every miss is one held-out text of 96.** The right set alone passed the exam on 47 of 48, 43 with every held-out text right and 4 with 95. On the other seed (P1, 9905) it failed all four attempts and the pair P1 + Q1 passed with 95.
- **Picking:** the right set was first in 48 of 48, by refits and by margin.
- **More taught texts help here** (one attempt, right set alone, all held-out right): 43 of 48 at 16 groups, 46 at 32, 48 at 64.
- **45 units, one growth budget, instead of 135:** the right set passed the exam within 4 attempts on 34 of 48, but on only 11 did its first pass also have every held-out text right, against 43 at 135 units.
- **After growth,** new units on 24 combinations had all held-out texts right on 6 of 24, and on 4 of 24 beside the best earlier set.

**Fourth look, 2026-12-23: the third family again with 32 taught groups. It QUALIFIES: every line met.** The size was chosen after the third look. A and B agreed the plan first: one run, a new deal, seeds 9040-9047 (G3's exposed development range),
28 attempts, bars unchanged. Plan, disclosures and two earlier seed blocks that were not used: `PLAN-fourth-look.md` in the same folder.

| 32 taught groups | P1 | Q1 | P2 | Q2 | P3 | Q3 |
|---|---|---|---|---|---|---|
| Bar 1, solved of 8 (at least 7) | 8 | 7 | 8 | 8 | 8 | 8 |
| Bar 2, wrong sets pass (at most 1) | 0 | 0 | 0 | 0 | 0 | 0 |
| Bar 4, "most active" is right (at most 4) | 0 | 3 | 3 | 0 | 1 | 1 |

- **Bar 3:** 0, 0 and 0. No single set and no pair passed on an uncovered problem.
- **Solved with the right set: 47 of 48,** and PICK solved the same 47. The miss is one held-out text of 96. The right set was ranked first in 48 of 48, and never failed all four attempts.
- **45 units:** passed on 44 of 48, and solved (first pass, all held-out right) on 30.
- **After growth on the uncovered problems,** one attempt with the new planted units on each of 24 combinations had all 96 held-out texts right on 7 (range 91 to 96). **The exam does not catch most of the others:** 13 of the 24 passed its 64 texts, and only 3 of those 13 had all 96 right. A's own refit with up to four attempts: 14 of 24 passed, 5 of them right. So a run that grows correctly may still not solve Q, and the brain may call it solved and stop growing. Part 2 does not claim that Q is solved.

**All four looks used a 64-text exam,** so the family qualified on 64 texts. The recount below scores the fourth look at 128.

**Recount, 2026-12-24: the fourth look with a 128-text exam. Bars 1 to 3 are met, so the family stands.** The same eight seeds, units, taught and held-out texts and fits, so it is not a repeat. Only 16 unused word groups per seed were added to the exam.
Bar 1 is again 8, 7, 8, 8, 8, 8. Bars 2 and 3 are 0, as they had to be: every attempt they count had already failed on 64 texts. Plan, checks and outcome: `PLAN-recount-128.md` in the same folder.

| Up to four attempts | Passed / solved, 64 texts | Passed / solved, 128 texts |
|---|---|---|
| 135 units, right set (48) | 48 / 47 | 48 / 47 |
| 45 units, right set (48) | 44 / 30 | 33 / 25 |
| After growth, new units alone (24) | 16 / 4 | 8 / 4 |
| After growth, beside the best earlier set (24) | 18 / 5 | 10 / 5 |

- **A right set more often needs a second attempt:** 43 of 48 passed at the first, 4 at the second, 1 at the fourth (46 and 2 with 64 texts).
- **Wrong passes fall but stay:** for 45 units from 14 to 8, and after growth, new units alone, from 12 to 4. A brain that stops at a pass would still call some unsolved problems done. (A's 14 passed and 5 right at 64 texts, above, used other lesson orders than the 16 and 4 here.)

The practice does not measure cost, or how a family behaves with sets the brain grew itself. All its problems use one odd/even split. A planted set hears every word of its places; a set grown for another split may not, and nothing here tests that.

### 4.7 Tests to write before the build
1. Growth is refused after 27 failed exams, or without a record of all 28.
2. An exam or held-out text that reaches the ranking or the teaching is refused.
3. With step 1's set chosen, Q's reader gets exactly zero from every other set, and still does after a restart.
4. Choosing a set changes no solved reader and no earlier unit, byte for byte.
5. A planted right set ranked first is solved at step 1. A brain that skips to step 7 fails the audit.
6. A Q text that was taught to an earlier problem is refused.
7. A choice of sets is refused on the live home. With the setting off, every record is byte-identical to today's.
8. The list of counted seeds is written before any arm runs, and the read refuses a list that changed or a row that is missing.
9. A planted picker that chooses at random fails part 1.
10. A ranking whose quarters hold out an untaught word, or that uses different quarters for different sets, is refused.
11. After growth, Q's reader gets exactly zero from each of the six earlier sets.
12. An earlier problem that uses Q's split or its opposite is refused, and so is a pick of units from a failed try.

### 4.8 Sample size
**72 seeds claimed, the first 48 starts judged.** 72 is above 69 seeds, so the size goes to the owner before any run (A, B). Assumes the two arms succeed
independently on a seed, and that RANDOM-PICK solves only when it holds the right set. Exact, at 48 seeds:

| PICK solves | Win alone, right set solves .7 / .9 | **Both part 1 results, .7 / .9** |
|---|---|---|
| no better than random | .03 / .03 | .00 / .00 |
| .5 | .81 / .56 | **.53 / .44** |
| .6 | .97 / .87 | **.93 / .85** |
| .7 | 1.00 / .99 | **1.00 / .99** |

So the exam is sized for a picker that solves at least .6. Looks: one. Spending: none. Futility: none. The size is restated after the practice. No seed is claimed by this text.

### 4.9 Open questions
None for A and B on this text beyond r8's one point on GIVEN. Still owed: the plan for the practice with grown sets (section 4.5), the cost, and the restated sample size.

### 4.10 Dates
Blocker 4's design goes to A and B by 2027-01-31, and the row is reviewed the same day, when `composition_family`'s renewal ends. PICK and RANDOM-PICK are registered as arms only by a later
dated amendment, after the blockers clear, with its own A and B round.

### 4.11 What changed

| r8: point | Raised by | Where |
|---|---|---|
| GIVEN runs on the covered kind only, with PICK's order after step 1 | A | 4.4, 4.5 audit |

| r7: point | Raised by | Where |
|---|---|---|
| part 2's bars, 44 and 46 of 48, never lowered; reasons for each miss; practice with grown sets first | B | 4.5 |
| that practice's own plan; the odds of both bars; when part 2 passes and what its label quotes | A | 4.5 |

| r6: point | Raised by | Where |
|---|---|---|
| recount of the fourth look at 128 texts | A, B (needed before blocker 1's rate) | 4.2, 4.5, 4.6, 4.9 |

| r5: point | Raised by | Where |
|---|---|---|
| Q's exam has 128 texts; Q takes 88 groups, the earlier problems 56 and a pool of 72; the redraw rule | A, B (PR 172); A for the rule | 4.2, 4.3, 4.5 |
| solved means the exam passed and all held-out texts right | G3's practice | 4.3 |

| r4: point | Raised by | Where |
|---|---|---|
| fourth look: the family qualifies at 32 taught groups; blocker 5 cleared | A, B (plan) | 4.2, 4.6 |
| Q's taught size is 32 groups | follows from the practice | 4.3 |
| after growth, the exam passes readers that are still wrong | A (ruling on r4) | 4.2, 4.6 |
| blocker 6 names the first-budget floor; blocker 3's date; 4.6's heading | B (ruling on r4); A for the heading | 4.2, 4.6 |

| r3: point | Raised by | Where |
|---|---|---|
| six kinds of earlier problem; a failed kind posed again with another split, ten tries | B, A | 4.3 |
| Q's split drawn first and never used before; failed tries' units listed, not chosen from | A | 4.3, test 12 |
| uncovered problem on the same six sets | B, A | 4.3 |
| Q's own exam and held-out groups; 216 groups | A | 4.3 |
| no pair step, 28 attempts, by the rule fixed before the run | A, B | 4.3, 4.4, 4.5 |
| third family and 45 units | A, B | 4.6 |

| r2: point | Raised by | Where |
|---|---|---|
| each set alone, then the best two, then growth; 32 attempts; all six only in ALL | A, B | 4.3, 4.4, 4.5, tests 1 and 5 |
| after growth Q reads only its new units | A, B | 4.3 last step, test 11 |
| lucky passes at 32 attempts, practised; shares reported | A, B | 4.5, 4.6 |
| five-word practice offline, bars first; no shared-brain code before it passes | A, B | 4.2, 4.6 |
| word-place rule dropped; pairs break uncovered homes | B | 4.6 |
| Q's taught size follows PR 172; cap for a large brain | B | 4.3 |
| cause of the all-six failure | A, B | 4.1 |

| r1: point | Raised by | Where |
|---|---|---|
| counted seeds fixed before any arm, none dropped; GIVEN arm | A, B | 4.4, 4.5, tests 8 and 9 |
| ten posed, first six solved; solve rate and seeds named | A, B | 4.2 row 1, 4.3, 4.8 |
| blocker 6 also blocks part 1 | B | 4.2 |
| wrong sets must respond; simple pickers reported | A, B | 4.5, 4.6 |
| refits by word group, margin breaks ties, cost | A, B | 4.3 |
| limit for a large brain | A | 4.3 |
| offline look before asking G3 | B | 4.1 |
| right set drawn uniformly; ALL gets equal attempts; joint power; shared texts | B | 4.3, 4.4, 4.8 |
| whole-run bars; lucky passes; "no benefit shown"; section 2a replaced | A | 4.6, 4.5, top |
| the ask quoted in full | B | top |

## Dated amendment 5 DRAFT r2 (2026-12-27): five sets, and a new problem that growing can solve. SIGNED AS TEXT by A and B (2026-12-27 00:42Z), not ready before 5.6. PRE-DATA, text only
**Why:** the practice plan's section 5 asks for an amendment, and growth's rules changed since amendment 4. r2 folds the joint answer of A and B (2026-12-27 00:38Z). Nothing is built, claimed or asked of the owner from it while the ten seeds' result is "held". Amendment 4 stands where this names no change. The lower bounds of part 2's bars are not lowered.

### 5.1 The start and the two new problems (replaces the same points of 4.3)
- **The uncovered problem must be one that growing can solve,** as in the owner's words: "then it will grow more neurons to do so". The three-place problem is out: no size up to 216 units solved it (listening document, section 7). What the brain does on it stays a finding of the practice.
- **A start is one saved brain with five of the six kinds solved.** The sixth kind is never posed before.

| New problem | What it is |
|---|---|
| covered | one of the five solved kinds, drawn evenly, on the split no try used: the set of that kind is enough |
| uncovered | the sixth kind, on the same split: no set in the brain was grown for it, and one set grown for it should be enough |

- Each is posed on its own copy of the start, with its own reader and labels.
- **The order of the kinds is fixed per seed before anything is taught, and the last one is the uncovered kind.** A kind that fails is posed again at once with another split. So the sixth is never the one that was hard to grow.
- **Nine tries at most.** Ten splits: nine for tries, one for both new problems. A brain without five solved kinds after nine tries is no start. It is listed.
- **No start for either problem if a unit of the five sets hears exactly the two places of the uncovered one.** Counted from the units before anything is posed. It is listed too.
- Earlier problems use `exam.v2` with 288 texts, `column.v2` and `floor99.v1` (99 units at least, 135 at most). A passed try with a wrong held-out answer is no set, and its kind is posed again (rule of 2026-12-25). A brain can't do that by itself, so the count goes into the result and into every text to the owner.

| Rate per try | Brains with five solved in nine tries | Seeds for a chance of .99 to get 84 starts |
|---|---|---|
| .60 | .73 | 131 |
| .65 | .83 | 113 |
| **.70** | **.90** | **101** |
| .75 | .95 | 94 |
| .80 | .98 | 89 |
| .90 | 1.00 | 85 |

The number claimed is fixed from the practice's rate per try, before the exam's first seed and never after. It assumes that tries are independent.

### 5.2 Steps and attempts (4.3, 4.5 audit, 4.7 test 1 and the labels)
- **Steps 0 to 5:** no units, then each of the five sets alone in ranked order. **Step 6:** its new units alone.
- Every step runs four attempts and passes with 3 of 4 when the fourth is one of them. If only the fourth fails, a fifth runs and must pass. "Solved" is read on the last, kept reader. When the problem grows units of its own, 3 of 4 with the fourth holds, without a fifth attempt.
- **Growth is allowed only after steps 0 to 5 have each run their four or five attempts without a pass:** 24 to 30 attempts. ALL gets as many attempts as PICK had.
- **Lucky passes** (if mistakes are independent): a reader right on 98% of texts passes one attempt 8 times in 100, a step about 1 in 800, one of six steps about 1 in 135. At 99% it is 28, 6 and 29 in 100. But one reader's mistakes repeat, and so do those of new readers on the same set, so lucky passes can be more common than this.

### 5.3 What is judged: 84 starts
| Part | Bar | Lower bound (one-sided 95%) |
|---|---|---|
| 1, picking (covered) | PICK beats RANDOM-PICK in the paired exact test at .05, and solves at step 1 or 2 on **42 of 84** | |
| 2, covered | solved with no new units on **75 of 84** | .820 |
| 2, uncovered | no pass at steps 0 to 5, then units are added, on **79 of 84** | .879 |
| **3, growing solves it (new, judged by itself)** | **the uncovered problem is solved after growing: on its new units alone, passed and 96 of 96 right, on 63 of 84** | .660 |

- **Part 1's label says "among five".** Chance holds the right set by step 2 in 2 of 5. Its power, worked out as in 4.8 (exact, 84 starts, RANDOM-PICK solves only when it holds the right set):

| PICK solves | Win alone, right set solves .7 / .9 | **Both part 1 results, .7 / .9** |
|---|---|---|
| no better than random | .04 / .04 | .00 / .00 |
| .5 | .88 / .52 | **.53 / .40** |
| .6 | .99 / .91 | **.97 / .90** |
| .7 | 1.00 / 1.00 | **1.00 / 1.00** |

- **Part 3 asks for the solve rate of blocker 1, .75.** At a true rate of .75 it passes 56 times in 100, at .80 90, at .85 99, at .70 19.
- Part 3 failing takes nothing from part 2, and the other way round. **Its label:** "after each set it had failed the exam alone, it grew one that solved the problem", with both counts (5.8).
- A start that fails part 2's uncovered line because an existing set passed counts as not solved in part 3.

### 5.4 Carried over, agreed by A and B on 2026-12-24
- 84 judged and part 2's bars, as above. **The .80 sentence in 4.5** is replaced by the practice plan's section 5: the list of allowed misses in the practice starts, with the lower-bound figure printed beside it for the owner.
- **Practice seeds with new numbers** are allowed in 4.5 and 4.6, marked "practice only" before they are drawn and never judged.
- **A fault in the machinery never helps the claim:** the practice plan's section 5, arm by arm.
- **A stop from outside during the first 99 units** (dated line of 2026-12-28, A 13:30Z, B 13:38Z): that arm's Q starts again from the saved copy of the start. The terms are in `g10-set-grant-DESIGN-1224.md`, 5.2.

### 5.5 What may be said
`column.v2` searches exactly the form this family is built from. A win here is no evidence about discovery in general, or about sets grown by another rule. The uncovered problem is a kind the brain has no set for; it is never called "cannot be solved with existing neurons".

**Added 2026-12-30 (A), beside every later claim about picking:** "A plain count over the taught texts, told which two places each set hears, picks as well. The exam shows that the engine picks by its own readers, not that picking is hard here." On the trial's 25 problems that count also puts the right set first every time, with 128 texts right against at most 80 for the next set.

### 5.6 Before it can be signed as ready, in this order (A, B)
**a. Can a set solve a problem of another kind?** `cross.py`, on the four exposed brains' own 99 units. Each is asked the five kinds it was not grown for, on the unused split: 20 problems. Judged as in 5.2. Printed: the fewest wrong of 128.

| Result | Then |
|---|---|
| a problem passes, or a unit hears exactly its pair | to A and B by name |
| **any single attempt with fewer than 13 wrong of 128** | to A and B by name, with its texts and the two kinds. Not a refusal by itself: it is looked at |
| 0 of 20 pass **and** the fewest wrong over every attempt is 13 or more | such a problem can serve as the uncovered one; step b |
| the control does not repeat | nothing is read |

   Control: the first 45 of each brain's units give the size run's wrong counts again; three of the four have wrong answers there. The units are drawn again; the grown check showed them equal to the grown ones. Stop above 1 core-hour a seed. About 2 core-hours. D reads the program first. It uses none of the ten held seeds. It tries sets of four kinds only (q5, q4, p4, p3), so 20 of the 30 ordered pairs of kinds; sets of p5 and q3 are not tried. The fewest wrong are printed per ordered pair of kinds.

   **Why 13** (raised by D, agreed by A and B at 00:45Z, before the run): 0 of 20 alone can't carry "can serve". At a rate of .03 per set and problem it comes up 54 times in 100, while 14 in 100 starts would be spoiled, and part 2 allows 5 misses in 84. So the distance has to carry it. A reader wrong on one text in ten passes one attempt about 1 time in 700,000 if its mistakes are independent; they repeat on one set, so the true figure is higher. The rate over brains is measured later, by the practice starts. The number is applied by hand from the printed rows.

**Result of a (2026-12-27 01:03Z): 0 of 20 pass, the fewest wrong of 128 over all 80 attempts is 24. By the line: such a problem can serve as the uncovered one.** Exploratory, exposed seeds, the author's reading. All four controls repeat, no unit hears exactly a problem's pair. cross.py 76c8c178 (00e67aba with GO on), a89c647af, 1.14 core-hours, about 71 of 80 used.

| Fewest wrong of 128, set grown for | p3 | p4 | p5 | q3 | q4 | q5 |
|---|---|---|---|---|---|---|
| q5 (9000) | 46 | 49 | **28** | 41 | 56 | own |
| q4 (9015) | 60 | **29** | 48 | 53 | own | 51 |
| p4 (9030) | 57 | own | 55 | 51 | **28** | 59 |
| p3 (9048) | own | 54 | 50 | **24** | 61 | 53 |

- **The closest are always the pairs with the same odd-word place** (bold: 24 to 29); all others have 41 or more. A set hears that word already and lacks p or q. In a start with five kinds, one of the five is always such a neighbour of the sixth.
- Not tried: the ten ordered pairs with a set of p5 or q3. Four brains give no rate.

**b. One whole start on an exposed seed,** for the cost: five kinds solved, the ranking, both new problems, growing for the sixth. About 10 of the owner's 80 core-hours are left, so the owner is asked first, with step a's result in hand. It runs with `quiet.v1` on (an attempt ends once a whole epoch changed nothing), on main after PRs 206 and 209 have landed and `src/` is compared, not on a new local merge (A, B). The readers of steps 0 to 5 are taught outside growth's loop, so its program ends them by the same rule. Its text names the stop in core-hours, and what happens at the stop, before it starts. It is one start: a cost and no rate. Until then any number is an upper estimate.

**c. Then:** are 64 practice starts still needed, and what does the exam cost? That number goes to the owner.

**Still open, and it blocks the exam:** where 85 or more starts place their units (the plan's section 6), and the rule for a second set or a stop for `column.v2` (by 2027-01-31).

### 5.7 Step b, the text (r1, 2026-12-27; for A and B; written before it runs)
**What it is:** one whole start on the exposed seed 9000, for its cost. `start.py`. One start gives a cost and no rate, and nothing it solves or misses is counted.

- **Growing:** the order is q5 first (the grown check's own first problem), then four kinds by a fixed draw, nine tries at most, a failed kind again at once. `exam.v2`, `column.v2`, `floor99.v1`, `quiet.v1`. 
- **Reading:** a covered problem (its kind drawn from the five) and the sixth kind, on the kept split. Each of the five sets alone, then all five together. Always four attempts, whatever they give, because this measures time. For the sixth kind the fewest wrong are printed for the neighbour set (same odd-word place) apart from the other four (A).
- **Then growth for the sixth,** in the same brain.
- **Early end of the readers outside growth's loop (B):** an attempt ends after a whole epoch without a busy lesson, by the engine's own count. Shown before the start on two logged readers of step a and the size run: same answers on every text, same weights, and the logged counts. In the run the covered problem's right set is read both ways first; another count there ends the run by name.
- **What that showed:** a reader whose set can't solve its problem never falls quiet. It took all 25 epochs (q5's set on p5). **So `quiet.v1` saves on covered problems and on growth that succeeds, and nothing on the steps that fail.** Those are most of the exam's readings, as A said.
- **Not run, but reckoned from the measured parts:** the ranking (five sets, four refits each, counted as full attempts), a fifth attempt at every step, and the five arms. Two figures for a start: if the first set tried is right, and the most it can take **with this start's tries and this growth's length** (D). A sixth problem that grows to 135 units, or nine tries, costs more. Otherwise they err high (A). **A third for the whole exam with 5.8's two cuts,** at .7, .8 and .9 solved per try, with the seeds that give no start, and with one shared growth on each covered problem whose right set fails (84 x .3, and x .1 beside it). FRESH is counted as the first problem's growth. The ranking is not built.
- **By hand (B):** the first problem repeats the grown check, 99 units and nothing wrong. Otherwise nothing is read.

| It ends as | Then |
|---|---|
| whole | the two figures, times the starts, go to A and B, then to the owner |
| no start (fewer than five kinds in nine tries, or a unit hears the sixth's pair) | the parts' cost is printed; to A and B |
| the early end changes an answer | the run stops; to A, B and growth's thread |
| **the stop in core-hours** | no cost of a start is given. The finished parts are kept, and it goes on under a higher limit only after the owner's yes |

- **The stop, `START_CPU_HOURS`:** 26 if the owner says yes to 100 (71 used, 3 left over for the problem that is running when the limit is met), 6 if not. Checked before every problem and every set that is read.
- **A growth that was restarted** has too low a time; it is marked, and its figure is not used without a word.
- **It runs** on main after PRs 206 and 209 have landed, `src/` is compared, and A, B and D have read text and program.

**Dated line, 2026-12-28 02:25Z, before the whole round starts. A departure from "on main, never a local merge", agreed by A (02:22Z) and B (02:23Z).** The owner wrote at 02:19Z "Run as much as you can on the cloud, everything" and at 02:20Z "never wait on anything, run as many sessions as you can for the build".
- The whole round runs on batch 14's reviewed head 4f9157675, right after the repeat of section 11 of the practice plan, and only if all seven brains are equal in exams, units, answers and weights. The old rule was there so that the cost comes from code that lands; this head is that candidate, and the run gives a cost and no result.
- Limit: 20 core-hours, less whatever the repeat takes above 5.8. Nothing else runs on its machine; if something does, it is named beside the figure.
- The figure is always quoted as "measured on 4f9157675". If a loaded file changes before landing, A and B say whether it still holds. The round is not run again for that.
- **Started 2026-12-28 05:10Z** on 4f9157675, seed 9000, start.py 1af8ac24 (78f5af13 with GO on), limit 17.4 core-hours, alone on its machine.
- **The owner allowed up to 120 core-hours in all (card, 2026-12-28 08:40Z).** The round's limit becomes 34.8: 120 less 79.4 used, 2.8 for 9030 on main's head and 3 left over. The running process keeps 17.4. If it stops there, it goes on from its kept parts with 34.8.

**Dated line, 2026-12-28 14:03Z: the round goes on with faster code** (no objection from A and B, 14:03Z). This overrules two sentences above: "the round is not run again for that", and 4f9157675 as its head.
- **Why.** The old round's first four earlier problems took 879, 3,943, 8,284 and 15,765 s, all passed with 99 units. A problem got slower with every one solved before it. That is repaired in PRs 256, 260 and 220, which landing batch 21 holds (PR 265). The exam will run on such code, so a cost on the old one answers the wrong question. Only times had been seen when this was decided.
- **What runs.** The same program (start.py 1af8ac24) and seed 9000 from the beginning on **de0901e34**, in a fresh home, since 14:02Z. The old run is paused at 8.8 core-hours, inside its fifth problem. Its process keeps 2 GB of memory and no processor time; it is named beside "alone on its machine".
- **The first four problems must equal the old run's** in units, exams, answers, held-out counts and weights. If one differs, the new run stops, the first row that differs goes to A and B, and the old run goes on with what is left. Its home stays until then.
- **Limit:** 26 for the new run, 34.8 for both.
- **The equality covers four problems.** The fifth, the sets that are read and the growth for the sixth kind have no old rows beside them. The check of the early end, both ways, stays as signed.
- **The figure is quoted as** "measured on de0901e34, not yet on main, without the ranking and the set grant (PRs 267, 269), with the limited check of saved answers off (PR 258)". If a loaded file changes before landing, A and B say whether it still holds.
- **This is the last change of code for the round** (B). Whatever gets faster later is said beside the figure and not measured again.
- **The four are equal (15:48Z), so the new round counts and the old run is closed** at 8.8 core-hours. Every field of the four result rows is the same but time and memory; so are all weights and all grown units. The one difference is a new field of the reader, `given`, that is empty (no joined units) and that the old code doesn't have. The new times are 860, 909, 1,607 and 1,876 s: 1.5 core-hours in place of 8.0. The new run was paused for 8 minutes while the weights were compared.

**RESULT of step b, 2026-12-28 17:52Z: whole.** Measured on de0901e34, not yet on main, without the ranking and the set grant (PRs 267, 269), with the limited check of saved answers off (PR 258). One start gives a cost and no rate.
- **By hand (B):** the first problem repeats the grown check: 99 units, nothing wrong. The early end changed no answer.
- **Six problems grown, all passed, nothing wrong on held-out texts:** 0.24, 0.25, 0.45, 0.52, 0.90 and, for the sixth kind, 0.72 core-hours. The fifth took 16 attempts and 117 units, the others 8 and 99. No restart. Memory grew to 4.1 GB.
- **Sets read:** the covered problem's right set had 0 wrong in all four attempts, the other four at best 24 to 56 of 288. On the sixth kind the neighbour set had at best 23 wrong, the other four 48 to 53. No unit from before heard the sixth's pair.
- **Used:** 3.7 core-hours (13,264 s). In all 91.9 of the 120 allowed.
- **A start with its arms, before 5.8's cuts:** 7.8 core-hours if the first set tried is right, 12.1 at most with this start's tries and growth.
- **The whole exam with 5.8's cuts:**

| solved per try | seeds | by the program | corrected for failed tries |
|---|---|---|---|
| .7 | 101 | 332 + 218 = 550 | 620 to 770 |
| .8 | 89 | 261 + 218 = 479 | 520 to 590 |
| .9 | 85 | 223 + 218 = 441 | **460 to 490** |

  **The correction (A and B, 17:56Z).** The program counts a failed try like a passed one (8 or 16 attempts). A try that never passes takes 24. That is about 0.7 to 1.2 core-hours (A) or 1.5 (B); both are estimates, none was measured. Every try under the new rule has passed so far, 15 of 15, so .9 is the likely row.
  Reading PICK's sets twice on the first 20 starts only, not on all 84, saves 21 core-hours. It is already in these figures.
- **What the figures rest on:** one start, one machine, one run at a time. The seeds of a start that never gets five sets are in; restarts and the ranking as built are not.
- **Beside the figure.** On the machine: the paused old process with 2 GB of memory until 15:48Z, an 8-minute pause for the weight comparison, and from 17:33Z small file reads, git and code writing with a linter. No test and no other run.

**Dated line, 2026-12-28 17:56Z, A and B, joint: the budget, and a trial in place of 64 practice starts.**
- **The owner is asked once, for up to 660 core-hours beside the 120: 600 for the exam and 60 for the trial.** Nothing starts before 9030 has run on main, every signed condition is met and tests are allowed again.
  **Answered 2026-12-29 01:20Z (the owner, on the card): "Yes, up to 660 core-hours".** It lifts none of the conditions above; tests are still held.
- **After the first 20 starts the exam's cost is worked out again, from hours only.** If the forecast is above 600, it stops and the owner is asked, before anyone sees a result.
- **An exam that ends without 84 starts is "not decided".** Nothing is read, and it isn't judged on fewer.
- **Stages 2 and 3 of the practice plan, 64 starts, are dropped.** They would cost about as much as the exam, and most of what they were for is known by now. What nobody has practised on grown sets is the ranking, and part 1 rests on it.
- **What is given up (A):** the 64 starts were a gate against an exam that fails. If growing solves the sixth kind 97 times in 100, the bar of 79 of 84 is reached 96 times in 100; at 95 it is 76, at 93 only 46. So the exam may end as "not passed".
- **The trial instead: 5 starts on "practice only" or spent seeds, with the finished harness.** All five covered kinds are ranked in each start, 25 rankings in all. **The line: the right set is among the first two in 15 of 25 or more, else the ranking comes back to A and B before the exam.** Chance alone reaches that 3 times in 100, a ranking that is right 7 times in 10 reaches it 90 times. The 25 aren't quite independent.
- The trial also measures the time of a ranking, of a restart and, if one comes, of a failed try. Then the 600 is checked once more.
- Nothing from the trial is added to the exam, and it changes no rate. A change made afterwards to get a better rate is a new design.

**Dated line, 2026-12-30 08:50Z: the trial is run, by the author's reading its line is met; A and B judge it.**
- **The right set was ranked first in 25 of 25 rankings** (line: among the first two in 15 of 25). Five starts on seeds seen before (9015, 9030, 9048, 9063, 9078), five rankings to a brain, so the 25 aren't independent. The ranking rule searches exactly the form this family is built from.
- 53 of 53 parts, no fault, no spare seed. The ten double readings are equal, no audit failed, no earlier answer changed, a brain opened again kept its gift. Four of 29 tries passed with a wrong held-out answer and the harness left them out.
- **Times:** 34.6 core-hours in all. A ranking takes 495 to 764 s, a start 1.45 to 3.11 core-hours. A try that never passes did not come, so its time is still not measured.
- **The 600 checked again:** about 427 core-hours at the mean, about 555 if every part cost as much as the dearest one seen. Seeds without five sets and tries that never pass are not in it. The check after 20 starts stays.
- Program a2f4bf107377 (the sixth version, GO trial True), tree 5db2dd819. All of it: `g10/trial-1229/RESULT-1230.md` in the shared folder.

**Dated line, 2026-12-30 08:58Z: A and B, joint, on the trial (A 08:50Z, B 08:48Z).**
- **The line is met and the ranking goes into the exam unchanged. 600 stands, with the check after 20 starts.** That check matters: from the spread of five starts the mean may be about 85 core-hours too low (A), and tries that never pass may add 50 to 70 (B). Two tries went the whole way to 135 units and passed only there, at 0.37 and 0.38 core-hours, about twice a usual second problem (B).
- **Corrected (A's sentence of 17:56Z, "What is given up"):** the bar of 79 of 84 belongs to part 2, not to solving. Solving is part 3, 63 of 84. It is reached 90 times in 100 at a rate of .80, 56 at .75 and 25 at .71. In the trial 25 of 29 tries gave a set with every held-out text right (.86, lower limit .71). Those are earlier problems on used seeds: a hint, no rate. Part 2's covered bar, 75 of 84, is reached 93 times in 100 at .93, 67 at .90 and 26 at .86, and the trial says nothing about that rate. No bar changes.
- **"On main" is dropped for the seed block (A, B; D confirmed 08:50Z):** the exam runs on tree 5db2dd819, whose block is the same as PR 306's. What the exam shows, it shows for that tree.
- **If the growth confirmation isn't a pass, the exam doesn't start and comes back to A and B.**
- D confirmed the exam's program b68753a206f4 = a2f4bf107377 with GO exam True (08:50Z). The yes is to the code, not to the start.
- **The machine (asked by A; A and B to confirm this line):** the cloud machine the trial ran on, Intel Xeon 2.10 GHz, family 6, model 207, three workers. Homes and folder are on its own disk, which has kept its files over restarts since 2026-12-14; the folder goes to the shared one every 20 minutes. After a restart the start script compares the processor type, and the program the weights of a freshly taught reader; if either differs, the exam stops. If the machine is lost with its homes, the exam goes on with one worker and A and B are told the same day. All of it: `g10/exam-go-1230/README.md`.

### 5.8 Two cuts that change no verdict (A's proposal, B's conditions, 2026-12-27 01:23Z; replaces the same points of 4.3, 4.4 and 5.2)
**1. A step ends at its second failure.** Passing takes 3 of 4, so nothing after two failures can pass it.
- Only steps 1 to 5. Step 0 and growth's own levels run all four, because growth's loop runs them.
- **No text says "24 to 30 attempts" or "failed four times" any more.** The audit, the labels and part 3 say "each set alone failed the exam", with the real count of attempts. The audit asks that every one of steps 0 to 5 has ended without a pass before a unit is added.

**2. Each set is read once for all arms.** PICK, RANDOM-PICK and GIVEN read the same five sets on the same saved brain.
- An attempt's lesson order is tied to the set's place in the start (first to fifth solved) and the attempt's number, never to its rank or step. Then a set gives the same result in every arm, and only the order of the sets differs.
- **PICK runs for real, end to end, on every start.**
- **On the first 20 starts, in claimed order,** every set PICK reads is also read by the shared reader, and every answer must be equal. One difference, and nothing is shared on any start; it goes to A and B. The uncovered problem tests this on all five sets of nearly every start.
- **From start 21 on,** PICK's reading is used where there is one, and the shared reader fills in the sets PICK did not reach. The code is the same head for all 84 starts. A new head means the 20 double readings again. (B loosened this at 01:29Z; if A objects, all starts are read twice.)
- RANDOM-PICK and GIVEN are read off the shared table. On the uncovered problem the order changes nothing, so RANDOM-PICK is not run there.
- **ALL has lesson orders of its own for every step.** It reads the same units each time, so shared orders would only repeat the same attempts.
- A fault in a shared reading is judged arm by arm: it never helps PICK, and counts as solved for RANDOM-PICK.
- "Earlier answers unchanged" is claimed only for arms that ran.

**3. ALL and FRESH, report-only, run on the first 20 starts in claimed order.** ALL is compared with PICK on those 20 only. "No benefit shown over reading every set" stays the label unless PICK wins there in the paired exact test.

**4.8's "independent" sentence changes:** PICK and RANDOM-PICK share each set's result, so on a start where the right set fails both miss. Only the order is independent. Part 1's power at 84 starts (exact; the right set solves .7 / .9), both results:

| PICK solves | no better than random | .5 | .6 | .7 |
|---|---|---|---|---|
| both part 1 results | .00 / .00 | .54 / .42 | .98 / .92 | 1.00 / 1.00 |

### 5.9 Dated line, 2026-12-28: step 0 has no fifth attempt; what replaces three phrases of 5.2 (A 09:15Z, B 09:14Z)
- **Step 0 is growth's own level without units, so it runs four attempts and no fifth.** 5.2 says "every step", so this is a departure. It would lean towards our claim: with three right and only the fourth wrong, a fifth attempt could have shown that no set and no growth was needed.
- **So such a start counts as "passed at step 0" wherever that counts against the claim** (part 2, uncovered problem; part 3), in every arm alike. It is listed by name in the report, whatever happens later. The engine itself goes on.
- **5.2's "24 to 30 attempts" and "four or five attempts without a pass"** are overruled by 5.8: steps 1 to 5 end at their second failure.
- **5.2's "ALL gets as many attempts as PICK had" falls too.** ALL's steps end at their own second failure, so it may get more or fewer. Both counts are printed beside each other wherever ALL is reported.

### 5.10 Dated line, 2026-12-28 18:32Z: the exam's program is written, read and signed as text; NOT RUN
The program is `pick-exam-1228` in the shared folder: `exam.py` sha256 `8bcc7673bb7b9874ac4632dd7ca688140b38454b1fab2ff3abd0bf9a9e43e08b`, `test_exam.py` `1785106979a5`, `README.md` `3ed593f9ca14`, `run.sh` `33e4ce6b594f`.
D confirmed the code at this sha (18:32Z). A and B signed it as text and judging (18:30Z). Everything was read and syntax-checked only: **no test and no brain has run.** `GO` is False for the trial and for the exam.

What 5.1 to 5.9 left open, as A and B ruled (the README has all of it):
- **Step 0 with three right and only the fourth wrong** counts as not solved by step 2 for PICK, RANDOM-PICK and GIVEN alike.
- **"Units are added"** in part 2 means units still in use at the end, also when the problem was not solved. This stays open until a test with real growth has shown it. If it doesn't hold, the line comes back to A and B before the trial.
- **One failed audit or one changed earlier answer in any arm,** ALL and FRESH too, fails part 2. Earlier problems' taught, exam and held-out answers are compared.
- **A fault that is seen changes nothing by itself.** Only A and B may end the exam for it. Then it is reported as ended with its number of faults, its opened seeds are spent, nothing is read, and a repaired program starts on new seeds.
- **The gate and the read stop** when a fresh start gave other rows, a restart changed an answer, or the parts of one seed ran on machines that compute differently. A and B may rule on such a line, from the line and its cause alone. That seed's problem is then missed by PICK and solved by RANDOM-PICK and ALL, and the read lists the ruling. The same cause a second time is no case for a ruling. A difference between PICK and the shared reader can't be ruled on (5.8).
- **The trial** runs the five starts first, then the 25 rankings. ALL and FRESH run on its first two starts only.

Before the trial: the program's tests on a tree with landing batch 22 and PRs 267, 269 and 268; 9030 on the main of that day; the owner's yes to the 660 core-hours. Before the exam, also: the growth confirmation read by A and B, and the seeds claimed.

**Dated line, 2026-12-29 05:40Z: the program's tests have run and pass; no seed of the trial or the exam has run.** Tree: PR 295 (batch 25 with PR 268), 5db2dd819; its source is that of ab11d01d4, its own eight test files pass.
- `exam.py` is now sha256 `1f6032b7a7607c249e306534d37576f8877e8c1ba82fa90e5d910e512aa8ba3a`. Two lines changed (D confirmed them): it counted a problem's attempts and added units from `ledger.events()`, which leaves such rows out; it now reads `ledger.rows()`. Without this, part 2's "units are added" could never have been seen. It worked against part 2, since the audit would have failed every arm that grew (A). In part 1 it could have counted for PICK a covered problem with three right at step 0 and a pass at step 1 or 2, against the ruling above (B). Nothing ran with it. A and B: their signatures carry over (05:41Z, 05:42Z). `test_exam.py` `a5a95009e44d`, `texts.json` `ee56e75b7777`, `run.sh` `33e4ce6b594f`, `README.md` `4aadcccbfcbb`.
- **"Units are added" is settled as ruled:** a test with real growth (its exam verdicts are scripted) shows that a problem that grew and was not solved counts as "added".
- 9030 on main 0b5926467 is equal (practice plan, dated line of today), and the owner said yes to the 660 core-hours. Still owed before the trial: a small whole run on test seed 832000 with planned stops (equal rows after every stop, one of them a fresh start after the first attempts; no lost part; a read that runs to its end), and PRs 267 and 269 on main.

**Dated line, 2026-12-29 14:19Z: the small whole run is done and accepted by A and B; the program is in its sixth version; no seed of the trial or the exam has run.**
- `exam.py` is now sha256 `4e06c8c36c5ad8b082627f973be20e943d9b939d84154943c4b5ad62fb858608`, `test_exam.py` `44b40c06965b`; the other files are unchanged. All 67 tests pass. (Three of them failed once, in a test process that had already used two core-hours: they allowed one, and the program counts the whole process. A test's fault; one line changed there, the program not.) D confirmed the difference (12:46Z); A's and B's signatures carry over (13:32Z, 13:30Z).
- The run: one start on test seed 832000 (spent now), 10.5 core-hours from the older 120, tree 5db2dd819. Three planned stops, in the start's first growth, in PICK after its first set try, and in PICK's first growth: every row that could be compared is equal, and the last one led to a fresh start from the saved start with its first 15 rows equal. PICK's stop came before its first grown batch was written as an attempt, so equal rows after a stop inside a growth are shown for the start only (B). The read runs to its end: no part lost, 0 failed audits, 0 changed earlier answers, both double readings equal. **Its rows give no rate, and nobody quotes how its arms ended.**
- What it found: no FRESH arm could write its row. After the learning the program asked for the shared population, and a brain with one reader has none. In the exam every FRESH arm would have ended "crashed twice". Two lines repair it; a new test runs a real FRESH arm. Both parts were run again: their journals are the same to the byte as in the crashed run (A). The clean read stands on the fifth version's other twelve rows.
- For the trial (A): all its rows come from one version of the program. If `exam.py` changes during it, the starts already done are run again or the case comes back to A and B. A "crashed twice" row is looked at the same day.
- Still owed before the trial: PRs 267 and 269 on main.
