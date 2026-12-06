r"""G10 capacity family (`cap4r`, `cap4`): CONSTRUCTION ONLY (contract g10-capacity-family-contract-DRAFT-2026-12-06.md,
r3 frozen, dated amendment 1).

A problem has four words, `a`, `b` (labelled positions) and `c`, `d` (context positions), and four items placed
XOR: `a c` -> bit 0, `a d` -> bit 1, `b c` -> bit 1, `b d` -> bit 0 (bit 0 GREET, bit 1 GOAL, as v1). No word
decides the label alone. Every served id is PROVEN on the incumbent's real encoder:

  proof    capacity_certificate.diagnose returns CAPACITY: no two items share a code, and a Farkas witness on
           the frozen rank lift passes the certificate's exact rational check. The lift is weight-free, so no
           readout setting of the frozen code solves the problem.
  witness  at most k grown units (k = the batch size read from code), one per item the fresh incumbent reads
           wrong, built by the row-3 PC LP (`g10_shared_weights.pc_units`) with planted outputs: installed in
           the port's row format, every item reads right through the real reader, and every unit is silent at
           every step on every text of every OTHER served id of the world and on filler-only text.

Draw (pinned, contract section 3): a world's codes come from a string-keyed stream. `cap4` cuts fresh codes,
no code shared. `cap4r`: problem 0 takes 4 new codes; every later problem takes 2 new codes (labelled
positions) and 2 reused codes (context positions) from the codes in exactly one earlier problem; a code is in
at most two problems. A candidate that fails the proof or the witness is not served: the first-fit search draws
the next candidate, and the refusal is recorded. An id whose witness fails the end check against every other
served id is refused at the end; the other indices keep their content.

  id   gen.<cap4r|cap4>.v1.w<world>.i<10 x position>    TRAIN only: any other slot is refused.

OUT OF THE REGISTERED SET (A+B, Dec 6): `readout/problem_generator` does not parse these ids, no registered
digest entry exists, `scoreable` refuses every id, and NO learner is taught on them until G2's author's dated
line is on PR 19. NO CONSUMER (P3): nothing calls this module but its self-check and tests; the dormancy row
expires 2026-12-31 unless the rung's gates open.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.capacity_family

Deterministic; ASCII-only prints; builds no Brain, touches no lake.
"""

import functools
import hashlib
import json
import random
import re

from snn_data_lake.readout import problem_generator as pg

VERSION = "v1"
FAMILIES = ("cap4r", "cap4")
MAX_WORLD, MAX_INDEX = 999, 999
MAX_TRIES = 50  # consecutive refused candidates that end a world's first-fit search
PROOF_SEED = 11  # the incumbent whose encoder the proofs read; the keys do not depend on it (red)
_ID = re.compile(r"gen\.(cap4r|cap4)\.v1\.w(0|[1-9]\d{0,2})\.i(0|[1-9]\d{0,2})")
_XOR = ((0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0))  # (labelled index, context index, label bit)


class Refused(ValueError):
    """An id the family will not serve."""


def stream_key(family, world):
    """The draw stream's key: a STRING, so it can never equal an integer run seed. The board is not in git,
    so no list check is possible here; a string key cannot collide with a registered integer seed."""
    return f"gen.{VERSION}.{family}.w{int(world)}"


def _stream(key):
    if type(key) is not str:
        raise Refused(f"the draw stream must be string-keyed, got {type(key).__name__}")
    return random.Random(key)


@functools.cache
def incumbent():
    from snn_data_lake.readout import taught_problems as tp

    return tp.canonical_incumbent(PROOF_SEED)


def k_bound():
    from snn_data_lake.instruments import g10_shared_weights as sw

    return sw.EXTRA_K


def quad_items(quad):
    """[(text, label name)] of a problem given as its four buckets (a, b, c, d)."""
    vocab = pg.vocabulary()
    a, b, c, d = (vocab[x] for x in quad)
    lab, ctx = (a, b), (c, d)
    return [(f"{lab[i]} {ctx[j]}", pg.LABELS[y]) for i, j, y in _XOR]


def proof(learner, items):
    """True when the certificate says CAPACITY (exactly checked) on the frozen code."""
    from snn_data_lake.growth import capacity_certificate as cc

    texts, labels = [t for t, _ in items], [y for _, y in items]
    return cc.diagnose(learner, texts, labels).kind == "CAPACITY"


def _port(learner, units):
    """The grown port in ArmLearner's row format, written on a scratch copy (a proof, not an admission)."""
    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.readout.posed_problem import unit_rows

    units = tuple(sorted(units, key=lambda u: u.unit_id))
    learner._g9_context = {
        "problem_id": "witness",
        "units": unit_rows(units),
        "afferents": [[u.unit_id, []] for u in units],
        "t_post_g": float(gc.T_POST_G),
        "out_eligible": [[False] * len(learner.responses) for _ in units],
    }


def witness(learner, items, others):
    """(units, report): the row-3 PC units for the items the incumbent reads wrong, silent on `others`
    (texts) and filler, with planted outputs; None when an LP is infeasible or k is exceeded."""
    from dataclasses import replace

    from snn_data_lake.growth.capacity_certificate import _detached_copy
    from snn_data_lake.instruments import g10_shared_weights as sw

    scratch = _detached_copy(learner)
    scratch._g9_context = None
    found, report = sw.pc_units(scratch, "witness", None, 0, list(others), texts=items)
    if found is None:
        return (None, report) if report.get("wrong") else ((), dict(report, units=0))
    if len(found) > k_bound():
        return None, dict(report, why=f"{len(found)} units exceed k = {k_bound()}")
    planted = []
    for unit, target, y in found:
        _port(scratch, planted)
        out = sw._plant_outputs(scratch, unit, target, y)
        if out is None:
            return None, dict(report, why="no planted outputs correct a target")
        planted.append(replace(unit, out=out))
    return tuple(planted), dict(report, units=len(planted))


def check_witness(learner, items, units, others):
    """The witness's exact read: with the units installed every item reads right through the real reader,
    and every unit is silent at every step on every text in `others` and on filler-only text."""
    from snn_data_lake.growth.capacity_certificate import _detached_copy
    from snn_data_lake.growth.grown_code import latency
    from snn_data_lake.readout.interaction_learning import text_features

    scratch = _detached_copy(learner)
    _port(scratch, units)
    if any(scratch.route_text(t) != y for t, y in items):
        return False
    for text in [*others, ""]:
        code = list(scratch.encode(text_features(text, scratch.n_in)))
        if any(latency(u, code, scratch.tau) is not None for u in units):
            return False
    return True


def check_draw(family, problems):
    """Draw-rule violations of a world's problem list (each a tuple of four buckets)."""
    bad, seen = [], {}
    for p, quad in enumerate(problems):
        if len(set(quad)) != 4 or min(quad) < pg.MIN_BUCKET or max(quad) >= pg.N_IN:
            bad.append((p, "four distinct buckets at or above 8"))
        new = [x for x in quad if x not in seen]
        reused = [x for x in quad if x in seen]
        if family == "cap4" and reused:
            bad.append((p, "cap4 shares no code"))
        if family == "cap4r" and p > 0:
            if set(quad[:2]) != set(new) or set(quad[2:]) != set(reused):
                bad.append((p, "two new labelled codes and two reused context codes"))
            if any(seen[x] != 1 for x in reused):
                bad.append((p, "a reused code must be in exactly one earlier problem"))
        for x in quad:
            seen[x] = seen.get(x, 0) + 1
    if any(v > 2 for v in seen.values()):
        bad.append((None, "a code is in at most two problems"))
    return bad


def check_texts(problems):
    """A repeated code pair (the same text under two ids) is a violation."""
    pairs, bad = {}, []
    for p, (a, b, c, d) in enumerate(problems):
        for pair in ((a, c), (a, d), (b, c), (b, d)):
            if pair in pairs:
                bad.append((pairs[pair], p, pair))
            pairs.setdefault(pair, p)
    return bad


def _candidates(family, world):
    """The first-fit candidate stream: yields (quad, accept) where accept(ok) commits the draw state."""
    rng = _stream(stream_key(family, world))
    unused = rng.sample(range(pg.MIN_BUCKET, pg.N_IN), pg.N_CODES)
    pool, first = [], True
    while True:
        if first or family == "cap4":
            if len(unused) < 4:
                return
            quad = tuple(rng.sample(unused, 4))
            new = list(quad)
        else:
            if len(unused) < 2 or len(pool) < 2:
                return
            new = rng.sample(unused, 2)
            quad = (*new, *rng.sample(sorted(pool), 2))
        ok = yield quad
        if ok:
            for x in new:
                unused.remove(x)
            if family == "cap4r":
                pool = sorted((set(pool) - set(quad[2:])) | set(new)) if not first else list(quad)
            first = False


@functools.cache
def layout(family, world):
    """{problems, refused, end_refused}: the world's served problems in index order (end-refused ones as
    None), every refused candidate with its reason, and the indices refused by the end check."""
    if family not in FAMILIES:
        raise Refused(f"unknown capacity family {family!r}")
    learner, problems, refused, misses = incumbent(), [], [], 0
    gen = _candidates(family, world)
    quad = next(gen, None)
    while quad is not None and misses < MAX_TRIES:
        items = quad_items(quad)
        held = [t for q in problems for t, _ in quad_items(q)]
        why = None
        if check_texts([*problems, quad]):
            why = "repeated pair"
        elif not proof(learner, items):
            why = "proof"
        else:
            units, _ = witness(learner, items, held)
            if units is None or not check_witness(learner, items, units, held):
                why = "witness"
        if why:
            refused.append((quad, why))
            misses += 1
        else:
            problems.append(quad)
            misses = 0
        try:
            quad = gen.send(why is None)
        except StopIteration:
            quad = None
    end = []
    for p, quad in enumerate(problems):
        items = quad_items(quad)
        others = [t for q in problems if q != quad for t, _ in quad_items(q)]
        units, _ = witness(learner, items, others)
        if units is None or not check_witness(learner, items, units, others):
            end.append(p)
    served = [None if p in end else q for p, q in enumerate(problems)]
    return {"problems": tuple(served), "refused": tuple(refused), "end_refused": tuple(end)}


def parse(pid):
    """(family, world, position) of a served id; anything else is refused."""
    m = _ID.fullmatch(pid) if isinstance(pid, str) else None
    if m is None:
        raise Refused(f"{pid!r} is not a canonical capacity id")
    family, world, index = m.group(1), int(m.group(2)), int(m.group(3))
    position, slot = divmod(index, 10)
    if slot != 0:
        raise Refused(f"{pid}: the capacity family has TRAIN problems only (slot 0)")
    problems = layout(family, world)["problems"]
    if position >= len(problems) or problems[position] is None:
        raise Refused(f"{pid}: not a served id")
    return family, world, position


def all_ids(family, world):
    problems = layout(family, world)["problems"]
    return [f"gen.{family}.{VERSION}.w{world}.i{10 * p}" for p, q in enumerate(problems) if q]


def quad(pid):
    family, world, position = parse(pid)
    return layout(family, world)["problems"][position]


def items(pid):
    return quad_items(quad(pid))


def scoreable(pid):
    """Every capacity id is refused for scoring until G2's author's dated line moves it into the set."""
    raise Refused(
        f"{pid}: the capacity family is outside the registered set (no score, no learner)"
    )


def digest(family, world, learner=None):
    """sha256 over the served ids, their items and labels, and the encoder's keys of every text (so an
    encoder or text_features change moves it), with the version and the stream key."""
    from snn_data_lake.growth import capacity_certificate as cc

    learner = learner or incumbent()
    rows = []
    for pid in all_ids(family, world):
        its = items(pid)
        keys = cc.current_keys(learner, [t for t, _ in its])
        rows.append([pid, its, [list(map(list, k)) for k in keys]])
    blob = json.dumps([VERSION, stream_key(family, world), rows], sort_keys=True)
    return hashlib.sha256(blob.encode("ascii")).hexdigest()


def _kind(d):
    if d.kind == "UNRESOLVED" and (d.log or {}).get("proof"):
        return "NOT SEPARABLE UNDER PROTECTION"
    return d.kind


def masked_reading(learner, items):
    """Contract 3e, pin 2: the certificate on the carried learner (protected: its held lines stay held), then
    on a copy with ONLY the grown port removed (every mask kept). transfer = fresh proof CAPACITY, carried
    SEPARABLE, masked CAPACITY; instrument fault = carried SEPARABLE and masked still SEPARABLE; carried
    UNRESOLVED without a proof = NOT MEASURABLE (on a stack-ON learner until the stack-ON carried certificate
    exists). Both reads are on copies: the learner is never changed."""
    from snn_data_lake.growth import capacity_certificate as cc
    from snn_data_lake.readout.posed_problem import units_from_rows

    texts, labels = [t for t, _ in items], [y for _, y in items]
    fresh = "CAPACITY" if proof(incumbent(), items) else "NOT CAPACITY"
    carried_copy = cc._detached_copy(learner)
    ctx = carried_copy._g9_context
    units = tuple(units_from_rows(ctx["units"], len(learner.responses))) if ctx else ()
    if units:
        carried = _kind(
            cc.diagnose(carried_copy, texts, labels, units=units, taught=(texts, labels))
        )
    else:
        carried = _kind(cc.diagnose(carried_copy, texts, labels))
    masked_copy = cc._detached_copy(learner)
    masked_copy._g9_context = None
    masked = _kind(cc.diagnose(masked_copy, texts, labels))
    label = "no transfer"
    if carried == "UNRESOLVED":  # no proof either way: never the silent 0 (A+B Dec 6 01:33Z)
        label = "NOT MEASURABLE (stack ON)" if learner.stack is not None else "NOT MEASURABLE"
    elif fresh == "CAPACITY" and carried == "SEPARABLE":
        label = "transfer" if masked == "CAPACITY" else "instrument fault"
    return {"fresh": fresh, "carried": carried, "masked": masked, "label": label}


BANDS = tuple((lo, min(lo + 11, pg.N_IN)) for lo in range(pg.MIN_BUCKET, pg.N_IN, 11))


def distribution(family, world):
    """{served, refused}: code appearances per band of BANDS (A+B Dec 6: printed side by side, so a
    refusal pattern tied to where codes sit in the rank code is visible)."""
    lay = layout(family, world)

    def bands(quads):
        return [sum(lo <= c < hi for q in quads for c in q) for lo, hi in BANDS]

    return {
        "served": bands([q for q in lay["problems"] if q]),
        "refused": bands([q for q, _ in lay["refused"]]),
    }


def self_check(worlds=(0, 1)):
    """Per world and family: served, refused (by reason) and end-refused counts; every served id's proof and
    witness re-read against every other served id; the draw and text rules. Printed, never typed."""
    learner = incumbent()
    for family in FAMILIES:
        for world in worlds:
            lay = layout(family, world)
            served = [q for q in lay["problems"] if q]
            assert not check_draw(family, [q for q in lay["problems"] if q]), family
            assert not check_texts(served), family
            for q in served:
                others = [t for o in served if o != q for t, _ in quad_items(o)]
                units, _ = witness(learner, quad_items(q), others)
                assert proof(learner, quad_items(q)) and units is not None
                assert check_witness(learner, quad_items(q), units, others)
            reasons = {}
            for _q, why in lay["refused"]:
                reasons[why] = reasons.get(why, 0) + 1
            print(
                f"{family} w{world}: served {len(served)}, refused {len(lay['refused'])} {reasons}, "
                f"end-refused {len(lay['end_refused'])}, digest {digest(family, world)[:12]}"
            )
            dist = distribution(family, world)
            print(f"  code bands {BANDS}: served {dist['served']}, refused {dist['refused']}")
    print(
        "capacity_family self-check OK (construction only; out of the registered set; no learner taught)"
    )


if __name__ == "__main__":
    self_check()
