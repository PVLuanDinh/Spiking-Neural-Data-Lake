"""P4c closed zones (A+B 2026-12-11, PR 23 certify): docs/ and specs/ hold frozen evidence drivers
run in place, named exactly in the baseline. Any other .py there fails the gate, at any count."""

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# 2026-12-15 (fix-ulg on the PR 89 batch head): a swap at 6 -- the PR 81 G4 T2 PC-X dev drivers
# in, the six names whose files the P4c promotions/retirements removed out (see _closed_reason)
SPECS = [
    "specs/022-unified-brain-arc/evidence/g4-t2-cascade/dev/keep_margin.py",
    "specs/022-unified-brain-arc/evidence/g4-t2-cascade/dev/one_witness.py",
    "specs/022-unified-brain-arc/evidence/g4-t2-cascade/dev/reach_check.py",
    "specs/022-unified-brain-arc/evidence/g4-t2-cascade/dev/reach_check_k.py",
    "specs/022-unified-brain-arc/evidence/g4-t2-cascade/dev/run_one_cell.py",
    "specs/022-unified-brain-arc/evidence/g4-t2-cascade/dev/run_one_cell_r4.py",
]


def _gate():
    spec = importlib.util.spec_from_file_location("p4c_ratchet", ROOT / "tools/p4c_ratchet.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _baseline():
    return json.loads((ROOT / "tools/p4c_ungoverned_baseline.json").read_text(encoding="utf-8"))


def test_the_closed_lists_are_exact_and_carry_their_reason():
    b = _baseline()
    assert b["_closed_zones"]["specs"] == SPECS
    # 23 -> 50: hand edit 2026-12-15, landing batch PR 89 (+34 PR 31/86 evidence drivers, -7 gone)
    assert len(b["_closed_zones"]["docs"]) == b["zones"]["docs"] == 50
    assert all("*" not in p for z in b["_closed_zones"].values() for p in z)
    reason = "frozen evidence drivers, run in place; moving changes pinned bytes"
    assert reason in b["_closed_reason"]


def test_any_other_py_in_a_closed_zone_fails_even_at_equal_count():
    g, b = _gate(), _baseline()
    live = {z: list(p) for z, p in b["_closed_zones"].items()}
    assert g.closed_violations(live, b) == []
    for zone in ("docs", "specs"):
        swapped = {**live, zone: live[zone][1:] + [f"{zone}/new_driver.py"]}
        assert g.closed_violations(swapped, b) == [(zone, f"{zone}/new_driver.py")]


def test_the_live_tree_holds_only_the_listed_files():
    g, b = _gate(), _baseline()
    zones = g.census(ROOT)[0]
    assert g.closed_violations(zones, b) == []
