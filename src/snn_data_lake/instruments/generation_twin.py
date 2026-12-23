r"""G10 rung 1 (DRAFT amendment r3, 2026-12-05): the generation stream and its fresh-start (AMNESIC) twin.

One stream of sittings, grouped into generations, run twice over G3's own arm adapter (`growth_campaign.ArmLearner`;
no second adapter, P2):

  CARRIED   one learner and one ledger for the whole stream
  AMNESIC   a fresh learner and a fresh ledger at the start of EVERY generation

Each sitting binds the mode's current learner to one (problem, seed) and hands the arm and the ledger to an injected
`runner` (a G3 arm such as `growth_campaign.run_arm`, or a fixture). The row records the outcome and the cost the
adapter itself measured: epochs actually taught, attempts, and the grown segment's size.

WHAT CARRIES, STATED PLAINLY. The learner's own weights and state, and the ledger (so the budget's running
baseline). The grown SEGMENT does NOT carry: `ArmLearner` installs an empty segment when it binds, and unit ids
restart per source, so carrying grown units needs the unique-across-passes keys G9's re-cut owes. Each row reports
`segment_dropped` (the units a carried learner held when the next sitting bound it) so that loss is counted, never
silent. Until the segment carries, this instrument measures compounding through weights and ledger only, and a rung 1
claim may not be read from it.

Scaffolding under P0's guard: no campaign calls it yet and it claims no capability. Cost is in EPOCHS, not ticks;
the tick mapping (design rule 1) is owed by the G10 pre-registration.

Bare invocation (run_selfchecks): on a planted repeat of one learnable problem the CARRIED stream's second
generation costs fewer epochs than its first while the AMNESIC twin's does not (the positive control), the two
modes agree on generation 0, a repeat run is identical, and an unknown mode is refused.
Deterministic; ASCII-only prints; builds no Brain, touches no lake outside a temporary directory.
"""

import sys
import tempfile
from pathlib import Path

from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "run_stream": (
        "NOT_A_RULE",
        "orchestrates sittings over G3's arm adapter and records its cost; teaching runs inside the injected runner",
    ),
}

MODES = ("CARRIED", "AMNESIC")


def run_stream(generations, mode, make_learner, make_ledger, runner, *, between=None, bind=None):
    """Run `generations` (a sequence of sequences of (problem_id, seed)) in `mode`. `make_learner()` and
    `make_ledger(generation)` build fresh ones; `runner(arm, ledger)` returns the sitting's outcome dict.
    Optional hooks (both default to the behaviour above): `between(g, learner, ledger)` runs after
    generation `g`'s last sitting and before the next generation starts, and returns the (learner, ledger)
    the CARRIED stream continues with (a restart from a persisted home); `bind(learner, problem, seed)`
    builds the sitting's arm in place of `gc.ArmLearner`. Returns one row per sitting, in order."""
    if mode not in MODES:
        raise ValueError(f"unknown mode {mode!r}; one of {MODES}")
    bind = gc.ArmLearner if bind is None else bind
    rows, learner, ledger = [], None, None
    for g, sittings in enumerate(generations):
        if learner is None or mode == "AMNESIC":
            learner, ledger = make_learner(), make_ledger(g)
        for problem_id, seed in sittings:
            held = len((getattr(learner, "_g9_context", None) or {}).get("units", ()))
            arm = bind(learner, tp.PROBLEMS[problem_id], seed)
            outcome = dict(runner(arm, ledger))
            rows.append(
                {
                    "generation": g,
                    "problem": problem_id,
                    "seed": seed,
                    "mode": mode,
                    "outcome": outcome,
                    "epochs": arm.epochs_taught,
                    "attempts": len(arm.attempts),
                    "size": len(arm.segment),
                    "segment_dropped": held,
                }
            )
        if between is not None and g + 1 < len(generations):
            learner, ledger = between(g, learner, ledger)
    return rows


def generation_cost(rows, key="epochs"):
    """Total `key` per generation, in generation order."""
    out = {}
    for r in rows:
        out[r["generation"]] = out.get(r["generation"], 0) + r[key]
    return [out[g] for g in sorted(out)]


def _fixture(root, tag):
    def make_learner():
        unit = tp.canonical_incumbent(9900)
        unit.stack = (
            None  # fixture: a learner that CAN learn the separable twin (as G3's own arm tests)
        )
        return unit

    def make_ledger(g):
        return Ledger(Path(root) / f"{tag}-{g}.bin", BudgetValues(first=tp.FIRST_BUDGET, beta=None))

    def runner(arm, _ledger):
        return {"solved": arm.attempt(gc.EPOCHS)}

    return make_learner, make_ledger, runner


def main():
    stream = [
        [("ii.twin", 9900)],
        [("ii.twin", 9900)],
    ]  # the planted repeat: generation 1 re-sits generation 0
    with tempfile.TemporaryDirectory() as tmp:
        carried = run_stream(stream, "CARRIED", *_fixture(tmp, "c"))
        amnesic = run_stream(stream, "AMNESIC", *_fixture(tmp, "a"))
        again = run_stream(stream, "CARRIED", *_fixture(tmp, "c2"))
        try:
            run_stream(stream, "FROZEN", *_fixture(tmp, "x"))
            raise AssertionError("red: an unknown mode ran")
        except ValueError:
            pass
    c, a = generation_cost(carried), generation_cost(amnesic)
    assert all(r["outcome"]["solved"] for r in carried + amnesic), "fixture must be learnable"
    assert c[0] == a[0], (c, a)  # generation 0 is the same run in both modes
    assert c[1] < c[0], f"positive control: carried must get cheaper on the repeat, got {c}"
    assert a[1] == a[0], f"the amnesic twin must not get cheaper, got {a}"
    assert carried == again, "a repeat run must be identical"
    print(f"generation_twin OK: carried epochs {c}, amnesic epochs {a}; unknown mode refused")
    return 0


if __name__ == "__main__":
    sys.exit(main())
