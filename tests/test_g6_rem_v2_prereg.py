"""G6 (e): the REM v2 adoption screen's driver (docs/handoff/G6-REM-V2-PREREG-DRAFT-1221.md).

Reds for the pinned blob, the fixture, the counted-block guard and both adoption branches. Never
reads the counted block 50640-50647."""

import pytest

from snn_data_lake.instruments import g6_rem_v2_prereg as m


@pytest.fixture(scope="module")
def P():
    m.RUN["P"] = m.load_pinned()
    return m.RUN["P"]


def test_self_check_runs(P):
    assert m.main([]) == 0


def test_the_pinned_blob_is_in_heads_own_tree():
    """Reviewer C F1: the counted read's aii_confirm bytes live in this repo's tree (the record
    folder), so main alone reproduces it; the blob id is the one the counted read used."""
    import subprocess

    tree = subprocess.run(
        ["git", "ls-tree", "-r", "HEAD", "docs/handoff/g6-rem-v2-screen-1221/"],
        cwd=m._repo_root(),
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert f"blob {m.AII_BLOB}\t" in tree


def test_the_pinned_blob_refuses_a_different_hash(monkeypatch):
    monkeypatch.setattr(m, "AII_BLOB", "0" * 40)
    with pytest.raises(RuntimeError, match="absent|mismatch"):
        m.load_pinned()


def test_learner_red_and_fixture_disjointness(P):
    assert m.incumbent_red(61000)
    u = m.incumbent(61000)
    xa, xp, xc = m.v1c_codes(P)
    assert m.disjoint_red(P, u, xa, xp, xc)
    xc_bad = [x[:52] + list(x[:26]) for x in xa]  # planted: C reuses A's early inputs
    assert not m.disjoint_red(P, u, xa, xp, xc_bad)


@pytest.mark.parametrize(
    "argv", [["--seeds", "50640"], ["--seeds", "50639-50641"], ["--seeds", "61000", "--counted"]]
)
def test_the_counted_block_refuses_any_partial_or_mislabelled_run(argv, P):
    with pytest.raises(SystemExit, match="refused"):
        m.main(argv)


def _rec(seed, **arms):
    base = {"A": 0.0, "B_priv": 0.5, "B_shared": 1.0, "C_priv": 1.0}
    rec = {"seed": seed, "ring": {"A": 0, "B_overlap": 0, "B_priv": 0, "C": 16, "other": 48}}
    for arm in ("twin", "v1", "v2"):
        rec[arm] = {**base, **arms.get(arm, {})}
    return rec


def test_branch_r_candidate_needs_three_a_gains_and_none_below():
    recs = [_rec(s, v2={"A": 0.25}) for s in range(3)] + [_rec(s) for s in range(3, 8)]
    assert m.verdicts(recs)["R"] == "CANDIDATE"
    recs[7]["v2"]["A"] = -0.01  # planted: one seed below
    assert m.verdicts(recs)["R"] == "NOT ADOPTED"


def test_a_gain_the_twin_also_shows_is_noise_limited():
    recs = [_rec(s, v2={"A": 0.25}, twin={"A": 0.25}) for s in range(3)] + [
        _rec(s) for s in range(3, 8)
    ]
    assert m.verdicts(recs)["R"] == "NOISE-LIMITED"


def test_branch_l_counts_a_up_with_b_shared_down_as_a_lost_correction():
    recs = [_rec(s, v2={"B_priv": 0.75}) for s in range(3)] + [_rec(s) for s in range(3, 8)]
    v = m.verdicts(recs)
    assert v["L"] == "CANDIDATE" and v["L_outside_ring_gain_seeds"] == [0, 1, 2]
    recs[5]["v2"].update(A=0.5, B_shared=0.5)  # planted: v2 undoes B's correction on one seed
    v = m.verdicts(recs)
    assert v["L"] == "NOT ADOPTED" and v["L_lost_corrections"] == [5]
    assert v["adopted"] is None


def test_a_twin_that_moves_b_shared_labels_not_adopted_noise_limited():
    recs = [_rec(s, twin={"B_shared": 0.5}) for s in range(2)] + [_rec(s) for s in range(2, 8)]
    assert m.verdicts(recs)["L"] == "NOT ADOPTED (noise-limited)"


def test_read_reds_catch_plans_that_differ_beyond_the_rem_name():
    p1 = ['{"profile":"staged-bout.v1","seed":1,"stages":[["nrem",128,null],["rem",64,null]]}']
    p2 = ['{"profile":"staged-bout.v2","seed":1,"stages":[["nrem",128,null],["rem_v2",64,null]]}']
    arm = {"deposit_calls": 3, "stub_calls": 0}
    off = {"deposit_calls": 3, "stub_calls": 3}
    rec = {
        "v1": {**arm, "payloads": p1},
        "v2": {**arm, "payloads": p2},
        "v1_off": off,
        "v2_off": off,
    }
    reds = m.read_reds(rec)
    assert reds.pop("v1_twice_equal") is None  # reviewer A: no rerun = not run, never True
    assert all(reds.values())
    rec["v2"]["payloads"] = [p2[0].replace("128", "127")]  # planted: a budget differs
    assert not m.read_reds(rec)["plans_differ_only_in_rem"]


def test_after_retirement_any_seeded_run_is_refused_by_name_before_work(monkeypatch):
    """Reviewer D: rem_v2 retired + counted block spent -> main refuses any --seeds first."""
    monkeypatch.setattr(m, "load_pinned", lambda: pytest.fail("work started"))
    for argv in (["--seeds", "61000"], ["--seeds", "50640-50647", "--counted"]):
        with pytest.raises(SystemExit, match="rem_v2 retired.*spent"):
            m.main(argv)


def test_after_retirement_the_driver_cannot_write_a_new_rem_v2_plan(P):
    """2026-12-21 (A+B): the real NEW_PLANS_REFUSED refuses the driver's new v2 nights."""
    with pytest.raises(ValueError, match="retired for new plans"):
        m.read_seed(61000)


@pytest.mark.pool
def test_one_smoke_seed_reads_and_its_reds_hold(P, monkeypatch):
    from snn_data_lake.engine import staged_sleep_bout as ssb

    monkeypatch.setattr(ssb, "NEW_PLANS_REFUSED", frozenset())  # pre-line state, test only
    rec = m.read_seed(61000)
    assert all(m.read_reds(rec, rerun=m.read_seed(61000)).values())
    assert set(rec["v2"]["relaxed"]) == {i for i in range(9)} and rec["v1"]["relaxed"] == {}
