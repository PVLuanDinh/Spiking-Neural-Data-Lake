# G2(ii) word order on the posed path, order-code reader: result of the one counted read (2026-12-23)

Status: DRAFT for reviewers A and B. The registered text is `G2II-ORDER-CODE-PREREG-DRAFT-1222.md` at a9fa55942.

## Reading: MET

`main` solved both problems on **10 of 10** fresh seeds (261108-261117, SPENT), and the first problem was still right when
asked again on 10 of 10. No VOID, HALT, NOT MET or NOT KEPT line was listed.

- **Run:** 2026-12-23 20:23Z to 22:47Z, cloud, 60 of 60 jobs, all exit 0, no restart. Judged once.
- **Pins hold:** all 120 rows carry src tree 617c67eebb63, driver 7e2be23c6e34 and Python 3.15.0b4. The judge
  (d25315c6c2e7) prints the same driver hash as the pins line. A reviewer still has to check this.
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
- The gap between 10 of 19 and 10 of 10 is unusual for one rate (Fisher two-sided about .01, looked at after the fact). It is
  not explained here.
- The exposed seeds favour the four-tick reader, but K = 4 was chosen on some of them, so they cannot carry a claim. Whether
  four ticks are needed is an open question for its own sized read.

**History to cite with this result:** K = 2 NOT RELEASED on 50452-50459; K = 4 RELEASED on 50460-50467 as a second attempt;
this is the third counted block for this reader line on these two problems.
