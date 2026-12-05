# The posed path's problem list gains c1d (2026-12-05)

Status: UNCERTIFIED, draft PR 23. Asked by reviewers A and B on engine grounds (out of the join pilot debate);
the holder of `growth/growth_loop.py` on the landing branch has no objection and asked for four things, all
done below. Pins on that file (G2, G5 D1) are re-taken by their holders.

## What changed

`CanonicalGrowthAdapter.__init__` accepted only the registered ii.xor and ii.twin objects. ii.twin is separable
and never licenses growth; ii.xor's witness cannot be written as first-crossing units (C16: REFUSED). So the
posed path had no problem that growth can solve. The check now reads one module-level tuple,
`growth_loop.CANONICAL_PROBLEMS = ("ii.xor", "ii.twin", "c1d")`, by object identity against `tp.PROBLEMS`.
c1d enters on its C16 pass (g3-c16-port-control-1205.md). The refusal message names the three.

## What did not change

A closed identity list of named registered problems: a copy, a freshly built `Problem("c1d", ...)` and every
other registered problem are refused (reds, including i.S1C0, i.S1C1, U, U_S, ac1d, i.S0C1). The seed block,
one-epoch complete-item-set, width, response order, canonical learner and stack checks are untouched. No
problem-specific branch was added to the diagnosis or the loop. ii.xor and ii.twin construct byte-identically
(digests of their texts and labels taken on 8afd76df, pinned). No budget value, seed or frozen number moved.
This commit names no problem for any campaign: PR 29 and the join contrast each name theirs by their own line.

## i.S0C1 is NOT accepted, and why

The ask named both C16 passes. i.S0C1 passed C16 through the arm's probe-only reader, where its 8 taught
episodes (3 turns each) read as 4 probe texts, each twice. The adapter's complete-item-set check requires
distinct texts equal in number to the problem's taught codes (8). Accepting i.S0C1 would mean changing that
check, which the ask says must stay. It is left out and pinned refused; a ruling is needed if it is wanted.

## Reviewer C's two questions

1. **A combo-kind problem through the single construction epoch.** `teach_epochs(seed, 1)` gives c1d's
   teach split: 8 of the 16 distractor combos x 4 (p, q) = 32 one-turn episodes, 32 distinct texts, equal to
   `n_teach_codes(seed)`. No validation, future or future_d item reaches the adapter's texts (red).
2. **Direct certificate call vs the adapter at zero units.** Equal: on dev seed 9000 (already exposed)
   `capacity_certificate.diagnose(bare canonical learner, the adapter's texts and labels, units=())` returns
   the same kind and the same log as the adapter's `diagnose()`, apart from the adapter's added `licence`
   label ("frozen-only licence"). The learner is byte-identical after the reading (red).

## First diagnosis recorded (dev seed 9000, stack on, zero units)

ii.xor CAPACITY; ii.twin SEPARABLE; c1d CAPACITY. One seed, a fixture reading, no claim.

## Limit

Acceptance is not solvability. C16 passed with the stack OFF. Whether the stacked canonical learner solves
c1d on the posed path with grown units is unmeasured; a positive control with the canonical stack is owed
before G9 or the join contrast leans on it.

## Checks run in the cloud

tests/test_canonical_adapter_problems.py (15), test_taught_problems_home.py, test_growth_loop.py adapter
tests, test_g9_growth_adapter.py, test_canonical_adapter_ready.py; ruff. Not run: the full battery.

## Reviewers' read (2026-12-05 11:04Z)

6213f824 CONFIRMED by A (read the diffs and this record) and B (from the summary; did not read the diff).
i.S0C1 stays refused; if it is wanted on the posed path later it gets its own reviewed commit with a stated
rule for repeated texts. Added lines:
- **Two readers, one difference (B).** G3's arm reader accepts a taught set with repeated texts (i.S0C1's 8
  episodes read as 4 texts twice); the adapter does not (distinct texts equal to the taught codes).
- **One growable problem.** The Brain's posed path now has exactly one problem growth can solve (c1d). A
  two-problem growth sequence on a Brain home is not possible yet. The stack-on positive control is still owed.
