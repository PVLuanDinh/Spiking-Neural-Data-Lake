# G10 shared-weights testbed, amendment 4: result (2026-12-05) — table confirmed by both reviewers (19:49Z)

UNCERTIFIED draft, not to merge. Fills no rung. Dev read; no disposition follows from it.

Plan: `g10-shared-weights-testbed-PLAN-2026-12-05.md`, Amendment 4 (r1 frozen at 145061b before the
return-cost look; confirmed by both reviewers; scale pins at 271ad38). Seeds: dev 48721-48744 (owner's board,
SEEDS.md line 97), written into the plan at 8a327cb before any seed; now SPENT. One read, no reserve. Run from
8a327cb (commands `fresh4`, `carried4`, `read4`). Fresh rows filed at 78edd95 before any carried row;
carried rows filed at 4907972 before the reading was opened. Rows: `g10-shared-weights-testbed-a4/`
(`fresh.jsonl` 1,632 rows, `carried.jsonl` 2,160 lines, `reading.json`). No crashed row, no killed
process, no re-run. The reading was opened once with the command on the plan's seed line (first seed 48721,
count 24).

Stream B (sep4 TRAIN, reused context words): problems 0-12 as generated (answers GREET/GOAL), then
13 = INTEROCEPT/MEMORY, 14 = ATTENTION/SAFETY, 15 = INTEROCEPT/MEMORY again, 16 = GREET/GOAL. Cap 320
presentations (80 passes). Costs are mean presentations to solve over 24 seeds; "+/-" is 2 SE of the paired
difference.

## Judged cell: `combined` — label ACCEPTED

| Co-primary | Result |
|---|---|
| Earlier solved items lost, end of stream | 0 on 24 of 24 seeds |
| Earlier solved items lost, worst epoch | 0 on 24 of 24 seeds |
| Plant (`plant.swap`, unswitched stream) loses on every seed | yes, 24 of 24 |
| Problem 13 solved (fresh twin 24/24) | 24 of 24 |
| Problem 14 solved (fresh twin 24/24) | 24 of 24 |
| Problem 15 solved (fresh twin 24/24) | 24 of 24 |
| Problem 16 solved (fresh twin 24/24) | 24 of 24 |

No unsolved sitting in any position (0 capped carried, 0 capped fresh). No unread problem.

Cost, not gating (the sentence the plan allows is "keeps and learns, at N times a fresh learner's cost"):

| Problem | carried | fresh | difference | times fresh |
|---|---|---|---|---|
| 13 (new pair) | 16.2 | 9.5 | +6.7 +/- 2.0 | 1.7 |
| 14 (second new pair) | 24.7 | 9.5 | +15.2 +/- 2.0 | 2.6 |
| 15 (first new pair again) | 39.2 | 10.2 | +29.0 +/- 2.5 | 3.9 |
| 16 (return to GREET/GOAL) | 44.0 | 10.8 | +33.2 +/- 6.1 | 4.1 |
| 1-12 (same answers), mean | 76.9 | 10.4 | +66.5 | 7.4 |

So on reused words `combined` keeps everything and learns every later problem, at 1.7 to 4.1 times a fresh
learner's cost on the later problems and 7.4 times on the same-answers problems 1-12. Never "no harm", never
"this scales".

## Scale reading (same-answers problems 1-12) — label COST GROWS WITH WHAT IS HELD

- Per-seed slope of (carried minus fresh) against position: +1.05 +/- 0.41 presentations per problem held
  (slope SD 1.00); lower end +0.64, above 0.
- Check contrast (problems 9-12 minus 1-4): +4.5 +/- 3.3, wholly above 0. Slope and contrast agree.
- Capped sittings beside the label: carried 0, fresh 0, carried on problems 1-4: 0. The slope is not a lower
  bound.

Excess (carried minus fresh) by problem:

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 27.5 | 60.3 | 78.8 | 80.0 | 76.5 | 71.3 | 67.8 | 70.8 | 69.0 | 62.5 | 64.3 | 68.8 |

The consequence sentence the plan attaches to this label: protection's cost grows with the number of problems
held, it does not scale on a fixed set of lines, this is a measured case for growth, and `combined` is not
named a route on reused inputs until the growth rung is read.

Stated beside the label for the reviewers, NOT a pre-written reading: the excess rises steeply over problems
1 to 4 (27.5 to 80.0) and does not rise after that (80.0 at problem 4, 62.5 to 68.8 at problems 10 to 12). The
label by the written rule is GROWS; the table reads as a rise that levels off by about the fourth problem at
roughly 65 to 80 presentations above fresh. Whether "grows with what is held" or "a large cost that
saturates early" is the right sentence is the reviewers' call; no further statistic was computed.

## Reported cells (not judged)

| Cell | Would read | Lost at end (solved items, 24 seeds) | Later problems solved 13/14/15/16 | Note |
|---|---|---|---|---|
| `protect.full` | DOES NOT LEARN | 0 | 0 / 0 / 0 / 24 | 13-15 capped at 320 on every seed (fresh 17.8 to 21.2); 11 capped sittings on problems 1-12; problem 16 at 4.3 vs fresh 19.8 |
| `a` | FORGETS | 723, on 24 of 24 seeds (worst epoch 1,409) | 24 / 24 / 24 / 24 | later problems at fresh cost (+1.0, +2.8, +2.5, -4.5); problems 1-12 at 2.1 times fresh |
| `frozenfill` | FORGETS | 1,378, on 24 of 24 seeds | 24 / 24 / 24 / 24 | 13-15 at or under fresh cost; problem 16 +34.0; excess on 1-12 climbs steadily from 10.8 to 42.9 |

Filler weights after the later problems: `combined` and `frozenfill` stay flat at 1.18 to 1.22 on all six
answers through problems 13-16 (fillers never trained). `protect.full` keeps GREET/GOAL at 2.66 against
1.17 to 1.19 on the four new answers, the same frozen lead as amendments 2 and 3. `a` moves the lead to
whichever pair was taught last (2.7 to 2.8).

## Limits

- One generator family (sep4), one stream order per seed, rate 0.06, cap 320; a testbed learner, not the
  engine and not the live learner.
- 0 losses on 24 seeds bounds the per-seed loss rate below about 12%; it is not "never forgets".
- Nothing here is about growth, the engine, the live learner or "recursive". The cause of the cost on
  problems 1-12 and of the rising cost over problems 13-16 is unmeasured.
- The prior written in the amendment (`combined` on stream B costs about +62 over fresh) is matched in size
  (+66.5 on problems 1-12).

## Sample size (P1)

As the plan's amendment 4 section. measured SD: per-seed slope SD 1.00. effect: retention and learning are
counts (zero losses on every seed; 21 of 24 solved per later problem); scale band 0 to 0.33 per problem.
target: 24 seeds, as claimed. looks: one. spending: none (single read). futility: none. cap: 24 seeds, no
reserve.

## The reviewers' reading (2026-12-05 19:49Z, both, relayed by the coordinator)

Both reviewers recomputed every figure from the filed rows before seeing the table above; all match.

- `combined` ACCEPTED on stream B's reused words. Dev read, fills no rung, no disposition.
- Scale label by the frozen rule: COST GROWS WITH WHAT IS HELD. The label is not changed.
- Required qualifier, POST HOC (computed by the reviewers after the reading was opened, not a pre-written
  reading): the excess rises over problems 1-4 (about +17.6 per problem, 2 SE 2.2) and does not rise over
  problems 4-12 (slope about -1.6, 2 SE 0.8). The linear rule could not tell "keeps growing" from "rises then
  levels off"; that is a fault in the rule (reviewer A's own statement about the rule A confirmed).
- The sentence that stands (A's wording, B's addition): "On 24 of 24 seeds, on reused words, the learner that
  never trains its always-on lines and holds the words of solved problems kept every earlier item and learned
  all four later problems with changed answers, at about 2 to 4 times a fresh learner's cost on those four,
  rising with each one, and about 7 times on the twelve problems before them; that cost rose over the first
  few problems held and was not seen to keep rising after."
- Consequence stands as frozen: `combined` is not named a route on reused inputs until the growth rung is
  read. The ground is the sevenfold cost, not unbounded growth.
- May not be said: "scales"; "levels off" as a result; "does not scale"; "never forgets" (0 on 24 seeds bounds
  the per-seed loss rate below about 12%); anything about the engine.

Owed lines:

1. The later problems cost far less than the same-answer problems before them (16 against 80) and climb 16,
   25, 39, 44 from problem 13 to 16. Unexplained; the trend to watch at the growth rung.
2. A plateau claim needs a longer stream and a rule, written first, that can tell a plateau from a climb.

**Platform key (dated line, 2026-12-06, A's condition relayed 05:34Z):** computed in a cloud container on 2026-12-05; that container's exact native sha and BLAS build were not recorded at the time. The current container key is: Linux 6.18.44 x86_64, glibc 2.39, CPython 3.14.6 free-threaded; native module `_native.cpython-314t-x86_64-linux-gnu.so` sha256 62bb43d42ca5bbae2835287e47037b72b280f66e7c3816ffc12e007ed847d601; numpy 2.5.5 / scipy 1.18.1 with scipy-openblas 0.3.34.237.2. If a cross-platform check finds a discrete difference (a crossing or latency flipped by a last-bit float), these results do not transfer automatically to the live brain.
