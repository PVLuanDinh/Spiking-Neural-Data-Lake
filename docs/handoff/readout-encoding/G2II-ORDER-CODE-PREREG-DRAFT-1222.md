# G2(ii) word order on the posed path, order-code reader: pre-registration DRAFT r2 (2026-12-22)

Owner: T131 thread. Asked for by reviewers A and B jointly, through the coordinator (2026-12-22 13:10Z). Status: DRAFT for
A and B. No fresh seed has been used. The read waits for (1) both reviewers' yes, (2) batch 3 (PR 158, which carries the
reader) on main, (3) PR 160 (the plan's amendment that moves (ii) here) on main, (4) the coordinator's claim of the block
on SEEDS.md, (5) a dated line here with the pins. r2 folds A's and B's reads of r1, both CONFIRM WITH CHANGES (section 8).

## 1. Question

Can the brain be taught G2's word-order mapping, (ii), on the posed path? The four texts are "cat dog sun sky"/A,
"cat dog sky sun"/B, "dog cat sun sky"/B, "dog cat sky sun"/A. They hold the same four words, so only order tells them
apart. No linear readout of the chat learner's own text code can give these four answers (plan G2(ii); construction check
A1-A5, PASS on 7000-7007).

- **ii.xor** is that mapping. **ii.twin** is its separable twin: the same four texts, labelled by whether "cat" comes
  before "dog".
- **Reader:** `event.v2/ticks4` (`Tick4CodeLearner`). It reads which of the reservoir's 256 units fired at each of four
  ticks, so 1,024 lines, taught by `label_margin_v1` with the band. Same bind as its release check.
- **Why this path:** the A_ii stack repair is PARKED, not shown: four candidates 0 of 8, bare learner 8 of 8 (PR 125).
  A and B jointly recommend moving (ii) here. That replaces the owner's answer of 2026-10-13 to Q-AII, "Fix the stack
  first". It rests on their recommendation under Luan's standing rule of 2026-12-11, is not a new answer by Luan, and is
  reported to Luan before PR 160 lands.

**History of this reader (cite it with every result).** The K = 2 form was NOT RELEASED on 50452-50459 (SEEDS.md line
162). The K = 4 form was RELEASED on 50460-50467 (line 163) as a **second attempt**, judged by one read at epoch 60. This
read uses the K = 4 form and a stricter rule. It is a new question, not a third attempt at the release, but it is the
**third counted block** for this reader line on these two problems.

**No growth step is used.** Each problem binds one constructed unit that is silent and feeds nothing; there are no
births and no admissions, and every row records that. See section 6 for what this leaves open.

## 2. The solved rule: G2's own, run by G2's own code

`taught_campaign.attempt` runs unchanged. Only the reader is swapped, through a small adapter (`Posed` in
`g2ii-order-code-1222/g2ii.py.txt`): `teach` is the posed door, and `route` is the held read, with learning off and every
change rolled back.

- One epoch teaches the four texts once, in G2's seeded order. At most E = 400 epochs, which is both G2's E and the posed
  bind's teach cap.
- At each epoch end the validation split is read: 16 presentations, four passes over the four texts.
- A read is **solved** only if all 16 are right. A problem is **solved** when 10 epoch-end reads in a row are solved.
- Every clause must hold on EVERY seed. One failing seed is a counterexample; there is no majority rule and no average.

## 3. Arms (all six on every seed; ii.twin and ii.xor in each)

| arm | what differs | what it must do |
|---|---|---|
| `main` | nothing. Both problems in one brain: first to solved, then the second, then **the first is asked again**. ii.twin is first on even seeds, ii.xor on odd seeds | solve both; still solve the first when asked again |
| `ordrem` | order removed: each text's words are sorted before the door, so all four texts become one text | fail both: the four texts read as one, and every one of 400 reads scores 8 of 16 (or 0, if its one answer is neither label) |
| `shuf` | G2's shuffled labels: re-dealt each epoch, never the true deal | fail both: never 10 solved reads in a row in 400 |
| `onetick` | the one-tick reader `event.v1/raw` (which units fired at one tick, 256 lines), with the same rule, band and cap | reported only |
| `presized` | G2's presized nonlinear control (`presized_expansion`, H = 64, canonical learner), no brain | solve both |
| `shared` | plant for the re-ask: ONE order-code reader is taught the first problem, then the second, 200 epochs at most for each (its teach cap is 400) | solve each in turn, then fail the first when asked again |

- **`ordrem` is right on half by construction** (two texts per label, one possible answer). It can only do better if
  something other than order leaks in, such as state carried between reads. `event.v1/raw` is not used as the
  order-removed reader because order leaks through the reservoir into it (it learned ii.twin on 9901-9903).
- **The re-ask.** Both problems use the same two labels, and the Dec 11 dev runs saw the default stack erase same-label
  answers in 30 of 30 pairs (NEVER-FORGET-POSED-STACK-1211.md, PR 46, one learner for both problems). On the posed path
  each problem has its own label learner and no stack. So a kept answer here means **kept by separation**, not by a rule
  that protects shared weights. The re-ask reads the validation and the future split, 16 each. The rows also say whether
  every drive is bit-identical to the read before the second problem was taught.
- **Why `shared` must fail.** The two problems disagree on two of the four texts, so one reader that has just solved the
  second gets exactly 8 of 16 on the first. This proves that the re-ask can show a loss. It says nothing about forgetting.

## 4. Readings (the judge is `g2ii-order-code-1222/read.py.txt`; the first that applies decides)

| reading | when | what follows |
|---|---|---|
| VOID | a row is missing, doubled, not registered or incomplete; the src tree or the driver is not the pin; the reader, teach count or growth record is wrong; an attempt stopped before it was solved or out of budget | no result. The block is spent. A new read needs a new block and A's and B's yes |
| HALT | on any seed `presized` fails a problem, `ordrem` tells the texts apart, or `shuf` is solved | the instrument is blind or leaks. No claim either way |
| NOT MET | `main` fails ii.twin or ii.xor on any seed | (ii) stays open. Report which problem and how many seeds. No rerun on another block without a new idea and A's and B's yes |
| HALT (re-ask) | on any seed where `main` solved both, `shared` does not solve each in turn and then get exactly 8 of 16 on the first | the re-ask is not shown able to see a loss. Both problems were solved, but (ii) does not close |
| NOT KEPT | the first problem is not solved when asked again on any seed | (ii) stays open: a lesson lost to the next one is a never-forget failure (P4b) |
| MET | none of the above | **G2(ii) closes on the posed path**, with section 6's limits |

- **If a VOID or HALT block also lists a `main` failure, that failure is reported and carried into any later read.** The
  judge prints `main_failed` whatever the reading.
- **A failed read is reported as "k of 10"** (`main_solved_both`), never only as "failed".
- **A seed whose drives are not bit-identical** at the re-ask cannot be called "kept by separation". The judge lists such
  seeds as `reask_drives_moved`; the re-ask clause itself still reads right or wrong answers.
- **A real failure must read NOT MET.** `shared` teaches the first problem by the same computation as `main`, so if one
  fails, both do. That is why its clause counts only on seeds where `main` solved both.
- **`onetick` never changes the reading.** It speaks to whether four ticks are needed. On the exposed seeds it solved
  ii.twin on 3 of 3 and ii.xor on 1 of 3 (9901, after 94 epochs), so one tick is sometimes enough. The result gives its
  count for each problem beside `main`'s and says no more than that: "the tick code is needed" is not claimed.
- **Background on the default reader (rank code), which this arm replaced.** In sizing, the default reader, bound with one
  silent unit, learned neither problem on 3 of 3 seeds. That says little about it: with two active units and the same
  rule and band it solved ii.twin on 8 of 8 seeds (50198-50205, `posed-reader-band-stageB-50198`), and ii.xor on none.
- `python read.py.txt --self-check` builds rows for each reading and checks that each fires (2 MET, 21 VOID, 4 HALT, 4 NOT
  MET, 2 HALT (re-ask), 1 NOT KEPT).

**No reruns.** A job writes its rows only at its end. A job that ended with no rows may be started again once, with a
RUN-NOTE that gives its log: the same command again runs only those jobs and keeps their old log. Jobs are
deterministic, so a restart cannot pick a better result.

## Sample size (P1)

This pays (ii)'s owed section (g2-taught-problems.md 2.18.2, row P1). All sizing used exposed seeds and makes no claim:
fixtures 9901-9903 and the spent blocks 50452-50467 (dev-use note, SEEDS.md line 207). `main`, `shuf`, `ordrem` and the
default reader ran at src of 9aea2e22e (`rows-dev.jsonl`). The 16-seed controls and `onetick` ran at batch 3's newer src
tree df67ebd774bf (`rows-dev16-controls.jsonl`, `rows-dev-onetick.jsonl`), with the final driver and full budgets.

| measured on exposed seeds | seeds | result |
|---|---|---|
| `main` ii.twin | 19 | solved on 19. Epochs to the tenth solved read: mean 15.3, **SD 1.5**, max 18 |
| `main` ii.xor | 19 | solved on 19. Mean 23.5, **SD 4.7**, max 38 |
| `main` re-ask | 19 | first problem still 16 of 16 on both splits, drives bit-identical, on 19 |
| `shuf`, 400 epochs | 3 | no solved read in 2,400 (mean 6.2 of 16) |
| `onetick` ii.twin | 3 | solved on 3, in 13 to 34 epochs |
| `onetick` ii.xor | 3 | solved on 1 (9901, 94 epochs); no solved read in 400 epochs on the other 2 |
| default reader (background), 400 epochs | 3 | no solved read in 2,400 (always 8 of 16) |
| `ordrem`, 30 epochs | 3 | always 8 of 16; the four texts read as one |
| `presized` | 19 | solved both on 19, in at most 11 epochs |
| `shared` | 19 | solved each in turn (at most 35 epochs), then exactly 8 of 16 on the first on both splits, on 19 |

- **One-shot:** one fixed count and one look, because success needs every seed, so no early success is possible. All
  seeds are run even after a failure, so that the record says how many fail. No looks are spent.
- **Measured SD and the budget:** the slowest cell took 38 epochs. The 400-epoch budget is 80 SDs above ii.xor's mean, so
  running out of epochs is not the likely way to fail. The likely way is a seed whose reservoir gives two orders nearly
  the same spikes, which is a yes-or-no event per seed.
- **Effect:** the claim is that the reader solves (ii) on more than 7 in 10 seeds. **The 0.7 is this session's choice**
  (2026-12-22, accepted by A and B the same day); no earlier record sets it. If the true rate were 0.7 or less, all n seeds would pass
  with probability at most 0.7^n.
- **Target: n = 10.** The smallest n with 0.7^n below .05 is 9 (.040). One more makes the two teaching orders balanced
  (5 seeds each) and gives .028. G2's registered 8 would give .058. If all 10 pass, rates of 0.74 or less are excluded at
  one-sided .05.
- **Power:** it is .8 only if the true per-seed rate is at least .978. The honest chance that all 10 pass is **about .67**:
  8 of 8 is what this reader did on seeds that were fresh when read (50460-50467, by the epoch-60 read; Jeffreys prior).
  All 19 exposed seeds together give .81, but K = 4 was chosen by looking at the other 11. These figures are for `main`
  only; MET also needs every control to behave, so its chance is a little lower. **A NOT MET on one seed is therefore a
  likely enough outcome that it must not be read as "the reader does not work".**
- **Multiplicity:** none is owed. MET needs every clause at once, so a further clause can only make MET harder.
- **Block:** 10 fresh seeds, 261108-261117. Claimed for this read on SEEDS.md, lines 208 (2026-12-22) and 224 (2026-12-23).
- **Shortcut used for sizing only** (`dev.py.txt`): each distinct text was read once per epoch end, not four times. On
  9901 the full version gave the same score at every epoch. The counted read uses the full 16 presentations.

## 5. Running it

- **Pins (dated line before any row):** the main commit, its `src` tree, the Python version, and the sha256 of the driver,
  judge and runner. The driver refuses a changed `src` and writes the tree, its own sha256 and the Python version into
  each row. Src must include batch 3. After the read, a reviewer checks the driver hash that the judge prints, and the
  Python version in the rows, against that dated line.
- **Equivalence before the block:** the release check's 50460 cells (both problems, true and shuffled labels) reproduce the
  release rows exactly, 20 of 20, at 9aea2e22e and again at batch 3's src tree df67ebd774bf (`eqv-50460-*.jsonl`, Python
  3.15.0b4). If the pinned `src` tree is not df67ebd774bf, or Python is not 3.15.0b4, the four cells are run again first
  and must match, or the read does not start.
- **Rehearsal match before the seed claim (B):** at the pinned main, 9902 `main`, `shared` and `presized` are run again and
  must match the rehearsal rows in every field but the src tree, the driver hash and the run time. At df67ebd774bf they
  do (`rows-rehearsal-r2-9902.jsonl`).
- **Command:** `PY=<python 3.15t> bash docs/handoff/readout-encoding/g2ii-order-code-1222/run.sh.txt 261108 10 OUT`, then
  `python docs/handoff/readout-encoding/g2ii-order-code-1222/read.py.txt OUT/rows.jsonl 261108 10 SRC_TREE`, once.
- **Where and how long:** cloud, 60 jobs, 4 at a time, about 2 to 3 hours. Throwaway homes, `SNDL_LIVE_HOME_GUARD=1`. The live
  brain and the real lake are not touched.
- **Rehearsed end to end** on exposed seed 9902 with these final scripts, full budgets, at df67ebd774bf: six jobs, all
  exit 0, the judge reads MET (one seed, no claim). All five arms that r1 also had match r1's rehearsal rows
  (`rows-rehearsal-9902.jsonl`) in every field but the src tree, the driver hash and the run time
  (`rows-rehearsal-r2-9902.jsonl`). The two longest arms took about 22 minutes each in r1.

- **PINS, dated 2026-12-23, before any row of the block (nothing above is changed by this line):**
  - main 4793b2100f8886c6271ebf13927aaf6a2f4463c4 (holds PR 158 and PR 160);
    src tree 617c67eebb6375ac324a1384833b0eb11385b0aa; Python 3.15.0b4, free-threading build
  - driver sha256 7e2be23c6e3480fa75f10ed328104bfb3a08b552892aff14389ccdd9a5339773
  - judge sha256 d25315c6c2e7ab5b4b86dd146820037bff1ef7a7f4abd9307fae8f676d32491f
  - runner sha256 374a7b9e17c69d6ad6a129a88881ef496cbc875173d615498911ef3c3b577937
  - The src tree is not df67ebd774bf, so the four 50460 cells were run again on it: 20 of 20 rows equal
    (`eqv-50460-617c67eeb.jsonl`). 9902 `main`, `shared` and `presized` equal the rehearsal rows in every field but the
    src tree and the run time (`rows-pin-9902.jsonl`).
  - Block 261108-261117: claim confirmed by the coordinator 2026-12-23 20:22Z, not yet drawn. No earlier or uncommitted run on
    these seeds: a search of this machine and of the repo finds the numbers only in this text, and as the open end of
    G5's fixture range (261100-261107).

## 6. What a MET does and does not show

- It shows that word order can be taught on the posed path, on all 10 fresh seeds, with **no growth step**. It closes
  G2(ii) on this path only.
- **It does not show that growth is needed.** On this path the fixed reservoir already separates the four texts, so (ii) is
  not a capacity problem here. **S0C1 (G3 C11) and c1d (G9) must be shown to need growth separately.**
- **It does not show that an answer survives more teaching.** Teaching stops at the tenth solved read in a row. On the
  exposed seeds, 17 of 38 cells had solved at least once earlier and lost it again before they settled.
- **The kept first problem is not never-forget evidence.** It is kept because each problem has its own learner.
- **It says nothing for the live chat learner.** That learner carries the stack and has not learned word order (A_ii, 0
  of 8). The A_ii repair stays parked and seeds 8100-8129 stay unread.
- **It does not show a general sense of order.** G2 teaches and asks the same four texts; "held-out" means new
  presentations with learning off, not new sentences.
- **It turns nothing on.** The reader stays refused on the live home (READER_CODE_LIVE). A live default is Luan's own yes.

## 7. Ambition check (raising-ambition, self-applied; axis: depth)

- **Picked:** G2's frozen rule and code as the judge, with a plant for each way the result could be false, and the re-ask.
- **Next rung up:** teach some word quadruples and ask new ones, a real test of order as a rule. Ruled out here: the plan
  fixes (ii) as these four texts, and a new problem needs its own registration and construction check first.
- **Outside judge:** G2's `solved` and `attempt`, written before this reader existed, and the presized control.

## 8. Review record

- r0 was read by two fresh reviewers (T131's own lenses C, plan and evidence, and D, code as built), both CONFIRM WITH
  CHANGES. Both found that a failure of `main` on the first problem would have read VOID or HALT, never NOT MET, because
  `shared` fails with it. Fixed in the driver, the judge and section 4.
- Also folded: the judge accepted incomplete re-asks and cut attempts; the runner could not do the one allowed restart;
  `today` was given more weight than it can carry; 0.7 was not marked as a choice; PR 160 was missing from the conditions.
- r1 was read by reviewers A and B (2026-12-22, through the coordinator), both CONFIRM WITH CHANGES; ten seeds, all
  passing, stays. All folded in r2: the wording changes, the carried `main` failure, "k of 10", the Python pin, the
  driver-hash check, and B's runs. **B's 16-seed condition is met:** `shared` and `presized` did what they must on all 16.
- **B's recommendation adopted:** `today` is replaced by `onetick`, reported only. In the driver only that arm's reader
  changed; in the judge only its name and expected reader, and the printed report. The verdict code is unchanged (same
  syntax tree). **One correction to its reason:** B expected ii.xor on 0 of 3 seeds. Under this read's rule and budget it is
  1 of 3: 9901 reads 12 of 16 at epoch 60 and is solved at 94.
