# distinct-from: instruments/g9_screen.py -- that asks on 8 seeds whether the need question can be put; this measures on 17 others the rates and the spread that size its campaign
"""G9's pilot (sign-off text r9, S7; signed by reviewers C and D 2026-12-23): 17 seeds, spends no alpha.

The screen's four arms (N0, N0R, A0, A5) on every seed, and on the first seed also A10 (no sleep) and
A10T (the same switch, sleep let through), a check of the sleep switch. Each arm runs, is saved and is
repeated by the screen's own rules (`g9_screen.run_arm`, `run_seed`, `start_seed`).

LOCKED while `g9_screen.hold` names a reason or `SCREEN`, `FREEZE` or `BOARD_LINE` is blank. Filling them
in is a dated commit that C and D review, never an argument or an environment variable.

The reading plans the campaign's two rates and nothing else. It makes no claim, and a stop is not a null
about growth. The size follows from the rates (evidence/g9-need-sizes-r7-1223.py.txt) and is fixed before
any campaign seed; above 69 it goes to Luan with its cost.

`--seed 9900 --epochs 1 --out DIR` is a rehearsal on c1d.
"""

import argparse
import json
import os
import statistics
import sys

from snn_data_lake.instruments import g9_screen as sc

#: the screen's reading, copied from its own record, and that record's sha256
SCREEN = {"reading": None, "record": None}
FREEZE = (
    None  # sha256 of the frozen campaign text (R1.3's checks green, legs and their order fixed)
)
BOARD_LINE = None  # the seed board's line that claims these 17, written by the keeper
#: S9: the 17 of the clean list in g9-seed-block-PROPOSAL-1224.md that follow the screen's 8
SEEDS = (672704, 672768, 672832, 672896, 673024, 673088, 673152, 673216, 673280)
SEEDS += (673344, 673408, 673472, 673536, 673600, 673664, 673728, 673792)
OUT = "/mnt/project-files/g9/pilot-1228"  # the one folder of the claimed seeds' files

CONFIRMED_OF = 84  # the growth confirmation's main seeds
LEVEL = 0.8  # one-sided, for every planning limit
GAP, FLOOR = 0.25, 0.5  # S7: no campaign at or under either
MISSING_MOST = (
    2  # pairs the A0-A5 spread may lack and still count as measured (reviewer D, 2026-12-28)
)


def hold():
    """Why no pilot seed may run now, or None (sign-off r9, S7: only after the screen's GO)."""
    why = sc.hold()
    if why is not None:
        return why
    if SCREEN["reading"] != "GO" or SCREEN["record"] is None:
        return f"the screen's reading is {SCREEN['reading']!r}, record {SCREEN['record']!r}"
    if FREEZE is None:
        return "the campaign text is not frozen"
    if BOARD_LINE is None:
        return "the seed board has no claim line for the pilot's seeds"
    return None


def check_run(seed, problem_id, epochs):
    """Refuse what this run may not touch, before anything is built."""
    if seed == sc.REHEARSAL_SEED:
        sc.check_run(seed, problem_id, epochs)
        return
    why = hold()
    sc._need(why is None, f"HOLD: {why}")
    sc._need(seed in SEEDS, f"SEED: {seed!r} is not claimed for the pilot")
    sc.check_claimed(problem_id, epochs)


def arms_of(seed):
    """The two sleep arms run once: on the first seed, and in a rehearsal."""
    return (*sc.ARMS, "A10", "A10T") if seed in (SEEDS[0], sc.REHEARSAL_SEED) else sc.ARMS


def _score(row):
    """The plan's score (g9-campaign-prereg-DRAFT.md 3.1; its delta .05 is on it): 0 at chance, 1 at the
    bar. The two answers have equal halves and the bar is all right, so it is 2 * accuracy - 1."""
    return 2 * row["read"]["right"] / row["read"]["n"] - 1


def _spread(table):
    """A0 minus A5 on `_score`, over the seeds where both rows are valid: reported, it sizes no need leg.
    One of 12 held-out texts read otherwise moves a seed's score by 1/6."""
    from snn_data_lake.growth.feed_readout import sd_upper

    pairs = {s: (table[s, "A0"], table[s, "A5"]) for s in SEEDS}
    gaps = [_score(a) - _score(b) for a, b in pairs.values() if a["void"] is b["void"] is None]
    lost = {str(s): [r["arm"] for r in pair if r["void"] is not None] for s, pair in pairs.items()}
    missing = {s: arms for s, arms in lost.items() if arms}
    out = {"n": len(gaps), "missing": missing}
    if missing and all(arms == ["A5"] for arms in missing.values()):  # reviewer C, 2026-12-28
        out["chosen_seeds"] = "only A5 is missing: the spread is from the seeds where A5 finished"
    if len(missing) > MISSING_MOST:
        why = f"more than {MISSING_MOST} pairs missing; it sizes no leg"
        return {**out, "not_measured": why}
    sd = statistics.stdev(gaps)
    upper = sd_upper(sd, len(gaps), LEVEL)
    return {**out, "mean": statistics.fmean(gaps), "sd": sd, "sd_80_upper": upper}


def _sleep_switch(table):
    """A10 never slept, and A10T, the same switch with sleep let through, read as A0 did."""
    a0, off, on = (table[SEEDS[0], a] for a in ("A0", "A10", "A10T"))
    if (
        a0["void"] is off["void"] is on["void"] is None
        and not any(s["asleep_ticks"] for s in off["slept"])
        and sc._timeless(on["read"]) == sc._timeless(a0["read"])
    ):
        return "shown"
    return "SLEEP SWITCH NOT SHOWN: no sleep leg may be carried; back to C and D for those legs"


def reading(rows):
    """S7's planning rates, and the first rule that stops a campaign."""
    from snn_data_lake.instruments.aii_o6_design import cp_lower, cp_upper

    sc.check_rows(rows, SEEDS, arms_of)
    table = {(r["seed"], r["arm"]): r for r in rows}
    void = [[r["seed"], r["arm"], r["void"]] for r in rows if r["void"] is not None]
    valid = {a: [r for r in rows if r["arm"] == a and r["void"] is None] for a in sc.ARMS}
    solved = {a: sum(r["solved"] for r in valid[a]) for a in sc.ARMS}
    n, a0, n0 = len(SEEDS), None, None
    if min(len(valid[a]) for a in sc.GATES) < n:
        name = f"BACK TO C AND D: fewer than {n} valid rows in a gating arm"
    else:
        n0 = max(cp_upper(solved[a], n, LEVEL) for a in ("N0", "N0R"))
        confirmed = cp_lower(sc.VERDICT["learned"], CONFIRMED_OF, LEVEL)
        a0 = min(confirmed, cp_upper(solved["A0"], n, LEVEL))  # the pilot never raises it
        if a0 - n0 <= GAP:
            name = f"BACK TO C AND D: gap not shown at {n} seeds"
        elif a0 <= FLOOR:
            name = f"NO CAMPAIGN: A0's planned rate is {FLOOR} or less"
        else:
            name = "SIZE IT: both rates allow a campaign"
    return {
        "reading": name,
        "a0_planned": a0,
        "n0_planned": n0,
        "solved": solved,
        "valid": {a: len(valid[a]) for a in sc.ARMS},
        "void": void,
        "a0_minus_a5": _spread(table),
        "sleep_switch": _sleep_switch(table),
    }


def self_check():
    """The planning limits against the sign-off text's own figures, and the lock."""
    from snn_data_lake.growth.feed_readout import sd_upper
    from snn_data_lake.instruments.aii_o6_design import cp_lower, cp_upper

    checks = [
        (
            "N0 limits",
            [0.09, 0.17, 0.24, 0.3],
            [round(cp_upper(k, 17, LEVEL), 2) for k in range(4)],
        ),
        ("A0 limits", [0.75, 0.65], [round(cp_lower(k, 84, LEVEL), 2) for k in (67, 59)]),
        ("the spread's factor", 1.2, round(sd_upper(1.0, 17, LEVEL), 1)),
        ("a blank stays locked", True, hold() is not None or None not in (FREEZE, BOARD_LINE)),
    ]
    for name, want, got in checks:
        print(f"{'ok ' if want == got else 'BAD'} {name}: want {want}, got {got}")
    return 0 if all(want == got for _, want, got in checks) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int)
    ap.add_argument("--epochs", type=int, default=sc.EPOCHS, help="for a rehearsal only")
    ap.add_argument("--out", help="folder for the seed's file; an existing file is never replaced")
    ap.add_argument("--again", choices=sc.OUTSIDE, help="repeat a seed stopped from outside")
    ap.add_argument("--read", metavar="DIR", help="print the reading of the claimed seeds' files")
    args = ap.parse_args(argv)
    if args.read is not None:
        paths = {s: os.path.join(args.read, f"{sc.PROBLEM}-{s}.jsonl") for s in SEEDS}
        sc._need(all(map(os.path.exists, paths.values())), "ROWS: a claimed seed has no file")
        for seed, path in paths.items():
            sc.compare(path, arms_of(seed))
        print(json.dumps(reading([r for s, p in paths.items() for r in sc.load(p, arms_of(s))])))
        return 0
    if args.seed is None:
        return self_check()
    if args.out is None:
        ap.error("--seed needs --out")
    problem_id = sc.REHEARSAL_PROBLEM if args.seed == sc.REHEARSAL_SEED else sc.PROBLEM
    check_run(args.seed, problem_id, args.epochs)
    arms = arms_of(args.seed)

    def run(*a):
        sc.run_seed(*a, arms=arms, check=check_run)

    sc.start_seed(args, problem_id, OUT, arms, run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
