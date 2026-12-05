# Shared-weights testbed on generated problems: PLAN (DRAFT r0, 2026-12-05)

> **Status: DRAFT plan, written before any seed. It fills no rung and makes no claim.** Decided in outline by
> reviewers A and B (three rounds, both signed, relayed 2026-12-05 11:47Z); this file writes it out for their
> confirming read. No seed is claimed yet: the dev block is asked of the coordinator and NOTHING runs before
> the board claim. UNCERTIFIED; no battery run. Every cell that changes the learner is a DIAGNOSTIC arm: a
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

- **A, all-unmet.** A new generator family `new4`, added by this dated contract line: 4 words per problem (two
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
| `norescale` | the stack's homeostatic row scaling is off | f.homeostatic |
| `rest` | between problems every output neuron rests 200 steps through the stack's own `relax` | b |
| `replay` | after each teaching episode of the current problem, one episode of an earlier solved problem is taught (round robin, their own schedules) | c |
| `protect` | when a problem is solved, the synapses its read depends on (every output neuron's weights on the input lines its texts use) are protected: after each later deposit they are put back, with their consolidation state | none; per synapse, never a whole row |
| `combined` | declared now: no filler deposits, stabilizers acting only on the taught text's own input lines, and per-synapse protection at solve | e plus `protect` |

`rest` carries its own control: the earlier problems are read item by item immediately AFTER each rest and
before the next problem is taught, so what rest alone loses is counted separately from what the next problem
loses (the sister fixture's interim result is that rest alone loses items).

## 4. Reads, per cell and stream

1. Cost of each TRAIN problem on the carried learner and on a fresh one; carried minus fresh.
2. At the end of the stream, every earlier TRAIN problem read item by item, learning off: items right when it
   was solved, items right at the end, items LOST. Also the worst loss at any problem boundary.
3. Share of the carried learner's problems solved inside the cap.
4. In `replay`, the replayed presentations are counted and reported apart from the cost.

## 5. Acceptance for a fix (all three; written before any seed)

A cell is an ACCEPTED diagnostic fix on a stream if:
1. the carried learner is no slower than the fresh one by more than a margin m. m is computed from the FRESH
   rows alone, before any carried row exists: the fresh rows are run and written first, m = twice the
   standard error across seeds of the fresh learner's per-seed mean cost in that cell and stream, and m is
   written to its own file; only then is the carried run started;
2. zero earlier items are lost at the end;
3. the carried learner solves at least 7 of 8 of its problems inside the cap.

Anything else is NOT accepted. An accepted cell is a diagnosis ("this path carries the cost"), not a change to
the brain. No cell is compared with another by a test; costs are reported side by side.

Pre-written expectations (held weakly, recorded so a surprise is visible): `a` fails 1 on both streams and
loses items; `nofill` and `norescale` each help on A; `rest` alone loses items; `combined` passes on A; B is
worse than A in `a` by about the dev read's 4 to 15 presentations.

## 6. Seeds and order

A freshly claimed dev block of EIGHT seeds, one read; the world of a seed is its position in the block. No
reserve is asked: a second look is a new block by dated amendment. Order: board claim; fresh rows; margins
written; carried rows; the reading opened once.

## Sample size (P1)

Eight seeds, the block's cap; not sized for power, and no test is made between cells. The measured SD used is
the fresh learner's across-seed spread, which sets the margin (the target: carried minus fresh within two
standard errors). The effect looked for is the sign and size of carried minus fresh, about +4 to +15
presentations in the dev read. One look, so no spending function; futility: a cell that fails any of the three
lines is reported as not accepted and nothing further is tried on these seeds.

## 7. What this plan does not do

It changes no learner in the tree, registers nothing on a brain, touches no lake or home, and reads no reserve
seed of the generator's block (48234-48241 stay unspent).
