# DRAFT plan: does a candidate rule keep a held problem while a second one is learned? (fresh seed block)

**Status: r2, 2026-12-05, PRE-DATA, CONFIRMED as written by reviewers A and B at 6ce9ab06 (relay 17:26Z);
the seed block was written in after (section 3; no other change). Not runnable: section 2's blocking list. No seed is claimed, nothing has run.** r2 folds
reviewers A and B's round 1 (both confirmed r1 as pre-data text with changes; relay 17:19Z) and round 2 on
the two open cells (relay 17:20Z); section 10 lists the changes and the debate note. It goes back to A and
B through the coordinator; nothing here runs until they confirm and the block is on the board.
Author: the G3 runners thread (PR 23). Background: one-grower-t6-fold-1205.md sections 18 to 24 and the
diagnostic fixture on exposed seeds 9100-9105 (`retention_forgetting_fixture_1205.py`, 186 rows). Those
seeds have been read three times and carry nothing further. This plan makes no claim about the Brain's
posed path.

## 1. Question

On ONE shared learner that holds a solved problem, does a named candidate rule let a second problem be
grown and taught with (R) zero held items lost at every signed read point and (L) learning of the second
problem no worse than when it is taught alone?

Protection is not under test: fork-and-commit (section 24) is the binding safety line in every cell. The
candidates are fixes to be adopted or not. A candidate is adopted only if BOTH halves are met on this
block; otherwise it is not a fix (P8: no second look on the same block, no loosened line).

## 2. What must exist before any run (blocking)

1. G2's repaired plasticity stack landed, and C16 re-run on it (the fixture's fresh control did not learn
   c1d on three of six seeds with the stack as found; a positive control that cannot pass decides nothing).
2. The admission assertion built with its pins (section 24): before any birth row; a batch is exactly nine
   passing units; every candidate drawn is an evaluation on the spend row; cap of four draws of nine (36
   candidates) per batch, a batch that cannot reach nine admits nothing and pays its evaluations.
3. The readout-side rule as a FIXTURE-side switch only, in its paired form (a row rewrite touches only the
   lines the deposit touched; never "no filler deposits" alone). Nothing in the incumbent learner changes
   on the branch for this plan.
4. The two source variants of section 5, built as sources, each with a red.
5. `run_arm` (or a named runner beside it) passing `held=` and `report=`, so every cell runs through the
   real gated loop: diagnosis each turn, batch 9, up to 400 epochs per attempt with the stable-10 early
   end, first budget 52, fork-and-commit at the signed read points.
6. A board claim for the block (through the coordinator), entered before the first row.
7. The early stop of g3-growth-loop.md amendment (i) built on its confirmed text (section 6, stop rule).

## 3. Seeds

A freshly claimed block of 16 consecutive seeds inside G3's 9000-9999 range that is on no board line and
was never read: 8 for the read, 8 held as reserve for the one case of section 7 (sizing), never for a
retry. **The block: read 9440-9447, reserve 9448-9455** (board claim SEEDS.md line 80, 2026-12-05 17:43Z;
board 80 lines, sha256 f4d8cd34c127f222fe8d5977a586ceebba94a1ece65d46f94aa5aa6be8da6535, checked against
every origin ref). An earlier claim, 9600-9615 (line 77), was withdrawn the same hour before any run: the
frozen widening prereg (PR 17) uses 9600-9604 and 9610-9699. Registered in `growth_campaign` by the
re-dated amendment (j), as a family distinct from the confirmatory block 9400-9415 beside it. Before the
first row the runner prints the block's numbers and the built sha of amendment (i) (B). Dev seeds
9000-9015 (amendment (h)) and 9100-9115 are not used.

## 4. Problems

- Held: i.S0C0 (solved by the frozen code, 8 taught items = 4 texts twice).
- Second: c1d (32 taught items; shares no word with i.S0C0).
- **Reuse pair (a second problem sharing a word with the first): NO registered pair fits today.** Checked by
  construction only (no learner): every registered problem either shares no word with another (c1d, ac1d,
  aii) or shares the WHOLE vocabulary and the same probe texts with different labels (the i.* family, U,
  U_S among themselves; ii.xor with ii.twin), which a probe-only reader cannot hold together at all. A
  reuse cell needs a new registered problem (for example a c1d-shaped problem in which one of four word
  slots draws from i.S0C0's words). That registration is G2's file. Decided (A+B round 1): the
  registration is requested from G2's author now, and the reuse cell runs later under ITS OWN plan; it
  does not block this one. On this pair the two problems share no word, so cell (b) is not
  distinguishable from cell (a) here (section 5).

## 5. Cells (all through the gated loop with fork-and-commit, same seeds, paired)

| cell | what |
|---|---|
| C0 fresh control | c1d alone on a fresh learner, registered budget. The POSITIVE CONTROL. |
| C1 as found | i.S0C0 held, c1d grown, no candidate rule. Expected "blocked by retention". |
| F firing form | paired own-lines readout rule + admission assertion (every new unit silent on every held text), plain trace-trained source |
| (a) firing + masked source | F, and the source trains candidates with their INPUT weights masked off the always-on filler lines (the only lines on which a c1d candidate can fire on an i.S0C0 text) |
| P posed-door learner | cell (a) on the stack-free class the posed door builds, 52 wide; REPORT ONLY (it did not solve i.S0C0 on the text code in the fixture; if it does not solve it here the row is unread) |
| (b) firing + negatives | F, and the source is given the held TEXTS (never their labels) as negatives. REPORT ONLY |
| L lines form | paired own-lines readout rule + units confined to the second problem's own word lines (the fixture's cell A). REPORT ONLY |

**Order of running:** C0, C1, F, (a), P, and only then (b) and L, so the two report-only rows never delay
the adoption read.

**Order of adoption tests: (a), then F.** Adoption stops at the FIRST candidate that meets both halves;
the other is then reported only. Nothing else can be adopted from this plan.

**Stated before the read, about (b) and L:** (i) neither row can be promoted to an adoption test
afterwards, whatever it shows; (ii) a tie with (a) on this pair, where the two problems share no word,
says nothing about what negatives or the lines form are worth. (b) is tested properly only under the
reuse plan.

## 6. Reads and lines (written before any row)

Signed read points in every held cell: straight after each admit (report-only on the trial), at each
attempt's end = commit (binding), and at the run's end. Report-only beside them: per item and per epoch
end, which held items read wrong; the second problem's answer shares; refused-candidate counts and draws
per batch; every commit row's three reads; units born, retired and kept.

- **Stop rule, the same in every cell (pinned here before the block is read).** g3-growth-loop.md
  amendment (i): two retention-refused trials in a row end the run as "blocked by retention", with its
  `taught_blocked` row. Per cell, the number of runs ended by it is reported.
- **Positive control line.** C0 solves c1d (the arm's registered solve: stable-10 on validation, then the
  one future read) on at least 6 of the 8 seeds. If not, the block is UNREAD for the learning half: no
  candidate is adopted or rejected on learning, and the retention half is reported alone.
- **Retention half (R), per candidate cell.** Zero held items lost in every COMMITTED state is the
  protection's guarantee and holds by construction, so it cannot be the candidate's test. R is MET iff
  the number of retention-refused trials is 0 on all 8 seeds (a candidate that leans on the fork to stay
  safe is not a fix), AND no held item reads wrong at any report-only epoch-end read inside a trial
  (confirmed as drafted, A+B round 1).
  **Route control (B):** cell C1 must show at least one retention-refused trial on this block. If it shows
  none, the forgetting route is absent here and the retention half is UNREAD for every candidate (P8); no
  candidate is adopted.
  **Named middle outcome (B):** zero refused trials but a held item read wrong inside a trial reads "safe
  under the commit rule, route not removed". It is reported under that name and is NOT adopted.
- **Learning half (L), per candidate cell, paired with C0 on the same seed.** The line, in A's per-seed
  form: L is MET iff the cell solves c1d (same registered solve) on every seed C0 solves on, with at most
  ONE exception among the 8, listed by seed. A solve on a seed C0 missed does not offset a miss elsewhere
  (r1's "S >= -1" is dropped as the line for that reason). Secondary, report only: units kept at solve,
  epochs to solve, taught items right at the end. This is a counts line on 8 seeds; its only wording is
  "no worse on this block". No refusal rate or solve rate is quoted from it.
  **Expectation written first (A):** the held problem may itself slow c1d (the carried-slower finding), so
  the learning half can fail for a reason that is not the candidate's. A failed learning half is reported
  with that named as a possible cause, beside C1's and the other cells' counts; it is still a failed half.
- **Adoption.** A candidate is adopted as the provisional admission rule iff R and L are both MET, the
  positive control line holds and the route control holds. An adopted note states its limits (52 input
  lines; no reuse of a held problem's lines shown; cannot be the last rule; shown on one pair of problems)
  and NAMES THE PAIRING: the admission rule was shown only beside the fixture-side own-lines readout rule,
  which is not in the learner. Adopting the admission rule adopts nothing on the readout side; a readout
  rule enters the incumbent only by its own dated G2 amendment.
- **Draw cap.** 36 candidates per batch (four draws of nine), a declared provisional value (record section
  25 point 5), pinned here; refused counts and draws per batch are reported in every cell.

## 7. Sizing (the one use of the reserve)

Eight seeds give a counts line only. As a SECONDARY read (A+B round 1: it may stay if it fits in 16
seeds), an interval on the paired difference in taught items right at the end: read C0 alone first on the 8 seeds; from its between-seed spread
alone (no candidate row read) fix the number of seeds needed for a one-sided 95 percent bound at a margin
of 2 items of 32 with power 0.8, capped at 16; if more than 8 are needed, the reserve joins BEFORE any
candidate row is run. If more than 16 are needed, the interval is not attempted and the counts line
stands. Sizing never looks at a candidate cell.

## 8. What is not decided here

- No progress gate at commit (A+B, 17:11Z). Any gate is its own dated G3 amendment.
- The multi-problem port and its solved-problem freeze are written by the steps 6-8 thread; when they
  land, the readout-side fixture switch here is replaced by the port's own rule and this plan is re-read.
- Cost: the fork copies the whole learner per commit (owed scale row); every held item is read at every
  commit (sampling rule owed). Neither is measured by this plan.

## 8a. Dated lines 2026-12-05 (relay 17:38Z): the reader's limit (caveat; the plan does not wait)

Every cell but P reads through the arm path's reader: 52 text lines, graded on the 2 to 4 lines a text
touches, every silent line tied and ordered by line index, tau 8, t_post 6 (g3-c16-port-control-1205.md
section 8). Both forgetting routes of the fixture run through the lowest-index silent lines.

(a) **Any adoption from this plan reads "on this reader's tie rule"** and is read again if the reader's
encoding changes (the readout encoding row now being drafted for reviewers C and D).

(b) **Cell T (confirmed by A and B, relay 17:40Z), report-only: a fixture cell in which silent lines are
not READ at all** (not merely not deposited on); otherwise it is C1. If it shows no refused trial, the
forgetting route is the tie rule itself and the right fix is the reader, not an admission rule; the
result says so beside any adoption. It also reports whether the second problem still solves, since the
fixed filler lines were worth about 12 presentations. It runs after the adoption cells, like L and (b),
is a fixture-side switch only (nothing in the incumbent learner changes), and can adopt nothing.

(c) Ruling on the batch (A+B): eight excitatory and one inhibitory unit per batch stands (2.7; C0 draws
the same way). The inhibitory unit passes the assertion too. Every cell reports, by sign, candidates
drawn and refused, and a "source exhausted" ending names the slot that ran short, so a source limit in
cell F is not read as the candidate failing. The cap stays 36.

(d) Every held cell runs through `Grower.run` (a held loop run directly is refused), with `held=` and
the assertion's texts built from one list of held arms.

(e) Dated 2026-12-05 17:50Z (A+B on the runner): cell (a) trains under a FIXED INPUT MASK (zero from
the first step, no update) on the held texts' silent tie lines only, never a held word line; the
assertion still runs in (a). Cell (b)'s rule: after each epoch, on every held text the candidate crosses
on, dW_i = -eta x e_i with the rule's own eta, label-free, counted in the search cost; a local heuristic,
not a gradient. F, (a), (b) and L run only with the own-lines readout switch on; C1 and T only without.
The driver is `retention_fresh_block_1205.py` (record section 30; promoted 2026-12-10 to `snn_data_lake.instruments.retention_fresh_block`, the frozen copy pinned at f517a617fbc7).

(f) Dated 2026-12-05 17:57Z (A+B on fc173e80; written before the block is read).

**Unread-seed rule (A and B merged, relay 17:58Z; the stricter reading for the never-forget line).** A
seed is READABLE in a held cell when that cell's learner solved the held problem on it (otherwise the
row says "unread"). An unread seed in an adoption cell or in C1 is a MISSING seed and is never replaced
from the reserve. The retention line ("zero retention-refused trials on all 8 seeds, and no held item
wrong at an epoch-end read inside a trial") is read only when all 8 seeds are read in the cell; otherwise
the retention half is UNREAD for that cell, and an unread half adopts nothing. The learning line is
paired only on seeds readable in the cell AND run in C0, the result states that count, and it needs at
least 6 such seeds or the learning half is unread.
Two lines kept from the confirmation (A and B, 17:59Z): with fewer than 8 seeds in the learning half the
"at most one exception" allowance stays at ONE and does not scale (B); when a seed's held problem is
unsolved and the retention half is therefore unread for a cell, the result says "unread", never "failed"
(A). Recorded losing position: a six-seed floor for the retention half (A), given up for the stricter
all-8 reading.

**The masked word, named (B).** One of c1d's own word lines sits inside the mask of (a) and L: the word
is **cog** (slot R1, a distractor), on input line 8. The mask of (a) is lines 0 to 9, the same on every
seed (the word-to-line map and the tie order do not depend on the seed; checked by construction on seeds
9000, 9440 and 9950, no teaching, no read). The four deciding words are open in both cells: awl 27,
bat 11, bee 29, bun 48. So (a) and L do not hide a word the label depends on; they hide one of the four
R1 distractors, which the label ignores. A learning miss in (a) or L is therefore not an index accident
of a deciding word, and no different second problem is needed on that account. Held word lines: oak 21,
elm 23, fox 50, owl 49 (open in (a), closed in L).

**Cell C0s (B), report-only:** c1d alone on a fresh learner with the own-lines readout switch ON. C0
teaches c1d with the switch off, so without this row a learning miss in F or (a) could come from the
switch alone. It runs last and decides nothing.

**Kept fixed now that the smoke has been seen:** the cap stays 36; the adoption order stays (a) then F.
On fixture seed 9950 the (a) and L rows were identical in every read; on a pair that shares no word
that is expected (record section 30), it is the reason a tie between them says nothing, and an adopted
(a) says nothing yet about reuse.

**(g) Dated line, 2026-12-05 (A+B, relay 18:08Z; pre-data, no block seed has been read): the trial
fork and the fixture switches.** Every held cell now runs its trials on a copy of the learner (one-grower
record section 34): the commit's held read is taken on the trial, the committed learner is not written
before a commit, and nothing is restored. The cells' rules, reads and lines are unchanged. The own-lines
switch and cell T's reader are a subclass put on the one learner object of that (seed, cell), never on
the base class, so no other learner in the process is switched and the trial copy carries the switch;
the switch is still turned on only after the held problem is solved. C1 names its held problem with no
texts (its units are meant to cross), so the grower's silent backstop does not run in C1 and runs in
every other held cell. The driver's report-only count of held items wrong at each epoch end reads the
trial's state.

**(h) Dated line, 2026-12-05 (A+B, relay 18:22Z; pre-data): a trial-fork fault is a build fault, not a
result.** If a run raises because a trial wrote outside what a trial may write (record section 34), or
ends VOID on the fork (the committed learner changed in a trial, or a commit pass failed), that (seed,
cell) is a CRASHED row: the cell is UNREAD for that seed, not "blocked by retention" and not a refused
trial; the seed is missing for that cell and is never replaced from the reserve. The retention half's
rule in (f) then applies as written (all 8 seeds read, else UNREAD). C1's switch-off of the silent check
is by name (`held_reads(silent=False)`), allowed by the runner for cell C1 only, and recorded per held
problem on the pose row (`held_assert`). **Cell T runs C1's path** (the same runner cell on a reader
that does not read silent lines), so the silent check is off in T as well: off in C1 and T, on in F, (a),
P, (b) and L. The driver writes the crashed row itself (reason recorded) and carries on; the resume keys
on written rows, so a crashed (seed, cell) is never run again (B, 18:28Z).

**(i) Dated line, 2026-12-05 (A, relay 18:37Z; pre-data): the machine preflight.** Every exception in the
block is a crashed row that is never replaced ((h)), so one machine fault would leave the retention half
UNREAD under the all-8 rule. The strict rule stays. Before the first block seed, on the measuring machine,
the driver runs ONE smoke run on a seed outside the block (9950, cell a, 3 epochs; nothing is read from
it and no row is written). If it raises, the driver stops: no block seed is run. It runs at every launch
of the block command. Seed 9950 is an EXPOSED fixture seed (board line 59, held 09:28Z as
fixture/timing for the join thread, inside growth_campaign RED_SEEDS 9900-9999): nothing from the smoke
is ever read, reported or carried into any reading.

## 9. Open points

None from r1 remain open. Waiting on: both reviewers' confirmation of this r2 text, the board's block, and
section 2's blocking list.

## 10. Changes from r1, and the debate note

Round 1 (A and B, both): retention line kept as drafted, plus the route control on C1 and the named middle
outcome; learning line in the per-seed form, "S >= -1" dropped; (b) cannot be adopted from this block;
adoption order (a) then F, stopping at the first that meets both halves; the pairing named in any
adoption; the stop rule pinned (amendment (i)); the reuse registration requested from G2 now, its cell
under a later plan; draw cap 36 accepted as declared and provisional; A's expectation written; seeds not
9500-9515. Confirmed as written in r1: the blocking list, the positive control at 6 of 8 with "unread" on
a miss, the posed-door cell report-only, no progress gate, no second look, nothing said about the Brain's
posed path.

Round 2, the two open cells. **Decided: L and (b) both run, report-only, after C0, C1, F, (a) and P.**
**The losing position, recorded:** drop L and move (b) out of this plan entirely (B in round 1, A in round
2). Why it lost: "they will tie (a)" is a prediction, and a report-only row tests it at no cost to the
adoption read; and L is the only link back to the fixture's cell A.

## Amendment (dated 2026-12-06, PRE-DATA; A+B round 1 on N2, relay 04:05Z): posed cell P removed

Cell P (posed-door learner, report only) is REMOVED from this plan. The posed path has its own block,
g3-posed-retention-block-CRITERIA-DRAFT-1206.md, which runs beside this one on its own seeds, so there
is one posed cell. No row of this block was read; the order of running becomes C0, C1, F, (a), then (b)
and L.

**Dated line 2026-12-23 (reviewers A and B; owner G3): WITHDRAWN, NEVER RUN.** The plan was blocked on G2's repaired
stack, which was parked on 2026-12-22. The owner finds no row of its block read: read seeds 9440-9447 and reserve seeds
9448-9455 (board line 80) are RELEASED unread, and the earlier claim 9600-9615 was already withdrawn unread.
**The question stays OPEN, owner G3:** which candidate rule the check half uses, so that teaching a second problem through
a shared readout does not lose the first one's held items (g3-growth-loop.md, amendment (l); g3-arm-port-DESIGN-1221.md
point 8). No check-half read runs until a new, sized plan settles it.
