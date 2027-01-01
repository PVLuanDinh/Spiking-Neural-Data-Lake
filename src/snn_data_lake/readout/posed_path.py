# distinct-from: instruments/g9_path_arms.py -- that names the G9 arms and checks them; this is the signal's changed path inside a posed read
"""One path of a posed read removed, shuffled or replaced: the hooks behind G9's path arms (prereg 2.1).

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
             shuffled       A4-shuf, A4's control: each lesson sends a random one of `block` stored
                            answers and stores its own in that place, so each answer is sent once, on
                            average `block` lessons late and sometimes much later. The first `block`
                            lessons only fill the store and send nothing. A pair read (`say.back`)
                            sends the first answer or its opposite, by the fixed mask of `turned`.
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

import itertools
import math
import random
import types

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


# ---- the bind row's check -------------------------------------------------------------------------


def _numbers(row, n):
    return type(row) is list and len(row) == n and all(type(v) is float for v in row)


def weight_block(w, most):
    """1 to `most` weight rows, each finite and not all zero."""
    return (
        type(w) is list
        and 1 <= len(w) <= most
        and all(_numbers(r, N_IN) and all(map(math.isfinite, r)) and any(r) for r in w)
    )


def epoch_texts(factory):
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
    if type(path) is not dict or path.get("change") not in HOOKS.get(str(path.get("hook")), ()):
        return "a known hook and change"
    fields = HOOKS[path["hook"]][path["change"]]
    if set(path) != {"hook", "change", *fields}:
        return "the change's own fields, no other"
    if any(type(path[k]) is not int for k in {"seed", "block", "units", "ticks"} & set(fields)):
        return "int fields"
    if min((path[k] for k in ("block", "units", "ticks") if k in fields), default=1) < 1:
        return "a block, unit count and tick count of at least one"
    if "w" in fields and not weight_block(path["w"], N_IN if path["hook"] == "drive" else 256):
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
        texts, reads = epoch_texts(factory), path["reads"]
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

    from snn_data_lake.readout.inseparable_problem import code as code_of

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


def permuted(texts, *key):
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
    texts = epoch_texts(factory)
    return permuted(texts, path["seed"], lesson // len(texts))[text]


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


def turned(factory, items):
    """A4-shuf's pair reads: which of a "back" problem's pairs send back the OPPOSITE of the brain's own
    first answer. For each second text, and in each of the two classes of first texts, one of the two
    first texts. Then no rule from (second text, answer sent) to an answer is right on more than 4 of
    the 8 pairs, whatever the first answers are: the main check below counts them all."""
    if not _is(factory, "return", "shuffled"):
        return frozenset()
    rng, groups = random.Random(f"g9.pairs:{factory['path']['seed']}"), {}
    for (u, v), flip in items:
        groups.setdefault((flip, u), []).append(((u, v), flip))
    return frozenset(rng.choice(sorted(pairs)) for _, pairs in sorted(groups.items()))


def ceiling(items, mask):
    """The most pairs any stateless second reader can get right under `mask`, over every reader and every
    set of first answers (0 or 1 each). A pair is right when both answers are."""
    best, firsts = 0, sorted({first for first, _ in items})
    asks = sorted({flip for _, flip in items})
    for said in itertools.product((0, 1), repeat=len(firsts)):
        first = dict(zip(firsts, said, strict=True))
        for table in itertools.product((0, 1), repeat=2 * len(asks)):
            right = 0
            for uv, flip in items:
                sent = first[uv] ^ ((uv, flip) in mask)
                reply = table[2 * asks.index(flip) + sent]
                right += first[uv] == uv[0] and reply == uv[0] ^ flip
            best = max(best, right)
    return best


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
    pairs = [((u, v), flip) for u in (0, 1) for v in (0, 1) for flip in (0, 1)]
    masks = [turned({"path": {**shuffled["path"], "seed": s}}, pairs) for s in range(16)]
    checks = [
        ("shuffled pair reads can't pass 4 of 8", {ceiling(pairs, m) for m in masks} == {4}),
        ("true pair reads can reach 8 of 8", ceiling(pairs, frozenset()) == 8),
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
