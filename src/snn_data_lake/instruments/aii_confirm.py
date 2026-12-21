"""A_ii stack-repair stage B: the confirmatory read on 8100-8129 (pre-registration DRAFT sections 3-5, Fold 20).

One candidate (stage A's pick, an Addendum 0 r2 patch) is read against the original stack, paired, seed by seed in
ascending order, with the looks, efficacy counts and RD-4/RD-5 tolerances that `aii_o6_design.derive()` computes at
alpha_1 (section 4, Folds 3/8). Each tree (original, candidate, its sham) is a scratch copy of `src/`, the patch
applied after its sha256 is checked against Addendum 0 r2's table, read in a child process so the patched stack is
the one imported.

Per seed: E1 (A_ii stable-10 at E 400), E2 (the stack arms of G2 5.1 keep their `met`), E3 and E4 (seed-independent,
read once before the arms), E5 (retention, NOT PORTED: the runner refuses until it is), RD-6 (the sham's final
weights and attempt record equal the original's). Before any seed: RD-1, RD-2 on the red seed, RD-3 and RD-3b on
E3's designed input, B8 per seed on the candidate tree (needs the native extension: PC only).

Not called by the self-check with a brain; the self-check runs the decision table and E3 on the fixture only.
"""

import ast
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from snn_data_lake.instruments import aii_stage_a as A

CONFIRM_SEEDS = tuple(range(8100, 8130))  # board line 90, read once, ascending (Fold 18)
EPOCHS = 400
PATCH_DIR = "specs/022-unified-brain-arc/evidence/aii-addendum0"
#: Addendum 0 r2's table: sha256 (first 16) of each patch file; the runner refuses any other bytes (Folds 9, 11)
R2 = {
    "K-EI": ("K-EI.r2.patch", "dfddbf8078190441", "K-EI-sham.r2.patch", "a5e9bc82567c1d76"),
    "K-BF": ("K-BF.r2.patch", "b0146747d43ed093", "K-BF-sham.r2.patch", "e8117b56e0644305"),
    "K-COMP": ("K-COMP.r2.patch", "33b7b109e4f1b752", "K-COMP-sham.r2.patch", "bc489baf0b92472f"),
}
#: E2 (section 3.1): stack arms read for regression; harness controls and reported arms read on the original only
E2_ARMS = ("inc.S0C0", "inc.S1C0", "inc.S0C1", "inc.S1C1", "inc.ac1d")
HARNESS_ARMS = ("hist.S0C0", "hist.S1C0", "hist.S1C1", "pre.S0C1", "pre.S1C1h", "pre.S1C0")
REPORTED_ARMS = ("pre.c1d", "inc.c1d")
ATTENUATION = (
    1e-3  # RD-3b: each correction scaled by 1e-3 (a test fixture; no stack constant moved)
)


# ---- the decision table (section 4 / 5, read off aii_o6_design.derive) --------------------------------------------


def design():
    from snn_data_lake.instruments import aii_o6_design as D

    return D.derive()


def decide(d, x, x_orig, x_bare, k):
    """The outcome at look k (0-based) with counts over the seeds read so far, in `aii_o6_design.joint`'s order:
    VOID (RD-4 / RD-5) first, then MET (efficacy AND the paired guard), then futility, then the cap. Returns None to
    continue to the next look."""
    last = len(d["looks"]) - 1
    if x_orig >= d["rd4"][k]:
        return "VOID (RD-4: the original's E1 count rejects p0)"
    if x_bare < d["rd5"][k]:
        return "VOID (RD-5: the bare learner's E1 count rejects p1)"
    if x >= d["eff"][k] and x > x_orig:
        return "MET"
    if k < last and x <= d["fut"][k]:
        return "NOT MET, powered"
    if k == last:
        return "NOT MET, powered" if (x < d["eff"][k] and x <= d["fut_cap"]) else "INCONCLUSIVE"
    return None


# ---- E3 and its reds on the designed input (the stack's runaway fixture, O-4 / Fold 15) ----------------------------


def stability_q(make_stack):
    """`_stability_selfcheck`'s loop with the stack from `make_stack()`: the bounded quantity, max drive over the
    last 50 of 300 potentiating R-STDP deposits."""
    from snn_data_lake.plasticity import homeostatic_plasticity_stack as HPS
    from snn_data_lake.plasticity.r_stdp import RSTDPNeuron

    steps, seed, n_in = 300, 1, 10
    _code, activity, t_post = HPS._drive_code(n_in)
    neuron = RSTDPNeuron(
        n_in, lr=0.1, a_plus=1.0, a_minus=1.0, tau_plus=8.0, tau_minus=8.0, w0=0.3, seed=seed
    )
    update = HPS._rstdp_update_fn(neuron, _code, t_post)
    stack = make_stack()
    w, tail = list(neuron.w), []
    for t in range(steps):
        w, _ctx = stack.learning_step(0, w, activity, update)
        if t >= steps - 50:
            tail.append(sum(a * b for a, b in zip(w, activity, strict=True)))
    return max(tail)


def _stack(on=frozenset(A.MECHS), attenuate=False):
    from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack

    def make():
        st = PlasticityRuleStack(
            1, seed=1, ei="ei" in on, consolidation="bf" in on, homeostatic="scaling" in on
        )
        return _attenuated(st) if attenuate else st

    return make


def _attenuated(st, f=ATTENUATION):
    """RD-3b's fixture: each present correction (E/I trim, BF consolidation, homeostatic scaling) moves the row by
    f times what it would; wrapped on the instance, no stack file or constant touched."""

    def scale(before, after):
        return [b + f * (a - b) for a, b in zip(after, before, strict=True)]

    if st._ei is not None:
        apply = st._ei.apply

        def ei_apply(i, w, *a):
            out, inh = apply(i, w, *a)
            return scale(list(w), out), inh

        st._ei.apply = ei_apply
    if st._cons is not None:
        consolidate = st._cons.consolidate

        def cons(i, w, *a):
            return scale(list(w), consolidate(i, w, *a))

        st._cons.consolidate = cons
    homeo = getattr(st, "_homeo", None)
    if homeo is not None:
        stabilize = homeo.stabilize

        def hs(ctx):
            before = list(ctx["weights"])
            ctx = stabilize(ctx)
            ctx["weights"] = scale(before, ctx["weights"])
            return ctx

        homeo.stabilize = hs
    return st


def e3_deltas(on=frozenset(A.MECHS), attenuate=False):
    """Delta_m = Q(the arm with m switched off) - Q(the arm), for m in E/I, BF, scaling (a mechanism the arm lacks
    is already off: its Delta is 0)."""
    q = stability_q(_stack(on, attenuate))
    return {m: stability_q(_stack(on - {m}, attenuate)) - q for m in A.MECHS}


def e3_pass(cand, orig):
    """E3: each stabilizer's own-neuter changes the designed input's bounded quantity by no less on the candidate
    than on the original."""
    return all(cand[m] >= orig[m] for m in A.MECHS)


# ---- E4: the stack self-checks, green and unchanged in text ---------------------------------------------------------

STACK_MODULES = ("plasticity_rule_stack", "homeostatic_plasticity_stack")


def selfcheck_sources(src):
    """{module.function: source} of every `_*selfcheck` function in the two stack modules under `src`."""
    out = {}
    for mod in STACK_MODULES:
        path = Path(src) / "snn_data_lake" / "plasticity" / f"{mod}.py"
        text = path.read_text()
        for node in ast.parse(text).body:
            if isinstance(node, ast.FunctionDef) and node.name.endswith("selfcheck"):
                out[f"{mod}.{node.name}"] = ast.get_source_segment(text, node)
    return out


def run_selfchecks():
    """Every `_*selfcheck` of the two stack modules, in this process (the tree's own stack). Raises on a red."""
    import contextlib
    import importlib
    import io

    names = []
    for mod in STACK_MODULES:
        m = importlib.import_module(f"snn_data_lake.plasticity.{mod}")
        for name in sorted(vars(m)):
            if name.startswith("_") and name.endswith("selfcheck") and callable(getattr(m, name)):
                with contextlib.redirect_stdout(io.StringIO()):
                    getattr(m, name)()
                names.append(f"{mod}.{name}")
    return names


# ---- per-tree child reads ------------------------------------------------------------------------------------------


def _weights_hash(weights):
    return hashlib.sha256(repr([[x.hex() for x in row] for row in weights]).encode()).hexdigest()


def e1_read(seed, subset="full", *, epochs=EPOCHS, lr=None, shuffled=False):
    """A_ii taught for E 400 through `taught_campaign.attempt` on the incumbent with `subset` (aii_stage_a's builder);
    returns stable, the attempt record and the final weight hash."""
    from snn_data_lake.instruments import taught_campaign as tc
    from snn_data_lake.readout import taught_problems as tp
    from snn_data_lake.substrate.home import throwaway_home

    with throwaway_home():
        if lr is None:
            reader = A.make_reader(seed, subset)
        else:  # RD-1: the incumbent with lr 0 (B5's red)
            reader = tc.make_reader("incumbent", tp.PROBLEMS["aii"], seed, lr=lr)
            A.check_plain_reader(reader.unit)
        res = tc.attempt(tp.PROBLEMS["aii"], reader, seed, epochs, shuffled=shuffled)
        return dict(
            stable=res["stable"],
            record=hashlib.sha256(json.dumps(res, sort_keys=True).encode()).hexdigest(),
            weights=_weights_hash(reader.unit.weights()),
        )


def arms_read(seed, arms):
    from snn_data_lake.instruments import taught_campaign as tc
    from snn_data_lake.substrate.home import throwaway_home

    table = {a[0]: a for a in tc.ARMS}
    out = {}
    for arm in arms:
        with throwaway_home():
            out[arm] = tc.run_arm(table[arm], seed)["met"]
    return out


def child_main(job):
    """The child process entry: one job dict in, one JSON result out (run with the tree's src on sys.path)."""
    kind = job["kind"]
    if kind == "seed_orig":
        s = job["seed"]
        out = dict(
            e1=e1_read(s),
            bare=e1_read(s, "bare"),
            three_off=e1_read(s, ()),
            e2=arms_read(s, E2_ARMS),
            harness=arms_read(s, HARNESS_ARMS),
            reported=arms_read(s, REPORTED_ARMS),
        )
    elif kind == "seed_cand":
        s = job["seed"]
        out = dict(e1=e1_read(s), e2=arms_read(s, E2_ARMS))
    elif kind == "seed_sham":
        out = dict(e1=e1_read(job["seed"]))
    elif kind == "b8":
        from snn_data_lake.instruments import taught_campaign as tc

        out = dict(ok=bool(tc.b8_twin(job["seed"], tc.EPOCHS).get("ok")))
    elif kind == "once":
        out = dict(
            e3=e3_deltas(),
            e4=run_selfchecks(),
            rd1=e1_read(job["red_seed"], lr=0.0)["stable"],
            rd2=e1_read(job["red_seed"], shuffled=True)["stable"],
        )
    elif kind == "once_orig":
        out = dict(
            e3=e3_deltas(),
            rd3=e3_deltas(on=frozenset()),
            rd3b=e3_deltas(attenuate=True),
        )
    else:
        raise ValueError(f"unknown job {kind!r}")
    return out


# ---- trees and the parent ------------------------------------------------------------------------------------------


def patch_file(repo, name, want):
    path = Path(repo) / PATCH_DIR / name
    got = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:16]
    if got != want:
        raise RuntimeError(f"REFUSED: {name} is {got}, Addendum 0 r2 registers {want} (no r3)")
    return path


def make_tree(repo, patch=None):
    """A scratch copy of `src/` with one r2 patch applied; returns its src path (None patch: the original)."""
    tmp = Path(tempfile.mkdtemp(prefix="aii_confirm_"))
    shutil.copytree(
        Path(repo) / "src", tmp / "src", ignore=shutil.ignore_patterns("__pycache__", "*.pyc")
    )
    if patch is not None:
        subprocess.run(["git", "apply", str(patch)], cwd=tmp, check=True)
    return tmp / "src"


def run_child(src, job, env=None):
    import os

    e = dict(os.environ, **(env or {}))
    e["PYTHONPATH"] = str(src)
    p = subprocess.run(
        [
            sys.executable,
            "-I",  # isolated: the tree's src is the only import root (put first below), never the cwd
            "-c",
            f"import runpy, sys; sys.path.insert(0, {str(src)!r}); "
            "runpy.run_module('snn_data_lake.instruments.aii_confirm', run_name='__main__')",
            "child",
            json.dumps(job),
        ],
        env=e,
        capture_output=True,
        text=True,
        cwd=str(Path(src).parent),
        check=False,
    )
    lines = [x for x in p.stdout.splitlines() if x.startswith("RESULT ")]
    if p.returncode or not lines:
        raise RuntimeError(f"child {job} failed: {p.stderr[-3000:]}")
    return json.loads(lines[-1][len("RESULT ") :])


def seed_passes(orig, cand, once_c, once_o, e5):
    """The per-seed conjunction E1-E5 for the candidate (E2: no stack arm the original meets is lost)."""
    e2 = all(cand["e2"][a] or not orig["e2"][a] for a in E2_ARMS)
    e3 = e3_pass(once_c["e3"], once_o["e3"])
    return bool(cand["e1"]["stable"] and e2 and e3 and once_c["e4_ok"] and e5)


E5_READER = None  # #2565's retention instrument (rows/retention-2026-10-14) is not in the repo: Fold 20 item E5


def read_confirm(out, pick, *, repo=None, red_seed=None, child=run_child, e5=None):
    """The confirmatory read, once. Line 1: stage A's header fields plus the pick, the r2 hashes and the design;
    then one line per seed; then the outcome. Refuses an existing file (crash rule as stage A, Fold 19)."""
    from snn_data_lake.instruments import taught_campaign as tc

    e5 = e5 or E5_READER
    if e5 is None:
        raise RuntimeError(
            "REFUSED: E5's retention instrument is not ported (Fold 20); no confirmatory seed runs"
        )
    out = Path(out)
    if out.exists():
        raise RuntimeError(
            f"REFUSED: {out} exists (the block is read once; a partial read goes back to A and B)"
        )
    if pick not in R2:
        raise RuntimeError(f"REFUSED: the pick must be one of {sorted(R2)}, got {pick!r}")
    repo = Path(repo or Path(__file__).resolve().parents[3])
    red_seed = tc.RED_SEED if red_seed is None else red_seed
    A.assert_pins(A.REGISTERED_PINS)
    blobs = A.main_blobs(repo)
    why = A.main_void(blobs)
    if why:
        raise RuntimeError(why)
    cname, chash, sname, shash = R2[pick]
    trees = dict(
        orig=make_tree(repo),
        cand=make_tree(repo, patch_file(repo, cname, chash)),
        sham=make_tree(repo, patch_file(repo, sname, shash)),
    )
    d = design()
    header = dict(A.run_header(repo, blobs, EPOCHS), pick=pick, r2=R2[pick], design=d)
    rows, outcome = [], None
    with out.open("x") as fh:
        fh.write(json.dumps(header, sort_keys=True, default=str) + "\n")
        fh.flush()

        def emit(obj):
            fh.write(json.dumps(obj, sort_keys=True, default=str) + "\n")
            fh.flush()

        # before any seed: E3, E4 (text + green), RD-1..RD-3b; a red that does not fire halts (section 3.3)
        once_o = child(trees["orig"], dict(kind="once_orig"))
        once_c = child(trees["cand"], dict(kind="once", red_seed=red_seed))
        once_c["e4_text"] = selfcheck_sources(trees["cand"]) == selfcheck_sources(trees["orig"])
        once_c["e4_ok"] = once_c["e4_text"] and bool(once_c["e4"])
        reds = dict(
            rd1=not once_c["rd1"],
            rd2=not once_c["rd2"],
            rd3=not e3_pass(once_o["rd3"], once_o["e3"]),
            rd3b=not e3_pass(once_o["rd3b"], once_o["e3"]),
        )
        emit(dict(once_orig=once_o, once_cand=once_c, reds=reds))
        if not all(reds.values()):
            outcome = f"HALT (a red did not fire: {sorted(k for k, v in reds.items() if not v)})"
        x = x_orig = x_bare = 0
        k = 0
        for seed in CONFIRM_SEEDS if outcome is None else ():
            b8 = child(trees["cand"], dict(kind="b8", seed=seed))
            orig = child(trees["orig"], dict(kind="seed_orig", seed=seed))
            cand = child(trees["cand"], dict(kind="seed_cand", seed=seed))
            sham = child(trees["sham"], dict(kind="seed_sham", seed=seed))
            e5_ok = bool(e5(seed, trees))
            passed = seed_passes(orig, cand, once_c, once_o, e5_ok)
            rd6 = sham["e1"] == orig["e1"]
            x, x_orig, x_bare = (
                x + passed,
                x_orig + orig["e1"]["stable"],
                x_bare + orig["bare"]["stable"],
            )
            row = dict(
                seed=seed,
                b8=b8["ok"],
                orig=orig,
                cand=cand,
                sham=sham,
                e5=e5_ok,
                passed=passed,
                rd6=rd6,
            )
            rows.append(row)
            emit(row)
            if not b8["ok"]:
                outcome = "VOID (B8: the Brain's learner differs from the factory's on the candidate tree)"
            elif not rd6:
                outcome = "VOID (RD-6: the sham is not bit-identical to the original)"
            elif len(rows) == d["looks"][k]:
                outcome = decide(d, x, x_orig, x_bare, k)
                emit(
                    dict(
                        look=k + 1, n=len(rows), x=x, x_orig=x_orig, x_bare=x_bare, outcome=outcome
                    )
                )
                k += 1
            if outcome is not None:
                break
        emit(dict(outcome=outcome, x=x, x_orig=x_orig, x_bare=x_bare, seeds_read=len(rows)))
    for t in trees.values():
        shutil.rmtree(t.parent, ignore_errors=True)
    return outcome


# ---- self-check: fixture only, no brain ----------------------------------------------------------------------------


def selfcheck():
    d = design()
    assert d["looks"] == [10, 20, 30] and d["eff"] == [8, 10, 12] and d["rd4"] == [7, 10, 14]
    assert (
        d["rd5"] == [1, 4, 8] and d["fut"] == [-1, -1] and d["fut_cap"] == 9
    )  # Fold 8: no interim futility
    assert decide(d, 8, 0, 10, 0) == "MET" and decide(d, 8, 8, 10, 0).startswith("VOID (RD-4")
    assert decide(d, 8, 7, 10, 0).startswith("VOID (RD-4") and decide(d, 8, 6, 0, 0).startswith(
        "VOID (RD-5"
    )
    assert decide(d, 0, 0, 10, 0) is None  # no futility stop at L1 (Fold 8)
    assert decide(d, 12, 12, 30, 2) == "INCONCLUSIVE"  # crossing with the guard failing at the cap
    assert (
        decide(d, 9, 0, 30, 2) == "NOT MET, powered" and decide(d, 10, 0, 30, 2) == "INCONCLUSIVE"
    )
    # E3 on the designed input: the original's own-neuters, and both reds reject
    orig = e3_deltas()
    assert orig["ei"] > 0 and orig["bf"] > 0, orig
    assert not e3_pass(e3_deltas(on=frozenset()), orig), "RD-3: three-off accepted by E3"
    assert not e3_pass(e3_deltas(attenuate=True), orig), "RD-3b: attenuated stack accepted by E3"
    assert e3_pass(orig, orig)
    # E2: an arm the original meets and the candidate loses fails the seed; a pre-existing original failure does not
    base = dict(e1=dict(stable=True), e2=dict.fromkeys(E2_ARMS, True))
    once = dict(e3=orig, e4_ok=True)
    assert seed_passes(base, base, once, once, True)
    lost = dict(base, e2=dict(base["e2"], **{"inc.S0C0": False}))
    assert not seed_passes(base, lost, once, once, True) and seed_passes(
        lost, lost, once, once, True
    )
    assert not seed_passes(base, base, once, once, False)  # E5 is a conjunct
    print(
        "aii_confirm selfcheck OK: decision table at alpha_1 (looks, MET, RD-4/5, cap), E3 + RD-3/RD-3b on the"
        " designed input, E2/E5 conjunction"
    )


if __name__ == "__main__":
    if sys.argv[1:2] == ["child"]:
        print(
            "RESULT " + json.dumps(child_main(json.loads(sys.argv[2])), sort_keys=True, default=str)
        )
    else:
        selfcheck()
