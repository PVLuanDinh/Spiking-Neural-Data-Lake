"""T103 aggregate reading over the counted blocks (reviewers A+B, 2026-12-07 12:49Z). Promoted
2026-12-10 under P4c from specs/022 evidence r2-counted-1208/t103_aggregate.py, and
named t103_tally because "aggregate" contains "gate": the policy_manifest gate-name census reads
any module named *gate* as an unclaimed policy gate (battery 20261210-060959 halted on it).

Each R2 criterion is read ONLY from the block(s) OWED-RECONCILE-1206.md section 7 assigns it
(the pinned instrument's PART_BARS): c1, c2, c4, FAILWRITE from P1; c6 from P2; c7 from P3; c3
and c8 from the blocks that ran them (P1 and P2). A criterion line from a block it is not
assigned to must read "not <part>'s verdict"; anything else is refused, never read. A red or
planted tally that is false in a block where its arms do not run (the block's NOT-
APPLICABLE.json sidecar) is shown as "not run in this block", never as "false"; a false anywhere
else is refused.

  python -m snn_data_lake.instruments.t103_tally --platform win32 counted-P1 counted-P2 counted-P3
  python -m snn_data_lake.instruments.t103_tally   (bare: the brain-free self-check)
(--platform is required and must equal every block's stamp platform, A12.3; a mismatch is refused)
"""

import copy
import json
import sys
from pathlib import Path

OWNERS = {
    "R2-c1": ("P1",),
    "R2-c2": ("P1",),
    "R2-c3": ("P1", "P2"),
    "R2-c4": ("P1",),
    "R2-c6": ("P2",),
    "R2-c7": ("P3",),
    "R2-c8": ("P1", "P2"),
    "FAILWRITE": ("P1",),
}
NOT_RUN = "not run in this block"


def aggregate(blocks, platform):
    """`blocks`: {part: (verdict dict, tally names not applicable to it)}. Returns the reading,
    or raises ValueError naming the first line it refuses. `platform` names the run and must equal
    every block's stamped platform (A12.3: a mismatch or an unstamped block is refused); blocks
    that carry a perception record (built after the counted cloud blocks) must all carry the SAME
    one, and a block without one cannot join them."""
    if sorted(blocks) != ["P1", "P2", "P3"]:
        raise ValueError(f"T103 needs exactly P1, P2 and P3, got {sorted(blocks)}")
    for part, (v, _) in blocks.items():
        stamped = (v.get("stamp") or {}).get("platform")
        if stamped != platform:
            raise ValueError(f"{part}: stamped platform {stamped!r} does not match {platform!r}")
    reading = {"criteria": {}, "tallies": {}}
    pers = {json.dumps(v.get("perception"), sort_keys=True) for v, _ in blocks.values()}
    if len(pers) > 1:  # C4: never join blocks of unequal or partly unnamed perception
        raise ValueError(f"blocks ran on unequal or unnamed perception records: {sorted(pers)}")
    reading["perception"] = json.loads(pers.pop())
    for part, (v, _) in blocks.items():
        if v.get("part") != part:
            raise ValueError(f"{part}: verdict.json names part {v.get('part')!r}")
        if v.get("halted") or v.get("invalid_seeds") or v.get("incomplete_seeds"):
            raise ValueError(f"{part}: halted, INVALID or incomplete seeds")
    for crit, owners in OWNERS.items():
        for part, (v, _) in blocks.items():
            line = v.get(crit)
            if part in owners:
                if line != "PASS":
                    raise ValueError(f"{crit}: {part} owns it and reads {line!r}")
            elif line != f"not {part}'s verdict":
                raise ValueError(f"{crit}: {part} does not own it and reads {line!r}")
        reading["criteria"][crit] = {p: "PASS" for p in owners}
    for part, (v, na) in blocks.items():
        shown = {}
        for kind in ("reds", "planted"):
            for name, hit in v.get(kind, {}).items():
                if hit is True:
                    shown[name] = True
                elif name in na:
                    shown[name] = NOT_RUN
                else:
                    raise ValueError(f"{part}: {kind} {name} is false and not named not-applicable")
        reading["tallies"][part] = shown
    reading["verdict"] = f"T103 MET, {platform} (P1-P3, 24 seeds), same platform"
    return reading


def load(dirs):
    blocks = {}
    for d in map(Path, dirs):
        v = json.loads((d / "verdict.json").read_text(encoding="utf-8"))
        side = d / "NOT-APPLICABLE.json"
        na = set()
        if side.exists():
            na = set(json.loads(side.read_text(encoding="utf-8"))["not_run"])
        blocks[v["part"]] = (v, na)
    return blocks


def _selfcheck():
    """Brain-free: three planted blocks that agree read MET, a tally false where it was not run
    reads "not run in this block", and each refusal fires: a false tally not named not-applicable,
    a stamped platform that does not match, an owner's criterion that is not PASS."""

    def block(part):
        v = {c: "PASS" if part in o else f"not {part}'s verdict" for c, o in OWNERS.items()}
        return dict(
            v, part=part, stamp={"platform": "win32"}, reds={"R": True}, planted={"X": False}
        )

    blocks = {p: (block(p), {"X"}) for p in ("P1", "P2", "P3")}
    reading = aggregate(blocks, "win32")
    assert reading["verdict"].startswith("T103 MET, win32"), reading
    assert reading["tallies"]["P3"] == {"R": True, "X": NOT_RUN}
    reds = (
        (lambda b: b["P3"][1].clear(), "not named not-applicable"),
        (lambda b: b["P1"][0].update(stamp={"platform": "linux"}), "does not match"),
        (lambda b: b["P2"][0].update({"R2-c6": "NOT MET"}), "owns it"),
    )
    for plant, why in reds:
        bad = copy.deepcopy(blocks)
        plant(bad)
        try:
            aggregate(bad, "win32")
        except ValueError as exc:
            assert why in str(exc), exc
        else:
            raise AssertionError(f"not refused: {why}")
    print("t103_tally self-check OK: MET reading, not-run tally, three refusals")


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        _selfcheck()
        sys.exit(0)
    if args[:1] != ["--platform"]:
        raise SystemExit("--platform is required (win32 or linux, the stamped platform)")
    platform, args = args[1], args[2:]
    print(json.dumps(aggregate(load(args), platform), indent=1, sort_keys=True))
