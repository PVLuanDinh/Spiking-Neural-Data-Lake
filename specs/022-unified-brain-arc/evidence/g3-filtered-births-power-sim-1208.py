"""Pre-claim power simulation, filtered births r1 (A 19:39Z: primary FILTERED vs TEXT, secondary POOL vs TEXT,
sized separately, no pooling; FILTERED vs POOL not sized on solves). n = 20 counted seeds, one look.
Rule (INTENTS-1207 sec 2, as the survival-draw sim): win iff >= 6 discordant pairs favour the arm, none against.
Per seed the two arms' solves are drawn independently at rates p_arm and p_text (no shared-learning term: cold
TEXT learned 0/3, so a shared term only removes discordance; omitted = optimistic, disclosed).
Anchors (exposed dev seeds, cold): FILTERED 3/3, POOL 3/3, TEXT 0/3. p_arm swept 0.3-0.9, p_text 0-0.25."""

import random

N, SIMS = 20, 20000


def power(p_arm, p_text, seed=1208):
    rng = random.Random(seed)
    wins = 0
    for _ in range(SIMS):
        fav = ag = 0
        for _ in range(N):
            a, t = rng.random() < p_arm, rng.random() < p_text
            fav += a and not t
            ag += t and not a
        wins += fav >= 6 and ag == 0
    return wins / SIMS


print("null check (p_arm = p_text):", {p: power(p, p) for p in (0.0, 0.1, 0.25)})
for p_text in (0.0, 0.05, 0.125, 0.25):
    print(f"p_text={p_text}: " + "  ".join(f"p_arm={p}: {power(p, p_text):.3f}" for p in (0.3, 0.45, 0.6, 0.75, 0.9)))
