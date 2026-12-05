# G10 problem generator: CONTRACT (DRAFT r0, 2026-12-05)

> **Status: DRAFT. No code exists. Nothing here is frozen.** Written by the G10 thread for reviewers A and B and
> for G2's author (the landing owner), who reviews it against that author's points A to K. Code starts only
> after both reviewers confirm. UNCERTIFIED; no battery run. No seed is claimed by this file.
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

**Fact 2 (counted in code on the landing stack, not assumed).** The learner's input is 52 buckets; a word goes
to bucket `crc32(word) % 52`; B1 requires buckets at or above 8. That leaves 44. The eleven registered problems
use 37 of them. **Seven buckets are free: 10, 12, 13, 36, 39, 42, 46.** A generator whose families must be
disjoint from every existing family's words (point F as written) has seven words to build with.

## 2. Open questions, each with a recommendation (for A, B and the owner)

**Q1. May generated families reuse the buckets of the eleven registered problems?** Recommended: YES, under a
narrowed B1 for generated families: "disjoint from every family TAUGHT ON THE SAME HOME". A G10 home is never
taught a registered problem (they are exposed for G10), and G2 runs nothing on generated problems, so no
learner ever holds both. This needs the owner's dated line on PR 19. The alternative (seven words) gives too
few distinct problems for any stream.

**Q2. What does "compounding" mean on a learner with one weight per bucket and label?** With no growth, a
carried brain can only be faster on a later problem if that problem shares input codes with earlier ones.
Recommended: say so in the claim. A generated problem draws a stated share of its items from codes already met
in the stream and the rest new. Rung 1's sentence then reads "from fewer presentations on problems that reuse
part of what it had met", and the share is pinned before data. The alternative is that rung 1 waits for growth.

**Q3. One consistent world, or independent problems?** Recommended: ONE hidden word-to-label map per stream
(a "world"), fixed by the family and its index. Two problems of a stream never give the same code two labels.
Otherwise a later problem must overwrite an earlier one in a learner with one weight per bucket and label, and
the never-forgetting check (D4) would fail by construction, not by anything the brain did.

**Q4. What is the planted shift?** It may not change a label already taught (Q3). Candidates, to be measured
on dev seeds before any stream pilot: the number of items per problem; the share of items already met. The
required check (reviewers, 2026-12-05) stands: the shift must change which learning rate is best, shown on dev
seeds, or the stream is changed before freeze.

## 3. The contract, against the owner's points A to K

**A. One mechanism.** A generated problem is a `Problem` of the existing class in
`readout/taught_problems.py`, with one new `kind`. No second problem type, registry, split scheme or solved
predicate. The eleven registered problems and every vocabulary constant stay byte-identical; the generator
only adds. A red pins the registered bucket dictionary's digest.

**B. Identity from the id alone.** Id format: `g10.<family>.<version>.<world>.<index>`, for example
`g10.sep.v1.w3.i17`. Family names the class; version names the generator's code version; world and index are
whole numbers. Everything about the problem (its words, items, labels) is a pure function of the id. No run
seed enters identity. An id is permanent and never reused; a change to the generator's output is a new
version, and old versions stay rebuildable. A red rebuilds a problem in a fresh process from its id and
compares content digests. The port of the three lookups (`posed_problem.py`, `growth_loop.py`, `brain.py`)
from a fixed dictionary to a resolver is the owner's own commit; this thread does not edit those files, and
until that port lands generated problems are used only through the sealed exam and the taught-problem reader.

**C. Splits.** Every generated problem keeps teach, validation and future with the existing offsets, and four
passes for validation and future. It has no `future_d`. TRAIN, KEEP and EXAM partition PROBLEMS, by index
ranges fixed in the plan, never presentations of one problem.

**D. Solved predicate.** Unchanged.

**E. Budget.** Unchanged. The generator sets no budget value.

**F. Construction checks, each with a constructed red seen to fire.** Per family: B1 (distinct buckets, at or
above 8, ranks by position, at most six words, every text of firewall kind `reject`), with the disjointness
clause as Q1 is ruled; B2 (a witness through the real `route_text`); B12 (a learning-off read leaves the
learner's state byte-identical). No held-out-combination family is proposed, so B13 and B14 do not arise.

**G. Class declared and proven.** v1 generates ONE class: separable (the incumbent solves it with zero
growth), measured as G2's section 2.3 measures it. Difficulty spread INSIDE that class, each level proven on
dev seeds before use: items per problem (2, 4, 8) and the share of items already met in the stream. The
capacity and state classes are named for a later version and are not generated until growth binds; when they
are, each owes the incumbent-fails reading and a sized control.

**H. Channel.** Posed through `correct` and `route` only, never `chat()`. Labels ride on probes only.

**I. Seeds.** The generator's own dev block, claimed on the board before any learner touches a generated
problem, outside every range the owner listed, each at most 999,999.

**J. Digest.** `set_digest(ids, seeds)`: sha256 over every episode (texts, roles, labels) of every split of
every listed problem at the listed seeds, plus the generator's own source blob. Each plan records it. A red
changes one label and sees the digest move.

**K. House rules.** As `instruments/delayed_cue.py`: deterministic, ASCII prints, builds no brain, touches no
lake, lives in the governed tree, self-check registered. Vocabulary is chosen as R0 chose it: first fit over a
fixed sorted word list, recorded.

## 4. Required before any stream pilot (reviewers, 2026-12-05)

1. Positive control on dev seeds: most generated KEEP and EXAM problems are solved by this learner inside the
   cap at some rate in 0.02 to 0.20. Stage 0 failed this for five of six registered problems.
2. The planted shift changes which rate is best (Q4).
3. Built to G2's frozen text; any difference is a dated G2 amendment. A new family is an addition in any case,
   so the owner writes the dated line on PR 19 once both reviewers confirm this contract. G2's bars and
   campaigns are unchanged, and G2 runs nothing on generated problems.
4. If an EXAM family is ever read as a G2 generalization claim, G2's open owner question O1 goes to the owner
   first. G10 reads EXAM only as cost to solve a new problem.

## Sample size (P1)

This contract reads no data and sizes no claim. Its two dev measurements in section 4 (the positive control
and the shift check) are descriptive reads on a dev seed block that is not yet claimed; neither is a claim
contrast. Stated so that nothing is left implied:

- Measured SD: none exists for generated problems. Stage 0 measured the registered problems only (eight seeds,
  five of six problems unsolved inside the presentation cap), which says nothing about a generated family.
- Effect and target: no effect is tested here. The positive control's pass line ("most problems solved at some
  rate in the range") is a number OWED in the G10 pre-registration before the dev block is read.
- Looks and spending: no sequential test, so no spending function; each dev measurement is read once, on a
  seed count written in the pre-registration before the read.
- Futility: if the positive control fails on the dev block, the family is not used and the contract returns to
  both reviewers; no second read on the same seeds.
- Cap: the dev block's size is its cap, fixed when the block is claimed.

## 5. What this contract does not do

It claims no seed, writes no code, changes no registered problem, and sets no campaign value. The numbers it
will need (items per problem, the share already met, the world's size, index ranges) are pinned in the G10
pre-registration after the dev measurements above.
