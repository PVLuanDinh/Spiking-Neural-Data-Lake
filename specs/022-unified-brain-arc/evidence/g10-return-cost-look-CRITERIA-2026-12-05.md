# G10 testbed: why `combined` pays on the return problem — CRITERIA, written before looking

2026-12-05. UNCERTIFIED draft, not to merge. Report-only: changes no label of amendment 3, fills no rung,
decides nothing. Fixture seeds only (7 and 8900); NO dev seed is read. Nothing below is run until both
reviewers confirm this text.

## What is known (disclosed)

- Amendment 3 (24 dev seeds): under `combined` the return to GREET and GOAL (problem 10) cost 13.3 against
  fresh 9.5, +3.8 with 2 SE 1.6; the three conflicting problems cost the same as fresh (+0.0, +0.0, +0.3).
  Amendments 1 and the first testbed showed the same size on same-answers streams (+3.5, +7.1).
- Read from the code, not run: `combined` puts back every line that is idle in the current text after each
  deposit, so a later problem's own word lines (all-new words) should hold their starting weights when the
  problem begins. If so, the carried and the fresh learner differ at that moment only in state that is NOT a
  line weight on the problem's own lines: the stabilizer stack's per-neuron state for the answers already
  used, or the consolidation cascade.
- One build smoke run was seen on fixture seed 7 (`answer.rows`, six problems); nothing of `combined` on a
  return problem has been run on either fixture seed.

## Why this is a state look and not a cost look

The effect is about one pass of four presentations with a per-seed spread of about four; two fixture seeds
cannot resolve a cost that small. So the primary reads are DETERMINISTIC state comparisons; costs are printed
beside them and carry no reading unless the line below says so.

## Setting

Stream A's words, world 0, six problems: same, same, switched (INTEROCEPT, MEMORY), p2 (ATTENTION, SAFETY),
switched, then the return problem (GREET, GOAL). Cell `combined`. The fresh side is a fresh `combined`
learner at the start of the same return problem. One launch, every result printed.

## Reads, in this order

R0, the instrument is matched: with nothing changed the look's carried costs equal the instrument's
`carried_rows` on the same stream, both seeds. Printed: carried and fresh cost of the return problem per
seed (no reading taken from two seeds).

R1, where the two learners differ at the start of the return problem (deterministic). Compared, carried
against fresh, per seed: (a) for every output row, the weights on the return problem's own word lines; (b)
for every output row, the weights on the always-on lines; (c) every piece of per-neuron state the stabilizer
stack holds, named by its attribute in the code, for GREET's and GOAL's neurons and for the others; (d) the
consolidation cascade and its reference weights on the return problem's own lines.
Prediction that can fail: (a) and (b) are EQUAL on both seeds (to 1e-9), and at least one item of (c) or (d)
differs for GREET's and GOAL's neurons. If (a) or (b) differ, the "only stack state differs" account FAILS
and the differing lines are listed.

The state pieces of R1 (c) and (d), listed by attribute name (pin from reviewer A, added 20:10Z after both
confirmed the criteria and before the launch; the reads are unchanged). Every one is printed as equal or
different, per output row where it is per row:
- `stack._cons`: `_cas` (the cascade), `_prev` (its reference weights), `calls`;
- `stack._ei`: `_t`, and per row `_ctrl[row]`: `w`, `x_pre`, `x_post`, and its `neuron`'s own attributes;
- `stack._homeo` (the same objects as `stack._post`): per row `_cell[row].w`, `_target[row]`;
- `stack._intr`: per row `_ip[row].a`, `_ip[row].b`;
- `stack._meta`: per row `_bcm[row]`;
- `stack._short` (the same objects as `stack._pre`): per row `_last[row]`, `_syn[row].R`, `_syn[row].u`;
- `stack._global_t`, `stack._order_log`;
- outside the stack, on the learner: `rng` (its state), `naca`, and per row the output neuron's `lr`.
R2's variants are one per top-level piece of this list (`_cons`, `_ei`, `_homeo`, `_intr`, `_meta`,
`_short`, `_global_t`, `rng`), each set whole to the fresh learner's value.

R2, which difference carries the cost (only for pieces R1 found different). One variant per differing piece:
at the start of the return problem that piece alone is set to the fresh learner's value (weights untouched),
and the return problem is taught. Printed per variant and seed: its cost, the carried cost and the fresh
cost. Reading, fixed now: a piece is "implicated on a seed" only if the carried cost is above fresh on that
seed AND the variant's cost equals fresh's there; with two seeds the strongest statement is "implicated on
both". A seed where carried is not above fresh says nothing. A variant that changes nothing is printed as
such.

R3, retention under each variant: items of the five earlier problems lost at the end (a variant that removes
the cost but loses items is reported as paying for it).

## What the look may and may not say

It may say which state differs and which single piece, if any, was implicated on the two fixture seeds (one
launch, both unseen for this cell). It may not put a size on the return cost, rename a label, or propose a
change as shown; a candidate change goes to a separately pre-registered read on board seeds.

## Sample size (P1)

Two fixture seeds; no inferential claim. Measured SD: none taken (the dev read's spread of about four per
seed is why costs carry no reading here). Effect: none claimed. Target: none. Looks: one launch. Spending:
none. Futility: if R1 finds no difference, or carried is not above fresh on either seed, the look says so
and nothing further is tried. Cap: the two fixture seeds.
