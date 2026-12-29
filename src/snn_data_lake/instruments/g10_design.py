r"""G10 pre-registration (DRAFT r5), section 6: the DESIGN instrument -- how many seeds a rung needs.

A rung is MET only if EVERY contrast is better on presentations AND no worse on solved rate by the margin d, all at
the SAME look (intersection-union; three looks, Lan-DeMets O'Brien-Fleming, the tree's own
`rpe_charge.seq_boundaries`). Sizing one contrast for power .8 therefore under-powers the rung. This instrument
simulates whole campaigns on the standardized scale and returns the smallest cap whose JOINT power reaches the
target.

Inputs are standardized and are NOT measured here: `effect` (the claimed paired difference on presentations, in
SDs), `slack` (the non-inferiority margin d minus the true solved-rate loss, in SDs), `rho` (correlation between
contrasts, which share the RSI arm) and `r12` (correlation between the two endpoints). The pilot supplies the SDs
and correlations; until then every number this prints is arithmetic about a design, never a result.

  joint_power(cap, k, effect, slack, rho, r12)   P(rung MET) at that cap
  size_joint(k, effect, slack, rho, r12)         the smallest cap (a multiple of 3) with joint power >= target
  single_cap(effect)                             the cap a ONE-contrast, one-endpoint design would get

Bare invocation (run_selfchecks). Control: a planted null (no effect, the loss exactly at the margin) is MET at
most at alpha, and so is one null contrast among true ones. Reachable red: the single-contrast cap gives joint
power under the target for a four-contrast rung. Then the joint cap is shown to reach the target. Deterministic;
ASCII-only prints; builds no Brain, touches no lake.
"""

import math
import statistics
import sys

import numpy as np

from snn_data_lake.instruments.rpe_charge import seq_boundaries

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "joint_power": ("NOT_A_RULE", "simulates campaign statistics; no weight moves"),
    "size_joint": ("NOT_A_RULE", "searches a seed count by simulation; no weight moves"),
}

ALPHA, TARGET, SIMS, SEED = 0.05, 0.8, 8000, 20261205
#: (k, effect, slack, rho, r12) of the worked example below: rung 2's four required contrasts, arithmetic only
WORKED = (4, 0.5, 0.5, 0.5, 0.3)


def _looks(cap):
    return (cap // 3, 2 * cap // 3, cap)


def single_cap(effect, alpha=ALPHA, target=TARGET):
    """The fixed-sample count for ONE one-sided contrast (normal approximation), rounded up to three looks."""
    nd = statistics.NormalDist()
    n = math.ceil(((nd.inv_cdf(1 - alpha) + nd.inv_cdf(target)) / effect) ** 2)
    return max(6, 3 * math.ceil(n / 3))


def joint_power(cap, k, effect, slack, rho, r12, *, null_contrasts=0, sims=SIMS, seed=SEED):
    """P(MET): all `k` contrasts cross on both endpoints at one look. `null_contrasts` of them carry no
    effect and no slack (the planted null)."""
    looks = _looks(cap)
    bounds = [b["t"] for b in seq_boundaries(looks, ALPHA)]
    between = (1 - rho) * np.eye(k) + rho * np.ones((k, k))
    cov = np.kron(np.array([[1.0, r12], [r12, 1.0]]), between)
    mean = np.concatenate([np.full(k, float(effect)), np.full(k, float(slack))])
    for c in range(null_contrasts):
        mean[c] = mean[k + c] = 0.0
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((sims, cap, 2 * k)) @ np.linalg.cholesky(cov).T + mean
    met = np.zeros(sims, dtype=bool)
    for n, bound in zip(looks, bounds, strict=True):
        part = x[:, :n, :]
        t = part.mean(axis=1) / (part.std(axis=1, ddof=1) / math.sqrt(n))
        met |= (t > bound).all(axis=1)
    return float(met.mean())


def size_joint(k, effect, slack, rho, r12, *, target=TARGET, limit=600, sims=SIMS, seed=SEED):
    """The smallest cap (multiple of 3) whose joint power reaches `target`; raises past `limit` (the design
    is not affordable at that effect: the plan says wait or cut scope, never run smaller and call it a test)."""
    cap = single_cap(effect)
    while cap <= limit:
        power = joint_power(cap, k, effect, slack, rho, r12, sims=sims, seed=seed)
        if power >= target:
            return cap, power
        cap += 3
    raise ValueError(f"no cap up to {limit} reaches joint power {target}")


def main():
    k, effect, slack, rho, r12 = WORKED
    one = single_cap(effect)
    null = joint_power(one, k, 0.0, 0.0, rho, r12)
    one_null = joint_power(one, k, effect, slack, rho, r12, null_contrasts=1)
    slack_mc = 3 * math.sqrt(ALPHA * (1 - ALPHA) / SIMS)
    assert null <= ALPHA + slack_mc and one_null <= ALPHA + slack_mc, (null, one_null)
    under = joint_power(one, k, effect, slack, rho, r12)
    assert under < TARGET, (
        f"red did not fire: the single-contrast cap {one} gave joint power {under}"
    )
    cap, power = size_joint(k, effect, slack, rho, r12)
    assert power >= TARGET and cap > one
    print(
        f"g10_design OK (arithmetic, no data): planted null MET {null:.3f}, one null contrast {one_null:.3f} "
        f"(alpha {ALPHA}); single-contrast cap {one} gives joint power {under:.3f} (red fired); "
        f"joint cap {cap} gives {power:.3f}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
