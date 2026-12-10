"""Pre-claim power simulation, survival draw r3, n=20, one look.
Rule (INTENTS-1207 sec 2): win iff >=6 discordant pairs favour, none against."""

import random

N, SIMS, K = 20, 20000, 4


def seed_pair(rng, p_e, b, top, L, C, mode):
    learned = rng.random() < L  # shared: same teaching stream per seed
    if learned:
        return True, True
    out = []
    pools = [
        [(rng.uniform(1.6, 3.0), rng.random()) for _ in range(K) if rng.random() < p_e]
        for _ in range(C)
    ]
    for arm in ("S", "R"):
        solved = False
        for pool in pools:
            if not pool:
                continue
            if arm == "S":
                i = max(range(len(pool)), key=lambda i: pool[i][0])
            else:
                i = rng.randrange(len(pool))
            ranks = sorted(range(len(pool)), key=lambda i: -pool[i][0])
            dur = top if (mode == "effect" and ranks[0] == i) else b
            if pool[i][1] < dur:
                solved = True
                break
        out.append(solved)
    return tuple(out)


def power(**kw):
    rng = random.Random(1208)
    wins = 0
    disc = 0
    for _ in range(SIMS):
        fav = ag = 0
        for _ in range(N):
            s, r = seed_pair(rng, **kw)
            fav += s and not r
            ag += r and not s
        disc += fav + ag
        wins += fav >= 6 and ag == 0
    return wins / SIMS, disc / SIMS / N


print("design check: d=3/8 all-favour ->", end=" ")
rng = random.Random(1)
w = 0
for _ in range(SIMS):
    f = sum(rng.random() < 3 / 8 for _ in range(N))
    w += f >= 6
print(round(w / SIMS, 3))
for p_e in (0.35, 0.6):
    for C in (1, 2, 3):
        for mode, top in (("null", None), ("effect", 1.0), ("effect", 0.6)):
            pw, d = power(p_e=p_e, b=1 / 7, top=top or 0, L=0.5, C=C, mode=mode)
            print(f"p_e={p_e} C={C} {mode:6} top={top}: power={pw:.3f} discord/seed={d:.3f}")
