"""T103 aggregate (reviewers A+B, 2026-12-07): each criterion read only from its section-7 block;
a false from a block it is not assigned to, or an unexplained false tally, is refused. Runs on the
recorded counted verdicts."""

import copy
import importlib.machinery
import importlib.util
from pathlib import Path

import pytest

E = Path(__file__).resolve().parents[1] / "specs/022-unified-brain-arc/evidence/r2-dev-1206"
# kept as .py.txt: an evidence script, not a build (P4c), so the loader is named
_loader = importlib.machinery.SourceFileLoader("t103_aggregate", str(E / "t103_aggregate.py.txt"))
agg = importlib.util.module_from_spec(importlib.util.spec_from_loader("t103_aggregate", _loader))
_loader.exec_module(agg)
DIRS = [E / f"counted-{p}-cloud" for p in ("P1", "P2", "P3")]


def test_the_recorded_blocks_read_met_with_p3_tallies_not_run():
    r = agg.aggregate(agg.load(DIRS))
    assert r["verdict"].startswith("T103 MET, cloud platform")
    assert r["tallies"]["P3"]["O_bout"] == agg.NOT_RUN
    assert all(v is True for p in ("P1", "P2") for v in r["tallies"][p].values())


def test_a_criterion_from_a_block_it_is_not_assigned_to_is_refused():
    blocks = copy.deepcopy(agg.load(DIRS))
    blocks["P3"][0]["R2-c3"] = "RED"  # a P3 line for a criterion P3 does not own
    with pytest.raises(ValueError, match="R2-c3: P3 does not own it"):
        agg.aggregate(blocks)


def test_a_false_tally_without_its_sidecar_is_refused():
    blocks = copy.deepcopy(agg.load(DIRS))
    blocks["P3"] = (blocks["P3"][0], set())
    with pytest.raises(ValueError, match="is false and not named not-applicable"):
        agg.aggregate(blocks)


def test_an_owned_criterion_that_does_not_pass_is_refused():
    blocks = copy.deepcopy(agg.load(DIRS))
    blocks["P2"][0]["R2-c6"] = "RED"
    with pytest.raises(ValueError, match="R2-c6: P2 owns it"):
        agg.aggregate(blocks)


def test_blocks_on_unequal_or_partly_unnamed_perception_are_never_joined():
    """C4 (PR 59 trace): a block's verdict carries the perception record its seeds shared; blocks
    whose records differ, or where one block names one and another does not, are refused."""
    real = {"tier": "eprop-snn", "real": True, "audio": False, "assets": {}}
    for other in (dict(real, tier="stdlib"), None):
        blocks = agg.load(DIRS)
        for part in blocks:
            blocks[part][0]["perception"] = real
        blocks["P2"][0]["perception"] = other
        with pytest.raises(ValueError, match="perception"):
            agg.aggregate(blocks, "machine platform, real tier")


def test_the_reading_names_the_platform_and_the_shared_perception():
    real = {"tier": "eprop-snn", "real": True, "audio": False, "assets": {}}
    blocks = agg.load(DIRS)
    for part in blocks:
        blocks[part][0]["perception"] = real
    r = agg.aggregate(blocks, "machine platform (win32), real tier eprop-snn")
    assert r["verdict"].startswith("T103 MET, machine platform (win32), real tier eprop-snn")
    assert r["perception"] == real
