"""Part M confirmatory reader (WG-MEASURE-PREDATA-1205.md s4 and its cap line): reads wg_conf/
<seed>.jsonl in the board's order, looks 16/31/47/62 with seq_design r3 boundaries at alpha 0.0125
per stream (one lever: w* 0.8125 NEAR-BAND), sigma_plan 0.215, delta 0.10 (absolute MC units).

Per stream: C1 = MC(CRIT) - MC(TUNED), C2 = MC(CRIT) - MC(RATE), one-sided paired t of d against
the look's boundary; a crossed contrast stays crossed. Futility (as seq_design r3 simulates it) at a
look k < K whose mde(n_k) <= delta: a contrast whose mean is below 0 there stops it.
Outcomes per stream: CLAIM (C1 and C2 crossed); MORE MEMORY, NOT SHOWN BEYOND RATE (C1 crossed, C2
futile or not crossed at the cap); HARM (C1 futile, or cap with C1's one-sided 98.75% upper
bound < 0);
at the cap otherwise NO-HARM NOT SHOWN (powered) if the observed mde <= delta, else
INCONCLUSIVE.
RATE UNMATCHED seeds count in C1; above 5% of C2's seeds, C2 reads NOT READ and no claim.

usage: python wg_mem_read.py [wg_conf/]
"""

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
ORDER = ()  # the confirmatory block from the board, in consumption order (filled before any run)
W_STAR, G_STAR = 0.8125, 4
ALPHA, DELTA, SIGMA_PLAN, CAP = 0.0125, 0.10, 0.215, 62
STREAMS = ("rank1", "multi")
#: D (low): rows from any other runner or pool code are refused
PINNED = {"recurrent_pool": "7ab6619ba555", "d2_sweep": "245dab3010e8", "e1_run": "5ef8c05c1b73",
          "wg_measure": "71c6e8000749"}
UNMATCHED_MAX = 0.05  # C: above this share of C2's seeds, C2 reads NOT READ and no claim


def load_seq():
    path = HERE.parent / "d3" / "seq_design_r3.py"
    if not hashlib.sha256(path.read_bytes()).hexdigest().startswith("edb169deba08"):
        raise SystemExit("REFUSED: not seq_design r3")
    spec = importlib.util.spec_from_file_location("seq_design", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read_stream(rows, seq):
    """rows: this stream's in-order prefix -> (printed lines, outcome)."""
    ns, cs = seq.looks(CAP), seq.boundaries(seq.looks(CAP), ALPHA)
    crossed, lines, outcome = {"C1": False, "C2": False}, [], "continue"
    for k, n in enumerate(ns):
        if n > len(rows):
            lines.append(f"look {k + 1} (n {n}): not reached")
            break
        fut_ok = k < len(ns) - 1 and seq.mde(n, SIGMA_PLAN, ALPHA) <= DELTA
        futile, bounds = {}, {}
        unmatched = sum(bool(r["rate_matched"]["UNMATCHED"]) for r in rows[:n])
        c2_read = unmatched <= UNMATCHED_MAX * n
        for c, b in (("C1", "tuned"), ("C2", "rate_matched")):
            x = np.array([r["crit"]["mc"] - r[b]["mc"] for r in rows[:n]])
            se = x.std(ddof=1) / np.sqrt(n)
            t = x.mean() / se
            crossed[c] = crossed[c] or t >= cs[k]
            futile[c] = fut_ok and not crossed[c] and x.mean() < 0
            q = stats.t.ppf(1 - ALPHA, n - 1) * se
            bounds[c] = (x.mean(), x.mean() - q, x.mean() + q, x.std(ddof=1))
            head = f"look {k + 1} n {n} bound {cs[k]:.3f}"
            lines.append(f"{head} {c} mean {x.mean():+.4f} t {t:.3f}")
        state = "read" if c2_read else "NOT READ"
        lines.append(f"look {k + 1} RATE UNMATCHED {unmatched}/{n} (C2 {state})")
        last = k == len(ns) - 1
        if crossed["C1"] and crossed["C2"] and c2_read:
            outcome = "CLAIM"
        elif futile["C1"]:
            outcome = "HARM (futility)"
        elif crossed["C1"] and not c2_read and (crossed["C2"] or futile["C2"] or last):
            outcome = "MORE MEMORY, C2 NOT READ (RATE UNMATCHED above 5%), no claim"
        elif crossed["C1"] and (futile["C2"] or last):
            outcome = "MORE MEMORY, NOT SHOWN BEYOND RATE"
        elif last:
            # C: "powered" only if the cap's mde from the OBSERVED sd is <= delta (P8 mde rule)
            obs_mde = seq.mde(n, bounds["C1"][3], ALPHA)
            lines.append(f"  C1 observed mde at the cap {obs_mde:.4f} (delta {DELTA})")
            if bounds["C1"][2] < 0:
                outcome = "HARM (cap, upper bound < 0)"
            elif obs_mde <= DELTA:
                outcome = "NO-HARM NOT SHOWN (powered)"
            else:
                outcome = "INCONCLUSIVE (observed mde above delta)"
        if outcome != "continue":
            for c, (m, lb, ub, _) in bounds.items():
                lines.append(f"  {c}: mean {m:+.4f} naive one-sided LB {lb:+.4f} UB {ub:+.4f}")
            break
    return lines, outcome


def main(path):
    seq = load_seq()
    d = Path(path)
    crashed = sorted(p.name for p in d.glob("*.part"))
    if crashed:
        raise SystemExit(f"REFUSED: crashed attempts present: {crashed}")
    rows = []
    for f in sorted(d.glob("*.jsonl")):
        rows += [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
    keys = [(r["seed"], r["stream"]) for r in rows]
    if len(keys) != len(set(keys)):
        raise SystemExit("REFUSED: duplicate rows")
    if any(r["hashes"] != PINNED for r in rows):
        raise SystemExit(f"REFUSED: a row's hashes differ from the pinned runner {PINNED}")
    if any((r["w"], r["g"]) != (W_STAR, G_STAR) for r in rows):
        raise SystemExit("REFUSED: a row is not at w* / g*")
    if any(r["seed"] not in ORDER for r in rows):
        raise SystemExit("REFUSED: a seed outside the board's block")
    by = {(r["seed"], r["stream"]): r for r in rows}
    for name in STREAMS:
        prefix = []
        for s in ORDER:  # looks read the first n_k seeds IN ORDER: stop at the first missing one
            if (s, name) not in by:
                break
            prefix.append(by[(s, name)])
        lines, outcome = read_stream(prefix, seq)
        print(f"== {name}: in-order prefix {len(prefix)}")
        print("\n".join(lines))
        print(f"{name} OUTCOME: {outcome} (w* {W_STAR} NEAR-BAND, N 256, k 8)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else HERE / "wg_conf"))
