"""RIW s5 a6/a7 leak-amp selection, mechanical (dev seed 9599 stub gains only).

Per cell: grid {0.01, 0.02, 0.05, 0.1, 0.2, 0.4, 0.8} (0.03 is off-grid, reported only); a = the smallest grid amp
whose gain AND the next larger grid amp's gain are both >= DELTA_POOL + 0.02, both runs from one riw sha, and
gain(a) >= floor(cell) + DELTA_POOL, floor = the cell's amp-1e-6 gain. No qualifying amp -> the cell is reported
"none" and the row stops before the pilot (writes no leak_amps.txt). Prints a table; writes leak_amps.txt on success.
"""

import json
import os
import sys

OUT = os.environ.get("RIW_AMP_DIR", "out_s1")
GRID = (0.01, 0.02, 0.05, 0.1, 0.2, 0.4, 0.8)
CELLS = ("64_256", "64_2048", "700_256", "700_2048")
BAR, DELTA_POOL = 0.04, 0.02


def read(cell, amp):
    tag = "1e-06" if amp == 1e-6 else str(amp)
    f = os.path.join(OUT, f"amp_{tag}", f"selfcheck_9599_{cell}" + os.environ.get("RIW_SUFFIX", "") + ".json")
    if not os.path.exists(f):
        return None
    d = json.load(open(f))
    return d["graded_leak_gain"], d["riw_sha256"][:12]


def pick(cell):
    floor = read(cell, 1e-6)
    rows = [(a, read(cell, a)) for a in GRID]
    for (a, ga), (_, gb) in zip(rows, rows[1:], strict=False):
        if ga is None or gb is None or floor is None:
            continue
        if ga[0] >= BAR and gb[0] >= BAR and ga[1] == gb[1] and ga[0] >= floor[0] + DELTA_POOL:
            return a, floor, rows
    return None, floor, rows


def main():
    picks, ok = {}, True
    for c in CELLS:
        a, floor, rows = pick(c)
        picks[c] = a
        ok &= a is not None
        shown = ", ".join(f"{x}:{'-' if g is None else round(g[0], 4)}" for x, g in rows)
        print(f"{c}: pick {a}  floor {None if floor is None else round(floor[0], 4)}  [{shown}]")
    if not ok:
        print("NO QUALIFYING AMP in at least one cell: the row stops before the pilot (s5).")
        sys.exit(1)
    with open(os.environ.get("RIW_AMPS_OUT", "leak_amps.txt"), "w", newline="\n") as fh:
        for c in CELLS:
            fh.write(f"{c} {picks[c]}\n")
    print("wrote leak_amps.txt")


if __name__ == "__main__":
    main()
