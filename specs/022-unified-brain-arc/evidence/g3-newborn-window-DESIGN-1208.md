# G3 newborn plastic window (cause C6): DESIGN r0, 2026-12-08

Status: DRAFT for reviewers A and B. Nothing built. When built, it ships switched OFF (`newborn_window` absent =
today's behaviour, byte for byte). Report-only until signed.

Ask (Luan, 16:07Z): "Follow the extra-plastic rule to see if we can mimic real human brain."

## 1. What the brain does (sources read 2026-12-08)

- Ge et al. 2007 (Neuron, PMC2040308): adult-born dentate granule cells have a critical period at 1 to 1.5 months
  of cell age with enhanced LTP (larger amplitude, lower induction threshold, NR2B-dependent). After it, they
  behave like mature cells.
- Schmidt-Hieber et al. 2004 (Nature): young granule cells have high input resistance and a lower LTP threshold.
- Temprana et al. 2015 (Neuron): young cells couple to feedback inhibition late, so they are more excitable while
  they integrate.
- Bergami et al. 2015 (Neuron): experience between 2 and 6 weeks of cell age remodels the new cell's inputs and
  outputs; outside that window the same experience does not.
- Kennedy et al. 2024: T-type Ca2+ channels carry the elevated plasticity window.

The rule these share: **a new neuron's INPUT synapses learn, faster than mature ones, for a bounded time after
birth, and then settle.** The settling is what lets the brain keep old memories.

## 2. What this repo does today

`GrownUnit.w_in` is fixed at admission (`growth/grown_code.py`, field comment "frozen after admission"); only
`out` learns. No code path updates `w_in` (checked: no `w_in=` writer in `src/` outside reservoir constructors;
graph-exists: no match). So a grown unit is born mature: it can only be re-weighted, never re-tuned.

## 3. The rule, `newborn_window_v1` (one change)

For each admitted unit, age `a` = teach epochs since its admission. While `a < A_w` the unit is young:

1. On each teach event of its actor, its input weights move by a local three-factor update
   `dw_in[j] = eta_y * x[j] * psi(v - threshold) * L`.
   - `x[j]`: the frozen-code input on synapse j for this event (presynaptic).
   - `psi`: the existing surrogate (`fast_sigmoid`, `substrate/brian2_backend.py`) of the unit's own peak
     membrane against its threshold (postsynaptic eligibility, e-prop form).
   - `L`: the event's learning signal, the reader's signed error on that event broadcast through a FIXED RANDOM
     sign per unit (random-feedback e-prop). Not the unit's `out` weights: that would be weight transport.
2. `eta_y = kappa * eta_reader` (the "extra" plasticity), with `kappa > 1`.
3. At `a = A_w` the window closes and `w_in` is frozen for good (maturation). A unit counts toward a solve only
   after its window closes (A's never-forget condition).
4. Dale sign, threshold and window are untouched. `w_in` stays inside the existing input band.

Open for A and B: (a) `L` uses the teach gate's error, so under warm-key teaching it is silent exactly on the
stuck item (C1). (b) P1 forbids fixed magic constants: `A_w` and `kappa` need a derivation (proposal: `A_w` as a
fixed fraction of `teach_cap_for(problem, seed)`, `kappa` from the measured ratio of the reader's step size to the
D1 margin). Both proposals need your ruling before pre-registration.

## 4. Guards (A's and B's conditions from the C6 entry, kept whole)

Every time a young unit's `w_in` moves: re-read its certificate, re-check held silence on every solved actor
(exact `held_out` guard, B), refuse and roll back the move on any change. Dated amendments needed to: the freeze
set, PORT-ADMIT-SHARED held silence, the reach-filter skip proof, staged retention. P4b: the young-unit state
(age, moved `w_in`) is written to the lake; a restart mid-window resumes the window, it does not reset it.

## 5. Pre-registration sketch (to be fixed with A and B before any counted run)

- Arms: GROWTH frozen (today), GROWTH window, GROWTH window with `L` permuted across events (the control that
  is not the method), SHAM window.
- Endpoint: counted solve (8 of 8 held) inside the teach cap; paired sign rule over seeds.
- Power: simulate before any claim (the survival-draw row closed UNSIZED on this step; n is set by the sim, not
  by habit).
- Reachable reds: (1) a unit whose inputs are zero on the stuck item: the window must NOT solve it. (2) a move
  that breaks held silence on a solved actor: the guard must refuse it. (3) `kappa = 1`, `A_w = 0` must be
  byte-identical to frozen.
- Deletion on a null, per P8, after one 10x re-test (P8 amendment).

## 6. Order

Blocked on the cold-key replay now running (50193, then 50191 and 50196). If the reader is still starved under
the cold key, `L` is zero on the stuck item and this row would measure nothing (a vacuous null). It runs only
after the teach-versus-read gap is closed, and after the NDSNN placement row is ruled in or out.

## 7. Ambition pass (raising-ambition, self-apply)

Axis: how much of the newborn-neuron biology is ported. Picked rung: plastic input window, extra rate, closure.
Rung above: plus delayed inhibition (Temprana) and activity-dependent survival (Tashiro 2007). Ruled out by one
change per commit and row, and by the survival-draw row's UNSIZED close. Outside judge: reviewers A and B plus the
permuted-`L` control.
