# Posed cold teach: section 5 dev re-test (report-only, dev and spent seeds)

Design: `../posed-cold-teach-DESIGN-1207.md` sections 12.1 (bars, written first) and 13 (set-up). The build is
PR 23 9b2586e1 plus the section 13 exemption (462a4fa6, 49dc43bb). The run used a scratch merge of PR 58
02f46ea5 for dev seed 0. This is dev data and is not evidence of benefit.

## Bar 1: dev seed 0 staged units, fresh reader, taught through the built cold path

| rule | verdict | right at 400 | ahead by D1 at 400 | min lead at 400 | best right | best ahead | epochs at 8/8 ahead | max \|w\| (on band) | teaches |
|---|---|---|---|---|---|---|---|---|---|
| v1 | NOT SOLVED | 5 | 4 | -0.144 | 8 | 7 | 0 | 4.0 (19) | 3,200 |
| centred | NOT SOLVED | 8 | 3 | +0.063 | 8 | 7 | 0 | 4.0 (20) | 3,200 |
| (c) | NOT SOLVED | 7 | 6 | -0.018 | 8 | 7 | 0 | 1.32 (0) | 3,200 |

**No rule reaches the bar** (8/8 ahead by D1, inside band and cap, by 400).

The instrument held. All 3,200 cold-pass teach keys were held-read keys: 0 were not a held key. 3,199 of
the 3,200 warm-pass keys were not held keys. So the teaching now sees exactly the certified codes, and
the rules still do not reach the certified margin (0.377) from a fresh reader. Under the decision rule
(12.1 item 4), **a new kind of rule is justified, not another variant.**

## Bar 2: ii.twin (L1) and the L3 composite AND on spent dev seeds 50182-50189

- L1 SOLVED-HELD by 360 on 16/16, and L3 PATH SHOWN-HELD on 16/16. There are no faults. Every L1 actor
  carried `teach_key: cold_v1`.
- **No cost of cold teach shown, and none could be shown here.** Every L1 and L3 row is identical to
  stage A's warm rows on the same seeds: first floors, min leads and all fields for L3. On these
  fixtures the warm and cold codes coincide, because no carried arrival reaches the reader's code. So
  this half does not exercise cold teaching. It only shows that cold teaching changes nothing where the
  keys already agree.

## Bar 3: KEY_MISMATCH

`posed_keys` (neutered) agreed with `read_held` on every held episode in every L1 run (16 of 16, count 0
each). It also agreed at dev seed 0's checkpoint. Neutered and unneutered keys did not differ anywhere in
this re-test. Both read the empty-arrival port, because `read_held` resets the context first and
`neutered` only gates `pending`.
