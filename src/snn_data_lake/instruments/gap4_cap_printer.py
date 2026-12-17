"""GAP4 build step 7, the CAP PRINTER (PREREG-GAP4-STANDING-PROBLEM.r11 section 9.2a, OPEN-9).

The cap is the registered per-condition seed count of the main flip-rate report: the smallest whole
n of 2 or more at which the t interval on a mean per-seed rate has half-width at or below
HALF_WIDTH (1/6, OD-4) for EVERY possible sample of rates in [0, 1]. The report uses the SAMPLE SD,
whose largest value is SD_CEILING * sqrt(n / (n - 1)), so the half-width ceiling is

    t(LEVEL, n - 1) * SD_CEILING * sqrt(n / (n - 1)) / sqrt(n)  =  t * 0.5 / sqrt(n - 1)

and the condition is  3 * t(.95, n - 1) <= sqrt(n - 1)  (the same thing, written the way r11 writes
it). n is found by stepping upward from N_MIN. The registered value 28 is a HYPOTHESIS until this
module prints it (r11 9.2: "the printed value stands").

No data is read and no seed is run. The quantile is the repository's own: it REUSES
instruments/pool_selection.t_quantile (exact for an integer d.f.; P2, no second implementation),
imported lazily because that module pulls torch. A planted check runs FIRST on constructed
quantile tables whose answers were computed by hand; if it is red, nothing is printed as the cap.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.gap4_cap_printer
"""

import math

# distinct-from: instruments/pool_selection.py -- power_s steps S for a two-quantile POWER rule on a
#   paired t; this steps n for a one-quantile worst-case HALF-WIDTH of a descriptive interval, and
#   REUSES pool_selection.t_quantile rather than re-implementing it (P2).
# distinct-from: gates/doc_budget_gate.py -- a word ceiling on documents; unrelated to seed counts.
# distinct-from: reservoir/neural_sampling.py -- spike-state sampling; no sample-size search there.
# distinct-from: readout/laminar_local_readout.py -- an EMA step size; no sample-size search there.

LEVEL = 0.95  # OPEN-3 (.90 two-sided) with OPEN-5: the one-sided .95 quantile of t
HALF_WIDTH = 1.0 / 6.0  # OD-4 precision target; applied "at or below" as r11 9.2 and OPEN-9 word it
SD_CEILING = 0.5  # the largest population SD of a rate in [0, 1]
N_MIN = 2
N_LIMIT = 10_000  # a search that reaches this has no answer: refused, never returned
EXISTENCE_BLOCK = 17  # copied from r11 8.4 (ceil of 1.609 / 0.1), only summed here; the freeze
# compares this literal with the frozen 8.4 text (enforcer condition 13b)
REGISTERED_CAP = 28  # HYPOTHESIS until printed (r11 9.2a OPEN-9)


class CapSearchError(RuntimeError):
    """Raised when no sample size satisfies the half-width."""


def default_t_quantile():
    from snn_data_lake.instruments.pool_selection import t_quantile

    return t_quantile


def sample_sd_ceiling(n):
    """A bound on the SAMPLE SD of n rates in [0, 1]: SD_CEILING * sqrt(n / (n - 1)).

    The bound is attained only for even n (half the rates at 0, half at 1). For odd n the largest
    sample SD is 0.5 * sqrt((n + 1) / n), slightly smaller, so this is a conservative bound there.
    The cap is unchanged: at n = 27 the exact odd ceiling still gives a half-width above 1/6
    (about 0.16713, hand-computed), so 27 fails under either form and 28 (even) stands.
    """
    return SD_CEILING * math.sqrt(n / (n - 1))


def half_width_ceiling(n, t_quantile):
    """The largest half-width a t interval on n per-seed rates can have."""
    return t_quantile(LEVEL, n - 1) * sample_sd_ceiling(n) / math.sqrt(n)


def search(t_quantile):
    """Step n upward from N_MIN; return {'cap': n, 'rows': [(n, t, lhs, rhs, ok), ...]}."""
    rows = []
    for n in range(N_MIN, N_LIMIT + 1):
        t = t_quantile(LEVEL, n - 1)
        ok = half_width_ceiling(n, t_quantile) <= HALF_WIDTH
        rows.append((n, t, t * SD_CEILING / HALF_WIDTH, math.sqrt(n - 1), ok))
        if ok:
            return {"cap": n, "rows": rows}
    raise CapSearchError(f"no n up to {N_LIMIT} meets the half-width {HALF_WIDTH}")


def _constant(value):
    return lambda p, df: value


def _df_shaped(p, df):
    """1 + 10 / df at the registered level; anything else is absurd, so a wrong level is red."""
    return 1.0 + 10.0 / df if p == 0.95 else 99.0


# (name, planted quantile table, the cap by hand). Hand: with t constant the condition is
# 0.5 * t / sqrt(n - 1) <= 1/6, i.e. n - 1 >= (3t)^2: t = 1.1 gives 10.89, so n - 1 = 11, n = 12;
# t = 2.5 gives 56.25, so n - 1 = 57, n = 58. For t = 1 + 10 / (n - 1) the condition is
# 3 + 30 / m <= sqrt(m) with m = n - 1: m = 20 fails (4.5 > 4.472), m = 21 passes (4.429 <= 4.583),
# and the left side falls while the right rises, so n = 22. (hand-computed)
PLANTS = (
    ("constant t = 1.1", _constant(1.1), 12),
    ("constant t = 2.5", _constant(2.5), 58),
    ("t = 1 + 10 / df at .95", _df_shaped, 22),
)


def planted_check():
    """Run the search on each plant; return a list of failure strings (empty means green)."""
    failures = []
    for name, table, expected in PLANTS:
        try:
            got = search(table)["cap"]
        except CapSearchError as exc:
            failures.append(f"{name}: search failed ({exc}); expected {expected}")
            continue
        if got != expected:
            failures.append(f"{name}: printed {got}, known by hand {expected}")
    return failures


def main():
    print("GAP4 step 7 cap printer (r11 9.2a OPEN-9): no data read, no seed run")
    failures = planted_check()
    if failures:
        for line in failures:
            print(f"planted check RED: {line}")
        print("cap NOT printed: the instrument is red")
        return 1
    print(f"planted check GREEN: {len(PLANTS)} plants, each equal to its hand value")
    result = search(default_t_quantile())
    for n, t, lhs, rhs, ok in result["rows"][-3:]:
        verdict = "PASS" if ok else "fail"
        print(f"n={n} t={t:.4f} 3t={lhs:.4f} sqrt(n-1)={rhs:.4f} {verdict}")
    cap = result["cap"]
    print(f"CAP per condition (main = contingency): {cap}")
    total = EXISTENCE_BLOCK + 2 * cap
    parts = f"existence {EXISTENCE_BLOCK} + main {cap} + contingency {cap}"
    print(f"seeds per condition: {parts} = {total}")
    note = "MATCHES" if cap == REGISTERED_CAP else "DIFFERS, the printed value stands"
    print(f"registered value {REGISTERED_CAP} (HYPOTHESIS): {note}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
