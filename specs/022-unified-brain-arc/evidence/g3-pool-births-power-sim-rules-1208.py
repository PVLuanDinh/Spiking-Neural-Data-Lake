"""Pre-claim power sim, cut B (POOL vs TEXT, SOLVED-LEARNED, cold): the two pre-data rules under debate.
Rule B: exact one-sided binomial (McNemar) on discordant pairs, win iff P(X >= fav | d, 1/2) <= 0.025.
Rule A: the same test at <= 0.05, plus fav >= 6.
Independent seeds (arm and TEXT solves drawn independently per seed): OPTIMISTIC, stated beside every figure."""

import math
import random

SIMS = 20000


def tail(k, d):
    return sum(math.comb(d, i) for i in range(k, d + 1)) / 2**d


def win(rule, fav, ag):
    d = fav + ag
    if d == 0:
        return False
    if rule == "B":
        return tail(fav, d) <= 0.025
    return fav >= 6 and tail(fav, d) <= 0.05


def power(rule, n, p_arm, p_text, seed=1208):
    rng = random.Random(seed)
    w = 0
    for _ in range(SIMS):
        fav = ag = 0
        for _ in range(n):
            a, t = rng.random() < p_arm, rng.random() < p_text
            fav += a and not t
            ag += t and not a
        w += win(rule, fav, ag)
    return w / SIMS


print("independent seeds, optimistic")
for rule in ("B", "A"):
    print(f"rule {rule}: null false-win n=20 at p=0.1/0.3/0.5:",
          [power(rule, 20, p, p) for p in (0.1, 0.3, 0.5)])
    for n in (12, 16, 20, 24, 30):
        cells = [f"p_text={pt} p_arm={pa}: {power(rule, n, pa, pt):.3f}"
                 for pt in (0.0, 0.05, 0.125) for pa in (0.45, 0.6)]
        print(f"rule {rule} n={n}: " + " | ".join(cells))
