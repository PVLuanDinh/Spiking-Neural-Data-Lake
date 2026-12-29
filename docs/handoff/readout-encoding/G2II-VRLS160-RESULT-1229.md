# G2(ii) word order with the repaired ridge reader (event.v3/vrls160): result of the one counted read (2026-12-29)

Status: **SIGNED by reviewers A and B** (2026-12-29, A 04:29Z, B 04:30Z), at bda9dca11. The registered text is `G2II-VRLS160-PREREG-1228.md` at b74bab0c9.

## Reading: MET

`main` solved both problems on **10 of 10** fresh seeds (261441-261450, SPENT), and the first problem was still right when asked
again on 10 of 10. The judge listed no failure of any kind.

- **Run:** 2026-12-29 03:02Z to 04:27Z, cloud, 40 of 40 jobs, all exit 0, none restarted, 5.6 core-hours. Judged once.
- **Pins hold:** all 80 rows carry src tree 24ce0e4f42cb, driver 0adc3d1f0b7b and Python 3.15.0b4. Judge (dc7272f255f3) and runner
  (af09dba8345a) hash as pinned after the run.
- **Files:** `g2ii-vrls160-1228/block-261441/` (`rows.jsonl` 2272c9c09c88, `reading.json`, `done.txt`).

| arm | ii.twin | ii.xor | what it had to do |
|---|---|---|---|
| `main` | solved 10 of 10, all at epoch 10, the earliest possible | solved 10 of 10, 12 to 15 epochs (mean 13.4) | solve both |
| `main`, first problem asked again | 16 of 16 on both splits on 10 of 10 seeds, every drive bit-identical | (alternates by seed) | keep it |
| the plant: second problem's reader, first problem's questions | exactly 8 of 16 on both splits, on 10 of 10 | (alternates by seed) | 8 of 16 |
| `ordrem` | 8 of 16 at all 4,000 reads, texts read as one | the same | fail both |
| `shuf` | 2 single solved reads in 4,000 (both on 261442), never two in a row | no solved read in 4,000 (0 to 8 of 16) | never 10 in a row |
| `presized` | solved 10 of 10 at epoch 10 | solved 10 of 10, 10 to 11 epochs | solve both |

## What this shows
On 10 fresh seeds the posed path with `event.v3/vrls160` learned G2's word-order mapping and its separable twin, by G2's own rule of 10
solved reads in a row, with no growth step. One-sided at .05 this excludes a per-seed rate of 0.74 or less. By the registered text,
**G2(ii) also holds with vrls160, and this row no longer keeps ticks4.** ticks4 is deleted only after G5's D2 also passes, in its own
reviewed build, and A and B then also see how much slower vrls160 is (section 4 of the registered text).

## What it does not show
- **It does not show that ii.xor is always this quick.** On the 29 spent practice seeds three took 59, 69 and 74 epochs. This block has no such seed
  (slowest 15). With 3 slow seeds in 29, ten without one happen about one time in three.
- **vrls160 costs something:** it learns f16 more slowly than the reader with the old start (46 against 86 of 96 seeds after 200 lessons), and below
  400 lessons also ii.xor.
- **It is not never-forget evidence.** The first problem is kept because each problem has its own learner.
- **It does not show that this reader is corrected quickly.** On 2 of 29 practice seeds, old lessons outvoted 200 epochs of contradicting ones.
- **`shuf` is not a test at chance level (reviewer B).** The deal is never the true one, so each text gets its true label in only 2 of 5 deals, and a reader
  that sums all its lessons learns the opposite: all 20 attempts end at 0 of 16. So `shuf` shows that the reader follows the labels it is given;
  its 8,000 reads are not 8,000 independent tries. The two solved reads on 261442 are reads 1 and 4, before the reader has settled.
- The plant guards against mixed-up readers and labels and nothing more.
- It does not compare vrls160 with ticks4. December's block used other seeds.
- "Held-out" means new presentations of the same four texts, not new sentences. It says nothing for the live chat learner.
- It turns nothing on and deletes nothing. A live bind or default is Luan's own yes.

## Proposed line for the plan row (signed by A and B; now in PLAN-FINAL, with A's last words)
> 2026-12-29: G2(ii) repeated with `event.v3/vrls160` on fresh seeds 261441-261450: both problems solved on 10 of 10, the first kept on 10 of 10 (kept by
> separation). ticks4 is no longer kept by this row; G5's D2 still keeps it. Four fixed texts; turns
> nothing on.
