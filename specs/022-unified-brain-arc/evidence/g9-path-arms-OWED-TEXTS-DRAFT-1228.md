# Two texts the G9 path arms wait for (DRAFT r1, 2026-12-28)

Status: NOT SIGNED, for A and B. No code is written for either, no seed is claimed, S1 to S10 are not touched.

## Text 1: what the brain meets before a transport arm

Reviewer A's terms (2026-12-28):

- The brain meets the problem's TRAIN texts, without labels, and never a held-out text.
- A fixed number of ticks, the same for every arm and for A0, before the problem is posed.
- A test shows that A0's posed answers are byte-equal with and without that history.

What the code says, found while writing this:

- **There is no percept door for text today.** The percept grower is fed in `Brain.tick` with the arm's
  attention-gained percept (vision, audio, the body's position, distance) and the brain's own category of
  it. No text reaches it. "Its normal percept door" therefore needs a build: a text's code offered as that
  tick's percept, so the brain's own learner names the category and no label is used.
- **What the grower would learn.** It predicts the next category from the previous percept. In shuffled
  texts there is nothing to predict, so it may grow no unit, or units that carry little about the texts.
  The order of the texts is then part of the design.
- **Byte-equality is not certain.** The percept grower and posed problems share one ledger, and unit ids
  are never reused, so percept births may move a posed problem's ids. The test comes first. If it
  fails, the terms need another equality, such as equal answers.

To choose, A and B:

1. The order of the texts: random, or fixed so that the next category can be predicted.
2. The number of ticks. Proposed: read off development seeds as the first count at which every brain holds
   a unit, then fixed. It is not picked here.

## Text 2: a pose on which A4 can be read

- One return row per unit from each label the problem answers with (`GREET` and `GOAL` on c1d and M1), sign
  +1, weight 0.2, delay 0. The weight and delay are those of S1's `EXPLORE` row. Nothing else in S1's pose moves.
- A0 and A4 are both read on this pose, under names of their own (A0-ret and A4), on the same seeds. A4-shuf
  is reported beside them. S1's A0 stays the reference for every other arm.
- L4 becomes A0-ret > A4. Its place in the order and its alpha do not move.
- The signed first run voids a row on any delivered return signal, and refuses any return row but `EXPLORE`.
  On this pose both checks must expect the signal instead: A0-ret refuses if none was delivered, A4 if one was.
- **Known limit.** A null on L4 says the return adds nothing to this problem. It does not say that the return
  does nothing: the feed and the units' source already work without it in S1.
- **Cost.** One more arm at A0's size. No figure is given, because G9's sizes are still blank.
