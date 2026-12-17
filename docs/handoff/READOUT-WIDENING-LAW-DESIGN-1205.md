# Readout widening law: design note (r2 DECIDED by C+D, 2026-12-05; r1 draft kept below with withdrawals marked)

Status: design only, pre-build, pre-data. No code. Branch claude/project-thread-mk8trc (PR 33, UNCERTIFIED), one
docs-only commit; no shared file touched. Base cff235f6. The row was named "readout widening law = own row" by C and D
on the join contrast. Sources read: PR 31 (b179fd3c) docs/handoff/JOIN-CALLER-DESIGN-1205.md r3-r8;
PR 30 (db699cc2) specs/022-unified-brain-arc/evidence/multi-problem-port-design-1205.md r2 (386d092a) and carrier
commits b27f2764 / fabf56e9 / db699cc2; PR 38 docs/handoff/RESERVOIR-RECORD-V4-1205.md; this branch's matched-pool
join refusal (85fb0d46). The multi-problem port rule A+B signed at about 17:10Z is quoted as relayed.


## r2 (2026-12-05, DECIDED by reviewers C and D, two rounds, both signed; relayed by the coordinator ~17:16Z)
Docs only, same branch. This section is the law; where r1 below differs, r2 wins.

### R0. Why r1's W1 was wrong (the HIGH both reviewers found independently, from code)
The learner rank-codes ALL its inputs: `encode` returns `rank_code(list(stimulus))` (interaction_learning.py:468;
`rank_code`, rank_order_coding.py:23, descending rank, 0 = largest value, depends only on order), and `_drive`
(interaction_learning.py:475) sums `w[i] * PSP(t_post - rank_i)`. So when a joined unit fires, every line whose value
is lower than the new line's moves one rank later, on frozen rows too, and their PSP terms change. A zero weight on the
new line is NOT inert. Also `t_post` defaults to `n_in` (interaction_learning.py:399) and the posed learner is built
without one, so today t_post = 256.0 and would silently follow any widening.
Withdrawn from r1: "a solved problem's answers cannot move through the new unit" (section 2), "the transaction read
and the committed read are the same arithmetic" (section 2), and "byte-identical ... since W1 adds an input whose
weight is 0" (section 5). All three cite rank_code.

### R1. Solved (frozen) learner
- Keeps the line set it held WHEN ITS PROBLEM WAS SOLVED and ranks over that set only; no appended line; t_post pinned
  at its value then and recorded.
- Restore checks, in the carrier: its line map is a prefix of the pool's line map; the line-map digest; t_post; the
  rank-rule version. Any mismatch refuses by name (READOUT_LINE_MAP_MISMATCH), never pads or truncates.
- A solved learner later reopened (for example a re-solve after a refusal) widens AT THE REOPEN under R2, inside a
  transaction, as a journaled event. It never silently picks up the pool's current width.

### R2. Learner still learning: W1 with a prefix-stable BLOCK rank rule
- Born lines are ranked among born lines only; joined lines are ranked in their own block. The joined block is ranked
  from zero alongside the born block (ranked after 256 with t_post 256, a joined line could never contribute or earn
  weight).
- A block of one line is a constant: the first joined unit tells the learner nothing about whether it fired. Written
  down here as a known property, not a fault to fix.
- Red (neutrality): a learner widened by k lines gives byte-identical drives on old rows for any value of the new
  inputs.
- Red (reachable): a learner taught on a stream where only a joined unit's activity separates the labels must come to
  answer by it.
- Build order: first check that the block rule moves no pinned number at k = 0. If that check or the reachable red
  fails, this note is amended to say plainly: "W1 is not neutral; every join is judged by the transaction alone."

### R2.1 Build result (2026-12-05, fixture seeds 7300-7306 only; tests/test_block_rank_widening.py)
Built test first as an opt-in subclass, `readout/block_rank.py` (`BlockRankLearner`, `block_rank_code`); the
incumbent learner, its `_drive` and `rank_code` are untouched. stack, naca and readout_zoo are refused (no widening
rule for their per-synapse state yet).
- k = 0 check: PASS. With no joined line the block learner equals the incumbent byte for byte over a 60-turn teaching
  stream (answers, drives, weights, t_post; seeds 7300, 7301).
- Neutrality red: PASS. Widened by k = 1 and 3, drives on old rows are byte-identical for new inputs of +10, -10,
  random and 0.5 (seeds 7302, 7303).
- Reachable red: FAILS. At the posed learner's configuration (n_in 256, t_post 256, tau 8; born inputs noise of one
  distribution, only joined unit 0 separates two labels, k = 4, 200 train x 30 epochs, 200 test) accuracy is 0.47 and
  0.465 (seeds 7305, 7306), chance. Cause, by arithmetic: a joined block ranked from zero sits at ranks 0..k-1, the
  EARLIEST spikes, and `_drive`'s PSP is exp(-(t_post - rank)/tau) = about 1.3e-14 there, against 0.88 for the last
  born rank. The joined block is as unreachable ranked from zero as ranked after 256: the incumbent reads only its last
  few ranks. Diagnostic only, not adopted: from zero at n_in 16 / 32 gives 0.70, 0.65 / 0.455, 0.52; joined ranks placed
  at the END of the born span (n_in - k .. n_in - 1) give 0.875, 0.935 at n_in 32 and 0.625, 0.80 at n_in 256.
  The red is kept as a strict xfail citing this section.

**Per R2's build order: W1 is not neutral; every join is judged by the transaction alone.** W1's neutrality half holds
(old rows never move), but a joined line cannot earn weight at the posed configuration, so nothing beyond the join
transaction's own contrast may be claimed for a join through a widened learner. Nothing further in R2-R5 is built
until C and D rule on this result.

### R7. Rulings after R2.1 (C+D, two rounds, 2026-12-05 ~17:24Z) and the readout encoding row (OPENED, not built)
- The law stands: **W1 is not neutral; every join is judged by the transaction alone.** A block of one line is a
  constant under any block rule.
- Built next (independent of the rank rule): R1 (solved learner keeps its born line set, t_post pinned and recorded,
  frozen-learner restore checks), the line map by unit id, R3 (grown port stays, owner mask), R4 (every leave
  transactional). HELD: the widened learner (R2) and R5.
- BlockRankLearner and PlacementLearner keep a dated dormancy row (gates/dormancy_gate.py "block_rank", disposition
  wire, draft branch only, expiring when the encoding row decides; must not head for main, P3).
- Diagnostics and the one placement attempt: docs/handoff/phase-b/widening/ (frozen text 82cd7797, RESULT-1205.md).
  Features are binary; the taught learner reads 12-13 lines per item at 256, 1,024 and 2,048; truncation to the last
  32 ranks changes 0-3 of 200 answers. Placement reachable FAILED (k = 4 mean 0.773, k = 32 mean 0.665, bar 0.90);
  law unchanged; read narrowly as a motivating case for the encoding row only.
- **Readout encoding row for pool-fed learners (OPEN design row, NOT built here).** Candidates: tau scaled with width;
  a value code in place of rank over ties (the features are binary, so ranks are mostly index order); an early t_post.
  It touches pinned numbers at 256, G5's frozen PD_H reader and the posed pins, so it lands only by dated amendment
  through debate.
- Losing positions: no placement test unless the diagnostics refute the narrow window (C round 1, D round 2); the
  placement test on the old fixture seeds 7300-7306 (D round 1).

### R3. The grown port and the owner mask
The grown port STAYS after the join (it is the path the unit was judged on). The owning problem's learner gets no line
for its own units: the line map masks by owner, with a red, so no unit is read twice.

### R4. Leave (L1, every leave transactional)
- L1 stands (keep the line, mark it left in the map, never remove it).
- EVERY leave is a copy-read-commit transaction, not only one touching a solved read path: a left unit's value drops
  to 0 and shifts ranks even where no row has weight on it, inside a frozen learner's line set too.
- The line map is keyed by unit id from the first build. Left weights move to a side table by unit id, never erased
  (P4b).
- Compaction is a dated owed row with registered triggers (left share above one quarter, or N past the largest tested
  size with a determinism red), its own journaled row kind, and an index map. Not built here.

### R5. Feed columns and pool_features
- A G9 grown feed column (posed_problem.py:386 and growth_loop.py:812 on PR 30) follows the same law as the learner
  that reads it: a feed whose problem is solved keeps the width and line set it was solved at; a feed still learning
  gets the joined unit in the joined block (R2) with weight 0 and earns weight only by teaching; the owner's own units
  are masked (R3).
- `pool_features` (instruments/g5_readout_cells.py:730) returns the WHOLE pool's activity vector; the line map, not the
  feature call, decides which entries a learner reads.
- G5's PD_H control stays frozen at 256 and refuses a wider pool by name.

### R6. For Luan, by name, when the join is reported
A join can never help an already solved problem at its readout (R1 keeps its line set). Only unsolved or new problems
gain, and reuse goes through links (a new unit reading the old one). The first live use is Luan's.

### Losing positions (r2)
W1 for every learner, solved ones included (reviewer C's round-1 position); solved-only widening with no rule for
learners still learning (reviewer D's round-1 position). Plus r1's losing options W2, W3, W4, L2, L3.

## 0. The question
A learner that reads THE reservoir's units (a posed actor's Part D learner, a G9 grown feed, the chat learner's
pool-fed variant) is built for a fixed width N. A join adds unit N (N+1 lines); a leave masks a unit but N never
shrinks (JOIN-CALLER r3 item 2). Today a width change is refused by name (posed_problem.py:260 on PR 30,
"G9_POOL_WIDTH_CHANGED: no readout widening law is built"). This note proposes the law: what happens to the learner's
input lines and weights when the pool it reads changes width, and what restore and retention must check.

## 1. Fixed-width readers today (read 2026-12-05)
| reader | where | width source | today on a width change |
|---|---|---|---|
| posed actor's learner | posed_problem.py:143 `cells._learner(labels, cells.PD_H, seed)`; features `g5_readout_cells.pool_features` (pool.percept of the zero-padded 52-code) | `PD_H = 256` (g5_part_d_cells.py:77) | carrier pool block holds `n`; refused by name (posed_problem.py:260) |
| G9 grown feed | posed_problem.py:386-393 `len(f["w_feed"]) == PD_H`, "G9_POOL256_WIDTH" | PD_H | refused |
| G9 factory projection | growth_loop.py `G9_POOL256_WIDTH` | constant | JOIN-CALLER C2 recommended a `pool_n` read from the bound pool at bind time |
| G5 Part D expansion control | g5_part_d_cells.py:77, "H is set to the reservoir's unit count" | pre-registered constant 256 | frozen; changing it is G5's own amendment (reservoir ruling) |
| chat learner (`SpikingInteractionLearner`) | reads the 52-code, not the pool | 52 | unaffected (G9_CHAT52_WIDTH) |
| join contrast | PR 31 r3 item 3: inside the sleep transaction only, the readout reads the new unit with a zero weight, by name | transaction-local | the only sanctioned widened read today |

The learner (`SpikingInteractionLearner`, interaction_learning.py) keeps per-input state per label neuron: weight
`n.w[i]`, eligibility `n.e[i]`, last pre-spike `n.t_pre[i]` for i < n_in, plus whatever per-synapse state the
plasticity stack holds. Widening must extend every one of them, or the learner is not one object.

## 2. Join: what the new line starts as
Constraint from the multi-problem port (A+B, signed ~17:10Z, as relayed): **once a problem is solved, a row freezes the
output synapses and return rows of every unit its held texts read through; later teaching deposits nothing there;
reuse is only by a new unit reading the old one.** And the leading readout-side rule for shared learners: **a row
rewrite touches only the lines the deposit touched.**

- **(W1) Append a zero line, prefix stable. RECOMMENDED.** Line N is appended at index N with weight 0, eligibility 0,
  t_pre None, every stack state at its declared rest; lines 0..N-1 keep their index, value and state byte for byte.
  The new line gains weight only through later teaching, and only on rows not frozen by a solved problem (the A+B
  rule): a frozen row keeps 0 on line N forever. [WITHDRAWN r2: "so a solved problem's answers cannot move through the
  new unit" is false; see r2 section R0, rank_code.]
  This is exactly the transaction's "zero weight by name" (JOIN-CALLER r3 item 3) made permanent: the transaction read
  and the committed read are the same arithmetic [WITHDRAWN r2, see R0], so the commit predicate measured inside the transaction is the
  predicate that holds after it.
- (W2) Law-derived init (copy the weights of the unit's strongest pre, or the inherited encoder row's projection).
  Losing: it deposits on every row at once, frozen rows included, which the A+B rule forbids; and it makes the
  committed read differ from the transaction read.
- (W3) Refit the new line only, at join time, on the replay buffer. Losing: a teaching act hidden inside a structural
  event (no journaled teach row), and the same frozen-row conflict unless it skips frozen rows, at which point it is
  W1 plus a teach that should be its own row.
- (W4) Refuse forever (today). Losing: growth into the reservoir then never reaches any reader, which empties the join
  of effect (JOIN-CALLER r3 item 6 requires the contrast to be able to show something) and conflicts with the owner's
  growth target (g3-growth-loop.md 2026-10-29 addendum: steady growth, no ceiling on N).

## 3. Leave: what happens to the masked unit's line
N never shrinks until a separate compaction design (JOIN-CALLER r3 item 2). A left unit never fires (r5 fixes 2 and 4),
so its feature is 0 from the leave on.
- **(L1) Keep the line, freeze it at its current value, mark it "left" in the learner's line map. RECOMMENDED.**
  Prefix stability holds trivially (no index moves). The line's weight stays (P4b: nothing learned is erased), but its
  input is 0, so it contributes nothing; a reversal of the leave (none exists yet, r5) would find the weight intact.
  No teaching deposits on a left line (a deposit there would be invisible and unrecoverable in meaning).
- (L2) Zero the line's weights. Losing: erases learned weight (P4b), and an un-leave could not restore it.
- (L3) Drop the line and re-index. Losing: breaks prefix stability, so every carrier and every frozen row's line
  indices change; that is the compaction design's job, with its own index map, not the leave's.

## 4. What a restore checks
- The learner's carrier records `n_lines` and a line map digest (per line: born / joined-with-unit-id / left), not
  only `n`. On restore: `n_lines == pool.n` where `pool.n` is the structure rebuilt to the record's
  `structure_watermark` (v4, PR 38), and the line map digest equals one recomputed from the pool's join and leave rows
  up to that watermark. A mismatch refuses by name (`READOUT_LINE_MAP_MISMATCH`), never pads or truncates.
- A carrier written at width N restored onto a pool at N + k (joins after the flush, replayed at boot) is widened by
  W1 exactly as live (append k zero lines in join order), then checked; this is the "width leg" PR 30's b27f2764 left
  owed. The same carrier restored onto a pool of smaller width refuses (N never shrinks, so that is corruption).
- G5's frozen PD_H readers stay at 256 and refuse a wider pool by name; they are a pre-registered control, not a
  widening reader (changing them is G5's own amendment, and the first such change touches a frozen plan).

## 5. Retention read, before and after a width change
- Before the join commits (inside the sleep transaction, JOIN-CALLER r3 item 3): read every solved problem's held
  items through the learner with line N present at weight 0; zero items lost is the commit bound (the retention text
  A+B decided for G3: zero bound stays).
- After the commit: the same read must give byte-identical answers, since W1 adds an input whose weight is 0 on every
  [WITHDRAWN r2: a zero weight is not inert under rank coding, see R0; replaced by R2-R3]
  frozen row; a difference is a red (it means a non-frozen row or stack state leaked into a solved answer).
- After a leave: the same read; a solved problem that read through the left unit may now lose items (its input went to
  0). Under the zero bound that is a HOLD + VOID at the leave's own transaction, so a leave of a unit a solved problem
  reads through needs the same transaction form as a join (copy, read, commit only if held). This is a new condition
  on PR 31's leave and is named here for C and D.

## 6. Cost
Per label neuron, a line is a weight, an eligibility, a t_pre and the stack's per-synapse state (say s floats).
For L labels: append cost O(L s) per join; memory O(L N s). With L = 8 labels and s = 4 float64 values:
| N | learner memory | append per join | feature read per percept |
|---|---|---|---|
| 1,000 | 8 x 1,000 x 4 x 8 B = 256 KB | 32 values | O(N) = the pool's own percept, already paid |
| 10,000 | 2.6 MB | 32 values | same |
| 100,000 | 25.6 MB | 32 values | same |
The learner's Python per-input loops (interaction_learning.py:552, `for i in range(self.n_in)`) are O(L N) per
trial in Python; at 100,000 lines that is about 10^6 Python steps per trial, which is the real cost wall, not
memory. Owed before any reader runs past fixture sizes: the learner's per-input state as arrays (one vectorized pass),
and a sparse read of the feature vector (left units are 0). Not built here.

## 7. Matched-scales pools
A25.4/A25.10: matched scales have a band check only at 256 born units, and a matched pool refuses any join (85fb0d46).
Under this law a matched pool still refuses joins until a band check exists at the wider size; the widening law does
not lift that refusal. When it is lifted, the band check must be re-run per tested N (the 2026-10-29 addendum already
asks for the determinism red at each tested N; the band check rides with it).

## 8. Recommendation, losing options, and what stays Luan's
- **Recommended: W1 (append a zero line, prefix stable) + L1 (keep and freeze a left line) + the section 4 restore
  checks + the section 5 reads, including a transaction for a leave that touches a solved problem's read path.**
- Losing: W2, W3, W4; L2, L3; padding or truncating at restore.
- Luan's: the first live use (the first restart of the live brain on a build where a reader widens, as with the
  join). Any change to G5's frozen PD_H readers is a frozen-plan amendment, not this row.
- Reviewer-level (C and D): the leave-transaction condition in section 5, the `READOUT_LINE_MAP_MISMATCH` refusal
  and line-map format, and whether a joined line may ever deposit on a row that was frozen before the unit joined
  (this note says never: the A+B rule).
