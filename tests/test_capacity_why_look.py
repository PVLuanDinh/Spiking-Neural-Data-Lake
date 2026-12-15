"""G10 capacity PC-A why-look (criteria r0, PR 28 252da20b). Report only; smoke uses seed 11."""

import pytest

from snn_data_lake.instruments import capacity_family as cf
from snn_data_lake.instruments import g10_shared_weights as sw
from snn_data_lake.readout import problem_generator_pure as pg


def test_the_margin_sign_agrees_with_the_real_read():
    learner = sw.build(11, sw.BF_CELL)
    for text, label in cf.items(pg.all_ids("cap4r", 0)[0]):
        assert (sw.item_margin(learner, text, label) > 0) == (learner.route_text(text) == label)


def test_full_cover_builds_one_unit_per_item():
    learner = sw.build(11, sw.BF_CELL)
    pid = pg.all_ids("cap4", 0)[0]
    others = [t for o in pg.all_ids("cap4", 0) if o != pid for t, _ in cf.items(o)]
    units, _ = sw.witness_full(learner, cf.items(pid), others)
    assert units is not None and len(units) == 4
    partial, _ = cf.witness(learner, cf.items(pid), others)
    assert len(partial) < 4  # the fresh seed-11 learner reads some item right


def test_a_pass_with_learning_off_moves_nothing():
    row = sw.why_row(11, pg.all_ids("cap4r", 0)[0])
    a3 = row["A3"]
    assert a3["digest_after"] == a3["digest_after_admission"]
    assert row["A1"]["digest_after"] != row["A1"]["digest_after_admission"]


def test_every_arm_reports_per_item_margins_and_flips():
    row = sw.why_row(11, pg.all_ids("cap4", 0)[0])
    assert set(row) == {"A0", "A1", "A2", "A3", "A4", "seed", "id"}
    for arm in ("A0", "A1", "A2", "A3", "A4"):
        r = row[arm]
        assert {"solved", "wrong", "units", "outputs", "items"} <= set(r)
        for it in r["items"]:
            assert {"text", "covered", "margin_fresh", "margin_admitted", "margin_after",
                    "flipped"} <= set(it)  # fmt: skip
    assert all(it["margin_after"] == it["margin_admitted"] for it in row["A0"]["items"])


def test_the_why_look_has_its_own_command_and_never_reruns(monkeypatch, tmp_path):
    out = tmp_path / "why.jsonl"
    with pytest.raises(ValueError):
        sw.run_why_look(str(out), 11, 0)
    monkeypatch.setattr(sw, "why_row", lambda seed, pid: {"seed": seed, "id": pid})
    sw.run_why_look(str(out), 7, 0)
    with pytest.raises(ValueError, match="already"):
        sw.run_why_look(str(out), 7, 0)
    with pytest.raises(ValueError, match="bare-fails"):
        sw.run_why_look("specs/022-unified-brain-arc/evidence/g10-capacity-bare-fails/rows.jsonl",
                        8900, 1)  # fmt: skip


def test_a4_margin_rule_meets_its_bound_on_every_item():
    """A's A4 (A+B ruled M, 02:13Z): one unit per item; every item's admitted margin is at
    least 0.1 x the largest absolute drive on it before admission, or the arm says why not."""
    r = sw._why_arm(11, pg.all_ids("cap4r", 0)[0], True, True, margin=sw.A4_MARGIN)
    assert sw.A4_MARGIN == 0.1
    assert r["units"] == 4 and all(it["margin_bound_met"] for it in r["items"])
    for it in r["items"]:  # one-sided, and the row carries the bound and the tolerance
        assert it["margin_tolerance"] == sw.A4_TOL == 1e-6
        assert it["margin_admitted"] >= it["margin_bound"] * (1 - it["margin_tolerance"])
    assert all(it["margin_admitted"] > 0 for it in r["items"])


def test_a4_reports_when_no_planting_meets_the_margin(monkeypatch):
    monkeypatch.setattr(sw, "_plant_outputs", lambda *a, **k: None)
    r = sw._why_arm(11, pg.all_ids("cap4", 0)[0], True, True, margin=sw.A4_MARGIN)
    assert r["units"] is None and r["why"] == "no planting meets the margin"


def test_the_cap_episode_is_the_bare_probe_text_so_margin_and_read_score_the_same_text():
    problem = pg.resolve(pg.all_ids("cap4", 0)[0])
    for episode in problem.episodes(11, "validation"):
        assert len(episode) == 1 and episode[0].role == "probe"
