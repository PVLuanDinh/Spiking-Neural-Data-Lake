"""Crash-safe driver for the R2 dev campaign (A+B conditions, 2026-12-07; platform stamp per A12.3).

Orchestration only: each job is the instrument's own run_seed (all of one seed's processes for one
head, its exact arguments, environment and timeout), and the scoring is the instrument's
seed_comparisons + verdict, read only when every job of every seed has a row. One jsonl row per
(seed, head) job, appended and fsynced only when the job completes, so a job killed mid-run writes
nothing and is rerun whole; a job with a row is never rerun. On a resumed start, before any new
job, ONE completed job is re-run and its row (minus the run stamp) must be byte-identical, else
the campaign stops. A container kill is a driver restart, never an R2 restart event (R2's restarts
are the instrument's own os._exit kills).

  PYTHONPATH=src python r2_resumable_campaign.py OUT --seeds S,... [--base-src B] [--job r2|base]
  PYTHONPATH=src python r2_resumable_campaign.py OUT --read --seeds ... --label L [--base-src B]
  (L names the reading and platform, e.g. 'counted P1, win32'; --read refuses without it)
"""

import json
import os
import platform
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import snn_data_lake.instruments.replay_hydration as rh

INSTR = Path(rh.__file__).resolve()
SRC = INSTR.parents[2]


#: the pin rule's platform keys (A12.3); sys.platform is stamped verbatim and any other value fails
PLATFORMS = ("win32", "linux")


def platform_name():
    if sys.platform not in PLATFORMS:
        raise ValueError(f"unknown platform {sys.platform!r}: the pin rule names {PLATFORMS}")
    return sys.platform


def platform_key():
    import numpy

    try:
        from threadpoolctl import threadpool_info

        blas = [
            (i.get("internal_api"), i.get("version"), i.get("num_threads"))
            for i in threadpool_info()
        ]
    except Exception as exc:  # report, never guess
        blas = f"unavailable: {exc!r}"
    return {
        "platform": platform_name(),
        "machine": platform.machine(),
        "system": platform.platform(),
        "python": sys.version.split()[0],
        "numpy": numpy.__version__,
        "blas": blas,
        "cpu_count": os.cpu_count(),
    }


def stamp():
    tree = subprocess.run(
        ["git", "-C", str(SRC), "rev-parse", "HEAD"], capture_output=True, text=True
    )
    blob = subprocess.run(
        ["git", "-C", str(SRC), "hash-object", str(INSTR)], capture_output=True, text=True
    )
    return {"tree": tree.stdout.strip(), "instrument_blob": blob.stdout.strip(), **platform_key()}


def run_job(seed, head, base_src, scratch_root):
    with tempfile.TemporaryDirectory(prefix=f"job-{head}-{seed}-", dir=scratch_root) as tmp:
        arms = rh.run_seed(seed, Path(tmp), head=head, src=base_src if head == "base" else None)
    return {"seed": seed, "head": head, "arms": arms}


def row_bytes(row):
    return json.dumps({k: row[k] for k in ("seed", "head", "arms")}, sort_keys=True).encode()


def load(rows_path):
    rows = {}
    if rows_path.exists():
        for line in rows_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                rows[(r["seed"], r["head"])] = r
    return rows


def append(path, obj):
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(obj, sort_keys=True) + "\n")
        fh.flush()
        os.fsync(fh.fileno())


def main(argv):
    out = Path(argv[0]).resolve()
    opt = lambda n: argv[argv.index(n) + 1] if n in argv else None  # noqa: E731
    seeds = [int(s) for s in opt("--seeds").split(",")] if opt("--seeds") else list(rh.DEV_SEEDS)
    base_src = opt("--base-src")
    rh.check_seeds(seeds)
    out.mkdir(parents=True, exist_ok=True)
    rows_path, log = out / "rows.jsonl", out / "driver-log.jsonl"
    heads = ["r2", "base"] if base_src else ["r2"]
    if opt("--job"):
        heads = [opt("--job")]
    if base_src:
        rh._check_base(base_src)
    rows = load(rows_path)
    if "--read" in argv:  # only when every job of every seed has a row (condition 5)
        label = opt("--label")  # which reading and which platform; never a hard-coded default
        if not label:
            raise SystemExit("not read: --label is required (e.g. 'counted P1, win32')")
        need = [(s, h) for s in seeds for h in (["r2", "base"] if base_src else ["r2"])]
        missing = [k for k in need if k not in rows]
        if missing:
            raise SystemExit(f"not read: jobs without a row {missing}")
        per = {
            s: rh.seed_comparisons(rows[(s, "r2")]["arms"], rows.get((s, "base"), {}).get("arms"))
            for s in seeds
        }
        (out / "per_seed.json").write_text(
            json.dumps(per, indent=1, sort_keys=True), encoding="utf-8"
        )
        v = dict(rh.verdict(per, seeds), reading=label, stamp=stamp())
        (out / "verdict.json").write_text(json.dumps(v, indent=2), encoding="utf-8")
        print(f"R2 campaign ({label}): {v['verdict']}")
        return
    scratch = out / "scratch"
    scratch.mkdir(exist_ok=True)
    st = stamp()
    append(
        log,
        {
            "event": "driver_start",
            "pid": os.getpid(),
            "t": time.time(),
            "rows_at_start": len(rows),
            **st,
        },
    )
    mine = [(s, h) for s in seeds for h in heads]
    done = [k for k in mine if k in rows]
    if done:  # resume byte check (condition 2): the cheapest completed job of this driver's set
        s, h = sorted(done, key=lambda k: (k[1] != "base", k[0]))[0]
        again = run_job(s, h, base_src, scratch)
        same = row_bytes(again) == row_bytes(rows[(s, h)])
        append(
            log,
            {
                "event": "resume_check",
                "seed": s,
                "head": h,
                "byte_identical": same,
                "t": time.time(),
            },
        )
        if not same:
            raise SystemExit(f"resume check FAILED on ({s}, {h}): stopping for the reviewers")
    for s, h in mine:
        if (s, h) in rows:
            continue
        t0 = time.time()
        row = dict(run_job(s, h, base_src, scratch), seconds=round(time.time() - t0, 1), **st)
        append(rows_path, row)
        append(
            log,
            {
                "event": "job_done",
                "seed": s,
                "head": h,
                "seconds": row["seconds"],
                "t": time.time(),
            },
        )
        print(f"job ({s}, {h}) done in {row['seconds']} s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
