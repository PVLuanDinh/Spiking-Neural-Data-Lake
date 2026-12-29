# G2(ii) word order on the posed path, order-code reader: result of the one counted read (2026-12-23)

Status: SIGNED by reviewers A and B (2026-12-23). The registered text is `G2II-ORDER-CODE-PREREG-DRAFT-1222.md` at a9fa55942.

## Reading: MET

`main` solved both problems on **10 of 10** fresh seeds (261108-261117, SPENT), and the first problem was still right when
asked again on 10 of 10. No VOID, HALT, NOT MET or NOT KEPT line was listed.

- **Run:** 2026-12-23 20:23Z to 22:47Z, cloud, 60 of 60 jobs, all exit 0, no restart. Judged once.
- **Pins hold:** all 120 rows carry src tree 617c67eebb63, driver 7e2be23c6e34 and Python 3.15.0b4. The judge
  (d25315c6c2e7) prints the same driver hash as the pins line. Reviewer A checked the hashes, the tree and the Python version.
- **Files:** `g2ii-order-code-1222/block-261108/` (`rows.jsonl`, `reading.json`, `done.txt`).

| arm | ii.twin | ii.xor | what it had to do |
|---|---|---|---|
| `main` | solved 10 of 10, 13 to 16 epochs | solved 10 of 10, 17 to 30 epochs | solve both |
| `main`, first problem asked again | 16 of 16 on both splits on 10 of 10 seeds, every drive bit-identical | (alternates by seed) | keep it |
| `ordrem` | 8 of 16 at all 4,000 reads, texts read as one | the same | fail both |
| `shuf` | no solved read in 4,000 (0 to 12 of 16) | the same | fail both |
| `presized` | solved 10 of 10, 10 to 11 epochs | the same | solve both |
| `shared` | solved in turn, then exactly 8 of 16 on the first, on both splits, on 10 of 10 | (alternates by seed) | lose the first |
| `onetick` (reported only) | **solved 10 of 10**, 14 to 83 epochs | **solved 10 of 10**, 27 to 94 epochs | no requirement |

## What this shows

On 10 fresh seeds, the posed path with `event.v2/ticks4` learned G2's word-order mapping and its separable twin, by G2's own
rule of 10 solved reads in a row, with no growth step. By the registered text, **G2(ii) closes on the posed path**, once A
and B sign. One-sided at .05, this excludes a per-seed rate of 0.74 or less.

## What it does not show

- **It does not show that the four-tick code is needed.** The one-tick reader `event.v1/raw` also solved both problems on
  10 of 10 seeds. It was slower: ii.xor took a mean of 42.9 epochs against 21.1.
- It does not show that growth is needed. S0C1 (G3 C11) and c1d (G9) must be shown to need growth separately.
- It does not show that an answer survives more teaching. In 8 of 20 `main` cells the answer was lost at least once between
  the first solved read and the final ten.
- "Kept" means kept by separation: each problem has its own label learner. It is not never-forget evidence.
- **It does not show one learner holding both tasks.** The `shared` arm lost the first problem on 10 of 10, and G3 C11 needs
  both on one shared learner.
- "Held-out" means new presentations of the same four texts with learning off, not new sentences.
- It says nothing for the live chat learner (A_ii, 0 of 8; repair parked), and nothing about a general sense of order.
- It turns nothing on. The reader stays refused on the live home.

## Side check on the one-tick reader (after the block, exposed seeds only, no claim)

`onetick` had solved ii.xor on 1 of 3 exposed seeds before the block, so 10 of 10 was a surprise. It was run again with the
same driver and src tree on all 19 exposed seeds (`g2ii-order-code-1222/rows-post-onetick-exposed.jsonl`).

| ii.xor | `main` (four ticks) | `onetick` |
|---|---|---|
| 19 exposed seeds | 19 of 19 (sizing) | 10 of 19 |
| 10 fresh seeds (this block) | 10 of 10 | 10 of 10 |

- 9901 repeats its earlier score at every epoch, so the instrument did not change.
- On ii.twin, `onetick` solved 18 of 19 exposed seeds (not 50452).
- **The gap is partly explained by the rows (reviewer A).** With one tick, `texts_read_apart` is below 4 on six of the 19
  exposed seeds (50452, 50453, 50462, 50463, 50464, 50467), and ii.xor failed on all six. It is 4 on all ten fresh seeds.
  A's inference: two texts with one drive get one answer, so ii.xor cannot be fully right if their labels differ. On the
  other 13 exposed seeds one tick solved 10, against 10 of 10 fresh (Fisher two-sided .23).
- **Explained after the fact (reviewer B, learner-free).** On all nine exposed seeds where one tick failed ii.xor, the four
  one-tick patterns cannot be split by any weighted sum of the lines; on all 20 seeds where it solved, they can. In 4,000
  other reservoirs one tick can split them in 69%, four ticks in all 4,000. The fresh block was a lucky one for one tick
  (about 2.4%).
- All of this was looked at after the fact and carries no claim. A later sized read of one tick against four should report
  `texts_read_apart` per seed, and B's split check. One tick cannot split ii.twin in about 14% of reservoirs either.
- The exposed seeds favour the four-tick reader, but K = 4 was chosen on some of them, so they cannot carry a claim. Whether
  four ticks are needed is an open question for its own sized read.

**History to cite with this result:** K = 2 NOT RELEASED on 50452-50459; K = 4 RELEASED on 50460-50467 as a second attempt;
this is the third counted block for this reader line on these two problems.

## Plan line to add under PLAN-FINAL's dated G2(ii) paragraph (confirmed by A and B; now in the plan)

> *DATED 2026-12-23 (reviewers A and B; the text above is not edited):* **G2(ii): CLOSED on the posed path.** The order-code
> reader (event.v2/ticks4) solved ii.twin and ii.xor on 10 of 10 fresh seeds (261108-261117) by G2's own rule, with no growth
> step. **G3 C11 and G9 no longer wait on this read. Each must still show that it needs growth with its adopted reader**, and
> C11 also needs both tasks on one shared learner, which this read did not show. The live chat learner has still not learned
> word order (A_ii parked). *Evidence:* PR 161, `docs/handoff/readout-encoding/G2II-ORDER-CODE-RESULT-1223.md`.

## Review record

- **Reviewer A, 2026-12-23 23:10Z, at a4368a5bf: SIGNED** the reading MET and that G2(ii) closes on the posed path, given three
  text edits. All three are in, as written. A reran the judge on the committed rows (same reading.json) and checked every
  bar with A's own script.
- **Reviewer B, 2026-12-23 23:14Z, at 8743723f8: SIGNED** the reading MET and that G2(ii) closes on the posed path, the "does
  not show" list with one bullet replaced (in, as written), and the plan line as proposed. B recounted all 120 rows with
  B's own script and hashed the driver, judge and runner. Not rerun: the 60 jobs. B's script is
  `g2ii-order-code-1222/reviewer-b-codes.py.txt`; its ruling and data are in the project files
  (`g2/reviewer-b-g2ii-order-result-1223/`). The author recomputed B's counts from that data: 29 of 29 seeds match.
