# ruff: noqa: E501
"""OG1 Stage 1 ROUND 8 candidate (A6.3 item 3): the within-burst permutation null plus an ENVELOPE-PRESERVING
conditional surrogate as the spatial attribution. Synthetic development only; never run on organoid data here.

    read(session) -> {"E": float, "readable": bool, "spatial": bool, "E_full": float}

`session`: `units` (spike-time arrays, s), `x_pos`, `y_pos`, `duration_s`; optional `w_ms` (default 5), `g`
(default 4), `subject` (seed label). States: a bin's code is the bit set of the spatial groups (median split of
x, and of y for G = 4) holding at least one spike (A4.1). Bursts = maximal non-silent stretches; equal consecutive
codes collapse to runs; transitions = consecutive run pairs inside one burst.

D = the block-pooled quasi-independence deviance (bits / transition) of the transition table (round 6).

E_full = D - q95(D) under the within-burst run permutation null (round 7, #4713 D3).

E (the attribution) = D - q95(D) under the CONDITIONAL surrogate. Every run keeps its place and its length, so a
burst keeps its population-count sequence (active groups per bin, in order) and its run lengths; only the run's
group pattern is exchanged, among runs of one stratum
    (burst, window of <= WINDOW bins inside the burst, population count, rate class),
with no two equal codes made adjacent (so T is kept). Rate class = floor(2 log2(spikes per bin of the run)).
Why the rate class: which groups are active at a given population count depends on the shared rate whenever the
groups' rates differ (a large group dominates the singletons at a low rate), so a population-count stratum alone
lets the envelope through (the judge's popcount-stratified shuffle, probe_strat, 6/10). Given the spike count,
a separable no-order law (unit rate lambda_u r(t)) draws the units as one multinomial in every bin; the class is
the coarse version of that conditioning. The window keeps a slow change of the units' weights (drift, a
background / core mixture inside one stretch) out of the exchange.

readable: T >= 10 x distinct observed off-diagonal cells. spatial = readable and E_full > 0 and E > 0.
"""

import hashlib
import itertools
import math
import random

import numpy as np

from snn_data_lake.infra._mathutils import q95

N_NULL = 200
WINDOW = 64
TRIES = 50
W_MS, G = 5, 4
G_GRID = (2, 4)


# Restated from og1_succession (not on the battery's import path); keep the semantics identical.
def bin_counts(units, duration_s, w_ms):
    n_bins = max(1, math.ceil(duration_s * 1000.0 / w_ms))
    out = np.zeros((n_bins, len(units)), dtype=np.int32)
    for u, t in enumerate(units):
        t = np.asarray(t, dtype=np.float64)
        if t.size and t.min() < 0:
            raise ValueError(f"REFUSED: negative spike time {t.min()} in unit {u}")
        idx = np.minimum((t * 1000.0 / w_ms).astype(np.int64), n_bins - 1)
        out[:, u] = np.bincount(idx, minlength=n_bins)
    return out


def spatial_groups(x, y, g):
    if g not in G_GRID:
        raise ValueError(f"REFUSED: G must be one of {G_GRID} (A4.1), got {g}")
    x, y = np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64)
    group = (x > np.median(x)).astype(np.int64)
    if g == 4:
        group += 2 * (y > np.median(y))
    return group


def encode(counts, groups, g):
    member = np.zeros((counts.shape[1], g), dtype=np.int32)
    member[np.arange(len(groups)), groups] = 1
    fired = (counts @ member) > 0
    return (fired * (1 << np.arange(g))).sum(axis=1)


def qi_fit(n):
    """Quasi-independence expected table: IPF to the row and column margins, diagonal structurally zero."""
    k = n.shape[0]
    mask = 1.0 - np.eye(k)
    rs, cs = n.sum(axis=1), n.sum(axis=0)
    a, b = np.ones(k), np.ones(k)
    m = mask.copy()
    for _ in range(1000):
        prev = m
        rm = (a[:, None] * b[None, :] * mask).sum(axis=1)
        a = np.where(rm > 0, a * rs / np.where(rm > 0, rm, 1.0), 0.0)
        cm = (a[:, None] * b[None, :] * mask).sum(axis=0)
        b = np.where(cm > 0, b * cs / np.where(cm > 0, cm, 1.0), 0.0)
        m = a[:, None] * b[None, :] * mask
        if np.abs(m - prev).max() < 1e-10:
            break
    return m


def deviance(i, j, k):
    """(D, occupied cells) of the transitions (i[t], j[t]); D = inf when a fit loses an occupied cell."""
    i, j = np.asarray(i, dtype=np.int64), np.asarray(j, dtype=np.int64)
    t = len(i)
    if t == 0:
        return math.inf, 0
    nb = max(1, min(10, t // 50))
    blk = np.arange(t) * nb // t
    nbk = (
        np.bincount(blk * k * k + i * k + j, minlength=nb * k * k)
        .reshape(nb, k, k)
        .astype(np.float64)
    )
    m = sum(qi_fit(x) for x in nbk)
    n = nbk.sum(axis=0)
    pos = n > 0
    if (m[pos] <= 0).any():
        return math.inf, int(pos.sum())
    return float((n[pos] * np.log2(n[pos] / m[pos])).sum() / t), int(pos.sum())


def pairs(seqs):
    si, sj = [], []
    for r in seqs:
        for a, b in itertools.pairwise(r):
            if a != b:
                si.append(a)
                sj.append(b)
    return si, sj


def shuffled_no_repeat(rng, runs):
    s = list(runs)
    for _ in range(TRIES):
        rng.shuffle(s)
        if all(a != b for a, b in itertools.pairwise(s)):
            break
    return s


def burst_runs(states, n):
    """Per run inside a burst: code, burst id, start bin within the burst, length, spikes."""
    states, n = np.asarray(states, dtype=np.int64), np.asarray(n, dtype=np.int64)
    on = states != 0
    opens = on & np.r_[True, ~on[:-1]]
    burst = np.cumsum(opens)
    heads = np.flatnonzero(np.r_[True, states[1:] != states[:-1]])
    length = np.diff(np.r_[heads, len(states)])
    spikes = np.add.reduceat(n, heads)
    keep = states[heads] != 0
    heads, b = heads[keep], burst[heads[keep]]
    return states[heads], b, heads - np.flatnonzero(opens)[b - 1], length[keep], spikes[keep]


class Conditional:
    """Run-level stratified exchange: the code of each run moves only among runs of the same stratum."""

    def __init__(self, code, burst, start, length, spikes, multi):
        keep = multi[burst]
        self.code, self.burst = code[keep], burst[keep]
        b_len = np.zeros(burst.max() + 1, np.int64)
        np.maximum.at(b_len, burst, start + length)
        n_win = -(-b_len[self.burst] // WINDOW)
        win = start[keep] * n_win // b_len[self.burst]
        pc = np.array([bin(c).count("1") for c in self.code])
        rate = np.floor(2 * np.log2(spikes[keep] / length[keep])).astype(np.int64)
        key = np.stack([self.burst, win, pc, rate], axis=1)
        self.stratum = np.unique(key, axis=0, return_inverse=True)[1].ravel()
        block = np.unique(np.stack([self.burst, win], axis=1), axis=0, return_inverse=True)[
            1
        ].ravel()
        self.slots = np.argsort(self.stratum, kind="stable")
        bounds = np.flatnonzero(np.r_[True, block[1:] != block[:-1]])
        size = np.diff(np.r_[bounds, len(block)])
        self.span = np.stack([np.repeat(bounds, size), np.repeat(bounds + size, size)], axis=1)
        self.window_strata = {}  # window start -> the window's strata of more than one run, as run indices
        for lo, hi in zip(bounds, bounds + size, strict=True):
            st = self.stratum[lo:hi]
            sel = (lo + np.flatnonzero(st == s) for s in np.unique(st))
            self.window_strata[int(lo)] = [x for x in sel if len(x) > 1]
        self.fallbacks = 0

    def draw(self, rng):
        """One surrogate run-code sequence. A window whose stratified shuffle makes two equal codes adjacent is
        reshuffled (up to TRIES times); a pair still left is repaired by swapping one of its two runs with a run of
        the same window and stratum that makes no new pair; a pair no swap repairs stays, and is dropped from the
        transitions (counted in `fallbacks`)."""
        out = np.empty_like(self.code)
        out[self.slots] = self.code[np.lexsort((rng.random(len(self.code)), self.stratum))]
        for lo in np.unique(self.span[self.bad(out), 0]):
            hi = self.span[lo, 1]
            for _ in range(TRIES):
                if not self.bad(out, lo, hi).size:
                    break
                for sel in self.window_strata[int(lo)]:
                    out[sel] = out[rng.permutation(sel)]
        # one sweep after all windows: a reshuffle can pair a window's first run with the last run before it
        for p in self.bad(out):
            if out[p] == out[p - 1] and not self.swap(out, p, rng):
                self.swap(out, p - 1, rng)
        # counted after the sweep: a later swap can repair an earlier pair
        self.fallbacks += len(self.bad(out))
        cut = np.flatnonzero(self.burst[1:] != self.burst[:-1]) + 1
        return np.split(out, cut)

    def bad(self, out, lo=0, hi=None):
        """Runs in [lo, hi) equal to the run before them in the same burst."""
        hi = len(out) if hi is None else hi
        p = np.arange(max(lo, 1), hi)
        return p[(out[p] == out[p - 1]) & (self.burst[p] == self.burst[p - 1])]

    def swap(self, out, p, rng):
        lo, hi = self.span[p]
        for q in rng.permutation(lo + np.flatnonzero(self.stratum[lo:hi] == self.stratum[p])):
            if (
                out[q] != out[p]
                and self.fits(out, q, out[p], skip=p)
                and self.fits(out, p, out[q], skip=q)
            ):
                out[p], out[q] = out[q], out[p]
                return True
        return False

    def fits(self, out, p, c, skip=-1):
        """Whether code `c` at run `p` has no equal neighbour inside the burst (run `skip` about to change)."""
        for q in (p - 1, p + 1):
            if 0 <= q < len(out) and q != skip and self.burst[q] == self.burst[p] and out[q] == c:
                return False
        return True


def read_states(states, n, subject, n_null=N_NULL):
    """The candidate on a bin-state sequence `states` with per-bin total spike counts `n`."""
    out = {"E": math.nan, "E_full": math.nan, "readable": False, "spatial": False}
    code, burst, start, length, spikes = burst_runs(states, n)
    multi = np.bincount(burst, minlength=int(burst.max()) + 1 if len(burst) else 1) > 1
    seqs = np.split(code, np.flatnonzero(burst[1:] != burst[:-1]) + 1) if len(code) else []
    seqs = [s for s in seqs if len(s) > 1]
    if not seqs:
        return {**out, "T": 0, "K": 0}
    codes = np.unique(np.concatenate(seqs))
    idx = np.full(int(codes.max()) + 1, -1)
    idx[codes] = np.arange(len(codes))
    k = len(codes)
    i, j = pairs([idx[s] for s in seqs])
    t = len(i)
    out.update(T=t, K=k)
    if k < 2:
        return out
    d_real, cells = deviance(i, j, k)
    if d_real == math.inf:
        return out
    out["readable"] = t >= 10 * cells
    cond = Conditional(code, burst, start, length, spikes, multi)
    full, alt = [], []
    for kk in range(n_null):
        rng = random.Random(f"og1.null:{subject}:{kk}")
        full.append(deviance(*pairs(shuffled_no_repeat(rng, idx[s]) for s in seqs), k)[0])
        seed = int.from_bytes(
            hashlib.sha256(f"og1.cond:{subject}:{kk}".encode()).digest()[:8], "big"
        )
        alt.append(deviance(*pairs(idx[s] for s in cond.draw(np.random.default_rng(seed))), k)[0])
    out["E_full"] = d_real - q95(full)
    out["E"] = d_real - q95(alt)
    out["fallbacks"] = cond.fallbacks
    out["spatial"] = bool(out["readable"] and out["E_full"] > 0 and out["E"] > 0)
    return out


def read(session):
    w, g = session.get("w_ms", W_MS), session.get("g", G)
    counts = bin_counts(session["units"], session["duration_s"], w)
    states = encode(counts, spatial_groups(session["x_pos"], session["y_pos"], g), g)
    r = read_states(states, counts.sum(axis=1), session.get("subject", "og1"))
    return {key: r[key] for key in ("E", "readable", "spatial", "E_full")}
