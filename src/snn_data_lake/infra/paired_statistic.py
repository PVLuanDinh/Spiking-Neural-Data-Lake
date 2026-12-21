"""The plan's seed-paired statistic (PLAN-FINAL Part F): paired t, exact sign-flip FPR, contrast.

GAP7 COMMIT 2 (2026-11-19, DESIGN-GAP7-IMPORT-DIRECTION.md section 7 item 2): moved VERBATIM from
instruments/paired_contrast.py -- byte-identical apart from this docstring and the imports. P4d: an
instrument measures the engine, so engine code may never import its own measuring code; the
statistic is shared by growth, faculties and instruments, so it lives in the shared infra tier
beside `_mathutils`, importing nothing from instruments. instruments/paired_contrast.py keeps the
seeded Monte-Carlo FPR mode and the g9 constructed-record campaign half and imports the names back.

The statistic, in one place:

  paired_t(diffs)              -- ties counted, never dropped; 0.0 when the sample has no variance
  permutation_fpr(diffs, bar)  -- the fraction of the 2^S sign flips whose t exceeds the bar (exact;
                                  meet-in-the-middle for every S up to 40, see below)
  permutation_fpr_detail(...)  -- the same count plus the population of its certified band
  contrast(name, diffs, bar)   -- one contrast decided BEFORE any number: a zero-variance
                                  sample is MET iff its common value is > 0 (recorded as
                                  degenerate), else NOT MET
  tost(name, diffs, margin)    -- two one-sided contrasts at a declared margin (n >= 2): EQUIVALENT only
                                  when BOTH are MET; the lower one alone is the non-inferiority reading
  T_BAR = 1.895                -- paired one-sided t, 7 d.f., alpha = 0.05
  T_BAR_S31 = 1.6973           -- paired one-sided t, 30 d.f. (S = 31), alpha = 0.05

MERGED 2026-10-03 (G1(c) P1-A, specs/022 evidence/g1c-carried-state.md 2.3): `permutation_fpr`
was a 2^S loop (hours at S = 31). The loop's body is REPLACED, not joined by a second path, by
the exact meet-in-the-middle count in this module: one mechanism for every S; the 2^S loop
survives only as the oracle in tests/test_paired_contrast.py. The definition is unchanged: the
fraction of the sign-flip masks with `paired_t(flipped) > bar`.

Why the count is exact. A sign flip leaves Q = sum(d*d) fixed, so with S' the flipped total,
m' = S'/n and var' = (Q - n m'^2)/(n - 1), t' = m'/sqrt(var'/n). For bar > 0, t' > bar
<=> S' > thr, thr = n * bar * sqrt(Q / (n (n - 1 + bar^2))) (t' is increasing in S' for S' >
0). The flips split into a left and a right half; each half's 2^h signed sums are enumerated,
the right's sorted, and each left sum counts the right sums above thr - s by bisection. The
one exception to the threshold rule is var' = 0 (every flipped value equal, possible only when
every |d| is equal): `paired_t` returns 0.0 there, so those (at most two) flips are decided by
`paired_t` itself, wherever they fall. Floating point: every flip whose reconstructed total
lies within a band |S' - thr| <= eps of the threshold is ALSO decided by `paired_t` on its
reconstructed vector, so the result equals the definition exactly whenever eps bounds the
combined rounding error (derived at `_band_eps`).

Standard library only. Deterministic; ASCII-only prints. No __main__: the statistic's self-check
is instruments/paired_contrast.main, and its oracle tests are tests/test_paired_contrast.py.
"""

import math
import numbers
from bisect import bisect_left, bisect_right
from fractions import Fraction
from typing import NamedTuple

# consolidates: instruments/prior_drift_harness.py (merge)
#   -- T_BAR, Contrast, paired_t, permutation_fpr and contrast moved here verbatim; the harness imports and
#   re-exports them (one implementation survives; the harness keeps every other symbol).
T_BAR = 1.895  # paired one-sided t, 7 d.f., alpha = 0.05 (PLAN-FINAL Part F preamble)
# paired one-sided t, 30 d.f. (S = 31), alpha = 0.05: pool_selection.t_quantile(0.95, 30) = 1.6972609 rounded UP
# at the fourth place (3.9e-5 stricter), as T_BAR = 1.895 rounds 1.8945786 up at the third. This module does
# NOT import pool_selection (an instrument: engine-side and shared code never import one, and a live module
# importing an EXEMPT instrument makes dormancy_gate name EXEMPT rows stale); the tie between the two lives in tests/test_pool_selection.py.
T_BAR_S31 = 1.6973

# above MITM_MAX_N the 2^(n/2) half-enumerations are refused, never approximated; more than MITM_MAX_BAND flips
# inside the band are refused, never a silent multi-hour loop; _U is the unit roundoff of an IEEE double;
# (_Q_MIN, _Q_MAX) is the sum-of-squares range inside which no square under- or overflows in the error bound
MITM_MAX_N = 40
MITM_MAX_BAND = 1 << 20
_U = 2.0**-53
_Q_MIN = 1e-250
_Q_MAX = 1e250


class Contrast(NamedTuple):
    name: str
    diffs: tuple
    t: float
    fpr: float
    degenerate: bool
    met: bool


def paired_t(diffs):
    """Paired one-sided t over the S seeds; ties are counted, never dropped. 0.0 when the sample
    has no variance -- that case is DEGENERATE and `contrast` decides it explicitly."""
    n = len(diffs)
    if n < 2:
        return 0.0
    mean = sum(diffs) / n
    var = sum((d - mean) ** 2 for d in diffs) / (n - 1)
    if var <= 0.0:
        return 0.0
    return mean / math.sqrt(var / n)


# distinct-from: faculties/action_gating.py, substrate/lake_recall.py, faculties/access_consciousness.py -- the hook's lexical matches (a top-k set, an index rebuild, an ignition threshold; also a LIF step and a salience readout) share only docstring vocabulary ("iff", "threshold") with the helpers below; none enumerates signed subset sums or counts sign flips and no module in src/ does (grep: no sign-flip counter, no meet-in-the-middle); the helpers REPLACE the body of this module's own permutation_fpr, they are not a second mechanism beside it
def _signed_sums(xs):
    """All 2^len(xs) signed sums of xs, accumulated left to right; bit k of an index is set iff xs[k] is
    negated (the mask convention of the original 2^S loop)."""
    sums = [0.0]
    for x in xs:
        sums = [s + x for s in sums] + [s - x for s in sums]
    return sums


def _threshold(n, bar, q):
    """The total S' a flip must exceed for t' > bar (bar > 0): n * bar * sqrt(Q / (n (n - 1 + bar^2)))."""
    # = sqrt(n Q) * bar / sqrt(bar^2 + n - 1), written with hypot so neither bar^2 overflows nor the quotient
    # underflows (fold of the P1 panel's F2: [1, 2] at bar 1e155 had read threshold 0.0 and fpr 0.5 against 0.0)
    return math.sqrt(n * q) * (bar / math.hypot(bar, math.sqrt(n - 1)))


def _band_eps(n, q):
    """Half-width of the band around the threshold inside which a flip is decided by `paired_t` itself.

    A conservative bound on the combined floating error, as an absolute error on S'. Write s = sqrt(n*Q) and
    u = 2^-53; s bounds S', thr and A = sum|d| (Cauchy-Schwarz; thr < s for n >= 2); the sums below add
    non-negative terms, so each carries a relative error of at most (number of additions) * u.
      (a) a half-sum of h terms plus the final s_left + s_right: at most n*u*A <= n*u*s;
      (b) thr: Q has relative error <= (n + 1)u, the remaining operations (n*Q, sqrt(n - 1), hypot, the
          division and the product, each <= 2u) add <= 10u, the square roots halve their part; at most
          (n + 12)u * thr <= (n + 12)u*s;
      (c) `paired_t` on the reconstructed vector: its mean carries n*u*A/S' + u, its centred variance sums n
          NON-negative squares (no cancellation: <= (n + 3)u, the second-order n*(mean error)^2/var is far
          smaller), the division, square root and division add 3u: a relative error eta <= n*u*A/S' +
          (n + 3)u/2 + 5u on t. t grows at least like S' (d ln t / dS' >= 1/S'), so eta moves the decision
          boundary by at most eta*S' <= (1.5 n + 7)u*s;
      (d) the two bisect keys (thr +- eps) - s: <= 4u*s.
    The total is <= (3.5 n + 23)u*s, below 4(n + 16)u*s, about 2e-14*s at n = 31; the bound is floored at
    1e-9*s (about 10^5 times that at n = 31; the cost is only a larger, still tiny, band re-decided by
    `paired_t`). The bound assumes no square under- or overflows: `permutation_fpr_detail` refuses a Q outside
    (_Q_MIN, _Q_MAX).
    """
    scale = math.sqrt(n * q)
    return max(4.0 * (n + 16) * _U * scale, 1e-9 * scale)


def _flipped(xs, mask):
    return [(-d if (mask >> i) & 1 else d) for i, d in enumerate(xs)]


def _decide(flipped, bar):
    """THE definition of a hit; every flip the threshold rule cannot certify is decided here."""
    return paired_t(flipped) > bar


def _equal_flip_masks(xs):
    """The masks of the flips whose values are all equal (possible only when every |d| is equal): all +m and
    all -m. `paired_t` returns 0.0 for them whatever the threshold says (zero variance)."""
    if len({abs(x) for x in xs}) != 1:
        return ()
    all_pos = sum(1 << i for i, x in enumerate(xs) if x < 0)
    return (all_pos, ((1 << len(xs)) - 1) ^ all_pos)


def permutation_fpr_detail(diffs, bar=T_BAR):
    """(fpr, band_population): the exact false-positive rate of this test on THIS sample -- the fraction of the
    2^n sign flips whose paired t exceeds the bar -- and the number of flips the threshold rule left to
    `paired_t` (the certified band). n < 2 or a zero sum of squares: (0.0, 0), as the 2^n loop gave. Refused
    (ValueError), never approximated: bar not in (0, inf), n above MITM_MAX_N, a sum of squares outside
    (_Q_MIN, _Q_MAX), a band of more than MITM_MAX_BAND flips. A non-finite difference makes every t nan:
    (0.0, 0), as the definition gives."""
    xs = [float(d) for d in diffs]
    n = len(xs)
    # the refusals come BEFORE the trivial answers (fold of the P1 panel's F3: [0, 0] at bar -1 had returned 0.0
    # where the definition gives 1.0, and 41 zeros had returned 0.0 instead of being refused)
    if not 0.0 < bar < math.inf:
        raise ValueError(f"bar must be in (0, inf) (the threshold needs bar > 0), got {bar!r}")
    if n > MITM_MAX_N:
        raise ValueError(f"n = {n} exceeds MITM_MAX_N = {MITM_MAX_N}: refused, never approximated")
    if n < 2 or not all(map(math.isfinite, xs)):
        return 0.0, 0
    q = sum(x * x for x in xs)
    if q == 0.0:
        return 0.0, 0
    if not _Q_MIN < q < _Q_MAX:
        raise ValueError(
            f"sum of squares {q!r} is outside ({_Q_MIN}, {_Q_MAX}): the bound needs it in range"
        )
    h = n // 2
    left = _signed_sums(xs[:h])
    right = _signed_sums(xs[h:])
    order = sorted(range(len(right)), key=right.__getitem__)
    rsorted = [right[j] for j in order]
    top = len(rsorted)
    thr = _threshold(n, bar, q)
    eps = _band_eps(n, q)
    hi, lo = thr + eps, thr - eps
    clear = 0
    spans = []  # (left index, first, last + 1) positions of the band in the sorted right sums
    for i, s in enumerate(left):
        a = bisect_right(rsorted, hi - s)  # right sums above this: S' > thr + eps, a hit
        b = bisect_left(rsorted, lo - s)  # right sums below this: S' < thr - eps, a miss
        clear += top - a
        if a > b:
            spans.append((i, b, a))
    band = sum(a - b for _, b, a in spans)
    if band > MITM_MAX_BAND:
        raise ValueError(f"{band} flips lie within the threshold band (> {MITM_MAX_BAND}): refused")
    hits = clear + sum(
        _decide(_flipped(xs, i | (order[j] << h)), bar) for i, b, a in spans for j in range(b, a)
    )
    # the zero-variance flips are decided by paired_t whichever path counted them: one in the band was
    # decided by paired_t already, one above it was counted as a hit (take that back), one below it was not
    for mask in _equal_flip_masks(xs):
        s, r = left[mask & ((1 << h) - 1)], right[mask >> h]
        if not lo - s <= r <= hi - s:
            hits += _decide(_flipped(xs, mask), bar) - (r > hi - s)
    return hits / float(1 << n), band


def permutation_fpr(diffs, bar=T_BAR):
    """The false-positive rate of this test on THIS sample: the fraction of the 2^S sign flips
    whose t exceeds the bar. Printed beside every contrast (Part F's preamble). Exact, by
    meet-in-the-middle, for every n up to MITM_MAX_N (`permutation_fpr_detail`)."""
    return permutation_fpr_detail(diffs, bar)[0]


def contrast(name, diffs, bar=T_BAR):
    """One contrast, decided BEFORE any number: a zero-variance set of differences is MET iff its
    common value is > 0 (recorded as degenerate) and NOT MET otherwise."""
    diffs = tuple(float(d) for d in diffs)
    degenerate = len(set(diffs)) <= 1
    if degenerate:
        return Contrast(name, diffs, 0.0, 0.0, True, bool(diffs and diffs[0] > 0.0))
    t = paired_t(diffs)
    return Contrast(name, diffs, t, permutation_fpr(diffs, bar), False, t > bar)


def _tied_fpr(n, bar):
    """The exact sign-flip FPR of an all-tied sample of n, decided by rule, not float arithmetic (r3,
    lens B B2): a flip with k signs negative has mean m = (n - 2k)/n (in units of the common value) and
    t = m sqrt(n - 1) / sqrt(1 - m^2), a function of n and k alone; k in {0, n} has zero variance and no
    t, so it never counts. Each other k counts C(n, k) when t > bar, compared in exact arithmetic."""
    b2, hits = Fraction(bar) ** 2, 0
    for k in range(1, n):
        m = Fraction(n - 2 * k, n)
        if m > 0 and m * m * (n - 1) > b2 * (1 - m * m):
            hits += math.comb(n, k)
    return hits / 2**n


class Equivalence(NamedTuple):
    name: str
    margin: float
    lower: Contrast  # H0 mean <= -margin, read on d + margin
    upper: Contrast  # H0 mean >= +margin, read on margin - d
    degenerate: bool  # a zero-variance half (an all-tied sample: both), read by its common value
    non_inferior: bool  # lower.met
    equivalent: bool  # lower.met and upper.met


def tost(name, diffs, margin, bar=T_BAR):
    """Two one-sided tests (TOST, Lakens 2017) at a margin declared BEFORE any number (design
    g3-tost-retention-matrix-DESIGN-1221.md D1, r1 F4). `diffs` are arm minus reference per seed (a loss is
    negative), at least two (one seed has no error control: refused). EQUIVALENT only when BOTH halves are
    MET at `bar`: lower = `contrast` on d + margin, upper = `contrast` on margin - d; NON-INFERIOR is the
    lower half alone. Each half is decided by `contrast`, so a zero-variance LOWER half reads by its common
    value (ruling 9a, a non-inferiority bar); a zero-variance UPPER half reads NOT MET (9a is not extended
    to it, r3: fail closed until A+B rule), so an all-tied sample is never EQUIVALENT. The record says
    `degenerate`; such a half records its exact sign-flip FPR decided by rule (`_tied_fpr`, where
    `contrast` records 0.0). No default margin; a bool, a non-real, NaN, a margin <= 0 or inf is refused
    (ValueError)."""
    if isinstance(margin, bool) or not isinstance(margin, numbers.Real):
        raise ValueError(f"a TOST margin is a finite real > 0 declared before data, got {margin!r}")
    margin = float(margin)
    if not 0.0 < margin < math.inf:
        raise ValueError(f"a TOST margin is a finite real > 0 declared before data, got {margin!r}")
    diffs = tuple(float(d) for d in diffs)
    if len(diffs) < 2:
        raise ValueError(
            f"a TOST needs at least two seeds (one has no error control), got {len(diffs)}"
        )

    def half(label, xs, reach):
        c = contrast(f"{name} {label}", xs, bar)
        return (
            c._replace(fpr=_tied_fpr(len(c.diffs), bar), met=c.met and reach) if c.degenerate else c
        )

    lower = half("lower (d + margin > 0)", [d + margin for d in diffs], True)
    upper = half("upper (margin - d > 0)", [margin - d for d in diffs], False)  # 9a: lower only
    degenerate = lower.degenerate or upper.degenerate
    return Equivalence(name, margin, lower, upper, degenerate, lower.met, lower.met and upper.met)
