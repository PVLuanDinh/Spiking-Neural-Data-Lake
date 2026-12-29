# Why vrls misses c1d's new texts: what the look said (T131, 2026-12-26)

SIGNED by A and B (09:36Z, 2026-12-26, at f312b3041), B with the correction below. Each refitted all 96 seeds with other code and got every count. Plan: `VRLS-C1D-LOOK-PLAN-1226.md`, signed at ba719b953, script sha256
84a36aa438ba8c44fa88de6cb1ab0c410782cd12ce4091141373f5091404fd88. Exploratory: spent seeds, offline refits, never evidence for a reader.

## Reading: YES, the fixed ridge is a cause
rho 10 was chosen on 261200-261247 and pushed at c6809ba18db2005d83d7393cc3fab924ddd3ed64. After that push, 261248-261295 was refitted and read once:
- **Gain over today's ridge: 0.056 of the 20 untaught texts, 90% interval 0.040 to 0.073.** The signed bars were a lower bound above 0 and a mean of 0.013.
- 29 of 48 seeds get more texts right, 2 fewer, 17 the same.
- The refit repeats vrls's own answers in the block on all 96 seeds, with 0 differences.

Share of texts right:

| Ridge | first half, 20 texts | second half, 20 texts | second half, the 12 held alone |
|---|---|---|---|
| today's (1, fixed) | 0.896 | 0.916 | 0.905 |
| 0.01 x lessons | 0.927 | 0.941 | 0.934 |
| 0.1 x lessons | 0.943 | 0.951 | 0.943 |
| 1 x lessons | 0.956 | 0.971 | 0.962 |
| **10 x lessons** | **0.966** | **0.972** | **0.965** |
| 100 x lessons | 0.964 | 0.962 | 0.957 |

- On the same 12 texts of the second half, on file from the block: ticks4 0.925, event.v1/raw 0.920. No reading was planned for that comparison.
- The strongest ridge was not chosen, so the best strength does not lie past the end of the list. 1 and 10 x lessons are close; this look does not separate them.

## What it does not show
- That a reader with a stronger ridge keeps f16 and the other six problems. Nothing but c1d was refitted.
- That it works as a reader. **Correction (B):** the plan said a stronger ridge needs its own online rule. In practice it does not: the strength hardly
  matters over a wide range, so today's recursion started at P = I/1,600 gets 0.956 and 0.971 here (the row "1 x lessons"). It fades as lessons grow: at
  12,800 lessons it gets 0.946 and 0.955 (B's refit, exploratory), still above today's 0.897 and 0.915.
- That the ridge is the whole cause. The percept is not a second suspect by this look: event.v1/raw's fired lines under today's ridge get 0.829, below the
  membrane's 0.916 (report only).
- Anything about the choice between ticks4 and vrls. It stays open to 2027-02-28.

## The run
192 recordings, all exit 0, 222 seconds; the refits took seconds. The first half's SD of the gain (0.084) gave a power of about 0.68 for a gain of 0.026,
as disclosed before the second half was read. Files: `vrls-c1d-look-1226/` (both refits, both printouts, exit codes). The percept files are not
committed (they can be recorded again in minutes); a copy is in the project folder.

## Next (A and B, joint ruling, 09:37Z)
The repair is one constant, P = I/1,600 at the start. Before any `src/` code, the same offline look on the block's other seven problems:
`VRLS-START-KEEP-PLAN-1226.md`. If it holds, the design, and then its own signed plan on fresh seeds against ticks4 and today's vrls.
