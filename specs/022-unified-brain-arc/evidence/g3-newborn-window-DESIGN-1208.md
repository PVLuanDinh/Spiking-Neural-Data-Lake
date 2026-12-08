# G3 newborn plastic window (cause C6): DESIGN r1, 2026-12-08

Status: r1 folds A (sha 35360853) and B (on 23cd6fd81), both CONFIRM DIRECTION WITH CHANGES
(16:40Z). Three differences go to a debate round (sec 8). Nothing built. When built, it ships switched OFF (`newborn_window` absent =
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

While a unit is young (sec 3.3), on each teach event of its actor:

1. `dw_in[j] = eta_y * x[j] * psi(v - threshold) * L`.
   - `x[j]`: frozen-code input on synapse j for this event (presynaptic).
   - `psi`: the existing surrogate (`fast_sigmoid`, `substrate/brian2_backend.py`) of the unit's peak membrane
     against its threshold (postsynaptic eligibility, e-prop form).
   - `L = b_u . e` (B): `e` is the signed error vector of the event's COLD teach-gate read (target one-hot minus
     the reader's answer one-hot); `b_u` a fixed random +-1 vector per unit, seeded from the unit's key
     (`unit_id`, seed). Random-feedback e-prop: never the unit's `out` (weight transport).
2. `eta_y = kappa * eta_reader`, `kappa > 1`, labelled CHOSEN (both reviewers). Value source: sec 8, D3.
3. Closure: sec 8, D1. After closure no code path writes the unit's `w_in` again (red R1).
4. A unit counts toward a solve only after its window closes (never-forget).

### 3.1 Bounds, named with code (A)
- **No `w_in` band exists today.** `growth/grown_code.py::_check_unit` checks only finiteness of `w_in`. r1
  proposes the band `|w_in[j]| <= max |w_in|` of the unit's own birth row (no new constant), clipped after
  every move and counted (as `_g9_reader_clipped` counts the reader band).
- **Dale applies to `out`, not `w_in`** (`_check_unit`: "every output synapse on the unit's Dale side"). Inputs
  from the frozen code stay signed as born; r1 does not add a Dale clip on `w_in`.
- **Two birth-identity checks refuse any moved `w_in` today** (`grown_code.py`, return-port checks "target/birth
  identity or frozen input changed" and "frozen target semantics changed"). Each needs a dated amendment: compare
  against birth row + journaled moves (sec 4.3), not the birth row alone.

## 4. Guards and records

### 4.1 Refusal (both)
Refuse and roll back on exactly: (i) any change in exact `held_out` (held_out.v1) on any REACHABLE solved actor
(B: reachable, not only the unit's own); (ii) the unit's own licence worsening (A: lift lost, margin < T, or out of
band); (iii) a move that would make the unit fire on another solved actor's held text (B). Granularity: sec 8, D2.
Cost named (A, B): O(reachable solved actors) reads per young unit per guard check; it grows with reachable solved
actors, not brain size. An inverted index (held text -> solved actors) is carried as named debt.

### 4.2 Closure door (A + B)
At closure: re-judge exact held_out.v1 and read ONE fresh lifting certificate, recorded; ablation read on the
closed unit. A unit that fails the door is silenced (`GrownUnit.silenced`), never counted.

### 4.3 Skip proofs and freeze set (B HIGH2)
- The reach filter's skip proofs assume frozen `w_in`. While any young unit exists the filter reads everything,
  refusal + counter in the REACH_FILTER_SCOPED style, with a red.
- Freeze-set amendment: a young unit is never in a solved actor's freeze set (dated amendment citing the
  owner-scope line).
- Other dated amendments (C6 entry): PORT-ADMIT-SHARED held silence, staged retention.

### 4.4 Records (B; P4b)
No row per move. Moves are rebuilt deterministically from journaled teach events + rule version + age stored on
the birth row; one digest row at closure. A mid-window restart resumes age and moved `w_in` (red R4).

## 5. Pre-registration (to be fixed after the debate round)

- **Gate:** the cold-key replay (running). All arms teach on cold keys. If frozen GROWTH learns on cold keys,
  this row needs a fixture where frozen GROWTH still fails (A), else there is nothing to rescue.
- **Arms:** GROWTH frozen vs GROWTH window (decided); GROWTH window with `L` permuted across events, same
  magnitude (the control that is not the method); SHAM window report-only.
- **Endpoint:** SOLVED-LEARNED inside the teach cap with installs OFF in every arm, or counted apart (B);
  `counted_solve` as a guard (A).
- **Power:** simulate before any seed claim; power < 0.8 closes the row UNSIZED (B), as the survival-draw row did.
- **kappa sweep** x1/4 and x4: report-only, on one EXPOSED dev seed only (A, B).
- **Reds:** R1 no `w_in` writer after closure. R2 inputs zero on the stuck item: the window must not solve it.
  R3 `kappa = 1` with a zero-length window: byte-identical to frozen. R4 kill mid-window, restore == twin
  (age + moved `w_in`). R5 a move or epoch that breaks held silence is rolled back, digest byte-equal.
  R6 a move that would fire on another solved actor's held text is refused, byte-equal. R7 permuted `L` has the
  same magnitude distribution as real `L`. R8 reach filter refuses its skip while a young unit exists.
- Deletion on a null after one 10x re-test (P8 amendment). First live use is Luan's.

## 6. Order
Cold-key replay first (50193, then 50191, 50196). If the cold gate is still silent on the stuck item, `L` is zero
there and this row is vacuous. Then the debate round, then r2 pre-registration, then build (OFF).

## 7. Ambition pass (raising-ambition, self-apply)
Picked rung: plastic input window, extra rate, closure door. Rung above: plus delayed inhibition (Temprana 2015)
and activity-dependent survival (Tashiro 2007). Ruled out by one change per row and the survival-draw UNSIZED
close. Outside judge: A, B and the permuted-`L` control.

## 8. Debate round: three open differences (author's recommendation in each)

- **D1 window length.** A: close at the actor's next night (next `consolidate_posed`), no constant. B: a stated
  share of the per-problem teach cap, counted in the unit's own teach events. Fact for both: in the counted driver
  nights run only after the teach phase ends unsolved (`unit_source_recut.py`, sec 9.12 item 1), so A's rule makes
  the window the rest of the teach phase there. Recommendation: A (constant-free, matches P4d "sleep settles"),
  plus B's per-unit teach-event count recorded at closure.
- **D2 guard granularity.** A: batch per epoch, roll back the whole epoch to the last good `w_in`. B: per move,
  staged, exact held_out on every reachable solved actor. Recommendation: A's per-epoch batch is safe only if no
  other actor's read can occur inside an epoch; r2 must show that from the driver, else B's per-move.
- **D3 kappa source.** A: plainly chosen. B: from the measured reader-step / D1 ratio, still labelled chosen.
  Recommendation: B's ratio as the value (it is measured, not invented), labelled chosen, with A's x1/4 and x4
  sweep report-only.
