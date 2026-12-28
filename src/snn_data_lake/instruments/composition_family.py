r"""G10 rung C composition family: CONSTRUCTION ONLY (criteria g10-composition-criterion-DRAFT-2026-12-06.md r3,
PR 28 b34ba991, sections 2, 2b and the generator pins).

A Q pairs two served `cap4` ids (a, b) of one world: each Q text is "ta tb" (a part-a item then a part-b item),
labelled with a NEW answer pair (never the parts' labels). Forms:

  AND     C1: NEW[1] iff both parts' answers are bit 1 (item form, "REUSES EARLIER GROWN UNITS (item form)").
  XOR     C2: NEW[a xor b]. Union CAPACITY by the (b) probe; served only with a linked-unit witness (not built).
  A_ONLY  leak red: the label is part a's answer, so part a alone solves Q (proof 3 must refuse it).
  B_ONLY  the same with part b (part last), the part whose units carry on the refused branch.

Witness units are ITEM units: one per part item, fitted by LP to fire (at window end) on every "t c" and "c t"
text of the part's context set and to stay silent at every step on the part's other items in context, on the
contexts alone and on filler-only text. Proofs per id (section 2): 1 fresh CAPACITY; 2 union SEPARABLE IN BAND
(band_margin); 3 drop-one CAPACITY; 4 no Q text taught in any part; 6 sham union CAPACITY and holding no part.
Proof 5 (planted read in a learner) belongs to the run, not to construction. NO CONSUMER (P3): nothing calls
this module but its tests; its dormancy row's expiry is tasks.md T147 (rung C composition reader, renewed
2026-12-21; target 2027-01-31, prose only).
"""

import functools
import itertools

from snn_data_lake.instruments import capacity_family as cf

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
#: 2026-12-15, landing batch PR 89: declared for PR 86 (the DELTA build), which added these two and
#: left them UNDETERMINABLE here.
GRADIENT_CLAIM = {
    "fit_contexts": (
        "NOT_A_RULE",
        "D1's fit-set selection: r3's w0 contexts plus the first W1_TAKE word-disjoint texts of the "
        "other world, refused when too few exist or check_fit fails. It carries the learn verb "
        "'fit' in its name only; it returns a list of texts, reads no error signal and moves no "
        "weight (the LP fit that uses this set is item_units')",
    ),
    "check_fit": (
        "NOT_A_RULE",
        "D1's exact checks on a fit set: a boolean that no fit text holds a partner word or is a "
        "partner or Q text. It carries the learn verb 'fit' in its name only; it reads strings and "
        "moves no weight",
    ),
}

NEW = ("INTEROCEPT", "MEMORY")  # Q's answer labels (criteria pin B2)
FAMILY = "cap4"
FORMS = {
    "AND": lambda x, y: int(x and y),
    "XOR": lambda x, y: x ^ y,
    "A_ONLY": lambda x, y: x,
    "B_ONLY": lambda x, y: y,  # leak red on the part that carries (part last), refused branch
}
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


def _silent(pid, world, item, ctx=None):
    ctx = contexts(pid, world) if ctx is None else ctx
    texts = part_texts(pid, world, ctx)
    return [x for t, xs in texts.items() if t != item for x in xs] + list(ctx) + [""]


def item_units(learner, pid, world, base, ctx=None):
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
    for j, (item, fire) in enumerate(part_texts(pid, world, ctx).items()):
        rows = [[-v for v in kernel(t, window)] + [1.0, 1.0] for t in fire]
        rows += [
            kernel(o, s) + [-1.0, 1.0]
            for o in _silent(pid, world, item, ctx)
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


def check_item_units(learner, pid, world, units, ctx=None):
    """Exact read: unit j fires on every text of item j and is silent on that item's silent set."""
    from snn_data_lake.growth.grown_code import latency
    from snn_data_lake.readout.interaction_learning import text_features

    def fires(u, text):
        return (
            latency(u, list(learner.encode(text_features(text, learner.n_in))), learner.tau)
            is not None
        )

    for u, (item, fire) in zip(units, part_texts(pid, world, ctx).items(), strict=True):
        if not all(fires(u, t) for t in fire) or any(
            fires(u, o) for o in _silent(pid, world, item, ctx)
        ):
            return False
    return True


def q_items(a, b, form):
    """[(text "ta tb", NEW label)] over the 16 item pairs."""
    from snn_data_lake.readout import problem_generator_pure as pg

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


# ---- dated amendment 1: DELTA (PR 28 ad0560ca, D4 8e803db9), A+B 20:00-20:05Z -----------------------
W1_TAKE = 28  # w1 texts per part sharing no word with the part or its partner (29-30 exist for every part)
M_PAIRS = 3  # D4: pairs in band needed for the item form to proceed
DELTA_FINDING = "part units do not carry to unseen contexts at this fit, under the frozen code"
FALLBACK_C = "(c) two-read: COMBINES EARLIER ANSWERS (parts presented separately)"


def _words(pid):
    return {w for t, _ in cf.items(pid) for w in t.split()}


def _ordered(pid, world):
    """(a, b) of pid's pair in Q order (a = part first)."""
    return next(pr for pr in pairs(world) if pid in pr)


def fit_contexts(pid, world=0):
    """D1: r3's w0 contexts, then the first W1_TAKE served cap4 texts of the other world sharing no word with
    pid or its partner. Refused when fewer exist or the exact checks fail."""
    banned = _words(pid) | _words(_partner(pid, world))
    other = [t for o in cf.all_ids(FAMILY, 1 - world) for t, _ in cf.items(o)]
    w1 = [t for t in other if not banned & set(t.split())]
    if len(w1) < W1_TAKE:
        raise ValueError(f"{pid}: only {len(w1)} word-disjoint texts in world {1 - world}")
    ctx = contexts(pid, world) + w1[:W1_TAKE]
    if not check_fit(pid, world, ctx):
        raise ValueError(f"{pid}: fit set fails the exact checks")
    return ctx


def check_fit(pid, world, ctx):
    """D1's exact checks: no fit text (context or composed) holds a partner word or is a partner or Q text."""
    partner = _partner(pid, world)
    a, b = _ordered(pid, world)
    forbidden = {t for t, _ in cf.items(partner)} | {t for t, _ in q_items(a, b, "AND")}
    banned = _words(partner)
    texts = list(ctx) + [x for xs in part_texts(pid, world, ctx).values() for x in xs]
    return not any(banned & set(t.split()) or t in forbidden for t in texts)


def _held_out_unit(learner, unit, item, first, others, partner_items):
    from snn_data_lake.growth.grown_code import latency
    from snn_data_lake.readout.interaction_learning import text_features

    def fires(text):
        code = list(learner.encode(text_features(text, learner.n_in)))
        return latency(unit, code, learner.tau) is not None

    def at(t, r):
        return f"{t} {r}" if first else f"{r} {t}"

    fire = [at(item, r) for r in partner_items]
    silent = [at(o, r) for o in others for r in partner_items] + list(partner_items)
    return {
        "unit_id": unit.unit_id,
        "item": item,
        "position": "first" if first else "last",
        "fire": f"{sum(map(fires, fire))}/{len(fire)}",
        "silent": f"{sum(not fires(x) for x in silent)}/{len(silent)}",
    }


def _sham_ids(a, world):
    rest = [p for pr in pairs(world) if a not in pr for p in pr]
    return (unpaired(world)[0], rest[0])


def held_out(learner, a, b, world=0):
    """D2 for one pair: DELTA-fitted item units, per-unit held-out counts (report only), and the union
    certificate with band plus proofs 1, 3, 4, 6 as r3. The verdict decides (D4)."""
    fitted = {}
    for k, p in enumerate((a, b, *_sham_ids(a, world))):
        # the unpaired sham id has no partner to exclude: r3's contexts (every other served id)
        ctx = fit_contexts(p, world) if _partner(p, world) else contexts(p, world)
        units, report = item_units(learner, p, world, base=1000 * (k + 1), ctx=ctx)
        if units is None or not check_item_units(learner, p, world, units, ctx):
            return {
                "pair": [a, b],
                "verdict": f"REFUSED: no DELTA item witness for {p}",
                "report": report,
            }
        fitted[p] = units
    per_unit = []
    for p, r, first in ((a, b, True), (b, a, False)):
        its = [t for t, _ in cf.items(p)]
        r_items = [t for t, _ in cf.items(r)]
        for u, t in zip(fitted[p], its, strict=True):
            others = [o for o in its if o != t]
            per_unit.append(_held_out_unit(learner, u, t, first, others, r_items))
    q = q_items(a, b, "AND")
    sham = _sham_ids(a, world)
    s_read = read(learner, [u for p in sham for u in fitted[p]], q)
    s_read.update(ids=list(sham), holds_part=bool({a, b} & set(sham)))
    out = {
        "pair": [a, b],
        "per_unit": per_unit,
        "fresh": read(learner, (), q),
        "union": read(learner, fitted[a] + fitted[b], q),
        "drop": {a: read(learner, fitted[b], q), b: read(learner, fitted[a], q)},
        "sham": s_read,
        "lookup_ok": all(check_fit(p, world, fit_contexts(p, world)) for p in (a, b)),
    }
    out["verdict"] = verdict(
        "AND", out["fresh"], out["union"], out["drop"], out["sham"], out["lookup_ok"]
    )
    return out


def family_reading(rows, m=M_PAIRS):
    """D4: the item form proceeds only when at least m pairs read SERVED; only passing pairs are served."""
    passing = [r["pair"] for r in rows if r["verdict"] == "SERVED"]
    out = {"k_of_5": f"{len(passing)} of {len(rows)}", "proceeds": len(passing) >= m, "m": m}
    if out["proceeds"]:
        return dict(out, served=passing, label="REUSES EARLIER GROWN UNITS (item form)")
    return dict(
        out, served=[], passing_reported=passing, finding=DELTA_FINDING, fallback=FALLBACK_C
    )


def run_held_out(path, world=0):
    """Run D2 ONCE on every pair of `world` and write the rows + the family reading; refuses if `path` exists."""
    import json
    import pathlib

    target = pathlib.Path(path)
    if target.exists():
        raise FileExistsError(f"{path} exists: the held-out check runs once")
    rows = [held_out(cf.incumbent(), a, b, world) for a, b in pairs(world)]
    doc = {"rows": rows, "family": family_reading(rows)}
    target.write_text(
        json.dumps(doc, indent=1, sort_keys=True, default=str) + "\n", encoding="ascii"
    )
    return doc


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
    import sys

    if sys.argv[1:2] == ["heldout"]:  # heldout OUT
        print(run_held_out(sys.argv[2])["family"])
    else:
        selfcheck()
