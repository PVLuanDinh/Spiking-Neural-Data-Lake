r"""G10 rung C composition family: CONSTRUCTION ONLY (criteria g10-composition-criterion-DRAFT-2026-12-06.md r3,
PR 28 b34ba991, sections 2, 2b and the generator pins).

A Q pairs two served `cap4` ids (a, b) of one world: each Q text is "ta tb" (a part-a item then a part-b item),
labelled with a NEW answer pair (never the parts' labels). Forms:

  AND     C1: NEW[1] iff both parts' answers are bit 1 (item form, "REUSES EARLIER GROWN UNITS (item form)").
  XOR     C2: NEW[a xor b]. Union CAPACITY by the (b) probe; served only with a linked-unit witness (not built).
  A_ONLY  leak red: the label is part a's answer, so part a alone solves Q (proof 3 must refuse it).

Witness units are ITEM units: one per part item, fitted by LP to fire (at window end) on every "t c" and "c t"
text of the part's context set and to stay silent at every step on the part's other items in context, on the
contexts alone and on filler-only text. Proofs per id (section 2): 1 fresh CAPACITY; 2 union SEPARABLE IN BAND
(band_margin); 3 drop-one CAPACITY; 4 no Q text taught in any part; 6 sham union CAPACITY and holding no part.
Proof 5 (planted read in a learner) belongs to the run, not to construction. NO CONSUMER (P3): nothing calls
this module but its tests; the dormancy row expires 2026-12-31 unless rung C's gates open.
"""

import functools
import itertools

from snn_data_lake.instruments import capacity_family as cf

NEW = ("INTEROCEPT", "MEMORY")  # Q's answer labels (criteria pin B2)
FAMILY = "cap4"
FORMS = {"AND": lambda x, y: int(x and y), "XOR": lambda x, y: x ^ y, "A_ONLY": lambda x, y: x}
C2_REFUSAL = "REFUSED: C2 needs a linked-unit witness (not built)"


def pairs(world):
    """The fixed Q pairs: consecutive served ids (i0, i10), (i20, i30), ... (generator pin 1)."""
    ids = cf.all_ids(FAMILY, world)
    return [(ids[i], ids[i + 1]) for i in range(0, len(ids) - 1, 2)]


def unpaired(world):
    """Served ids left out of every pair: used only as sham or distractor."""
    paired = {p for pr in pairs(world) for p in pr}
    return [p for p in cf.all_ids(FAMILY, world) if p not in paired]


def _partner(pid, world):
    for a, b in pairs(world):
        if pid in (a, b):
            return b if pid == a else a
    return None


def contexts(pid, world):
    """Texts of every served id of the world other than `pid` and its partner (36 for a paired id)."""
    skip = {pid, _partner(pid, world)}
    return [t for o in cf.all_ids(FAMILY, world) if o not in skip for t, _ in cf.items(o)]


def part_texts(pid, world, ctx=None):
    """{item text: ["t c" and "c t" for every context c]}: the texts an item unit fires on."""
    ctx = contexts(pid, world) if ctx is None else ctx
    return {t: [f"{t} {c}" for c in ctx] + [f"{c} {t}" for c in ctx] for t, _ in cf.items(pid)}


def _silent(pid, world, item):
    texts = part_texts(pid, world)
    return (
        [x for t, xs in texts.items() if t != item for x in xs] + list(contexts(pid, world)) + [""]
    )


def item_units(learner, pid, world, base):
    """(units, report): one LP item unit per part item, ids base, base+1, ...; units None if any LP fails."""
    import numpy as np
    from scipy.optimize import linprog

    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.growth.grown_code import _psp as psp
    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.readout.interaction_learning import text_features

    n, tau, window = learner.n_in, learner.tau, gc.TRAIN["window"]

    def kernel(text, s):
        return [psp(s - r, tau) for r in learner.encode(text_features(text, n))]

    units, margins = [], []
    for j, (item, fire) in enumerate(part_texts(pid, world).items()):
        rows = [[-v for v in kernel(t, window)] + [1.0, 1.0] for t in fire]
        rows += [
            kernel(o, s) + [-1.0, 1.0]
            for o in _silent(pid, world, item)
            for s in range(1, window + 1)
        ]
        res = linprog(
            [0.0] * (n + 1) + [-1.0],
            A_ub=np.array(rows),
            b_ub=np.zeros(len(rows)),
            bounds=[(-1.0, 1.0)] * n + [(None, None), (0.0, 1.0)],
            method="highs",
        )
        if res.status != 0 or res.x[-1] <= 1e-9:
            return None, {"part": pid, "item": item, "why": f"LP status {res.status}"}
        margins.append(float(res.x[-1]))
        w = tuple(float(v) for v in res.x[:n])
        units.append(
            GrownUnit(base + j, w, float(res.x[n]), window, 1, (0.0,) * len(learner.responses))
        )
    return tuple(units), {"part": pid, "units": len(units), "min_margin": min(margins)}


def check_item_units(learner, pid, world, units):
    """Exact read: unit j fires on every text of item j and is silent on that item's silent set."""
    from snn_data_lake.growth.grown_code import latency
    from snn_data_lake.readout.interaction_learning import text_features

    def fires(u, text):
        return (
            latency(u, list(learner.encode(text_features(text, learner.n_in))), learner.tau)
            is not None
        )

    for u, (item, fire) in zip(units, part_texts(pid, world).items(), strict=True):
        if not all(fires(u, t) for t in fire) or any(
            fires(u, o) for o in _silent(pid, world, item)
        ):
            return False
    return True


def q_items(a, b, form):
    """[(text "ta tb", NEW label)] over the 16 item pairs."""
    from snn_data_lake.readout import problem_generator as pg

    f = FORMS[form]
    return [
        (f"{ta} {tb}", NEW[f(pg.LABELS.index(ya), pg.LABELS.index(yb))])
        for (ta, ya), (tb, yb) in itertools.product(cf.items(a), cf.items(b))
    ]


def lookup_ok(a, b, world, contexts_a=None):
    """Proof 4: no Q text is a text any part was taught or fitted on (exact text check)."""
    taught = {t for p in (a, b) for t, _ in cf.items(p)}
    taught |= {x for xs in part_texts(a, world, contexts_a).values() for x in xs}
    taught |= {x for xs in part_texts(b, world).values() for x in xs}
    return not any(t in taught for t, _ in q_items(a, b, "AND"))


def read(learner, units, q):
    """The certificate on Q with `units` carried (none = the fresh read); band_margin on every carried read."""
    from snn_data_lake.growth import capacity_certificate as cc

    s = cc._detached_copy(learner)
    s._g9_context = None
    units = tuple(sorted(units, key=lambda u: u.unit_id))
    if units:
        cf._port(s, units)
        s._g9_context["out_eligible"] = [[lab in NEW for lab in s.responses] for _ in units]
    texts, labs = [t for t, _ in q], [y for _, y in q]
    d = cc.diagnose(
        s,
        texts,
        labs,
        units=units,
        taught=(texts, labs) if units else None,
        band_margin=bool(units),
    )
    log = d.log or {}
    band = log.get("band_margin")
    in_band = band.get("separable") if isinstance(band, dict) and band.get("usable") else None
    return {"kind": d.kind, "box_contact": log.get("box_contact"), "in_band": in_band, "band": band}


@functools.cache
def _units(pid, world):
    units, report = item_units(
        cf.incumbent(), pid, world, base=1000 * (1 + cf.all_ids(FAMILY, world).index(pid))
    )
    if units is None or not check_item_units(cf.incumbent(), pid, world, units):
        return None, report
    return units, report


def verdict(form, fresh, union, drop, sham, lookup):
    """Refusal order: proof 1, proof 4, proof 6, proof 3, C2 (no linked witness), proof 2 in band."""
    if fresh["kind"] != "CAPACITY":
        return f"REFUSED: proof 1 (fresh reads {fresh['kind']})"
    if not lookup:
        return "REFUSED: proof 4 (a Q text was taught in a part)"
    if sham.get("holds_part") or sham["kind"] != "CAPACITY":
        return (
            "REFUSED: proof 6 (sham holds a part)"
            if sham.get("holds_part")
            else f"REFUSED: proof 6 ({sham['kind']})"
        )
    bad = [p for p, r in drop.items() if r["kind"] != "CAPACITY"]
    if bad:
        return f"REFUSED: proof 3 (dropping {bad[0]} reads {drop[bad[0]]['kind']})"
    if form == "XOR":
        return C2_REFUSAL
    if union["kind"] != "SEPARABLE":
        return f"REFUSED: proof 2 (union reads {union['kind']})"
    if union.get("in_band") is None:
        return "REFUSED: proof 2 (no band read)"
    if union["in_band"] is not True:
        return "REFUSED: proof 2 (SEPARABLE only with box-sized outputs)"
    return "SERVED"


def proofs(learner, a, b, form, world, sham=None):
    """Proofs 1-4 and 6 for Q = (a, b, form); planted item units come from the incumbent (construction)."""
    q = q_items(a, b, form)
    ua, ub = _units(a, world)[0], _units(b, world)[0]
    if ua is None or ub is None:
        return {"verdict": "REFUSED: no item witness for a part"}
    if sham is None:
        rest = [p for pr in pairs(world) if a not in pr for p in pr]
        sham = (unpaired(world)[0], rest[0])
    us = [_units(p, world)[0] for p in sham]
    s_read = read(learner, [u for x in us if x for u in x], q)
    s_read.update(ids=list(sham), holds_part=bool({a, b} & set(sham)))
    out = {
        "fresh": read(learner, (), q),
        "union": read(learner, ua + ub, q),
        "drop": {a: read(learner, ub, q), b: read(learner, ua, q)},
        "sham": s_read,
        "lookup_ok": lookup_ok(a, b, world),
    }
    out["verdict"] = verdict(
        form, out["fresh"], out["union"], out["drop"], out["sham"], out["lookup_ok"]
    )
    return out


def real_unit_proof(learner, units, q):
    """Proof 2 on CARRIED's real units (generator pin 2): in band or 'carried units not reusable'."""
    r = read(learner, units, q)
    ok = r["kind"] == "SEPARABLE" and r["in_band"] is True
    return dict(r, label=None if ok else "carried units not reusable")


def selfcheck():
    for world in (0, 1):
        assert len(pairs(world)) == 5 and len(unpaired(world)) == 1
        a, b = pairs(world)[0]
        assert len(contexts(a, world)) == 36 and lookup_ok(a, b, world)
        assert len(q_items(a, b, "AND")) == 16
    assert verdict(
        "XOR", *[{"kind": "CAPACITY"}] * 2, {"x": {"kind": "CAPACITY"}}, {"kind": "CAPACITY"}, True
    ) == (C2_REFUSAL)
    print("composition_family self-check OK")


if __name__ == "__main__":
    selfcheck()
