# distinct-from: readout/posed_path.py -- that changes a path of the posed read; this installs the same hook unchanged (or by a known amount) and counts what passed it
"""G9's O3 shams: per path, the neuter arm's own hook passing the signal unchanged, and its planted twin.

Instruments, not mechanisms: nothing here runs unless a G9 arm names one (`g9_arms.CONTROL_MODULES`).
A path's effect is read only against its sham (g9-campaign-prereg-DRAFT.md section 2.2, O3), and before
any data a planted hook with one known scaling must read different (section 3.4).

  path  hook                                                sham             planted
  A1    the pool's lines, on their way to the reader        "pass"           "half": every second line silent
  A3c   the encoder rows the text enters the pool through    "pass"           "half": every second row silent
  A3a   the text's code, as the encoder's inputs             "pass"           "half": every second input silent
  A4    the answer's arrivals, on their way to the units    "pass"           "half": arrivals at half weight
  A2    the growth source's units                           weights times 1  weights times 1/2

A sham counts every signal that passes its hook during the arm's teaching: how many there were, and how
many the hook changed. It refuses by name:

  G9_SHAM_SILENT   nothing passed, so neither the sham nor its neuter arm can say anything on this pose.
                   A4 refuses so on S1's signed pose: its one return row listens for a label no problem
                   teaches (`growth_confirm.RETURN_LABEL`), so no answer ever comes back.
  G9_SHAM_MOVED    a sham changed a signal: its hook is not transparent.
  G9_PLANT_UNSEEN  a planted hook changed none.

Whether a sham moves the arm's SCORE is the campaign's equivalence test, not this module's.

Not built: the two workspaces' (`faculties/global_workspace.py`, `faculties/reentrant_workspace.py`: not on
the posed path; the plan adds their rows only if they are). P3 DISPOSITION: dormant, off unless an arm names one; owner the G9 arms
thread; kept for G9's campaign, whose path arms are read only against these shams (prereg 2.2, O3); review at the
campaign's freeze, or within 14 days of a growth verdict that stops the screen, at the latest 2027-06-30; without a use
then, deletion.
"""

import contextlib
import dataclasses
import types
import weakref

from snn_data_lake.instruments.g9_arms import SOURCE, Control, G9ArmRefused
from snn_data_lake.instruments.g9_feed_controls import matched_source
from snn_data_lake.instruments.g9_wiring_freeze import _replaced
from snn_data_lake.readout import posed_path

HALF = 0.5  # A2's planted factor on every input weight, as `half` is on the other two paths

_seen = weakref.WeakKeyDictionary()  # brain -> {"signals": n, "changed": n} of its last arm


def _count(tally, before, after):
    tally["signals"] += bool(before)
    tally["changed"] += before != after


def path_pose(hook, change):
    """A `Control.pose` that names the path arm's hook in the bind row, with `change`."""

    def pose(brain, problem, kw):
        return {**kw, "factory": {**kw["factory"], "path": {"hook": hook, "change": change}}}

    return pose


def _counted(tally, hook):
    """`posed_path`' own functions, each counting what passes it, for `hook` alone."""
    real = posed_path
    pool_read, given, carried, arrivals = real.pool_read, real._input, real.carried, real.arrivals

    def counted_read(factory, read, pool, feed, phi, text, lesson):
        raw, inputs = [], []

        def once():
            raw[:] = read()
            return list(raw)

        def noted(*args):
            inputs[:] = [given(*args)]
            return inputs[0]

        with _replaced(posed_path, _input=noted):
            out = pool_read(factory, once, pool, feed, phi, text, lesson)
        if inputs:  # the drive hook fed the pool something of its own
            _count(tally, real.code(text).tolist(), inputs[0].tolist())
        else:  # the plain read ran: what it gave, against what the reader got
            _count(tally, raw if any(raw) else [], list(out) if any(raw) else [])
        return out

    def counted_carried(factory, pool):
        out = carried(factory, pool)
        if not hasattr(
            pool, "g9_weights"
        ):  # a copy that carries the change already is not passed again
            for before, after in zip(pool.w_in.tolist(), out.w_in.tolist(), strict=True):
                _count(tally, before if any(before) else [], after if any(before) else [])
        return out

    def counted_arrivals(factory, afferents):
        out = arrivals(factory, afferents)
        for uid, got in afferents.items():
            _count(tally, got, out[uid])
        return out

    if hook == "weights":
        return {"carried": counted_carried}
    return {"arrivals": counted_arrivals} if hook == "return" else {"pool_read": counted_read}


def path_teach(hook):
    """Counts what passes `hook` of `posed_path` while the arm is taught."""

    @contextlib.contextmanager
    def teach(brain, pid):
        tally = _seen[brain] = {"signals": 0, "changed": 0}
        with _replaced(posed_path, **_counted(tally, hook)):
            yield

    return teach


def source_teach(factor):
    """A2's hook: every unit the growth source gives passes through with its input weights times `factor`.
    A signal is a taught text on which a unit fires; it is changed when the unit's first spike is."""

    @contextlib.contextmanager
    def teach(brain, pid):
        tally = _seen[brain] = {"signals": 0, "changed": 0}
        pose_taught = brain.grower.pose_taught

        def pose(owner, problem, **kw):
            loop = pose_taught(owner, problem, **kw)
            drawn, tau = loop.source, brain._g9_actors[pid].reader.learner.tau
            texts = sorted({e[-1].text for epoch in kw["teach_schedule"] for e in epoch})

            def source(count):
                units, evals = drawn(count)
                given = [
                    dataclasses.replace(u, w_in=tuple(w * factor for w in u.w_in)) for u in units
                ]
                for text in texts:
                    for before, after in zip(*(_first(us, text, tau) for us in (units, given))):
                        _count(tally, before, after)
                return given, evals

            loop.source = source
            return loop

        with _replaced(brain.grower, pose_taught=pose):
            yield

    return teach


def _first(units, text, tau):
    """Per unit, its first spike on `text` as a list, empty when it is silent."""
    from snn_data_lake.growth.grown_code import latencies
    from snn_data_lake.readout import inseparable_problem as ip

    return [[] if t is None else [t] for t in latencies(units, ip.ranks(text), tau)]


def check(planted):
    def verdict(brain, pid, kw):
        row = dict(_seen[brain])
        if not row["signals"]:
            raise G9ArmRefused(f"G9_SHAM_SILENT: {pid}: nothing passed this path in the teaching")
        if planted and not row["changed"]:
            raise G9ArmRefused(f"G9_PLANT_UNSEEN: {pid}: the planted hook changed no signal: {row}")
        if not planted and row["changed"]:
            raise G9ArmRefused(f"G9_SHAM_MOVED: {pid}: the sham changed a signal: {row}")
        return row

    return verdict


PATHS = {"A1": "reservoir", "A3c": "weights", "A3a": "drive", "A4": "return"}
KINDS = {"sham": ("pass", 1.0), "planted": ("half", HALF)}
CONTROLS = {
    **{
        f"{arm}-{kind}": Control(
            check=check(kind == "planted"),
            pose=path_pose(hook, change),
            changes=frozenset({"factory"}),
            teach=path_teach(hook),
        )
        for arm, hook in PATHS.items()
        for kind, (change, _) in KINDS.items()
    },
    **{
        f"A2-{kind}": Control(
            check=check(kind == "planted"),
            pose=matched_source(SOURCE),
            changes=frozenset({"growth_fix"}),
            teach=source_teach(factor),
        )
        for kind, (_, factor) in KINDS.items()
    },
}


# ---- self-check -------------------------------------------------------------------------------------


class _Stand:
    """A stand-in brain: the path hooks need only something to count on."""


def planted_checks():
    """(name, passed): the two hooks that need no pool, on one signal, through the counters the arms use."""

    def run(hook, change, signal=True):
        brain, factory = _Stand(), {"path": {"hook": hook, "change": change}}
        with path_teach(hook)(brain, "c1d"):
            if hook == "reservoir":
                pool = types.SimpleNamespace(n=4)
                posed_path.pool_read(factory, lambda: [float(signal)] * 4, pool, [], [], "", 0)
            else:
                posed_path.arrivals(factory, {"u": [(1.0, 0.2)] if signal else []})
        return brain

    def refusal(planted, brain):
        try:
            check(planted)(brain, "c1d", {})
        except G9ArmRefused as e:
            return str(e).split(":")[0]
        return None

    out = []
    for hook in ("reservoir", "return"):
        out += [
            (f"{hook}: the sham passes", refusal(False, run(hook, "pass")) is None),
            (f"{hook}: the planted hook is seen", refusal(True, run(hook, "half")) is None),
            (
                f"{hook}: a sham that changes a signal refuses",
                refusal(False, run(hook, "half")) == "G9_SHAM_MOVED",
            ),
            (
                f"{hook}: a planted hook that changes none refuses",
                refusal(True, run(hook, "pass")) == "G9_PLANT_UNSEEN",
            ),
            (
                f"{hook}: a silent path refuses",
                refusal(False, run(hook, "pass", signal=False)) == "G9_SHAM_SILENT",
            ),
        ]
    return out


def main():
    checks = planted_checks()
    for name, ok in checks:
        print(f"{'OK' if ok else 'FAIL'} {name}")
    print(f"g9_shams self-check: {sum(ok for _, ok in checks)}/{len(checks)}")
    return 0 if all(ok for _, ok in checks) else 1


if __name__ == "__main__":
    import sys

    sys.exit(main())
