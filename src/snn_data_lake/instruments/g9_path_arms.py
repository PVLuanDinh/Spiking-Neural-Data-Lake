# distinct-from: instruments/g9_arms.py -- that builds the arms' teach and sleep; this changes one path inside a posed read
"""G9 path arms: one path of the posed read removed, shuffled or replaced (prereg 2.1; sign-off text not touched).

A fresh process replays every taught event from the journal, so a path change is named in the posed
problem's bind row, `factory["path"] = {"hook": ..., "change": ..., ...}`, never set on a live object.
`PosedActor` calls the hooks below where the signal passes; a factory with no `path` (the default, and
every live bind) calls none of them. The brain refuses a path on the live home (`G9_PATH_LIVE`).

  reservoir  what the reader sees of the pool.
             removed        A1: the pool is not stepped. Line j is 1 when unit j of the population
                            fired, so the reader reads the new neurons directly. The last line is
                            always 1: the event reader refuses a read in which nothing fired, which is
                            every read before the first birth. It says nothing about the text.
  return     the answer's way back to the grown units.
             off            A4: nothing is sent and no return weight learns, as `return_neutered`.
             shuffled       A4-shuf, A4's control: at each lesson a random one of the last `block`
                            answers is sent instead, and each answer is sent once. The first `block`
                            lessons only fill the store and send nothing.
  weights    the text's way into the pool: rows 0..L-1 of the encoder, on the posed problem's own fork
             (never THE reservoir), each at the encoder's mean row norm (`transported_encoder`).
             brain          A0c: the L weight rows of the brain's percept grower, copied into the bind
                            row, so later growth of that grower does not reach the problem.
             random         A3c: L rows drawn from `seed`, same norms. Every other row is A0c's.
  drive      the text's way into the pool, as activity: the pool is driven by those L units' firing
             rates for the text, zero-padded to the encoder's inputs, in place of the text's code.
             rates          A0a.
             rates_shuffled A3a: the rates of ANOTHER text. A lesson takes a random permutation of its
                            epoch's texts, new each epoch; a read takes `reads`, one fixed permutation
                            inside each list of read texts, drawn at the bind. The label stays with
                            the true text.
Every hook also has `pass` (the signal unchanged, for a sham) and `half` (a known change, for a planted
hook: every second line, encoder row or input silent, or arrivals at half weight).
"""

import collections
import copy
import functools
import math
import random
import types

from snn_data_lake.instruments.g9_arms import Control, G9ArmRefused

#: {hook: {change: the bind row's fields beside hook and change}}
PLAIN = {"pass": (), "half": ()}
RATES = ("w", "b", "ticks", "lam", "v_th")
HOOKS = {
    "reservoir": {"removed": (), **PLAIN},
    "return": {"off": (), "shuffled": ("seed", "block"), **PLAIN},
    "weights": {"brain": ("w",), "random": ("seed", "units"), **PLAIN},
    "drive": {"rates": RATES, "rates_shuffled": (*RATES, "seed", "reads"), **PLAIN},
}
N_IN = 64  # the encoder's inputs (recurrent_pool.N_IN)
CHANCE_SLACK = 0.1  # how far a list's share of texts that keep their label may be from chance


# ---- the bind row's check -------------------------------------------------------------------------


def _numbers(row, n):
    return type(row) is list and len(row) == n and all(type(v) is float for v in row)


def _block(w, most):
    """1 to `most` weight rows, each finite and not all zero."""
    return (
        type(w) is list
        and 1 <= len(w) <= most
        and all(_numbers(r, N_IN) and all(map(math.isfinite, r)) and any(r) for r in w)
    )


def _epoch_texts(factory):
    """The texts of one taught epoch, sorted, or None unless every epoch holds each of them once."""
    schedule = (factory.get("engine_binding") or {}).get("schedule")
    if not schedule or any(len(episode) != 1 for epoch in schedule for episode in epoch):
        return None
    texts = sorted(episode[0][0] for episode in schedule[0])
    same = all(sorted(e[0][0] for e in epoch) == texts for epoch in schedule)
    return texts if same and len(set(texts)) == len(texts) > 1 else None


def check_path(factory):
    """The reason this factory's path may not bind, or None."""
    path = factory["path"]
    if type(path) is not dict or path.get("change") not in HOOKS.get(path.get("hook"), ()):
        return "a known hook and change"
    fields = HOOKS[path["hook"]][path["change"]]
    if set(path) != {"hook", "change", *fields}:
        return "the change's own fields, no other"
    if any(type(path[k]) is not int for k in {"seed", "block", "units", "ticks"} & set(fields)):
        return "int fields"
    if min((path[k] for k in ("block", "units", "ticks") if k in fields), default=1) < 1:
        return "a block, unit count and tick count of at least one"
    if "w" in fields and not _block(path["w"], N_IN if path["hook"] == "drive" else 256):
        return "finite weight rows, none all zero, no more than fit"
    if "b" in fields:
        b = path["b"]
        if not _numbers([*b, path["lam"], path["v_th"]], len(path["w"]) + 2):
            return "one bias per unit and the units' own constants"
        if not all(map(math.isfinite, [*b, path["lam"], path["v_th"]])):
            return "finite biases and constants"
    if {"composite", "answer", "teach_key"} & set(factory):
        return "a plain, warm-taught problem"
    if path["hook"] == "reservoir" and factory.get("reader_code") == "event.v3/vrls160":
        return "a reader of the pool's spikes"  # the online ridge reads the membrane instead
    if path["change"] in ("shuffled", "rates_shuffled"):
        fix = (factory.get("engine_binding") or {}).get("growth_fix") or {}
        if "quiet" in fix:  # it skips lessons that would be heard as before; a shuffle hears anew
            return "a schedule that teaches every lesson"
    if path["change"] == "rates_shuffled":
        texts, reads = _epoch_texts(factory), path["reads"]
        if texts is None:
            return "single-turn lessons, every epoch the same texts once each"
        if type(reads) is not dict or sorted(reads) != sorted(reads.values()):
            return "read texts permuted among themselves"
        if any(a == b for a, b in reads.items()):
            return "every read text moved"
        if not set(texts) <= set(reads):
            return "every taught text among the read texts"
    return None


# ---- the hooks PosedActor calls -------------------------------------------------------------------


def _is(factory, hook, change):
    path = factory.get("path")
    return path is not None and path["hook"] == hook and path["change"] == change


def _halved(values):
    """Every second entry (or row) silent."""
    out = values.copy()
    out[::2] = 0.0
    return out


def code(text):
    """The text's code as the encoder's inputs, zero-padded (`g5_readout_cells.pool_features`)."""
    import numpy as np

    from snn_data_lake.instruments.inseparable_mapping import code as code_of

    x, got = np.zeros(N_IN), code_of(text)
    x[: len(got)] = got
    return x


def rates(path, text):
    """The frozen percept units' firing rates for `text`, zero-padded (`NGSNN._rates`, its own LIF)."""
    import numpy as np
    import torch

    from snn_data_lake.growth.ng_snn import NGSNN

    pool = types.SimpleNamespace(T=path["ticks"], lam=path["lam"], v_th=path["v_th"], device="cpu")
    w, b = (torch.tensor(path[k], dtype=torch.float64) for k in ("w", "b"))
    x = np.zeros(N_IN)
    x[: len(b)] = NGSNN._rates(pool, torch.from_numpy(code(text))[None], w, b)[0].numpy()
    return x


def _permuted(texts, *key):
    """{text: another text}: a random permutation of `texts` that moves every one, fixed by `key`."""
    other, rng = list(texts), random.Random(":".join(map(str, ("g9.drive", *key))))
    while any(a == b for a, b in zip(texts, other, strict=True)):
        rng.shuffle(other)
    return dict(zip(texts, other, strict=True))


def heard_text(factory, text, lesson):
    """A3a: the text whose rates drive the pool at lesson number `lesson` (None: at a read)."""
    path = factory["path"]
    if lesson is None:
        if text not in path["reads"]:
            raise ValueError(f"G9_A3A_TEXT: {text!r} is on none of the bound read lists")
        return path["reads"][text]
    texts = _epoch_texts(factory)
    return _permuted(texts, path["seed"], lesson // len(texts))[text]


def _input(factory, text, lesson):
    """The drive hook: the encoder's inputs for `text`."""
    path = factory["path"]
    if path["change"] == "half":
        return _halved(code(text))
    return rates(
        path, heard_text(factory, text, lesson) if path["change"] == "rates_shuffled" else text
    )


def pool_read(factory, read, pool, feed, phi, text, lesson):
    """The reservoir and drive hooks: `read()` is the unchanged read of `text` on `pool`, `phi` each
    unit's pulse, `lesson` the lesson's number (None at a read). Returns the lines the reader gets."""
    hook, change = factory["path"]["hook"], factory["path"]["change"]
    if hook == "reservoir" and change == "removed":
        if len(phi) >= pool.n:
            raise ValueError(f"G9_A1_LINES: {len(phi)} units on {pool.n} lines, one constant")
        return [float(p > 0.0) for p in phi] + [0.0] * (pool.n - 1 - len(phi)) + [1.0]
    if hook == "reservoir" and change == "half":
        return [v if i % 2 else 0.0 for i, v in enumerate(read())]
    if hook == "drive" and change != "pass":
        return pool.percept_fed(_input(factory, text, lesson), feed).tolist()
    return read()


def encoder(path, w_in, born):
    """The weights hook: the encoder of a problem's fork, `born` its rows at the pool's birth (a unit
    joined later has no encoder weights and is left alone)."""
    import numpy as np

    from snn_data_lake.reservoir.recurrent_pool import transported_encoder

    out = w_in.copy()
    if path["change"] == "half":
        return _halved(out)
    if path["change"] == "random":
        stream = np.random.default_rng(np.random.SeedSequence([path["seed"], 0x47394133]))
        rows = stream.standard_normal((path["units"], N_IN))
    else:
        rows = np.array(path["w"])
    out[:born] = transported_encoder(w_in[:born], rows)
    return out


def carried(factory, pool):
    """`pool`, or under the weights hook a shallow copy of it with the changed encoder. THE reservoir
    is never written; a pool that already carries the change (a staged copy of a fork) is returned."""
    path = factory["path"]
    if path["hook"] != "weights" or path["change"] == "pass" or hasattr(pool, "g9_weights"):
        return pool
    out = object.__new__(type(pool))
    out.__dict__.update(pool.__dict__)
    out.w_in, out.g9_weights = encoder(path, pool.w_in, pool.n0), path["change"]
    return out


def carrying(factory, reservoir_of):
    """The provider of THE reservoir as this problem's reader sees it."""
    plain = getattr(reservoir_of, "g9_plain", reservoir_of)  # a staged actor hands its own on

    def provider():
        return carried(factory, plain())

    provider.g9_plain = plain
    return provider


def return_off(factory):
    return _is(factory, "return", "off")


def arrivals(factory, afferents):
    """The return hook on what reaches the units: {unit id: [(time, weight)]}."""
    if not _is(factory, "return", "half"):
        return afferents
    return {uid: [(t, w / 2) for t, w in got] for uid, got in afferents.items()}


def sent(factory, answer, lesson):
    """The return hook on what a lesson sends: (the answer to send or None, the new store or None)."""
    if not _is(factory, "return", "shuffled"):
        return answer, None
    held, block = list(factory.get("path_held", ())), factory["path"]["block"]
    if len(held) < block:
        return None, [*held, answer]
    k = random.Random(f"g9.return:{factory['path']['seed']}:{lesson}").randrange(block)
    out, held[k] = held[k], answer
    return out, held


# ---- the arms, for `g9_arms` ----------------------------------------------------------------------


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
        model.W.shape[1] == N_IN and len(model.W) <= most,
        f"G9_{arm_id}_UNITS: {tuple(model.W.shape)} weights, at most {most} units of {N_IN} inputs",
    )
    w, b = model.W.cpu().double().tolist(), model.b.cpu().double().tolist()
    _refuse(
        _block(w, most), f"G9_{arm_id}_ZERO_ROW: a percept unit's weights are zero or not finite"
    )
    return {
        "w": w,
        "b": b,
        "ticks": int(model.T),
        "lam": float(model.lam),
        "v_th": float(model.v_th),
    }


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
            got = _permuted(texts, seed, name, draw)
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
        path = {"hook": "drive", "change": "rates", **percept_units(brain, arm_id, N_IN)}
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
        and np.array_equal(fork, encoder(path, own, brain.reservoir.n0)),
        f"G9_WEIGHTS_NOT_CARRIED: {len(changed)} of {units} encoder rows differ from the brain's",
    )
    norm = mean_row_norm(own[: brain.reservoir.n0])
    _refuse(
        np.allclose(row_norms(fork[:units]), norm), "G9_WEIGHTS_NORM: a carried row's norm is off"
    )
    return {"units": units, "row_norm": norm}


def _check_drive(brain, pid, kw, actor):
    """The units' rates tell texts apart, and under A3a the drive is mostly another text's."""
    factory, path = actor.factory, actor.factory["path"]
    texts = sorted({e[-1][0] for e in kw["teach_schedule"][0]})
    seen = {t: tuple(rates(path, t)) for t in texts}
    _refuse(
        len(set(seen.values())) > 1,
        "G9_RATES_BLIND: the percept units answer every taught text the same, so nothing is carried",
    )
    plain = copy.copy(actor)
    plain.factory = {k: v for k, v in factory.items() if k != "path"}
    _refuse(
        _lines(actor, kw) != _lines(plain, kw),
        "G9_DRIVE_UNCHANGED: the reader gets the same lines as with the text's own code",
    )
    row = {"units": len(path["w"]), "texts": len(texts), "distinct": len(set(seen.values()))}
    if path["change"] == "rates":
        return row
    label = {e[-1][0]: e[-1][2] for epoch in kw["teach_schedule"] for e in epoch}
    lessons = [(e[-1][0], n) for n, e in enumerate(e for ep in kw["teach_schedule"] for e in ep)]
    pairs = [(t, heard_text(factory, t, n)) for t, n in lessons[: actor.teaches]]
    same, chance = _kept(pairs, label)
    _refuse(
        abs(same - chance) <= CHANCE_SLACK, f"G9_A3A_LABELS: {same:.2f} kept, chance {chance:.2f}"
    )
    return {**row, "kept_label": same, "chance": chance}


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
    }.items()
}


# ---- self-check -----------------------------------------------------------------------------------


def main():
    """Cheap planted cases: no brain, no home."""
    removed = {"path": {"hook": "reservoir", "change": "removed"}}
    pool = types.SimpleNamespace(n=4)
    shuffled = {"path": {"hook": "return", "change": "shuffled", "seed": 0, "block": 2}}
    answers, out = list("abcdefgh"), []
    for i, a in enumerate(answers):
        got, held = sent(shuffled, a, i)
        shuffled = {**shuffled, "path_held": held}
        out.append(got)
    checks = [
        (
            "A1 reads units, not the pool",
            pool_read(removed, None, pool, None, [0.2, 0.0], "", None) == [1.0, 0.0, 0.0, 1.0],
        ),
        ("every answer is sent once or held", sorted(out[2:] + shuffled["path_held"]) == answers),
        (
            "no answer is sent at its own lesson",
            all(a != b for a, b in zip(out, answers, strict=True)),
        ),
        (
            "an unknown change refuses",
            check_path({"path": {"hook": "return", "change": "removed"}}),
        ),
        (
            "a zero weight row refuses",
            check_path({"path": {"hook": "weights", "change": "brain", "w": [[0.0] * N_IN]}}),
        ),
    ]
    for name, ok in checks:
        print(f"{'OK' if ok else 'FAIL'} {name}")
    return 0 if all(ok for _, ok in checks) else 1


if __name__ == "__main__":
    import sys

    sys.exit(main())
