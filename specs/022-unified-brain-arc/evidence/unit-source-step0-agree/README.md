# Step 0 agreement table: in-code exact certificate vs dev tool (2026-12-07, report-only, STOP point)

- **Run.** Dev, brain seed 0, no seeds. A+B GO 10:11Z.
- **Code.** Build 10a3fe7e plus amendment 73a2bc74 (design sec 9: the 14 perturbed reads always run; the
  weakest kind is reported).
- **Driver.** tests/unit_source_step0_agree.py.
- **Binds.** Same as the Step 0' pick (f47df27d): RSTDP_D, with the silent seed unit.
- **Comparison.** The in-code read is `diagnose_posed` (one decision = base read plus 14 perturbed reads,
  under EXACT_BUDGET 600 s / 200k pivots). The dev tool is `tests/branch_k_exact_lp.py` as it stood at
  f47df27d (`git show`), run on the exact inputs `cone_core` received, one read, warm start.
- **Tool cap (disclosed).** The tool ran in a forked child capped at 600 s wall. I added that cap at 10:31Z,
  after aii ran past 600 s. Rows: agree.jsonl.

| candidate | in-code (kind, sensitivity) | dev tool | m_band in-code = tool | in-code s / pivots | tool s / pivots | reading |
|---|---|---|---|---|---|---|
| i.S1C0 | CAPACITY_IN_BAND, licenses 14/14 | CAPACITY_IN_BAND | 0.100814 = 0.100814 | 65 / 2,220 | 4.2 / 148 | same kind |
| i.S1C1 | CAPACITY_IN_BAND, licenses 14/14 | CAPACITY_IN_BAND | 0.101154 = 0.101154 | 62 / 2,220 | 3.7 / 148 | same kind |
| aii | UNRESOLVED (over budget, 600 s, 4,089 pivots) | UNRESOLVED (over 600 s cap) | - | 600 / 4,089 | 600 / - | UNRESOLVED on both, not licensed |
| U | CAPACITY_IN_BAND, licenses 14/14 | CAPACITY_IN_BAND | 0.100064 = 0.100064 | 72 / 2,220 | 5.1 / 148 | same kind |
| U_S | CAPACITY_IN_BAND, licenses 14/14 | CAPACITY_IN_BAND | 0.091529 = 0.091529 | 73 / 2,220 | 4.9 / 148 | same kind |
| ac1d | UNRESOLVED (over budget, 600 s, 3,273 pivots) | CAPACITY_IN_BAND (112 s, 581 pivots) | - | 600 / 3,273 | 112 / 581 | **in-code UNRESOLVED (budget); tool CAPACITY_IN_BAND in 112 s for one read**, counted apart, not licensed |
| i.S0C1 | CAPACITY_IN_BAND, licenses 14/14 | CAPACITY_IN_BAND | 0.083360 = 0.083360 | 64 / 2,220 | 4.0 / 148 | same kind |
| i.S0C0 | SEPARABLE_IN_CONE, licenses 14/14, real read right | WITNESS_IN_BAND | 2.347525 = 2.347525 | 56 / 2,220 | 4.1 / 148 | same kind |

T = 0.211249 (D1) on every decided row. m_cone = 1 (margin cap) on all of them, so none is a cone capacity.
Every system is 64 rows x 73 columns.

**No verdict contradicts another.** On every row where both sides decided, the kind agrees and the exact
band margins agree to every printed digit.

**ac1d:** the driver labelled it "SIDE DISAGREEMENT (stop)" mechanically, because it treats UNRESOLVED as a
side. It is not a contradiction: the in-code decision ran out of budget. The tool's single read took 112 s.
The in-code decision runs 15 reads (base plus the 14 that sec 9 requires), so about 15 x 112 = 1,700 s, past
the 600 s budget. Under sec 7.2 an over-budget result is UNRESOLVED and licenses nothing. A+B decide whether
this counts as a stop.

**Cost finding:**
- An in-code decision costs about 15 times one read, as sec 9's scale line says.
- At this size that is 56-73 s per decision.
- The 600 s budget now cuts off ac1d (and aii, which the tool cannot finish in 600 s either).
- Options for A+B:
  - raise the budget for perturbed decisions;
  - stop the perturbations early once a read crosses sides;
  - B's relative trigger (sec 9, narrowing row).

**What it means for the re-pick (not run; it waits for A+B):**
- c1 (CAPACITY, licensed) now holds for i.S1C0, i.S1C1, U, U_S and i.S0C1.
- It fails for aii and ac1d (over budget) and for i.S0C0 (SEPARABLE).
- f47df27d recorded c2-c4 passing on every candidate.
- So the unchanged rule would pick i.S1C0, the first in the list. That is a prediction, not a pick.

**SIGNED by A+B (2026-12-07 11:12Z).** ac1d is not a stop. The driver's "SIDE DISAGREEMENT (stop)" label
in agree.jsonl is mechanical: it counts UNRESOLVED as a side, so read the table above instead.
