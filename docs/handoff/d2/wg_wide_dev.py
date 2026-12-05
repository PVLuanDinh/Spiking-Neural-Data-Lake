"""Row (b) dev read, report only (WG-WIDE-PREDATA-1205.md sections 4, 6, 7): the 2,048-unit curve,
the part 2 pilot contrasts, the stability lines, and the cap line from the pilot SDs. Dev seeds
49387-49394 (board L104); nothing here is a test or a claim.

  python wg_wide_dev.py
"""

import json
import statistics
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "d3"))
import seq_design_r3 as sd  # noqa: E402
import wg_curve as wc  # noqa: E402
import wg_wide as ww  # noqa: E402

SEEDS = tuple(range(49387, 49395))  # board SEEDS.md L104, DEV
BAND = (0.95, 1.02)
REL = {"saturated": 0.05, "wake_saturated": 0.05, "block_drift": 0.02}  # FROZEN 23:37Z
WAKE_RATE_X, WAKE_SAT_ABS, QUIET_LINE, QUIET_SHARE = 2.0, 0.10, 0.01, 0.05


def load(kind):
    d = HERE / f"wg_wide_{kind}"
    if list(d.glob("*.part")) or sorted(int(f.stem) for f in d.glob("*.jsonl")) != list(SEEDS):
        raise SystemExit(f"REFUSED: {kind} incomplete or crashed seeds")
    return [json.loads(x) for s in SEEDS for x in (d / f"{s}.jsonl").read_text().splitlines()]


def curve(rows):
    sig = {}
    for w in ww.CURVE_W:
        s = [r["sigma"] for r in rows if r["kind"] == "sigma" and r["w"] == w]
        ub = [r["ub"] for r in rows if r["kind"] == "sigma" and r["w"] == w]
        sig[w] = statistics.median(s)
        inband = sum(BAND[0] <= x <= BAND[1] for x in s)
        print(f"sigma w {w}: median {sig[w]:.3f}  in band {inband}/8  UB med {np.median(ub):.3f}")
    for name in ww.wm.STREAMS:
        mine = [r for r in rows if r["kind"] == "mc" and r["stream"] == name]
        by = {w: np.array([r["mc"] for r in mine if r["w"] == w]) for w in ww.CURVE_W}
        rate = {w: float(np.mean([r["rate"] for r in mine if r["w"] == w])) for w in ww.CURVE_W}
        mean = {w: float(v.mean()) for w, v in by.items()}
        for w in ww.CURVE_W:
            print(f"{name} w {w}: mean MC {mean[w]:.3f}  rate {rate[w]:.3f}  sigma {sig[w]:.3f}")
        peak = max(mean, key=mean.get)
        out, d, two_se = wc.label(mean, by, sig, peak)
        print(f"{name}: peak w {peak}; MC(peak) - MC(top) {d:+.3f}, 2 SE {two_se:.3f} -> {out}")


def pilot(rows):
    sds, unmatched = [], 0
    for name in ww.wm.STREAMS:
        mine = [r for r in rows if r["stream"] == name]
        for tag in ("w1", "w2"):
            c1 = np.array([r[tag]["mc"] - r["tuned"]["mc"] for r in mine])
            c2 = np.array([r[tag]["mc"] - r[f"rate_{tag}"]["mc"] for r in mine])
            unmatched += sum(r[f"rate_{tag}"]["UNMATCHED"] for r in mine)
            for cname, c in (("C1", c1), ("C2", c2)):
                sds.append(float(c.std(ddof=1)))
                lo = int((c < 0).sum())
                print(f"{name} {tag} {cname}: mean {c.mean():+.3f} sd {sds[-1]:.3f} neg {lo}/8")
    print(f"rate arms UNMATCHED: {unmatched} of 32")
    return max(sds)


def stability(rows, seeds=SEEDS):
    st = [r for r in rows if r["stream"] == "stability"]
    arm = {a: {r["seed"]: r for r in st if r["arm"] == a} for a in ("tuned", "w1", "w2")}
    out = {}
    for a in ("tuned", "w1", "w2"):
        rs = arm[a]
        keys = ("saturated", "silent", "wake_saturated", "block_drift", "wake_rate")
        for k in keys + ("repeat_hamming",):
            print(f"stability {a} {k}: median {np.median([rs[s][k] for s in seeds]):.4f}")
        hot = [s for s in seeds if max(rs[s]["quiet_multi"]["rate_last"],
                                       rs[s]["quiet_wake"]["rate_last"]) >= QUIET_LINE]
        print(f"stability {a}: zero-input rate >= 1% at tick 200 on seeds {hot}")
        over = [s for s in seeds if rs[s]["wake_saturated"] > WAKE_SAT_ABS]
        print(f"stability {a}: wake saturated > 0.10 on seeds {over}")
        if a == "tuned":
            hot_tuned = hot
            continue
        why = []
        for k, cut in REL.items():
            d = np.median([rs[s][k] - arm["tuned"][s][k] for s in seeds])
            why += [f"{k} +{d:.4f} > {cut}"] if d > cut else []
        x = np.median([rs[s]["wake_rate"] / arm["tuned"][s]["wake_rate"] for s in seeds])
        why += [f"wake rate x{x:.2f}"] if x > WAKE_RATE_X else []
        if sum(s not in hot_tuned for s in hot) > QUIET_SHARE * len(seeds):
            why.append("runaway")
        if np.median([rs[s]["wake_saturated"] for s in seeds]) > WAKE_SAT_ABS:
            why.append("wake saturated > 0.10")
        verdict = "UNUSABLE (" + "; ".join(why) + ")" if why else "usable"
        print(f"stability {a}: {verdict}")
        out[a] = bool(why)
    return out


def main():
    curve(load("curve"))
    conf = load("confirm")
    sigma_plan = pilot(conf)
    stability(conf)
    g = sd.guard(0.10, sigma_plan, alpha=0.025 / 4, m=2)
    print(f"CAP LINE (proposed) guard(delta 0.10, sigma_plan {sigma_plan:.3f}, alpha 0.00625 m 2)")
    print(json.dumps(g))
    return 0


if __name__ == "__main__":
    sys.exit(main())
