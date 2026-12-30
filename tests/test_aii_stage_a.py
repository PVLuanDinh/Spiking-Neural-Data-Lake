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
    """Fold 19 (B): make_reader refuses a learner with the posed band, posed_out or capture set."""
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


# DATED 2026-12-22 (A and B; the stage-A read is recorded): the pins below are the RECORD's. Main's
# learner file moves on, so no test here asks the live file to equal them; both runners still do,
# before any read (test_a_changed_pinned_file_or_main_is_refused, here and in test_aii_confirm.py).
RECORD = "specs/022-unified-brain-arc/evidence/aii-reads/stage-a-8000-8007.jsonl"
RECORD_SHA = "f5d7027223172ba92230129c8475764920d4f01e43aad6d6311cbd6521174108"


def test_the_stage_a_record_is_the_committed_read_on_the_registered_pins():
    import hashlib
    import json
    from pathlib import Path

    raw = (Path(A.__file__).resolve().parents[3] / RECORD).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == RECORD_SHA
    lines = [json.loads(x) for x in raw.splitlines()]
    assert lines[0]["pins"] == A.REGISTERED_PINS
    assert tuple(r["seed"] for r in lines[1:-1]) == A.STAGE_A_SEEDS
    assert lines[-1] == {"selection": A.select(lines[1:-1])}


def test_a_changed_pinned_file_or_main_is_refused(tmp_path, monkeypatch):
    from pathlib import Path

    import pytest

    live = Path(A.__file__).resolve().parents[1]
    root = tmp_path / "snn_data_lake"
    for f in A.PINNED_FILES:
        (root / f).parent.mkdir(parents=True, exist_ok=True)
        (root / f).write_bytes((live / f).read_bytes())
    monkeypatch.setattr(A, "__file__", str(root / "instruments" / "aii_stage_a.py"))
    monkeypatch.setattr(A, "REGISTERED_PINS", A.file_pins())
    A.assert_pins(A.REGISTERED_PINS)  # the unchanged copy passes
    out = tmp_path / "x.jsonl"
    for f in A.PINNED_FILES:
        was = (root / f).read_bytes()
        (root / f).write_bytes(was + b"# planted\n")
        with pytest.raises(RuntimeError, match="differ from the registered pins"):
            A.read_stage_a(out)
        (root / f).write_bytes(was)
        moved = {g: A.MAIN_BLOBS[g][-1] for g in A.PINNED_FILES} | {f: "0" * 12}
        monkeypatch.setattr(A, "main_blobs", lambda repo, moved=moved: moved)
        with pytest.raises(RuntimeError, match="VOID .main moved a pinned file"):
            A.read_stage_a(out)
    assert not out.exists()


def test_stage_a_read_refuses_an_existing_file_other_seeds_and_other_epochs(tmp_path):
    import pytest

    out = tmp_path / "a.jsonl"
    out.write_text(
        '{"partial": true}\n'
    )  # a crashed read: kept, never resumed (Fold 19 crash rule)
    with pytest.raises(RuntimeError, match="goes back to A and B"):
        A.read_stage_a(out)
    with pytest.raises(RuntimeError, match="exactly"):
        A.read_stage_a(tmp_path / "b.jsonl", seeds=(8100,))
    with pytest.raises(RuntimeError, match="E = 400 only"):
        A.read_stage_a(tmp_path / "c.jsonl", epochs=40)
    assert not (tmp_path / "b.jsonl").exists() and not (tmp_path / "c.jsonl").exists()


def test_stage_a_read_writes_the_header_first_and_a_crash_leaves_the_partial_file(
    tmp_path, monkeypatch
):
    """No brain: synthetic seed summaries; the main blobs are the registered ones (no fetch)."""
    import json
    from pathlib import Path

    import pytest

    monkeypatch.setattr(
        A, "main_blobs", lambda repo: {f: A.MAIN_BLOBS[f][-1] for f in A.PINNED_FILES}
    )
    monkeypatch.setattr(A, "file_pins", lambda: A.REGISTERED_PINS)  # runner logic, not live bytes
    row = dict(
        v_full=4.0,
        raw_sum=1.0,
        n_cs=200,
        ra1_max=0.0,
        loss={"ei": 3.6, "bf": 0.4, "scaling": 0.0, "intrinsic": 0.0},
        shap={"ei": 0.8, "bf": 0.2, "scaling": 0.0},
        final_weights=[[0.0]],
    )
    repo = Path(A.__file__).resolve().parents[3]
    out = tmp_path / "ok.jsonl"
    pick = A.read_stage_a(
        out, repo=repo, summarize=lambda s, e: dict(row, seed=s), plain=lambda s, e: [[0.0]]
    )
    lines = [json.loads(x) for x in out.read_text().splitlines()]
    head = lines[0]
    assert pick == "K-EI" and lines[-1] == {"selection": "K-EI"} and len(lines) == 10
    assert (
        head["pins"] == A.REGISTERED_PINS and head["epochs"] == 400 and len(head["main_sha"]) == 40
    )
    assert set(head) >= {"code_blob", "main_blobs", "head", "tree", "env"}
    # RA-3 failing on one seed VOIDs the selection
    flip = iter([[[1.0]]] + [[[0.0]]] * 7)
    out2 = tmp_path / "ra3.jsonl"
    assert (
        A.read_stage_a(
            out2, repo=repo, summarize=lambda s, e: dict(row, seed=s), plain=lambda s, e: next(flip)
        )
        == "VOID (RA-3)"
    )

    # a crash mid-read leaves the header and the finished rows; the same command then refuses
    def boom(s, e):
        if s == 8003:
            raise KeyboardInterrupt
        return dict(row, seed=s)

    out3 = tmp_path / "crash.jsonl"
    with pytest.raises(KeyboardInterrupt):
        A.read_stage_a(out3, repo=repo, summarize=boom, plain=lambda s, e: [[0.0]])
    assert len(out3.read_text().splitlines()) == 4  # header + 8000-8002
    with pytest.raises(RuntimeError, match="goes back to A and B"):
        A.read_stage_a(out3, repo=repo, summarize=boom, plain=lambda s, e: [[0.0]])


def test_select_tie_and_shapley_sign_flip_fall_to_k_comp():
    """A's low: a pick needs BOTH shares > 0.5 on every seed (strict: no tie); an exact
    0.5/0.5 split and a mechanism whose Shapley value is negative (share 0) both fall to K-COMP."""
    base = dict(v_full=4.0, raw_sum=1.0, n_cs=200, ra1_max=0.0)
    tie = dict(
        base,
        loss={"ei": 2.0, "bf": 2.0, "scaling": 0.0, "intrinsic": 0.0},
        shap={"ei": 0.5, "bf": 0.5, "scaling": 0.0},
    )
    assert A.select([tie] * 8) == "K-COMP"
    phi, share = A.shapley(
        {
            frozenset(s): v
            for s, v in {
                (): 0.0,
                ("ei",): -1.0,
                ("bf",): 3.0,
                ("scaling",): 0.0,
                ("ei", "bf"): 2.0,
                ("ei", "scaling"): -1.0,
                ("bf", "scaling"): 3.0,
                ("ei", "bf", "scaling"): 2.0,
            }.items()
        }
    )
    assert phi["ei"] < 0 and share["ei"] == 0.0 and abs(share["bf"] - 1.0) < 1e-12
    flip = dict(base, loss={"ei": 3.6, "bf": 0.4, "scaling": 0.0, "intrinsic": 0.0}, shap=share)
    assert A.select([flip] * 8) == "K-COMP"  # sequential says E/I, Shapley says not: no pick


def test_seed_summary_wires_v_shapley_and_selection_inputs():
    """A synthetic runner (no brain): each mechanism removes its own share."""
    own = {"ei": 2.0, "bf": 1.0, "scaling": 0.0}

    def fake(seed, subset, epochs):
        mechs = set(A.MECHS) if subset == "full" else set() if subset == "bare" else set(subset)
        net = 1.0 - sum(
            own[m] for m in mechs
        )  # R = net/raw with raw 1 per deposit -> V = sum of own
        tail = [
            dict(
                call=k,
                turn="correct_single",
                raw_db=1.0,
                net_db=net,
                stage={"ei": -own["ei"], "bf": -own["bf"], "scaling": 0.0, "intrinsic": 0.0},
            )
            for k in range(10)
        ]
        return dict(tail=tail, ra1_max=0.0, zero_rows=0, final_weights=[[0.0]])

    row = A.seed_summary(8000, runner=fake)
    assert abs(row["v_full"] - 3.0) < 1e-12 and row["v"]["three_off"] == 0.0
    assert abs(row["shap"]["ei"] - 2 / 3) < 1e-12 and row["n_cs"] == 10
    assert A.select([row] * 8) == "K-EI"
