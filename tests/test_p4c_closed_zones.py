"""P4c closed zones (A+B 2026-12-11, PR 23 certify): docs/ and specs/ hold frozen evidence drivers
run in place, named exactly in the baseline. Any other .py there fails the gate, at any count."""

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPECS = [
    "specs/022-unified-brain-arc/evidence/gap4_step11_refusal_count_1205.py",
    "specs/022-unified-brain-arc/evidence/growth_stop_copy_read_1205.py",
    "specs/022-unified-brain-arc/evidence/retention_forgetting_fixture_1205.py",
    "specs/022-unified-brain-arc/evidence/retention_fresh_block_1205.py",
    "specs/022-unified-brain-arc/evidence/t13_dev_block_1205.py",
    "specs/022-unified-brain-arc/evidence/t13_smoke_9950_1205.py",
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
