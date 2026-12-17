"""Reds for `src/snn_data_lake/instruments/aii_stage_a.py` (A_ii stack-repair stage A, O-3).

Fixture only: no brain run, so no stage-A data is produced before the freeze marker.
"""

import itertools

from snn_data_lake.instruments import aii_stage_a as A


def test_selfcheck_runs():
    A.selfcheck()


def test_capture_is_removed_on_exit():
    st = A._fixture()
    before = dict(vars(st._ei)), dict(vars(st._cons)), dict(vars(st))
    with A.StageCapture(st):
        assert "_compose" in vars(st)
    assert (dict(vars(st._ei)), dict(vars(st._cons)), dict(vars(st))) == before


def test_row_db_signs():
    b, ids = [1.0, 0.0], [0, 1]
    assert A.row_db(0, ids, [0.0, 0.0], [1.0, 5.0], b) == 1.0
    assert A.row_db(1, ids, [0.0, 0.0], [1.0, 5.0], b) == -1.0
    assert A.row_db(2, ids, [0.0, 0.0], [1.0, 5.0], b) == 0.0


def test_absent_mechanism_contributes_zero():
    st = A._fixture(subset=("bf",))
    with A.StageCapture(st) as cap:
        A._drive(st, steps=20)
    for e in cap.log:
        dbs, _ = A.stage_dbs(e, [0, 1], [0.3, -0.1, 0.2, 0.0, 0.5, -0.2])
        assert dbs["ei"] == 0.0 and dbs["scaling"] == 0.0


def test_sequential_shares_ignore_gaining_stages():
    tail = [
        dict(
            turn="correct_single", stage={"scaling": 0.0, "intrinsic": 0.0, "ei": -3.0, "bf": 1.0}
        ),
        dict(turn="error_target", stage={"scaling": -9.0, "intrinsic": 0.0, "ei": 0.0, "bf": 0.0}),
    ]
    loss, share = A.sequential_shares(tail)
    assert (
        loss["ei"] == 3.0 and loss["bf"] == -1.0 and loss["scaling"] == 0.0
    )  # error turns are not counted
    assert share == {"scaling": 0.0, "intrinsic": 0.0, "ei": 1.0, "bf": 0.0}


def test_shapley_efficiency():
    subsets = [frozenset(s) for k in range(4) for s in itertools.combinations(A.MECHS, k)]
    v = {s: (len(s) ** 2) + (0.5 if "bf" in s else 0.0) for s in subsets}
    phi, _ = A.shapley(v)
    assert abs(sum(phi.values()) - (v[frozenset(A.MECHS)] - v[frozenset()])) < 1e-12


def test_classify_turns():
    d = [dict(call=1), dict(call=2), dict(call=2), dict(call=3)]
    A._classify(d)
    assert [x["turn"] for x in d] == [
        "correct_single",
        "error_target",
        "error_loser",
        "correct_single",
    ]


def test_subset_string_is_refused_and_bare_has_no_stack():
    # a bare string once iterated as characters and silently built a three-off stack
    for bad in ("ei", ("ei", "nope")):
        try:
            A.make_reader(8000, bad)
        except ValueError:
            continue
        raise AssertionError(f"subset {bad!r} was accepted")
    assert A.make_reader(8000, "bare").unit.stack is None


def test_classify_voids_a_bad_group():
    for d in (
        [dict(call=1), dict(call=1), dict(call=1)],
        [dict(call=1, d=-1.0), dict(call=1, d=1.0)],
    ):
        try:
            A._classify(d)
        except RuntimeError:
            continue
        raise AssertionError(f"_classify accepted {d}")


def test_pins_are_the_git_blob_content_hash():
    import hashlib
    import subprocess
    from pathlib import Path

    root = Path(A.__file__).resolve().parents[1]
    pins = A.file_pins()
    for rel in A.PINNED_FILES:
        try:
            blob = subprocess.run(
                ["git", "show", f"HEAD:src/snn_data_lake/{rel}"],
                cwd=root,
                capture_output=True,
                check=True,
            ).stdout
        except (OSError, subprocess.CalledProcessError):
            return  # no git checkout (e.g. an installed wheel): nothing to compare
        if (root / rel).read_bytes().replace(b"\r\n", b"\n") == blob:
            assert pins[rel] == hashlib.sha256(blob).hexdigest()


def test_fold19_reader_with_a_posed_path_on_is_refused():
    """Fold 19 (B): make_reader refuses a learner with the posed-reader band, posed_out or capture seam set."""
    import pytest

    from snn_data_lake.instruments import taught_campaign as tc
    from snn_data_lake.readout import taught_problems as tp

    unit = tc.make_reader("incumbent", tp.PROBLEMS["aii"], 8000).unit
    A.check_plain_reader(unit)  # the default learner passes
    for attr, value in (("_g9_reader_band", 0.5), ("_g9_posed_out", ()), ("_g9_capture", [])):
        fresh = tc.make_reader("incumbent", tp.PROBLEMS["aii"], 8000).unit
        setattr(fresh, attr, value)
        with pytest.raises(RuntimeError, match="VOID"):
            A.check_plain_reader(fresh)


def test_main_void_rule_accepts_registered_blobs_and_the_own_landing():
    ok = {f: A.MAIN_BLOBS[f][0] for f in A.PINNED_FILES}
    assert A.main_void(ok) is None
    assert A.main_void(dict(ok, **{"readout/interaction_learning.py": "9fb506c17fb5"})) is None
    landing = {f: A.REGISTERED_PINS[f][:12] for f in A.PINNED_FILES}
    assert A.main_void(landing) is None  # main carries exactly this branch's landing (Fold 15)
    bad = dict(ok, **{"plasticity/plasticity_rule_stack.py": "000000000000"})
    assert A.main_void(bad).startswith("VOID")


def test_registered_pins_hold_on_this_tree():
    A.assert_pins(A.REGISTERED_PINS)


def test_stage_a_read_refuses_a_second_read_and_other_seeds(tmp_path):
    import pytest

    out = tmp_path / "a.jsonl"
    out.write_text("")
    with pytest.raises(RuntimeError, match="read once"):
        A.read_stage_a(out)
    with pytest.raises(RuntimeError, match="exactly"):
        A.read_stage_a(tmp_path / "b.jsonl", seeds=(8100,))


def test_seed_summary_wires_v_shapley_and_selection_inputs():
    """A synthetic runner (no brain): each mechanism present removes its own share of the raw contrast."""
    own = {"ei": 2.0, "bf": 1.0, "scaling": 0.0}

    def fake(seed, subset, epochs):
        mechs = set(A.MECHS) if subset == "full" else set() if subset == "bare" else set(subset)
        net = 1.0 - sum(own[m] for m in mechs)  # R = net/raw with raw 1 per deposit -> V = sum of own
        tail = [
            dict(call=k, turn="correct_single", raw_db=1.0, net_db=net,
                 stage={"ei": -own["ei"], "bf": -own["bf"], "scaling": 0.0, "intrinsic": 0.0})
            for k in range(10)
        ]
        return dict(tail=tail, ra1_max=0.0, zero_rows=0, final_weights=[[0.0]])

    row = A.seed_summary(8000, runner=fake)
    assert abs(row["v_full"] - 3.0) < 1e-12 and row["v"]["three_off"] == 0.0
    assert abs(row["shap"]["ei"] - 2 / 3) < 1e-12 and row["n_cs"] == 10
    assert A.select([row] * 8) == "K-EI"
