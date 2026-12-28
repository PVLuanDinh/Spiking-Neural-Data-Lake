# Two things the G9 path arms wait for (DRAFT r2, 2026-12-28)

This registers no run and no size. Reviewers A and B ruled on r1 on 2026-12-28. This records their rulings. Nothing here is built. A's
full view: `reviews/g9-path-arms-r2-VIEW-A-1228.md` in the project files.

## Text 1: what the brain meets before a transport arm. Direction agreed, DO NOT BUILD YET (B)

- **What.** The problem's TRAIN texts, without labels, never a held-out text.
- **Order.** Random, each text held for about four ticks, so the next category can be predicted and nobody
  arranged the texts.
- **Ticks.** The smallest count, from a list written beforehand, at which on every development seed the
  units tell half the text pairs apart and predict better than an untaught copy. No label is used.
- **Who.** The five transport arms only (A0c, A3c, A0a, A3a, A3a-rand). Leg L8 never compares with A0, so A0
  stays as signed and needs no byte-equality test.
- **A0 with the history** is run on a few development seeds and only reported. A0a or A0c against plain A0 is
  never quoted (A).
- **Seeds with no unit.** A counted seed whose brain holds no unit after the history is a named row for all five
  arms and is never replaced. More than one such seed in ten: L8 is NOT TESTED (A).
- **What it needs.** No text reaches the percept grower today: `Brain.tick` feeds it the arm's percept and the
  brain's own category. A text door is a new way in, for one leg.
- **When.** After G9's screen shows that the other legs are worth a campaign. Until then the five arms are
  NOT TESTED. What that means for leg L8 and the freeze is ruled in R1.26 point 4 (PR 235): L8 stays in the
  testing order, so G9 cannot freeze before transport is readable.

## Text 2: a pose on which A4 can be read. NOT YET (A and B)

r1 proposed return rows from the taught labels on c1d and M1. Both reviewers refused it, and it will not be
built: on those problems the return cannot help a judged answer. A lesson's answer reaches only the next
lesson, whose text is unrelated, and a judged read clears the return first. A0 > A4 would then fail for a
reason of the test's own.

- A4 and A4-shuf are NOT TESTED until there is a problem where an earlier answer matters to a later judged one,
  read warm. That problem needs its own design.
- What this does to leg L6 and to MET is ruled in R1.26 of the pre-registration draft (PR 235), not here.

## Before any claimed seed

PR 221's hash of the pool's input rows must be in the same tree (reviewer F). A reader's saved parameter
checksum does not cover them, so nothing else would notice that they changed.
