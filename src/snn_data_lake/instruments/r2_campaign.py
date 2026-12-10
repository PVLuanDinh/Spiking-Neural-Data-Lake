"""Crash-safe driver for the R2 campaigns (A+B conditions, 2026-12-07; platform stamp per A12.3).
Promoted 2026-12-10 under P4c from specs/022 evidence r2-counted-1208/r2_resumable_campaign.py.

Orchestration only: each job is the instrument's own run_seed (all of one seed's processes for one
head, its exact arguments, environment and timeout), and the scoring is the instrument's
seed_comparisons + verdict, read only when every job of every seed has a row. One jsonl row per
(seed, head) job, appended and fsynced only when the job completes, so a job killed mid-run writes
nothing and is rerun whole; a job with a row is never rerun. On a resumed start, before any new
job, ONE completed job is re-run and its row (minus the run stamp) must be byte-identical, else
the campaign stops. A container kill is a driver restart, never an R2 restart event (R2's restarts
are the instrument's own os._exit kills).

  python -m snn_data_lake.instruments.r2_campaign OUT --seeds S,... [--base-src B] [--job r2|base]
  python -m snn_data_lake.instruments.r2_campaign OUT --read --seeds ... --label L [--base-src B]
  (L names the reading and platform, e.g. 'counted P1, win32'; --read refuses without it)
  python -m snn_data_lake.instruments.r2_campaign OUT --campaign --seeds <block+reserves> --label L
  (A12.5: runs the 8 block seeds, then only the reserves reserves_needed() asks for; reads once.
   A12.7: an "A12.7" block runs one seed at a time and stops at the 8th non-degenerate seed)
  python -m snn_data_lake.instruments.r2_campaign   (bare: the brain-free self-check)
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


def run_jobs(out, seeds, heads, base_src, resume_check=True):
    """Every (seed, head) job of `seeds` that has no row yet, each appended when it completes."""
    rows_path, log = out / "rows.jsonl", out / "driver-log.jsonl"
    rows = load(rows_path)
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
    if done and resume_check:  # resume byte check (condition 2): the cheapest completed job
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


def per_seed_of(out, seeds, base_src):
    """seed_comparisons of every seed, only when every job of every seed has a row (condition 5)."""
    rows = load(out / "rows.jsonl")
    need = [(s, h) for s in seeds for h in (["r2", "base"] if base_src else ["r2"])]
    missing = [k for k in need if k not in rows]
    if missing:
        raise SystemExit(f"not read: jobs without a row {missing}")
    return {
        s: rh.seed_comparisons(rows[(s, "r2")]["arms"], rows.get((s, "base"), {}).get("arms"))
        for s in seeds
    }


def read(out, seeds, base_src, label):
    per = per_seed_of(out, seeds, base_src)
    (out / "per_seed.json").write_text(json.dumps(per, indent=1, sort_keys=True), encoding="utf-8")
    v = dict(rh.verdict(per, seeds), reading=label, stamp=stamp())
    (out / "verdict.json").write_text(json.dumps(v, indent=2), encoding="utf-8")
    print(f"R2 campaign ({label}): {v['verdict']}")


def campaign(out, seeds, heads, base_src, label):
    """A12.5: a P2/P3 rerun block runs its BLOCK_SEEDS seeds first; only then, for k =
    reserves_needed(...), the next k reserves in order -- run for every bar, never for one -- and
    the block is read once. `seeds` is the block plus its reserves; none runs unneeded.
    A12.7: a block registered "A12.7" runs SEQUENTIALLY instead (`sequential`)."""
    part = rh.check_seeds(seeds)  # the licence
    if part == "P3" and rh._p3_semantics(seeds) == "A12.7":
        return sequential(out, seeds, heads, base_src, label)
    if not rh._reserve_block(part, seeds):  # the block in order
        raise SystemExit("--campaign reads a P2 or P3 rerun block with its reserves, in order")
    run_seeds = list(seeds[: rh.BLOCK_SEEDS])
    run_jobs(out, run_seeds, heads, base_src)
    while True:
        k = rh.reserves_needed(per_seed_of(out, run_seeds, base_src), run_seeds)
        if not 0 < k <= rh.MAX_RESERVES:  # 0: read it; MAX_RESERVES + 1: UNREAD, no more to run
            break
        run_seeds = list(seeds[: len(run_seeds) + k])
        run_jobs(out, run_seeds, heads, base_src, resume_check=False)
    read(out, run_seeds, base_src, label)


def sequential(out, seeds, heads, base_src, label):
    """A12.7: one seed at a time, in block order, checking `a127_sequence` after each; it stops at
    the A127_VALID-th non-degenerate seed (or the cap) and reads once. A seed after the stop never
    runs: the verdict lists it UNSPENT. `seeds` is the whole registered block, in order."""
    block = list(rh._block_entry("P3", seeds)[1]["seeds"])
    if list(seeds) != block:
        raise SystemExit(f"--campaign runs an A12.7 block whole and in order: {block}")
    run_seeds = []
    while True:
        seq = rh.a127_sequence(per_seed_of(out, run_seeds, base_src), block, run_seeds)
        if seq["next"] is None:
            break
        run_seeds.append(seq["next"])
        run_jobs(out, run_seeds, heads, base_src, resume_check=len(run_seeds) == 1)
    read(out, run_seeds, base_src, label)


def main(argv):
    out = Path(argv[0]).resolve()
    opt = lambda n: argv[argv.index(n) + 1] if n in argv else None  # noqa: E731
    seeds = [int(s) for s in opt("--seeds").split(",")] if opt("--seeds") else list(rh.DEV_SEEDS)
    base_src = opt("--base-src")
    # reading recorded data may name a spent block (A12.5); only the execution path refuses it
    rh.check_seeds(seeds, reading="--read" in argv)
    out.mkdir(parents=True, exist_ok=True)
    heads = ["r2", "base"] if base_src else ["r2"]
    if opt("--job"):
        heads = [opt("--job")]
    if base_src:
        rh._check_base(base_src)
    if "--read" in argv or "--campaign" in argv:
        label = opt("--label")  # which reading and which platform; never a hard-coded default
        if not label:
            raise SystemExit("not read: --label is required (e.g. 'counted P1, win32')")
        if "--campaign" in argv:
            return campaign(out, seeds, heads, base_src, label)
        return read(out, seeds, base_src, label)  # only when every job has a row (condition 5)
    run_jobs(out, seeds, heads, base_src)


def _selfcheck():
    """Brain-free, no process runs: a row's identity bytes drop its run stamp (the resume check
    compares seed, head and arms only); rows round-trip through append/load keyed (seed, head); a
    read with a missing job row refuses, naming it; the execution licence refuses a spent seed
    before any job runs; the stamped platform is one the pin rule names."""
    assert platform_name() in PLATFORMS
    row = {"seed": 1, "head": "r2", "arms": {"a": [1]}}
    assert row_bytes(row) == row_bytes(dict(row, seconds=9.5, tree="x"))
    assert row_bytes(row) != row_bytes(dict(row, arms={"a": [2]}))
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        append(out / "rows.jsonl", dict(row, seconds=1.0))
        append(out / "rows.jsonl", dict(row, head="base"))
        assert set(load(out / "rows.jsonl")) == {(1, "r2"), (1, "base")}
        try:
            per_seed_of(out, [1, 2], None)
        except SystemExit as exc:
            assert "(2, 'r2')" in str(exc), exc
        else:
            raise AssertionError("a read with a missing job row must refuse")
        try:
            campaign(out, [rh.SPENT_SEEDS[0]], ["r2"], None, "self-check")
        except ValueError as exc:
            assert "SPENT" in str(exc), exc
        else:
            raise AssertionError("a spent seed must never run")
        assert not (out / "scratch").exists(), "the refusal comes before any job"
    print(
        "r2_campaign self-check OK: row identity, append/load, missing-row and spent-seed refusals"
    )


if __name__ == "__main__":
    if sys.argv[1:]:
        main(sys.argv[1:])
    else:
        _selfcheck()
