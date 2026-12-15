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


# --------------------------------------------------------------------------------------------------
# row A (design 5.2): S1C0/S1C1, carry against reset, through D1's own cell runner (bound files untouched)
# --------------------------------------------------------------------------------------------------
CELLS_A = ("S1C0", "S1C1")
ARMS_A = ("RSTDP_D", "RSTDP_D@reset", "RSTDP_D@neuter_carry", "RSTDP_D@neuter_reset")
#: the row's frozen contrast -> reading map (ruling 9b): the two bars, then the reported contrasts
BARS_A = tuple(f"{c}: RSTDP_D - RSTDP_D@reset" for c in CELLS_A)
REPORTED_A = tuple(f"{c}: RSTDP_D - {b}" for c in CELLS_A for b in ARMS_A[2:])
FREEZE_MAP_A = {k: "reading_sign" for k in (*BARS_A, *REPORTED_A)}
FIXTURE_SEEDS_A = tuple(range(261003, 261011))  # D1's fixture cohort; the P8 red runs here only


class _CueBlind:
    """The P8 red's problem (design 5.2): every episode's cue turn is replaced by a cue drawn independently of the
    label (per seed, split and position), so the cue carries no label information. Labels are unchanged."""

    def __init__(self, problem):
        self._p = problem

    def __getattr__(self, name):
        return getattr(self._p, name)

    def _blind(self, eps, key):
        import random

        from snn_data_lake.instruments import delayed_cue as dc

        rng = random.Random(f"cue-blind|{key}")
        return [(ep[0]._replace(text=dc.CUE[rng.randrange(2)]), *ep[1:]) for ep in eps]

    def episodes(self, seed, split, **kw):
        return self._blind(self._p.episodes(seed, split, **kw), f"{seed}|{split}")

    def teach_epochs(self, seed, epochs):
        return [
            self._blind(e, f"{seed}|teach|{k}")
            for k, e in enumerate(self._p.teach_epochs(seed, epochs))
        ]


def row_a_seed(seed, epochs=None, cue_blind=False, log=print):
    """{cell: {arm: held-out accuracy}} for one seed through g5_part_d_cells.pd_cell."""
    from snn_data_lake.instruments import g5_part_d_cells as pc
    from snn_data_lake.instruments import taught_problems as tp

    saved = {pc.PD_CELLS[c]: tp.PROBLEMS[pc.PD_CELLS[c]] for c in CELLS_A}
    try:
        if cue_blind:
            for pid, prob in saved.items():
                tp.PROBLEMS[pid] = _CueBlind(prob)
        kw = {} if epochs is None else {"epochs": epochs}
        out = {}
        for c in CELLS_A:
            rec = pc.pd_cell(seed, c, log=log, **kw)
            out[c] = {a: float(rec[a]) for a in ARMS_A}
        return out
    finally:
        tp.PROBLEMS.update(saved)


def read_row_a(records, freeze_map=FREEZE_MAP_A, log=print):
    """Row A's read over {seed: row_a_seed(...)}: MET iff both bars are MET by their registered reading; the paired
    t is printed beside as report-only (ruling 9b)."""
    from snn_data_lake.instruments.g5_readout_cells import reading

    out = {"bars": {}, "reported": {}}
    for key in (*BARS_A, *REPORTED_A):
        cell, rest = key.split(": ")
        a, b = rest.split(" - ")
        diffs = [records[s][cell][a] - records[s][cell][b] for s in sorted(records)]
        if decided_reading(freeze_map, key) != "reading_sign":
            raise ValueError(f"REFUSED: row A registers reading_sign for {key!r}")
        met, x = reading_sign(diffs)
        t_met = reading(key, diffs)[0] if len(diffs) > 1 else False
        log(
            f"  {key:<40} mean {x['mean']:+.4f} +{x['positive']}/-{x['negative']} of {len(diffs)} "
            f"{'MET' if met else 'NOT MET'}  (paired t: {'MET' if t_met else 'NOT MET'}, report-only, "
            "not the decided reading)"
        )
        (out["bars"] if key in BARS_A else out["reported"])[key] = met
    out["MET"] = all(out["bars"].values())
    return out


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


# --------------------------------------------------------------------------------------------------
# the runner: seeds from board line 173; one environment per campaign (the cloud, linux)
# --------------------------------------------------------------------------------------------------
DEV_A = tuple(range(11560, 11568))
CONF_A = tuple(range(11568, 11576))
RESERVE_A = tuple(range(11576, 11584))
BOARD_A = "SEEDS.md line 173 (2026-12-15T20:16:14Z, file sha256 6063d8b9...)"
SPENT_A = ()  # entered by a dated commit after each block


def _file_sha():
    import hashlib

    with open(__file__, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def run_block(kind, out, expect_sha, log=print):
    """kind 'red' (fixtures, cue-blind: must read NOT MET, else HALT), 'dev' (diagnostic) or 'conf' (read once).
    A seed whose cell halts is replaced from the reserve in order; each seed's record is written as it lands."""
    import json
    import os

    from snn_data_lake.instruments.g5_part_d_cells import CellHalt
    from snn_data_lake.substrate import home

    if expect_sha != _file_sha():
        raise ValueError("REFUSED: --expect-sha is not this file's LF sha256")
    cohort = {"red": FIXTURE_SEEDS_A, "dev": DEV_A, "conf": CONF_A}[kind]
    if set(cohort) & set(SPENT_A):
        raise ValueError(f"REFUSED: spent seeds {sorted(set(cohort) & set(SPENT_A))}")
    reserve = list(RESERVE_A) if kind != "red" else []
    records, replaced = {}, []
    with home.throwaway_home(), open(out + ".seeds.jsonl", "w") as f:
        for seed in cohort:
            while True:
                try:
                    records[seed] = row_a_seed(seed, cue_blind=kind == "red", log=lambda *_: None)
                    break
                except CellHalt as e:
                    if not reserve:
                        raise
                    replaced.append((seed, str(e)))
                    seed = reserve.pop(0)
            f.write(json.dumps({"seed": seed, "record": records[seed]}) + "\n")
            f.flush()
            os.fsync(f.fileno())
    v = read_row_a(records, log=log)
    if kind == "red" and v["MET"]:
        raise RuntimeError(
            "HALT: the cue-blind red read MET (P8): row A's bar has no reachable red"
        )
    payload = {
        "kind": kind,
        "code_sha256": _file_sha(),
        "board": BOARD_A,
        "ruling": RULING_9B,
        "freeze_map": FREEZE_MAP_A,
        "seeds": sorted(records),
        "replaced": replaced,
        "records": {str(k): r for k, r in records.items()},
        "read": v,
        "diagnostic_only": kind == "dev",
    }
    with open(out, "w") as f:
        json.dump(payload, f, indent=1, sort_keys=True)
    return payload


def main(argv=None):
    import sys

    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        self_check()
        return 0
    kind, out = argv[0], argv[argv.index("--out") + 1]
    sha = argv[argv.index("--expect-sha") + 1] if "--expect-sha" in argv else ""
    v = run_block(kind, out, sha)
    print(f"row A {kind}: MET={v['read']['MET']}  (records {out})")
    return 0


if __name__ == "__main__":
    import sys

    sys.exit(main())
