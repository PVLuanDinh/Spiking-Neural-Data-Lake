# R2: how an open reader with a `reader_code` takes a joined unit (2026-12-28, r0)

Owed since 2026-12-22 (reviewers C and D on PR 158; condition (3) of `R2_LIVE`): an open coded reader refused `widen_for_join`,
so one such reader stopped every join. **Status: built behind `R2_LIVE = False`; A and B said yes to the rule on 2026-12-28 with the changes marked "A" and "B" below; the
code waits for C and D. Nothing turns on.** The other conditions of `R2_LIVE` stay as they are, plus one (B):

- On spent seeds, one open reader with a joined unit and one without, the same further lessons: count the old answers that differ. A new
  `vrls160` line enters with P = 1/160 beside old lines whose P has shrunk, so it takes most of each correction at first. Report the
  count; no bar yet. Not run.

## The rule

One joined unit adds one line per tick the reader reads, at the END of its lines, with weight 0. A solved reader keeps its lines; a
problem's own units add none; the save and restore are the rank reader's (carrier v5). The stamp keeps the reader's own code name.

| reader | why no old score moves | the new line's start |
|---|---|---|
| `event.v1/raw`, `event.v2/ticks2`, `event.v2/ticks4` | nothing is ranked, so a new line moves no other line's spike time, and weight 0 adds exactly 0 | weight 0 |
| `event.v3/vrls160` | weight 0 adds exactly 0 to a correctly rounded sum | P is 1/160 on its own diagonal and 0 elsewhere, as for a born line at the start |

Line order for the order codes: born x tick 1, born x tick 2, ..., then the first joined unit's ticks, then the second's. A later join
moves no earlier line.

## The one choice: a new ridge line counts its own percepts

`vrls160` standardizes each line by its running mean and sd. A joined line has no past. Two ways to start it:

1. As if it had read 0 in every earlier percept. After 1,600 lessons its first teach would then stand about 40 sds from its mean, one
   very heavy teach caused only by the date of the join.
2. **Chosen:** its mean and sd count from its own first teach (`since`, saved with the solve). Its first teach standardizes to 0 and moves
   nothing, exactly as a born line's first teach does.

## Limits

- A percept in which no born line fires was refused by the event readers. If joined units fire in it, a READ stays refused until a teach
  has moved the weight of one of them (A, B): before that every score is 0 and the answer is a fixed tie-break. A TEACH on it is allowed.
  `vrls160` never refused such a percept and does not now.
- Old scores hold until the next teach. After that the reader learns with the new line, and nothing here bounds what that changes: the
  same limit the rank reader has.
- The rule says nothing about whether a joined unit helps. No learning result is claimed.
- `reader_code` stays refused on the live home (`READER_CODE_LIVE`).

## Sample size (P1)

None: no measurement is made. The claims are equalities on fixtures (`tests/test_coded_reader_widening.py`): scores bit-equal for the new
lines at 0 and at 1, for every code; save, restore and restore-after-join equal to the live widening.
