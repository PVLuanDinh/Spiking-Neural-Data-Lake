# k* under Dale: dated correction (2026-12-07, dev, no seeds)

Tool `tests/unit_source_kstar.py` (argv `DALE=1`, `SIGN=+1`), same lake, same licence (i.S1C0
CAPACITY_IN_BAND, margin 0.1008, T 0.2112), same indicators as `../i.S1C0.jsonl`.

**Finding.** The k* = 1 recorded at de611554 (`../i.S1C0.json`, "oak fox", m 0.3071) used a column with
+0.5 entries on a sign -1 unit. The bind refuses such a unit (Dale: "REFUSED: unit ... synapse ... is 0.5").
The re-cut driver met this at its first admit. So the recorded k* lifts on a column that cannot be bound.

| indicator sign | column law | every subset (7 for -1, 2 read for +1) | k* |
|---|---|---|---|
| -1 (Q3 as frozen) | Dale: only d_l < 0 lines (<= 0) | CAPACITY_IN_BAND 14/14, margin 0.1008 = base, on all 7 subsets | **none** |
| +1 (sensitivity) | Dale: only d_l > 0 lines (>= 0) | "elm owl" CAPACITY_IN_BAND 0.1019; **"oak fox" SEPARABLE_IN_CONE 14/14, m 0.3049 >= T** | **1** |
| -1 (de611554) | no law (mixed signs) | "oak fox" SEPARABLE_IN_CONE m 0.3071 | 1 (unbindable) |

Reading (not measured beyond the table): on this fixture the lift needs the unit to ADD feed on the lines the
producer marks positive; an inhibitory unit can only subtract, and subtracting does not move the
certificate. `column_from_sensitivity(..., dale=)` is PROPOSED code, pending A+B.

Files: `sign-minus1-dale.json(l)`, `sign-plus1-dale.json(l)` (the +1 read stops at the first lift, as the
tool does).

## Runnable on head (A 15:27Z low): signed probe, report-only

`tests/unit_source_kstar.py <out> DALE=1` (SIGN -1) now calls `witness_column(..., signed_probe=True)`: the
probe is -f0 (passes `bind_checked`), d_l is reported per +f0 (negated, first order), columns <= 0. Red
`test_r_witness_column_refuses_a_probe_the_bind_refuses_and_restores[True]`.
Result `sign-minus1-dale-signed-probe.json(l)`: **k* = none**; every subset CAPACITY_IN_BAND 14/14, margins
0.1007-0.1676, all < T 0.2112 ("oak fox" alone 0.1676). The finding's words hold on head; "at margin 0.1008"
is the 135da84b (+f0 probe) number. The +f0 probe there was itself a synapse the bind refuses.
