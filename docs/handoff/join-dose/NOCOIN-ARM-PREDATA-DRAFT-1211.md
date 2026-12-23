# JOIN-NOCOIN arm and bystander read for the join contrast: pre-data amendment, r1 (2026-12-11, SIGNED by C and D on these folds)

Status: r1 folds C+D's conditions of 2026-12-11 ~00:39Z (r0 was the draft). An amendment to the FROZEN contrast (FREEZE-JOIN-CONTRAST-1205.md,
prereg r2 at JOIN-CONTRAST-PREREG-DRAFT-1205.md); it takes effect only when both sign, and only for a
run that has not started. Asked for by C+D's ruling of 2026-12-11 (item 4); source proposal PR 65
acef352fa, note r2.1 R5 (b) and (c). The contrast itself stays ON HOLD: readout encoding row (T131),
the c1d/ac1d re-screen on the taught learner (pre-data line ca7b45fa), and no run above 256 units
without its own amendment (hold note, 2026-12-11).

## 1. Why

A join does three things at once: the unit enters the pool with its row and encoder row, its feed column
is retired, and old entries are re-pointed (the coin). The frozen arms move all three together, so a
gain cannot be credited to the re-pointing (P8 item 3). The live join now runs without the coin
(REPOINT_RULE, 2026-12-11) until a read credits it. This arm is that read's control.

## 2. Added arms (paired with the frozen ones: same seed, same population, same teaching stream)

- **JOIN-NOCOIN**: JOIN's joins in the same unit_id order with `coin=False` (row N and the encoder row as
  in JOIN; no old entry moves; the feed column is retired as in JOIN).
  - JOIN - JOIN-NOCOIN on the primary (reuse on B) = what re-pointing adds: a GATED SECONDARY (section 5).
  - JOIN-NOCOIN - FEED on the primary = what entering the pool adds without it.
- **FEED-KEPT** (instrument only, never a live design: "one identity, one path"): JOIN-NOCOIN's joins
  with the unit's feed column kept. It separates a same-process miss caused by retiring the feed
  (common to JOIN and JOIN-NOCOIN) from one caused by the join itself (note R5 (c)).

## 3. Added read: bystander problem Z

- Z = a saved, solved problem none of whose units is joining, on the same pool, with its readout fitted
  before the joins and zero weight on every later joiner by name. Z is drawn ONLY from problems the
  recurrence-reach census (feed_readout.REACH_CENSUS) labels REACHES ANSWERS, or at least REACHES LINES:
  re-pointing changes recurrent entries, which a one-tick posed read cannot see (C+D fold b, D). A
  one-tick Z reads NOT READ, never NO-HARM.
- Exact-zero premises (C+D fold c), each checked at run time, the check VOID by name if one fails:
  (i) the feed column is actor-carried: it drives the pool only through percept_fed on the owner's
  posed fork, never on the wake tick; (ii) without the coin no born row points at a joiner
  (np.any(pool.pre[:256] >= 256) is False after JOIN-NOCOIN's joins). A later change that feeds on the
  wake tick voids the check by name.
- Z is re-read in every arm right after the joins and BEFORE the same-process re-read of A, so it
  survives the stop rule (a stopped seed still has its Z read).
- JOIN - FEED on Z = the cost of re-pointing at the contrast's dose (reported with the dose read's
  labels and margin form: HARM / NO-HARM / LOSS WITHIN MARGIN / NOT SHOWN).
- JOIN-NOCOIN - FEED on Z is predicted to be exactly zero (no old row changes, joiners unread). Any
  nonzero value voids the seed by name (instrument check).
- Which problem is Z is fixed with the population, from the screen's SEPARABLE candidates, before any arm
  runs; if no such problem is solved on a seed, the seed's Z read is NOT READ (the seed still counts for
  the primary).

## 4. The red this arm owes (must fire before any counted seed)

R1's planted reuse effect (B's labels a function of the joined units' input slots) cannot separate JOIN
from JOIN-NOCOIN, since the readout reads joined units directly in both. Added red **R5**, placed on a
problem the recurrence-reach census labels REACHES (ANSWERS, or at least LINES), since a one-tick read
cannot carry a re-pointed effect: the same plant,
read with B's readout held at ZERO weight on the joined units, so the effect can reach the readout only
through re-pointed entries; JOIN must beat JOIN-NOCOIN on it (constructed scores in
tests/test_join_contrast_reading.py, then the pilot's plant run). Without R5 firing, a zero JOIN -
JOIN-NOCOIN difference is a blind instrument, and the attribution reads NOT READ.

## 5. Decision rule, added branch (the frozen branches are unchanged)

The frozen correction family stays at three (vs FEED, JOIN-RAND, JOIN-PERM), unchanged. JOIN -
JOIN-NOCOIN is a GATED SECONDARY in a fixed sequence: read only if JOIN beats FEED under the frozen rule,
then at its own one-sided alpha 0.05 (nothing spent before it is re-used).
- **Re-pointing CREDITED**: the gate passed, JOIN beats JOIN-NOCOIN at that alpha, R5 has fired, and
  Z's JOIN - FEED reads NO-HARM. Then (and only then) re-pointing may be proposed for the live
  join, as Luan's call with the dose read's result beside it.
- **Re-pointing NULL**: the gate passed, the secondary is powered for 0.05 on JOIN - JOIN-NOCOIN
  (one-sided .05, power .8) and they do not differ: the null is recorded with its scale (m joins onto 256), re-pointing stays off
  the live path, and deleting it waits for one re-test at least ten times larger (P8 amendment).
- **INCONCLUSIVE**: unpowered, the gate did not pass, or R5 did not fire. Licenses nothing. Said now:
  if the population has no problem the census labels REACHES (today it has none at ANSWERS, and the
  contrast's A/B pair c1d/ac1d are one-turn, BLIND), this branch is INCONCLUSIVE BY CONSTRUCTION.
- **Gain with a cost**: credited on reuse with Z or the dose read showing HARM: the trade is decision 2,
  Luan's.
- Any join row with `law_met: false` voids its seed for every coin arm (never pooled).

## 6. Seeds and cost

The added arms run on the frozen block (772000-772063) and the pilot seeds, in the same process order as
JOIN; seed count unchanged unless the powering in section 5 needs more, which is sized on the pilot and
claimed before any counted seed. Cost: about +2 arms over the frozen four (+50% wall time per seed).

## 7. Build points (after C+D sign and after the hold lifts)

`feed_readout`: JOIN-NOCOIN and FEED-KEPT arms through `join_fed_unit(coin=False)` and a feed-kept
variant (instrument only, refused on any live path), the Z read before A's re-read, `join_contrast_reading`
with the gated secondary and the added branch (the frozen family untouched), R5 with constructed scores.
