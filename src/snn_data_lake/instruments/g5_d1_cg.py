"""G5 D1 follow-up row A (D1-CG): a sign reading that can score a constant paired gap.

Design: specs/022-unified-brain-arc/evidence/g5-d1-followups-DESIGN-1215.md (r1, section 5.2). DORMANT: no row may
read with it until the board's prospective ruling 9b is recorded ("a row may pre-register `reading_sign` in place of
t for a superiority contrast; no past row is re-read"). Ruling 9 and `g5_readout_cells.reading` are untouched; that
file is a D1 bound source and is not edited (design 5.5).

reading_sign(diffs): MET iff exactly N_SEEDS paired differences, no negative non-tied difference, at least
MIN_POSITIVE non-tied differences, and mean >= DELTA_CG. Ties are |d| <= TIE_TOL (g5_readout_cells). Under
sign-symmetric differences the null rate is 2^-n' for n' non-tied seeds (1/128 at 7, 1/256 at 8).

  PYTHONPATH=src python -m snn_data_lake.instruments.g5_d1_cg
"""

from snn_data_lake.instruments.g5_readout_cells import TIE_TOL

N_SEEDS = 8
MIN_POSITIVE = 7
DELTA_CG = 0.25
RULING_9B = "evidence/g3-growth-loop.md, ruling 9b (2026-12-15)"
READINGS = ("reading_sign", "t")


def decided_reading(freeze_map, contrast):
    """Ruling 9b: a contrast's reading comes only from the row's frozen contrast -> reading map; a contrast not
    registered there, or registered with an unknown reading, refuses."""
    reading = (freeze_map or {}).get(contrast)
    if reading not in READINGS:
        raise ValueError(
            f"REFUSED: contrast {contrast!r} has no registered reading in the freeze record"
        )
    return reading


def reading_sign(diffs):
    """(met, extras). Fewer or more than N_SEEDS differences read NOT MET (a halted cell is never skipped)."""
    d = [float(x) for x in diffs]
    pos = sum(1 for x in d if x > TIE_TOL)
    neg = sum(1 for x in d if x < -TIE_TOL)
    mean = sum(d) / len(d) if d else 0.0
    met = len(d) == N_SEEDS and neg == 0 and pos >= MIN_POSITIVE and mean >= DELTA_CG
    return met, {
        "positive": pos,
        "negative": neg,
        "nontied": pos + neg,
        "mean": mean,
        "null_rate": 2.0 ** -(pos + neg),
    }


def self_check():
    """The constructed cases of design 5.2 (synthetic vectors only; no seed record is loaded)."""
    assert reading_sign([0.5] * 8)[0], "a constant +0.5 on 8 of 8 reads MET"
    assert not reading_sign([0.0] * 8)[0], "a constant 0 reads NOT MET"
    assert not reading_sign([0.5] * 6 + [0.0] * 2)[0], "6 positive, 2 tied: NOT MET"
    assert reading_sign([0.5] * 7 + [0.0])[0], "7 positive, 1 tied: MET"
    assert not reading_sign([0.5] * 7 + [-0.25])[0], "any negative: NOT MET"
    assert not reading_sign([0.05] * 8)[0], "below DELTA_CG: NOT MET"
    assert not reading_sign([0.5] * 7)[0], "seven seeds: NOT MET"
    assert reading_sign([0.5] * 8)[1]["null_rate"] == 1 / 256
    assert decided_reading({"S1C0": "reading_sign"}, "S1C0") == "reading_sign"
    for bad in ({}, {"S1C0": "majority"}):
        try:
            decided_reading(bad, "S1C0")
        except ValueError:
            continue
        raise AssertionError("an unregistered contrast reading was not refused")
    print(
        "g5_d1_cg self-check OK: constant +0.5 MET; constant 0, 6+2 tied, any negative, below the 0.25 floor and "
        "seven seeds each NOT MET; DORMANT until ruling 9b"
    )
    return True


if __name__ == "__main__":
    self_check()
