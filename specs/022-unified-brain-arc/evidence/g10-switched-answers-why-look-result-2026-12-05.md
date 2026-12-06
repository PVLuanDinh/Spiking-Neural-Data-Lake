# G10 testbed: why the switched answers are not learned under the freeze — fixture look, result (2026-12-05)

UNCERTIFIED draft, not to merge. Report-only: changes no label of amendment 2, fills no rung, decides
nothing. Unread by the reviewers. Criteria: `g10-switched-answers-why-look-CRITERIA-2026-12-05.md` (confirmed
by both reviewers at c89303e; the reads are unchanged since). The look's script was committed before its launch (commits e4cbec4 and the one after it) and RETIRED from
the tree after it, because the P4c ratchet allows no script outside the governed tree; it stays readable in
the branch history at bc64565 under the look's folder. ONE launch (40 s), every result printed:
`g10-switched-answers-why-look/printed.jsonl` (24 lines) and `rows.json`. Fixture seeds 7 and 8900, world 0,
three problems, the third with INTEROCEPT and MEMORY. No dev seed was read.

"Seen on both" below always means: on seed 7 AND on seed 8900, of which ONE is an unseen seed (seed 7 as built
had been seen while building; no variant had been run on either seed).

## R0, reproduction — seen on both, both cells

With every switch off the look's learner gives the instrument's own costs on all four (seed, cell) pairs
(7: 24, 4, 320; 8900: 28, 16, 320; `matches_instrument` true four times). The switched problem is unsolved at
320 and every end answer is GREET or GOAL.

## R1, the prediction that could fail — HELD, seen on both, both cells

| variant | switched problem (cost; seed 7, seed 8900) | earlier items lost of 8 (7, 8900) |
|---|---|---|
| RELEASE (fillers no longer put back) | solved; 24, 12 (both cells) | 8, 8 (both cells) |
| NEVER (fillers never trained) | solved; 16, 8 (both cells) | 0, 0 (both cells) |

The frozen-filler explanation is not refuted: releasing the filler lines lets the new pair overtake. RELEASE
pays for it with every earlier item on both seeds; NEVER pays nothing.

## R2, the two one-sided releases — "either release suffices", seen on both, both cells

| variant | switched problem (cost; `protect.full` 7, 8900; `fillfreeze` 7, 8900) | earlier items lost of 8 |
|---|---|---|
| NEW-ROWS-FREE (put-back skipped on INTEROCEPT's and MEMORY's rows only) | solved; 40, 24; 32, 24 | 7, 8; 7, 8 |
| OLD-ROWS-FREE (put-back skipped on GREET's and GOAL's rows only) | solved; 20, 16; 20, 16 | 0, 0; 0, 0 |

By the readings fixed beforehand this is "solved under both = either release suffices". Reviewer B's
hypothesis is supported as far as it goes: with the new pair's own rows free the problem is learned. It is
not the only block: freeing the old pair's rows alone also suffices.

**The line reviewer B asked to be named (R4 for NEW-ROWS-FREE):** it loses 7 or 8 of the 8 earlier items on
both seeds in both cells. On these fixtures the candidate rule "put back only on rows of answers already
taught" learns the new answers and forgets the old problems. The weights say how: the new pair's summed weight
on the always-on filler lines rises from about 1.1 to about 3.0, above the old pair's frozen 2.7, so the new
pair then answers the earlier problems' texts too. OLD-ROWS-FREE goes the other way (the old pair's filler
weight falls from about 2.7 to about 1.3, level with the new pair's 1.1) and lost nothing here; note it also
leaves the old pair's earlier word lines unprotected, and this stream has only two earlier problems.

## Weights as built (seen on both, both cells)

Before the switched problem: filler weight GREET and GOAL about +2.6 to +2.7, INTEROCEPT and MEMORY about
+1.1; smallest drive gap (correct new answer minus best old answer) about -1.1 to -1.2. At the cap of 320:
filler weights unchanged on all four neurons (they are put back); the old pair's weight on the problem's word
lines driven down (from about +1 to between -1.0 and 0.0), the new pair's up (to about +2.0 to +2.5); gap
-0.41, -0.20 (seed 7), -0.37, -0.16 (seed 8900). Still negative: the word lines alone did not close a filler
lead of about 1.6.

## R3, slow or blocked — "not within 800 passes, no progress seen", seen on both, both cells

One run per cell per seed at 3,200 presentations: unsolved on all four; all end answers GREET or GOAL. Gap at
320 and at 3,200: `protect.full` -0.41 and -0.41 (seed 7), -0.37 and -0.47 (seed 8900); `fillfreeze` -0.20
and -0.25, -0.16 and -0.19. No gap shrank by half; none shrank at all. By the fixed line: "no progress seen".
The gap closed most of the way in the first 320 presentations (from about -1.2) and then stopped.

## R4, retention under each variant

In the tables above. As built: 0 lost. NEVER: 0. OLD-ROWS-FREE: 0. RELEASE: 8 of 8. NEW-ROWS-FREE: 7 or 8
of 8.

## What this look says and does not say

Seen on two fixture seeds (one unseen), three problems: the block is the frozen lead of the old pair on the
always-on filler lines; the word lines of one problem cannot overcome it within 800 passes; any release of
that lead lets the new pair be learned; releases that let the NEW pair gain filler weight forget the earlier
problems, while never training the fillers, or lowering the old pair's lead, did not. It names no rule as
shown, renames no label, and says nothing for dev seeds. Two variants that lost nothing here (NEVER, which is
amendment 3's judged `combined` for `protect.full`; and OLD-ROWS-FREE) are candidates only. Under amendment
3 r1 the look may add at most one reported cell; the author's candidate is OLD-ROWS-FREE (put-back skipped on
the rows of answers a new problem does NOT use), for the reviewers to accept or drop.

## Sample size (P1)

Two fixture seeds; no inferential claim. Measured SD: none taken. Effect: none claimed. Target: none. Looks:
one launch. Spending: none. Futility: every variant is printed, including any that shows nothing. Cap: the
two fixture seeds.

**Platform key (dated line, 2026-12-06, A's condition relayed 05:34Z):** computed in a cloud container on 2026-12-05; that container's exact native sha and BLAS build were not recorded at the time. The current container key is: Linux 6.18.44 x86_64, glibc 2.39, CPython 3.14.6 free-threaded; native module `_native.cpython-314t-x86_64-linux-gnu.so` sha256 62bb43d42ca5bbae2835287e47037b72b280f66e7c3816ffc12e007ed847d601; numpy 2.5.5 / scipy 1.18.1 with scipy-openblas 0.3.34.237.2. If a cross-platform check finds a discrete difference (a crossing or latency flipped by a last-bit float), these results do not transfer automatically to the live brain.
