# G10 stream pilot runner: design r0 (2026-12-15, DRAFT, for lens A and lens B)

Asked for by the coordinator (2026-12-15 01:24Z): the cloud-buildable E5 start conditions. This is 8e E5.11's
"pilot runner script, which runs E3's arms in E6's order and prints only what E6 lists, with a red that it
computes no difference between arms", plus E5.5's red that the runner refuses a `readout.learning_rate` range
other than (0.02, 0.20) or a start other than 0.06 (section 9's read-site line). It serves both the `cap4r`
pilot (8e) and the `cap4d` pilot (N31): the family, worlds, G and K come from the amendment, never from a
reading. Nothing here runs a seed, claims a seed or reads a learner.

## 1. What it is

One module, `instruments/g10_pilot.py`, with two commands:

- `run SPEC OUT SEED` runs one seed's arms and writes their rows (JSON lines, one file per seed). Nothing is
  read or printed beyond a done line.
- `read SPEC OUT` reads every seed's rows in E6's order, step by step, and prints only E6's list.

It is registered as AGENTS.md asks for a new module: `REGIONS`, `run_selfchecks.py` (a bare self-check on the
fixture binder), and `gates/dormancy_gate.py` `EXEMPT` with the reason "pilot runner; reached only by the
pilot's command line, no live path by design".

`SPEC` is a frozen dict in the module, one per pilot: `CAP4R` (8e: worlds 100-115, G = 3, K = 3, shift none)
and `CAP4D` (N31: worlds 200-215, G = 20, K = 3, s = 6, decisions 7-12 for w). The seed-to-world map is the
amendment's (world = base + position in the block). The block itself is passed in by the coordinator's board
line, and the runner refuses a seed outside it.

## 2. Arms (E3)

Per seed, on its own throwaway home per arm (the engine binder's `CarriedLakeEngine`, which refuses the live
home), in this order: FROZEN, LOOP, SHAM-SELECT, SHAM-RANDOM (`shadow_keep=True`). Each is `g10_arms.run_arm`
with the SPEC's G. The margin is 0 with strict "lower" (E3, r24).

At every LOOP decision a wrapper around the binder also asks:

- `aa_read(before, g)`: the A/A pair (same settings on both sides, same state and seed);
- `redraw_read(before, after, g)`: the keep-reversal read on redrawn KEEP problems (E6.5).

Both are logged on the row. Neither is asked on another arm. The raw KEEP costs of both sides of every
decision are logged (the binder's `decisions`), so E6.6 can recompute keep rates under E6.5's margin.

**Q1 (to A and B).** E3 says "at every LOOP decision, one A/A fork pair". Is the A/A pair read on LOOP's
`before` values only (rec.), or on both sides?

## 3. Pins checked before anything runs (refusals, with reds)

- `readout.learning_rate`'s range is exactly (0.02, 0.20) and its start exactly 0.06 (8a; E5.5). Any other
  value refuses, and so does a range read from anywhere but the SPEC.
- The chooser's own values are fixed at generation 0 on LOOP (E3).
- The SPEC's world list, G and K equal the amendment's (a red against `capacity_family`).
- The planted forgetting arm (E5.6) is not one of these arms and its rows are refused by `read`.

## 4. Reading (E6 order, each step fail-closed)

`read` walks E6.1 to E6.9 in order. Each step is one function that returns a printed block and a verdict.
A step whose stop fires ends the read: later steps print "NOT OPENED (stop at E6.n)". A step whose instrument
does not exist yet prints "OWED" and also ends the read. That way the runner never skips a stop by accident.

| E6 step | as built in r0 |
|---|---|
| 1 PRICE | seconds and memory per generation per arm, home copy time, one fork, one sitting, home size: from the rows. The coordinator's affordability ruling is a human stop: `read` stops here unless `--priced` names the dated line. |
| 2 POSITIVE CONTROL | the 7-of-8 pooled share and the per-seed share, from the rows. |
| 3 CROSSED CHECK (E8) | OWED in r0 (its own instrument with plants; next row). |
| 4 LIVENESS | OWED in r0 (needs fixed-rate runs; on `cap4d` it is also the shift repeat, N31 E6'(4)). |
| 5 A/A MARGIN, K | from the A/A and redraw rows: the margin rule and the reversal rate at K = 3 only. |
| 6 KEEP RATES | under step 5's margin, recomputed from the logged raw costs; the r11 triggers. |
| 7 B and G | the 0.90 quantiles, with the loose-cap stop. |
| 8 SDs | per co-primary, the paired SD of LOOP minus FROZEN and their correlation; never a mean difference. |
| 9 COUNTS | the weight spread (`g10_arms.weight_spread`, over the SPEC's decisions), menu coverage, run lengths, VOID seeds. 13c's grown-unit counts print NOT MEASURABLE until the routing record exists (E5.10). |

So r0 stops at step 3 on any real run until E8 is built. That is intended: E8 is a start condition (E5.11).

**Q2.** Should the runner refuse to `read` at all until every step's instrument exists (stricter), or read up
to the first OWED step as above (rec., so PRICE can be read early for E6.1's ruling)?

## 5. Reds

1. **No difference between arms.** The SD step computes only the SD of paired differences and the
   correlation. A red plants LOOP rows that are FROZEN's plus a constant and checks the printed output holds
   no number equal to that constant, and a source red checks no function in the module returns a mean of
   paired differences.
2. **Range and start.** A SPEC or binder with range (0.01, 0.20), (0.02, 0.21) or start 0.05 refuses before
   any home is made.
3. **Order and stops.** A planted positive-control fail stops at step 2 and prints steps 3-9 NOT OPENED.
4. **A/A only on LOOP.** On the fixture binder, `aa_read` and `redraw_read` are called once per LOOP decision
   and never on another arm.
5. **Planted forgetting arm refused.** Rows tagged with that arm make `read` refuse.
6. **Seed outside the block refused.**

All reds run on `g10_arms.FixtureBinder` (extended with stub `aa_read` / `redraw_read` / timing), so they run
in the cloud. The engine binder is plugged in at the same calls; its three binder tests fail on PR 44's base
today (`EngineRefused`, "already holds a run's harness sha"), so the real-binding test waits for E5.1's head.

## 6. What this does not make shown

E5.11's runner piece is shown only when it is built, its reds are green on E5.1's composed head, and A and B
confirm. E5.5 needs the read site (2b (a)) on that head too. E8, the planted forgetting arm and LIVENESS remain
OWED. The pilot cannot start before E5.1-E5.4, which are owned elsewhere (the held engine batch, T6b, gate 10).
