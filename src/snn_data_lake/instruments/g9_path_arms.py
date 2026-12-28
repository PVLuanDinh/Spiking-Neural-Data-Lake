# distinct-from: instruments/g9_arms.py -- that builds the arms' teach and sleep; these arms are A0 with one path of the posed read changed
"""G9's path arms A1, A4, A4-shuf, A0c, A3c, A0a, A3a, A3a-rand, each a `g9_arms.Control`: A0's pose with `factory["path"]`
added (what each path does: `readout/posed_path.py`), and a check after the teaching that refuses by name
when the switch did not take. No arm is posed by default, and the brain refuses a path on the live home.
"""

import collections
import copy
import functools
import random
import types

from snn_data_lake.instruments.g9_arms import Control, G9ArmRefused
from snn_data_lake.readout import posed_path

CHANCE_SLACK = 0.1  # how far a list's share of texts that keep their label may be from chance


def _refuse(ok, message):
    if not ok:
        raise G9ArmRefused(message)


def percept_units(brain, arm_id, most):
    """The brain's percept grower: its unit weights and constants, as the bind row's own fields."""
    model = getattr(brain.neuro, "_model", None)
    _refuse(
        model is not None and model.W is not None and len(model.W),
        f"G9_{arm_id}_NO_UNITS: the brain's percept grower holds no unit, so nothing can be carried",
    )
    _refuse(
        model.W.shape[1] == posed_path.N_IN and len(model.W) <= most,
        f"G9_{arm_id}_UNITS: {tuple(model.W.shape)} weights, at most {most} units of {posed_path.N_IN} inputs",
    )
    w, b = model.W.cpu().double().tolist(), model.b.cpu().double().tolist()
    _refuse(
        posed_path.weight_block(w, most),
        f"G9_{arm_id}_ZERO_ROW: a percept unit's weights are zero or not finite",
    )
    return {
        "w": w,
        "b": b,
        "ticks": int(model.T),
        "lam": float(model.lam),
        "v_th": float(model.v_th),
    }


def random_units(seed, w):
    """A3a-rand's weight rows: each unit's own weights, shuffled over the inputs."""
    rng = random.Random(f"g9.units:{seed}")
    return [rng.sample(row, len(row)) for row in w]


def _kept(pairs, label):
    """(the share of texts driven by a text of their own label, the share chance gives)."""
    counts = collections.Counter(label[a] for a, _ in pairs)
    same = sum(label[a] == label[b] for a, b in pairs) / len(pairs)
    return same, sum(n * n for n in counts.values()) / len(pairs) ** 2


def read_lists(problem, seed, schedule):
    """({name: texts}, {text: label}): the taught, checked and kept texts, each in its first list."""
    lists, label = {"taught": [e[0] for e in schedule[0]]}, {}
    for split in ("validation", "future"):
        lists[split] = [e[-1] for e in problem.episodes(seed, split)]
    for name, turns in lists.items():
        fresh = {turn[0]: turn[2] for turn in turns if turn[0] not in label}
        label.update(fresh)
        lists[name] = sorted(fresh)
    return {k: v for k, v in lists.items() if v}, label


def shuffled_reads(lists, label, seed):
    """One permutation per list, the first drawn whose share of kept labels is near chance."""
    out = {}
    for name, texts in lists.items():
        for draw in range(1000 if len(texts) > 1 else 0):
            got = posed_path.permuted(texts, seed, name, draw)
            same, chance = _kept(got.items(), label)
            if chance < 1.0 and abs(same - chance) <= CHANCE_SLACK:
                out.update(got)
                break
        else:
            raise G9ArmRefused(
                f"G9_A3A_LABELS: no shuffle of the {name} texts keeps labels at chance"
            )
    return out


def _posed(arm_id, brain, problem, kw):
    """A0's pose with the arm's own path in its bind row."""
    seed, schedule = kw["factory"]["seed"], kw["teach_schedule"]
    if arm_id == "A1":
        path = {"hook": "reservoir", "change": "removed"}
    elif arm_id in ("A4", "A4-shuf"):
        # a return row whose source is never an answer delivers nothing: A4 would equal A0
        live = {r["source"] for e in kw["projections"].values() for r in e["return"]}
        _refuse(
            live & set(problem.intents),
            f"G9_{arm_id}_NO_RETURN: no return row starts at a label this problem answers with",
        )
        path = {"hook": "return", "change": "off"}
        if arm_id == "A4-shuf":
            path = {"hook": "return", "change": "shuffled", "seed": seed, "block": len(schedule[0])}
    elif arm_id in ("A0c", "A3c"):
        w = percept_units(brain, arm_id, 256)["w"]
        path = {"hook": "weights", "change": "brain", "w": w}
        if arm_id == "A3c":
            path = {"hook": "weights", "change": "random", "seed": seed, "units": len(w)}
    else:
        path = {"hook": "drive", "change": "rates", **percept_units(brain, arm_id, posed_path.N_IN)}
        if arm_id == "A3a-rand":
            path["w"] = random_units(seed, path["w"])
        if arm_id == "A3a":
            reads = shuffled_reads(*read_lists(problem, seed, schedule), seed)
            path = {**path, "change": "rates_shuffled", "seed": seed, "reads": reads}
    return {**kw, "factory": {**kw["factory"], "path": path}}


def _lines(actor, kw):
    """What the reader gets for each taught text, from a reset copy of the problem's fork."""
    pool, out = copy.deepcopy(actor.reader.drive._pool), []
    for text in sorted({e[-1][0] for e in kw["teach_schedule"][0]}):
        pool.reset_carriers()
        turns = [(text, "probe", None)]
        out.append(actor._turn_features(pool, turns, actor.reader.learner.tau, {})[0])
    return out


def _check_a1(brain, pid, kw, actor):
    """Every line but the constant is a unit's, and none moved to another unit while teaching."""
    gone = [
        r["unit_id"]
        for r in brain.grower.ledger.events()
        if r.get("kind") == "unit_retire" and r.get("problem_id") == pid
    ]
    _refuse(not gone, f"G9_A1_RETIRED: {len(gone)} units left, so later units changed lines")
    pool, lines = actor.reader.drive._pool, _lines(actor, kw)
    seen = {i for row in lines for i, v in enumerate(row) if v}
    stray = sorted(i for i in seen if len(actor.units) <= i != pool.n - 1)
    _refuse(not stray and pool.n - 1 in seen, f"G9_A1_RESERVOIR: lines {stray} are no unit's")
    return {"units": len(actor.units), "lines_used": len(seen) - 1}


def _check_a4(brain, pid, kw, actor):
    port = actor.port
    _refuse(port is not None, "G9_A4_NO_PORT: no unit has a return row")
    moved = sum(w != r["weight"] for w, r in zip(port.weights, port.rows, strict=True))
    _refuse(
        not moved and not port.pending, f"G9_A4_RETURNED: {moved} weights moved, or an answer waits"
    )
    return {"return_rows": len(port.rows), "moved": 0}


def _check_a4_shuf(brain, pid, kw, actor):
    held, block = actor.factory.get("path_held", []), actor.factory["path"]["block"]
    _refuse(
        actor.port is not None and len(held) == block < actor.teaches,
        f"G9_A4-shuf_UNSENT: {len(held)} of {block} answers stored after {actor.teaches} lessons",
    )
    return {"sent": actor.teaches - block, "unsent": block}


def _check_weights(brain, pid, kw, actor):
    """The problem's fork carries the changed rows and only those; THE reservoir carries none."""
    import numpy as np

    from snn_data_lake.reservoir.recurrent_pool import mean_row_norm, row_norms

    path, own, fork = actor.factory["path"], brain.reservoir.w_in, actor.reader.drive._pool.w_in
    units = path["units"] if path["change"] == "random" else len(path["w"])
    changed = np.flatnonzero((own != fork).any(axis=1)).tolist()
    _refuse(
        changed == list(range(units))
        and np.array_equal(fork, posed_path.encoder(path, own, brain.reservoir.n0)),
        f"G9_WEIGHTS_NOT_CARRIED: {len(changed)} of {units} encoder rows differ from the brain's",
    )
    norm = mean_row_norm(own[: brain.reservoir.n0])
    _refuse(
        np.allclose(row_norms(fork[:units]), norm), "G9_WEIGHTS_NORM: a carried row's norm is off"
    )
    return {"units": units, "row_norm": norm}


def _mean_rate(path, kw):
    """The units' firing rate, over the units and one epoch's texts."""
    texts = [e[-1][0] for e in kw["teach_schedule"][0]]
    return sum(posed_path.rates(path, t).sum() for t in texts) / len(texts) / len(path["w"])


def _check_rates(brain, actor, kw):
    """The reader's lines are exactly the pool's under the units' rates, and the rates are what the
    percept grower's own model gives for those units."""
    import numpy as np
    import torch

    path, model = actor.factory["path"], brain.neuro._model
    w, b = (torch.tensor(path[k], dtype=torch.float64, device=model.device) for k in ("w", "b"))

    def driven(factory, read, pool, feed, phi, text, lesson):
        x = posed_path.rates(path, path["reads"][text] if "reads" in path else text)
        return pool.percept_fed(x, feed).tolist()

    for text in {e[-1][0] for e in kw["teach_schedule"][0]}:
        own = model._rates(torch.from_numpy(posed_path.code(text))[None], w, b)[0].cpu().numpy()
        _refuse(
            np.allclose(posed_path.rates(path, text)[: len(own)], own),
            f"G9_RATES_WRONG: not the percept model's own rates for {text!r}",
        )
    told = copy.copy(actor)
    told._path = lambda: types.SimpleNamespace(pool_read=driven)
    _refuse(
        _lines(actor, kw) == _lines(told, kw),
        "G9_DRIVE_WRONG: the reader's lines are not the pool's under the units' rates",
    )


def _check_drive(brain, pid, kw, actor, blind_is_scored=False):
    """The units' rates tell texts apart and are what drives the pool (`_check_rates`), and under A3a
    the drive is mostly another text's. Random units that answer every text alike are a result, not a fault (`blind_is_scored`)."""
    factory, path = actor.factory, actor.factory["path"]
    texts = sorted({e[-1][0] for e in kw["teach_schedule"][0]})
    seen = {t: tuple(posed_path.rates(path, t)) for t in texts}
    _refuse(
        blind_is_scored or len(set(seen.values())) > 1,
        "G9_RATES_BLIND: the percept units answer every taught text the same, so nothing is carried",
    )
    plain = copy.copy(actor)
    plain.factory = {k: v for k, v in factory.items() if k != "path"}
    _refuse(
        _lines(actor, kw) != _lines(plain, kw),
        "G9_DRIVE_UNCHANGED: the reader gets the same lines as with the text's own code",
    )
    row = {"units": len(path["w"]), "texts": len(texts), "distinct": len(set(seen.values()))}
    row["mean_rate"] = _mean_rate(path, kw)
    if path["change"] == "rates":
        _check_rates(brain, actor, kw)
        return row
    label = {e[-1][0]: e[-1][2] for epoch in kw["teach_schedule"] for e in epoch}
    lessons = [(e[-1][0], n) for n, e in enumerate(e for ep in kw["teach_schedule"] for e in ep)]
    pairs = [(t, posed_path.heard_text(factory, t, n)) for t, n in lessons[: actor.teaches]]
    same, chance = _kept(pairs, label)
    _refuse(
        abs(same - chance) <= CHANCE_SLACK, f"G9_A3A_LABELS: {same:.2f} kept, chance {chance:.2f}"
    )
    _check_rates(brain, actor, kw)
    return {**row, "kept_label": same, "chance": chance}


def _check_random_drive(brain, pid, kw, actor):
    """A3a-rand's units are the brain's with shuffled weights (teaching never ticks the grower)."""
    own = percept_units(brain, "A3a-rand", posed_path.N_IN)
    bound = actor.factory["path"]["w"]
    _refuse(
        bound != own["w"] and bound == random_units(actor.factory["seed"], own["w"]),
        "G9_A3A_RAND_NOT_SHUFFLED: the bound units are not the brain's with shuffled weights",
    )
    row = _check_drive(brain, pid, kw, actor, blind_is_scored=True)
    return {**row, "own_mean_rate": _mean_rate({**actor.factory["path"], **own}, kw)}


def _control(arm_id, check):
    def checked(brain, pid, kw):
        actor = brain._g9_actors[pid]
        bound = actor.factory.get("path")
        _refuse(
            bound is not None and bound == kw["factory"].get("path"),
            f"G9_{arm_id}_NOT_BOUND: the problem's bind row does not carry the arm's path",
        )
        return {"hook": bound["hook"], "change": bound["change"], **check(brain, pid, kw, actor)}

    return Control(
        check=checked, pose=functools.partial(_posed, arm_id), changes=frozenset({"factory"})
    )


CONTROLS = {
    arm_id: _control(arm_id, check)
    for arm_id, check in {
        "A1": _check_a1,
        "A4": _check_a4,
        "A4-shuf": _check_a4_shuf,
        "A0c": _check_weights,
        "A3c": _check_weights,
        "A0a": _check_drive,
        "A3a": _check_drive,
        "A3a-rand": _check_random_drive,
    }.items()
}


# ---- self-check -----------------------------------------------------------------------------------


def main():
    """Cheap planted cases: no brain, no home."""

    def refuses(fn, name):
        try:
            fn()
        except G9ArmRefused as e:
            return str(e).startswith(name)
        return False

    label = {f"t{i}": "AB"[i % 2] for i in range(16)}
    reads = shuffled_reads({"taught": sorted(label)}, label, 0)
    same, chance = _kept(reads.items(), label)
    empty = types.SimpleNamespace(neuro=types.SimpleNamespace(_model=None))
    checks = [
        ("a shuffle moves every text", all(a != b for a, b in reads.items())),
        ("a shuffle keeps labels at chance", abs(same - chance) <= CHANCE_SLACK),
        (
            "one text alone refuses",
            refuses(lambda: shuffled_reads({"taught": ["t0"]}, label, 0), "G9_A3A_LABELS"),
        ),
        (
            "a brain with no percept unit refuses",
            refuses(lambda: percept_units(empty, "A0c", 256), "G9_A0c_NO_UNITS"),
        ),
    ]
    for name, ok in checks:
        print(f"{'OK' if ok else 'FAIL'} {name}")
    return 0 if all(ok for _, ok in checks) else 1


if __name__ == "__main__":
    import sys

    sys.exit(main())
