"""G10 X1 B5 (design g10-heldout-exam-DESIGN-1215.md sec 12 A-3): the pinned board block and its
learner-free TSHUF screen table. No sitting, no learner: the block's seeds stay unspent."""

import io
import json
from pathlib import Path

import pytest

from snn_data_lake.growth.growth_loop import SEED_BLOCK
from snn_data_lake.instruments import hx_exam as hx
from snn_data_lake.instruments import sealed_exam as se
from snn_data_lake.readout import taught_problems as tp

TABLE = (
    Path(__file__).resolve().parents[1]
    / "specs/022-unified-brain-arc/evidence/g10-heldout-exam/b5-screen-table.json"
)


def test_b5_the_block_is_pinned_12_plus_12_disjoint_and_inside_g3s_seed_block():
    read, reserve = hx.BLOCK
    assert read == tuple(range(9830, 9842)) and reserve == tuple(range(9842, 9854))
    assert len(set(read)) == 12 and len(set(reserve)) == 12 and not set(read) & set(reserve)
    lo, hi = SEED_BLOCK
    assert all(lo <= s < hi for s in (*read, *reserve))


def test_b5_each_counted_rule_is_assigned_twice_and_rule_for_reads_the_pinned_block():
    table = hx.assign(hx.BLOCK[0])
    assert sorted(table.values()) == sorted(hx.COUNTED * 2)
    for seed, rule in table.items():
        assert hx.rule_for(seed) == (rule, "counted")
    assert hx.rule_for(9842, replaces=9840) == (table[9840], "reserve")
    with pytest.raises(ValueError):
        hx.rule_for(9842)  # a reserve names the read seed it replaces
    assert hx.rule_for(9829)[1] == "dev" and hx.rule_for(9854)[1] == "dev"


def test_b5_the_committed_screen_table_equals_a_recompute():
    data = json.loads(TABLE.read_text(encoding="utf-8"))
    assert data["block"] == [list(hx.BLOCK[0]), list(hx.BLOCK[1])]
    assert data["table"] == hx.screen_table()
    assert data["tshuf_shift"] == hx.TSHUF_SHIFT == 4  # a shift change moves every sent digest too


def test_b5_the_reserve_order_is_pinned_9840_takes_9842():
    assert hx.reserve_due([]) == (9840, 9842)
    table = hx.assign(hx.BLOCK[0])
    opened = {"kind": "opened", "problem": tp.HX_ID}
    rows = [dict(opened, seed=9842, replaces=9840)]
    assert hx.reserve_due(rows) is None  # 9840 replaced; no later NOT READ yet
    late = sorted(s for s in hx.BLOCK[0] if s != 9840)[:2]
    for s in reversed(late):  # later NOT READs take reserves in the order their closed rows land
        rows.append({"kind": "closed", "seed": s, "rule_source": "counted", "abandoned": True})
    rep, res = hx.reserve_due(rows)
    assert rep == late[1]
    assert res == min(s for s in hx.BLOCK[1] if s != 9842 and hx.tshuf_screen(s, table[late[1]]))


def test_b5_serve_refuses_off_order_and_screened_out_seeds_on_the_real_block(tmp_path, monkeypatch):
    store = tmp_path / "exam"
    store.mkdir()
    base = {"problem": tp.HX_ID, "split": "validation", "cap": 120, "tag": "a"}

    def sit(**job):
        se.serve(
            store,
            tmp_path / "home",
            io.StringIO(json.dumps(dict(base, **job)) + "\n"),
            io.StringIO(),
        )

    with pytest.raises(se.Unsealed, match="screened out"):
        sit(seed=9840)  # the counted screen-out is never opened
    for bad in (9844, 9850):  # screened out under NOT_X_OR_T
        with pytest.raises(se.Unsealed, match="screened out"):
            sit(seed=bad, replaces=9840)
    with pytest.raises(se.Unsealed, match="pinned order"):
        sit(seed=9843, replaces=9840)  # passes the screen but 9842 is due first
    seen = []
    monkeypatch.setattr(se, "_append", lambda st, row: seen.append(row))  # stop after the check
    try:
        sit(seed=9842, replaces=9840)
    except (
        Exception
    ) as exc:  # past the reserve checks the scorer goes on to sit: any later stop is fine
        assert not isinstance(exc, se.Unsealed), exc
    assert seen and seen[0]["rule_source"] == "reserve" and seen[0]["rule"] == "NOT_X_OR_T"


def test_b5_the_default_tally_counts_9840_not_read_on_the_screen():
    reads = [
        {
            "seed": s,
            "rule": r,
            "rule_source": "counted",
            "replaces": None,
            "tag": "a",
            "not_read": None,
            "apparatus_red": False,
        }
        for s, r in hx.assign(hx.BLOCK[0]).items()
        if s != 9840
    ]
    assert hx.tally(reads)["per_rule"]["NOT_X_OR_T"]["not_read"] == {"tshuf_screen": 1}


def test_b5_c6_catches_a_read_of_the_screen_table():
    assert not hx.check_c6("open('specs/x/g10-heldout-exam/b5-screen-table.json')")["ok"]


def test_b5_an_opened_pairing_sits_again_under_another_tag_and_order_still_holds(
    tmp_path, monkeypatch
):
    """Round-2 fold B1: 9842-for-9840 opened under tag a sits again under tag b without re-checking
    the order; a new off-order pairing is still refused after it."""
    store = tmp_path / "exam"
    store.mkdir()
    base = {"problem": tp.HX_ID, "split": "validation", "cap": 120}
    se._append(store, dict(base, tag="a", seed=9842, kind="opened", replaces=9840))
    for s in (9831, 9830):  # later NOT READs land in this order: 9831 is due first
        se._append(
            store,
            dict(base, tag="a", seed=s, kind="closed", rule_source="counted", abandoned=True),
        )

    def sit(**job):
        se.serve(
            store,
            tmp_path / "home",
            io.StringIO(json.dumps(dict(base, **job)) + "\n"),
            io.StringIO(),
        )

    seen = []
    real_append = se._append
    monkeypatch.setattr(se, "_append", lambda st, row: seen.append(row))  # stop after the check
    try:
        sit(tag="b", seed=9842, replaces=9840)
    except Exception as exc:  # past the reserve checks any later stop is fine
        assert not isinstance(exc, se.Unsealed), exc
    assert seen and seen[0]["tag"] == "b" and seen[0]["rule"] == "NOT_X_OR_T"
    monkeypatch.setattr(se, "_append", real_append)
    assert hx.reserve_due(se.read_scores(store)) == (9831, 9843)
    with pytest.raises(se.Unsealed, match="pinned order"):
        sit(tag="b", seed=9843, replaces=9830)  # 9831 is due before 9830


def test_b5_a_reserve_screened_out_under_one_rule_stays_free_for_another():
    """Round-2 fold B2: 9844 is screened out under NOT_X_OR_T (9840's rule), passes OR (9831's)."""
    table = hx.assign(hx.BLOCK[0])
    assert not hx.tshuf_screen(9844, table[9840]) and hx.tshuf_screen(9844, table[9831])
    opened = {"kind": "opened", "problem": tp.HX_ID}
    closed = {"kind": "closed", "rule_source": "counted", "abandoned": True}
    rows = [
        dict(opened, seed=9842, replaces=9840),
        dict(closed, seed=9830),
        dict(closed, seed=9831),
        dict(opened, seed=9843, replaces=9830),
    ]
    assert hx.reserve_due(rows) == (9831, 9844)
