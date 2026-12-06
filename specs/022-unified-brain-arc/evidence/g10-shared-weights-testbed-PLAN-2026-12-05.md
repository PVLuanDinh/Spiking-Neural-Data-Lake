# Shared-weights testbed on generated problems: PLAN (DRAFT r2, 2026-12-05)

> **Status: DRAFT plan, written before any seed. It fills no rung and makes no claim.** Decided in outline by
> reviewers A and B (three rounds, both signed, relayed 2026-12-05 11:47Z); this file writes it out for their
> confirming read. r1 folds the ten items both reviewers signed (relayed 11:52Z and 11:53Z) and nothing
> else; r2 changes the planted arm as both reviewers ruled (11:54Z) and records the episode-order key. Both
> were committed before any seed was run. Dev block claimed: seeds 48242-48249 (SEEDS.md line 71; one
> read, no reserve). UNCERTIFIED; no battery run. Every cell that changes the learner is a DIAGNOSTIC arm: a
> switch installed on the fixture's own learner instance, never a change to the learner in the tree. Adopting
> one is its own dated amendment under G2's and G3's freezes.

## 1. Why

The generator's dev read (`g10-generator-dev-result-2026-12-05.md`) found the carried learner SLOWER than a
fresh one on every role and both labels. Both reviewers tie it to the shared-weights finding on PR 23:
teaching a second problem on one learner disturbs the first through three shared paths, (1) the filler lines
(a deposit moves the item's own words plus the first few empty input lines; the learner's post-spike time is
6, so for a two-word text those are buckets 0 to 3), (2) the label neurons both problems use (two output
rows), (3) the stabilizers, which rescale a whole output row. A fourth path exists only on v1's standard
stream: (4) met context words that already vote their own label ("stale votes").

The testbed asks which path costs what, cheaply, on the bare learner. The sister fixture on PR 23
(`retention_forgetting_fixture_1205.py` at `76094e33`: i.S0C0 then c1d, seeds 9100-9105) asks the same on
registered problems with growth; cell names here are chosen to agree with it.

## 2. Streams

- **A, all-unmet.** A new generator family `new4`, added by this dated contract line (2026-12-05; TESTBED
  ONLY: the generator exports the mark in code (`testbed_only`, with a red) so a resolver can refuse it on a
  persistent home without a name list, and the sealed scorer refuses it, so it can never carry a reading; every slot except TRAIN and every
  generation past its eleventh is refused, the closed-id-set red is extended to it, and the four original
  families' golden digest is unchanged, a red; G2's author confirmed it on that condition, 16:45Z): 4 words per problem (two
  labelled, two context), ALL unmet by the learner; TRAIN slot only; a world's track is cut into consecutive
  blocks of four codes, so 11 problems per world (generations 0 to 10). No code is shared between problems,
  so paths (1) to (3) are the only ones.
- **B, standard.** The TRAIN problems of `sep4` (v1 as built, 17 problems): context words are met ones, so
  path (4) is added. B minus A sizes the stale-vote part. B is reported beside A and is not pooled with it.

Same ids, splits, solved rule and cost as v1 (the sealed scorer's cost; cap 320). One fixed learning rate,
0.06, the learner's own default: nothing is tuned here.

## 3. Cells

Each cell is the incumbent learner (`taught_problems.canonical_incumbent`) with ONE path removed or ONE
mechanism added, except the last. The fresh learner of a cell carries the same switch.

| cell | what changes | sister fixture's name |
|---|---|---|
| `a` | nothing: the learner as it is | a |
| `nofill` | the deposit is taken off every input line that carries no word of the taught text, before the stabilizers run (the stabilizers still act on the whole row) | f.tail |
| `norescale` | all three stabilizers that rewrite a whole output row are off: the scaling above a ceiling (`homeostatic`), the inhibitory trim on every deposit (`ei`), the consolidation step (`consolidation`). The short-term gain, the metaplastic gate and the intrinsic rule stay on: they change a deposit's size or the cell, never the row | f.homeostatic + f.ei + f.consolidation together |
| `noconsol` | the consolidation step alone is off (added in r2 from the stack owner's note, 16:45Z: that step diffuses EVERY synapse of the deposited neuron once per deposit, so each deposit relaxes all other lines of the row, and the effective weight is the fast store alone; a rest step in wake). Against `a` it reads this route apart. The cells that put back weights plus consolidation state (`protect.*`, `combined`) freeze this diffusion on the held lines as well as the deposits | f.consolidation |
| `rest` | between problems every output neuron rests 200 steps through the stack's own `relax` | b |
| `replay` | after each teaching episode of the current problem, one episode of an earlier solved problem is taught (round robin, their own schedules) | c |
| `protect.full` | when a problem is solved, every input line its texts' reads depend on, FILLER LINES INCLUDED (each line whose spike reaches the output before the read time), is protected on every output neuron: after each later deposit those weights are put back, with their consolidation state | d.syn |
| `protect.words` | the same, the texts' word lines only (diagnostic: what is still lost goes through the filler lines) | none |
| `combined` | declared now: no filler deposits, stabilizers acting only on the taught text's own input lines, and `protect.full` | e plus d.syn |

`protect` is a HARD per-synapse freeze, never a whole row. On stream B it makes a stale context vote
permanent: a met context word's line is a held line, so its old vote can no longer be unlearned.

Two planted arms run beside the cells, so that the reads are known to be able to fail:
- `plant.swap`: cell `a`, and between problems the two label neurons' weights are SWAPPED on the earlier
  problems' labelled-word lines. The plant tests the end read, not the learner, so it is built to be
  certain: it MUST be seen to lose items at the end on every seed; if it is not, "zero items lost" is
  unreadable for every cell. Before the dev read it is tried once on a non-dev fixture world (fixture seed
  7, world 0) and must flip items there; the result is filed with the r2 report.
- the build check of `protect.full` and `combined` (tests, no dev seed): with ONE held line left unprotected
  that line's weight is seen to move, and with none left out every held weight is bit-identical after later
  teaching.

`rest` carries its own control: the earlier problems are read item by item immediately AFTER each rest and
before the next problem is taught, so what rest alone loses is counted separately from what the next problem
loses (the sister fixture's interim result is that rest alone loses items).

## 4. Reads, per cell and stream

1. Cost of each TRAIN problem on the carried learner and on a fresh one; carried minus fresh, per problem
   index, and over the SECOND HALF of the stream (A: problems 6 to 10; B: problems 9 to 16), which is where
   line 1 is judged. Reported with it: the raw paired difference, its paired standard error across seeds,
   and how many of the eight seeds were slower.
2. At the end of the stream, every earlier TRAIN problem read item by item, learning off: items right when it
   was solved, items right at the end, items LOST. Also the worst loss at any problem boundary.
3. Share of the carried learner's problems solved inside the cap.
4. In `replay`, line 1 is judged on the current problem's own presentations; the total including the
   replayed ones is reported beside it (the scale question).

## 5. Acceptance for a fix (all three; written before any seed)

1. **Cost.** d = the mean over seeds of (carried minus fresh), each seed's mean cost over the second-half
   problems, fresh taken at the carried run's own episode order. The margin m comes from the fresh learner's
   repeat-to-repeat spread: the fresh learner is run twice per seed under two episode-order seeds (the seed
   itself and the seed plus 100000, so 148242-148249: an EPISODE-ORDER KEY only, never a learner seed, noted on
   the board line; the learner's own seed is the same in both), the paired
   fresh-minus-fresh difference is taken per seed over the same problems, and m = twice the standard error
   of its mean. m is computed per cell and stream from the fresh rows alone and written to its own file
   BEFORE any carried row exists. Three outcomes:
   - PASS: d <= m and d + 2 paired SE of d < 4 presentations (the dev read's smallest effect);
   - NOT RESOLVED: d <= m but the interval d +/- 2 paired SE still reaches 4: the cell is not accepted;
   - FAIL: d > m.
2. **Nothing lost.** Zero earlier items lost at the end. For `protect.full` and `combined` this is true by
   construction and is a BUILD CHECK, not a result; their real test is line 1 and line 3 as the protected
   set grows (the per-problem-index table). Readable only if `plant.swap` loses items on every seed.
3. **Positive control.** The carried learner solves at least 7 of 8 of its problems inside the cap.

A cell is an ACCEPTED diagnostic fix on a stream only with PASS on line 1 and lines 2 and 3 met. An accepted
cell is a diagnosis ("this path carries the cost"), not a change to the brain. No cell is compared with
another by a test; costs are reported side by side.

Pre-written expectations (held weakly, recorded so a surprise is visible): `a` fails line 1 on both streams
and loses items; `nofill` and `norescale` each help on A; `rest` alone loses items; `protect.words` still
loses items through the filler lines; `combined` passes on A; B is worse than A in `a`. Limit: 0.06 is the
FRESH learner's best rate and the carried learner's best was 0.02, so the carried penalty is measured here
at the rate least kind to it, and the as-is gap will likely exceed the dev read's +4 to +15 presentations.

## 6. Seeds and order

Dev seeds 48242-48249 (claimed, SEEDS.md line 71), one read; the world of a seed is its position in the
block. No reserve: a second look is a new block by dated amendment. Order: fresh rows (both episode
orders); margins written; carried rows; the reading opened once.

## Sample size (P1)

Eight seeds, the block's cap; not sized for power, and no test is made between cells. The measured SD used is
the fresh learner's repeat-to-repeat spread (paired within seed), which sets the margin (the target: carried
minus fresh within two standard errors of it). The effect looked for is the sign and size of carried minus fresh, about +4 to +15
presentations in the dev read. One look, so no spending function; futility: a cell that fails any of the three
lines, or is not resolved, is reported as not accepted and nothing further is tried on these seeds.

## 7. What this plan does not do

It changes no learner in the tree, registers nothing on a brain, touches no lake or home, and reads no reserve
seed of the generator's block (48234-48241 stay unspent).

## Amendment 1 (2026-12-05, r1: confirmed by both reviewers with four added lines, folded here before the block is used): freeze versus carry

Asked by both reviewers after the result (17:03Z). Dev seeds 48250-48257 (SEEDS.md line 74; episode-order keys 148250-148257, order only, never a learner
seed), one read, no reserve. Everything not named here is
plan r2 unchanged (streams, rate, cap, order fresh -> margins filed -> carried, the three lines with PASS /
NOT RESOLVED / FAIL, the second-half judging, `plant.swap`, the crashed-row rule, the report-only reads).

Cells: `a`, `protect.full` and `combined` again (anchors on the new seeds), `plant.swap`, and two new ones:
- `frozenfill`: the learner's filler lines (every line that carries no word of the text being taught) are
  frozen at their UNTRAINED values from the first deposit on; word lines learn as found and nothing is held.
  Run fresh and carried.
- `fillfreeze`: as found during the first problem; from the first solve on, the filler lines are frozen at
  the values that problem left, and a row rewrite acts only on the taught text's own word lines. Word lines
  are not held.

The question, fixed now: is the 16-presentation gain of `protect.full` on stream A carried learning or the
bare effect of fixed filler lines? Contrast C = (carried `protect.full` cost) minus (FRESH `frozenfill`
cost), per seed over the second-half problems of stream A, with its paired standard error.
The margin m that C uses comes from the fresh `frozenfill` learner's own paired repeat (two episode orders),
filed before any carried row exists, as in plan r2.
- TRANSFERS: C below -m AND the whole interval below zero (C plus two paired standard errors under zero):
  what the first problem left on the filler lines is worth presentations on later all-new problems; reported
  as "a learned label-set bias transfers", NOT as compounding of content.
- NOT RESOLVED: C below -m but the interval crosses zero.
- C within the margin: the gain is the effect of fixed lines; "carrying helps" stays NOT shown.
- C above the margin: fixed untrained lines are better than carried ones; reported as found.

Two within-cell differences are reported beside C, with their expectations written now:
- `frozenfill` carried minus fresh: expected WITHIN its margin (nothing can transfer with fixed fillers and
  all-new words). If carried is slower, row rewrites on word lines still interfere and C overstates the bias.
- `fillfreeze` carried minus fresh: expected BELOW minus its margin if the learned bias is what helps.
The cleanest evidence is `fillfreeze` faster together with `frozenfill` not faster. All three are reported; C
is the summary.

`fillfreeze` does not hold word lines, so it MAY lose earlier items: its losses are reported, not judged.
`combined` is read by the three lines as a cell in its own right; `fillfreeze` by lines 1 and 3.

Wording rule (reviewer A): the shared-readout rule is always written in its PAIRED form, "a row rewrite
touches only the lines the deposit touched, or the bias is frozen"; a filler mask on label rows alone is
never written as a rule.

Pre-written expectation (held weakly): fresh `frozenfill` is fast (about the 10.9 of `nofill` fresh) but its
carried run is not stable unless the trim is confined; C is near zero or above; `fillfreeze` passes on A.

Sample size (P1) for the amendment: eight seeds, the block's cap; SD = the fresh learner's paired
repeat-to-repeat spread, measured on the new block before any carried row; effect = C, target two standard
errors, smallest effect 4 presentations; one look, no spending; futility as in r2.

## Amendment 2 (r3, 2026-12-05: design confirmed by both reviewers with seven text changes; r2 folded three more and r3 the reviewers' three on r2, all before any seed: censoring on both sides and on both forms of the problem, NO COST SHOWN claims no more than 'not supported', the seed numbers written here, one report line on earlier problems lost): a later problem with different answers

Asked by both reviewers (17:25Z, correction 4 of the amendment 1 result): every problem so far used GOAL and
GREET, so "what carries is a bias about which answers are in play" is a reading. This read asks whether the
carried, frozen filler values COST presentations when a later problem has a different pair of answers.
Everything not named here is plan r2 and amendment 1 unchanged. It fills no rung.

**Streams (stream A's words only; stream B is not run).** Per seed, two streams that are identical through
problem 9 and differ only in the last problem (index 10, the same four all-new words in both):
- `same`: problem 10 as generated (answers GREET and GOAL);
- `switched`: problem 10 with its two answers replaced by INTEROCEPT (for GREET) and MEMORY (for GOAL), the
  first two labels in the learner's own list that are neither GREET nor GOAL. The replacement is made by the
  instrument on its own copy of the problem (texts, splits, solved rule and cap unchanged); the generator and
  its ids are not changed, and the relabelled problem is never scored by the sealed scorer.

**Cells.** `a`, `protect.full`, `fillfreeze`, `combined`, `frozenfill`, and `plant.swap` on `same` only. Each
cell's fresh learner sits problem 10 alone in both forms.

**The quantity, per cell and seed:** K = (carried minus fresh on the switched problem 10) minus (carried
minus fresh on the same-answers problem 10). K above zero = the carried state costs presentations when the
answers change. Fresh costs do not depend on episode order here (amendment 1's blind margin), so NO margin is
taken from a fresh repeat: the verdict is read from the paired interval alone, against the plan's smallest
effect of 4 presentations (one pass over a problem). The interval is K's mean plus and minus two paired SE:
- A COST UNDER ONE PASS: the whole interval above zero AND below 4;
- COSTS: the whole interval above zero (and not wholly below 4), the mean reported against 4. No "mean at or
  above 4" is required: at a true cost of exactly 4 that would be met only half the time;
- NO COST SHOWN: the whole interval below 4 (and not wholly above zero);
- NOT RESOLVED: anything else.
Judged cells: `fillfreeze` and `protect.full` (the two that carried the gain). EACH gets its own label; there
is no combined verdict, and the sentence for the owner names both. `a`, `combined` and `frozenfill` are
reported beside them, not judged.

Censoring cuts both ways. An unsolved sitting on the switched problem counts at the cap in K.
- A capped CARRIED sitting on the switched problem makes K a LOWER BOUND. The two labels that need an upper
  limit on K, NO COST SHOWN and A COST UNDER ONE PASS, are then not allowed for that cell: the label is COSTS
  if the lower end of the interval is above zero, otherwise NOT RESOLVED.
- A capped FRESH sitting on the switched problem makes K an UPPER BOUND. The two labels that need a lower
  limit on K, COSTS and A COST UNDER ONE PASS, are then not allowed for that cell: the label is NO COST SHOWN
  if the upper end of the interval is below 4, otherwise NOT RESOLVED.
- The mirror lines for the SAME-answers problem: a capped CARRIED sitting there makes K an UPPER BOUND (as a
  capped fresh sitting on the switched problem does); a capped FRESH sitting there makes K a LOWER BOUND (as
  a capped carried sitting on the switched problem does). The same labels are blocked.
- A cell with K bounded on neither side (capped sittings of both kinds): NOT RESOLVED.
The four counts of capped sittings (carried and fresh, on each form of the problem) and the solved share are
reported per cell beside the label.

The readings, named before the read:
- NO COST SHOWN: the "which answers are in play" reading is NOT SUPPORTED: any cost of changing the answers
  is under one pass. This design claims no more than that; it has no "withdrawn" tier, and a sharper answer
  would be a new, separately sized read. (Decided by both reviewers on r2. Losing position, reviewer B: keep
  a "withdrawn" tier at an upper end below 1.9 with its power stated. Dropped because the 1.9 would import a
  number from another block's estimate as a decision line written after that estimate was seen, and at 24
  seeds, two SE about 2.4, it would fire only about one time in three even at a true zero.)
- K above zero with the carried cost on the switched problem at or below FRESH `frozenfill`'s on it: the help
  is specific to the two answers and is lost when they change, with no harm.
- K above zero with the carried cost above FRESH `frozenfill`'s: the frozen bias HARMS. "Harms" is quoted
  from that second comparison (carried minus fresh `frozenfill` on the switched problem, its paired interval
  wholly above zero), never from K alone.
What an outcome changes: COSTS supports the "which answers are in play" reading and means frozen filler lines
are not a general fix once answers vary; NO COST SHOWN leaves that reading unsupported, no more.

**Reported with it:** the switched problem's cost and solved share, carried and fresh, per cell; its cost
against FRESH `frozenfill` on the same switched problem (the fair fresh side, as amendment 1 showed); items of
problems 0 to 9 lost at the end in each stream (expected zero under `protect.full`; reported, not judged, for
`fillfreeze`); one line per stream for cell `a`: items of problems 0 to 9 lost at the end after the last
problem, same-answers stream beside switched stream (the unprotected learner forgetting when new answers
arrive; end reads are compared within a stream only, since the last problem's teaching changes them); for the
switched problem's unsolved sittings and wrong answers, WHICH label answered (GREET or
GOAL = the old bias answering; another label = something else).

**Pre-written expectations (held weakly).** If the carried filler values encode "GREET and GOAL are the
answers", then under `protect.full` and `fillfreeze` the switched problem starts with the two old answers
ahead on every text and costs more than the same-answers one: K above zero, and wrong answers are GREET or
GOAL. If K is near zero, the carried part is not a bias toward those two answers. `frozenfill` and `combined`
(fillers never trained) are expected near zero. In `a`, K is expected small beside its 17 presentations.

**Limits written now.** One later problem per seed, costs in whole passes of four; one alternative pair of
answers; the bare learner, no growth; a frozen bias that cannot be unlearned is the cell's own design, so a
cost here is a property of the freeze and says nothing about a brain that could re-learn its bias.

**Seeds.** TWENTY-FOUR new dev seeds, one read, no reserve. The block's seed numbers and its board line are
written on the dated line below BEFORE any seed runs; no run starts while that line is empty.
- Seed block (dated line, 2026-12-05 18:07Z, written before any seed ran): dev seeds 48258-48281, claimed on
  the owner's board, SEEDS.md line 85 (one read, no reserve; order-key range 148258-148281 clear; board 87
  lines, sha256 f1bf01196bae279ed2227e8c678432377c0d44a82b39dc0338db2aeeed4032f9).
One read, no reserve; the world of a seed is its position in the block.
Order: fresh rows; carried rows; the reading opened once. `plant.swap` must lose items on every seed.

Sample size (P1) for amendment 2: twenty-four seeds. Measured SD: in amendment 1's rows the
carried-minus-fresh difference on problem 10 had SD 4.5 (`fillfreeze`) and 4.1 (`protect.full`) across eight
seeds; K is a difference of two such paired quantities on the same seed and words, so its SD is taken as about
6. Effect: 4 presentations. Target (reviewer A's sizing under the corrected rule): power about 0.9 at a true
cost of 4 with SD 6, and above 0.8 at SD 7; sixteen seeds would give about 0.75. One look, no spending; the
block is the cap; futility: NOT RESOLVED is reported as such and nothing further is tried on these seeds.


## Amendment 3 (r4, 2026-12-05 19:45Z: r1 confirmed by both reviewers at 299cd58, with its judged cells and both co-primaries frozen before the fixture "why" look reported; r2 adds the one extra reported cell the look earned, with the reviewers' four lines; r3 adds the reading guards and r4 the crash rule; instrument built; no seed claimed): `combined` against `protect.full` when later problems conflict

Amendment 2 showed the two freezes that held everything (`protect.full`, `fillfreeze`) do not learn a later
problem with a different pair of answers within 320 presentations, while `combined` (fillers never trained,
held word lines put back) learned it at fresh cost and lost nothing; `combined` was reported, not judged, and
on one conflicting problem only. This read judges it. It fills no rung. Everything not named is plan r2 and
amendments 1 and 2 unchanged.

**Stream (stream A's words).** Per seed, the first seven problems as generated (GREET, GOAL); then FOUR later
problems (indices 7 to 10), each on its own all-new words: 7 = pair P1, 8 = pair P2, 9 = P1 again, 10 = GREET
and GOAL again. The pairs are named by rule, not by hand: the learner's own label list in its own order is
GREET, INTEROCEPT, GOAL, MEMORY, ATTENTION, SAFETY, CONSCIOUS, ARM, EXPLORE; remove GREET and GOAL; P1 = the
next two (INTEROCEPT for GREET, MEMORY for GOAL, as in amendment 2); remove them; P2 = the next two
(ATTENTION for GREET, SAFETY for GOAL). Relabelling is the instrument's, on its own copies; the generator and
the sealed scorer are untouched.

**Cells (FROZEN).** Judged: `combined` and `protect.full`. Reported: `a`, `fillfreeze`, `frozenfill`.
`plant.swap` on the unswitched stream for the retention read's visibility. The fixture "why" look may add at
most ONE further cell, reported and not judged; it changes nothing else here.

**The one extra reported cell (r2; accepted by both reviewers after the look; NOT judged): `answer.rows`.**
1. Its rule, exactly: `protect.full`'s held lines (the word lines and always-on lines of every solved
   problem), but the put-back applies ONLY on the rows of the two answers the current problem uses; on every
   other row the deposit and its row rewrites stand. Rows where the put-back is skipped: at problems 0 to 6
   and at problem 10 (answers GREET, GOAL), every row except GREET's and GOAL's; at problems 7 and 9
   (INTEROCEPT, MEMORY), every row except INTEROCEPT's and MEMORY's, so GREET's and GOAL's rows are free
   there; at problem 8 (ATTENTION, SAFETY), every row except ATTENTION's and SAFETY's. (The look's
   OLD-ROWS-FREE variant skipped only the old pair's rows and kept the other five rows put back; this cell is
   the author's generalisation of it, which both reviewers accepted; disclosed as not identical.)
2. Its weakness, disclosed: it leaves the earlier word lines of answers not in use unprotected. All-new words
   hide that (a later problem's texts do not use them), and the look had only two earlier problems.
3. Its expectation, stated now: it may lose items on the return problems (9 and 10), most likely at 10, where
   GREET and GOAL are trained again on rows that were free during problems 7 to 9.
4. Reported for every cell: the summed weight on the always-on background lines, per answer (GREET, GOAL,
   INTEROCEPT, MEMORY, ATTENTION, SAFETY), after each later problem.

**Co-primaries, per judged cell (FROZEN; both must hold for ACCEPTED):**
1. RETENTION: zero items of every earlier SOLVED problem lost, at the end of the stream and at the worst
   epoch, on every seed. Readable only if the plant loses on every seed. A later conflicting problem joins
   the earlier problems once it is solved.
2. LEARNING: each of the four later problems solved within the cap on at least 21 of 24 seeds (the plan's
   standing share; settled by the coordinator 19:01Z, reviewer B signs; losing position, reviewer B's 23 of
   24). The ACCEPTED sentence for each cell states the solved count for each later problem, so "accepted" is
   never read as "every seed learned".
   Readable rule (both reviewers): a later problem is readable only if the FRESH learner of the same cell
   reaches the same share (21 of 24) on it; otherwise that problem is UNREAD (an instrument fault), not a failure of
   the cell. Every unsolved carried sitting is listed by seed beside its fresh twin's cost.
Labels per cell: ACCEPTED (both hold), FORGETS (1 fails), DOES NOT LEARN (2 fails), BOTH FAIL, or UNREAD for a
co-primary that could not be read. No combined verdict across cells; the sentence for the owner names each.
Beside them, not gating: cost on each later problem, carried minus fresh in the same cell (interval read
against 4 presentations as in amendment 2, with its censoring rules on both sides).

**After an unsolved problem (own line).** The stream continues: the learner goes on to the next problem as
the capped sitting left it; nothing is rolled back and nothing of the unsolved problem is held (a cell holds a
problem's lines only when it is solved, as built). The unsolved problem's items do NOT count as "earlier
items" in co-primary 1. They are reported on their own line: how many were right at the end of their own
sitting and how many of those were lost later. `protect.full` is expected to leave problems 7 and 8 unsolved
at the cap, so this line is expected to be used.

**Reading guards (r3, reviewer B's two mediums and both reviewers' low notes; in the instrument with reds).**
- The reading REFUSES unless exactly the 24 claimed seeds are present in every cell (carried rows for every
  problem, a summary per seed, a fresh twin for every later problem). The share is always 21 of the 24
  claimed, never of the seeds that happen to be present.
- A crashed stream is checked before "fails": a later problem fails only if solved plus crashed is still
  below 21; otherwise, with any crashed seed, the co-primary is UNREAD. A crashed row is never accepted. A
  loss already seen on the seeds that ran is a loss whatever crashed.
- The crash rule (r4, reviewer A, as on the G3 block): ANY error in a carried stream, not only an arithmetic
  overflow, files a crashed summary for that seed and cell with the error's name; the seed is never run
  again and never replaced. If every seed of a cell crashed the cell reads UNREAD. An error in a FRESH
  sitting files nothing, so the reading refuses the block (an instrument fault, reported as such). The
  author's line, for the record: a process killed from outside (no summary written, e.g. the cloud's two-hour
  limit) is not a stream error; that seed's file is run again from its start and the re-run is disclosed.
- When the label is UNREAD but one half failed, the result note and the sentence for the owner state both
  halves separately, e.g. "forgets; learning unread".
- "No conflict shown on this stream" is a field of the reading (true when `protect.full` solved all four
  later problems on the share) and has its own line in the result note.

**Wording fixed now.**
- ACCEPTED always reads "on all-new words"; reused words with different answers are outside this read.
- If `protect.full` solves all four later problems, `combined`'s ACCEPTED is worded "no conflict shown on this
  stream", since the stream then did not pose the conflict it was built for.
- ACCEPTED never means "never forgets": zero losses on 24 seeds bounds the per-seed rate of any loss below
  about 12% at 95% (1 - 0.05^(1/24) = 11.7%). A later rung-filling claim at 5% needs about 59 seeds.
- "Not within 80 passes (320 presentations)", never "never".

**Pre-written expectations (held weakly).** `combined`: ACCEPTED, later problems near fresh cost.
`protect.full`: DOES NOT LEARN at problems 7 and 8; problem 9 unsolved too; problem 10 (old pair again)
solved. A failure of `combined` on the RETURN problems (9, 10) would show that holding word lines alone does
not survive answers alternating.

**Limits written now.** Bare learner, all-new words only (stream B's reused words stay the separate, larger
cost amendment 1 showed); four later problems; no growth. Growth is added in a later amendment once the real
binding exists (the reviewers' line); nothing here is a claim about the engine.

**Seeds.** TWENTY-FOUR fresh dev seeds from the owner's board through the coordinator, one read, no reserve;
numbers and board line written on the dated line below before any seed.
- Seed block (dated line, 2026-12-05 19:50Z, written before any seed ran): dev seeds 48665-48688, claimed on
  the owner's board, SEEDS.md line 94 (DEV only, one read, no reserve; order keys 148665-148688; board 94
  lines, sha256 7b542021eedd127b10e6a12df584e4cd978e183e4153be8b30f6ec1121ec52a2). The world of a seed is its
  position in the block. The reading is opened once, with exactly this command on the two filed row files:
  `python -m snn_data_lake.instruments.g10_shared_weights read3 FRESH CARRIED 48665 24`
  (first seed 48665, count 24; the reading refuses any other set of seeds). Order: this line, fresh rows
  filed, carried rows, the reading.
- Pins on the outside-kill line (both reviewers, relayed 19:30Z and 19:31Z; written here after the fresh rows
  had run, 37 seconds with no kill and no re-run, and BEFORE any carried row; disclosed as late by that much):
  (1) a re-run of a seed is allowed only if its file holds no row and no summary for that seed; anything of
  that seed present is a crashed seed, not a kill; if partial rows exist for a killed seed the run stops and
  comes back to both reviewers; (2) nothing from a killed process is looked at; (3) no re-run after the
  reading has been opened; (4) each re-run is listed in the result note by seed with its cause.

Sample size (P1) for amendment 3: twenty-four seeds. The co-primaries are counts, not means, so no SD sizes
them: co-primary 1 is "zero on every seed", whose reach is the 11.7% bound above; co-primary 2 is a share, 21
of 24. Effect for the report-only cost line: 4 presentations, SD about 6 (amendment 2's
sizing). One look, no spending; the block is the cap; a co-primary that cannot be read is UNREAD and nothing
further is tried on these seeds.

## Amendment 4 (r1, 2026-12-05 20:10Z: both reviewers found r0 sound; their five rulings folded; frozen before the return-cost fixture look ran, and it takes no cell from that look; r1 CONFIRMED by both reviewers at 1948ab1; instrument built 20:35Z, commands `fresh4`, `carried4`, `read4`; no seed claimed): `combined` on REUSED words with conflicting answers (stream B)

Amendment 3 judged `combined` on all-new words only. Stream B (`sep4` TRAIN, 17 problems) reuses words: a
later problem's context words were met in earlier problems. The earlier reads on stream B used GREET and GOAL
throughout: there `combined` lost nothing and solved every seed, but cost about 62 presentations more than
fresh per problem (first testbed +61.8, amendment 1 +61.9: 70.6 against 9.0); those reads had no conflicting
answers. This read asks whether `combined` still keeps everything AND still learns when later problems on
reused words take different answers. It fills no rung. Everything not named is plan r2 and amendments 1 to 3
unchanged, including amendment 3's reading guards, crash rule and kill-line pins.

**Stream (stream B's words).** Per seed, problems 0 to 12 as generated (GREET, GOAL); then FOUR later
problems, indices 13 to 16, each as generated except for its answers: 13 = P1 (INTEROCEPT, MEMORY), 14 = P2
(ATTENTION, SAFETY), 15 = P1 again, 16 = GREET and GOAL again. Pairs by amendment 3's rule. Relabelling is
the instrument's, on its own copies; the generator and the sealed scorer are untouched.

**Cells.** Judged: `combined`, ONE cell. Reported, gating nothing: `protect.full` (expected not to learn),
`a` (expected to forget), `frozenfill` (kept at reviewer A's wish: its gap to `combined` shows what holding
the word lines costs; reviewer B would have dropped it). `plant.swap` on the unswitched stream. `fillfreeze`
and `answer.rows` are dropped.

**Co-primaries for `combined` (both must hold for ACCEPTED), as amendment 3:**
1. RETENTION: zero items of every earlier SOLVED problem lost, at the end and at the worst epoch, on every
   seed; readable only if the plant loses on every seed.
2. LEARNING: each of the four later problems solved within the cap on at least 21 of 24 seeds; a later
   problem is readable only if the fresh `combined` learner reaches 21 of 24 on it, else UNREAD.
Labels: ACCEPTED, FORGETS, DOES NOT LEARN, BOTH FAIL, UNREAD. ACCEPTED states each later problem's solved
count and reads "on stream B's reused words, two alternative pairs".

**Cost does not gate ACCEPTED (both reviewers).** Carried minus fresh per later problem is reported with
amendment 2's interval labels and censoring. On same-answers problems `combined` already costs about 62 more
than fresh on this stream; so an ACCEPTED here is worded "keeps and learns, at N times a fresh learner's
cost", N written from the table, and never "no harm". An ACCEPTED is never read as "this scales".

**The scale reading (second, named, pre-written; `combined` only; gates nothing).** On the same-answers
problems 1 to 12, per seed: the paired cost above fresh (carried minus the fresh `combined` learner's cost on
the same problem) against the problem's position in the stream, fitted by least squares to give one slope
per seed, in presentations per problem held. Read from the mean slope over the 24 seeds and its two SE:
- COST GROWS WITH WHAT IS HELD: the lower end is above zero;
- FLAT: the upper end is below 0.33 presentations per problem (less than one pass of four presentations of
  growth across the twelve problems; the small slope, stated now);
- NOT RESOLVED: anything else.
Printed beside it (reviewer B's simpler contrast): mean paired cost above fresh on problems 9 to 12 minus
that on problems 1 to 4, paired by seed, with its two-SE interval. The label comes from the slope
alone; the contrast is a check (reviewer A's pin, 20:02Z): if the two disagree the reading is NOT RESOLVED.
"Disagree", fixed now: the slope says GROWS and the contrast's interval is not wholly above zero; or the
slope says FLAT and the contrast's interval is not wholly below 4 presentations (one pass). The number 0.33
for FLAT is written here before any seed (reviewer B's pin): it is one pass of four presentations spread
over the twelve problems, the plan's smallest effect expressed as a slope. A capped sitting counts at the cap; the
count of capped sittings on problems 1 to 12 is printed, and with any capped carried sitting the slope is a
lower bound (FLAT is then not allowed). The capped counts (carried and fresh) are stated next to the scale label in
the result note (reviewer A).
Two pins on capped sittings (both reviewers on the instrument at e4bb4a3, folded 20:45Z before any seed):
(1) ANY capped FRESH sitting on problems 1 to 12 makes the scale label NOT RESOLVED, with the count printed:
the true fresh cost is at least the cap, so the excess at that position is overstated by an unknown amount
and can push the slope either way. (2) A capped CARRIED sitting on problems 1 to 4 also gives NOT RESOLVED:
"the slope is a lower bound" holds only when the cap bites late; an early cap understates the early excess
and steepens the slope, so GROWS would not be safe.
The consequence sentence, fixed now (both reviewers): if COST GROWS WITH WHAT IS HELD, the sentence for the
owner says that the protection's cost grows with the number of problems held, that it does not scale on a
fixed set of lines, that this is the measured case for growth, and that `combined` is not named a route on
reused inputs until the growth rung has been read.

**After an unsolved problem.** As amendment 3: the stream continues; an unsolved problem's items are not
"earlier items" and are reported on their own line.

**Pre-written expectations (held weakly).** Retention holds (held lines are put back). Learning is the open
half: a later problem's context-word lines are held, so only its two labelled words' lines can move, and the
held lines carry earlier votes for GREET or GOAL that cannot change; the new pair must overcome them through
two lines. Expected: slower than on stream A, some sittings capped; whether 21 of 24 is reached is not
predicted. `protect.full`: unsolved on 13 to 15.

**Limits written now.** No item is repeated with a different answer: the conflict here is between a NEW
item's answer and the old votes of its reused context words; the same item with two answers is outside this
read (reviewer A). Bare learner, no growth; one family (`sep4`), two alternative pairs, four later
problems; 24 seeds bound a per-seed loss rate below about 12%; `combined` is told which lines are always on.
Nothing here is a claim about the engine, the live learner, or growth.

**Settled in r1 (both reviewers):** later indices 13 to 16; cost does not gate; `fillfreeze` dropped,
`frozenfill` kept report-only; the return-cost fixture look does NOT report first: this amendment is frozen
before it and takes no cell from it.

**Seeds.** TWENTY-FOUR fresh dev seeds from the owner's board through the coordinator; one read, no reserve.
- Seed block (dated line, 2026-12-05 20:50Z, written before any seed ran): dev seeds 48721-48744, claimed on
  the owner's board, SEEDS.md line 97 (DEV, one read, no reserve; order keys 148721-148744; board 97 lines,
  sha256 fbc063740c3408ab7a55be1bb8f8f72d782dee0f03531df05388c4bc66ddfbe1). The world of a seed is its
  position in the block. The reading is opened once, with exactly this command on the two filed row files:
  `python -m snn_data_lake.instruments.g10_shared_weights read4 FRESH CARRIED 48721 24`
  (first seed 48721, count 24; the reading refuses any other set of seeds). Order: this line, fresh rows
  filed, carried rows, the reading. Amendment 3's crash rule and outside-kill pins apply unchanged (any
  error in a carried stream = a crashed summary, never re-run; a re-run only for a killed process whose file
  holds no row and no summary of that seed, never after the reading is opened, each listed by seed with its
  cause; partial rows of a killed seed stop the run and go back to both reviewers). No seed runs before both
  reviewers confirm the instrument fold at 271ad38.

Sample size (P1) for amendment 4: twenty-four seeds, as amendment 3: the co-primaries are counts (zero losses
on every seed, reach 11.7% at 95%; 21 of 24 solved per later problem). Measured SD for the report-only cost
line: on stream B the carried-minus-fresh difference under `combined` had 2 SE 4.8 and 7.0 on eight seeds
(SD about 7 to 10). Effect: 4 presentations for the cost line; for the scale reading the small slope 0.33 presentations per
problem, with no measured SD of a per-seed slope yet (owed: the reading prints it; with it unknown, NOT
RESOLVED is a possible outcome and is reported as such). Target: none for either report-only line. One look, no
spending; the block is the cap; futility: UNREAD is reported as such and nothing further is tried on these
seeds.


## Amendment 5 (r1, 2026-12-05 19:54Z: r0 at e45976f decided by both reviewers over three rounds, both signed the merged text relayed by the coordinator; nothing built, no seed claimed): does capacity lower the cost, and the real growth rung

Why. Amendment 4 (seeds 48721-48744): on reused words `combined` kept every earlier item and learned every
later problem at about 7 times a fresh learner's cost on the twelve same-answer problems. The frozen
consequence: `combined` is not named a route on reused inputs until the growth rung is read.

Ruling that governs every word below: units admitted unconditionally by this instrument are NOT growth and
are never named growth. They are "extra units" (the look) or "capacity" (the control). Only a read in which
the grower's own rule decides to admit, on the ledger path, may say growth.

### Part 1: capacity. Claims nothing toward G10.

(a) Fixture look, criteria file `g10-extra-units-look-CRITERIA-2026-12-05.md` committed before it runs. No
board seed. Extra units are given to ONE problem at position 3 or later through the existing one-problem
port; two fixture seeds; report only. The criteria define "no movement" as a number before the look runs.
If the look shows no movement by that definition, the control (b) is not run and the record reads "not
pursued, two fixture seeds", never "capacity does not help". It is not a null under P8.

(b) Unless (a) shows no movement: the sized CAPACITY control on board seeds (through the coordinator; count
sized from the look's spread, written here with the board line before any seed).
- Path: the fixture learner path with NO ledger (`growth_campaign.ArmLearner`'s existing admit). Nothing on
  this path may be called growth.
- Which case applies: units are given to ONE problem per stream, so no multi-segment port is needed and the
  control can be built now on the PR 44 stack. The stream is stream B up to and including the chosen
  problem; it ends there, because a later problem on a learner whose port holds another problem's units is
  refused by the one-problem port. If the reviewers want the stream to continue past the chosen problem,
  the control waits for the port and nothing is built. ACCEPTED by both reviewers (19:59Z). Limits: the
  control's label speaks for that one problem only (its cost and items lost at its end); nothing about later
  problems, the problems 1-12 mean, the plateau or the route line.
- Cells: `combined` (reported), `combined.capacity` (JUDGED: `combined`, and the chosen problem gets one
  batch of k units whose outputs learn), `combined.sham` (the judged comparator: the same units with every
  output weight held at zero, the existing `hold_outputs`), `plant.swap`.
- k = the engine's batch size, read from code at freeze (`column_batch.batch_size` for the registered unit
  arm), not tuned.
- Silence rule: a unit is admitted only if it is silent on every held text AND on filler-only text; units
  refused are counted per seed.
- Cost read on the chosen problem, paired per seed, `combined.capacity` minus `combined.sham`, in
  presentations, smallest effect of interest 20 (sizing decided by both reviewers 20:02Z, form X; it
  replaces the -4 bars of r1). Label placement as corrected by both reviewers (20:05Z, independently, same
  form); cost difference = capacity minus sham (negative = capacity helps); interval = mean +/- 2 SE;
  checked in this order:
  1. Interval wholly below 0: CAPACITY LOWERS THE COST. Beside it: "by at least the effect of interest" if
     the interval is also wholly below -20, "by less than 20" if wholly above -20. The share of the excess
     removed and the route line (at most 2 times fresh) decide anything beyond the label.
  2. Otherwise, if the minimum detectable effect is above 20: INCONCLUSIVE, never NO GAIN.
  3. Otherwise, if the interval lies wholly above -20: NO GAIN SHOWN, and the sentence says a drop of 20 is
     ruled out; if the interval also lies wholly above 0, the sentence says capacity raised the cost.
  4. Otherwise: NOT RESOLVED.
  Minimum detectable effect = (2 + 0.84) x the paired SE (the labels' own test; about 12 at SD about 21 and
  24 seeds). Reported beside the label: the paired spread, the minimum detectable effect, and the share of
  the chosen problem's excess (`combined` minus fresh) that capacity removes. Losing placement (the
  author's r1 reading): LOWERS only with the whole interval below -20 (fires about 2.5% of the time at a
  true effect of exactly 20, and an interval like -15 to -5 would have read NO GAIN SHOWN). A capped
  sitting makes the read a bound in the stated direction. Reported: `combined.sham` minus `combined` (a difference over 4 is a finding: admitting silent units is not free),
  each cell as "N times fresh", earlier solved items lost at the chosen problem's end (must be 0 on every
  seed for the label to be stated without "and forgets").
- CAPACITY LOWERS THE COST earns that label and nothing more (not a route, not growth).

### Part 2: the real rung. Stream B's reused words, conflicting answers in every form.

(a) Before any seed, a certificate-only screen on fixture seeds, at an attempt budget fixed in advance as a
small multiple of fresh cost (number written in its own criteria file first): does the loop's diagnosis AS
BUILT say capacity and admit, on a problem that is only slowed by held lines? Prior: the join pilot ended
LEARNING_RULE_DEFICIT with 0 admissions on all 8 seeds.
(b) If it admits with no change to the grower's rule: the stream-B loop-trigger rung, on the LEDGER path,
after G3's dated amendment sets beta. Judged comparator = sham; plain `combined` reported; co-primaries as
amendment 4 (zero earlier solved items lost at end and worst epoch on every seed; each later problem solved
on at least 21 of 24 seeds, readable only where the fresh twin reaches 21). Route line: `combined` with
growth is named a route only at a mean cost on problems 1-12 of at most 2 times fresh with both co-primaries
held. Its full text is its own amendment.
If it does not admit: a finding (the growth rule answers incapacity, not cost). The rung then becomes
problems the bare learner fails, placed on stream B's reused words, waiting on G2's repair and the real
binding.
(c) "Grow when slow" as a grower policy is its own design row with its own review, proposable only if the
capacity control reads CAPACITY LOWERS THE COST.

### Owed by Part 2(b)'s text before any run (both reviewers, 20:17Z, from the extra-units look and its count)

1. Activity check at admission: a unit counts as admitted only if it spikes on at least one of the target
   problem's teach texts AND stays silent on held texts and filler-only text; refusals under each rule are
   counted separately; the number of ACTIVE admitted units is reported; zero active = COULD NOT BE ADDED,
   not a growth result.
2. The text states how a candidate can fire on the target without firing on held texts when the words are
   shared: only a unit responding to a combination or order of words (for example one reading other units
   through PR 45's links) can. If no such source exists, it says plainly that the rung cannot add usable
   units on reused words. The alternative, protection on the readout side (held answers' output rows frozen
   under the port's paired own-lines rule instead of input silence), is a design choice for 2(b)'s own
   debate round.
3. Planted positive control (reviewer A): on the look's seed 7, unit 31 fired and its outputs moved 0.773,
   yet the cost was exactly unchanged, so even a working unit did not touch the answer path (reviewer B: one
   unit adds too little to say anything). A unit built to carry target-relevant input must lower the cost
   on the fixture seeds, or the rung is REFUSED as blind before any board seed.
4. Scale: if the silence rule refuses most candidates on reused inputs at this size (14 of 18 here), it will
   refuse more as the held set grows.

### Rulings recorded

- Port: none is built in the G10 stack. One design (the multi-problem port design confirmed on PR 30), one
  builder (the G3 runners thread, PR 23). First use on a Brain is the owner's own yes.
- Any read that says growth waits for G3's amendment and uses the ledger. The ledger-free fixture path is
  for Part 1 only.
- Build on the PR 44 stack, not PR 28.
- Losing positions: reviewer A's two-seed look as the only thing done now; A's budget form as the real
  rung; reviewer B's sized control before any look; B's harder problems as first choice; each reviewer's
  first choice of port owner.
- No plateau claim in either part (amendment 4's owed line 2). May not be said whatever the result:
  "scales", "never forgets", "recursive", "growth" for Part 1, anything about the engine or live learner.

Control sizing DECIDED by both reviewers 20:02Z (form X, round 3): 24 seeds fixed; smallest effect of
interest 20 presentations; paired spread and minimum detectable effect reported; a minimum detectable
effect above 20 reads INCONCLUSIVE, never NO GAIN; share of the excess removed reported. Losing positions:
effect 4 with 24 seeds (reviewer A's opening form: the per-seed spread of about 21 would need hundreds of
seeds, and a drop of 4 still leaves about 8 times fresh); effect 4 with interval labels and a ~250-seed
disclosure (reviewer B's round-2 form: could almost never say no at 24 seeds). Board block claimed through
the coordinator after both reviewers confirm this text.

Part 1 look criteria CONFIRMED by both reviewers 19:59Z with two pins (a drop counts only at 4 or more
presentations; all units refused on both seeds = "capacity could not be added under the silence rule on
reused words").

Sample size (P1), Part 1(b): measured SD: per-seed spread of about 21 presentations (amendment 4's
carried-minus-fresh on problems 1-12; the control's paired spread is measured and reported). effect: 20
presentations (smallest effect of interest). target: 24 seeds, fixed. looks: one. spending: none.
futility: the look's NO MOVEMENT stop; a minimum detectable effect above 20 reads INCONCLUSIVE. cap: 24
seeds, no reserve.

## Findings (dated)

- 2026-12-06, P8 harm (row 2 follow-up, form Z arm (iii)): "One ordinary consolidation step on the deferred lines at solve changes just-solved answers and loses held items (9 and 6 on two fixture seeds). A consolidation step must never be used as a commit." (reviewer B's wording, signed by A+B, Dec 6.) Evidence: the step changed the just-solved problem's answers at 5 of 17 solves (seed 7) and 4 of 17 (seed 8900); `step_vs_snapshot` = before on both seeds (the stepped values became the held values). Result PR 28 b84e6ba8; the cells were last held at PR 44 ba6cb5b3 (`followz 7 0` and `followz 8900 1` reproduce it there) and removed at 78b6ea57 (ruling R, P3: no consumer, history kept). This form is not pursued.
- 2026-12-06, finding, CORRECTED (ruled by A+B after the brain.py owner's code reading, landing f5a20711, PR 48
  71f9767d; A's text, B's equivalent). It REPLACES the first wording of this line, which said a solved problem
  is moved by "later deposits, including consolidation, and sleep": "Live posed path (flag off), corrected: no
  record of held values, answers or a freeze row exists for a solved posed problem. On PR 48, 'solved' stores
  only the reader's line stamp. Sleep does not touch posed actors (_sleep_tick, _enter_sleep, _enter_wake and
  the sleep learning step reach only chat's own label neurons). One path does move a solved problem after it is
  solved: a chat teach or turn runs _apply_turn then _g9_sync_context, and sync_actor_context installs
  chat-updated output weights into the published actor's grown units. It checks only the born fields, not
  solved status, so a solved, published problem's answers can drift through chat. In the flag-on port, chat
  deposits are masked off (R-CHAT-OFF), which closes this path there; on today's default path they are not.
  Drift on the live lake: unmeasured. Live protection is Luan's yes." The red and the solved-gate design row
  belong to the steps 6-8 owner.
  Addition (both reviewers, Dec 6 00:53Z, merged first sentence): "On the live lake today this is a hazard on
  the code path; no damage is known: the Dec 5 read-only byte scan found 0 posed carriers at any schema, and the
  landing branch has no solved op; the drift read's precondition count on a copy will confirm." The hazard red
  is at PR 48 9d41aa33 (strict xfail, named hazard, owner, expiry 2027-01-06): solved ii.xor kept published, 4
  chat teaches moved grown unit 0's out weight from 0.0 to 0.0676; the one held answer checked did not flip.
  - OWED ROW (B): protection at solve on the live path, taking values at solve under the ordering rule built at
    PR 44 78b6ea57 (held values and answers read at the solve event, before any post-solve step). It goes into
    Luan's live first-use ask; nothing is built on the live path before that yes.
  - OWED MEASUREMENT (A): read-only, on a copy, how many solved posed problems on the live lake still read right
    today. Pre-data text: g10-live-retention-read-PREDATA-2026-12-06.md (r1, after the correction). The steps 6-8
    owner runs it on Luan's machine.
- 2026-12-06, disposition: the `row2` (re-anchor) cell is removed too (both reviewers, P3: no consumer; history
  kept). Its evidence is the forward read, PR 28 f0d1518e; the last sha holding the cell is PR 44 78b6ea57
  (removed at 1a359e70; the held-values watch stays as `held_watch`).
- 2026-12-06, G10's reused-words slowness line CLOSES at testbed scale (A+B, Dec 6 01:07Z; findings in A's
  order). Scale for every line: the testbed learner, stream B (reused words), fixture seeds 7/w0 and 8900/w1.
  1. Carried `combined` costs about 7x fresh on reused words (amendment 4). That is not missing capacity: a
     setting exists with 2 free lines per label (step look).
  2. It comes from the protection: carried E/I state and consolidation shrink the step. Starting further from
     the answer adds to it (attribution and cumulative part-off reads).
  3. Switching parts off helps within a sitting but did not compose over a stream (row 2, signed).
  4. One consolidation step at solve forgot things. That is the P8 harm above.
  5. Extra units under the never-forget bound did not shorten the distance. Row 3: NO SHORTENING SHOWN, not
     blind (g10-row3-one-sitting-result-2026-12-06.md). The admitted units were not selective: 168 of 181 fired
     on every held item, 11 on none, 2 on 2 of 44 (count corrected by A+B, Dec 6 01:10Z); the PC units show that a selective fix within the bound exists; learning speed is a second
     limit.
  6. The oracle (J+O, halfway to the nearest setting) costs 8-12 against J's 16-24, about fresh cost. A better
     starting point would bring cost near fresh. That is the target any future idea must approach without being
     told the answer.

  No further testbed row on this line (B). It reopens only through the engine's real growth step, after G2's
  repair and T6b. Selectivity (units silent on held texts) and learning speed carry into that design as inputs.
  G10 moves to its next rung: growth with real binding. The four PORT-* rows are owed on PR 23. Row 3's stream
  check is moot and its arms were never built (criteria r4).
