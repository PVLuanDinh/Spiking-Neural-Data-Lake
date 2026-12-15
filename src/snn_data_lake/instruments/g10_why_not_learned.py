"""G10 capacity family, why-not-learned look N-A (criteria r2, PR 28; REPORT ONLY).

Label: "why-not-learned look N-A, arm path, not positive control B, not engine binding; cell `a`, unprotected;
exposed seeds". Two deterministic steps:
- `dump` runs on the spent tree (dd835f59, this file and g10_latency_look overlaid). It replays each TARGETED run
  through `arm_run` as it is and, when G3's `run_arm` returns, pickles a detached copy of the learner with its
  identity, reads and largest grown output weight. It only records.
- `diagnose` runs on PR 44's head. It loads each pickle, checks the hand-off (one canonical identity, same code
  both sides; class shapes; no closures; reads reproduced; cascade digest), then runs the stack-ON carried
  certificate once on a detached copy.
"""

import collections
import contextlib
import hashlib
import json
import pathlib
import pickle
import sys
import types

LABEL = (
    "why-not-learned look N-A, arm path, not positive control B, not engine binding; cell `a`, "
    "unprotected; exposed seeds"
)
#: the identity code must be byte-identical on both trees (criteria r2 [H])
#: 2026-12-15: these are the N-A run's own blobs (dd835f59 = PR 44 03be7dfe); both files have moved since
#: (7a951ce32..2a4eaf80a; 071c14abc), so on later trees blobs_ok() is False and a diagnose of the N-A
#: pickles reads NOT IDENTICAL, as it must. Not re-pinned: a new dump/diagnose pair pins its own code.
EXPECTED_BLOBS = {
    "readout/interaction_learning.py": "972a82fa8e5d8d94102420ce9b3e3a378002c55a",
    "instruments/g10_shared_weights.py": "e4349f3301a8282e5213dc4ca53c20b818546694",
}
NOT_IDENTICAL = "HAND-OFF NOT IDENTICAL"
SOLVED3 = (
    (9920, "gen.cap4r.v1.w0.i10"),
    (9920, "gen.cap4.v1.w0.i30"),
    (9921, "gen.cap4r.v1.w1.i70"),
)
B2 = ((9921, "gen.cap4r.v1.w1.i40"), (9921, "gen.cap4.v1.w1.i10"))
UNBOUNDED_OUT = "unbounded in grown outputs (box 1e4, Dale's sign)"
#: what grown_separator's LP holds fixed (capacity_certificate.py lines 662-670 at PR 44 03be7dfe)
LP_HOLDS = (
    "BELOW CAP is the exact maximum over label weights and grown outputs inside the box, not for the "
    "outputs as they stand: label weights (w0 + eligibility cone + stack basis, |w| <= w_max) and every "
    "active, non-silent, eligible grown output (in [0, 1e4] by Dale's sign) are LP variables; silent or "
    "ineligible grown outputs are fixed at their run-end values"
)


def file_sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def blobs_ok():
    """True when the identity code on this tree is the pinned blob (git's blob hash of the file bytes)."""
    root = pathlib.Path(__file__).resolve().parents[1]
    for rel, want in EXPECTED_BLOBS.items():
        data = (root / rel).read_bytes()
        got = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
        if got != want:
            return False
    return True


def identity(learner):
    from snn_data_lake.instruments import g10_shared_weights as sw

    codec = json.dumps(learner.state_dict(), sort_keys=True).encode()
    return {
        "codec_sha": hashlib.sha256(codec).hexdigest(),
        "state_digest": sw.state_digest(sw.learner_state(learner)),
    }


def _walk(obj, visit):
    seen = set()
    stack = [obj]
    while stack:
        o = stack.pop()
        if id(o) in seen or isinstance(o, (int, float, str, bool, bytes, type(None))):
            continue
        seen.add(id(o))
        if isinstance(o, (list, tuple, set, frozenset, collections.deque)):
            stack.extend(o)
            continue
        if isinstance(o, dict):
            stack.extend(o.keys())
            stack.extend(o.values())
            continue
        if visit(o) is False:
            continue
        names = set(vars(o)) if hasattr(o, "__dict__") else set()
        for c in type(o).__mro__:
            for sl in getattr(c, "__slots__", ()) or ():
                if hasattr(o, sl):
                    names.add(sl)
        stack.extend(getattr(o, n) for n in names)


def shapes(obj):
    """{class qualname: attribute names} over every project object reachable from `obj`."""
    out = collections.defaultdict(set)

    def visit(o):
        if isinstance(o, (types.FunctionType, types.MethodType, types.BuiltinFunctionType)):
            return False
        cls = type(o)
        if cls.__module__.startswith("snn_data_lake"):
            names = set(vars(o)) if hasattr(o, "__dict__") else set()
            for c in cls.__mro__:
                names |= {s for s in getattr(c, "__slots__", ()) or () if hasattr(o, s)}
            out[f"{cls.__module__}.{cls.__qualname__}"] |= names
        return True

    _walk(obj, visit)
    return dict(out)


def closures(obj):
    """Count of reachable function objects carrying a closure (put-back closures do not deep-copy)."""
    n = [0]

    def visit(o):
        if isinstance(o, types.MethodType):
            o = o.__func__
        if isinstance(o, types.FunctionType):
            n[0] += bool(o.__closure__)
            return False
        return True

    _walk(obj, visit)
    return n[0]


def max_out(learner):
    """The largest |grown output weight| on the learner's own port (0.0 with no port)."""
    from snn_data_lake.readout.posed_problem import units_from_rows

    ctx = learner._g9_context
    if ctx is None:
        return 0.0
    units = units_from_rows(ctx["units"], len(learner.responses))
    return max((abs(w) for u in units for w in u.out), default=0.0)


def _reads(learner, items):
    from snn_data_lake.growth.capacity_certificate import _detached_copy

    copy = _detached_copy(learner)
    return [copy.route_text(t) for t, _ in items]


@contextlib.contextmanager
def _at_run_end(box):
    from snn_data_lake.growth.capacity_certificate import _detached_copy
    from snn_data_lake.instruments import growth_campaign as gc

    real = gc.run_arm

    def run_arm(arm_name, arm, *args, **kwargs):
        out = real(arm_name, arm, *args, **kwargs)
        box["learner"] = _detached_copy(arm.learner)
        box["segment"] = tuple(arm.segment)
        box["taught"] = (list(arm.texts), list(arm.labels))
        return out

    gc.run_arm = run_arm
    try:
        yield
    finally:
        gc.run_arm = real


def dump_one(seed, pid, spent, path, *, block=None, epochs=None):
    """Replay (seed, pid, TARGETED) once; pickle the run-end learner; `spent` None skips the identity
    check (seed-11 reds only)."""
    from snn_data_lake.instruments import capacity_family as cf
    from snn_data_lake.instruments import g10_latency_look as ll
    from snn_data_lake.instruments import g10_shared_weights as sw

    box = {}
    base = {"seed": seed, "id": pid, "look": LABEL}
    try:
        with _at_run_end(box):
            row = sw.arm_run(seed, pid, "TARGETED", block=block, epochs=epochs)
    except Exception as exc:
        return {**base, "dump": "NOT READ", "crash": repr(exc)}
    identical = spent is None or ll.canonical(row) == ll.canonical(spent)
    learner, items = box["learner"], cf.items(pid)
    path = pathlib.Path(path)
    with path.open("xb") as sink:
        pickle.dump(box, sink)
    return {
        **base,
        "identical": identical,
        "solved": row["solved"],
        "identity": identity(learner),
        "reads": _reads(learner, items),
        "max_out_reached": max_out(learner),
        "pickle": path.name,
        "pickle_sha256": file_sha(path),
    }


def reference_shapes():
    """Class shapes from a PR 44 learner built the same way: the seed-11 arm smoke's run-end learner (classes
    the stack creates while learning exist there)."""
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.instruments import g10_shared_weights as sw
    from snn_data_lake.readout import problem_generator_pure as pg

    real = gl.seed_block
    gl.seed_block = lambda b=gl.SEED_BLOCK: b if b == (11, 12) else real(b)
    box = {}
    try:
        with _at_run_end(box):
            sw.arm_run(11, pg.all_ids("cap4r", 0)[1], "TARGETED", block=(11, 12), epochs=40)
    finally:
        gl.seed_block = real
    return shapes(box["learner"])


def margin_class(margin, w_max):
    from snn_data_lake.growth.capacity_certificate import READER

    if w_max is None:
        return "NO BAND"
    return "CAPPED" if margin >= READER["margin_cap"] else "BELOW CAP"


def normalised(margin, w_max, scale):
    return None if w_max is None else margin / (w_max * scale)


def _scale(learner, texts):
    """The certificate's own max(|psp|, |phi|), with the certificate's functions."""
    import numpy as np

    from snn_data_lake.growth import capacity_certificate as cc
    from snn_data_lake.growth.grown_code import segment_psp
    from snn_data_lake.readout.posed_problem import _chat_context

    psp = np.array(cc._psp_rows(learner, texts))
    ctx, units, aff = _chat_context(learner)
    phi = np.array(
        [segment_psp(units, r, learner.tau, ctx["t_post_g"], afferents=aff)
         for r in cc.item_ranks(learner, texts)]
    )  # fmt: skip
    return float(max(np.abs(psp).max(), np.abs(phi).max() if phi.size else 0.0, 1e-300))


def load_and_diagnose(row, path, *, reference):
    """The hand-off checks, then one certificate read on a detached copy. Any check failing reads
    HAND-OFF NOT IDENTICAL and nothing of the run is read."""
    from snn_data_lake.growth import capacity_certificate as cc
    from snn_data_lake.instruments import capacity_family as cf
    from snn_data_lake.readout.posed_problem import _chat_context

    out = {"seed": row["seed"], "id": row["id"], "look": LABEL}

    def refuse(why):
        return {**out, "hand_off": NOT_IDENTICAL, "why": why}

    if not blobs_ok():
        return refuse("identity code differs from the pinned blobs")
    if file_sha(path) != row["pickle_sha256"]:
        return refuse("pickle sha differs")
    # The pickle is this instrument's own output from the spent tree; its sha256 was checked above against
    # the dump row before loading (nothing from outside the run is ever loaded here).
    with open(path, "rb") as src:
        box = pickle.load(src)
    learner = box["learner"]
    if identity(learner) != row["identity"]:
        return refuse("canonical identity differs")
    got = shapes(learner)
    bad = sorted(
        k for k in got if k not in reference or got[k] != reference[k]
    )  # a class with no reference, or a different attribute set
    if bad:
        return refuse(f"class shapes differ: {bad}")
    if closures(learner):
        return refuse("a reachable function carries a closure")
    items = cf.items(row["id"])
    if _reads(learner, items) != row["reads"]:
        return refuse("run-end reads not reproduced")
    texts, labels = box["taught"]
    copy = cc._detached_copy(learner)
    before = cc.cascade_digest(copy)
    _, units, aff = _chat_context(copy)
    d = cc.diagnose(copy, texts, labels, units=units, afferents=aff, taught=(texts, labels))
    after = cc.cascade_digest(copy)
    log = d.log or {}
    w_max = (log.get("reader_config") or {}).get("w_max")
    scale = _scale(learner, texts)
    margin = log.get("margin")
    res = {
        **out,
        "hand_off": "IDENTICAL",
        "kind": d.kind,
        "why": log.get("why"),
        "label": log.get("label"),
        "reader_config": log.get("reader_config"),
        "cascade_before": before,
        "cascade_after": after,
        "stack_stale": cc.stack_stale(d, copy),
        "w_max": w_max,
        "scale": scale,
        "floor": cc.READER["margin_floor"] * scale,
        "margin_cap": cc.READER["margin_cap"],
        "margin": margin,
        "box_contact": log.get("box_contact"),
        "max_out_reached": row["max_out_reached"],
        "bound_in_force": {
            "label_inputs": f"|w| <= w_max ({w_max})",
            "grown_outputs": UNBOUNDED_OUT,
        },
    }
    if res["stack_stale"]:
        return refuse("stack_stale after diagnose")
    if margin is not None:
        res["margin_class"] = margin_class(margin, w_max)
        res["normalised"] = normalised(margin, w_max, scale)
    return res


def hypothesis(run, reference):
    """Reference rule (A+B 06:45Z), as (line, tag); None for runs with no SEPARABLE read. References are the
    3 solved runs: BELOW CAP = exact, CAPPED = lower bound; fewer than 3 usable = NOT RESOLVED (reference).
    SUPPORTED only for a SEPARABLE, BELOW CAP, not box-bound run below the smallest reference value.
    NOT SUPPORTED is never issued (refuting needs G3's band_margin)."""
    if run.get("kind") != "SEPARABLE":
        return None
    usable = [r for r in reference if r.get("margin_class") in ("BELOW CAP", "CAPPED")]
    if len(usable) < 3:
        return "NOT RESOLVED", "reference: fewer than 3"
    if run.get("box_contact") or run.get("margin_class") != "BELOW CAP":
        return "NOT RESOLVED", None
    if run["normalised"] < min(r["normalised"] for r in usable):
        return "SUPPORTED", None
    exact = [r["normalised"] for r in usable if r["margin_class"] == "BELOW CAP"]
    tag = "at or above an exact reference" if any(run["normalised"] >= v for v in exact) else None
    return "NOT RESOLVED", tag


def dump(spent_rows, out_dir, seed):
    """Every TARGETED run of one spent seed, in the spent rows' order; one replay each."""
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rows_path = out_dir / f"dump-{seed}.jsonl"
    if rows_path.exists():
        raise SystemExit(f"REFUSED: {rows_path} exists (one replay per run, never repeated)")
    with rows_path.open("x") as sink:
        for i, r in enumerate(x for x in spent_rows if x["seed"] == seed):
            row = dump_one(seed, r["id"], r["TARGETED"], out_dir / f"{seed}-{i:02d}.pkl")
            sink.write(json.dumps(row, sort_keys=True) + "\n")
            sink.flush()


def diagnose(dump_rows, baseline_rows, pkl_dir, out):
    """The 48 lift-present unsolved TARGETED runs plus the 3 solved (reference), once each."""
    out = pathlib.Path(out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists (one read per run, never repeated)")
    lift = {
        (b["seed"], b["id"])
        for b in baseline_rows
        if b["arm"] == "TARGETED" and "read" in b and b["read"]["run_lift_real"]
    }
    ref = reference_shapes()
    with out.open("x") as sink:
        for d in dump_rows:
            key = (d["seed"], d["id"])
            if key not in lift:
                continue
            if not d.get("identical"):
                row = {"seed": d["seed"], "id": d["id"], "hand_off": "NOT READ (replay)"}
            else:
                row = load_and_diagnose(d, pathlib.Path(pkl_dir) / d["pickle"], reference=ref)
            row["group"] = "solved" if key in SOLVED3 else "B2" if key in B2 else "46"
            sink.write(json.dumps(row, sort_keys=True) + "\n")
            sink.flush()


def reading(rows, dump_rows):
    ref = [r for r in rows if r.get("group") == "solved" and r.get("hand_off") == "IDENTICAL"]
    lines = collections.Counter()
    for r in rows:
        if r.get("group") == "solved":
            continue
        lines[(r["group"], r.get("kind", r.get("hand_off")), r.get("margin_class"),
               hypothesis(r, ref) if len(ref) == 3 else "NOT RESOLVED (reference)")] += 1  # fmt: skip
    return {
        "lines": [[*k, v] for k, v in sorted(lines.items(), key=str)],
        "reference": [
            {k: r.get(k) for k in ("id", "kind", "margin", "margin_class", "normalised")}
            for r in ref
        ],  # fmt: skip
        "max_out_reached_all_targeted": max(d.get("max_out_reached", 0.0) for d in dump_rows),
        "max_out_reached_by_run": {
            f"{d['seed']} {d['id']}": d.get("max_out_reached") for d in dump_rows
        },  # fmt: skip
    }


# ---- N-B (criteria r1): fresh fixture look on the merged tree ----

NB_LABEL = (
    "why-not-learned look N-B, arm path, not positive control B, not engine binding; cell `a`, "
    "unprotected; fixture seeds"
)


def unit_share(out, phi, drives, y):
    """[A1] Per unit: raw contribution (out[y] - out[k*]) * phi in drive units, the item's total margin
    drive[y] - drive[k*] (k* the strongest wrong label), and their ratio ("n/a" at a margin <= 0). The ratio
    is not bounded to [0, 1]: the total includes the frozen drive."""
    k_star = max((k for k in range(len(drives)) if k != y), key=lambda k: drives[k])
    total = drives[y] - drives[k_star]
    res = {}
    for uid, w in out.items():
        raw = (w[y] - w[k_star]) * phi[uid]
        res[uid] = {"raw": raw, "total": total, "share": raw / total if total > 0 else "n/a"}
    return res


def nb_summary(reads):
    """[A3]/[A4] from ALL per-admission reads in admission order. A refused read ({"refused": True}) keeps
    its position (its index is still an admission) and contributes nothing else (A 07:30Z)."""
    first_seen, lifting, later = {}, [], []
    for i, r in enumerate(reads):
        if r.get("refused"):
            continue
        for j, uid in enumerate(r["units"]):
            lifts = r["unit_lifts_real"][j] or r["unit_lifts_flat"][j]
            if uid not in first_seen:
                first_seen[uid] = i
                if lifts:
                    lifting.append(uid)
            elif lifts and uid not in lifting and uid not in later:
                later.append(uid)
    real = next((i for i, r in enumerate(reads) if r.get("run_lift_real")), None)
    flat = next((i for i, r in enumerate(reads) if r.get("run_lift_flat")), None)
    if real is None and flat is None:
        form = None
    elif flat is None or (real is not None and real < flat):
        form = "latency"
    elif real is None or flat < real:
        form = "firing set"
    else:
        form = "same admission"
    return {
        "lifting_units": sorted(lifting),
        "later_lifting_units": sorted(later),
        "first_lift_admission": real,
        "growth_after_lift": real is not None and len(reads) - 1 > real,
        "first_form": form,
    }


def nb_read(learner, items, *, diagnosis, taught=None):
    """One N-B read on a detached copy, with [A2] integrity: the cascade digest before and after, and
    stack_stale False against `diagnosis` (None: a fresh certificate read on the copy)."""
    from snn_data_lake.growth import capacity_certificate as cc
    from snn_data_lake.growth.grown_code import segment_psp
    from snn_data_lake.instruments import g10_latency_look as ll
    from snn_data_lake.readout.interaction_learning import text_features
    from snn_data_lake.readout.posed_problem import _chat_context, chat_grown_drives

    texts, labels = [t for t, _ in items], [y for _, y in items]
    taught = taught or (texts, labels)
    copy = cc._detached_copy(learner)
    before = cc.cascade_digest(copy)
    ctx, units, aff = _chat_context(copy)
    d = diagnosis
    if d is None:
        d = cc.diagnose(copy, list(taught[0]), list(taught[1]), units=units, afferents=aff,
                        taught=taught)  # fmt: skip
    m = ll.measure(copy, units, items)
    shares = []
    for t, y in items:
        code = list(copy.encode(text_features(t, copy.n_in)))
        frozen = [copy._drive(n, code) for n in copy.neurons]
        drives = [a + b for a, b in zip(frozen, chat_grown_drives(copy, code), strict=True)]
        phi = segment_psp(units, code, copy.tau, ctx["t_post_g"], afferents=aff)
        shares.append(
            unit_share(
                {u.unit_id: list(u.out) for u in units},
                {u.unit_id: p for u, p in zip(units, phi, strict=True)},
                drives,
                copy.responses.index(y),
            )
        )  # phi is in `units` order
    after = cc.cascade_digest(copy)
    stale = cc.stack_stale(d, copy)
    log = d.log or {}
    out = {"cascade_before": before, "cascade_after": after, "stack_stale": stale}
    if before != after or stale:
        return {**out, "integrity": "REFUSED (cascade moved or stack_stale)"}
    ids = [u.unit_id for u in sorted(units, key=lambda u: u.unit_id)]
    return {
        **out,
        "integrity": "OK",
        "kind": d.kind,
        "why": log.get("why"),
        "label": log.get("label"),
        "box_contact": log.get("box_contact"),
        "w_max": (log.get("reader_config") or {}).get("w_max"),
        "units": ids,
        "lift": {
            k: m[k]
            for k in (
                "unit_lifts_real",
                "unit_lifts_flat",
                "run_lift_real",
                "run_lift_flat",
                "latencies",
            )
        },  # fmt: skip
        "out": {str(u.unit_id): list(u.out) for u in units},
        "shares": [{str(k): v for k, v in s.items()} for s in shares],
        "max_out": max_out(copy),
    }


@contextlib.contextmanager
def _nb_recording(adm, att, items):
    from snn_data_lake.instruments import g10_shared_weights as sw

    real = sw._arm_recorder
    base = real()

    class NBRecorder(base):
        _nb_size = 0

        def diagnose(self, band_margin=False):  # passed through for the band stop (S1, band ON)
            kind = super().diagnose(band_margin=band_margin)
            if len(self.segment) > self._nb_size:  # the first diagnosis after an admission
                self._nb_size = len(self.segment)
                adm.append(nb_read(self.learner, items, diagnosis=self.last_diagnosis,
                                   taught=(self.texts, self.labels)))  # fmt: skip
            return kind

        def attempt(self, epochs, *, stop_early=True):
            solved = super().attempt(epochs, stop_early=stop_early)
            if self.segment:
                att.append({**nb_read(self.learner, items, diagnosis=None,
                                      taught=(self.texts, self.labels)),
                            "size": len(self.segment), "solved": solved})  # fmt: skip
            return solved

    sw._arm_recorder = lambda: NBRecorder
    try:
        yield
    finally:
        sw._arm_recorder = real


def nb_run(seed, pid, *, block=None, epochs=None):
    """One N-B run (TARGETED, cell `a`, merged tree); never repeated."""
    from snn_data_lake.instruments import capacity_family as cf
    from snn_data_lake.instruments import g10_shared_weights as sw

    adm, att = [], []
    base = {"seed": seed, "id": pid, "look": NB_LABEL}
    try:
        with _nb_recording(adm, att, cf.items(pid)):
            row = sw.arm_run(seed, pid, "TARGETED", block=block, epochs=epochs)
    except Exception as exc:
        return {**base, "label": NOT_READ_NB, "crash": repr(exc)}
    keys = ("unit_lifts_real", "unit_lifts_flat", "run_lift_real", "run_lift_flat")
    reads = [  # every admission keeps its position; a refused read contributes nothing else (A 07:30Z)
        {"refused": True}
        if r["integrity"] != "OK"
        else {"units": r["units"], **{k: r["lift"][k] for k in keys}}
        for r in adm
    ]
    return {
        **base,
        "row": row,
        "admission_reads": adm,
        "attempt_reads": att,
        "refused_reads": sum(r["integrity"] != "OK" for r in adm + att),
        "summary": nb_summary(reads),
    }


NOT_READ_NB = "NOT READ"


def nb_all(seed, out):
    """Every served id of cap4r and cap4 in the seed's world (even seed -> w0, odd -> w1), once each."""
    from snn_data_lake.readout import problem_generator_pure as rpg

    out = pathlib.Path(out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists (one run per id, never repeated)")
    out.parent.mkdir(parents=True, exist_ok=True)
    world = seed % 2
    with out.open("x") as sink:
        for family in rpg.CAPACITY:
            for pid in rpg.all_ids(family, world):
                sink.write(json.dumps(nb_run(seed, pid), sort_keys=True) + "\n")
                sink.flush()


def selfcheck():
    assert margin_class(0.5, 4.0) == "BELOW CAP" and margin_class(1.0, 4.0) == "CAPPED"
    assert margin_class(0.5, None) == "NO BAND" and normalised(0.5, None, 1.0) is None
    ref = [{"margin_class": "BELOW CAP", "normalised": 0.2}] * 3
    run = {"kind": "SEPARABLE", "margin_class": "BELOW CAP", "normalised": 0.1}
    assert hypothesis(run, ref) == ("SUPPORTED", None)
    assert hypothesis({"kind": "UNRESOLVED"}, ref) is None
    print("g10_why_not_learned self-check OK")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        selfcheck()
        return 0
    cmd, *rest = argv

    def jl(p):
        return [json.loads(x) for x in open(p) if x.strip()]

    if cmd == "dump":  # dump SPENT OUT_DIR SEED
        dump(jl(rest[0]), rest[1], int(rest[2]))
    elif cmd == "diagnose":  # diagnose DUMP_DIR BASELINE_ROWS... OUT
        dump_rows = [r for p in sorted(pathlib.Path(rest[0]).glob("dump-*.jsonl")) for r in jl(p)]
        baseline = [r for p in rest[1:-1] for r in jl(p)]
        diagnose(dump_rows, baseline, rest[0], rest[-1])
    elif cmd == "nb":  # nb SEED OUT
        nb_all(int(rest[0]), rest[1])
    elif cmd == "read":  # read ROWS DUMP_DIR
        dump_rows = [r for p in sorted(pathlib.Path(rest[1]).glob("dump-*.jsonl")) for r in jl(p)]
        print(json.dumps(reading(jl(rest[0]), dump_rows), indent=1, sort_keys=True))
    else:
        raise SystemExit(f"unknown command {cmd!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
