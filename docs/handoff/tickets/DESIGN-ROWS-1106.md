# DESIGN ROWS 2026-11-06 (D-352): ten design-study ideas built in parallel

Owner verbatim: "All 10 applicable ideas should be applied and build at the same time to save time"

Source: `lanes\tickets\DESIGN-STUDY-1106\DESIGN-STUDY-REPORT.md`, with the D-351 follow-ups.
Board thread: `ARC7`. These rows join ARC7.
Integration base: int3 `2f5a9c22`. Verification runs in parts (D-348).

## How "at the same time" works without breaking the rules
- **Every row builds in parallel, each in its own git worktree off int3 2f5a9c22.**
  - Each builder runs its rows through **Opus subagents**, one row per subagent per worktree.
  - The builder session itself reviews and commits.
  - This adds parallelism without exceeding the 8-session cap.
- **Writing is parallel; merging is serial.**
  - Rows that touch the same file (the kernel group below) build at the same time in separate worktrees.
  - The integrator stacks them onto int3 one at a time. Each rebase re-runs the per-commit gate.
- **Every row still owes, before data or merge:**
  - a PREREG with a reachable red and a non-method control (P8);
  - a P2 retirement of what it replaces, after its unique capabilities are ported;
  - a P3 runtime-use check (the D-351 method: throwaway home, profiler, known positive);
  - g5-reviewer GO;
  - g5-reviewer-2 enforcer AGREE.
- **Runs** are LIGHTRUNs, or go under the integrator's lock, in parallel only within D-316. Throwaway homes only; never the live lake; dev data only for SHD (the TEST split is spent).
- **A row whose red does not fire is deleted, not weakened.** A null names its scale (P8 amendment).

## Rows by file group and owner

| Row | Idea | Main files (expected) | Owner lane |
|---|---|---|---|
| D1 | #1 Pre-allocated unit slots with an active bit: grow by flipping the bit, prune keeps the record | `reservoir/kernel_state.py`, `kernel_tick.py`, the grower's write path | g5-builder-1 (kernel group) |
| D4 | #4 Pluggable (integrate, fire) dynamics over SoA fields plus a neuron factory in `make_brain`. Note (D-351): `neuron_zoo` is instrument-side only | `kernel_tick.py::_propagate`, `kernel_state.py` | g5-builder-1 |
| D5 | #5 Multi-timescale decaying Hebbian synaptic trace on a reservoir synapse class | `kernel_tick.py` delivery path, `plasticity/` | g5-builder-1 |
| D6 | #6 Int8 per-group weights with int32 accumulation, plus a requantization rule for plastic synapses | `kernel_tick.py::compile_bundles` | g5-builder-1 |
| D11 | Instrument: one recording flag on KernelState read by all instruments | `kernel_state.py`, `instruments/` | g5-builder-1 |
| D2 | #2 Reservoir recurrent mask selected by task-free criticality (on the real reservoir) plus small-world objectives under a synapse budget | `reservoir/recurrent_pool.py` (mask draw), a selection routine | g5-builder-3 (reservoir-pool group) |
| D3 | #3 Partition-level adaptive threshold `mean|drive|/k`, replacing the constant `THR = LSM_THRESH` | `reservoir/recurrent_pool.py`, `thr` array | g5-builder-3 |
| D12 | Instrument: SHD spike-deletion and timing-jitter robustness axes. Positive control: deletion at p=1 gives chance | SHD harness (`lanes\tickets\SHOWCASE-EXP\shared`), `sensorimotor/eprop_shd.py` eval | g5-builder-3 |
| D13 | Instrument: pre-registered accuracy-vs-spike-rate knee for every threshold or coding change | eval harness | g5-builder-3 |
| D7 | #7 DPAP leaky survival score as the sleep prune score, inside `prune_unearned` (not a second pruner) | `growth/candidate_lifecycle.py` | g5-builder-2 (growth group) |
| D9 | #9 Copy-and-rescale init for grown columns. Permitted per D-351 conditions (a)-(d); the frozen-w_in divergence test is written before data | the grower, `growth/grown_code.py` provenance | g5-builder-2 |
| D8 | #8 k voting readout cells per class (one-cell knockout test) | `readout/` | g5-builder-2 (readout group, until a 9th session exists) |
| D10 | #10 Apical-compartment entry for the readout's return signal (the P4d port-charge check) | readout return path into named brain neurons | g5-builder-2 |

**Existing ARC7 rows continue:** E2-PORT, P5ROUTE v1b, SAME64, E3, D-211b re-derive, the shard plan.
- **builder-1 conflict:** P5ROUTE also touches `kernel_tick._route`. Builder-1 owns every kernel_tick change and stacks them in one order, which keeps the conflicts in one head.
- **builder-3:** the E2-PORT runs keep priority.

## Reviewers
- g5-reviewer gives the GOs and code reviews; g5-reviewer-2 does the enforcer passes.
- Both may use Opus subagents to re-derive in parallel, but **each verdict is the reviewer's own**, cited and posted by them.
- Review order follows the merge order the integrator posts.

## Integrator
- Posts a merge order for the 13 new rows plus the existing ones.
- Stacks each AGREE'd row onto int3 with the per-commit gate green.
- Never moves int3 while a head-pinned run is live (D-346).
- Extends the D-348/D-349 shard plan to cover the new tests.
- Push stays owner-gated.
