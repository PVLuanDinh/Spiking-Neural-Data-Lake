r"""G10 stream pilot runner, slice 1 (design `g10-pilot-runner-DESIGN-1215.md` r2; 8e E5.11; UNCERTIFIED).

Slice 1 is the RUN half: the pinned SPECs, the refusals checked before anything runs, the binder wrapper that
reads the A/A pair and the redraw at every LOOP decision, and one seed's arms with VOID handling. The READ half
(E6's steps in order, each with its encoded stop) is slice 2 and is not here: nothing in this module reads a
learner across arms, and no number comparing two arms is computed.

Arms (E3): FROZEN, LOOP, SHAM-SELECT, SHAM-RANDOM (shadow keep, `judged=False`), each `g10_arms.run_arm` on its
own binder. At every LOOP decision MADE, the wrapper asks `aa_read(before, g)` and then `redraw_read(before,
after, g)`. It asks them at the START of `begin(g + 1)`, before delegating: the inner binder is still at
generation g, the decision's revert is already written, so no crash leaves an unreverted candidate on disk
(design 7, B1). `run_arm` makes no decision on the last generation, so nothing is pending after a run (red).

Pins (8a, E5.5, E10): `readout.learning_rate` ranges over exactly (0.02, 0.20) and starts at 0.06. The tree pins
None (`brain_native_selfbuild._SETTINGS`); the runner sets that one range for its own process only and puts it
back after. The chooser's own values (`selfbuild.step_size`, `selfbuild.select_lr`) and the step factor are
pinned by amendment N34 (1/6, 0.1, factor 2.0 inert). A real seed refuses until 8e E5 is shown (`E5_SHOWN`).

Bare invocation: the refusals and the wrapper's order on a fixture binder. Deterministic, ASCII-only.
"""

from __future__ import annotations

import contextlib
import sys

from snn_data_lake.infra import brain_native_selfbuild as sb
from snn_data_lake.instruments import g10_arms as ga

RATE = "readout.learning_rate"
PILOT_RANGE = (0.02, 0.20)
PILOT_START = 0.06
ARMS = ("FROZEN", "LOOP", "SHAM-SELECT", "SHAM-RANDOM")  # E3, in this order
CHOOSER = ("selfbuild.step_size", "selfbuild.select_lr")
# N34 (prereg section 22, A and B): the pilots' fixed chooser values; factor is inert (no pilot arm moves the step)
N34 = {"selfbuild.step_size": 0.1, "selfbuild.select_lr": 1 / 6, "factor": 2.0}
# 8e E5 / design 8 A1: a real seed runs only once every E5 item except E5.10 and E5.11 has its dated shown
# line. Set True only by the dated commit that records them; the reds run on the fixture block instead.
E5_SHOWN = False

# One SPEC per pilot. `block` = the dated board line's run seeds; `reserve` its reserve (refused here: a
# reserve seed runs only by a dated amendment naming it, E2/E9). `chooser` None = OWED (design 8, B2).
SPECS = {
    "cap4r": {
        "family": "cap4r",
        "world_base": 100,
        "G": 3,
        "K": 3,
        "shift": None,
        "w_decisions": None,  # per generation on cap4r (design 7, A10)
        "block": tuple(range(53000, 53016)),
        "reserve": tuple(range(53016, 53024)),
        "range": PILOT_RANGE,
        "start": PILOT_START,
        "chooser": dict(N34),
        "label": "stream pilot; cap4r, G = 3, not for rung 2 sizing",
    },
    "cap4d": {
        "family": "cap4d",
        "world_base": 200,
        "G": 20,
        "K": 3,
        "shift": 6,
        "w_decisions": tuple(range(7, 13)),
        "block": None,  # N31 E2': claimed through the coordinator, not yet
        "reserve": None,
        "range": PILOT_RANGE,
        "start": PILOT_START,
        "chooser": dict(N34),
        "label": "stream pilot; cap4d, G = 20, s = 6, pilot; rung 2 sizing at the claim stream's G by N32",
    },
}


class PilotRefused(RuntimeError):
    """The runner will not start (or a seed will not run): the reason names the pre-registration line."""


def check_spec(spec):
    """Every refusal that needs no seed: the rate's range and start, the chooser values, the worlds."""
    from snn_data_lake.instruments import capacity_family as cf

    if tuple(spec["range"]) != PILOT_RANGE or spec["start"] != PILOT_START:
        raise PilotRefused(
            f"{RATE}: the pilot's range is {PILOT_RANGE} from {PILOT_START} (8a, E5.5, E10), "
            f"not {tuple(spec['range'])} from {spec['start']}"
        )
    if spec["chooser"] != N34:
        raise PilotRefused(f"the chooser values are N34's {N34}, not {spec['chooser']}")
    pinned_keys = ("G", "K", "shift", "world_base", "w_decisions", "label")
    moved = [k for k in pinned_keys if spec[k] != SPECS[spec["family"]][k]]
    if moved:
        raise PilotRefused(f"{spec['family']}: {moved} differ from the amendment's SPEC")
    served = cf.STREAM_WORLDS[spec["family"]]
    want = tuple(range(spec["world_base"], spec["world_base"] + 16))
    if served[:16] != want:
        raise PilotRefused(
            f"{spec['family']}: the first 16 stream worlds are not {want[0]}-{want[-1]}"
        )


def world_of(spec, seed):
    """world = base + the seed's position in the run block (E1/E1'); a reserve or foreign seed refuses. A
    seed of a real block refuses until E5 is shown (`E5_SHOWN`): a seed run early is burned (E2)."""
    if spec["block"] != FIXTURE_BLOCK and not E5_SHOWN:
        raise PilotRefused(
            "the pilot's start conditions (8e E5) are not all shown: no real seed runs"
        )
    if spec["block"] is None:
        raise PilotRefused(f"{spec['family']}: no dated board line for the seed block yet (E2')")
    if seed in (spec["reserve"] or ()):
        raise PilotRefused(
            f"seed {seed} is a reserve seed: only a dated amendment naming it runs it (E2)"
        )
    if seed not in spec["block"]:
        raise PilotRefused(f"seed {seed} is not in the pilot's run block")
    return spec["world_base"] + spec["block"].index(seed)


def initial_values(spec):
    """Generation-0 values of every arm, FROZEN included: the pinned start and the authored chooser values."""
    return {RATE: spec["start"], **{k: spec["chooser"][k] for k in CHOOSER}}


@contextlib.contextmanager
def pinned(spec):
    """The pilot's range for `readout.learning_rate`, in this process only; the tree's pin is put back."""
    saved = sb._SETTINGS[RATE]
    if saved is not None and tuple(saved) != PILOT_RANGE:
        raise PilotRefused(f"the tree pins {RATE} to {saved}, not the pilot's {PILOT_RANGE}")
    sb._SETTINGS[RATE] = PILOT_RANGE
    try:
        yield
    finally:
        sb._SETTINGS[RATE] = saved


class LoopReads:
    """Wraps LOOP's binder. Forwards `begin` and `cost`; at `keep` holds (before, after, g); at the start of
    `begin(g + 1)` checks VOID, then asks `aa_read(before, g)` and `redraw_read(before, after, g)`."""

    def __init__(self, inner):
        self.inner, self.pending, self.reads = inner, None, []

    def __getattr__(
        self, name
    ):  # everything else is the inner binder's (name, decisions, forks, ...)
        return getattr(self.inner, name)

    def _void(self):
        """The inner `begin`'s two VOID checks, made BEFORE the forks (design 8, B4)."""
        engine = getattr(self.inner, "engine", None)
        if engine is not None and getattr(engine, "void", None):
            raise seed_void(f"taught_refusal not rolled back: {engine.void}")
        if hasattr(self.inner, "archive") and getattr(self.inner, "judged", False):
            from snn_data_lake.instruments import g10_engine_binder as eb

            bad = eb.unjudged(sb.fold_settings(str(self.inner.archive))[1], self.inner.verdicts())
            if bad:
                raise seed_void(f"an unjudged or unreverted candidate is in the record: {bad}")

    def keep(self, before, after, generation):
        kept = self.inner.keep(before, after, generation)
        self.pending = (dict(before), dict(after), generation)
        return kept

    def begin(self, values, generation):
        if self.pending is not None:
            self._void()
            before, after, g = self.pending
            if generation != g + 1:
                raise PilotRefused(f"decision {g} still pending at generation {generation}")
            aa = self.inner.aa_read(before, g)
            reversed_ = self.inner.redraw_read(before, after, g)
            self.reads.append({"generation": g, "aa": aa, "redraw_reverses": reversed_})
            self.pending = None
        if hasattr(self.inner, "begin"):
            self.inner.begin(values, generation)

    def cost(self, values, generation):
        return self.inner.cost(values, generation)

    def finish(self):
        if self.pending is not None:
            raise PilotRefused(
                f"decision {self.pending[2]} was never read: a run ended mid-decision"
            )


def seed_void(why):
    return PilotRefused(f"SEED VOID: {why}")


def run_seed(spec, seed, make_binder, lake_of, factor=None):
    """One seed's arms (E3), in order. `make_binder(arm, world)` builds each arm's binder (SHAM-RANDOM's with
    `judged=False`); `lake_of(arm)` its own archive. Returns {"seed", "world", "arms": {arm: rows}, "loop_reads",
    "void"}. A SEED VOID from any binder ends the seed for every arm; it is recorded, never retaken (E2)."""
    check_spec(spec)
    world = world_of(spec, seed)
    initial = initial_values(spec)
    factor = spec["chooser"]["factor"] if factor is None else factor
    out = {"seed": seed, "world": world, "arms": {}, "loop_reads": [], "records": {}, "void": None}
    with pinned(spec):
        for arm in ARMS:
            inner = make_binder(arm, world)
            if getattr(inner, "margin", 0.0) != 0.0:  # E3 (r24, A4): margin 0, strict "lower"
                raise PilotRefused(f"{arm}: the pilot decides with margin 0, not {inner.margin}")
            lake = lake_of(arm)
            if hasattr(inner, "archive") and str(inner.archive) != str(lake):
                raise PilotRefused(
                    f"{arm}: the arm's archive is not its binder's ({inner.archive})"
                )
            binder = LoopReads(inner) if arm == "LOOP" else inner
            try:
                rows = ga.run_arm(
                    arm,
                    spec["G"],
                    binder,
                    lake,
                    initial,
                    factor,
                    seed,
                    shadow_keep=arm == "SHAM-RANDOM",
                )
            except Exception as exc:  # the binders' own SEED VOID refusals, whatever their class
                if not str(exc).startswith("SEED VOID"):
                    raise
                # the whole seed is VOID, every arm: no row of it is kept for any reading (E2, design 7)
                out.update(arms={}, loop_reads=[], records={}, void={"arm": arm, "why": str(exc)})
                return out
            if arm == "SHAM-RANDOM":  # design 8 B5: every candidate has its own shadow verdict
                missing = [r["generation"] for r in rows if r["id"] and "verdict" not in r]
                if missing:
                    raise PilotRefused(f"SHAM-RANDOM candidates with no shadow verdict: {missing}")
            if arm == "LOOP":
                binder.finish()
                out["loop_reads"] = binder.reads
            out["arms"][arm] = rows
            # the binder's own rows, whole (signed A/A costs and solved counts for E6.6; forks and
            # sittings for PRICE); a fixture binder has none
            out["records"][arm] = {
                k: list(getattr(inner, k, ()))
                for k in ("decisions", "forks", "sittings", "training")
            }
    return out


class FixtureLoopBinder(ga.FixtureBinder):
    """NOT an engine: `g10_arms.FixtureBinder` with the binder's ordering rules (`_compare` needs the begun
    generation; a redraw needs exactly one keep decision of that generation) and stub A/A / redraw reads."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self._ran, self.calls, self._kept = -1, [], {}

    def begin(self, values, generation):
        self.calls.append(("begin", generation))
        self._ran = generation

    def keep(self, before, after, generation):
        if generation != self._ran:
            raise PilotRefused(f"keep at {generation} after begin {self._ran}")
        self.calls.append(("keep", generation))
        self._kept[generation] = super().keep(before, after, generation)
        return self._kept[generation]

    def aa_read(self, values, generation):
        if generation != self._ran:
            raise PilotRefused(f"aa_read at {generation} after begin {self._ran}")
        self.calls.append(("aa", generation))
        return 0.0

    def redraw_read(self, before, after, generation):
        if generation != self._ran or generation not in self._kept:
            raise PilotRefused(f"generation {generation} has no single keep decision to redraw")
        self.calls.append(("redraw", generation))
        return False


FIXTURE_BLOCK = tuple(range(1, 17))  # never board seeds: the reds can burn nothing


def fixture_spec():
    """The cap4r SPEC with a fixture seed block: for reds only."""
    return dict(
        SPECS["cap4r"],
        block=FIXTURE_BLOCK,
        reserve=tuple(range(17, 25)),
    )


def _selfcheck(tmp):
    from pathlib import Path

    spec = fixture_spec()
    binders = {}

    def make(arm, world):
        binders[arm] = FixtureLoopBinder(RATE, best=0.03, shifted=0.15, shift_at=2)
        return binders[arm]

    got = run_seed(spec, 1, make, lambda arm: str(Path(tmp) / f"{arm}.bin"))
    assert got["world"] == 100 and got["void"] is None and list(got["arms"]) == list(ARMS)
    made = [r["generation"] for r in got["arms"]["LOOP"] if r["id"]]
    assert [r["generation"] for r in got["loop_reads"]] == made
    for arm in ARMS:
        if arm != "LOOP":
            assert not any(c[0] in ("aa", "redraw") for c in binders[arm].calls), arm
    for bad in (dict(spec, range=(0.01, 0.20)), dict(spec, start=0.05), dict(spec, chooser={})):
        with contextlib.suppress(PilotRefused):
            check_spec(bad)
            raise AssertionError("a bad pin was accepted")
    return len(made)


def main():
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        n = _selfcheck(tmp)
    print(
        f"g10_pilot OK (FIXTURE binder, no brain, slice 1 run half): {n} LOOP decisions each read A/A then "
        "redraw at the next begin; bad pins refuse; no real seed before E5 is shown"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
