# G10 capacity family, why-not-learned look N-B (fresh fixture look on the merged tree): CRITERIA (r0, 2026-12-06)

Status: r0, criteria only, for A+B (next rung N; N-A signed 07:21Z). REPORT ONLY. Not built; nothing run. The
fixture seeds are named on the board before any run; none is proposed here. UNCERTIFIED.

**Label: "why-not-learned look N-B, arm path, not positive control B, not engine binding; cell `a`, unprotected;
fixture seeds".**

## Why a fresh look

The 48 lift runs were cut short on dd835f59 by the old stack-ON refusal (UNRESOLVED at the admission that brought
the lift, then idle to A_MAX). On the merged tree the carried certificate reads them, so the loop takes another
path. N-B watches that path on fresh fixture seeds. It does not replay the spent runs.

## Preconditions and carried labels (A's conditions, 07:21Z)

- **band_margin is a precondition for any margin or deficit reading.** Until G3's `log["band_margin"]` (inputs
  and grown outputs bounded by w_max) exists, N-B reads no margin size. It makes no SUPPORTED/refuted margin claim
  and no "learning-rule deficit" claim.
- **Box qualifier carried:** any certificate SEPARABLE with box contact reads "SEPARABLE only with box-sized
  values: deficit not shown until band_margin".
- Certificate on the posed/arm learner as built: the label of gate 10 applies wherever it applies on the merged
  tree.

## Runs

- Tree: PR 44 head named in the build line (carrying PR 23's stack-ON carried certificate). Cell `a`, unprotected.
  TARGETED arm through `arm_run` as built, G3's registered values.
- Seeds: 2 fixture seeds, one per world (w0, w1), **named on the board** and written into this file before any
  run. Ids: every served id of cap4r and cap4 in the seed's world (32 per world, 64 runs). Same ids as the
  baseline, so the counts sit beside its numbers. No paired claim: new seeds, new draws.
- One run per (seed, id). No retry. A crash reads NOT READ.

## Recorded (report only)

**Per admission (after each admitted batch, read on a detached copy):**
- the diagnosis kind and `why`, and the label;
- `box_contact`, `w_max` and the margin class, with no margin size read (band_margin precondition);
- the latency lift with the baseline's instruments (g10_latency_look `measure` on the copy): per-unit lift in
  both forms (latency, firing set; k\*=1) and the run-level lift in both forms;
- units admitted so far, and the admission index at which a run-level latency lift first appears.

**Per lifting unit, from its admission to run end (read at each attempt's end, on a detached copy):**
- its grown output weights per label (the out-weight trajectory);
- its share of the margin per item. The reader's grown drive is `sum_u out[u][k] * phi[u]`. The unit's share on
  item x is `(out[u][y] - out[u][k*]) * phi[x][u]` divided by the item's total margin `drive[y] - drive[k*]`,
  where k\* is the strongest wrong label on that item. It is reported as a number, and as "n/a" when the total
  margin is <= 0 (item read wrong).
- max |grown out| on the learner at each attempt end, against w_max.

**Per run:** state, stop reason, units, solved, and whether growth continued after the first lift (the loop's
path on the merged tree).

## Reading (report only; fixed before data)

- Counts per world and pooled:
  - runs where a lift appears;
  - the admission index at which it first appears;
  - runs that solve after a lift;
  - runs where growth continues after the lift;
  - the stop reasons.
- For lift runs that do not solve: do the lifting units' out weights grow over the attempts, and what share of
  the margin do they carry at run end? Descriptive only; no threshold.
- No margin-size, deficit or "too small" claim (band_margin precondition).
- **Nothing pooled with the baseline.** The baseline sits beside N-B as context.

## Not read

- Why the rule does not use the lifting units (that would be a later look, after band_margin).
- Fragility.
- `combined`, the engine, the chat learner, PC-B, the judged rung.

## Sample size (P1)

A fixture look, not a measurement.
- Measured SD: none. Effect: none tested; report only.
- Target: 64 runs on 2 board-named fixture seeds. Looks: one. Spending: none. Futility: none. Cap: 64 runs.
