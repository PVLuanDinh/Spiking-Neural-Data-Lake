"""The ext-only twin's harm read at 2,560 units (TWIN-HARM-PREDATA-1228.md). Measure only.

  python -I retest2560_twin.py run <OUT_DIR> <seed> [...]   # one file per seed
  python -I retest2560_twin.py read <OUT_DIR>               # once, after all 16
  python -I retest2560_twin.py smoke <OUT_DIR>              # fixture seed 0, not data
  python -I retest2560_twin.py selfcheck

Cells, pools, streams, ticks and capacity are retest2560.py's, unchanged.
"""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import retest2560 as rt  # noqa: E402
import retest2560_read as rr  # noqa: E402

SEEDS = ()  # 16, from the board, in the freeze commit
LINE = -0.10
CELLS = {("harm", "broken"), ("harm", "const"), ("control", "broken"), ("control", "const")}


def source():
    return {**rt.source(), Path(__file__).name: rt.sha(__file__)}


def run(out, seeds):
    out.mkdir(parents=True, exist_ok=True)
    src = source()
    rt.parity_d3(0)
    rt.widen()
    for seed in seeds:
        final, tmp = out / f"twin-{seed}.jsonl", out / f"twin-{seed}.part"
        rt._check(not final.exists() and not tmp.exists(), f"{final} or its .part exists")
        with open(tmp, "x") as f:
            f.write(json.dumps({"seed": seed, "source": src}) + "\n")
            xs, ys = rt.amp.nuisance(seed, rt.amp.WAKE_W)
            r1, y1, kind, _ = rt.e1.stream(seed, "rank1")
            for part, x, y in (("harm", xs, ys), ("control", r1, y1)):
                for arm, a in (("broken", "broken"), ("const", 1.0)):
                    row = rt.e1.cell(seed, 1.0, a, x, y, "drive" if part == "harm" else kind)
                    f.write(json.dumps({"seed": seed, "part": part, "arm": arm, **row}) + "\n")
        tmp.rename(final)


def verdict(harm, control):
    """Per-seed twin minus constant 1.0 on the harm cells and on the rank1 control."""
    (m, lo, hi), c = rr.ci(harm), rr.ci(control)
    print(f"twin minus const at W, gain 1: {m:+.3f} [{lo:+.3f}, {hi:+.3f}], line {LINE:+.2f} | "
          f"control rank1 {c[0]:+.3f} [{c[1]:+.3f}, {c[2]:+.3f}] (n {len(harm)})")
    if c[1] <= 0:
        return "VOID"
    return "HARM" if hi < LINE else "HARM NOT SHOWN"


def read(out):
    if not SEEDS or list(out.glob("*.part")) or sorted(p.name for p in out.glob("*.jsonl")) != sorted(
            f"twin-{s}.jsonl" for s in SEEDS):
        raise SystemExit("REFUSED: the files are not exactly the board's 16 seeds")
    src, mc = source(), {}
    for s in SEEDS:
        head, *rows = [json.loads(x) for x in (out / f"twin-{s}.jsonl").read_text().splitlines()]
        got = [(r["part"], r["arm"]) for r in rows]
        if head != {"seed": s, "source": src} or len(got) != 4 or set(got) != CELLS or not all(
                r["seed"] == s and np.isfinite(r["mc"]) for r in rows):
            raise SystemExit(f"REFUSED: seed {s} has other code, or missing, foreign or non-finite rows")
        mc.update({(r["part"], r["arm"], s): r["mc"] for r in rows})
    d = {p: np.array([mc[p, "broken", s] - mc[p, "const", s] for s in SEEDS]) for p in ("harm", "control")}
    print("VERDICT:", verdict(d["harm"], d["control"]))


def selfcheck():
    alt = np.array([1.0, -1.0] * 8)
    got = [verdict(-1 + 0.3 * alt, 1 + 0.1 * alt), verdict(-0.1 + 0.3 * alt, 1 + 0.1 * alt),
           verdict(0.5 + 0.3 * alt, 1 + 0.1 * alt), verdict(-1 + 0.3 * alt, 0 * alt)]
    rt._check(got == ["HARM", "HARM NOT SHOWN", "HARM NOT SHOWN", "VOID"], f"selfcheck {got}")
    print("SELFCHECK PASS")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["selfcheck"]:
        selfcheck()
    elif a[:1] == ["read"] and len(a) == 2:
        read(Path(a[1]))
    elif a[:1] == ["smoke"] and len(a) == 2:
        run(Path(a[1]), [0])
    elif a[:1] == ["run"] and len(a) > 2:
        want = [int(s) for s in a[2:]]
        rt._check(all(s in SEEDS for s in want), "a seed without a board line")
        run(Path(a[1]), want)
    else:
        raise SystemExit(__doc__)
