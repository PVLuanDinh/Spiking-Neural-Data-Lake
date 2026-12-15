r"""G10 pre-registration (DRAFT r7), section 3: the part (b) ARM RUNNERS over a binder.

One generation of an arm: read the current settings (the fold of the arm's own archive), let the arm's CHOOSER
propose ONE change to ONE setting, write it, and judge it. A change to a BRAIN setting is judged the same
generation by the binder's keep-or-revert rule. A change to one of the chooser's OWN values (its learning rate,
the step size) cannot be judged that way: it does nothing to that generation's KEEP problems (found on this
fixture 2026-12-05; decided by both reviewers the same day). It is a TRIAL: one at a time, pending for `window`
generations with no reward, then kept iff the mean KEEP cost over the `window` generations after it beats the
mean over the `window` before it by more than `margin`; otherwise a revert row. No trial window may contain a
generation in `no_trial` (the planted shift).

  LOOP              the tree's learned selector over the BRAIN settings; its own two values fixed at generation 0.
                    Rung 2 is read on this arm.
  TWO-LEVEL         LOOP, plus trials of its own two values chosen by the same selector. Rung 3 only.
  CHOOSER-SHAM      LOOP, plus trials of its own two values chosen at RANDOM, judged by the same window rule.
  KNOWLEDGE-FROZEN  LOOP, with the selector's weights frozen after generation 0's outcome is applied
  SHAM-SELECT       a uniformly random proposal over the brain's settings, the same keep-or-revert
  SHAM-RANDOM       (report-only) the same random proposal with NO keep-or-revert
  FROZEN            no proposal: every setting stays at its generation-0 value
  TUNED-FIXED       no proposal: one fixed tuning handed in as the generation-0 values

Step sizes: LOOP never moves its step size, so the shams need no yoke to it; a sham paired with TWO-LEVEL takes
that run's rows as `yoke` and uses its step size generation by generation.

The BINDER is the only thing that touches a brain: `keep(before, after, generation) -> bool` runs the
keep-or-revert rule on that generation's KEEP problems (the gate is a veto), and `cost(values, generation)` is
that generation's mean presentations on them. Here it is a FIXTURE with a planted best value that can shift; the
engine binder plugs in at the same two calls. AMNESIC is the generation twin's, not an arm here. Nothing here
builds a Brain, teaches, sits an exam or touches a real lake.

`lock_in(rows, shift_at)` reads a run: how many generations after the shift the first kept change came, and how
often the selector's proposal flipped before it (the fixture check both reviewers asked for at the pinned
learning rate). `paying_share(rows, binder, initial, width)` reads only the generations in which a gain
remains: the share in which the proposal was the move that pays, and the flips, on a fixture whose keep
verdict can be flipped at a planted rate (`FixtureBinder(noise=...)`).

Bare invocation (run_selfchecks), on the fixture: LOOP moves a planted bad value toward the planted best while
FROZEN stays (red 1) and follows a planted shift after a lag (red 2); TWO-LEVEL's trials are one at a time, never
across the shift, unrewarded while pending, each closed by a verdict. Deterministic; ASCII-only prints.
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
    "LOOP",
    "TWO-LEVEL",
    "CHOOSER-SHAM",
    "KNOWLEDGE-FROZEN",
    "SHAM-SELECT",
    "SHAM-RANDOM",
    "FROZEN",
    "TUNED-FIXED",
)
CHOOSER_VALUES = ("selfbuild.select_lr", "selfbuild.step_size")
_RANDOM = ("SHAM-SELECT", "SHAM-RANDOM")
_LEARNED = ("LOOP", "TWO-LEVEL", "CHOOSER-SHAM", "KNOWLEDGE-FROZEN")
_TRIALS = ("TWO-LEVEL", "CHOOSER-SHAM")


def _menu(lake, initial, factor, *, step=None, own):
    """The legal candidates now: the chooser's own values if `own`, else the brain's settings. `step`
    overrides the step size for this listing (the yoke)."""
    start, rows = sb.fold_settings(lake, initial)
    source = sb.SettingsSource(lake, initial, factor)
    if step is not None and step != start["selfbuild.step_size"]:
        source = _Stepped(lake, initial, factor, step)
    return [
        c
        for c in source.candidates(None)
        if (c["target"] in CHOOSER_VALUES) == own and sb._setting_refusal(c) is None
    ]


class _Stepped(sb.SettingsSource):
    """The settings source with the step size forced to the yoke's for one listing."""

    def __init__(self, lake, initial, factor, step):
        super().__init__(lake, initial, factor)
        self._step = step

    def candidates(self, repo):
        values, _ = sb.fold_settings(self._lake_path, self._initial)
        d = self._step / values["selfbuild.step_size"]
        out = super().candidates(repo)
        for c in out:
            if c["target"] not in CHOOSER_VALUES:
                c["value"] = c["before"] + (c["value"] - c["before"]) * d
        return out


class _Source(sb.SelfBuildSource):
    name = "settings"

    def __init__(self, menu):
        self.menu = menu

    def candidates(self, repo):
        return self.menu()


def _mean(xs):
    return sum(xs) / len(xs)


def run_arm(
    arm,
    generations,
    binder,
    lake,
    initial,
    factor,
    seed,
    *,
    yoke=None,
    window=None,
    margin=None,
    no_trial=(),
    shadow_keep=False,
):
    """Run `arm` for `generations` on its own scratch archive `lake`. One row per generation:
    {generation, id, before, after, kept, step, cost, trial, values}; `kept` is None while a trial is
    pending, and `trial` carries a closing trial's verdict. `yoke` = a paired TWO-LEVEL run's rows.
    A binder with `begin(values, generation)` is told the values entering each generation BEFORE that
    generation's decision is written (the engine binder sits the EXAM there). `shadow_keep` (pilot only):
    SHAM-RANDOM also asks the keep rule, records the answer as `verdict`, and never applies it. The LAST
    generation makes no decision (its forks would need a further generation's TRAIN problems)."""
    if arm not in ARMS:
        raise ValueError(f"unknown arm {arm!r}")
    if yoke is not None and arm not in _RANDOM:
        raise ValueError(f"{arm}: only a sham takes a yoke")
    if (arm in _TRIALS) != (window is not None and margin is not None):
        raise ValueError(
            f"{arm}: a trial arm needs window and margin, and only a trial arm takes them"
        )
    rng = random.Random(f"g10:{arm}:{seed}")
    own_menu = [False]  # which menu the selector sees: the brain's settings, or its own values
    selector = None
    if arm in _LEARNED:
        names = [n for n, r in sb._SETTINGS.items() if r is not None and n in initial]
        ids = tuple(
            f"{n}:{w}"
            for n in names
            if arm == "TWO-LEVEL" or n not in CHOOSER_VALUES
            for w in ("up", "down")
        )
        selector = sb.BrainNativeSelfBuildProposer(
            seed=seed,
            repo=str(Path(lake).parent),
            sources=[_Source(lambda: _menu(lake, initial, factor, own=own_menu[0]))],
            lake_path=lake,
            ids=ids,
        )
    rows, trial = [], None
    for g in range(generations):
        before, _ = sb.fold_settings(lake, initial)
        if hasattr(binder, "begin"):
            binder.begin(before, g)
        step = yoke[g]["step"] if yoke else before["selfbuild.step_size"]
        if selector is not None:
            selector._cell.lr = before[
                "selfbuild.select_lr"
            ]  # the selector's own value, from the lake
        row = {"generation": g, "id": None, "kept": None, "step": step, "trial": None}
        cand, opening = None, False
        if arm in _TRIALS and trial is None and g >= window:
            span = range(g - window, g + window + 1)
            if not any(x in no_trial for x in span) and g + window < generations:
                own = _menu(lake, initial, factor, own=True)
                if arm == "TWO-LEVEL":
                    own_menu[0] = True
                    cand = next(iter(selector.propose(budget=1)), None)
                    own_menu[0] = False
                elif own:
                    cand = rng.choice(own)
                opening = cand is not None
        last = g == generations - 1  # no later generation could use a decision made here
        if cand is None and selector is not None and not last:
            cand = next(iter(selector.propose(budget=1)), None)
        elif cand is None and arm in _RANDOM and not last:
            menu = _menu(lake, initial, factor, step=step, own=False)
            cand = rng.choice(menu) if menu else None
        if cand is not None:
            sb.record_setting(cand, cand["before"], g, arm, lake)
            row.update(id=cand["id"], before=cand["before"], after=cand["value"])
            if opening:
                trial = {
                    "cand": cand,
                    "opened": g,
                }  # pending: no reward, neither kept nor rolled back
            else:
                after, _ = sb.fold_settings(lake, initial)
                if arm != "SHAM-RANDOM":
                    kept = bool(binder.keep(before, after, g))
                else:
                    kept = True
                    if shadow_keep:
                        row["verdict"] = bool(binder.keep(before, after, g))
                if not kept:
                    sb.record_setting(
                        dict(cand, value=cand["before"]), cand["value"], g, "revert", lake
                    )
                if selector is not None and (arm != "KNOWLEDGE-FROZEN" or g == 0):
                    selector.observe(
                        [{"id": cand["id"], "status": "kept" if kept else "rolled_back"}]
                    )
                row["kept"] = kept
        values, _ = sb.fold_settings(lake, initial)
        row["cost"] = binder.cost(values, g)
        if trial is not None and g == trial["opened"] + window:  # the window closes: judge by cost
            o, costs = trial["opened"], [r["cost"] for r in rows] + [row["cost"]]
            gain = _mean(costs[o - window : o]) - _mean(costs[o + 1 : o + 1 + window])
            kept, c = gain > margin, trial["cand"]
            if not kept:
                now, _ = sb.fold_settings(lake, initial)
                back = dict(c, value=c["before"])
                sb.record_setting(back, now[c["target"]], g, "revert", lake)
            if arm == "TWO-LEVEL":
                selector.observe([{"id": c["id"], "status": "kept" if kept else "rolled_back"}])
            row["trial"] = {"id": c["id"], "opened": o, "gain": gain, "kept": kept}
            trial = None
            values, _ = sb.fold_settings(lake, initial)
        row["values"] = values
        if (
            selector is not None
        ):  # the selector's weights after this generation (section 5's spread w)
            row["weights"] = [float(x) for x in selector.weights().values()]
        rows.append(row)
    return rows


def lock_in(rows, shift_at):
    """(lag, flips): generations from the shift to the first kept change after it (None if none), and how
    many times the proposed candidate changed between consecutive generations BEFORE the shift."""
    late = [r["generation"] for r in rows[shift_at:] if r["kept"]]
    ids = [r["id"] for r in rows[:shift_at] if r["id"]]
    flips = sum(a != b for a, b in zip(ids, ids[1:], strict=False))
    return (late[0] - shift_at if late else None), flips


def weight_spread(rows, decisions):
    """Section 5's chooser-exercised read (G10 pre-registration N31 E6'(9), N32 item 6): per decision g in
    `decisions`, max minus min of the selector's weights after g (0 = still uniform); and the largest over
    them. A decision with no row, or rows without weights (an arm with no selector), give None."""
    per = {r["generation"]: r.get("weights") for r in rows if r["generation"] in decisions}
    if set(per) != set(decisions) or any(w is None for w in per.values()):
        return None
    spread = {g: max(w) - min(w) for g, w in sorted(per.items())}
    return {"per_decision": spread, "max": max(spread.values())}


def paying_share(rows, binder, initial, width):
    """(n, share, flips) over the generations in which a gain REMAINS: those before the binder's setting
    first comes within one step (`step` times the range `width`) of the planted best. `share` = the part of
    them in which the proposal was the move that pays (toward the best); `flips` = how often the proposed
    candidate changed between consecutive ones. The reviewers' lock-in check reads both, never later rows."""
    name, value, ids, paid = binder.name, initial[binder.name], [], 0
    for r in rows:
        best = binder.best(r["generation"])
        if abs(value - best) <= r["step"] * width:
            break
        ids.append(r["id"])
        paid += r["id"] == f"{name}:{'down' if value > best else 'up'}"
        value = r["values"][name]
    flips = sum(a != b for a, b in zip(ids, ids[1:], strict=False))
    return len(ids), (paid / len(ids) if ids else None), flips


class FixtureBinder:
    """NOT an engine. One setting has a planted best value, which moves at `shift_at`; the KEEP cost is
    that setting's distance from the best value in force, and a change is kept iff it lowers the cost."""

    def __init__(self, name, best, shifted=None, shift_at=None, noise=0.0, seed=0):
        self.name, self._best, self._shifted, self._at = name, best, shifted, shift_at
        self._noise, self._seed = (
            noise,
            seed,
        )  # planted noise: the keep verdict is flipped at this rate

    def best(self, generation):
        late = self._at is not None and generation >= self._at
        return self._shifted if late else self._best

    def cost(self, values, generation):
        return abs(values[self.name] - self.best(generation))

    def keep(self, before, after, generation):
        truth = self.cost(after, generation) < self.cost(before, generation)
        flip = random.Random(f"g10:noise:{self._seed}:{generation}").random() < self._noise
        return truth != flip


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
    name, n, at, w = "readout.learning_rate", 60, 20, 4
    binder = FixtureBinder(name, best=0.05, shifted=0.33, shift_at=at)

    def run(arm, **kw):
        lake = str(Path(tmp) / f"{arm}.bin")
        return run_arm(arm, n, binder, lake, FIXTURE_INITIAL, 2.0, 7, **kw)

    loop, frozen = run("LOOP"), run("FROZEN")
    assert loop[at - 1]["cost"] < frozen[at - 1]["cost"], (
        "red 1: LOOP did not recover the bad value"
    )
    assert frozen[-1]["values"] == FIXTURE_INITIAL
    assert loop[-1]["cost"] < loop[at]["cost"], "red 2: LOOP did not follow the planted shift"
    assert all(r["values"][k] == FIXTURE_INITIAL[k] for r in loop for k in CHOOSER_VALUES)
    lag, _ = lock_in(loop, at)
    two = run("TWO-LEVEL", window=w, margin=0.0, no_trial={at})
    opened = [r["generation"] for r in two if r["id"] and r["id"].split(":")[0] in CHOOSER_VALUES]
    closed = [r["trial"] for r in two if r["trial"]]
    assert opened and [t["opened"] for t in closed] == opened[: len(closed)]
    assert all(b - a > w for a, b in zip(opened, opened[1:], strict=False)), "two trials overlapped"
    assert not any(o - w <= at <= o + w for o in opened), "a trial window contained the shift"
    assert all(two[o]["kept"] is None for o in opened), "a pending trial was judged early"
    return loop[at - 1]["cost"], frozen[at - 1]["cost"], loop[-1]["cost"], lag, len(closed)


def main():
    saved = {k: sb._SETTINGS[k] for k in FIXTURE_RANGES}
    sb._SETTINGS.update(FIXTURE_RANGES)  # fixture ranges for this process only; the tree pins none
    try:
        with tempfile.TemporaryDirectory() as tmp:
            a, b, c, lag, trials = _selfcheck(tmp)
    finally:
        sb._SETTINGS.update(saved)
    print(
        f"g10_arms OK (FIXTURE binder, no brain): cost before the shift LOOP {a:.3f} vs FROZEN {b:.3f}; LOOP "
        f"at the end {c:.3f}, first kept change {lag} generations after the shift (lock-in); TWO-LEVEL closed "
        f"{trials} chooser-value trials, one at a time, none across the shift"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
