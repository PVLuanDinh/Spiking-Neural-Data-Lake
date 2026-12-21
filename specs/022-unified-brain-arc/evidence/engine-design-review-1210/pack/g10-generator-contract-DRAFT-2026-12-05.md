# G10 problem generator: CONTRACT (DRAFT r2.2, 2026-12-05)

> **Status: DRAFT r2. Nothing here is frozen.** r1 (commit 9aa5975) was confirmed by reviewers A and B and by
> G2's author. r2 adds the CONVEYOR (section 2a), decided by A and B over three rounds, both signed (relayed
> 2026-12-05 11:07Z), with G2's author's conditions; it replaces r1's three-generation table. The generator is
> built to it (`instruments/problem_generator.py`, scratch only, no learner taught yet). r2 goes to A, B and
> G2's author for a confirming read. UNCERTIFIED; no battery run. Dev block claimed: board line 69.
>
> **r2.1:** r2 and the generator (0820949) were confirmed by A and B (relayed 11:18Z; G2's author's read owed).
> Folded: a home refuses a second FAMILY and a second version as well as a second world (reviewer B: two
> families of one world lay their blocks at different track positions, so one's taught codes would be the
> other's new ones), with a planted red; the three rulings on the build's findings (Q4, G, and one primary on
> v1); the last decision is 15. The dev read's pass lines are in the G10 pre-registration, section 8d.
>
> **r2.2:** G2's author confirmed r2/r2.1 and the generator (re-derived the conveyor from served episodes on
> eight worlds: 0 failures; relayed 11:41Z) with one challenge and two disclosures, all folded in section 2a:
> the id set is now closed in code at the family's last generation (ids of generations 17 to 20 were served
> though no check had seen them), and the two disclosures are written.
>
> **Names.** "G2's author" is the session that wrote the G2 plan and owns the landing branch (it writes the
> dated line on PR 19 and the resolver port). "Luan" is the project owner (G2's open question O1 is Luan's).
>
> **Base and module.** The generator is built on this branch (PR 28, on main at f37dd1bf), as
> `src/snn_data_lake/instruments/problem_generator.py`, beside `instruments/taught_problems.py`. On the landing
> stack the same file is `readout/taught_problems.py`, and its `Problem` class differs from main's (landing
> commit 59d7e1af dropped the `dc.` prefixes inside the same three methods), so the generated branch is added
> as the FIRST statement of each method, an early return; landing's changed lines start one line lower. The
> merge check is the two reds of points A and B(b) (the registered-content digest and the golden digest), run
> on the merged tree by whoever merges second.
>
> Stated plainly, as the reviewers required: the author of the G10 claim would be writing the source of its
> exam. That is acceptable only because (1) the scorer, not the author, draws the confirmatory problems from
> the generator by index, (2) both reviewers confirm the generator before any use, and (3) every plan records a
> digest of the generated content it used.

## 1. Why it is needed, and two facts that shape it

The G10 stream needs many problems: each problem is used by one generation only, and a generation needs its
own TRAIN, KEEP and EXAM problems. The registry has eleven, and they are exposed for G10 after stage 0
(`g10-stage0-result-2026-12-05.md`).

**Fact 1 (stage 0, 8 seeds).** The bare learner solved only the separable problem (`i.S0C0`, the label is the
probe word) inside 320 presentations. The state problem (`i.S1C0`), the capacity problem (`i.S0C1`), `ii.twin`
and `U` were unsolved on every seed. Until growth is bound inside a sitting (T6b, and G3's beta for a second
growing problem on one home), only the SEPARABLE class carries information for G10.

**Fact 2 (corrected in r1; r0 said 37 used and seven free, which was wrong by two).** The learner's input is
52 buckets; a word goes to bucket `crc32(word) % 52`; B1 requires buckets at or above 8. That leaves 44. The
eleven registered problems use 39 of them (39 words, one per bucket). **Five buckets are free: 10, 12, 36, 39,
46.** Bucket 13 is `jaw` and 42 is `fir`. Counted two ways by G2's author on the landing stack (the five bucket
dictionaries; every word of every episode at seeds 8000 to 8002) and recounted by this thread over every
episode on this branch. From here on the count is printed by the generator's self-check and asserted there; it
is never typed. A generator whose families must be disjoint from every registered word would have five words.

## 2. The four questions, as ruled by both reviewers (2026-12-05)

**Q1. Reuse of the registered problems' buckets: YES, with B1 narrowed.** Wording (G2's author): "disjoint
from every registered family, and from every other world, taught on the same home; inside one world sharing is
by design and Q3's one-label-per-code rule governs it". Conditions:
1. Mechanized. The generator exposes each id's bucket set and a same-home check. What a home was taught is
   never a second record that could disagree: on a home with a lake it is DERIVED from the rows the home
   already holds, keyed by problem id (that half is in G2's author's resolver port); on the exam path, which
   has no lake of its own, it is the scorer's own sealed list of the ids sat under that store. The exam driver
   refuses a home whose history holds a registered problem, another world, another family or another version;
   a registered problem refuses a home that holds a generated one. Each refusal has a planted red. The live posed
   door gets the same refusal in G2's author's resolver port.
2. The world map is defined on CODES (buckets): one word per bucket per world. The generated word list
   excludes the 39 registered words, so a generated word is never a registered word even where it shares a
   bucket with one.
3. G2's author writes the dated line on PR 19 once both reviewers confirm this revision.

**Q2. What v1 may and may not be read as.** v1 is the separable class with no growth. It runs now as a
SHAKE-DOWN: pilot, prices, A/A read, keep-rule mechanics.
- Carried against amnesic on v1 is reported as a named floor, in these words: "carried weights are reused, no
  growth". It fills no rung and does not enter G10's claim sentence. "Compounding" and rung 1 proper wait for a
  stream whose classes need growth.
- The self-tuning rung may be read on v1 only under the name "tunes its readout learning rate, no growth". It
  is INCONCLUSIVE if the exercised precondition (the live-knob gate) or the Q4 crossover fails. It enters
  G10's unqualified claim sentence only after it is repeated on the growth stream. It never earns "recursive".
- Cost on NEW codes is a co-primary beside overall cost: the rung is MET only if both hold (B's rule; A did
  not object in round 2). Order of reading: new-code cost first, overall cost second.
- The world runs out: 44 codes. r1 counted every problem as spending new codes and got three generations.
  r2's conveyor (section 2a) spends the track by TRAIN only and holds 17 generations. The private-codes design
  (three generations) remains the fallback named in 2a.
- Two other ways out were named and NEITHER is taken. (i) Later problems made wholly of met codes: a separable
  learner answers those at first read, so cost would read zero by lookup. (ii) Unseen combinations under one
  hidden rule: both reviewers and G2's author ruled it does not remove the ceiling on this learner and only
  repeats the named floor; G2's open question O1 is not put to Luan for G10's sake.
- v1 stays a shake-down and price read; the qualified rung is expected INCONCLUSIVE (one EXAM problem per
  generation is a single draw; the selector may lock).

**Q3. One world per stream: YES.** Each seed has its own world: world number = the seed's position in its
claimed block (first seed 0), a rule written here before any data; the same world for every arm of that seed.
The scorer applies the rule; it does not choose. On this stream never-forgetting reads "not tested under
conflict", never MET. Two requirements: (1) a PLANTED FORGETTING ARM (weights decayed between generations)
that the no-forgetting check (D4) is seen to fail; (2) the generator reports, per stream, how often a bucket is
a context word in one problem and the labelled word in another (B's interference measure, which replaced a
separate shared-context family).

**Q4. The planted shift: YES, no relabel.** r1 closed the candidate list as (a) items per problem, (b) the
share of items already met, (c) both. FINDING while building the conveyor, for the confirming read: under the
conveyor a problem's labelled words are always unmet, so every item is a new-code item and (b) and (c) cannot
be expressed without lookup items (way (i)); and eight items per problem needs four fresh context words per
use of a block, which the early generations do not have. v1 therefore generates two item counts, 2 and 4, and
ONE shift candidate remains: the item count changes at generation 8 (families `sep34` and `sep43`). RULED
by both reviewers (11:18Z): accepted; both directions are read on the dev seeds; the claim stream is the one
with the larger crossover against across-seed noise, tie to `sep34`; the other is descriptive only; no new
candidate after the read except by dated amendment on fresh seeds. The
direction expected of each is written in the pre-registration before the dev read. Required on FRESH dev seeds:
a crossover in the best rate larger than the across-seed noise; otherwise TUNED-FIXED is INCONCLUSIVE.

**Losing positions (recorded).** A: "nothing counts before growth" (answered by the named floor and the
qualified name). A: a separate shared-context family (replaced by B's interference measure).

**Scale flag carried from the one-grower review (for the growth stream, not v1).** The beta read on G3's two
capacity problems may not transfer to generated problems. (A second flag, "three budgets per home stops growth
at the fourth spending problem", was WITHDRAWN by reviewer A on 2026-12-05 11:06Z: the ledger counts budgets
drawn per problem lifetime, not per home.)

## 2a. The conveyor (both reviewers, three rounds, signed 2026-12-05; G2's author's conditions folded)

**The finding behind it.** The carried home is taught only the TRAIN problems. KEEP, EXAM and the fork's
mini-generation are taught on copies that are discarded; only a verdict or a cost returns. So only TRAIN
spends the world's codes.

**The rule.** Each world has one fixed track of its 44 codes, labels alternating along it. After a short
prefix (the first taught problem's context words) it runs in BLOCKS of two codes, one of each label. A
problem's two labelled words are one block; its context words are met codes behind the frontier.

| slot | role | sat or taught on | labelled block | context words are met by |
|---|---|---|---|---|
| 0 | TRAIN of generation g | the carried home | g | TRAIN through g - 1 |
| 1, 2 | KEEP at decision g | a fork taught TRAIN through g + 1 (its mini-generation) | g + 2, g + 3 | the fork |
| 3, 4 | REDRAW (keep-reversal reading) | as KEEP | g + 2, g + 3 | the fork |
| 9 | EXAM of generation g | a copy of the home after TRAIN g | g + 4 | TRAIN through g |

The fork's mini-generation at decision g teaches slot 0 of generation g + 1; it has no id of its own. So a
block is EXAM-new in exactly one exam, then KEEP-new at two decisions, then the mini's, then taught by TRAIN.
The order never reverses. There is no never-taught reserve and no shared reserve. The exam that judges
decision g is generation g + 1's. The last generation (16) takes no decision: the last decision is 15, its
mini-generation is TRAIN 16, and generation 16's KEEP and REDRAW ids are defined and never used. At the
shift, decision 7's forks are taught the post-shift TRAIN 8 while its KEEP problems are the old shape; the
adaptation gap counts from decision 8.

**Stream length.** 21 blocks; the last generation is the one whose EXAM block is the last block: **17
generations** for every v1 family (printed by the self-check, not typed).

**Everything is in the id.** `gen.<family>.v1.w<world>.i<index>`, index = 10 x generation + slot. The family
fixes every content-changing number; none is an argument. v1's closed table:

| family | items per problem | shift |
|---|---|---|
| `sep3` | 2 (3 words) | none |
| `sep4` | 4 (4 words) | none |
| `sep34` | 2, then 4 from generation 8 | planted |
| `sep43` | 4, then 2 from generation 8 | planted |

Fixed for all of v1: block 2 codes, KEEP zone 2 blocks, 2 KEEP and 2 REDRAW slots, 1 EXAM slot, shift at
generation 8. Which context window each slot takes is a per-family table of distances in the source, found by
search so that no text of a world appears under two ids. The id set is closed: an undefined slot, an unknown
family, a slot whose context window does not exist yet (the 4-item REDRAW slots before generations 1 and 2)
and an index past the world's end are all refused. The track is drawn from a string-keyed stream built from
the version and the world number, never an integer that could equal a registered seed.

**Reds, from the ids alone (built, `check_conveyor` and `check_texts`, each with a planted violation seen to
fire).** No code is new in both a KEEP, REDRAW or mini problem and the EXAM problem of the same generation. No
EXAM-new code has appeared in any sat problem of an earlier generation. A KEEP-new code is never EXAM-new
later. No KEEP-new code is in the mini's problem of the same decision. Every labelled word is unmet and every
context word met, by the learner the problem is given to. No text under two ids of one world. The per-world
witness reads every item of every id the version defines.

**What must be stated and checked (reviewers).**
1. Effective KEEP count. A decision has TWO KEEP problems on two different blocks, so the count of KEEP
   problems and the count of independent new-code pairs agree: two. The REDRAW slots re-pair the same two
   blocks with other context words; they are not independent of the KEEP slots and are read only as the
   keep-reversal reading. The keep margin and that reading are sized on two.
2. The seed is the unit. No test treats generations as independent: neighbouring generations share codes.
3. Dev checks, pass lines written in the pre-registration before the read: late generations still have cost
   to lose; the gap between KEEP cost and EXAM new-code cost is reported by generation; the positive control
   and the floor check are read for TRAIN slots and sat slots separately.
4. Exchangeability (G2's author). Chooser state, not weights, can carry outcomes on codes that return as
   "new". (a) Named limit in the claim: **"new means unmet by the carried home, not never used by the
   instrument"**. (b) A dev check, pass line written first: cost on a fresh learner does not depend on WHICH
   unmet codes are used (another world's code order, same schedule), with a planted non-exchangeable code the
   check must catch. (c) If (b) fails, the private-codes design (three generations) is the only one that may
   carry an EXAM reading.
5. A planted red that one sat sitting taught on a copy leaves the carried home byte-identical (learner state
   and anything it persists). OWED on the engine binder (PR 44), where homes exist.
6. The exercised precondition is checked; INCONCLUSIVE if the selector locks. What is guarded is a selection
   leak, not a label leak.

**The id set is closed in code (G2's author's challenge, fixed).** `resolve` serves exactly the ids of
`all_ids`: a generation at or past the family's count (17) is refused for every slot, so nothing is served
that the digest, the text check and the witness did not see. A red enumerates every index 0 to 999 of every
family and compares the served set with `all_ids`.

**Two disclosures (G2's author).**
1. `same_home` enforces four things only: registered against generated, family, version, world. It accepts a
   repeated id and ids out of order; the SCHEDULE (which generation follows which) is the harness's to keep,
   and the sealed scorer separately refuses a repeat sitting. If the schedule is ever to be enforced at the
   home, the generator will export a pure function from an id to the buckets that must be unmet and the
   buckets that must be met; it does not today.
2. KEEP 1 and KEEP 2 are NOT exchangeable on one axis. In the 2-item shape (`sep3`, and `sep34` before the
   shift) the context word's own label bit is constant by slot for generations 1 to 16: EXAM 0, KEEP 1 0,
   KEEP 2 1, TRAIN 0. In the 4-item shape every slot has one context word of each label. Any reading that
   pools or compares KEEP 1 with KEEP 2, or KEEP with EXAM, in the 2-item shape carries that asymmetry, and
   item 4's exchangeability check does not cover it.
Also: `sep3` and `sep34` serve identical item sets for generations 0 to 7, so `sep3` is the exact unshifted
twin of `sep34` up to the shift and is usable as the shift's control.

**Keep-reversal reading with fewer than two REDRAW problems (written before any stream data).** The 4-item
REDRAW slots do not exist before generations 1 and 2. A decision contributes to the keep-reversal reading only
if both of its REDRAW problems are defined; in the 4-item shape that is from decision 2. Earlier decisions
contribute nothing to that reading and are counted as "not read", never as "no reversal".

**Owed precondition of any stream pilot.** Item 5 above (one sat sitting on a copy leaves the carried home
byte-identical) on the engine binder, PR 44.

**Losing positions on the track.** One shared reserve past the frontier (this thread's first proposal). A
fixed never-taught KEEP reserve (B, then A). An EXAM zone wider than one exam's codes (A). Strict private
codes for v1 (r1's table; kept as the fallback in 4(c)).

## 3. The contract, against G2's author's points A to K

**A. One mechanism.** A generated problem is a `Problem` of the existing class in
`readout/taught_problems.py`, with one new `kind`. No second problem type, registry, split scheme or solved
predicate. The eleven registered problems and every vocabulary constant stay byte-identical; the generator
only adds. Two reds: one pins the registered bucket dictionaries' digest; one compares the content digest
(J's function) of the eleven registered ids at fixed seeds with a value committed BEFORE the generator's
commit. The "one new kind" touches three methods of `Problem` in `instruments/taught_problems.py` and nothing
else in that file but one import line: `_items`, `_episode` and `label` each gain one branch for kind `gen`
that calls the generator, as the method's first statement; `__init__` (line 59) is unchanged because the id carries everything. `PROBLEMS`
is not touched; generated problems are built by `problem_generator.problem(id)`.

**B. Identity from the id alone.** (r2: the family field now carries the shape and the shift; see 2a.) Id format: `gen.<family>.<version>.<world>.<index>`, for example
`gen.sep4.v1.w3.i160` (generation 16, slot 0; the last generation) (prefix `gen.`, not `g10.`: a permanent id does not name a consumer). Family names the class; version names the generator's code version; world and index are
whole numbers. Everything about the problem (its words, items, labels) is a pure function of the id. No run
seed enters identity. An id is permanent and never reused; a change to the generator's output is a new
version, and old versions stay rebuildable. A red rebuilds a problem in a fresh process from its id and
compares content digests. Three conditions from G2's author: (a) only the canonical string is an id (fixed
field order, no leading zeros, lower case); the parser refuses anything else, with a red; (b) each version
commits a golden content digest for a fixed id list (v1: every id of every family of world 3, at seeds 0
and 1, committed in `tests/test_problem_generator.py`), and a red rebuilds and compares, which is what "old
versions stay rebuildable" means; (c) ids arrive from lake rows, so world is bounded to 0 through 999 and
index to 0 through 999, and an out-of-range id is refused. The port of the three lookups (`posed_problem.py`, `growth_loop.py`, `brain.py`)
from a fixed dictionary to a resolver is G2's author's own commit; this thread does not edit those files, and
until that port lands generated problems go ONLY through the sealed exam and the taught-problem reader
(reviewers' condition).

**C. Splits.** Every generated problem keeps teach, validation and future with the existing offsets, and four
passes for validation and future. It has no `future_d`. TRAIN, KEEP and EXAM partition PROBLEMS, by index
ranges fixed in the plan, never presentations of one problem. The share of items already met is pinned for
EXAM problems too, not only TRAIN and KEEP (reviewers' condition).

**D. Solved predicate.** Unchanged.

**E. Budget.** Unchanged. The generator sets no budget value.

**F. Construction checks, each with a constructed red seen to fire.** Per family: B1 (distinct buckets, at or
above 8, ranks by position, at most six words, every text of firewall kind `reject`), with the disjointness
clause as Q1 is ruled. "At most six words" and eight items are reconciled so: an item is a probe TEXT of two
words, one labelled word and one context word; a problem has two labelled words (one per label) and one or
two context words, so three or four words give two or four items (r2: the eight-item level is not generated
in v1, see Q4); B2 (a witness through the real `route_text`); B12 (a learning-off read leaves the
learner's state byte-identical). No held-out-combination family is proposed, so B13 and B14 do not arise;
accepted by G2's author for as long as every split presents the same items. The B2 witness is one weight
setting per WORLD that reads every item of that world correctly through the real `route_text`, run for each
world used, not sampled.

**G. Class declared and proven.** v1 generates ONE class: separable (the incumbent solves it with zero
growth), measured as G2's section 2.3 measures it. Difficulty spread INSIDE that class, each level proven on
dev seeds before use: items per problem, 2 or 4 only (no eight-item level; ruled 11:18Z), each with its own
positive control and floor read. One primary on v1 (ruled): "on v1 every item is a new-code item, the two
readings coincide by construction and count once; the co-primary returns unchanged on any stream with met
labelled words."  Each
level owes a FLOOR check (it is not free on a fresh learner: a fresh learner does not solve it at the minimum
possible presentations) as well as the positive control. The
capacity and state classes are named for a later version and are not generated until growth binds; when they
are, each owes the incumbent-fails reading and a sized control.

**H. Channel.** Posed through `correct` and `route` only, never `chat()`. Labels ride on probes only.

**I. Seeds.** The generator's own dev block, claimed on the board before any learner touches a generated
problem, outside every range G2's author listed, each at most 999,999.

**J. Digest.** Two recorded fields, never one folded hash: the generator's source blob sha, and
`set_digest(ids, seeds)`: sha256 over every episode (texts, roles, labels) of every split of
every listed problem at the listed seeds, the sorted word list it chose from and the world's code-to-word
and code-to-label maps. Each plan records it. A red
changes one label and sees the digest move.

**K. House rules.** As `instruments/delayed_cue.py`: deterministic, ASCII prints, builds no brain, touches no
lake, lives in the governed tree, registered in `REGIONS` and `run_selfchecks.py`; while nothing on a live
path calls it, a dormancy exemption row with a reason lands in the same commit. Vocabulary is chosen as R0 chose it: first fit over a
fixed sorted word list, recorded.

## 4. Required before any stream pilot (reviewers, 2026-12-05)

1. Positive control on dev seeds, pass line written before the read: at least 7 of 8 generated KEEP and EXAM
   problems are solved by this learner inside the cap at some rate in 0.02 to 0.20. Stage 0 failed this for
   five of six registered problems.
2. The planted shift changes which rate is best (Q4).
3. Built to G2's frozen text; any difference is a dated G2 amendment. A new family is an addition in any case,
   so G2's author writes the dated line on PR 19 once both reviewers confirm this contract. G2's bars and
   campaigns are unchanged, and G2 runs nothing on generated problems.
4. If an EXAM family is ever read as a G2 generalization claim, G2's open question O1 goes to Luan
   first. G10 reads EXAM only as cost to solve a new problem.

## Sample size (P1)

This contract reads no data and sizes no claim. Its two dev measurements in section 4 (the positive control
and the shift check) are descriptive reads on a dev seed block that is not yet claimed; neither is a claim
contrast. Stated so that nothing is left implied:

- Measured SD: none exists for generated problems. Stage 0 measured the registered problems only (eight seeds,
  five of six problems unsolved inside the presentation cap), which says nothing about a generated family.
- Effect and target: no effect is tested here. The positive control's target is at least 7 of 8 problems
  solved at some rate in the range; the crossover's noise band is OWED in the G10 pre-registration before the
  dev block is read.
- Looks and spending: no sequential test, so no spending function; each dev measurement is read once, on a
  seed count written in the pre-registration before the read.
- Futility: if the positive control fails on the dev block, the family is not used and the contract returns to
  both reviewers; no second read on the same seeds.
- Cap: the dev block's size is its cap, fixed when the block is claimed.

## 5. What this contract does not do

It claims no seed, changes no registered problem, and sets no campaign value. The numbers it
will need (items per problem, the share already met, the world's size, index ranges) are pinned in the G10
pre-registration after the dev measurements above.

## Dated line, 2026-12-05: testbed-only family `new4`

Added for the shared-weights testbed (`g10-shared-weights-testbed-PLAN-2026-12-05.md`, r2): 4 words per
problem, all unmet, TRAIN slot only, 11 problems per world, no code shared between problems. It is not in
`FAMILIES`, rides no conveyor, and is TESTBED-ONLY: `problem_generator.testbed_only` exports the mark, the
sealed scorer refuses it, and it carries no reading. The four original families' golden digest is unchanged
(red); `new4` has its own. Confirmed by G2's author on the condition that the mark is exported in code.
