"""A_ii repair stage B runner (aii_confirm, Fold 20): the decision table, E3's reds, the patch-hash
refusal, the read's order and refusals, driven by a synthetic child (no brain, no confirmatory
seed)."""

import hashlib
import importlib.util
import itertools
import json
import shutil
import sys
from pathlib import Path

import pytest

from snn_data_lake.instruments import aii_confirm as C
from snn_data_lake.instruments import aii_stage_a as A

REPO = Path(C.__file__).resolve().parents[3]


def test_selfcheck_runs():
    C.selfcheck()


def test_r2_patch_hashes_match_the_registered_table():
    for cname, chash, sname, shash in C.R2.values():
        C.patch_file(REPO, cname, chash)
        C.patch_file(REPO, sname, shash)
    with pytest.raises(RuntimeError, match="no r3"):
        C.patch_file(REPO, "K-EI.r2.patch", "0" * 16)


def _stage_a(
    tmp_path,
    pick="K-EI",
    blob="7442e394bcbe",
    seeds=A.STAGE_A_SEEDS,
    name="stage_a.jsonl",
    want=None,
):
    p = tmp_path / name
    rows = [dict(pins=A.REGISTERED_PINS, code_blob=blob + "0" * 52)]
    rows += [dict(seed=s, ra3=True, want=want or pick) for s in seeds] + [dict(selection=pick)]
    p.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return p


@pytest.fixture(autouse=True)
def select_from_rows(monkeypatch):
    monkeypatch.setattr(A, "select", lambda rows: rows[0]["want"])


def _yes(cand, orig):
    return True


def test_the_read_refuses_without_e5_an_existing_file_a_bad_stage_a_or_red_seed(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(C, "E5_RULING", None)  # the pre-ruling (gate) mode, kept as record
    sa = _stage_a(tmp_path)
    with pytest.raises(RuntimeError, match="E5"):
        C.read_confirm(tmp_path / "a.jsonl", sa)
    (tmp_path / "b.jsonl").write_text("{}\n")
    with pytest.raises(RuntimeError, match="read once"):
        C.read_confirm(tmp_path / "b.jsonl", sa, e5=_yes)
    with pytest.raises(RuntimeError, match="RED_SEED"):
        C.read_confirm(tmp_path / "r.jsonl", sa, e5=_yes, red_seed=8501)
    bad = [
        _stage_a(tmp_path, pick="K-HS", name="1"),
        _stage_a(tmp_path, pick="VOID (RA-3)", name="2"),
        _stage_a(tmp_path, blob="000000000000", name="3"),
        _stage_a(tmp_path, seeds=A.STAGE_A_SEEDS[:-1], name="4"),
        tmp_path / "missing.jsonl",
        _stage_a(tmp_path, pick="K-EI", want="K-BF", name="6"),  # the rows give another pick
    ]
    for p in bad:
        with pytest.raises(RuntimeError, match="stage-A"):
            C.read_confirm(tmp_path / "c.jsonl", p, e5=_yes)
    assert (
        C.stage_a_pick(_stage_a(tmp_path, pick="K-BF", blob="bf21fd4d214f", name="5"))[0] == "K-BF"
    )


def test_provenance_refuses_a_shadow_package_or_another_interpreter(tmp_path):
    src = Path(C.__file__).resolve().parents[2]
    prov = C.provenance()
    C.check_provenance(src, prov)
    shadow = tmp_path / "snn_data_lake"
    (shadow / "plasticity").mkdir(parents=True)
    for m in C.STACK_MODULES:
        (shadow / "plasticity" / f"{m}.py").write_bytes(
            (src / "snn_data_lake" / "plasticity" / f"{m}.py").read_bytes()
        )
    with pytest.raises(RuntimeError, match="provenance"):
        C.check_provenance(tmp_path, prov)  # same stack bytes, another import root
    with pytest.raises(RuntimeError, match="provenance"):
        C.check_provenance(src, dict(prov, stack=dict(prov["stack"], plasticity_rule_stack="0")))
    with pytest.raises(RuntimeError, match="gil"):
        C.check_provenance(src, dict(prov, gil_enabled=not prov["gil_enabled"]))


def test_q_twin_holds_on_this_tree():
    assert C.q_twin()


_E3 = None


def _e3():
    global _E3
    if _E3 is None:
        e3 = C.e3_deltas()
        _E3 = (e3, *C.e3_reds(e3))
    return _E3


def _fake(cand_stable, orig_stable=lambda s: False, bare_stable=lambda s: True, sham_differs=()):
    e3, e3_reds, ulp = _e3()

    def child(src, job):
        kind = job["kind"]
        if kind == "once_orig":
            z = dict.fromkeys(A.MECHS, 0.0)
            e4 = dict(ran=sorted(C.selfcheck_sources(REPO / "src")), failed=[])
            return dict(e3=e3, rd3=z, rd3b=z, q_twin=True, e3_reds=e3_reds, ulp=ulp, e4=e4)
        if kind == "once":
            e4 = dict(ran=sorted(C.selfcheck_sources(REPO / "src")), failed=[])
            return dict(e3=e3, e4=e4, rd1=False, rd2=False, q_twin=True)
        if kind == "q_twin":
            return dict(q_twin=True)
        if kind == "b8":
            return dict(ok=True)
        s = job["seed"]
        if kind == "e5":
            return dict(rest=dict(a=1.0, priv=1.0), night=dict(a=0.0, priv=1.0))
        e2 = dict.fromkeys(C.E2_ARMS, True)
        if kind == "seed_orig":
            e1 = dict(stable=orig_stable(s), record="r", weights="w")
            return dict(
                e1=e1,
                bare=dict(stable=bare_stable(s)),
                three_off={},
                e2=e2,
                harness={},
                reported={},
            )
        if kind == "seed_cand":
            return dict(e1=dict(stable=cand_stable(s)), e2=e2, harness={})
        return dict(
            e1=dict(
                stable=orig_stable(s), record="r", weights="w" + ("x" if s in sham_differs else "")
            )
        )

    return child


@pytest.fixture
def no_fetch(monkeypatch):
    monkeypatch.setattr(
        A, "main_blobs", lambda repo: {f: A.MAIN_BLOBS[f][-1] for f in A.PINNED_FILES}
    )
    monkeypatch.setattr(
        A, "run_header", lambda repo, blobs, epochs: dict(dirty=False, epochs=epochs)
    )
    monkeypatch.setattr(A, "file_pins", lambda: A.REGISTERED_PINS)  # runner logic, not live bytes


def test_a_changed_pinned_file_or_main_is_refused(tmp_path, monkeypatch):
    """DATED 2026-12-22 (A and B): stage B's live pin and main checks still fire (planted copy)."""
    live = Path(A.__file__).resolve().parents[1]
    root = tmp_path / "snn_data_lake"
    for f in A.PINNED_FILES:
        (root / f).parent.mkdir(parents=True, exist_ok=True)
        (root / f).write_bytes((live / f).read_bytes())
    monkeypatch.setattr(A, "__file__", str(root / "instruments" / "aii_stage_a.py"))
    monkeypatch.setattr(A, "REGISTERED_PINS", A.file_pins())
    A.assert_pins(A.REGISTERED_PINS)  # the unchanged copy passes
    out, sa = tmp_path / "x.jsonl", _stage_a(tmp_path)
    for f in A.PINNED_FILES:
        was = (root / f).read_bytes()
        (root / f).write_bytes(was + b"# planted\n")
        with pytest.raises(RuntimeError, match="differ from the registered pins"):
            C.read_confirm(out, sa, repo=REPO, e5=_yes)
        (root / f).write_bytes(was)
        moved = {g: A.MAIN_BLOBS[g][-1] for g in A.PINNED_FILES} | {f: "0" * 12}
        monkeypatch.setattr(A, "main_blobs", lambda repo, moved=moved: moved)
        with pytest.raises(RuntimeError, match="VOID .main moved a pinned file"):
            C.read_confirm(out, sa, repo=REPO, e5=_yes)
    assert not out.exists()


def _lines(p):
    return [json.loads(x) for x in Path(p).read_text().splitlines()]


def test_met_at_the_first_look(tmp_path, no_fetch):
    out = tmp_path / "met.jsonl"
    got = C.read_confirm(out, _stage_a(tmp_path), repo=REPO, child=_fake(lambda s: True), e5=_yes)
    lines = _lines(out)
    assert got == "MET" and lines[0]["pick"] == "K-EI" and lines[0]["design"]["eff"] == [8, 10, 12]
    assert lines[-1]["seeds_read"] == 10 and [r["seed"] for r in lines[2:12]] == list(
        range(8100, 8110)
    )


def test_e5_failing_everywhere_reads_not_met_at_the_cap(tmp_path, no_fetch, monkeypatch):
    monkeypatch.setattr(C, "E5_RULING", None)  # the pre-ruling (gate) mode, kept as record
    out = tmp_path / "e5.jsonl"
    got = C.read_confirm(
        out,
        _stage_a(tmp_path, "K-BF"),
        repo=REPO,
        child=_fake(lambda s: True),
        e5=lambda c, o: False,
    )
    assert got == "NOT MET, powered" and _lines(out)[-1]["seeds_read"] == 30


def test_rd4_voids_when_the_original_solves(tmp_path, no_fetch):
    got = C.read_confirm(
        tmp_path / "v.jsonl",
        _stage_a(tmp_path, "K-EI"),
        repo=REPO,
        child=_fake(lambda s: True, lambda s: True),
        e5=_yes,
    )
    assert got.startswith("VOID (RD-4")


def test_rd6_sham_mismatch_voids_at_once(tmp_path, no_fetch):
    out = tmp_path / "s.jsonl"
    got = C.read_confirm(
        out,
        _stage_a(tmp_path, "K-COMP"),
        repo=REPO,
        child=_fake(lambda s: True, sham_differs={8103}),
        e5=_yes,
    )
    assert got.startswith("VOID (RD-6") and _lines(out)[-1]["seeds_read"] == 4


def test_a_red_that_does_not_fire_halts_before_any_seed(tmp_path, no_fetch):
    fake = _fake(lambda s: True)

    def child(src, job):
        r = fake(src, job)
        return dict(r, rd1=True) if job["kind"] == "once" else r

    out = tmp_path / "h.jsonl"
    got = C.read_confirm(out, _stage_a(tmp_path), repo=REPO, child=child, e5=_yes)
    assert got.startswith("HALT") and "rd1" in got and _lines(out)[-1]["seeds_read"] == 0


def _failing(fake, tree_kind, seed=None):
    """Wrap a fake child so `tree_kind` = (tree, kind) raises (at `seed`, if given)."""

    def child(src, job):
        tree = Path(src).name
        if (tree, job["kind"]) == tree_kind and seed in (None, job.get("seed")):
            raise RuntimeError("planted child error")
        return fake(src, job)

    return child


@pytest.fixture
def named_trees(monkeypatch):
    names = itertools.cycle(("orig", "cand", "sham"))
    monkeypatch.setattr(C, "make_tree", lambda repo, patch=None: Path("/nowhere") / next(names))
    monkeypatch.setattr(C, "tree_pins", lambda src: {})
    monkeypatch.setattr(C, "e4_ok", lambda e4, c, o: not e4["failed"])
    real = C.selfcheck_sources
    monkeypatch.setattr(C, "selfcheck_sources", lambda src: real(REPO / "src"))


def _read(tmp_path, child, name):
    out = tmp_path / name
    return C.read_confirm(out, _stage_a(tmp_path), repo=REPO, child=child, e5=_yes), _lines(out)


def test_child_error_rules(tmp_path, no_fetch, named_trees):
    fake = _fake(lambda s: True)
    got, lines = _read(tmp_path, _failing(fake, ("cand", "seed_cand"), 8102), "c.jsonl")
    assert (
        got == "MET" and not lines[4]["passed"] and "cand_error" in lines[4]
    )  # seed 8102 does not pass
    assert lines[-1]["x"] == 9 and lines[-1]["parts"]["e1"] == 9
    for tree, kind, want in (
        ("sham", "seed_sham", "VOID (RD-6"),
        ("orig", "seed_orig", "VOID (the original"),
        ("orig", "e5", "VOID (the original"),
        ("cand", "b8", "VOID (B8"),
        ("cand", "once", "HALT"),
    ):
        got, lines = _read(tmp_path, _failing(fake, (tree, kind)), f"{tree}-{kind}.jsonl")
        assert got.startswith(want), (tree, kind, got)
        assert lines[-1]["seeds_read"] == 0


def test_e4_red_stops_before_any_seed_as_not_met(tmp_path, no_fetch, named_trees):
    fake = _fake(lambda s: True)

    def child(src, job):
        r = fake(src, job)
        if job["kind"] == "once":
            r = dict(r, e4=dict(r["e4"], failed=["plasticity_rule_stack._retention_selfcheck: x"]))
        return r

    got, lines = _read(tmp_path, child, "e4.jsonl")
    assert got == "NOT MET (fails E3/E4 on the designed input)" and lines[-1]["seeds_read"] == 0


def test_rd6_covers_e5(tmp_path, no_fetch, named_trees):
    fake = _fake(lambda s: True)

    def child(src, job):
        r = fake(src, job)
        if Path(src).name == "sham" and job["kind"] == "e5" and job["seed"] == 8101:
            r = dict(r, rest=dict(a=1.0, priv=0.75))
        return r

    got, lines = _read(tmp_path, child, "rd6e5.jsonl")
    assert got.startswith("VOID (RD-6") and lines[-1]["seeds_read"] == 2


def test_e3_tolerance_and_reds():
    e3, reds, ulp = _e3()
    assert C.e3_pass(ulp, e3) and C.e3_pass(e3, e3)
    assert e3["scaling"] == 0.0 and e3["scaling_alone"] > 50 and 4.9 < e3["scaling_eioff"] < 4.92
    assert not any(C.e3_pass(r, e3) for r in reds.values())
    tau = C.E3_TAU * e3["q"]
    assert not C.e3_pass(dict(e3, ei=e3["ei"] - 2 * tau), e3)


def test_fixture_v1_codes_have_disjoint_early_synapses():
    from snn_data_lake.sensorimotor.rank_order_coding import rank_code

    xa, xp = C.e5_codes()
    assert len(xa) == len(xp) == C.E5_M and C.e5_codes() == (xa, xp)

    def early(xs):
        return set().union(*({i for i, t in enumerate(rank_code(x)) if t < C.E5_EARLY} for x in xs))

    assert early(xa) <= set(range(26)) and early(xp) <= set(range(26, 52))
    assert C.E5_REST == 448 and C.E5_BOUTS == 7 and C.E5_DELTA is None and C.E5_READER is None


def _r(a, p, na=0.0, np=1.0):
    return dict(rest=dict(a=a, priv=p), night=dict(a=na, priv=np), priv_after_b=1.0)


def test_e5_holds_reads_the_rest_within_delta():
    o = _r(0.75, 1.0)
    assert C.e5_holds(_r(0.75, 1.0, 0.0, 0.0), o, 0.0)  # the night is reported, never deciding
    assert not C.e5_holds(_r(0.6875, 1.0), o, 0.0) and C.e5_holds(_r(0.6875, 1.0), o, 1 / 16)
    assert not C.e5_holds(_r(1.0, 0.875), o, 1 / 16)
    with pytest.raises(RuntimeError, match="delta"):
        C.e5_holds(o, o)


def _cal(n=12, twin_gap=(0.0,), n1=lambda i: _r(0.0, 1.0, 0.0, 1.0)):
    rows = []
    for i in range(n):
        o = _r(0.875, 0.9375, 0.5, 0.75)
        g = twin_gap[i % len(twin_gap)]
        rows.append(
            dict(
                seed=i,
                orig=o,
                orig2=o,
                twin=_r(0.875 - g, 0.9375),
                P1=_r(1.0, 1.0, 1.0, 1.0),
                N1=n1(i),
                N2=_r(0.0, 1.0, 0.0, 1.0),
                N3=_r(0.0, 0.0, 0.0, 0.0),
                N5=_r(0.875, 0.0, 0.5, 0.0),
            )
        )
    return rows


def test_e5_calibration_rule():
    assert C.e5_calibrate(_cal())[0] == 0.0
    # twin within 1/16 on 11 of 12 and 2/16 on one: 11/12 >= 90% at 1/16
    assert C.e5_calibrate(_cal(twin_gap=(1 / 16,) * 11 + (2 / 16,)))[0] == 1 / 16
    d, checks = C.e5_calibrate(_cal(n1=lambda i: _r(0.875, 1.0, 0.0, 1.0)))
    assert (
        d is None and not checks["consolidation_off_fails"]
    )  # consolidation-off passes: not an instrument
    rows = _cal()
    rows[3] = dict(rows[3], orig2=_r(0.875, 0.875, 0.5, 0.75))
    assert C.e5_calibrate(rows)[0] is None  # the same seed twice differs
    rows = _cal()
    rows[0] = dict(rows[0], P1=_r(1.0, 1.0, 0.9375, 1.0))
    d, checks = C.e5_calibrate(rows)
    assert checks["p1_recovers_and_keeps"] is False
    assert C.e5_check_detail(rows, d, checks)["p1_recovers_and_keeps"] == dict(
        ok=False, n_ok=11, failed=[0]
    )
    assert C.e5_calibrate(_cal(n=11))[0] is None


def test_original_self_check_red_halts(tmp_path, no_fetch, named_trees):
    fake = _fake(lambda s: True)

    def child(src, job):
        r = fake(src, job)
        if job["kind"] == "once_orig":
            r = dict(
                r, e4=dict(r["e4"], failed=["plasticity_rule_stack._stability_selfcheck: env"])
            )
        return r

    got, lines = _read(tmp_path, child, "origsc.jsonl")
    assert (
        got.startswith("HALT") and "orig_selfchecks_green" in got and lines[-1]["seeds_read"] == 0
    )


def test_e5_calibration_fails_when_the_original_itself_loses_b_priv():
    rows = _cal()
    rows = [dict(r, orig=_r(0.875, 0.0, 0.5, 0.0), orig2=_r(0.875, 0.0, 0.5, 0.0)) for r in rows]
    delta, checks = C.e5_calibrate(rows)
    assert delta is None and checks["n5_fails"] is False


def test_e5_cal_read_refuses_and_close_appends_once(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(C, "e5_cal_header", lambda repo, block: dict(seeds=list(block)))
    with pytest.raises(RuntimeError, match="claimed block"):
        C.e5_cal_read(tmp_path / "x.jsonl", C.E5_CAL_SEEDS[:-1])
    rows = iter(_cal(n=16))
    out = tmp_path / "cal.jsonl"
    C.e5_cal_read(out, C.E5_CAL_SEEDS, row=lambda s: dict(next(rows), seed=s))
    with pytest.raises(RuntimeError, match="read once"):
        C.e5_cal_read(out, C.E5_CAL_SEEDS, row=lambda s: {})
    assert len(_lines(out)) == 17
    text = out.read_text()
    sealed = tmp_path / "sealed.jsonl"
    sealed.write_text("".join(text.splitlines(keepends=True)[1:]))
    sha = hashlib.sha256(sealed.read_bytes()).hexdigest()
    with pytest.raises(RuntimeError, match="not the sealed"):
        C.e5_cal_close(out, sealed)
    other = tmp_path / "other.jsonl"
    other.write_text(text.replace('"priv": 0.9375', '"priv": 0.875', 1))
    capsys.readouterr()
    with pytest.raises(RuntimeError, match="nothing computed"):
        C.e5_cal_close(other, sealed, sha)
    assert capsys.readouterr().out == "unequal: [50600]\n"
    assert len(_lines(other)) == 17  # nothing appended
    assert C.e5_cal_close(out, sealed, sha)[0] == 0.0 and _lines(out)[-1]["delta"] == 0.0
    with pytest.raises(RuntimeError, match="differ"):
        C.e5_cal_close(out, sealed, sha)  # already closed


def test_the_sealed_first_read_is_committed_as_bytes():
    raw = (REPO / C.E5_SEALED).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == C.E5_SEALED_SHA and len(raw.splitlines()) == 16


def test_e5_fallback_applies_only_when_n5_alone_fails_because_the_original_loses_b_priv():
    lost = [dict(r, orig=_r(0.875, 0.0, 0.5, 0.0), orig2=_r(0.875, 0.0, 0.5, 0.0)) for r in _cal()]
    delta, checks = C.e5_calibrate(lost)
    assert [k for k, v in checks.items() if not v] == ["n5_fails"]
    applies, fb = C.e5_fallback(lost, delta, checks)
    assert applies and fb["delta_a"] == 0.0 and all(fb["checks_a"].values())
    assert C.e5_check_detail(lost, delta, checks)["n5_fails"]["n_ok"] == 0
    # another failure as well (P1 drops B_priv): no fallback, (c) as written
    worse = [dict(r, P1=_r(1.0, 0.5, 1.0, 0.5)) for r in lost]
    assert C.e5_fallback(worse, *C.e5_calibrate(worse)) == (False, None)
    # nothing failing: no fallback
    assert C.e5_fallback(_cal(), *C.e5_calibrate(_cal())) == (False, None)


def test_report_mode_e5_leaves_the_conjunction_and_reads_all_30_after_met(
    tmp_path, no_fetch, named_trees
):
    fake = _fake(lambda s: True)

    def child(src, job):
        r = fake(src, job)
        if job["kind"] == "e5" and Path(src).name == "cand":
            r = _r(0.0, 0.0)  # far below the original on both reads: would fail any E5 gate
        return r

    out = tmp_path / "rep.jsonl"
    got = C.read_confirm(out, _stage_a(tmp_path), repo=REPO, child=child, e5_ruling="report")
    lines = _lines(out)
    assert got == "MET" and lines[0]["e5_ruling"] == "report"  # E5 decides nothing
    seeds = [x["seed"] for x in lines if "seed" in x]
    assert seeds == list(C.CONFIRM_SEEDS) and sum(1 for x in lines if x.get("e5_only")) == 20
    summ = next(x["e5_summary"] for x in lines if "e5_summary" in x)
    assert summ["n"] == 30 and summ["measured_change"] and summ["routing"].startswith("HOLD")
    assert lines[-1]["e5_routing"].startswith("HOLD") and lines[-1]["seeds_read"] == 10


def test_e5_summary_interval():
    o = _r(0.5, 0.5)
    same = C.e5_summary([(o, o)] * 5)
    assert same["a"]["ci95"] == [0.0, 0.0] and not same["measured_change"]
    mixed = [(_r(0.5 + d, 0.5), o) for d in (0.1, -0.1, 0.05, -0.05, 0.0)]
    s = C.e5_summary(mixed)
    assert s["a"]["ci95"][0] < 0 < s["a"]["ci95"][1] and not s["measured_change"]
    assert C.e5_summary([(_r(0.5, 0.4 + 0.01 * i), o) for i in range(3)])["measured_change"]
    up = C.e5_summary(
        [(_r(0.6 + 0.01 * i, 0.5), o) for i in range(3)]
    )  # above the original: also held
    assert up["measured_change"] and up["routing"].startswith("HOLD")
    gain = C.e5_summary([(_r(0.5, 0.6 + 0.01 * i), o) for i in range(3)])  # B_priv up, A unchanged
    assert gain["routing"].startswith("HOLD") and gain["note"].startswith("B_priv moved without A")
    assert up["note"] is None


def test_undecided_e5_refuses_stage_b(tmp_path, monkeypatch):
    assert C.E5_RULING == "report"  # Luan's ruling, 2026-12-21 15:08Z
    monkeypatch.setattr(C, "E5_RULING", None)
    with pytest.raises(RuntimeError, match="undecided"):
        C.read_confirm(tmp_path / "u.jsonl", _stage_a(tmp_path))


def test_fixed_epoch_teaching_records_first_stable_and_keeps_going():
    import random

    class U:
        def __init__(self):
            self.n = 0

        def interact(self, x, label):
            self.n += 1

        def respond(self, x):
            return "L" if self.n >= 6 else "M"

    u = U()
    assert C._e5_teach_fixed(u, [(1, "L"), (2, "L")], random.Random(0), 64) == 3 and u.n == 128
    assert C._e5_teach_fixed(U(), [(1, "X")], random.Random(0), 4) is None
    assert C.E5_B_EPOCHS == 64 and C.E5_CAL2_SEEDS == tuple(range(50800, 50816))


def _row64(i, orig_a=0.4, n1=0.0, twin=0.0, p1=1.0):
    j = 0.05 * ((i % 3) - 1)

    def r(a):
        return dict(rest=dict(a=a, priv=0.0), night=dict(a=0.0, priv=0.0), eb=3)

    o = r(orig_a)
    return dict(
        seed=i, orig=o, orig2=o, twin=r(orig_a + twin + j), N1=r(n1 + j), N2=r(n1 - j), P1=r(p1 + j)
    )


def test_r9_calibration_checks():
    ok, checks, report = C.e5_calibrate_b64([_row64(i) for i in range(16)])
    assert ok, checks
    assert report["orig_rest_priv_zero"] == 16 and abs(report["orig_mean_rest_a"] - 0.4) < 1e-12
    ok, checks, _ = C.e5_calibrate_b64([_row64(i, n1=0.4) for i in range(16)])
    assert not ok and not checks["n1_below"] and not checks["n2_below"]
    ok, checks, _ = C.e5_calibrate_b64([_row64(i, twin=0.2) for i in range(16)])
    assert not ok and not checks["twin_contains_zero"]
    ok, checks, _ = C.e5_calibrate_b64([_row64(i, p1=0.0) for i in range(16)])
    assert not ok and not checks["p1_not_below"]


def test_e5_summary_names_the_lost_correction_reading():
    o = _r(0.5, 0.5)
    s = C.e5_summary([(_r(0.5, 0.5), o) for _ in range(3)])
    assert s["reading"]["a"].startswith("lost corrections") and s["reading"]["priv"].startswith(
        "retention"
    )
    assert (
        "lost correction" in s["label"]
        and "B_priv = retention of the newest task" in s["label"]
        and "r7" in s["label"]
    )


def test_b8_runs_in_every_scratch_tree():
    """Fold 21: the tree held only src/, so every Brain build in it raised (two baselines missing)
    and B8 would have VOIDed the block at its first seed. Exposed dev seed 8000; needs the native
    module and no GIL."""
    if sys._is_gil_enabled() or importlib.util.find_spec("snn_data_lake._native") is None:
        pytest.skip("a full Brain needs the native module on a free-threaded interpreter")
    trees = [C.make_tree(REPO)]
    try:
        trees += [C.make_tree(REPO, C.patch_file(REPO, r[0], r[1])) for r in C.R2.values()]
        for t in trees:
            assert C.run_child(t, dict(kind="b8", seed=8000))["ok"]
    finally:
        for t in trees:
            shutil.rmtree(t.parent, ignore_errors=True)
