"""The counting program that curiosity's picker is compared with, cut from the design's own files
(curiosity_pick_count_r2.py and _r3.py, project files architecture-1226/code): made-up lists, the look
and the rule, no brain. Nothing in it comes from instruments/curiosity_pick.py, so the two can
disagree."""

import itertools
from math import lgamma, log

import numpy as np

SPL = np.array(
    [[int(w in s) for w in range(6)] for s in itertools.combinations(range(6), 3) if 0 in s]
)
STEPS = [(w, k, c) for w in range(2) for k in range(3) for c in range(10)]
POS = [(w, k) for w in range(2) for k in range(3)]
TWO = 36  # lessons that two held recipes need


def says(s, X):
    return X[:, s[0]] ^ SPL[s[2]][X[:, 2 + s[1]]]


def texts(rg, n):
    return np.column_stack([rg.integers(2, size=(n, 2)), rg.integers(6, size=(n, 3))])


def bits(n, m, cost):
    return n - cost - (lgamma(n + 1) - lgamma(m + 1) - lgamma(n - m + 1)) / log(2)


class Problem:
    def __init__(self, rg, kind, rule, no, need):
        self.kind, self.rule, self.no, self.need = kind, rule, no, need
        self.X, self.E = texts(rg, 128), texts(rg, 128)
        self.n = int(rg.choice([16, 24, 32]))
        if kind == "noise":
            self.y, self.Ey = rg.integers(2, size=128), rg.integers(2, size=128)
        else:
            if kind == "one":
                f = lambda X: says(rule[0], X)  # noqa: E731
            elif kind == "two" and rule[2] == "xor":
                f = lambda X: says(rule[0], X) ^ says(rule[1], X)  # noqa: E731
            elif kind == "two":
                f = lambda X: says(rule[0], X) & says(rule[1], X)  # noqa: E731
            else:
                f = lambda X: SPL[rule[0]][X[:, 2 + rule[2]]] ^ SPL[rule[1]][X[:, 2 + rule[3]]]  # noqa: E731
            self.y, self.Ey = f(self.X), f(self.E)
        self.tried, self.solved, self.seen = False, None, None
        self.cell = np.array([self.X[:, w] * 6 + self.X[:, 2 + k] for w, k in POS])

    def table(self, z, use):
        out = []
        for q in range(6):
            c = self.cell[q, : self.n][use]
            a = np.bincount(c, minlength=12)
            b = np.bincount(c, weights=z[use], minlength=12)
            out.append(
                (int(np.minimum(b, a - b).sum()), bool((a > 0).all()), (b * 2 > a).astype(int))
            )
        return out

    def ideas(self, lib):
        """(misses, cost in bits, all cells seen, idea)."""
        n, found = self.n, []
        y, every = self.y[:n], np.ones(n, bool)
        for q, (m, ok, t) in enumerate(self.table(y, every)):
            found.append((m, 12 + np.log2(6), ok, ("one", q, tuple(t))))
        if lib:
            R, L = np.array([says(r, self.X[:n]) for r in lib]), len(lib)
            for i, r in enumerate(lib):
                for q, (m, ok, t) in enumerate(self.table(y ^ R[i], every)):
                    found.append((m, 12 + np.log2(12 * L), ok, ("xor", r, q, tuple(t))))
                on = R[i] == 1
                m0 = int(y[~on].sum())
                for q, (m, ok, t) in enumerate(self.table(y, on)):
                    found.append((m + m0, 12 + np.log2(12 * L), ok, ("and", r, q, tuple(t))))
            if L > 1:
                A = R.astype(float)
                B, mis, ok, g = 1 - A, 0, True, []
                for P in (B, A):
                    for Q in (B, A):
                        n1, n0 = (P * y) @ Q.T, (P * (1 - y)) @ Q.T
                        mis, ok = mis + np.minimum(n1, n0), ok & ((n1 + n0) > 0)
                        g.append(n1 > n0)
                for i, j in itertools.combinations(range(L), 2):
                    if mis[i, j] == 0:
                        table = tuple(int(h[i, j]) for h in g)
                        cost = 4 + np.log2(L * (L - 1) / 2)
                        found.append((0, cost, bool(ok[i, j]), ("two", lib[i], lib[j], table)))
        return found

    def exam(self, idea):
        X = self.E
        if idea[0] == "two":
            p = np.array(idea[3])[2 * says(idea[1], X) + says(idea[2], X)]
        else:
            w, k = POS[idea[-2]]
            t = np.array(idea[-1])[X[:, w] * 6 + X[:, 2 + k]]
            if idea[0] == "one":
                p = t
            else:
                p = t ^ says(idea[1], X) if idea[0] == "xor" else t & says(idea[1], X)
        return bool((p == self.Ey).all())

    def enough(self, idea):
        return self.n >= (TWO if idea[0] == "two" else self.need)

    def look(self, lib):
        key = (self.n, len(lib))
        if self.seen != key:
            self.found, self.seen = self.ideas(lib), key
            self.ready = max(
                (
                    bits(self.n, 0, i[1])
                    for i in self.found
                    if i[0] == 0 and i[2] and self.enough(i[3])
                ),
                default=-1.0,
            )
        return self.found

    def works(self, lib):
        if self.kind == "other":
            return self.n >= 128
        fits = [i for i in self.look(lib) if i[0] == 0 and i[2]]
        for _, _, _, idea in sorted(fits, key=lambda i: i[1])[:8]:
            if self.exam(idea):
                return idea if self.enough(idea) else None
        return None


def rule(still, lib):
    """The signed rule: READY with enough lessons, most bits first, else the first with all 128."""
    for p in still:
        p.look(lib)
    ready = [p for p in still if p.ready > 0]
    if ready:
        return max(ready, key=lambda p: (p.ready, -p.no))
    return min((p for p in still if p.n >= 128), key=lambda p: p.no, default=None)


def as_step(q, t):
    w, k = POS[q]
    t = np.array(t).reshape(2, 6)
    for c in range(10):
        for f in (0, 1):
            if (t == np.array([SPL[c] ^ f, 1 - SPL[c] ^ f])).all():
                return (w, k, c)
    return None


def life(seed, arrive, need, evening, nights=60, parts=(10, 16, 4, 10), pool=14):
    """One list of 40 problems over `nights`; `evening(problems, recipes, picked)` sees every pick.
    How many are solved at the end, by the count's own idea of solving."""
    rg = np.random.default_rng([21, seed, arrive])
    steps = [STEPS[i] for i in rg.permutation(60)[:pool]]
    kinds = [("one", (s,)) for s in steps[: parts[0]]]
    while len(kinds) < parts[0] + parts[1]:
        a, b = rg.permutation(pool)[:2]
        if steps[a][:2] != steps[b][:2]:
            kinds.append(("two", (steps[a], steps[b], "xor" if len(kinds) % 2 else "and")))
    for _ in range(parts[2]):
        i, j = rg.permutation(3)[:2]
        kinds.append(("other", (int(rg.integers(10)), int(rg.integers(10)), int(i), int(j))))
    kinds += [("noise", None)] * parts[3]
    kinds = [kinds[i] for i in rg.permutation(sum(parts))]
    problems = [Problem(rg, k, r, no, need) for no, (k, r) in enumerate(kinds)]
    more, lib = rg.random((nights, len(problems))), []
    for t in range(nights):
        still = [p for p in problems if not p.tried]
        picked = rule(still, lib)
        evening(still, lib, picked)
        if picked is not None:
            picked.tried, idea = True, picked.works(lib)
            if idea:
                picked.solved = t
                if idea is not True and idea[0] != "two":
                    s = as_step(idea[-2], idea[-1])
                    if s and s not in lib:
                        lib.append(s)
        short = [p.no for p in problems if not p.tried and p.n < 128]
        for no in sorted(short, key=lambda no: more[t, no])[: arrive // 8]:
            problems[no].n += 8
    return sum(p.solved is not None for p in problems)
