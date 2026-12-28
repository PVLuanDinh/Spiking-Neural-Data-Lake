"""Reader for the 2,560-unit re-test (RETEST-2560-PREDATA-1228.md, sections 3 and 4). Run once.

  python retest2560_read.py <OUT_DIR>
  python retest2560_read.py --selfcheck
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2] / "src"), str(HERE), str(HERE.parent / "d2")]
import retest2560 as rt  # noqa: E402

DELTA, BAR = 0.10, 0.10
CEIL = {"rank1": 5.0, "multi": 20.0}  # one r^2 per delay and channel
REACH_MIN = 6
D2_MASKS = {"random(incumbent)", *(f"random#{i}" for i in range(rt.sw.M_RANDOM)),
            *(f"smallworld(beta={b})" for b in rt.sw.BETAS), *(f"modular(m={m})" for m in rt.sw.MODULES),
            "hub(zipf)", *(f"ladder(m={m})" for m in rt.sw.LADDER), "sign-aligned", "climb(best)", *rt.sw.REDS}


def ci(x):
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return float(x.mean()), float(x.mean() - h), float(x.mean() + h)


def mde(x):
    q = stats.t.ppf(0.975, len(x) - 1) + stats.t.ppf(0.8, len(x) - 1)
    return float(q * x.std(ddof=1) / np.sqrt(len(x)))


def read_c4(mc, seeds):
    """mc[(stream, gain, arm, seed)] -> label per stream, then the rule's label."""
    labels, tops = [], []
    for st in rt.D3_STREAMS:
        arm = {a: np.array([[mc[(st, g, a, s)] for g in rt.e1.GAINS] for s in seeds])
               for a in ("adapt", "broken", "const")}
        ctrl = ci((arm["adapt"] - arm["const"]).mean(1))
        x = (arm["adapt"] - arm["broken"]).mean(1)
        m, lo, hi = ci(x)
        top = max(arm["adapt"].mean(0).max(), arm["broken"].mean(0).max()) / CEIL[st]
        if ctrl[1] <= 0 or top > 0.95:
            lab = "VOID"
        elif lo > 0:
            lab = "PASS"
        else:
            lab = "NULL" if mde(x) <= DELTA else "INCONCLUSIVE"
        labels.append(lab)
        tops.append(hi)
        print(f"C4 {st}: per-tick minus twin {m:+.3f} [{lo:+.3f}, {hi:+.3f}] mde (one-sided .025, power .8) {mde(x):.3f} | control "
              f"per-tick minus const {ctrl[0]:+.3f} [{ctrl[1]:+.3f}, {ctrl[2]:+.3f}] | top share {top:.2f}: {lab}")
    if "VOID" in labels:
        return "VOID"
    if labels == ["PASS", "PASS"]:
        return "NULL NOT REPEATED"
    if labels == ["NULL", "NULL"]:  # deletion also needs both upper bounds below the bar (A 2)
        return "NULL REPEATED" if max(tops) < BAR else "NULL, UPPER BOUND OPEN"
    return "INCONCLUSIVE" if labels == ["INCONCLUSIVE"] * 2 else "SPLIT"  # mixed: no deletion (D 4, A 1)


def read_amp(mc, seeds):
    """mc[(level, arm, seed)]: the decision is at W; spread 0.30 is the positive control (D 3)."""
    out, void = None, False
    for v in sorted(rt.LEVELS):
        d = {b: np.array([mc[(v, "broken", s)] - mc[(v, b, s)] for s in seeds]) for b in ("tmatch", "const")}
        (m, lo, hi), c = ci(d["tmatch"]), ci(d["const"])
        lab = "VANISHES" if hi < BAR else "STAYS" if lo > BAR else "INCONCLUSIVE"
        print(f"AMP {v:.4f}: twin minus its fixed threshold {m:+.3f} [{lo:+.3f}, {hi:+.3f}] {lab} | "
              f"twin minus const {c[0]:+.3f} [{c[1]:+.3f}, {c[2]:+.3f}]")
        top = max(np.mean([mc[(v, a, s)] for s in seeds]) for a in ("broken", "tmatch")) / CEIL["multi"]
        void |= top > 0.95 or (v == 0.30 and lo <= 0)
        if v == rt.amp.WAKE_W:
            out = lab
    if void:
        return "VOID"
    return {"VANISHES": "NULL REPEATED", "STAYS": "NULL NOT REPEATED"}.get(out, out)


def read_d2(rows_by_seed):
    import d2_read

    vals = []
    for s, rows in sorted(rows_by_seed.items()):
        c, note = d2_read.seed_class(rows)
        vals.append(c)
        print(f"D2 seed {s}: {c}  {note}")
    if "VOID" in vals:
        return "VOID"
    if sum(v == "REACH" for v in vals) >= REACH_MIN:
        return "NULL NOT REPEATED"
    return "NULL REPEATED" if all(v == "BELOW" for v in vals) else "INCONCLUSIVE"


def complete(part, rows):
    """Exactly the cells the runner writes."""
    if part == "d3":
        got = {(r["part"], r.get("stream", r.get("level")), r.get("gain"), r["arm"]) for r in rows}
        want = {("c4", st, g, a) for st in rt.D3_STREAMS for g in rt.e1.GAINS for a in ("adapt", "broken", "const")}
        return got == want | {("amp", v, None, a) for v in rt.LEVELS for a in ("broken", "const", "tmatch")}
    a = {r["mask"] for r in rows if r["kicks"] == "A"}
    b = {r["mask"] for r in rows if r["kicks"] == "B"}
    return a == D2_MASKS and "climb(best)" in b and len(b) <= 2 and b <= D2_MASKS - set(rt.sw.REDS)


def load(out, part, seeds):
    """Refuses a .part, a missing or extra seed, a duplicate cell, or more than one source."""
    if not seeds:
        raise SystemExit("REFUSED: no seeds are written in the runner yet")
    if list(Path(out).glob("*.part")):
        raise SystemExit("REFUSED: an unfinished .part is in the folder")
    if sorted(p.name for p in Path(out).glob(f"{part}-*.jsonl")) != sorted(f"{part}-{s}.jsonl" for s in seeds):
        raise SystemExit(f"REFUSED: the {part} files are not exactly the board's seeds")
    rows, srcs = {}, set()
    for s in seeds:
        r = [json.loads(x) for x in (Path(out) / f"{part}-{s}.jsonl").read_text().splitlines()]
        srcs.add(json.dumps([r[0]["source"], r[0]["n"], r[0]["ticks"]], sort_keys=True))
        keys = [tuple(str(x.get(k)) for k in ("part", "stream", "gain", "level", "arm", "mask", "kicks")) for x in r]
        if len(set(keys)) != len(keys) or not complete(part, r[1:]) or any(x["seed"] != s for x in r) or not all(
                np.isfinite(v) for x in r[1:] for v in x.values() if isinstance(v, float)):
            raise SystemExit(f"REFUSED: seed {s} has duplicate, missing, foreign or non-finite rows")
        rows[s] = r[1:]
    if srcs != {json.dumps([rt.source(), rt.N, rt.TICKS], sort_keys=True)}:
        raise SystemExit("REFUSED: rows come from other code than this checkout's")
    return rows


def main(out):
    d3, d2 = load(out, "d3", rt.D3_SEEDS), load(out, "d2", rt.D2_SEEDS)
    flat = [(s, r) for s, rr in d3.items() for r in rr]
    c4 = {(r["stream"], r["gain"], r["arm"], s): r["mc"] for s, r in flat if r["part"] == "c4"}
    am = {(r["level"], r["arm"], s): r["mc"] for s, r in flat if r["part"] == "amp"}
    print("VERDICT per-tick rule:", read_c4(c4, rt.D3_SEEDS))
    print("VERDICT ext-only twin:", read_amp(am, rt.D3_SEEDS))
    print("VERDICT criticality mask:", read_d2(d2))
    return 0


def selfcheck():
    """Each verdict is reachable from planted cells, and only from those."""
    seeds = range(32)  # planted seeds alternate at mean +- sd, so every label is exact, not drawn

    def c4(eff, sd, ctrl=0.5, base=1.0, other=None, sd2=None):
        x = defaultdict(float)
        for st in rt.D3_STREAMS:
            for s in seeds:
                last = st == "multi"
                e = (other if last and other is not None else eff) + (sd2 if last and sd2 else sd) * (-1) ** s
                for gain in rt.e1.GAINS:
                    x[(st, gain, "broken", s)] = base
                    x[(st, gain, "adapt", s)] = base + e
                    x[(st, gain, "const", s)] = base + e - ctrl
        return read_c4(x, seeds)

    def am(eff, sd, ctrl=0.3):
        x = {}
        for v in rt.LEVELS:
            for s in seeds:
                x[(v, "broken", s)] = 1.0 + (ctrl if v == 0.30 else eff) + sd * (-1) ** s
                x[(v, "tmatch", s)] = x[(v, "const", s)] = 1.0
        return read_amp(x, seeds)

    def d2(sig, ub, red=1.06):
        def seed_rows():
            base = [("random#0", "A", sig, ub), ("climb(best)", "A", sig, ub), ("climb(best)", "B", sig, ub),
                    (rt.sw.REDS[0], "A", 0.1, 0.2), (rt.sw.REDS[1], "A", red, 1.2)]
            return [{"mask": m, "kicks": k, "sigma": s, "ub": u, "pairs": 100} for m, k, s, u in base]
        return read_d2({s: seed_rows() for s in range(8)})

    want = ["SPLIT", "SPLIT", "NULL, UPPER BOUND OPEN", "NULL NOT REPEATED", "NULL REPEATED", "INCONCLUSIVE", "VOID", "VOID"]
    got = [c4(0.2, 0.05, other=-0.05), c4(-0.05, 0.05, sd2=1.0), c4(0.055, 0.17),
           c4(0.2, 0.05), c4(-0.05, 0.05), c4(0.0, 1.0), c4(0.2, 0.05, ctrl=0.0), c4(0.2, 0.05, base=4.9)]
    want += ["NULL REPEATED", "NULL NOT REPEATED", "INCONCLUSIVE", "VOID"]
    got += [am(0.0, 0.05), am(0.3, 0.05), am(0.1, 0.1), am(0.0, 0.05, ctrl=0.0)]
    want += ["NULL REPEATED", "NULL NOT REPEATED", "INCONCLUSIVE", "VOID"]
    got += [d2(0.6, 0.8), d2(1.0, 1.1), d2(0.9, 0.97), d2(0.6, 0.8, red=0.9)]
    if got != want:
        raise SystemExit(f"SELFCHECK FAIL\n got {got}\nwant {want}")
    print("SELFCHECK PASS")
    return 0


if __name__ == "__main__":
    sys.exit(selfcheck() if sys.argv[1:] == ["--selfcheck"] else main(sys.argv[1]))
