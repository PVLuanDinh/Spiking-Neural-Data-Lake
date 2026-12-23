"""A_ii stack-repair stage A: per-mechanism loss decomposition (pre-registration DRAFT section 2.3, O-3, Fold 11).

Ported from the round-6 row instrument (`round6.py` panel/coordinates/child, `round5.py` Instrument/factory,
read-only from the row; P4c). What it measures, per deposit on the A_ii incumbent:

* the round-6 coordinate: a fixed learning-OFF validation panel captured BEFORE teaching gives the contrast vector
  b = (mean GREET code - mean GOAL code)/2 in PSP units; a deposit's contrast change is (GREET row - GOAL row) . b;
* PRE / RAW / POST captures (RAW = after reward + NACA, before stabilize), so raw_db, net_db, stabilization_db;
* NEW: one capture after each POST stage of the live composition (`PlasticityRuleStack._compose` at 09a68ecf):
  base scaling, base intrinsic, E/I, Benna-Fusi. Each stage changes only the deposited row li, so its contrast
  change is exactly sign(li) * (row_after - row_before) . b. Captured by WRAPPING the stack instance's stage
  callables (no stack file is edited), so RA-3 tests the wrapper.

The 8 on/off subsets of {E/I, BF, scaling} give V(S) = 1 - R_single(S) and the Shapley share; the selection rule
(DRAFT "Selection rule", Fold 8/9) is `select()`. `file_pins()` is the runner's pre-read hash assert (Fold 11).

Pre-data discipline (Fold 11): the self-check fires RA-1/RA-2/RA-3 on a stack fixture only; it runs no brain.
"""

import hashlib
import itertools
import math
import statistics
from pathlib import Path
from unittest.mock import patch

STAGES = ("scaling", "intrinsic", "ei", "bf")
MECHS = ("ei", "bf", "scaling")
PINNED_FILES = (
    "plasticity/plasticity_rule_stack.py",
    "plasticity/homeostatic_plasticity_stack.py",
    "readout/interaction_learning.py",
)


RA1_BOUND = (
    1e-9  # Fold 13: a deposit whose stage dbs miss stabilization_db by more VOIDs the stage-A read
)
NOISE_K = 10  # Fold 13 (B): |L_s| <= NOISE_K * n_correct_single * RA1_BOUND counts as 0
V_FLOOR = (
    2.0  # Fold 13 (A): V(full) below this on any seed is non-informative (round 7 measured ~4)
)
FRAC = 1.0  # Fold 13 (A): summed positive L_s must reach FRAC * raw_sum (implied by V_FLOOR when RA-1 holds)


def file_pins():
    """sha256 of the LF-normalised bytes of the modules a stage-A/confirmatory read depends on (Fold 11's pre-read
    assert). Basis (Fold 13): CRLF -> LF before hashing, so a pin equals sha256 of the git blob's content and does not
    depend on core.autocrlf."""
    root = Path(__file__).resolve().parents[1]
    return {
        p: hashlib.sha256((root / p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for p in PINNED_FILES
    }


def assert_pins(registered):
    got = file_pins()
    bad = {p: got[p] for p in registered if got.get(p) != registered[p]}
    if bad or set(registered) != set(got):
        raise RuntimeError(
            f"stage A refuses: imported files differ from the registered pins: {bad}"
        )


# ---- the round-6 coordinate ----------------------------------------------------------------------------------------


def panel(unit, rows):
    """(b, q) coefficient vectors from the ACTUAL captured codes of a learning-OFF read (round6.panel)."""
    grouped = {label: [] for label in ("GREET", "GOAL")}
    for row in rows:
        grouped[row["target"]].append([unit._psp(unit.t_post - t) for t in row["ranks"]])
    means = {
        k: [statistics.mean(v) for v in zip(*codes, strict=True)] for k, codes in grouped.items()
    }
    g, o = means["GREET"], means["GOAL"]
    return [(a - c) / 2 for a, c in zip(g, o, strict=True)], [
        (a + c) / 2 for a, c in zip(g, o, strict=True)
    ]


def coordinates(weights, ids, coeff):
    diff = [g - o for g, o in zip(weights[ids[0]], weights[ids[1]], strict=True)]
    return [sum(v * c for v, c in zip(diff, vec, strict=True)) for vec in coeff]


def row_db(li, ids, before, after, b):
    """Contrast change of a change confined to row li (GREET row +, GOAL row -, any other row 0)."""
    s = 1.0 if li == ids[0] else -1.0 if li == ids[1] else 0.0
    return s * sum((a - c) * v for a, c, v in zip(after, before, b, strict=True))


class ReadCapture:
    """Captures each learning-OFF read's codes and target (round5.Instrument, trimmed to what the panel needs);
    asserts the read changes no learner state."""

    def __init__(self, unit):
        self.unit, self.active, self.splits, self.state_checks = unit, None, [], 0

    def __enter__(self):
        from snn_data_lake.readout import taught_problems as tp

        cls, cap = type(self.unit), self
        encode, route, split = cls.encode, cls.route_text, tp.read_split

        def encoded(unit, features):
            code = encode(unit, features)
            if unit is cap.unit and cap.active is not None:
                cap.active["ranks"] = list(code)
            return code

        def routed(unit, text):
            if unit is not cap.unit:
                return route(unit, text)
            cap.active = {}
            answer = route(unit, text)
            row, cap.active = cap.active, None
            cap.routes.append(row)
            return answer

        def read_split(problem, seed, which, reader_route, *, read_index=0, records=None):
            before = tp.learner_state(cap.unit)
            cap.routes = []
            reads = split(
                problem, seed, which, reader_route, read_index=read_index, records=records
            )
            assert before == tp.learner_state(cap.unit), "learning-OFF state changed"
            cap.state_checks += 1
            assert len(cap.routes) == len(reads)
            rows = [dict(r, target=t) for r, (_, t) in zip(cap.routes, reads, strict=True)]
            cap.splits.append(dict(split=which, epoch=read_index, rows=rows))
            return reads

        self.patches = [
            patch.object(cls, "encode", encoded),
            patch.object(cls, "route_text", routed),
            patch.object(tp, "read_split", read_split),
        ]
        for p in self.patches:
            p.start()
        return self

    def __exit__(self, *exc):
        for p in reversed(self.patches):
            p.stop()


# ---- per-stage capture by wrapping (no stack file edited) ----------------------------------------------------------


class StageCapture:
    """Wraps the stack instance's four POST stage callables; `log` gets one {stage: row_after} per stabilize call.
    `plant` (RA-2): {position: f(row_in, row_raw) -> row_out} inserted AFTER that position's stage."""

    def __init__(self, stack, plant=None):
        self.stack, self.plant, self.log, self._cur = stack, plant or {}, [], None
        self.zero_rows = (
            0  # O-4 (Fold 15): all-zero activity rows reaching _compose (K-EI's da == 0 edge)
        )

    def _after(self, name, row):
        self._cur[name] = list(row)
        if name in self.plant:  # RA-2: the planted stage is its own entry, right after `name`
            row = list(self.plant[name](row, self._cur["raw"]))
            self._cur["plant"], self._cur["plant_pos"] = list(row), name
        return row

    def __enter__(self):
        st, cap = self.stack, self
        self._orig = {}
        compose = st._compose

        def composed(i, weights, activity):
            cap._cur = {"raw": list(weights), "i": int(i)}
            cap.zero_rows += not any(activity)
            w, ctx = compose(i, weights, activity)
            cap.log.append(cap._cur)
            cap._cur = None
            return w, ctx

        def wrap_adapter(obj, name):
            fn = obj.stabilize

            def stabilize(ctx):
                ctx = fn(ctx)
                ctx["weights"] = cap._after(name, ctx["weights"])
                return ctx

            self._orig[(id(obj), "stabilize")] = (obj, "stabilize")
            obj.stabilize = stabilize

        homeo, intr = getattr(st, "_homeo", None), getattr(st, "_intr", None)
        if homeo is not None:
            wrap_adapter(homeo, "scaling")
        if intr is not None:
            wrap_adapter(intr, "intrinsic")
        if st._ei is not None:
            apply = st._ei.apply

            def ei_apply(i, w, *a):
                w, inh = apply(i, w, *a)
                return cap._after("ei", w), inh

            self._orig[(id(st._ei), "apply")] = (st._ei, "apply")
            st._ei.apply = ei_apply
        if st._cons is not None:
            consolidate = st._cons.consolidate

            def cons(i, w):
                return cap._after("bf", consolidate(i, w))

            self._orig[(id(st._cons), "consolidate")] = (st._cons, "consolidate")
            st._cons.consolidate = cons
        self._orig[(id(st), "_compose")] = (st, "_compose")
        st._compose = composed
        return self

    def __exit__(self, *exc):
        for obj, name in self._orig.values():
            vars(obj).pop(
                name, None
            )  # instance attribute removed: the class method shows through again


def stage_dbs(entry, ids, b):
    """Per-stage contrast change of one stabilize call (absent stages contribute 0)."""
    i, prev, out = entry["i"], entry["raw"], {}
    for s in STAGES:
        if s in entry:
            out[s] = row_db(i, ids, prev, entry[s], b)
            prev = entry[s]
        else:
            out[s] = 0.0
        if entry.get("plant_pos") == s:
            out["plant"] = row_db(i, ids, prev, entry["plant"], b)
            prev = entry["plant"]
    return out, prev


# ---- one teaching run (a brain run: NOT called by the self-check) ---------------------------------------------------


def check_plain_reader(unit):
    """Fold 19 (reviewer B): the block reads the learner with none of main's posed-reader paths on -- the band is
    None and neither the out_v1 posed path nor the held_out.v1 capture seam is set on the instance."""
    if unit._g9_reader_band is not None or {"_g9_posed_out", "_g9_capture"} & set(vars(unit)):
        raise RuntimeError(
            "VOID: the A_ii reader carries a posed-reader band, posed_out or capture (Fold 19)"
        )


def make_reader(seed, subset):
    """The A_ii incumbent with the stack restricted to `subset` of MECHS; 'full' keeps the incumbent's own stack."""
    from snn_data_lake.instruments import taught_campaign as tc
    from snn_data_lake.readout import taught_problems as tp

    reader = tc.make_reader("incumbent", tp.PROBLEMS["aii"], seed)
    check_plain_reader(reader.unit)
    if subset == "bare":  # no stack at all: read beside the empty subset, descriptively (Fold 12)
        reader.unit.stack = None
    elif subset != "full":
        if isinstance(subset, str) or not set(subset) <= set(MECHS):
            raise ValueError(
                f"subset must be 'full', 'bare' or a collection of {MECHS}: {subset!r}"
            )
        st = reader.unit.stack
        reader.unit.stack = type(st)(
            len(reader.unit.responses),
            seed=seed,
            ei="ei" in subset,
            consolidation="bf" in subset,
            homeostatic="scaling" in subset,
        )
    return reader


def run(seed, subset="full", epochs=400, plant=None):
    """Teach A_ii for `epochs` with the capture on; return per-deposit records and the last-50 summary."""
    from snn_data_lake.instruments import taught_campaign as tc
    from snn_data_lake.readout import taught_problems as tp
    from snn_data_lake.substrate.home import throwaway_home

    with throwaway_home():
        reader = make_reader(seed, subset)
        unit = reader.unit
        with ReadCapture(unit) as first:
            tp.read_split(tp.PROBLEMS["aii"], seed, "validation", reader.route)
        b, q = coeff = panel(unit, first.splits[0]["rows"])
        ids = [unit.responses.index(t) for t in ("GREET", "GOAL")]
        cls = type(unit)
        deposit, interact = cls._deposit, cls.interact
        deposits, call = [], [0]
        cap = StageCapture(unit.stack, plant) if unit.stack is not None else None

        def observed(cur, li, code, d):
            pre = coordinates(cur.weights(), ids, coeff)
            n0 = len(cap.log) if cap else 0
            res = deposit(cur, li, code, d)
            post = coordinates(cur.weights(), ids, coeff)
            rec = dict(call=call[0], li=li, d=float(d), pre=pre, post=post, net_db=post[0] - pre[0])
            if cap and len(cap.log) > n0:
                entry = cap.log[-1]
                rec["raw_db"] = row_db(li, ids, cur_row_pre[0], entry["raw"], b)
                rec["stage"], out = stage_dbs(entry, ids, b)
                rec["stabilization_db"] = post[0] - pre[0] - rec["raw_db"]
                rec["ra1"] = abs(sum(rec["stage"].values()) - rec["stabilization_db"])
            else:  # bare learner: RAW == POST
                rec["raw_db"], rec["stage"], rec["stabilization_db"], rec["ra1"] = (
                    rec["net_db"],
                    {},
                    0.0,
                    0.0,
                )
            deposits.append(rec)
            return res

        cur_row_pre = [None]

        def observed_outer(cur, li, code, d):
            cur_row_pre[0] = list(cur.neurons[li].w)
            return observed(cur, li, code, d)

        def interacted(cur, *a, **k):
            call[0] += 1
            return interact(cur, *a, **k)

        epoch_marks = []
        patches = [
            patch.object(cls, "_deposit", observed_outer),
            patch.object(cls, "interact", interacted),
        ]
        for p in patches:
            p.start()
        try:
            ctx = cap if cap else _Null()
            with ctx:
                result = tc.attempt(
                    tp.PROBLEMS["aii"],
                    reader,
                    seed,
                    epochs,
                    on_epoch_end=lambda k, *_: epoch_marks.append(len(deposits)),
                )
        finally:
            for p in reversed(patches):
                p.stop()
    _classify(deposits)
    start = epoch_marks[-51] if len(epoch_marks) > 50 else 0
    return dict(
        seed=seed,
        subset=subset,
        zero_rows=cap.zero_rows if cap else None,
        ra1_max=max((r["ra1"] for r in deposits), default=0.0),
        result=result,
        deposits=deposits,
        tail=deposits[start:],
        final_weights=unit.weights(),
    )


class _Null:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def _classify(deposits):
    """Turn type from `interact`: 1 deposit = correct-single; 2 = error-pair target (+1) then loser (-1)."""
    for call, grp in itertools.groupby(deposits, key=lambda r: r["call"]):
        grp = list(grp)
        if len(grp) not in (1, 2):
            raise RuntimeError(
                f"VOID: interact call {call} made {len(grp)} deposits (expected 1 or 2)"
            )
        if len(grp) == 1:
            grp[0]["turn"] = "correct_single"
        else:
            grp[0]["turn"], grp[1]["turn"] = "error_target", "error_loser"
            if "d" in grp[0] and not (
                grp[0]["d"] > 0 > grp[1]["d"]
            ):  # consistency, not the classifier
                raise RuntimeError(f"VOID: error pair {call} has d {grp[0]['d']}, {grp[1]['d']}")


# ---- the frozen selection rule --------------------------------------------------------------------------------------


def r_single(tail):
    cs = [r for r in tail if r.get("turn") == "correct_single"]
    raw = sum(r["raw_db"] for r in cs)
    return (sum(r["net_db"] for r in cs) / raw if raw > 0 else None), raw


# distinct-from: carried_state_stages.py -- that is a replay pool-noise red; this zeroes sub-float-noise stage losses
def noise_floor(n_cs):
    return NOISE_K * n_cs * RA1_BOUND


def sequential_shares(tail):
    """L_s = -(sum of db_stage over correct-single deposits); share over stages with L above the noise floor
    (DRAFT selection rule + Fold 13). Intrinsic is a stage here, not a Shapley player (disclosed in Fold 13)."""
    cs = [r for r in tail if r.get("turn") == "correct_single"]
    loss = {s: -sum(r["stage"].get(s, 0.0) for r in cs) for s in STAGES}
    return loss, _shares(loss, noise_floor(len(cs)))


def _shares(loss, floor):
    pos = sum(v for v in loss.values() if v > floor)
    return {s: (loss[s] / pos if loss[s] > floor and pos > 0 else 0.0) for s in STAGES}


def shapley(v):
    """v: {frozenset(subset of MECHS): value}. Share_m = phi_m / sum of max(phi, 0) (DRAFT on/off attribution)."""
    n, phi = len(MECHS), {}
    for m in MECHS:
        rest = [x for x in MECHS if x != m]
        phi[m] = sum(
            math.factorial(len(s))
            * math.factorial(n - len(s) - 1)
            / math.factorial(n)
            * (v[frozenset(s) | {m}] - v[frozenset(s)])
            for k in range(n)
            for s in itertools.combinations(rest, k)
        )
    pos = sum(max(p, 0.0) for p in phi.values())
    return phi, {m: (max(phi[m], 0.0) / pos if pos > 0 else 0.0) for m in MECHS}


CANDIDATE = {"ei": "K-EI", "bf": "K-BF", "scaling": "HALT (K-HS struck, Fold 9)"}


def select(per_seed):
    """per_seed: list of {"v_full", "raw_sum", "n_cs", "ra1_max", "loss": {stage: L_s}, "shap": {mech: share}}
    (full-stack run's correct-single tail). Order: VOID (RA-1), contradiction guard, noise floor (Fold 13), pick."""
    if any(s["ra1_max"] > RA1_BOUND for s in per_seed):
        return "VOID (RA-1)"
    if any(s["v_full"] <= 1 or s["raw_sum"] <= 0 for s in per_seed):
        return "HALT (contradiction guard)"
    for s in per_seed:
        floor = noise_floor(s["n_cs"])
        pos = sum(v for v in s["loss"].values() if v > floor)
        if s["v_full"] < V_FLOOR or pos < max(FRAC * s["raw_sum"], floor):
            return "HALT (non-informative: below the noise floor)"
    seq = [_shares(s["loss"], noise_floor(s["n_cs"])) for s in per_seed]
    for m in MECHS:
        if all(q[m] > 0.5 and s["shap"][m] > 0.5 for q, s in zip(seq, per_seed, strict=True)):
            return CANDIDATE[m]
    return "K-COMP"


# ---- the stage-A read (a brain run: NOT called by the self-check) ---------------------------------------------------

#: Fold 19: the branch pins a read asserts (sha256 of the git-blob content). A later accepted main blob of
#: interaction_learning.py replaces its value only by a dated line in the pre-registration, before any read.
REGISTERED_PINS = {
    "plasticity/plasticity_rule_stack.py": "b142de508231168445c9c243022f765d7c04151eb8c939b6ef490c470027774f",
    "plasticity/homeostatic_plasticity_stack.py": "947b8ef99112f64a8fc6285ef5c345e2a366684251f95f856fd5f0611fa9af73",
    # Fold 19 item 4, dated 2026-12-22: the fifth main blob landed; merge a3ad4e61e (parents be3e1c661 and
    # main 28dfb9291) moves this pin 5422d455fec6 -> 9fb506c17fb5 (dated line in the pre-registration).
    "readout/interaction_learning.py": "9fb506c17fb52dc1b3808be641bcf79891a28b8fce6a3e2267e9aaf240818576",
}
#: Folds 15, 17 and 19: the origin/main blobs (first 12 of sha256 of the git-blob content) that do not VOID the block
MAIN_BLOBS = {
    "plasticity/plasticity_rule_stack.py": ("e9b2b5929747",),
    "plasticity/homeostatic_plasticity_stack.py": ("1e07811ca1df",),
    "readout/interaction_learning.py": (
        "f75fd677ca89",
        "2ed213cb1310",
        "36fa5ef447da",
        "5422d455fec6",
        "9fb506c17fb5",
    ),
}
STAGE_A_SEEDS = tuple(
    range(8000, 8008)
)  # section 2.3: dev 8000-8003 (exposed) + 8004-8007 (board line 89)


def main_blobs(repo):
    """Fold 15's VOID rule: fetch origin/main and hash the three pinned files there (git-blob content, first 12)."""
    import subprocess

    subprocess.run(["git", "fetch", "-q", "origin", "main"], cwd=repo, check=True)
    out = {}
    for f in PINNED_FILES:
        blob = subprocess.run(
            ["git", "show", f"origin/main:src/snn_data_lake/{f}"],
            cwd=repo,
            check=True,
            capture_output=True,
        ).stdout
        out[f] = hashlib.sha256(blob.replace(b"\r\n", b"\n")).hexdigest()[:12]
    return out


def main_void(blobs):
    """None if origin/main holds accepted blobs, or exactly this branch's landing (Fold 15's exception); else why."""
    if all(blobs[f] == REGISTERED_PINS[f][:12] for f in PINNED_FILES):
        return None
    bad = {f: h for f, h in blobs.items() if h not in MAIN_BLOBS[f]}
    return f"VOID (main moved a pinned file: {bad})" if bad else None


def plain_run(seed, epochs=400):
    """The uninstrumented original (RA-3's reference): the full incumbent taught with no capture and no patch."""
    from snn_data_lake.instruments import taught_campaign as tc
    from snn_data_lake.readout import taught_problems as tp
    from snn_data_lake.substrate.home import throwaway_home

    with throwaway_home():
        reader = make_reader(seed, "full")
        tc.attempt(tp.PROBLEMS["aii"], reader, seed, epochs)
        return reader.unit.weights()


SUBSETS = tuple(
    frozenset(s) for k in range(len(MECHS) + 1) for s in itertools.combinations(MECHS, k)
)


def seed_summary(seed, epochs=400, runner=None):
    """One stage-A seed: the full stack's tail (loss, raw sum, RA-1), V(S) over the 8 subsets (the full set is the
    incumbent's own stack, the empty set the three-off stack, Fold 13), RA-3, and the bare learner descriptively."""
    runner = runner or run
    full = runner(seed, "full", epochs)
    v = {}
    for s in SUBSETS:
        rec = (
            full
            if s == frozenset(MECHS)
            else runner(seed, tuple(m for m in MECHS if m in s), epochs)
        )
        r, raw = r_single(rec["tail"])
        if r is None:
            raise RuntimeError(
                f"REFUSED: V undefined for subset {sorted(s)} on seed {seed} (raw sum {raw} <= 0)"
            )
        v[s] = 1.0 - r
    bare = runner(seed, "bare", epochs)
    _, raw_sum = r_single(full["tail"])
    loss, _ = sequential_shares(full["tail"])
    n_cs = sum(1 for d in full["tail"] if d.get("turn") == "correct_single")
    phi, shap = shapley(v)
    return dict(
        seed=seed,
        v_full=v[frozenset(MECHS)],
        raw_sum=raw_sum,
        n_cs=n_cs,
        ra1_max=full["ra1_max"],
        zero_rows=full["zero_rows"],
        loss=loss,
        phi=phi,
        shap=shap,
        v={"+".join(sorted(s)) or "three_off": x for s, x in v.items()},
        v_bare=(lambda r: None if r[0] is None else 1.0 - r[0])(r_single(bare["tail"])),
        final_weights=full["final_weights"],
    )


STAGE_A_EPOCHS = 400  # section 2.3: E 400


def _git(repo, *args):
    import subprocess

    return subprocess.run(
        ["git", *args], cwd=repo, check=True, capture_output=True, text=True
    ).stdout.strip()


def run_header(repo, blobs, epochs):
    """Line 1 of a read (Fold 19, A and B): what the read ran on -- this file's blob, the pins, the fetched
    origin/main sha and its three blobs, the branch head and tree, the epochs and the run environment."""
    import platform
    import sys

    return dict(
        code_blob=hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
        pins=REGISTERED_PINS,
        main_sha=_git(repo, "rev-parse", "origin/main"),
        main_blobs=blobs,
        head=_git(repo, "rev-parse", "HEAD"),
        tree=_git(repo, "rev-parse", "HEAD^{tree}"),
        dirty=bool(_git(repo, "status", "--porcelain", "--untracked-files=no")),
        epochs=epochs,
        env=dict(
            python=sys.version,
            gil_enabled=getattr(sys, "_is_gil_enabled", lambda: True)(),
            platform=platform.platform(),
        ),
    )


def read_stage_a(
    out, seeds=STAGE_A_SEEDS, *, repo=None, epochs=STAGE_A_EPOCHS, summarize=None, plain=None
):
    """The pre-registered stage-A read, once: pins, the main VOID rule, the fixture reds, then every seed.
    Line 1 of `out` is `run_header`; then one JSON line per seed; then the selection. Crash rule (Fold 19, B's
    form of A's VOID option): an existing `out` -- finished or partial -- is refused; a partial file is kept and
    committed, and any re-run goes back to reviewers A and B. Returns the selection."""
    import json

    summarize, plain = summarize or seed_summary, plain or plain_run
    out = Path(out)
    if out.exists():
        raise RuntimeError(
            f"REFUSED: {out} exists (stage A is read once; a partial read goes back to A and B)"
        )
    if tuple(seeds) != STAGE_A_SEEDS:
        raise RuntimeError(f"REFUSED: stage A reads exactly {STAGE_A_SEEDS[0]}-{STAGE_A_SEEDS[-1]}")
    if epochs != STAGE_A_EPOCHS:
        raise RuntimeError(f"REFUSED: stage A reads E = {STAGE_A_EPOCHS} only, got {epochs!r}")
    assert_pins(REGISTERED_PINS)
    repo = repo or Path(__file__).resolve().parents[3]
    blobs = main_blobs(repo)
    why = main_void(blobs)
    if why:
        raise RuntimeError(why)
    header = run_header(repo, blobs, epochs)
    selfcheck()  # RA-2 and the fixture reds fire before any brain run
    rows = []
    with out.open("x") as fh:
        fh.write(json.dumps(header, sort_keys=True) + "\n")
        fh.flush()
        for seed in seeds:
            row = summarize(seed, epochs)
            row["ra3"] = plain(seed, epochs) == row.pop("final_weights")
            rows.append(row)
            fh.write(json.dumps(row, sort_keys=True, default=str) + "\n")
            fh.flush()
        pick = "VOID (RA-3)" if not all(r["ra3"] for r in rows) else select(rows)
        fh.write(json.dumps({"selection": pick}) + "\n")
    return pick


# ---- self-check: fixture only, no brain ----------------------------------------------------------------------------


def _fixture(subset=MECHS, seed=3):
    from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack

    return PlasticityRuleStack(
        4,
        seed=seed,
        ei="ei" in subset,
        consolidation="bf" in subset,
        homeostatic="scaling" in subset,
    )


def _drive(stack, steps=200, seed=11):
    """A deterministic stabilize workload on the fixture; returns [(i, raw_row, returned_row)] per step."""
    import random

    rng, rows, out = random.Random(seed), {i: [0.4, 0.2, 0.1, 0.3, 0.2, 0.1] for i in range(4)}, []
    for _ in range(steps):
        i = rng.randrange(4)
        act = [rng.random() for _ in range(6)]
        raw = [w + 0.05 * rng.choice((1, -1)) * a for w, a in zip(rows[i], act, strict=True)]
        rows[i] = stack.stabilize(i, raw, act)
        out.append((i, raw, list(rows[i])))
    return out


def _ra1_worst(log, steps, ids, b):
    """RA-1 on the fixture: per call, |sum of stage dbs - contrast change from RAW to what stabilize returned|."""
    assert len(log) == len(steps)
    return max(
        abs(sum(stage_dbs(e, ids, b)[0].values()) - row_db(i, ids, raw, ret, b))
        for e, (i, raw, ret) in zip(log, steps, strict=True)
    )


def selfcheck():
    b, ids = [0.3, -0.1, 0.2, 0.0, 0.5, -0.2], [0, 1]
    # RA-3: the wrapper changes nothing (bit-identical rows over 200 steps), and every stage is captured
    plain = _drive(_fixture())
    st = _fixture()
    with StageCapture(st) as cap:
        wrapped = _drive(st)
    assert plain == wrapped, "RA-3: capture changed the composition"
    assert all(set(STAGES) <= set(e) for e in cap.log)
    for obj, name in (
        (st, "_compose"),
        (st._homeo, "stabilize"),
        (st._intr, "stabilize"),
        (st._ei, "apply"),
        (st._cons, "consolidate"),
    ):
        assert name not in vars(obj), f"wrapper {name} not removed on exit"
    # RA-4 (Fold 13): the constructed all-three stack (how make_reader builds a subset) is the incumbent's default
    from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack

    assert _drive(PlasticityRuleStack(4, seed=3)) == plain, (
        "RA-4: constructed {E/I,BF,scaling} != default"
    )
    # O-4 zero-row count (Fold 15): one all-zero activity row among two calls is counted once
    st0 = _fixture()
    with StageCapture(st0) as cz:
        st0.stabilize(0, [0.1] * 6, [0.0] * 6)
        st0.stabilize(0, [0.1] * 6, [0.5] * 6)
    assert cz.zero_rows == 1, cz.zero_rows
    # RA-1: the stage dbs sum to the whole stabilization change stabilize returned, on every call
    assert _ra1_worst(cap.log, wrapped, ids, b) <= 1e-12
    assert all(
        stage_dbs(e, ids, b)[0]["intrinsic"] == 0.0 for e in cap.log
    )  # intrinsic returns w unchanged
    # RA-1 can fire: a missing capture point (Benna-Fusi left unwrapped) breaks the sum
    st = _fixture()
    with StageCapture(st) as cap:
        del st._cons.consolidate  # the class method shows through: BF runs but is not captured
        steps = _drive(st, steps=60)
    assert _ra1_worst(cap.log, steps, ids, b) > 1e-9, "RA-1 blind to an uncaptured stage"

    # RA-2: a planted stage that zeroes the row's contrast (projects the row off b) is attributed exactly the row's
    # whole contrast at its position, and no other stage is charged for it
    bb = sum(v * v for v in b)

    def zero(row, raw):
        d = sum(x * v for x, v in zip(row, b, strict=True)) / bb
        return [x - d * v for x, v in zip(row, b, strict=True)]

    for pos in STAGES:
        st = _fixture()
        with StageCapture(st, plant={pos: zero}) as cap:
            _drive(st, steps=60)
        seen = 0
        for e in cap.log:
            if e["i"] not in ids:
                continue
            dbs, _ = stage_dbs(e, ids, b)
            s = 1.0 if e["i"] == ids[0] else -1.0
            held = s * sum(
                x * v for x, v in zip(e[pos], b, strict=True)
            )  # row contrast just before the plant
            assert abs(dbs["plant"] + held) <= 1e-12, (pos, dbs["plant"], held)
            assert abs(s * sum(x * v for x, v in zip(e["plant"], b, strict=True))) <= 1e-12
            seen += abs(held) > 1e-6
        assert seen, f"RA-2 fixture never held contrast at {pos}"

    # Shapley: an additive game returns each player's own value; a pure 3-way interaction splits evenly
    subsets = [frozenset(s) for k in range(4) for s in itertools.combinations(MECHS, k)]
    own = {"ei": 1.0, "bf": 2.0, "scaling": 0.0}
    phi, share = shapley({s: sum(own[m] for m in s) for s in subsets})
    assert all(abs(phi[m] - own[m]) < 1e-12 for m in MECHS) and abs(share["bf"] - 2 / 3) < 1e-12
    assert all(
        abs(p - 1.0) < 1e-12 for p in shapley({s: 3.0 * (len(s) == 3) for s in subsets})[0].values()
    )

    # the selection rule: every branch reachable
    def L(ei, bf, sc, intr=0.0):  # a per-stage L_s dict for the selection fixtures
        return {"ei": ei, "bf": bf, "scaling": sc, "intrinsic": intr}

    s_ei = dict(
        v_full=4.0,
        raw_sum=1.0,
        n_cs=200,
        ra1_max=1e-12,
        loss=L(3.6, 0.4, 0.0),
        shap={"ei": 0.8, "bf": 0.2, "scaling": 0.0},
    )
    s_mix = dict(s_ei, loss=L(1.6, 2.4, 0.0))
    s_sc = dict(s_ei, loss=L(0.0, 0.0, 4.0), shap={"ei": 0.0, "bf": 0.0, "scaling": 1.0})
    assert select([s_ei] * 8) == "K-EI" and select([s_ei] * 7 + [s_mix]) == "K-COMP"
    assert select([dict(s_ei, v_full=1.0)] + [s_ei] * 7) == "HALT (contradiction guard)"
    assert select([dict(s_ei, raw_sum=0.0)] + [s_ei] * 7) == "HALT (contradiction guard)"
    assert select([s_sc] * 8).startswith("HALT (K-HS")
    assert select([dict(s_ei, ra1_max=2e-9)] + [s_ei] * 7) == "VOID (RA-1)"
    # noise-floor reds (Fold 13). A: a near-zero stack (V(full) just above 1) HALTs instead of reaching K-COMP
    noise = "HALT (non-informative: below the noise floor)"
    assert select([dict(s_ei, v_full=1.0 + 1e-5)] + [s_ei] * 7) == noise
    # B: planted float-noise losses on a tiny raw deposit (V passes) HALT; shares of noise are never read
    tiny = dict(s_ei, raw_sum=1e-7, loss=L(3e-7, 1e-7, 0.0))  # pos 4e-7 < floor 2e-6
    assert select([tiny] + [s_ei] * 7) == noise
    # B: a sub-floor stage loss counts as 0 and takes no share
    assert _shares(L(1e-6, 4.0, 0.0), noise_floor(200))["ei"] == 0.0
    # CONSISTENCY red (unreachable live: V >= V_FLOOR implies it unless RA-1 fails, which VOIDs first): the branch
    assert select([dict(s_ei, loss=L(0.5, 0.3, 0.0))] + [s_ei] * 7) == noise
    # pins: the assert refuses a wrong hash and a missing file
    pins = file_pins()
    assert_pins(pins)
    for bad in (
        dict(pins, **{PINNED_FILES[0]: "0" * 64}),
        {PINNED_FILES[0]: pins[PINNED_FILES[0]]},
    ):
        try:
            assert_pins(bad)
        except RuntimeError:
            continue
        raise AssertionError("pin assert did not refuse")
    print(
        "aii_stage_a selfcheck OK: RA-1 (+its red), RA-2 x4 positions, RA-3, RA-4 on the stack fixture; Shapley;"
        " selection incl. VOID and noise-floor reds; pins"
    )


if __name__ == "__main__":
    import sys

    if sys.argv[1:2] == [
        "read"
    ]:  # the stage-A read: python -m snn_data_lake.instruments.aii_stage_a read OUT.jsonl
        print("stage A selection:", read_stage_a(sys.argv[2]))
    else:
        selfcheck()
