"""Commit 8 (2026-12-31): the Part D reader parts the engine uses live in readout/part_d. The four
engine -> instruments.g5_* rows are gone and stay gone; the instruments use the same objects."""

import ast
import inspect
import subprocess
import sys

import pytest

from snn_data_lake.gates import import_manifest as im
from snn_data_lake.instruments import carried_state_campaign, g5_part_d_cells, g5_readout_cells
from snn_data_lake.instruments import inseparable_mapping as mapping
from snn_data_lake.readout import interaction_learning, part_d, posed_problem

COMMIT_8_ROWS = [
    ("engine.brain", "instruments.g5_readout_cells"),
    ("growth.feed_readout", "instruments.g5_readout_cells"),
    ("readout.posed_problem", "instruments.g5_part_d_cells"),
    ("readout.posed_problem", "instruments.g5_readout_cells"),
]


@pytest.mark.parametrize("pair", COMMIT_8_ROWS)
def test_the_commit_8_rows_are_gone_and_a_new_import_reds(pair):
    assert pair not in im.ENGINE_INSTRUMENTS_ALLOWLIST
    sites = im.direction_sites()
    assert pair not in sites and im.direction_reds(sites) == []
    reds = im.direction_reds({**sites, pair: ["x.py:1"]})
    assert len(reds) == 1 and reds[0].startswith(f"NEW {pair[0]} -> {pair[1]}")


def test_the_new_module_imports_nothing_from_instruments():
    names = []
    for node in ast.walk(ast.parse(inspect.getsource(part_d))):
        if isinstance(node, ast.ImportFrom):
            names += [f"{node.module}.{a.name}" for a in node.names]
        elif isinstance(node, ast.Import):
            names += [a.name for a in node.names]
    assert names and not [n for n in names if "instruments" in n], names


def test_the_instruments_use_the_same_objects():
    for name in ("PD_H", "LABEL_ARMS", "PD_MODES", "_learner", "_Drive", "Turn", "CellHalt"):
        assert getattr(g5_part_d_cells, name) is getattr(part_d, name), name
    for name in ("PD_OUTCOME", "PD_POOL_MODES", "PD_POOL_CONFIG", "BrainProducer", "pool_features"):
        assert getattr(g5_readout_cells, name) is getattr(part_d, name), name
    assert g5_part_d_cells.PD_POOL_MODES is part_d.PD_POOL_MODES
    # one source for the pool's tuned values, and one text code
    assert carried_state_campaign.TUNED is part_d.TUNED
    assert part_d.PD_POOL_CONFIG == part_d.TUNED and part_d.PD_POOL_CONFIG is not part_d.TUNED
    assert mapping.code is part_d.code


def test_the_new_module_is_in_the_save_receipt():
    assert part_d.__name__ in posed_problem._source_receipt()


def test_a_save_receipt_loads_no_instrument():
    """The receipt imports each file it names, which no import scan sees. An instrument named there
    is loaded by the engine's first save, and an edit to it refuses every saved reader."""
    code = (
        "import sys; from snn_data_lake.readout import posed_problem as p; r = p._source_receipt();"
        "print([m for m in (*r, *sys.modules) if m.startswith('snn_data_lake.instruments.')])"
    )
    run = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=300)
    assert run.returncode == 0 and run.stdout.split("\n")[-2] == "[]", run.stdout + run.stderr


def test_a_saved_producer_keeps_the_class_name_older_saves_carry():
    """A save names each object's class by module, and a restore refuses another name. The move must
    not lose the saves written before it, nor write saves that an older build cannot read."""
    old = "snn_data_lake.instruments.g5_readout_cells.BrainProducer"
    saved = interaction_learning._encode_state(part_d.BrainProducer(0))
    assert saved["__cls__"] == old
    interaction_learning._merge_state(part_d.BrainProducer(0), saved)
