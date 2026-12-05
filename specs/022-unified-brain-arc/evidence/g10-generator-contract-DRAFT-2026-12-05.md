# G10 problem generator: CONTRACT (DRAFT r1, 2026-12-05)

> **Status: DRAFT r1. Nothing here is frozen.** r0 (commit f92738b) was decided by reviewers A and B over two
> rounds, both signed (relayed 2026-12-05 10:59Z), and read by G2's author against points A to K (relayed
> 11:00Z: C, D, E, H, I met as written; A, B, F, G, J, K met with conditions; Q1 yes with five conditions; one
> fact wrong, corrected below). r1 folds all of it and goes back to A, B and G2's author. UNCERTIFIED; no
> battery run. No seed is claimed by this file; fresh dev seeds are claimed on the board first.
>
> **Names.** "G2's author" is the session that wrote the G2 plan and owns the landing branch (it writes the
> dated line on PR 19 and the resolver port). "Luan" is the project owner (G2's open question O1 is Luan's).
>
> **Base and module.** The generator is built on this branch (PR 28, on main at f37dd1bf), as
> `src/snn_data_lake/instruments/problem_generator.py`, beside `instruments/taught_problems.py`. On the landing
> stack the same file is `readout/taught_problems.py`; the merge carries the edits across the rename.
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
1. Mechanized. The generator exposes each id's bucket set and a same-home check. A home records the families
   it was taught. The exam driver refuses a home whose history holds a registered problem or another world; a
   registered problem refuses a home that holds a generated one. Each refusal has a planted red. The live posed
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
- The world runs out, and this is the same ceiling the generator was meant to remove (G2's author's
  structural point; A and B asked for the arithmetic). A world has at most 44 codes. A problem of `w` words
  with share `s` already met spends `ceil((1 - s) * w)` new codes; the first generation has met nothing. With
  five problems per generation (one TRAIN, three KEEP, one EXAM; the next generation's TRAIN doubles as the
  fork's problem):

  | items | words | new codes, first generation | each later one (s = 0.5) | generations inside 44 |
  |---|---|---|---|---|
  | 2 | 3 | 15 | 10 | 3 (35 spent) |
  | 4 | 4 | 20 | 10 | 3 (40 spent) |
  | 8 | 6 | 30 | 15 | 1 (the second needs 45) |

  More KEEP problems per decision, or redrawn KEEP problems for the keep-reversal reading, shorten it further.
  **So the v1 stream is THREE generations at most, at two or four items.** The exact parameters are written in
  the G10 pre-registration before the dev read, and the dev read must show the last generation still has cost
  to lose, or the stream is shortened.
- Two ways out were named, and r1 takes NEITHER. (i) Later problems made wholly of met codes: a separable
  learner answers those at first read, so cost would read zero by lookup; rejected. (ii) Multi-word items under
  one hidden rule with EXAM texts as unseen combinations: that is the unseen-items reading, and G2's open
  question O1 goes to Luan before it may be used; not used here. The longer stream is the growth stream.
- Consequence, stated: three generations cannot exercise the lock-in readings or a windowed trial of the
  chooser's own values, and give the selector two decisions. v1 is a shake-down of the machinery and a price
  read; whether rung 2 under its qualified name is readable at all on three generations is decided by the dev
  read and the sizing, and the expected answer is INCONCLUSIVE.

**Q3. One world per stream: YES.** Each seed has its own world: world number = the seed's position in its
claimed block (first seed 0), a rule written here before any data; the same world for every arm of that seed.
The scorer applies the rule; it does not choose. On this stream never-forgetting reads "not tested under
conflict", never MET. Two requirements: (1) a PLANTED FORGETTING ARM (weights decayed between generations)
that the no-forgetting check (D4) is seen to fail; (2) the generator reports, per stream, how often a bucket is
a context word in one problem and the labelled word in another (B's interference measure, which replaced a
separate shared-context family).

**Q4. The planted shift: YES, no relabel.** The candidate list is closed here, before any dev run: (a) items
per problem, (b) the share of items already met, (c) both together. The direction expected of each (which rate
it should favour) is written in the pre-registration before the dev read. Required on FRESH dev seeds: a
crossover in the best rate that is larger than the across-seed noise; otherwise TUNED-FIXED is INCONCLUSIVE.

**Losing positions (recorded).** A: "nothing counts before growth" (answered by the named floor and the
qualified name). A: a separate shared-context family (replaced by B's interference measure).

**Scale flags carried from the one-grower review (for the growth stream, not v1).** The beta read on G3's two
capacity problems may not transfer to generated problems. Three budgets per home stops growth at the fourth
spending problem.

## 3. The contract, against G2's author's points A to K

**A. One mechanism.** A generated problem is a `Problem` of the existing class in
`readout/taught_problems.py`, with one new `kind`. No second problem type, registry, split scheme or solved
predicate. The eleven registered problems and every vocabulary constant stay byte-identical; the generator
only adds. Two reds: one pins the registered bucket dictionaries' digest; one compares the content digest
(J's function) of the eleven registered ids at fixed seeds with a value committed BEFORE the generator's
commit. The "one new kind" touches three methods of `Problem` in `instruments/taught_problems.py` and nothing
else in that file: `_items` (line 74), `_episode` (line 82) and `label` (line 91) each gain one branch for kind
`gen` that calls the generator; `__init__` (line 59) is unchanged because the id carries everything. `PROBLEMS`
is not touched; generated problems are built by `problem_generator.problem(id)`.

**B. Identity from the id alone.** Id format: `gen.<family>.<version>.<world>.<index>`, for example
`gen.sep.v1.w3.i17` (prefix `gen.`, not `g10.`: a permanent id does not name a consumer). Family names the class; version names the generator's code version; world and index are
whole numbers. Everything about the problem (its words, items, labels) is a pure function of the id. No run
seed enters identity. An id is permanent and never reused; a change to the generator's output is a new
version, and old versions stay rebuildable. A red rebuilds a problem in a fresh process from its id and
compares content digests. Three conditions from G2's author: (a) only the canonical string is an id (fixed
field order, no leading zeros, lower case); the parser refuses anything else, with a red; (b) each version
commits a golden content digest for a fixed id list, and a red rebuilds and compares, which is what "old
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
words, one labelled word and one context word; a problem has two labelled words (one per label) and one, two
or four context words, so three, four or six words give two, four or eight items; B2 (a witness through the real `route_text`); B12 (a learning-off read leaves the
learner's state byte-identical). No held-out-combination family is proposed, so B13 and B14 do not arise;
accepted by G2's author for as long as every split presents the same items. The B2 witness is one weight
setting per WORLD that reads every item of that world correctly through the real `route_text`, run for each
world used, not sampled.

**G. Class declared and proven.** v1 generates ONE class: separable (the incumbent solves it with zero
growth), measured as G2's section 2.3 measures it. Difficulty spread INSIDE that class, each level proven on
dev seeds before use: items per problem (2, 4, 8) and the share of items already met in the stream. Each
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
