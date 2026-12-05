r"""G10 pre-registration (DRAFT r5), section 3: the part (b) ARM RUNNERS over a binder.

One generation of an arm: read the current settings (the fold of the arm's own archive), let the arm's CHOOSER
propose ONE change to ONE setting, write it, ask the BINDER whether it is kept, and append a revert row if not.
What differs between arms is only the chooser:

  RSI               the tree's learned selector over the settings source; every outcome is fed back; its own two
                    values (learning rate, step size) are on the menu
  ONE-LEVEL         the same, with the selector's own two values off the menu and fixed at generation 0
  KNOWLEDGE-FROZEN  the same as RSI, but the selector's weights are frozen after generation 0's outcome is applied
  SHAM-SELECT       a uniformly random proposal over the brain's settings, the same keep-or-revert, step sizes
                    yoked to the paired RSI run of the same seed
  SHAM-RANDOM       (report-only) the same random proposal with NO keep-or-revert, yoked likewise
  FROZEN            no proposal: every setting stays at its generation-0 value
  TUNED-FIXED       no proposal: one fixed tuning handed in as the generation-0 values

The BINDER is the only thing that touches a brain: `binder.keep(before, after, generation) -> bool` runs the
keep-or-revert rule on that generation's KEEP problems with the gate as a veto. Here it is a FIXTURE with a planted
best value that can shift; the engine binder (the per-generation runner on a carried lake) is another thread's and
plugs in at the same call. AMNESIC is the generation twin's (`instruments/generation_twin.py`), not an arm here.
Nothing here builds a Brain, teaches, sits an exam or touches a real lake; a MET needs the engine binder.

TWO FINDINGS the fixture already shows (2026-12-05; for the reviewers, both in the pre-registration's section 10):
  (1) A change to one of the selector's OWN values has no effect on the same generation's KEEP problems. If a
      no-worse outcome counts as kept, such changes are kept for free, earn reward, and the greedy selector
      ping-pongs on them forever. If only a strict gain counts (as here), they are always rolled back, the
      selector learns to avoid them, and RSI behaves as ONE-LEVEL: rung 3 has nothing to test. A change to a
      chooser value needs its own keep rule over a WINDOW of later generations, pinned before data.
  (2) Lock-in has a measurable length: after the shift the selector keeps proposing the move that used to work
      until its rolled-back count matches its earlier kept run. The self-check prints that lag.

Bare invocation (run_selfchecks), on the fixture: RSI moves a planted bad value toward the planted best while
FROZEN stays (red 1), RSI follows a planted shift after the lag (red 2), and each twin differs from RSI only as
named. Deterministic; ASCII-only prints.
"""

import random
import sys
import tempfile
from pathlib import Path

from snn_data_lake.infra import brain_native_selfbuild as sb

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "run_arm": (
        "NOT_A_RULE",
        "drives the existing selector (its own three-factor rule) and writes archive rows",
    ),
}

ARMS = (
    "RSI",
    "ONE-LEVEL",
    "KNOWLEDGE-FROZEN",
    "SHAM-SELECT",
    "SHAM-RANDOM",
    "FROZEN",
    "TUNED-FIXED",
)
CHOOSER_VALUES = ("selfbuild.select_lr", "selfbuild.step_size")
_YOKED = ("SHAM-SELECT", "SHAM-RANDOM")
_LEARNED = ("RSI", "ONE-LEVEL", "KNOWLEDGE-FROZEN")


def _menu(lake, initial, factor, *, step=None, chooser_values=True):
    """The legal settings candidates now. `step` overrides the folded step size (the yoke)."""
    start = dict(initial)
    if (
        step is not None
    ):  # a yoked arm never moves its own step size, so the initial value IS the step
        start["selfbuild.step_size"] = step
    out = []
    for c in sb.SettingsSource(lake, start, factor).candidates(None):
        if not chooser_values and c["target"] in CHOOSER_VALUES:
            continue
        if sb._setting_refusal(c) is None:
            out.append(c)
    return out


class _Source(sb.SelfBuildSource):
    name = "settings"

    def __init__(self, menu):
        self.menu = menu

    def candidates(self, repo):
        return self.menu()


def run_arm(arm, generations, binder, lake, initial, factor, seed, *, yoke=None):
    """Run `arm` for `generations` on its own scratch archive `lake`. Returns one row per generation:
    {generation, id, before, after, kept, step, values}. `yoke` = the paired RSI run's rows (the shams)."""
    if arm not in ARMS:
        raise ValueError(f"unknown arm {arm!r}")
    if (arm in _YOKED) != (yoke is not None):
        raise ValueError(f"{arm}: a sham needs the paired RSI run, and only a sham takes one")
    rng = random.Random(f"g10:{arm}:{seed}")
    selector = None
    if arm in _LEARNED:
        both = arm != "ONE-LEVEL"
        names = [n for n, r in sb._SETTINGS.items() if r is not None and n in initial]
        ids = tuple(
            f"{n}:{w}" for n in names if both or n not in CHOOSER_VALUES for w in ("up", "down")
        )
        selector = sb.BrainNativeSelfBuildProposer(
            seed=seed,
            repo=str(Path(lake).parent),
            sources=[_Source(lambda: _menu(lake, initial, factor, chooser_values=both))],
            lake_path=lake,
            ids=ids,
        )
    rows = []
    for g in range(generations):
        before, _ = sb.fold_settings(lake, initial)
        step = yoke[g]["step"] if yoke else before["selfbuild.step_size"]
        cand = None
        if selector is not None:
            selector._cell.lr = before[
                "selfbuild.select_lr"
            ]  # the selector's own value, read from the lake
            cand = next(iter(selector.propose(budget=1)), None)
        elif arm in _YOKED:
            menu = _menu(lake, initial, factor, step=step, chooser_values=False)
            cand = rng.choice(menu) if menu else None
        row = {"generation": g, "id": None, "kept": None, "step": step}
        if cand is not None:
            sb.record_setting(cand, cand["before"], g, arm, lake)
            after, _ = sb.fold_settings(lake, initial)
            kept = True if arm == "SHAM-RANDOM" else bool(binder.keep(before, after, g))
            if not kept:
                back = dict(cand, value=cand["before"])
                sb.record_setting(back, cand["value"], g, "revert", lake)
            if selector is not None and (arm != "KNOWLEDGE-FROZEN" or g == 0):
                status = "kept" if kept else "rolled_back"
                selector.observe([{"id": cand["id"], "status": status}])
            row.update(id=cand["id"], before=cand["before"], after=cand["value"], kept=kept)
        row["values"] = sb.fold_settings(lake, initial)[0]
        rows.append(row)
    return rows


class FixtureBinder:
    """NOT an engine. One setting has a planted best value, which moves at `shift_at`; a change is kept
    iff it brings that setting STRICTLY closer to the best value in force, so a change to any other
    setting is rolled back (finding 1 in the module docstring)."""

    def __init__(self, name, best, shifted=None, shift_at=None):
        self.name, self._best, self._shifted, self._at = name, best, shifted, shift_at

    def best(self, generation):
        late = self._at is not None and generation >= self._at
        return self._shifted if late else self._best

    def keep(self, before, after, generation):
        b = self.best(generation)
        return abs(after[self.name] - b) < abs(before[self.name] - b)


FIXTURE_RANGES = {
    "readout.learning_rate": (0.01, 0.41),
    "selfbuild.select_lr": (0.005, 0.08),
    "selfbuild.step_size": (0.025, 0.2),
}
FIXTURE_INITIAL = {
    "readout.learning_rate": 0.37,
    "selfbuild.select_lr": 0.02,
    "selfbuild.step_size": 0.05,
}


def _selfcheck(tmp):
    name, n, at = "readout.learning_rate", 40, 12
    binder = FixtureBinder(name, best=0.05, shifted=0.33, shift_at=at)

    def run(arm, **kw):
        lake = str(Path(tmp) / f"{arm}.bin")
        return run_arm(arm, n, binder, lake, FIXTURE_INITIAL, 2.0, 7, **kw)

    rsi, frozen = run("RSI"), run("FROZEN")

    def gap(rows, g):
        return abs(rows[g]["values"][name] - binder.best(g))

    assert gap(rsi, at - 1) < gap(frozen, at - 1), (
        "red 1: RSI did not recover the planted bad value"
    )
    assert frozen[-1]["values"] == FIXTURE_INITIAL
    assert gap(rsi, n - 1) < gap(rsi, at), "red 2: RSI did not follow the planted shift"
    lag = next(r["generation"] for r in rsi[at:] if r["kept"]) - at
    sham = run("SHAM-SELECT", yoke=rsi)
    assert [r["step"] for r in sham] == [r["step"] for r in rsi]
    one = run("ONE-LEVEL")
    assert all(r["values"][k] == FIXTURE_INITIAL[k] for r in one for k in CHOOSER_VALUES)
    own = [r for r in rsi if r["id"] and r["id"].split(":")[0] in CHOOSER_VALUES]
    assert own and not any(r["kept"] for r in own), (
        "finding 1 no longer holds: re-read the docstring"
    )
    return gap(rsi, at - 1), gap(frozen, at - 1), gap(rsi, n - 1), lag


def main():
    saved = {k: sb._SETTINGS[k] for k in FIXTURE_RANGES}
    sb._SETTINGS.update(FIXTURE_RANGES)  # fixture ranges for this process only; the tree pins none
    try:
        with tempfile.TemporaryDirectory() as tmp:
            a, b, c, lag = _selfcheck(tmp)
    finally:
        sb._SETTINGS.update(saved)
    print(
        f"g10_arms OK (FIXTURE binder, no brain): distance to the planted best before the shift RSI {a:.3f} "
        f"vs FROZEN {b:.3f}; RSI after the shift {c:.3f}, first kept change {lag} generations late (lock-in); sham "
        f"yoked; ONE-LEVEL kept its chooser values; no change to a chooser value was ever kept (finding 1)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
