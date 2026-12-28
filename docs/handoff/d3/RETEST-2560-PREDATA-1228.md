# The one 2,560-unit re-test for D3's two threshold rules and D2's mask: pre-data text, 2026-12-28 (d1, DRAFT)

Not frozen. No seed is named or run. It needs: C and D (code), A and B (plan), and the board's seeds.

## 1. Why

POLICIES P8 (amendment item 2) lets a powered null delete a method only after one re-test about 10 times larger. Three
null records at 256 units wait for it, and all three name one shared campaign of at least 2,560 units:

- the per-tick threshold rule and the ext-only twin: `specs/022-unified-brain-arc/evidence/d3-per-tick-null-record.md`;
- the criticality mask: `specs/022-unified-brain-arc/evidence/d2-criticality-mask-null-record.md`.

Until it runs, `reservoir/d3_per_tick.py` stays as dormant code with an exemption, and amendment item 3 keeps every battery
red after the arc that lands it until a RETEST-RECORD exists. So PR 34 should not land before this read. Nothing here touches the live pool,
TUNED, a brain, a lake or any posed problem.

## 2. What runs

`retest2560.py` imports the three measured runners (`e1_run.py`, `e1_ampctl.py`, `d2_sweep.py` with `probe_basis.py`) and
changes only these things:

| Changed | From | To | Why |
|---|---|---|---|
| born size | 256 | 2,560, by `make_reservoir(seed, 2560)` | the re-test axis |
| ticks (D3 parts) | 600 | 6,000 | the readout has 2,561 features; 600 ticks give 300 training rows (wg_wide.py's reason) |
| readout solve | one per channel and delay | one per delay | speed; a red pins it to `e1_run.capacity` within 1e-9 at 256 units |
| D2 saturation cap | 0.6 x 256 | 0.6 x 2,560 | same share |
| D2 climb moves | 8 entries | 80 entries | same share of the mask |

Weights (w 0.25), k 8, lambda 0.9, g 4, constants c_q 98484 and 99416, gains, streams, masks, kicks, reds and bands are as
measured. TUNED is still the adopted setting, so the weight scale is not a question here.

- **Part C4** (per-tick rule): streams rank1 and multi, gains 0.1, 0.3, 1, 3, 10; arms per-tick, twin, constant 1.0.
- **Part AMP** (twin): the nuisance-amplitude control at gain 1, spreads 0, 0.05, 0.15, 0.30 and W = 0.0423; arms twin,
  its own mean threshold held fixed, constant 1.0.
- **Part D2** (mask): 49 candidate wirings, 2 reds and the climb per seed.

**Seeds asked:** 32 fresh for C4 and AMP together, and 8 fresh for D2 (the counts of the twin's null and of D2's). One look
each, no stopping early.

## 3. Decision rules

**C4.** Per seed, the per-tick rule minus the twin, averaged over the five gains. Per stream, on 32 seeds:
- VOID if the per-tick rule does not beat constant 1.0 (95% lower bound at or below 0; it did by +0.76 and +0.52 at 256
  units), or if either rule's mean memory at a gain is above 95% of the most the score can reach;
- PASS if the 95% interval's lower bound is above 0 (one-sided 0.025, C4's own level);
- NULL if not PASS and the detectable effect (power 0.8, from the seeds' own spread) is at most 0.10;
- INCONCLUSIVE otherwise.

The rule: any VOID gives VOID. PASS on both streams gives NULL NOT REPEATED. PASS on one stream only gives SPLIT: it
returns to the reviewers and nothing is deleted, although the method's family needs C4 on both. Else NULL on at least one
stream gives NULL REPEATED. Else INCONCLUSIVE.

**AMP.** Twin minus its own fixed threshold, at spread W only: NULL REPEATED if the 95% upper bound is below +0.10; NULL
NOT REPEATED if the lower bound is above +0.10; else INCONCLUSIVE. VOID first, if the twin does not beat its
fixed threshold at spread 0.30 (95% lower bound at or below 0; at 256 units it was +0.169 [+0.141, +0.197]), or if either
arm's mean memory at a spread is above 95% of the most the score can reach. The other spreads, and twin minus constant, are reported.

**D2.** `d2_read.seed_class` unchanged. Any VOID seed gives VOID. At least 6 of 8 seeds in band on both kick sets gives NULL
NOT REPEATED. All 8 seeds below the band gives NULL REPEATED. Anything else is INCONCLUSIVE.

## 4. What follows from each label

| Label | Per-tick rule, twin | Mask |
|---|---|---|
| NULL REPEATED | the rule is deleted in its own commit with the closing record; list below | record closed; there is no code to delete |
| NULL NOT REPEATED | the code stays; C4's other family members, or the twin's reopening condition, get their own pre-data text. Nothing ships from this read | returns to C and D; nothing is built from this read |
| SPLIT, INCONCLUSIVE, VOID | returns to the reviewers; no deletion | the same |

**Deletion list (D).** If only one rule goes, only its classes and tests go; the module, the hook and the dormancy row stay
for the other. If both go: `reservoir/d3_per_tick.py`; its line in `snn_data_lake/__init__.py`, its dormancy row and its
self-check tier; the hook in `recurrent_pool.py` (`_set_thr`, `_thr_rule_on`, the `charge_q` argument, the call sites in the
pool's step and in the forward twin's); the two `getattr` reads in `engine/brain.py` (lines 216-217);
`tests/test_d3_adaptive_threshold.py` and `tests/test_d3_ext_threshold.py`; the module count in `test_g8_move_gate.py`. The
restore refusal in `brain.py` (line 625) stays: a saved record that names either rule must still be refused. After that
`e1_run.py`, `e1_ampctl.py` and `retest2560.py` no longer run; the closing record names the last commit where they do.

**Predictions, written before this text by the records:** all three nulls repeat (D for the twin; C and D for the mask). For
the per-tick rule this thread expects the same.

**What it cannot say:** nothing about a different weight scale, about posed problems, or about real input.

## 5. Reds and refusals

- The runner refuses a seed that is not written in it, an existing or unfinished output file, and code imported from another
  checkout. It fires the capacity parity red on every arm kind, the damage-trace parity red on each D2 seed's first mask, and
  D2's two instrument reds on every seed.
- The reader refuses a `.part`, a missing, extra or duplicate cell (the exact list of cells and wirings), and rows written by code other than its own checkout's
  (the src tree, the native build, the runners' and readers' hashes, Python and numpy); the runner refuses an unclean src. Its selfcheck reaches every label of every rule from planted cells.
- A seed stopped from outside (kill, lost container, time limit, no memory, full disk) starts again from the beginning and is
  listed. A red or any other error is not repeated and goes to the reviewers.

## 6. Seen before the freeze

Fixture seed 0 was run once through both parts to check the code and the cost, and its numbers were looked at. They are not
data. Per-tick minus twin, mean over gains: rank1 -0.045, multi +0.004. Twin minus its fixed threshold at W: +0.06; twin minus constant at W:
-1.43. The mask sweep: largest upper bound 0.756, reds 0.12 and 1.11, climb 0.60 on kick set A and 0.52 on B. No threshold above was chosen from it: 0.10, 0.025, the bands and the seed counts come
from the 256-unit texts. The ceiling lines, the per-tick-minus-constant line and the
spread-0.30 control are new; all were written before any real seed, the last one after fixture seed 0 was seen (+0.43 there).

**Cost, measured:** 5.7 minutes per seed for C4 and AMP, 4.8 for D2, on one thread with two running, about 1 GB each. 40
seeds are about 3.7 core-hours, so 1 to 2 hours in one 4-core cloud container.
