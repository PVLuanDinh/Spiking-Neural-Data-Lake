# cap4d shift check (E5.13'), run once: NOT READABLE (dated 2026-12-15)

Run on the owner's PC at PR 86 head c26786d2c, dev seeds 54048-54055 (SEEDS.md line 161, now SPENT and EXPOSED),
worlds 300-307, rates 0.02 / 0.06 / 0.2, DENSE_G 20, finished 07:39Z. Files: `capshift.jsonl` (7,392 rows) and
`readcapshift.txt`, copied unchanged from D:\AI-project\lanes\engine-1024\g10-cap4d-1215-out\.

**What it read.** Every one of the 7,392 sittings is unsolved at the cap (cost 320), on every arm, seed, world,
generation and rate. Positive control: solved share 0.0 at every rate (ok false). Shift: best rate 0.02 before and
after, t null (every cost censored, zero variance). P2 and P3 "ok" only because nothing is at the minimum.

**Why (design error, the author's; lenses A and B confirmed from code).** Design g10-cap4d-shift-DESIGN-1214
section 4 walks the BARE incumbent (`tp.canonical_incumbent`, readout only, no growth path: `_g9_context` is None
and nothing on the walk sets it). Every served cap4d id is PROVEN CAPACITY on the frozen code
(`capacity_family` docstring: "no readout setting of the frozen code solves the problem"). So no sitting could be
solved by construction; 8d's bare walk was valid for v1's readout-solvable families and was carried over to a
capacity family by mistake. The design's lens reviews did not catch it. A cloud sitting reproduces it
(seed 54048, `gen.cap4d.v1.w300.i0` and `.i9` at rate 0.2: unsolved at 320).

**Label.** Positive control FAIL by construction; shift NOT READABLE. This is not a FAIL of the L-MET lever: the
lever never met a learner that could respond. Check count: 1. Under the design ("a positive-control fail returns
the stream to A and B"), the next step is dated amendment N36 (prereg section 25), not E5.13''s FAIL fork.

**Dated note (2026-12-15, N36 r2, lens A F1).** The label above is superseded: the positive control is NOT
READABLE (no growth was possible on the bare learner; the design as written would have read FAIL). N36.3 rules
that such a control is never a FAIL.
