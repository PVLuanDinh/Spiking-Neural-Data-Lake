"""Pre-claim power simulations for the G3 births rows (g3-filtered-births-DESIGN-1208.md), one module for both.

Promoted 2026-12-10 under P4c (A+B compose ruling) from the two evidence scripts that sized counted rows still in
force: g3-filtered-births-power-sim-1208.py (r1: the ">= 6 favour, none against" bar, rule BAR6, n = 20; its 0.53
is why r2 left that bar) and g3-pool-births-power-sim-rules-1208.py (r2 cut B: rule B, exact one-sided McNemar at
<= 0.025, n = 24 power 0.87; fallback rule A, <= 0.05 plus >= 6 favouring, n = 20 power 0.83). The copies the
recorded tables came from are pinned at bb36e2be0 (the FILTERED guard row's 20/24 floor had no script: A
checked it as an exact binomial; `floor_power` is that check, asserted to A's three decimals) (git show bb36e2be0:specs/022-unified-brain-arc/evidence/...).
Same model, same seed (1208), same 20,000 runs per cell: every cell reseeds, so a cell's value does not depend on
which other cells run. Seeds are drawn INDEPENDENTLY per arm (OPTIMISTIC, stated beside every figure).

  python -m snn_data_lake.instruments.g3_births_power_sim table   # the two scripts' full tables
  python -m snn_data_lake.instruments.g3_births_power_sim         # self-check: the recorded cells

Self-check tolerance 0.0055: the design text rounded the scripts' 3-decimal print to two decimals (two roundings:
e.g. 0.9045 printed 0.905, recorded 0.91), so a recomputed cell must lie within 0.0055 of the recorded figure. The
simulation is deterministic and the full 20,000 runs per cell are used (no reduced run)."""

import math
import random
import sys

SIMS, SEED = 20000, 1208
GRADIENT_CLAIM = {
    "power": (
        "NOT_A_RULE",
        "a Monte Carlo count of how often a decision rule wins on simulated paired outcomes; it "
        "counts wins, updates no weight and computes no gradient",
    ),
}


def tail(k, d):
    """P(X >= k) for X ~ Binomial(d, 1/2)."""
    return sum(math.comb(d, i) for i in range(k, d + 1)) / 2**d


def win(rule, fav, ag):
    """Rule BAR6: >= 6 favour, none against. B: tail <= 0.025. A: tail <= 0.05 and >= 6 favour."""
    if rule == "BAR6":
        return fav >= 6 and ag == 0
    d = fav + ag
    if d == 0:
        return False
    if rule == "B":
        return tail(fav, d) <= 0.025
    if rule == "A":
        return fav >= 6 and tail(fav, d) <= 0.05
    raise ValueError(f"unknown rule {rule!r}")


def power(rule, n, p_arm, p_text, seed=SEED, sims=SIMS):
    rng = random.Random(seed)
    w = 0
    for _ in range(sims):
        fav = ag = 0
        for _ in range(n):
            a, t = rng.random() < p_arm, rng.random() < p_text
            fav += a and not t
            ag += t and not a
        w += win(rule, fav, ag)
    return w / sims


#: (rule, n, p_arm, p_text) -> the power recorded in g3-filtered-births-DESIGN-1208.md (r2 section)
RECORDED = {
    ("BAR6", 20, 0.45, 0.05): 0.53,
    ("B", 20, 0.45, 0.05): 0.76,
    ("B", 20, 0.6, 0.05): 0.96,
    ("B", 24, 0.45, 0.05): 0.87,
    ("B", 24, 0.6, 0.05): 0.99,
    ("B", 24, 0.45, 0.125): 0.58,
    ("B", 24, 0.6, 0.125): 0.91,
    ("A", 20, 0.45, 0.05): 0.83,
    ("A", 20, 0.6, 0.05): 0.98,
    ("B", 20, 0.45, 0.125): 0.47,
    ("B", 20, 0.6, 0.125): 0.82,
    ("A", 24, 0.45, 0.05): 0.92,
    ("A", 24, 0.6, 0.05): 1.00,
    # null false-win at n = 20, recorded as percentages to one decimal (0.2% / 0.9% / 1.1%; 0.2% / 1.8% / 2.1%)
    ("B", 20, 0.1, 0.1): 0.002,
    ("B", 20, 0.3, 0.3): 0.009,
    ("B", 20, 0.5, 0.5): 0.011,
    ("A", 20, 0.1, 0.1): 0.002,
    ("A", 20, 0.3, 0.3): 0.018,
    ("A", 20, 0.5, 0.5): 0.021,
}
#: the FILTERED guard row's floor (r3: PASS iff >= 20 of 24 seeds solve), exact binomial, no simulation:
#: true rate -> power as A checked it (r3 folds: 0.994 / 0.915 / 0.713 / 0.247)
FLOOR = (20, 24)
FLOOR_RECORDED = {0.95: 0.994, 0.90: 0.915, 0.85: 0.713, 0.75: 0.247}


def floor_power(rate, k=FLOOR[0], n=FLOOR[1]):
    """P(X >= k) for X ~ Binomial(n, rate): the guard row's PASS probability at a true solve rate."""
    return sum(math.comb(n, i) * rate**i * (1 - rate) ** (n - i) for i in range(k, n + 1))


TOL = 0.0055


def table():
    print("independent seeds, optimistic")
    print(
        "rule BAR6 null (p_arm = p_text, n=20):",
        {p: power("BAR6", 20, p, p) for p in (0.0, 0.1, 0.25)},
    )
    for p_text in (0.0, 0.05, 0.125, 0.25):
        cells = "  ".join(
            f"p_arm={p}: {power('BAR6', 20, p, p_text):.3f}" for p in (0.3, 0.45, 0.6, 0.75, 0.9)
        )
        print(f"rule BAR6 n=20 p_text={p_text}: {cells}")
    for rule in ("B", "A"):
        print(
            f"rule {rule}: null false-win n=20 at p=0.1/0.3/0.5:",
            [power(rule, 20, p, p) for p in (0.1, 0.3, 0.5)],
        )
        for n in (12, 16, 20, 24, 30):
            cells = [
                f"p_text={pt} p_arm={pa}: {power(rule, n, pa, pt):.3f}"
                for pt in (0.0, 0.05, 0.125)
                for pa in (0.45, 0.6)
            ]
            print(f"rule {rule} n={n}: " + " | ".join(cells))


def self_check():
    bad = []
    for (rule, n, pa, pt), want in RECORDED.items():
        got = power(rule, n, pa, pt)
        if abs(got - want) > TOL:
            bad.append(f"{rule} n={n} p_arm={pa} p_text={pt}: {got:.4f} vs recorded {want}")
    for rate, want in FLOOR_RECORDED.items():  # exact: A's three decimals, so tolerance 0.0005
        if abs(floor_power(rate) - want) > 0.0005:
            bad.append(f"floor 20/24 at rate {rate}: {floor_power(rate):.4f} vs recorded {want}")
    try:  # red: an unknown rule must refuse, never score
        win("C", 6, 0)
        bad.append("an unknown rule scored instead of refusing")
    except ValueError:
        pass
    if power("B", 20, 0.45, 0.45) > 0.05:  # null control: equal rates must not win under rule B
        bad.append("rule B wins above 5% under the null")
    for line in bad:
        print("g3_births_power_sim self-check FAILED:", line)
    if not bad:
        print(
            f"g3_births_power_sim self-check OK: {len(RECORDED)} recorded cells within {TOL}; null and refusal reds hold"
        )
    return 1 if bad else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["table"]:
        table()
        raise SystemExit(0)
    raise SystemExit(self_check())
