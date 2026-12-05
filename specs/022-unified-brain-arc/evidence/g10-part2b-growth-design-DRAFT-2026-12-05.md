# G10 amendment 5, Part 2(b): growth on reused words under `combined` — design text DRAFT r0 (2026-12-05)

UNCERTIFIED draft, not to merge. For both reviewers' debate round. NO run: any run waits on precondition
(a)'s result (`g10-protected-certificate-CRITERIA-2026-12-05.md`). Fixture testbed, report-only; the sized
rung comes later under its own text. Any change to the live brain's growth trigger stays the owner's own yes.

## 0. What this design must survive (the evidence so far, fixture seeds 7 and 8900)

- Extra-units look + spike count: 4 units admitted of 18 drawn (the input-silence rule refused 14); 3 of the
  4 never fired on the target problem; the one that fired (seed 7, unit 31, on 2 of 4 teach texts) moved its
  outputs by 0.773 and the cost was unchanged to the presentation (96).
- Screen: on all 24 slowed sittings the frozen code is SEPARABLE, but that witness reads no protection and no
  current weights; the loop as built would never grow here.
- A fact this design leans on (author's code read; checked in section 4's reds before anything is built):
  under `combined`, a held text's frozen drive cannot change. Every line a held text activates is either a
  word line of a held problem or a filler line, and `combined` puts back both kinds after every deposit. So
  once a problem is held, only grown units can move its items' answers.

## 1. The two protections, each argued

### P-R: readout-side protection (both reviewers lean this way)

A new unit may fire on held texts; what is protected is the held answers' readout. Two forms:

- P-R1, freeze by answer: a new unit's output synapses onto the held problems' answer neurons are
  ineligible (the port's existing `out_eligible`, set False), under the port's paired own-lines rule.
  Fails where the cost is: on stream B's problems 1-12 the target's answers ARE the held answers
  (GREET/GOAL), so P-R1 freezes exactly the outputs the target needs; the unit can help only problems
  with new answers (13-15), where amendment 4's cost was smallest. Recorded, not proposed.
- P-R2, margin budget (author's proposal): every held item h has a fixed margin m_h (drive of its answer
  minus the largest other drive; fixed because its frozen drive cannot change, section 0). A new unit u with
  PSP phi_u(h) on h may hold output weights only inside the region where, summed over all admitted units,
  phi(h) . (out_k - out_y(h)) < m_h for every held h and every competing label k. Enforced as bounds on the
  output synapses (the port already clips outputs to Dale's sign; this adds an upper bound), recomputed at
  each deposit. Units silent on every held text get no bound at all. This answers reviewer B's crux
  directly: a held answer can flip only if some unit's outputs leave the region, and the bound keeps them in
  it by construction (red: a planted unit pushed past the bound is clipped and the held item stays right).

### P-S: input-side silence with combination or link sources

A new unit must not fire on any held text. On reused words a plain trace-trained unit tuned to the target's
words fires on held texts that share them (the look: 14 of 18 refused). It can stay silent only if it
responds to a COMBINATION or ORDER the held texts lack: (i) the frozen code is rank-coded, so a unit's
threshold over ranked PSPs is already order-sensitive, but the targeted source does not train for silence;
candidates trained with held texts as negatives would (`trace_train` with `negatives=` exists on PR 23 at
ecd5588e, not on this stack); (ii) a unit reading earlier grown units through PR 45's frozen links can
respond to a conjunction, but every linked admission is refused today (PR 45's gates: measured placement
source, silencing sites, um_per_step), so this source does not exist yet. If neither source is built, the
text says plainly: under P-S the rung cannot add usable units on reused words.

### Author's recommendation

P-R2. It is the only form that (1) can help the same-answer problems where the cost is, (2) rules out a
held-answer flip by a bound rather than by a later read, and (3) needs no source that does not exist yet.
P-S with negatives is the fallback if the reviewers judge the margin bound too permissive once held
margins are small (scale, section 3). P-R1 is recorded as losing on stream B's cost.

## 2. The four owed lines, answered

1. Activity check at admission (both): a unit counts as admitted only if it spikes on at least one of the
   target's teach texts. Under P-R2 silence on held texts is NOT required (the bound protects instead), so
   the refusal counts reported are: not active on the target; and (P-S only) fires on a held text or on
   filler-only text. The number of ACTIVE admitted units is reported; zero active = COULD NOT BE ADDED, not a
   growth result.
2. How a unit fires on the target without firing on held texts when words are shared: under P-R2 it need
   not; under P-S only through order/combination sources (section 1). Stated as written above.
3. Planted positive control (reviewer A), before any board seed, two stages on the fixture seeds:
   - PC-1, route check: a hand-built unit that spikes on exactly the target items the learner answers
     wrong, with output weights PLANTED (not learned) at the smallest value that corrects them under the
     margin bound. The cost on the target must fall. If it does not, the answer path through grown units is
     blind on this learner and the rung is REFUSED as blind.
   - PC-2, learning check: the same unit with outputs starting at 0 and learning. Reported: whether the cost
     falls and by how much; a PC-2 failure with PC-1 passing points at output learning, not the route.
   The look's unit 31 (fired, outputs moved 0.773, cost unchanged) is the case PC-1 exists to separate.
4. Scale (both): if input silence refuses most candidates at this size (14 of 18), it refuses more as the
   held set grows; under P-R2 the cost of growth with the held set is instead the shrinking region (more
   held items, more bounds, smaller allowed outputs). Both are reported per position: refused share under
   P-S, and the mean allowed output range under P-R2.

## 3. Risks named now

- Margins can be tiny: a held item answered right by a hair leaves almost no output budget for any unit
  that fires on it. Reported: the distribution of m_h per position; if the median allowed output range is
  below the planted PC-1 value, P-R2 is blind there and says so.
- The margin is read on the fork at admission; `combined` holds it fixed afterwards only if section 0's
  fact holds. A red checks it on every deposit (held items' frozen drives bit-identical).
- Units summed: the bound is on the sum over all admitted units, not per unit; a second unit can only use
  what the first left.
- Not growth unless the grower's own rule admits on the ledger path (amendment 5's ruling). Until then this
  design runs, if at all, as a fixture rung whose units are named "candidate units under P-R2".

## 4. Reds to write first, when built

- Section 0's fact: a held text's frozen drive is bit-identical across every later deposit under `combined`.
- P-R2 bound: a planted unit pushed past its bound is clipped; no held item flips.
- P-R2 off (no bound): the same planted unit flips a held item (the bound is not vacuous).
- PC-1 and PC-2 as above.
- Activity check: an inactive unit is refused and counted.

## 5. What this text does not decide

The trigger (when growth is asked for): the loop as built does not grow on SEPARABLE or UNRESOLVED, so a
trigger is needed whatever (a) finds; a "grow when slow" trigger is its own design row, proposable only if
the capacity control shows capacity lowers the cost (amendment 5 r1, Part 2(c)). Seeds, sizes and labels for
any sized run: its own amendment.

## Sample size (P1)

A design text; nothing is measured here. measured SD: none. effect: none claimed. target: none. looks:
none. spending: none. futility: PC-1 failing = REFUSED as blind. cap: fixture seeds only.
