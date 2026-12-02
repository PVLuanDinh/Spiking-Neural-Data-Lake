# distinct-from: instruments/pool_selection.py -- G1(b)'s power rule over its own seed table; this is G1C-NEW's registered four-look Lan-DeMets O'Brien-Fleming design with its pilot and cap rule
# distinct-from: instruments/rpe_charge.py::seq_boundaries / seq_decision, instruments/aii_o6_design.py::cum_alpha, instruments/readout_staleness.py::look_reading -- those compute analytic z boundaries or other rows' looks; these are the REGISTERED Monte Carlo t boundaries of G1C-NEW (never recomputed here)
# distinct-from: instruments/ci_in_readout.py -- the readout and the pool-free known answers; this holds only the sequential decision, the SD pilot and the mde_cap null rule
"""G1C-NEW sequential design, SD pilot and null rule (PREREG-NEW.md section 8, frozen sha256 555fe10d...20e8 (v26)).

Looks at n = 6, 13, 19, 26 recordings (the cap is 26); the boundaries on the t statistic are REGISTERED AS FINAL
(9.12, 3.00, 2.18, 1.82) and never recomputed here. Benefit-only stops; the futility bound is empty. At the cap
without a crossing, the OBSERVED SD decides: a null only if SD_obs <= 0.019052 (mde_cap <= Delta with the cut
rounded down), else INCONCLUSIVE. The SD pilot (Carried and Settled on the 20 POOL-IR recordings) outputs ONLY
SD_pilot, and the run STOPS if SD_pilot > 0.019052.
"""

import math

import numpy as np

LOOKS = (6, 13, 19, 26)
BOUNDARIES = (9.12, 3.00, 2.18, 1.82)
HARD_CAP = 26
DELTA = 0.0100
PLANNING_SD = 0.0191
N_TARGET = 24
SD_CUT = 0.019052
T80_25 = 0.8562  # t_.80(25)
T_CRIT_25 = 1.7081  # one-sided .05, n = 26
FUTILITY_Z = 2.487  # the fixed-sample z approximation, used only for futility eligibility
PILOT_RECORDINGS = 20


def look_decision(n: int, t: float) -> str:
    """PASS on a strictly crossed boundary; at an uncrossed cap CAP; else CONTINUE."""
    if n not in LOOKS:
        raise ValueError(f"n = {n} is not a registered look {LOOKS}")
    if t > BOUNDARIES[LOOKS.index(n)]:
        return "PASS"
    return "CAP" if n == HARD_CAP else "CONTINUE"


def sd_pilot(d) -> dict[str, float]:
    """The paired SD of D over the 20 POOL-IR recordings; the ONLY output (the pilot's mean D is never read)."""
    d = np.asarray(d, dtype=np.float64)
    if d.shape != (PILOT_RECORDINGS,):
        raise ValueError(
            f"the pilot reads exactly the {PILOT_RECORDINGS} POOL-IR recordings, got {d.shape}"
        )
    return {"SD_pilot": float(np.std(d, ddof=1))}


def pilot_stops(sd: float) -> bool:
    """STOP iff SD_pilot > 0.019052; a value exactly at the cut runs; a non-finite or negative SD is refused."""
    if not math.isfinite(sd) or sd < 0:
        raise ValueError(f"SD_pilot must be a finite non-negative number, got {sd!r}")
    return sd > SD_CUT


def mde_cap(sd_obs: float) -> float:
    return (BOUNDARIES[-1] + T80_25) * sd_obs / math.sqrt(HARD_CAP)


def cap_disposition(sd_obs: float) -> str:
    """At an uncrossed cap: NULL iff SD_obs <= 0.019052, else INCONCLUSIVE (never a null on a borderline SD)."""
    return "NULL" if sd_obs <= SD_CUT else "INCONCLUSIVE"


def futility_mde(n: int) -> float:
    return FUTILITY_Z * PLANNING_SD / math.sqrt(n)


def harm_reading(n: int, t: float) -> bool:
    """Descriptive harm-direction reading at the stopping look: t < -t_crit(n - 1); registered for the cap only."""
    if n != HARD_CAP:
        raise ValueError("the harm reading is registered at the cap (t_crit(25) = 1.7081) only")
    return t < -T_CRIT_25


def sample_size_fields() -> dict:
    """The registered numbers of section 8 by field (keys are Python names, NOT the gate's field words)."""
    return {
        "planning_sd": PLANNING_SD,
        "effect": DELTA,
        "n_target": N_TARGET,
        "looks": LOOKS,
        "alpha_spending": "Lan-DeMets O'Brien-Fleming, one-sided total .05, z 1.96",
        "futility_bound": "EMPTY",
        "hard_cap": HARD_CAP,
    }


def sample_size_section() -> str:
    """The 'Sample size (P1)' section of the evidence file, rendered with the seven field words the real
    sample_size_gate reads (SD, effect or mde, target, look(s), spending, futility, cap); the tests run it
    through that gate."""
    f = sample_size_fields()
    return (
        "## Sample size (P1)\n\n"
        f"- Planning SD of D: {f['planning_sd']} accuracy units (the g1c SD; one pre-registered re-check at look 1).\n"
        f"- Effect of interest: Delta = {f['effect']:.4f}; mde at the cap from the observed SD (section 8).\n"
        f"- Fixed-sample target: n = {f['n_target']} at one-sided .05 and power .8.\n"
        f"- Looks at n = {', '.join(map(str, f['looks']))}; alpha spending: {f['alpha_spending']}; "
        f"boundaries {', '.join(map(str, BOUNDARIES))} registered final.\n"
        f"- Futility bound: {f['futility_bound']} (only the cap qualifies).\n"
        f"- Hard cap: n = {f['hard_cap']}.\n"
    )


def main() -> int:
    """Brain-free self-check of the registered rule."""
    assert (
        look_decision(26, 1.83) == "PASS"
        and look_decision(26, 1.82) == "CAP"
        and look_decision(6, 9.12) == "CONTINUE"
    )
    assert cap_disposition(0.019052) == "NULL" and cap_disposition(0.019053) == "INCONCLUSIVE"
    assert pilot_stops(0.019053) and not pilot_stops(0.019052)
    assert [round(futility_mde(n), 4) for n in LOOKS] == [0.0194, 0.0132, 0.0109, 0.0093]
    assert list(sd_pilot(np.arange(PILOT_RECORDINGS) / 1000.0)) == ["SD_pilot"]
    print(
        "g1c_sequential: boundaries, the cap null rule, the pilot cut, futility mdes and the one-field pilot OK"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
