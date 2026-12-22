# G10 the certificate sees the protection: criteria (2026-12-05, r1: r0 at 6881fc8 confirmed by both reviewers 20:26Z with conditions, folded here before any build; nothing built or run)

UNCERTIFIED draft, not to merge. Precondition (a) of the next piece after amendment 5's screen
(`g10-capacity-screen-result-2026-12-05.md`). Report only; fixture testbed; no board seed; no unit admitted;
nothing here is growth. Any change to the live brain's growth trigger stays the owner's own yes.

## The question

Under `combined`'s protection, is there still a frozen-code weight setting that reads every item of the
slowed problem right? Asked on the screen's same 24 fixture sittings (seeds 7 and 8900, positions 1-12, the
same fork at the same budget), no new seeds.

## What the code allows (read before writing this; see the screen result's code fact)

- With no units, `diagnose` decides CAPACITY by the farkas test on the code's KEYS (structure only; no
  weights enter it), then SEPARABLE by `separating_witness` (free weights, unbounded, from zero), else
  UNRESOLVED. On all 24 sittings the farkas test found nothing (no CAPACITY) and `separating_witness` found a
  setting (SEPARABLE).
- Protection can only enter the weight step. So under protection the verdict can move from SEPARABLE to
  UNRESOLVED, never to CAPACITY: the CAPACITY test is decided before, on structure. Reviewer A's second
  outcome ("CAPACITY under protection") therefore cannot occur as built. Its intent (no frozen-code solution
  is left under the protection) is the UNRESOLVED outcome below, and the criteria say what that means for the
  loop: as built the loop does not grow on UNRESOLVED either.
- The one mechanism that already carries protection into a certificate is `_g9_neuron_mask`, read only by
  `grown_separator` (branch 3: grown units present, plasticity stack OFF). It is per LABEL NEURON (a held
  neuron's teaching variables fixed at 0). `combined`'s protection is per INPUT LINE on every neuron.

## Build (ruled by both reviewers 20:26Z; extends one mechanism, P2)

- ONE accessor in `capacity_certificate.py` returns the effective held lines per label neuron: the
  existing `_g9_neuron_mask` expanded to all of a held neuron's lines, together with a new per-line field
  `_g9_line_mask` (harness-set only, default None). Every certificate read of protection goes through it:
  `separating_witness` holds those lines at the learner's current weights; `grown_separator` reads the same
  accessor where it read the neuron mask (its behaviour for a neuron mask alone unchanged). Both fields unset
  = today's behaviour byte for byte (a red per certificate path). (Reviewers A and B.)
- A dated P2 row is written into the owed log: fold `_g9_neuron_mask` into the line field later, leaving one
  field (reviewer B).
- With held lines fixed at current weights their drive is a known offset per item and label, so the
  question stays a linear feasibility problem. Two parts, each with a red (reviewer A):
  - a witness search (the LP of `separating_witness` with the offset as a bias), accepted only on the real
    reader's reads as today;
  - when no witness is found, the Farkas form of the same system with the offset as bias: a Farkas proof
    reads NOT SEPARABLE UNDER PROTECTION; no witness and no proof reads NO SEPARATOR FOUND.
- What the testbed sets the line field to, on the fork only: the held lines (`_fixture_held`) and every line
  idle on every item of the problem (no word on any of its teach texts; the filler lines among them), which
  matches what `put_back` restores. Limit, stated: a line active on some items and not held is left free, so
  the witness is still over-permissive about which settings teaching can reach.
- The engine file `growth/capacity_certificate.py` is changed (default-off reads); no call site in the live
  brain sets the field. Any change to the live growth trigger stays the owner's own yes.

## What runs

- The screen's same 24 sittings, rebuilt deterministically (seeds 7 and 8900, positions 1-12, budget 2 x
  fresh, the fork at the budget, bare of the instrument's switches).
- On each fork: the field set as above; one `diagnose(fork, texts, labels)`. Also recorded: the unprotected
  verdict (must equal the screen's, a check), the number of lines held and of lines left free.
- Red: the sitting's learner digest identical before and after (as the screen).

## Outcomes, fixed now

- SEPARABLE UNDER PROTECTION (witness found on at least 21 of the 24 sittings): "a setting exists with held
  lines at current weights" (still not reachability by the learning rule): "growth as built is the wrong tool
  for this cost"; the route is a learning-side fix or a separate "grow when slow" row (each its own design
  row and review).
- NOT SEPARABLE UNDER PROTECTION (Farkas proof on at least 21 of 24): "with held lines at current weights no
  frozen-code setting reads the problem right: capacity is missing where the protection holds"; Part 2(b)
  growth is justified on reused words and its design has a target. Stated with it: the loop as built does
  not grow on UNRESOLVED, so 2(b) still needs its own trigger (its design is 2(b)'s; any live trigger
  change is the owner's).
- NO SEPARATOR FOUND (no witness, no proof) on a sitting counts toward NOT RESOLVED, never toward either
  21/24.
- MIXED (neither share met): counts per position reported; NOT RESOLVED; positions with a proof listed.
- CHECK FAILED: any unprotected verdict differs from the screen's, or any digest differs: REFUSED, with why.
- Reported beside, deciding nothing: verdict per sitting under and without protection; held and free line
  counts; LP status where no witness is found.

## Sample size (P1)

A fixture look, not a measurement. measured SD: none. effect: a verdict change on a sitting. target: the 24
screen sittings. looks: one. spending: none. futility: MIXED reads NOT RESOLVED. cap: 2 seeds, 24 sittings.

## Addendum 1: proof rule form Z (reviewers A+B, Dec 5, two rounds; written before any sitting is read)

Built on PR 44 at 4ee3e9c (capacity_certificate.judge_proof, identical_pair, protected_proof).

- The Farkas vector is re-checked apart from the LP: lam >= 0 (within tol), sums to 1, residual
  max|A^T lam| <= tol x scale (tol 1e-9; scale = the largest entry of A or b).
- lam.b must be <= 0. A positive lam.b, even inside tolerance, is not a proof.
- A lam.b within 100 x tol x scale of zero counts as a proof only on a structural boundary found on the rows
  themselves: two items with different labels that are identical under protection, meaning equal inputs on
  every label's free lines AND equal held-line drive on every label. Equal free lines alone does not count,
  because the held drive can still separate the two items (reviewer A's precision).
- Anything else reads NO SEPARATOR FOUND (counts only toward NOT RESOLVED).
- lam.b and the residual are written on every proof row.
- Reds: positive lam.b inside tolerance -> not a proof; spurious ray (residual above tolerance) -> not a
  proof; negative lam entry -> not a proof; near-zero band counts only with the structural flag; identical
  texts with different labels under protection -> structural proof; equal free lines with different held
  drive -> not structural.
- Losing positions: A's rule as written (any lam.b <= 0 counts); B's gap rule as written (the boundary
  never counts).
