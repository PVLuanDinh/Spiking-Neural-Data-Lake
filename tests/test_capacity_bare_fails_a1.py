"""G10 capacity bare-fails, dated amendment 1 to PC-A's construction (A+B Dec 6 02:19Z).
Smoke reads use seed 11 only; no fixture seed is read here."""

import pytest

from snn_data_lake.instruments import g10_shared_weights as sw
from snn_data_lake.readout import problem_generator_pure as pg


def test_the_purity_digest_ignores_the_encode_record_and_a_read_keeps_it_equal():
    learner = sw.build(11, sw.BF_CELL)
    pid = pg.all_ids("cap4r", 0)[0]
    texts = [pg.text(it) for it in pg.items(pid)]
    learner.route_text(texts[0])
    full, pure = sw.learner_digest(learner), sw.learning_digest(learner)
    learner.route_text(texts[1])  # a learning-off read of another text
    assert sw.learning_digest(learner) == pure
    assert sw.learner_digest(learner) != full  # the encode record moved (why-look A3)
    learner.learn_turn(texts[0], None, feedback=pg.label(pg.items(pid)[0]))
    assert sw.learning_digest(learner) != pure  # learning does move it


def test_the_purity_digest_is_the_full_state_minus_exactly_the_encode_record():
    # A's condition (Dec 6 02:26Z): built by subtraction, not by a keep-list
    learner = sw.build(11, sw.BF_CELL)
    pid = pg.all_ids("cap4r", 0)[0]
    learner.route_text(pg.text(pg.items(pid)[0]))
    state = sw.learner_state(learner)
    assert "_fixture_active" in state and "_fixture_filler" in state
    pure = {k: v for k, v in state.items() if k not in ("_fixture_active", "_fixture_filler")}
    assert sw.learning_digest(learner) == sw.state_digest(pure)
    assert sw.state_digest(state) != sw.state_digest(pure)
    assert set(state) - set(pure) == {"_fixture_active", "_fixture_filler"}


@pytest.mark.parametrize(
    "path",
    [
        ("stack", "_ei", "_ctrl"),
        ("stack", "_homeo", "_cell"),
        ("stack", "_intr", "_ip"),
        ("stack", "_short", "_syn"),
        ("stack", "_meta", "_bcm"),
        ("stack", "_cons", "_cas"),
    ],
)
def test_learnable_state_outside_the_old_keep_list_moves_the_purity_digest(path):
    learner = sw.build(11, sw.BF_CELL)
    before = sw.learning_digest(learner)
    obj = learner
    for name in path[:-1]:
        obj = getattr(obj, name)
    row = getattr(obj, path[-1])
    row[0] = [x + 1 for x in row[0]] if isinstance(row[0], list) else ("planted", row[0])
    assert sw.learning_digest(learner) != before


def test_pca_a1_full_cover_at_the_margin_with_ratios_and_the_static_read():
    row = sw.pca_a1_row(11, pg.all_ids("cap4", 0)[0])
    assert row["units"] == 4 and row["static"]["solved"] is True
    for it in row["items"]:
        assert it["margin_bound_met"] and it["margin_tolerance"] == 1e-6
        assert it["deposit_ratio"] == pytest.approx(it["margin_bound"] / sw.MEASURED_DEPOSIT)
    assert sw.MEASURED_DEPOSIT == 0.031 and row["low_margin"] == []
    assert "learning_digest_after" in row and "digest_after" in row


def test_a_bound_at_or_below_the_measured_deposit_never_passes_silently(monkeypatch):
    monkeypatch.setattr(sw, "MEASURED_DEPOSIT", 10.0)  # planted: every bound now sits below it
    row = sw.pca_a1_row(11, pg.all_ids("cap4", 0)[0])
    assert len(row["low_margin"]) == 4 and row["pca_solved"] is False
    assert row["why"] == "MARGIN AT OR BELOW THE MEASURED DEPOSIT"


def test_the_amendment_has_its_own_command_seeds_and_rows_file(monkeypatch, tmp_path):
    assert sw.BF_A1_FIXTURE == ((49502, 0), (49503, 0), (49504, 1), (49505, 1))  # SEEDS.md line 106
    assert not {7, 8900} & {s for s, _ in sw.BF_A1_FIXTURE}
    with pytest.raises(ValueError):
        sw.run_bare_fails_a1(str(tmp_path / "a.jsonl"), 7, 0)  # an exposed seed
    monkeypatch.setattr(sw, "BF_A1_FIXTURE", ((11, 0),))
    with pytest.raises(ValueError, match="rows file"):
        sw.run_bare_fails_a1(
            "specs/022-unified-brain-arc/evidence/g10-capacity-bare-fails/rows.jsonl", 11, 0
        )
    monkeypatch.setattr(sw, "floor_row", lambda s, p: {"floor_fault": False, "floor_solved": False})
    monkeypatch.setattr(sw, "pca_a1_row", lambda s, p: {"pca_solved": True})
    out = str(tmp_path / "a.jsonl")
    sw.run_bare_fails_a1(out, 11, 0)
    with pytest.raises(ValueError, match="already"):
        sw.run_bare_fails_a1(out, 11, 0)


def test_the_amendment_reading_expects_every_served_id_of_its_own_pairs(monkeypatch):
    monkeypatch.setattr(sw, "BF_A1_FIXTURE", ((11, 0), (12, 1)))
    rows = [
        {"seed": s, "id": pid, "floor_fault": False, "pca_solved": True}
        for s, w in sw.BF_A1_FIXTURE
        for f in pg.CAPACITY
        for pid in pg.all_ids(f, w)
    ]
    assert sw.bare_fails_reading(rows, sw.BF_A1_FIXTURE)["label"] == "BOTH HALVES SHOWN"
    assert sw.bare_fails_reading(rows[1:], sw.BF_A1_FIXTURE)["label"] == "INCOMPLETE"
    rows[0] = dict(rows[0], pca_solved=False)
    assert sw.bare_fails_reading(rows, sw.BF_A1_FIXTURE)["label"] == "BLIND"
