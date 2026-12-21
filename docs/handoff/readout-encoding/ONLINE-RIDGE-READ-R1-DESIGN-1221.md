# T131 readout-encoding row: the online ridge read on the posed path (`event.v3/vrls`, DESIGN r1, 2026-12-21)

Status: design for review by lenses C and D, before any build. r0 (`ONLINE-RIDGE-READ-DESIGN-R0-1221.md`, PR 147,
frozen at 503bac424) pre-registered one gate, and it was MET on the fresh fixtures 261019-261034
(`graded-read-1221/RESULT-VRLS-GATE-1221.md`, PR 147 at 5ee8be0fe). r0's "If MET" section lists what r1 owes; this
text answers each item. It is production code behind an off-by-default bind marker. After the lenses it goes to
reviewers C and D through the coordinator. A live default change is a separate, later decision (Luan's).

Base: PR 141 (`claude/t131-compose-followups-1221`, 4595bccc7), which lands after PR 134. Build branch
`claude/t131-vrls-r1-1221`.

## What MET licensed, and what r1 may not claim
- MET covers one cell (i.S1C0.f16, paired), G5's TUNED pool at PR 25 8e4005910 with beta 0, N = 256, 240 teaches
  in stream order. It does not cover the posed path's own reservoir, other problems, shorter streams or other
  orders.
- So r1 claims a correct build of the judged rule, nothing about how it reads posed problems. Any claim about the
  posed path needs its own pre-registered read on fresh seeds (section "Owed after r1").

## The reader (one class, `readout/online_ridge.py`)
- **Percept.** The pool's membrane `v` at the end of the event's last turn, before the caller's reset, cut to the
  reader's born lines. The posed pool is a `KernelLsmPool`, whose public `v` is the kernel's float32 membrane;
  it is read as float64. This is the point vdump read it (`reset_carriers`, after the last percept).
- **Statistics.** Welford running mean and population sd over TEACH percepts only, each percept counted before it
  is standardized: z = (v - m)/(s + 1e-9). A read (the pre-teach answer, a held read, a `read` op) standardizes with
  the current statistics and never moves them. Before the first teach, m = 0 and s = 0.
- **Rule.** Ridge toward one-hot label targets with regulariser 1 and no bias line, kept as its sufficient
  statistics: on each teach, XtX += z z' and Xty[label] += z. W = solve(XtX + I, Xty), solved lazily at the first
  answer after a teach and cached until the next teach. This is the estimator r0 judged: on a fixed z sequence,
  RLS from P0 = I and W0 = 0 IS this ridge. Lens D's closed form `W = T'Z(Z'Z + I)^-1` matched the gate's `rls()`
  on all 12,288 fresh held predictions (rls_v, rls_spk and rls_v_permuted, 64 dumps x 2 modes x 32); lens C's
  agreed to 6e-13 in W.
- **Why not RLS itself.** P2 below: the normal-equation form is the one that also holds ReferenceReadout's
  unpenalized bias exactly (RLS from a finite P0 cannot), so one core serves both. Cost per teach is the same
  O(N^2); a read after a teach adds one O(N^3) solve (about 17M multiply-adds at N = 256).
- **Answer.** Scores s_k = fsum_i W[k][i] z[i] (correctly rounded, so a score does not depend on summation order or
  BLAS threads). Ties: every label within 1e-9 x the largest |W[k][i] z[i]| sum of the max is snapped to the max,
  so the incumbent's argmax (lowest index on an exact tie) gives r0's first-max rule unchanged.
- **Teaching.** Supervised: every teach event learns its label, right or wrong. The reader reads no reward.
- **Scale.** O(N^2) state per reader (65,536 floats at N = 256; the posed width is `PD_H` = 256), bounded pools
  only, as r0 says. No cap is added: the posed width is fixed.

## P2: one online ridge in the tree (MERGE)
- Incumbent: `instruments/memory_diagnostic.py::ReferenceReadout` (G1B 2.2), reused by
  `instruments/ci_in_readout.py::RoundedReadout`. It accumulates XtX and Xty from x = [phi_{t-1}, 1], solves every
  20th pair with lambda 1 and an unpenalized bias, and fingerprints XtX, Xty and W by crc32.
- Merge: the accumulate / penalty / solve core moves to `readout/online_ridge.py::RidgeCore`, with two parameters:
  `bias` (append and leave unpenalized a constant line) and `every` (solve after every k-th pair, or lazily).
  `ReferenceReadout` keeps its name, its pairing (phi_{t-1} with c_t), its `predict`, its fingerprint and its reds,
  and inherits `_solve` and `_penalty` from the core. The posed reader holds a core with `bias=False` and a lazy
  solve. One implementation of the ridge stays reachable; the pairing and the percept stay with each consumer.
- Honesty guard (A/B on identical inputs):
  - ReferenceReadout before and after: XtX, Xty, W, classes, pairs, solves and every prediction byte-identical on a
    seeded stream (a frozen copy of today's class lives only in the red), plus its existing reds,
    `tests/test_memory_diagnostic.py`, `tests/test_ci_in_readout.py` (`RoundedReadout._solve is
    ReferenceReadout._solve` keeps holding) and the carried-state campaign reds that drive it.
  - The posed reader against r0's rule: a committed dev script feeds the reader the spent fresh dumps' `v` and
    must reproduce every `rls_v` value in `vrls-gate-261019/rows.jsonl` (128 fixture-modes), and lens D's
    per-prediction comparison must show 0 differences.
- Layering: a brain reader must not import an instrument, so the core lives in `readout/` and the instrument
  imports it.

## E.S1's P2 fate on the posed path (OPEN, benchmark named)
- E.S1 (`event.v1/raw`) and the order codes (`event.v2/ticks2`, `ticks4`) read fired masks; vrls reads `v`. They
  are label readers on the same posed actors, so P2 applies.
- No measurement compares them yet, so P2's rule is "build the benchmark first". It is: one posed dev read on the
  exposed fixture seeds (9901-9903), the same problems through each reader (the G5 D2 parts ii.xor and ii.twin,
  where ticks4 was released, plus i.S0C0 and ac1d), taught by label at the same schedule, scored on held items.
  - vrls at or above every event code on every problem: ADOPT vrls; the event codes retire after G5's D2 record
    no longer needs replay at its pin.
  - Neither dominates (likely: v at the episode end may drop word order that the tick masks keep): MERGE into one
    reader of [tick masks, z(v)] through the same core (r2 design).
- Until then none of them is live: every reader code is refused on the live home (READER_CODE_LIVE), so nothing
  runs additively on a live path. The incumbent R stays the live default.

## The posed-path integration
- `posed_problem.py`: `READER_CODE_VRLS = "event.v3/vrls"` in `READER_CODES` with one tick; `_reader_learner` builds
  the posed reader for it; `_turn_features` returns the lines of `pool.v` after the last turn for this code (one
  implementation, so the effect and the gate 10 key read see the same percept).
- Bind (refused otherwise, at validate, before the writer appends):
  - a plain actor: no `composite`, `composite_port`, `answer`, `teach_key`, `credit`;
  - no `reader_teach` and no `reader_band`: the gated rules and the band act on R-STDP deposits, which this reader
    does not have;
  - arm `RSTDP_D` (label teach) or `RSTDP_NOTUNE` (the no-teach control). The producer and bypass arms
    (`RSTDP_BRAIN`, `RSTDP_BRAIN_SHUF`, `RSTDP_BRAIN_PRODNEUTER`, `RSTDP_BYPASS`) teach by a scalar reward, which has
    no ridge target. A shuffled-label control is a driver schedule (as G5's `shuffle_labels`);
  - return rows at delay 0, as for every reader code.
- Refused on this reader (each a red): a scalar reward to `interact`; any `_deposit` (no R-STDP deposit exists);
  `replay` (re-teaching would count a teach twice); the `consolidate` op; `widen_lines`; `reader_d1`; the capacity
  certificate (any `CODE_RULE`, as today); a teach whose neuron mask is not all True; a non-finite or wrong-width
  percept (`READER_CODE_PERCEPT`, before the writer appends); the live home (READER_CODE_LIVE, as today for every
  reader code).
- The return packet's emission keeps the answer neuron's post time and skips the pre-spike loop for this reader
  (it has no spike code). On a plain actor the return rows are inert (the 2026-12-15 ruling).
- State: the incumbent's r2.v1 tree (its label neurons are kept, untouched, for the emission) plus a `vrls` block
  {n, mean, m2, xtx, xty} of exact floats, restored with shape, count and finiteness checks; a malformed block is
  refused whole. `state_mark` reads it through `_snapshot`.

## P3, GRADIENT_CLAIM, forgetting
- The new module is registered in `__init__.py` `REGIONS` and in `run_selfchecks.py`, with a brain-free self-check
  (AGENTS.md "Adding a module").
- P3: the module is reachable from `posed_problem` (as `event_code` is). Its learning method is the posed teach;
  on the live home it is refused, so it is a dormant landing like E.S1's. Disposition: exempt with a reason and
  the date 2026-12-31 in `EXEMPT_METHOD` if the method gate lists it; wired and charged only when a live default
  is ruled and its charge is measured.
- GRADIENT_CLAIM: a recursive direct solve (normal equations), not a gradient rule; declared in the module if the
  gate's inference marks it.
- Forgetting: one reader per posed actor and problem, so a second problem cannot overwrite S1C0's reader. r0's
  shared-reader bar (S1C0 stays >= 0.95 and within 1/32 after a second problem; red: a forgetting factor of 0.95
  fails it) applies only if a shared reader is ever built. r1 builds none.

## Reds (tests/test_posed_vrls_reader.py, plus the ReferenceReadout A/B)
- Exactness: the reader's W equals the closed form on a seeded sequence, and its answers equal r0's `rls()` copied
  into the red.
- Statistics: counted first, population sd; a read never moves them; the first teach gives z = 0.
- Ties: two labels within the tolerance answer the lower index.
- Every refusal above fires, and the bind without the marker is byte-identical to today.
- Checkpoint: snapshot, restore and answer give identical scores; a malformed or non-finite block is refused.
- Posed smoke on a throwaway home: a plain RSTDP_D actor with the marker teaches and reads; a rebuild from its events
  gives the same `state_mark`.

## Owed after r1 (not built here)
- The P2 benchmark against the event codes (above) and, from it, E.S1's fate.
- A pre-registered posed read of vrls on fresh seeds before any claim about the posed path.
- G5's leak-heterogeneity pool row pairs on G5's own seeds and pre-registration; G5's D1 driver may use this class.
- The live default (Luan's).

## Ambition (raising-ambition, self-applied)
- Axis: reach. Rung picked: the judged rule as a posed reader, exact against r0 and dormant on the live home.
- Next rung up: one reader of spikes and `v` that also keeps word order (the MERGE branch above). Ruled out for r1
  because P2 says better needs a measurement that exists, and none compares them yet.
- Outside judge: r0's committed rows (the A/B), ReferenceReadout's own reds, and reviewers C and D.
