# ArcExpert retired from the reasoning roster (2026-12-15, P8 record)

**Decision.** `reasoning_cortex.ArcExpert` is deleted, and so is its entry in `build_default_cortex`.
`reasoning/arc_solver.py` and the arc cluster (`arc_mint`, `arc_scene`, `arc_residual`) stay.

**Why.** On main 43bceb2b the live chat reached the ARC solver. The route was:

1. `Brain` builds `LiveBrain` without passing `reasoning`.
2. `reasoning=True` is the default (`live_brain.py:104`).
3. `_reasoning_reply` hands the turn to `LakeChat._get_cortex`, which calls `build_default_cortex`.
4. `ArcExpert` scores 0.95 on an `arc:` task and calls `arc_solver.synthesize`.

As a result, a symbolic DSL program search answered ARC tasks and the brain spoke the result as its own reply. On a probe task it returned a wrong grid marked `known=True`. This conflicts with the owner's direction (Luan, 2026-12-15 21:58Z): "Do not train the brain for the benchmark but rather refine a solution using the engine to help it solve problems dynamically". It also conflicts with the ruling "ARC as target, keep engine gates".

**Review.** Reviewer lenses A (plan/policy) and B (code as built) both read the code and took part in one debate round.

- Round 1 split: A said retire the class; B said put it behind a `enable_arc=False` flag.
- Round 2 converged on retiring it. B found that the flag's only caller would be one tool, `tools/arc_baseline.py:111`. B also found that `make_brain` cannot reach the flag. A flag set by no live caller fits none of P3's three states, and it is not the "no third category" that P4c allows.

**P8.** This is not a deletion on a measured null. It is a removal on owner direction, and the measured wrong answer marked `known=True` counts as a harm under the null-scale amendment's item 4. No 10x re-test is owed, and no method is deleted: `arc_solver` remains.

**What changed.**

- `reasoning_cortex.py`: the class and its roster entry are removed. The self-check now asserts that no `arc-grid` expert is on the roster and that an `arc:` task routes to an honest gap.
- `tests/test_arc_expert_retired.py`:
  - Reds for the default roster and the full chat roster (every opt-in flag on).
  - A red for `LakeChat.converse` on an `arc:` task.
  - A firing control: a planted `arc-grid` adapter makes the check fail.
  - The three reds fail on 43bceb2b.
- `tools/arc_baseline.py`: arm 2 now calls `arc_solver.synthesize` directly, with the retired adapter's budget, and is labelled as not the brain. Arm 1 (live brain) is unchanged and now measures the brain without the symbolic solver.
- Docs:
  - `live_brain._reasoning_reply`'s docstring said the bridge was off by default. It is on by default, and the docstring now says so.
  - `docs/coverage/Gf.md`: the `arc_grid_program_synthesis` row is withdrawn.
  - Dated notes were added to `docs/DEPTH_CEILINGS.md` and `specs/006-fixed-point-gf/quickstart.md`.

**Gates.** No new file under src. `reasoning/` is outside `BRAIN_MODULES`. `dormancy_gate --assert`, `method_dormancy_gate --assert`, `p4c_ratchet --assert` and `red_reachability --assert` all pass in the cloud on this change.
