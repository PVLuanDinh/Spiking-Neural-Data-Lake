# Does the repaired vrls keep the other seven problems? (T131, 2026-12-26)

By the joint ruling of A and B (09:37Z), written before any seed is refitted. Offline, spent seeds 261200-261295, exploratory. No `src/` code is written and no
fresh seed is claimed before it has been read. It follows `VRLS-C1D-LOOK-RESULT-1226.md`.

**The repair:** one constant. P starts at I/1,600 instead of I. Same recursion, same state, same exactness. At 1,600 lessons that is a ridge of 1 x lessons.
**The risk:** a stronger ridge learns less by heart and favours the directions in which the pool varies most. A cue 16 turns old (f16) may sit in a weak one.

## Method (`vrls-c1d-look-1226/keep.py.txt`, sha256
af2d21bf57ffe045b574a477ef39bb7897f0853175443fe526ba1ebd6826cfdc)
1. For each of the block's seven other problems and all 96 seeds: the percept of every distinct lesson and held episode, through the benchmark's own bind.
2. The refit at today's start must give vrls's own answers in the block, on every problem and seed. One difference: VOID, stop.
3. The refit at start 1,600, judged. Starts 160 and 16,000 are printed and never judged. **No second value is tried after a failure.**
4. The rows are read once, after all 672 jobs have ended. Until then only exit codes are counted.

## The bar, per problem
Lost = seeds that today's vrls solves (held score at least 0.95) and the new start does not. Gains elsewhere are printed and never subtracted.

| Lost of 96 | Then |
|---|---|
| 0 to 4 on every problem | go on: write the design |
| 5 to 12 on any | to A and B, with the power a fresh block would have |
| more than 12 on any | stop, back to A and B |

## Sample size (P1)
- One-shot: all 96 spent seeds, no fresh seed. Zero lost of 96 still allows a true loss of up to 3% of seeds (95% bound), four lost up to 9%.
- Measured SD: none applies, the count is of solved seeds; today's vrls solved 96 of 96 on all seven in the block.

margin: 4 (seeds lost of 96)

## Seen beforehand, on seed 3 only (the benchmark's fixture seed, never evidence)
On f16, i.S1C1 and ii.xor the refit repeats vrls's answers with 0 differences, and every start gets every held episode right. On f16 the taught episodes fall from
1.000 (today) to 0.997 (1,600) and 0.993 (16,000).

## Cost
About 98 seconds an f16 job and 3 to 4 seconds the others: about 3.4 core-hours, under an hour at four at a time in the cloud. It stops above 6 core-hours.
