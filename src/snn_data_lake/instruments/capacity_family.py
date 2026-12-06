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

ONE MECHANISM (G2's author's item 1; A+B Dec 6 01:39Z): the draw stream, the XOR items and the id grammar live
in readout/problem_generator.py; this module keeps only the refusing (proof and witness) and GENERATES the
committed served table readout/capacity_table.json (`--write-table`), which readout resolves from; `check_table`
rebuilds it byte for byte. OUT OF THE REGISTERED SET: `scoreable` refuses every id and NO learner is taught on
them until G2's author's dated line is on PR 19. NO CONSUMER (P3): nothing calls this module but its
self-check and tests; the dormancy row expires 2026-12-31 unless the rung's gates open.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.capacity_family

Deterministic; ASCII-only prints; builds no Brain, touches no lake.
"""

import collections
import functools
import hashlib
import itertools
import json

from snn_data_lake.readout import problem_generator as pg

VERSION = pg.VERSION
FAMILIES = pg.CAPACITY
WORLDS = (0, 1)  # the committed worlds; a new world is a dated commit before use
SEEDS = (0, 1)  # the seeds `record` digests every split at
MAX_TRIES = 50  # consecutive refused candidates that end a world's first-fit search
PROOF_SEED = 11  # the incumbent whose encoder the proofs read; the keys do not depend on it (red)


Refused = pg.Refused


stream_key = (
    pg.cap_stream_key
)  # the draw stream, grammar and items live in readout/ (one mechanism)
_stream = pg.cap_stream


@functools.cache
def incumbent():
    from snn_data_lake.readout import taught_problems as tp

    return tp.canonical_incumbent(PROOF_SEED)


def k_bound():
    from snn_data_lake.instruments import g10_shared_weights as sw

    return sw.EXTRA_K


def quad_items(quad):
    """[(text, label name)] of a problem given as its four buckets (a, b, c, d): readout's XOR items."""
    return [(pg.text(it), pg.label(it)) for it in pg.cap_items(quad)]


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


# ---- the smallest-k search (A, 2026-12-06; owed before the judged rung's pre-registration) --------------
# Construction only: the untaught incumbent's frozen code, no learner taught, no seed read. A unit "fires on
# S" (S a set of the problem's four items) and adds one grown key per item, in the certificate's own lift form
# ("g", j, 1) when it fires and ("g", j, None) when silent. This SIMPLIFIES a grown unit: a real unit's
# temporal window gives item-dependent latencies, which can only add separating power, so k* here is an upper
# bound on what latency-varying units need. A set S is in the pool when one threshold unit can pick it out:
# S against its complement (and against every `silent` text) is separable on the frozen lift, which bounds
# every PSP kernel and weight setting from above (the certificate's soundness note).


def pool_of(item_keys, silent_keys):
    """Every non-empty S over the items that one unit can fire on while silent on the rest and on
    `silent_keys`: separable on the lift (no Farkas witness for S against everything else)."""
    from snn_data_lake.growth.capacity_certificate import farkas_witness

    n, pool = len(item_keys), []
    for mask in range(1, 2**n):
        s = frozenset(i for i in range(n) if mask >> i & 1)
        ys = [1 if i in s else 0 for i in range(n)] + [0] * len(silent_keys)
        if farkas_witness(list(item_keys) + list(silent_keys), ys, 2) is None:
            pool.append(s)
    return pool


def search_k(item_keys, ys, n_labels, pool, k_max=4):
    """{k, sets}: the smallest k <= k_max such that some k sets of `pool`, added as grown keys, leave no
    Farkas witness (the items become separable), with every k-combination that does; k None if none."""
    from snn_data_lake.growth.capacity_certificate import farkas_witness

    for k in range(1, k_max + 1):
        hits = []
        for combo in itertools.combinations(pool, k):
            keys = [
                tuple(item_keys[i])
                + tuple(("g", j, 1 if i in s else None) for j, s in enumerate(combo))
                for i in range(len(item_keys))
            ]
            if farkas_witness(keys, ys, n_labels) is None:
                hits.append([sorted(s) for s in combo])
        if hits:
            return {"k": k, "sets": hits}
    return {"k": None, "sets": []}


@functools.cache
def smallest_k_id(pid):
    """{unrestricted, restricted}: k* for one served id, with any unit (unrestricted) and with the witness's
    own rule (restricted: silent on every other served id of the world and on filler-only text). Restricted
    k* is what FIXED-K and the batch size are compared against."""
    from snn_data_lake.growth.capacity_certificate import item_ranks, lift_keys

    family, world, _ = parse(pid)
    learner, its = incumbent(), items(pid)
    others = [t for o in pg.all_ids(family, world) if o != pid for t, _ in items(o)] + [""]
    keys = [lift_keys(r) for r in item_ranks(learner, [t for t, _ in its])]
    silent = [lift_keys(r) for r in item_ranks(learner, others)]
    ys, n = [learner.responses.index(y) for _, y in its], len(learner.responses)
    return {
        "unrestricted": search_k(keys, ys, n, pool_of(keys, [])),
        "restricted": search_k(keys, ys, n, pool_of(keys, silent)),
    }


def smallest_k_report():
    """Per family and world: each served id's k* (both forms) and the distribution of each."""
    out = {}
    for family in ("cap4r", "cap4"):
        for world in WORLDS:
            ids = {pid: smallest_k_id(pid) for pid in pg.all_ids(family, world)}
            out[f"{family}.w{world}"] = {
                "ids": ids,
                "unrestricted": dict(
                    collections.Counter(str(v["unrestricted"]["k"]) for v in ids.values())
                ),
                "restricted": dict(
                    collections.Counter(str(v["restricted"]["k"]) for v in ids.values())
                ),
            }
    return out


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


@functools.cache
def layout(family, world):
    """{problems, refused, end_refused}: the world's served problems in index order (end-refused ones as
    None), every refused candidate with its reason, and the indices refused by the end check."""
    if family not in FAMILIES:
        raise Refused(f"unknown capacity family {family!r}")
    learner, problems, refused, misses = incumbent(), [], [], 0
    gen = pg.cap_candidates(family, world)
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
    """(family, world, position) of a served id, through readout's ONE grammar and committed table."""
    family, world, position, _ = pg.parse(pid)
    if family not in FAMILIES:
        raise Refused(f"{pid!r} is not a capacity id")
    pg.cap_quad(pid)
    return family, world, position


def all_ids(family, world):
    return pg.all_ids(family, world)


def quad(pid):
    parse(pid)
    return pg.cap_quad(pid)


def items(pid):
    return quad_items(quad(pid))


scoreable = pg.scoreable  # refuses every capacity id while readout's CAP_IN_SET is False


def digest(family, world, learner=None):
    """sha256 over the served ids, their items and labels, and the encoder's keys of every text (so an
    encoder or text_features change moves it), with the version and the stream key."""
    from snn_data_lake.growth import capacity_certificate as cc

    learner = learner or incumbent()
    rows = []
    for p, q in enumerate(
        layout(family, world)["problems"]
    ):  # the construction, never the committed table
        if q is None:
            continue
        pid, its = f"gen.{family}.{VERSION}.w{world}.i{10 * p}", quad_items(q)
        keys = cc.current_keys(learner, [t for t, _ in its])
        rows.append([pid, its, [list(map(list, k)) for k in keys]])
    blob = json.dumps([VERSION, stream_key(family, world), rows], sort_keys=True)
    return hashlib.sha256(blob.encode("ascii")).hexdigest()


def _kind(d):
    if d.kind == "UNRESOLVED" and (d.log or {}).get("proof"):
        return "NOT SEPARABLE UNDER PROTECTION"
    return d.kind


STACK_ON_TRANSFER = "transfer (stack-ON reachable superset, not reached)"
STACK_ON_HELD = "NOT MEASURABLE (stack ON with protected lines: basis not derived)"


def masked_reading(learner, items):
    """Contract 3e, pin 2: the certificate on the carried learner (protected: its held lines stay held), then
    on a copy with ONLY the grown port removed (every mask kept). transfer = fresh proof CAPACITY, carried
    SEPARABLE, masked CAPACITY; instrument fault = carried SEPARABLE and masked still SEPARABLE; carried
    UNRESOLVED without a proof = NOT MEASURABLE (on a stack-ON learner until the stack-ON carried certificate
    exists). Both reads are on copies: the learner is never changed. Contract amendment 4 (A+B Dec 6
    04:57Z): stack-ON with protected lines = STACK_ON_HELD; a stack-ON transfer is STACK_ON_TRANSFER,
    never plain "transfer" and never pooled with stack-OFF counts."""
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
    if learner.stack is not None and cc.effective_held(learner) is not None:
        label = STACK_ON_HELD
    elif carried == "UNRESOLVED":  # no proof either way: never the silent 0 (A+B Dec 6 01:33Z)
        label = "NOT MEASURABLE (stack ON)" if learner.stack is not None else "NOT MEASURABLE"
    elif fresh == "CAPACITY" and carried == "SEPARABLE":
        if masked != "CAPACITY":
            label = "instrument fault"
        else:
            label = STACK_ON_TRANSFER if learner.stack is not None else "transfer"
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


TABLE_PATH = pg.CAP_TABLE_PATH


def render_table(worlds=WORLDS):
    """The GENERATED text of readout/capacity_table.json: the served table of every committed world of both
    families, with its provenance. Never hand-edited: `--write-table` writes it, `check_table` compares."""
    from snn_data_lake.readout.interaction_learning import text_features

    probe = hashlib.sha256(json.dumps(text_features("bag bet", 52)).encode()).hexdigest()
    doc = {
        "generated": "by `PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.capacity_family "
        "--write-table`; NEVER HAND-EDITED. table[family][world] = served quads (a, b, c, d) in index "
        "order, null where the end check refused. A changed source in provenance.source_blob makes the "
        "table stale (readout refuses the family); the equality red rebuilds it byte for byte "
        "(contract g10-capacity-family-contract-DRAFT-2026-12-06.md, amendment 2; A+B Dec 6 01:39Z).",
        "provenance": {
            "source_blob": {rel: pg.blob_sha(rel) for rel in pg.CAP_SOURCES},
            "encoder_keys_digest": {f: {w: digest(f, w) for w in worlds} for f in FAMILIES},
            "text_features_probe": probe,
            "refused": {f: {w: len(layout(f, w)["refused"]) for w in worlds} for f in FAMILIES},
            "proof_seed": PROOF_SEED,
            "k": k_bound(),
        },
        "table": {f: {w: layout(f, w)["problems"] for w in worlds} for f in FAMILIES},
    }
    return json.dumps(doc, indent=1, sort_keys=True) + "\n"


def _table_file():
    from pathlib import Path

    return Path(pg.__file__).resolve().parents[1] / TABLE_PATH


def write_table():
    _table_file().write_text(render_table(), encoding="ascii", newline="\n")


def check_table():
    """The equality red: every committed world rebuilt and compared byte for byte with the committed file."""
    return _table_file().read_text(encoding="ascii") == render_table()


def table_content_digest(family):
    """G2's golden content digest of the TABLE itself: the served index list and quads of every committed
    world, and the refused counts."""
    doc = json.loads(_table_file().read_text(encoding="ascii"))
    qs_by_world = doc["table"][family]
    rows = {w: [q for q in qs if q] for w, qs in qs_by_world.items()}
    index = {w: [10 * p for p, q in enumerate(qs) if q] for w, qs in qs_by_world.items()}
    refused = doc["provenance"]["refused"][family]
    blob = json.dumps([family, rows, index, refused], sort_keys=True)
    return hashlib.sha256(blob.encode("ascii")).hexdigest()


def record(family, worlds=WORLDS, seeds=SEEDS):
    """The family's record row: set_digest over every episode of every split of every served id at `seeds`
    (G2's J), the source blobs as their OWN field beside it, and the split disclosure (G2's C)."""
    from snn_data_lake.instruments import problem_generator as ipg

    pids = [pid for w in worlds for pid in all_ids(family, w)]
    return {
        "family": family,
        "worlds": list(worlds),
        "seeds": list(seeds),
        "set_digest": ipg.set_digest(pids, seeds),
        "table_content_digest": table_content_digest(family),
        "source_blob": {rel: pg.blob_sha(rel) for rel in (*pg.CAP_SOURCES, TABLE_PATH)},
        "splits": "teach, validation and future at the existing offsets, four passes each; future REPEATS "
        "the same four items in another order (not generalisation)",
    }


def check_b1(pid):
    """G2's B1 on one capacity id's texts: distinct buckets at or above 8, at most six words, ranks by position,
    exact fillers, every text's firewall kind `reject` (delayed_cue.check_b1)."""
    from snn_data_lake.instruments import delayed_cue as dc

    its = pg.items(pid)
    words = sorted({w for it in its for w in it[:2]})
    b1 = dc.check_b1(words, [pg.text(it) for it in its])
    return {"ok": b1["ok"] and len(words) <= 6, "words": len(words), "b1": b1["conditions"]}


def self_check(worlds=WORLDS):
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
    assert check_table(), (
        "the committed capacity table is stale or hand-edited: regenerate by dated commit"
    )
    for family in FAMILIES:
        for world in worlds:
            assert all(check_b1(pid)["ok"] for pid in all_ids(family, world)), (family, world)
    print("  committed table equals the rebuild byte for byte; B1 holds on every served id")
    print(
        "capacity_family self-check OK (construction only; out of the registered set; no learner taught)"
    )


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["--smallest-k"]:
        print(json.dumps(smallest_k_report(), indent=1, sort_keys=True))
    else:
        write_table() if sys.argv[1:] == ["--write-table"] else self_check()
