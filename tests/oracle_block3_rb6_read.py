"""Second read of the oracle paired block (ORACLE-FRESH-BLOCK-PREDATA-1214.md; copy of the 1212
read, dated lines of 2026-12-12 ~08:00Z), run ONCE beside `oracle_block2_win32.py --read`, on the
same two JSON-lines files. It adds what the frozen driver does not compute, so the driver's sha
stays as frozen:

1. The section 6 outcome with B's DEAD trigger: (C) also when the landing CAP1 DEAD count exceeds
   main's. Prints the FINAL outcome from the bound, the one-sided sign test and the DEAD counts.
2. The rb6 secondary read (report-only, never gates landing): paired d_rb6 = margin(landing) -
   margin(main) per seed, its mean, one-sided 95% lower bound, two-sided 95% CI, and the count of
   negative-margin seeds per side. A lower bound below 0 means FINDING RB6-HISTORY-MARGIN is owed a
   fix row before the first live restart on this build.

    python -P tests\\oracle_block2_rb6_read.py main.jsonl land.jsonl
"""

import json
import math
import sys

from scipy import stats

MARGIN = 0.03
BLOCK = (54200, 54247)


def _load(p):
    with open(p) as f:
        return {r["seed"]: r for r in map(json.loads, filter(str.strip, f))}


def _dead(c):
    """Like for like (A, 08:04Z): a cell is DEAD when every held-out row of its last refit had no
    answer, silent OR all-tie. Landing's abstentions already include its all-tie rows (e50b20b9f,
    `tied` set); main predates that fix (`tied` None), so its all-tie rows come from the driver's
    read-only score spy on the last held-out decide (`tied_scores_last`)."""
    none = (c["abstentions"] or 0) + (
        (c.get("tied_scores_last") or 0) if c.get("tied") is None else 0
    )
    return bool(c["heldout_n"]) and none >= c["heldout_n"]


def _t_read(d):
    n = len(d)
    m = sum(d) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1))
    se = sd / math.sqrt(n)
    return m, sd, m - stats.t.ppf(0.95, n - 1) * se, stats.t.ppf(0.975, n - 1) * se


def main(main_path, land_path):
    a, b = _load(main_path), _load(land_path)
    seeds = sorted(a)
    if seeds != sorted(b) or seeds != list(range(BLOCK[0], BLOCK[1] + 1)):
        sys.exit("REFUSED: the two files do not both hold exactly the frozen block")
    for r in list(a.values()) + list(b.values()):
        if (
            r["platform"] != "win32"
            or r["dirty"]
            or not all(r[arm]["unified"] for arm in ("ORACLE_PREVCAT", "CAP1"))
        ):
            sys.exit(f"REFUSED: seed {r['seed']} off the packs, not win32, or dirty")

    def o(r):
        return r["ORACLE_PREVCAT"]["acc"] - r["ORACLE_PREVCAT"]["pers"]

    d = [o(b[s]) - o(a[s]) for s in seeds]
    m, _, lb, _ = _t_read(d)
    neg = sum(1 for x in d if x < -1e-9)
    pos = sum(1 for x in d if x > 1e-9)
    p = stats.binomtest(neg, neg + pos, 0.5, alternative="greater").pvalue if neg + pos else 1.0
    dead_main = sum(_dead(a[s]["CAP1"]) for s in seeds)
    dead_land = sum(_dead(b[s]["CAP1"]) for s in seeds)
    print(f"oracle: mean d {m:+.5f}, one-sided 95% LB {lb:+.5f}, sign test p {p:.4f}")
    print(f"CAP1 DEAD (silent or all-tie, both sides alike): main {dead_main}, landing {dead_land}")
    if lb <= -MARGIN or dead_land > dead_main:
        why = []
        if lb <= -MARGIN:
            why.append("LB <= -0.03")
        if dead_land > dead_main:
            why.append("landing DEAD > main DEAD")
        print(f"FINAL OUTCOME (C): {' and '.join(why)} -> landing waits")
    elif p < 0.05:
        print("FINAL OUTCOME (B): LB > -0.03, sign p < 0.05 -> land, cost disclosed, fenced")
    else:
        print("FINAL OUTCOME (A): LB > -0.03, sign p >= 0.05 -> land")

    dr = [b[s]["rb6"]["margin"] - a[s]["rb6"]["margin"] for s in seeds]
    m6, sd6, lb6, h6 = _t_read(dr)
    print(
        f"rb6 (report-only): mean d_rb6 {m6:+.5f} sd {sd6:.5f}, one-sided 95% LB {lb6:+.5f}, "
        f"two-sided 95% CI [{m6 - h6:+.5f}, {m6 + h6:+.5f}]"
    )
    for side, rows in (("main", a), ("landing", b)):
        print(
            f"rb6 negative-margin seeds, {side}: {sum(rows[s]['rb6']['margin'] < 0 for s in seeds)}"
        )
    if lb6 < 0:
        print(
            "rb6: LB < 0 -> FINDING RB6-HISTORY-MARGIN owed a fix row before the first live "
            "restart on this build; the restart ask names it (no NI margin: nothing more concluded)"
        )
    else:
        print("rb6: LB >= 0 (no NI margin: nothing more concluded)")


if __name__ == "__main__":
    main(*sys.argv[1:3])
