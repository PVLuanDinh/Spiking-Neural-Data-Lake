"""POSED-READER BAND stage A reading (design sec 8 Q3 + sec 11). Dev, spent seeds, not a reading.

Order (sec 11 line 3): the instrument check first (clipped > 0 on every L2 job and on L1 for seeds
50182, 50183, 50184, 50186; zero on any = INSTRUMENT FAULT, nothing else is read), then the stop
rule (L1 RSTDP_D at the D1 floor by 400 on fewer than 6 of 8 seeds = stage B not run), then the
per-job table beside PR 57's spent rows (jobs.tar.gz, same seeds, no band).

Usage: python tests/posed_reader_band_stageA_read.py OUT_DIR PR57_JOBS_TAR > summary.json
"""

import json
import pathlib
import sys
import tarfile

SEEDS = tuple(range(50182, 50190))
L1_FLOORED_OVER_4 = (50182, 50183, 50184, 50186)  # PR 57 spent rows (sec 8 / sec 11)


def _rows_end(r):
    """(max |w| at the last epoch row, clipped at the last row, max |w| over all rows)."""
    if r["kind"] == "L3":
        rows = r["band_rows"]
        return rows[-1]["max_abs"], rows[-1]["clipped"], max(x["max_abs"] for x in rows)
    rows = r.get("rows") or []
    if not rows:
        return None, None, None
    peak = max(max(x["max_abs"]) for x in rows)
    return max(rows[-1]["max_abs"]), rows[-1].get("clipped"), peak


def main(out, tar):
    out = pathlib.Path(out)
    jobs = {p.stem: json.loads(p.read_text()) for p in sorted(out.glob("*.json"))}
    old = {}
    with tarfile.open(tar) as t:
        for m in t.getmembers():
            if m.isfile() and m.name.endswith(".json"):
                old[pathlib.Path(m.name).stem] = json.load(t.extractfile(m))
    must = [f"L2-{s}-{a}" for s in SEEDS for a in ("RSTDP_BRAIN", "RSTDP_D")]
    must += [f"L1-{s}-RSTDP_D" for s in L1_FLOORED_OVER_4]
    must += [f"L1-{s}-RSTDP_BRAIN" for s in L1_FLOORED_OVER_4]
    missing = [k for k in must if k not in jobs]
    zero = [k for k in must if k in jobs and not (_rows_end(jobs[k])[1] or 0) > 0]
    res = {"jobs": len(jobs), "missing_for_check": missing, "zero_clipped": zero}
    if missing or zero:
        res["verdict"] = "INSTRUMENT FAULT" if zero else "INCOMPLETE"
        return res
    floored = [s for s in SEEDS if (jobs[f"L1-{s}-RSTDP_D"].get("first_floors") or 10**9) <= 400]
    res["l1_rstdp_d_floored_by_400"] = floored
    res["stop_rule"] = "STAGE B NOT RUN" if len(floored) < 6 else "stage B may be asked"
    table = []
    for k, r in sorted(jobs.items()):
        end, clipped, peak = _rows_end(r)
        o = old.get(k, {})
        oend = _rows_end(o)[2] if o.get("rows") else None
        table.append(
            {
                "job": k,
                "verdict": r.get("verdict"),
                "first_floors": r.get("first_floors"),
                "max_abs_end": end,
                "max_abs_peak": peak,
                "clipped_end": clipped,
                "pr57_verdict": o.get("verdict"),
                "pr57_first_floors": o.get("first_floors"),
                "pr57_max_abs_peak": oend,
            }
        )
    res["table"] = table
    return res


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1], sys.argv[2]), indent=1, default=str))
