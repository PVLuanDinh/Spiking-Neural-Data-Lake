"""specs/022 T102 (R1): the campaign apparatus (r1-bounded-recall.md A2, A4) -- the generator
and fixture fixes the real brain needed (DRAFT R1-CAMP-A1/A2), then the campaign driver's arms,
controls and aggregation. Brains run in a tmp NORD_HOME; nothing here reads a confirmatory or
reserve seed."""

import importlib
import os
import sys

import pytest

from snn_data_lake.instruments import recall_audit as ra

sys.path.insert(0, os.path.dirname(__file__))
from r1_c8_fixture import TEACH_TARGETS, distractor_events, legacy_teach_records  # noqa: E402

TINY = dict(n_auto=240, boots=3, n_filler=40, filler_bytes=64, capacity=64, counts=ra.TINY_COUNTS)
DEV = 14000  # exposed dev seed (2.8)


def _wl(seed=DEV):
    return ra.make_workload(seed, teach=legacy_teach_records(), learner=distractor_events(), **TINY)


@pytest.fixture
def H(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    from snn_data_lake.substrate import home

    return importlib.reload(home)


def _write(H, wl):
    for r in wl.records:
        if r.episode is None:
            H._log().append(r.blob)
        else:
            H.save_episode(r.episode)


@pytest.mark.parametrize("seed", [DEV, DEV + 1, DEV + 2])
def test_camp_a1_the_learner_journal_keeps_its_chronology_in_the_stream(seed):
    rows = [r.episode for r in _wl(seed).records if r.label in ("teach", "learner")]
    order = [(int(e["session"]), int(e["seq"])) for e in rows]
    assert order == sorted(order) and len(order) == len(legacy_teach_records()) + len(
        distractor_events()
    )


def test_camp_a1_red_a_scattered_journal_closes_the_r2_writer(H):
    """The red the fix answers: the same records with two teach rows swapped refuse at boot."""
    from snn_data_lake.substrate.learner_events import KIND_SPECS, scan_learner_events

    t = legacy_teach_records()
    for e in [t[1], t[0], *t[2:]]:
        assert H.save_episode(e)
    *_rest, receipt = scan_learner_events(tuple(KIND_SPECS), strict=True, return_receipt=True)
    import json

    assert json.loads(receipt)["complete"] is False


def test_camp_a2_an_intact_workload_boots_with_a_session_and_no_r2_fault(H):
    """A2's INTACT arm through the real consumer: no critical refusal, writer open, session
    installed, the teach targets are the live learner's labels (all nine, in its order), and the
    window equals the oracle's. Since R1-CAMP-A2 the legacy rows APPLY at boot (they teach the
    learner): a change in the intact arm's state, not only its labels."""
    from snn_data_lake.engine.brain import make_brain

    wl = _wl()
    _write(H, wl)
    b = make_brain(seed=0, persist=True)
    try:
        assert b._r2_fault is None and b._session is not None
        assert list(TEACH_TARGETS) == list(b.brain._ixn.responses)
        assert b._episode_consolidator.capacity == TINY["capacity"]
        assert b._episode_window == ra.Oracle(wl.records).expected_window(TINY["capacity"])
    finally:
        b.close()


def test_camp_a2_the_unknown_target_row_is_its_own_refusal_arm(H):
    """Reviewer B: the finding kept. Admission passes the row; the boot refuses it: R2 fault, closed
    writer, no session, and its exact cue is a MISS through the real consumer."""
    from r1_c8_fixture import unknown_target_teach_records

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import learner_events as LE

    (row,) = unknown_target_teach_records()
    assert LE._refusal(LE._upcast(row), LE.KIND_SPECS["teach"], False) is None
    assert H.save_episode(row)
    b = make_brain(seed=0, persist=True)
    try:
        assert b._r2_fault is not None and "unknown target" in b._r2_fault["cause"]
        assert b._session is None
        assert b.recall_episode_durable(dict(row), min_conf=1.0)["source"] == "miss"
    finally:
        b.close()


# ---- the campaign driver -----------------------------------------------------------------------
from snn_data_lake.instruments import r1_campaign as rc  # noqa: E402

#: R1-CAMP-A3 (reviewer A): seed 14000 at W_C, recorded after A1/A2 (fixture sha below)
W_C_14000 = "5f6c195d0cea6e25aca5867d64c2c895e82001ae60c817dd966bcf4381c6d65e"


def test_camp_a3_w_c_yields_every_registered_class_count_and_its_pinned_digest():
    from collections import Counter

    wl = rc.workload(DEV)
    assert Counter(c.cls for c in wl.cues) == Counter(ra.DEFAULT_COUNTS)
    o = ra.Oracle(wl.records)
    formed = sum(1 for r in wl.records if r.label == "auto")
    assert formed == 4000  # 3,978 per-boot + 20 None-trap + 2 collision
    assert len(o.recallable()) == 4000 - ra.N_CROSS_BOOT_DUPS  # the duplicates collapse
    assert ra.workload_digest(wl) == W_C_14000


@pytest.mark.parametrize(
    "seeds",
    [[14100], [14108], [14300], [14000, 14100], [13999], [15000], [14000, 14000], []],
)
def test_admission_refuses_held_mixed_outside_and_malformed_blocks(seeds):
    with pytest.raises(rc.CampaignRefused):
        rc.admit(seeds)


def test_admission_runs_exposed_seeds_and_a_held_block_only_with_a_release():
    assert rc.admit([14000, 14200, 14903]) == "exposed"
    assert rc.admit(list(rc.CONFIRMATORY), release={"campaign_done": "x"}) == "held"


@pytest.fixture(scope="module")
def tiny_seed(tmp_path_factory):
    """One whole TINY-shape seed through every arm and the new-process re-ask (dev seed 14000)."""
    home_dir = tmp_path_factory.mktemp("r1home")
    old = os.environ.get("NORD_HOME")
    os.environ["NORD_HOME"] = str(home_dir)
    try:
        from snn_data_lake.substrate import home

        importlib.reload(home)
        yield rc.run_seed(DEV, shape=TINY, log=lambda *_: None)
    finally:
        if old is None:
            os.environ.pop("NORD_HOME", None)
        else:
            os.environ["NORD_HOME"] = old


def test_a_tiny_seed_reads_b1_b2_b5_and_a_clean_restore(tiny_seed):
    r = tiny_seed
    assert r["kind"] == "exposed" and r["session"] is not None
    assert r["restore"]["ok"] and r["restore"]["expected"] == TINY["capacity"]
    assert r["B1"] and r["B1_incumbent"] and r["B2"] and r["B5"] and r["B5_window"]
    for arm in ("incumbent", "scan_only", "successor", "successor_deep"):
        t = r["tables"][f"{arm}@1.0"]
        assert sum(v["L"] for v in t.values()) == 0 and sum(v["F"] for v in t.values()) == 0, arm
    # the neuters attribute: with the deep scan gone the nonresident classes are lost
    nd = r["tables"]["neuter_deep@1.0"]
    assert nd["C3"]["L"] == nd["C3"]["n"]


def _rows(r, arm):
    return list(r["rows"][(arm, 1.0)])


def _required(r):
    return rc.deep_required(None, _rows(r, "neuter_deep"))


def test_red_a_successor_refusing_a_present_c7_cue_fails_b1_but_not_inside_a_fault_arm(tiny_seed):
    wl = rc.workload(DEV, TINY)
    o = ra.Oracle(wl.records)
    rows = _rows(tiny_seed, "successor")
    i = next(k for k, x in enumerate(rows) if x.cue.cls == "C7")
    rows[i] = ra.Row(rows[i].cue, "REFUSED", "deep", 0.0, None)
    ok, t = rc.b1(o, rows, _required(tiny_seed))
    assert not ok and t["C7"]["L"] == 1
    ok_faulted, _ = rc.b1(o, rows, _required(tiny_seed), faulted=True)
    assert ok_faulted


def test_red_a_planted_working_tier_false_leaves_b1_on_deep_answers_unchanged(tiny_seed):
    wl = rc.workload(DEV, TINY)
    o = ra.Oracle(wl.records)
    rows = _rows(tiny_seed, "successor")
    i = next(k for k, x in enumerate(rows) if x.tier == "working")
    rows[i] = ra.Row(rows[i].cue, "FALSE", "working", 0.0, None)
    assert rc.b1(o, rows, _required(tiny_seed))[
        0
    ]  # D-a: an incumbent finding, not a successor null
    assert sum(v["F"] for v in ra.tally(o, rows).values()) == 1  # but the chain table shows it


def test_red_b2_a_different_member_of_the_match_set_fails(tiny_seed):
    succ = _rows(tiny_seed, "successor_deep")
    scan = _rows(tiny_seed, "scan_only")
    i = next(k for k, x in enumerate(succ) if x.cue.cls == "C5")
    j = next(k for k, x in enumerate(succ) if k != i and x.episode and x.episode != succ[i].episode)
    succ[i] = ra.Row(succ[i].cue, succ[i].outcome, succ[i].tier, 0.0, succ[j].episode)
    ok, bad = rc.b2(succ, scan)
    assert not ok and bad == [i]


def test_red_b5_a_child_answer_that_differs_fails(tiny_seed):
    rows = _rows(tiny_seed, "incumbent")
    other = list(rows)
    other[0] = ra.Row(
        rows[0].cue, None, "deep" if rows[0].tier != "deep" else "window", 0.0, rows[0].episode
    )
    assert rc.b5(rows, rows)[0] and not rc.b5(rows, other)[0]


def test_red_the_restore_census_flags_a_boot_whose_lake_read_raised(H, monkeypatch):
    from snn_data_lake.engine.brain import make_brain

    wl = rc.workload(DEV, TINY)
    rc.materialize(wl)
    o = ra.Oracle(wl.records)

    def boom(*a, **k):
        raise OSError("planted boot read failure")

    monkeypatch.setattr(H, "load_episodes", boom)
    b = make_brain(seed=0, persist=True)
    try:
        c = rc.restore_census(b, o, TINY["capacity"])
    finally:
        b.close()
    assert c["restored"] == 0 and c["expected"] == TINY["capacity"] and not c["ok"]


def test_camp_a1_a_seed_that_boots_refused_is_void_and_never_scored(H, monkeypatch):
    from r1_c8_fixture import unknown_target_teach_records

    assert H.save_episode(unknown_target_teach_records()[0])  # the lake now boots refused
    monkeypatch.setattr(rc, "materialize", lambda wl: "planted")
    monkeypatch.setattr(ra, "i2_check", lambda *a, **k: True)
    with pytest.raises(rc.SeedVoid):
        rc.run_seed(DEV, shape=TINY, new_process=False, log=lambda *_: None)
