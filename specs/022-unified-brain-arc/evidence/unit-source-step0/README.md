# G3 unit-source row, STEP 0 reading (2026-12-07, dev, report-only, builder's reading, awaiting A+B)

**Label: "Step 0, dev fixture, brain seed 0, throwaway home, no seeds; builder's reading".** Step 0 is a STOP
point (build record line 2). No source code was written. Seeds 50174-50181 remain held and unspent.

Tools: `tests/unit_source_step0.py` (P0-1) and `tests/unit_source_step0_p02.py` (P0-2), at the commit that
adds this file. Rows: `p0-1.jsonl` (20 items) and `p0-2.jsonl` (32 binds). Cloud key: as in
gate10-branch-k-exact-read (Linux, CPython 3.14t).

## P0-1 selective-unit witness (input LP, |w_in| <= 2 theta, sign-free)

| problem | silent set | per-item result |
|---|---|---|
| ii.xor (signed support, 4 items) | own other texts + held texts of the forced fixture's solved actors | **CODE-LIMITED by identity on all 4.** ii.twin holds the same 4 texts (opposite labels on 2), so any xor detector fires on a solved problem's held text. This is exact (identical rank codes), not an LP reading. |
| ii.xor, own texts only (beside) | its 3 other texts | EXISTS on all 4, margin 0.136 theta |
| i.S0C0 (forced driver's P), 8 items | own other texts (contexts included) + xor, twin, c1d texts | EXISTS on all 8, margin 0.847 theta; the code's own `latency` confirms (fires on target, silent on all 42) |
| i.S0C1 (P'), 8 items | same | EXISTS on all 8, margin 0.847 theta; real check ok |

## P0-2 k\* through the pool feed (planted P0-1 detectors, one per distinct probe text)

| problem, arm | feed | k = 0 (no unit) | k = 4 detectors |
|---|---|---|---|
| i.S0C0, RSTDP_BRAIN / RSTDP_D | 0.0 and 0.5 | **SEPARABLE_IN_CONE** (margin 1.0) | SEPARABLE_IN_CONE |
| i.S0C1, RSTDP_BRAIN | 0.0 | UNRESOLVED, margin 0.0912 | identical keys (units invisible) |
| i.S0C1, RSTDP_BRAIN | 0.5 | UNRESOLVED, 0.0912 | UNRESOLVED, 0.0443 (worse) |
| i.S0C1, RSTDP_D | 0.0 / 0.5 | UNRESOLVED, 0.0834 | identical / UNRESOLVED 0.0439 |
| ii.xor, RSTDP_D (own-text detectors) | 0.5 and 1.0, signs -1 and +1, k = 1, 2, 4 | UNRESOLVED (band LP status 2) | all UNRESOLVED; best margin 0.0686 (k = 2, sign -1, feed 0.5); at feed 1.0, sign -1, k >= 2: "Part D STATE licenses no growth" |

No planted set reached SEPARABLE_IN_CONE where the problem was not already separable, so **no judged lift and
no k\* <= 4 through a uniform feed.** P0-3 (door pass) was not run, because there is no set with a judged lift
to pass.

## Findings (builder's reading)

1. **The forced driver's fixture gives grown units zero feed.** `_bind` defaults to `feed=0.0`, and
   `alpha_retention_port._admit` appends a 0.0 feed column for every admitted unit. With feed 0, the posed keys
   are byte-identical with and without 4 planted detectors. So in d9c99be1/d61aea55 no grown unit, from any
   source, can change P's posed read. This is SELECTIVE-BUT-FEED-LIMITED by fixture construction.
2. **Under 13.2 the re-run would license no draw.** P = i.S0C0 is already SEPARABLE_IN_CONE with no units (the
   held-read misses that triggered the dev offers are learning misses, not capacity). P' = i.S0C1 is
   UNRESOLVED. Neither is CAPACITY.
3. **The in-code certificate cannot license xor.** `diagnose_posed` reads ii.xor RSTDP_D as UNRESOLVED (float
   band LP status 2). The signed CAPACITY_IN_BAND (270e00df) comes from the exact dev tool in tests/, which the
   loop does not call.
4. **xor's held-silence conflict is structural.** On any fixture where ii.twin is solved, the door's silence
   judge refuses every unit that fires on any of xor's 4 texts. Never-forget by text silence forbids exactly the
   unit xor needs.
5. **A uniform feed does not carry selectivity to the reader.** Planted detectors with feed f on every one of
   the 256 pool lines moved margins by at most about 0.07 and never produced SEPARABLE_IN_CONE. The output half
   (which pool lines a new unit drives) is not designed anywhere.
6. Beside: the forced driver draws P's BIND unit before P has any certificate, so the witness target is
   undefined for it.

## What the reading asks of A+B (no step taken)

The source half is buildable (P0-1 EXISTS with margin 0.85 theta on P/P'). But Step 0 says that a selective
input row is not what blocks growth here. The blockers sit on the output side and the gate side:
- (a) an **output-path row**: a grown unit's feed column targeted at the pool lines the reader keys on (the
  witness's lines), replacing zero or uniform feed, with its own reds and Step 0;
- (b) a **fixture swap** for the judged run: a P that the in-code certificate reads CAPACITY, whose texts no
  solved actor holds, and which the bare reader fails (for example a cap4r problem from the PR 28 contract);
- (c) an **in-code exact certificate route** (moving the exact LP tool to src under review), or a ruling that
  UNRESOLVED-with-exact-dev-CAPACITY licenses growth.
- Builder's recommendation: (a) and (b) first, in one design; (c) after. The source build stays held until both
  confirm. The re-run of d9c99be1 on 50174-50181 cannot test growth as the fixture stands (finding 1), so I ask
  whether those seeds should stay held for a re-cut driver.
