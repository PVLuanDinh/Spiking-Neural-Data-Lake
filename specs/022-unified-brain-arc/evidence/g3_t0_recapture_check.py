"""Condition 2 of the 469c7678 T0 re-capture (WAKE-STORE-ROTATION-READERS-1205.md section 7a):
old-vs-new differences must be confined to ADDED view keys plus the eight listed keys; row 1
(consolidation_acc) must read 1.0 on every arm; every field outside the view except the wall clock
must be unchanged. Prints old and new values of every changed key (condition 3) and exits 1 on any
other change.

Amendment (2026-12-11, A+B): snap.derived.coverage_total and coverage_exempt move with the module
count and are judged by _census_delta against git, not by this list. Every snap.derived.coverage_*
key must move by exactly tests/test_grower.py::_census_delta(old base_commit).

    PYTHONPATH="src;tests" python g3_t0_recapture_check.py <old.json> <new.json>
"""

import json
import sys

LISTED = {
    f"{v}{k}"
    for v in ("state.", "snap.cognition.")
    for k in ("consolidation_acc", "self_state.surprise", "self_surprise_gen", "reliability")
}
ROW1 = ("state.consolidation_acc", "snap.cognition.consolidation_acc")
WALL_CLOCK = {"snap.t"}  # tests/test_g3_t0_baseline.py WALL_CLOCK
OUTSIDE_IGNORED = {"view", "wall_s"}  # the wall clock is T0's one known nondeterminism


def main(old_p, new_p):
    old, new = (json.loads(open(p, encoding="utf-8").read()) for p in (old_p, new_p))
    by = lambda d: {(a["seed"], a["arm"]): a for a in d["arms"]}  # noqa: E731
    bo, bn = by(old), by(new)
    from test_grower import _census_delta

    census = {f"snap.derived.coverage_{c}": d for c, d in _census_delta(old["base_commit"]).items()}
    bad = []
    if set(bo) != set(bn):
        bad.append(f"arm set differs: {sorted(set(bo) ^ set(bn))}")
    changed = {}
    for k in sorted(set(bo) & set(bn)):
        o, n = bo[k], bn[k]
        for f in sorted((set(o) | set(n)) - OUTSIDE_IGNORED):
            if o.get(f) != n.get(f):
                bad.append(f"{k} field {f} moved (outside the view)")
        ov, nv = o["view"], n["view"]
        for key in sorted(set(ov) | set(nv)):
            if key not in ov:
                continue  # an added key: admitted
            if key not in nv:
                bad.append(f"{k} view key {key} removed")
            elif key in census:
                if nv[key] != ov[key] + census[key]:
                    bad.append(f"{k} census {key}: {ov[key]} -> {nv[key]}, delta {census[key]}")
            elif ov[key] != nv[key]:
                changed.setdefault(key, []).append((list(k), ov[key], nv[key]))
                if key not in LISTED and key not in WALL_CLOCK:
                    bad.append(f"{k} unlisted view key {key}: {ov[key]!r} -> {nv[key]!r}")
        for r in ROW1:
            if r in nv and float(nv[r]) != 1.0:
                bad.append(f"{k} row 1 {r} = {nv[r]!r}, not 1.0")
    if old.get("bare_pins") != new.get("bare_pins"):
        bad.append("bare_pins moved")
    print(
        json.dumps({"census_delta": census, "changed": changed, "bad": bad}, indent=1, default=str)
    )
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
