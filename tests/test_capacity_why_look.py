"""G10 capacity PC-A why-look (criteria r0, PR 28 252da20b). Report only; smoke uses seed 11."""

import pytest

from snn_data_lake.instruments import capacity_family as cf
from snn_data_lake.instruments import g10_shared_weights as sw
from snn_data_lake.readout import problem_generator as pg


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
    assert set(row) >= {"A0", "A1", "A2", "A3", "seed", "id"}
    for arm in ("A0", "A1", "A2", "A3"):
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
