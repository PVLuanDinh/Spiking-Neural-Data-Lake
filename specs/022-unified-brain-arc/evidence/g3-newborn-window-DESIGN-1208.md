# G3 newborn plastic window (cause C6): DESIGN r2 (FROZEN), 2026-12-08

Status: r2 FROZEN. r1 folded A (sha 35360853) and B (on 23cd6fd81); the sec 8 debate settled 16:41Z (A b0659659,
B on r1): A and B agree on D1-D3. Still gated on the cold-key replay outcome before any build or run. Nothing built. When built, it ships switched OFF (`newborn_window` absent =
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
2. `eta_y = kappa * eta_reader`, `kappa > 1`, labelled CHOSEN (both reviewers). Value: the measured reader-step / D1 ratio
   (B); seed, epoch and arm of the measurement are fixed and the number committed before any seed claim (A).
3. Closure: at the actor's next night (next `consolidate_posed`), or at the teach cap if that comes first
   (B backstop). After closure no code path writes the unit's `w_in` again (red R1).
4. A unit counts toward a solve only after its window closes (never-forget).

### 3.1 Bounds, named with code (A)
- **No `w_in` band exists today.** `growth/grown_code.py::_check_unit` checks only finiteness of `w_in`. r1
  proposes the band `|w_in[j]| <= max |w_in|` of the unit's own birth row (no new constant). A move past it is
  CLIPPED and counted (as `_g9_reader_clipped` counts the reader band), never silently refused (B red R9).
- **Dale applies to `out`, not `w_in`** (`_check_unit`: "every output synapse on the unit's Dale side"). Inputs
  from the frozen code may flip sign deliberately under the rule; there is no Dale clip on `w_in` (A).
- **Two birth-identity checks refuse any moved `w_in` today** (`grown_code.py`, return-port checks "target/birth
  identity or frozen input changed" and "frozen target semantics changed"). Each needs a dated amendment: compare
  against birth row + journaled moves (sec 4.4), not the birth row alone, and keep refusing a moved `w_in`
  outside a journaled window commit, including on a closed unit (A, B; red R10).

## 4. Guards and records

### 4.1 Refusal (both)
Refuse and roll back on exactly: (i) any change in exact `held_out` (held_out.v1) on any REACHABLE solved actor
(B: reachable, not only the unit's own); (ii) the unit's own licence worsening (A: lift lost, margin < T, or out of
band); (iii) a move that would make the unit fire on another solved actor's held text (B). Granularity: sec 4.5.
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

### 4.5 Staged epoch commit (D2, A + B)
During an epoch a young unit's `w_in` moves on a STAGED copy (`GrownUnit` is immutable and replaced with
`dataclasses.replace`, so staging is a held copy, not a code change to the live unit). At epoch end: one exact
held_out.v1 on every reachable solved actor plus the unit's own licence check, then one atomic journaled commit,
or the whole batch is dropped. Reds R11 (a foreign read mid-epoch sees the pre-epoch `w_in`, byte-equal) and R12
(a planted bad move drops the whole batch).

### 4.6 Closure record (D1)
Record per unit at closure: age, its own teach-event count, and the window length. Report window length per seed
(it depends on the admit epoch). Driver fact, for the prereg: in the counted driver nights run only after the
teach phase ends unsolved (`tests/unit_source_recut.py`, sec 9.12 item 1), so the window is the rest of the teach
phase there; the teach-cap backstop applies when no night comes first.

## 5. Pre-registration (frozen r2)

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
  same magnitude distribution as real `L`. R8 reach filter refuses its skip while a young unit exists. R9 a move
  past the birth-row-max band is clipped and counted. R10 a moved `w_in` outside a journaled window commit, or on a
  closed unit, is refused by the birth-identity checks. R11, R12: sec 4.5.
- Deletion on a null after one 10x re-test (P8 amendment). First live use is Luan's.

## 6. Order
Cold-key replay first (50193, then 50191, 50196). If the cold gate is still silent on the stuck item, `L` is zero
there and this row is vacuous. If frozen GROWTH learns on cold keys, pick a fixture where it still fails (A).
Then measure kappa and commit it, power sim, then build (OFF). First live use is Luan's.

## 7. Ambition pass (raising-ambition, self-apply)
Picked rung: plastic input window, extra rate, closure door. Rung above: plus delayed inhibition (Temprana 2015)
and activity-dependent survival (Tashiro 2007). Ruled out by one change per row and the survival-draw UNSIZED
close. Outside judge: A, B and the permuted-`L` control.

## 8. Debate record (settled 16:41Z)

- **D1 window length:** next-night closure (A), teach-cap backstop (B). Losing option recorded: a stated share of
  the per-problem cap (B r1).
- **D2 guard granularity:** staged per-epoch batch with atomic commit or drop (A and B, sec 4.5). Losing options:
  unstaged per-epoch rollback (A r1) and per-move exact checks (B r1).
- **D3 kappa:** measured reader-step / D1 ratio, labelled chosen (B); A conceded. Losing option: plainly chosen
  (A r1).

**Dated line 2026-12-31 (reviewers A and B): WITHDRAWN, NEVER RUN, NOT NEEDED NOW.** Nothing was built, no seed was claimed
and no number exists. Section 5 asks for a problem on which growth without the window fails, "else there is nothing to
rescue": the problems grown brains pass today do not need it, because new neurons are born with inputs that fit (column source
and feed law v3, 2026-12-23/24). This does not say that the idea, which was Luan's, is wrong. It opens again only as a new
plan with its own sample-size section, for a problem that fails its exam at the full allowance while a count shows that none
of the inputs neurons are born with fits it. New problems with six to eight words come after the repaired source A and B
still have to rule on.
