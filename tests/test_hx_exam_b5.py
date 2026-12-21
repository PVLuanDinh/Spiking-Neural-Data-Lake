"""G10 X1 B5 (design g10-heldout-exam-DESIGN-1215.md sec 12 A-3): the pinned board block and its
learner-free TSHUF screen table. No sitting, no learner: the block's seeds stay unspent."""

import json
from pathlib import Path

import pytest

from snn_data_lake.growth.growth_loop import SEED_BLOCK
from snn_data_lake.instruments import hx_exam as hx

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
