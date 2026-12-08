"""POSED-READER BAND row, stage B (design g10-posed-reader-band-DESIGN-1207.md sec 12, INTENTS
d2d287e9, claim 50198-50205 at e08dd850). FRESH seeds, one read.

Builds on stage A's band wrapper (band marker on marked binds, band/clipped per epoch, L3 band_rows)
and the merged run driver (the registered teach cap rides every marked bind). Changes, and nothing
else:
1. L1 judged at 360, held 361-400 (E_L1 = 360 for L1 jobs only; RR2's P1 stays at 400).
2. L1 freeze tail after epoch 400 (sec 12 item 2).
3. L2-CAP tail after the frozen 200 epochs: epochs 201-400 (never re-judges "solved"), one more
   teach, report row, fresh-process reopen and its boot line (sec 12 item 3).
4. Any exception in a job is a row with verdict INSTRUMENT FAULT and the message (a POSED_TEACH_CAP
   inside the judged teaching shows here), never a dead pool.

Usage (cloud scratch only, never a live home):
    SNDL_R2_CHILD_DEADLINE_NS=... PYTHONPATH=src:tests python tests/posed_reader_band_stageB.py OUT
    ... python tests/posed_reader_band_stageB.py --smoke OUT_SMOKE   (dev seed 0, every job kind)
"""

import contextlib
import json
import os
import subprocess
import sys
import time

import posed_reader_band_stageA as stage_a
import posed_reader_rule_run as run

SEEDS = tuple(range(50198, 50206))  # sec 12.1: CLAIMED at e08dd850
E_L1_B = 360  # sec 12 item 1 (A+B option (a)): judged by 360, held 361-400
E_CAP = 400  # the cap in epochs (TEACH_CAP_V1); ii.twin / ii.xor: 4 items per epoch
SAT_TOL = 1e-12

_TAIL = {"fn": None, "out": None}
_READS = []
# the driver's own functions, kept once per process (a second import must not wrap the wrappers)
_real_home, _real_read, _real_job_part = vars(run).setdefault(
    "_stage_b_originals", (run._home, run._read, run.job_part)
)


def _read(b, pid, seed):
    rec, items = _real_read(b, pid, seed)
    _READS.append(items)
    return rec, items


def _home(port=False):
    @contextlib.contextmanager
    def cm():
        with _real_home(port) as b:
            yield b
            if _TAIL["fn"] is not None:  # runs after the job body, before the home closes
                _TAIL["out"] = _TAIL["fn"](b)

    return cm()


def _one_teach(b, a, pid, seed, epoch_index):
    """One teach event: the first item of the stream's epoch `epoch_index` (0-based)."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    ep = list(PROBLEMS[pid].teach_epochs(seed, epoch_index + 1))[epoch_index][0]
    try:
        b.learn_part_d_episode(pid, tuple(ep), **run._masks(a))
    except Exception as exc:  # the refusal under test
        return f"{type(exc).__name__}: {exc}"
    return None


def _same(r1, r2):
    return json.dumps(r1, sort_keys=True, default=str) == json.dumps(
        r2, sort_keys=True, default=str
    )


def _l1_tail(pid, seed):
    def tail(b):
        a = b._g9_actors[pid]
        items360 = _READS[-2]  # job_part reads at 200, 360 (judged) and 400 (held)
        solved = all(i["got"] == i["want"] for i in items360)  # SOLVED-HELD or SOLVED-THIN
        out = {"teaches_at_400": a.teaches, "solved_branch": solved}
        if solved:
            from snn_data_lake.readout.posed_problem import held_out_check

            h0 = b.held_output_record(pid)
            b._g9_apply_source({"op": "solved", "problem_id": pid})
            msg = _one_teach(b, a, pid, seed, E_CAP)
            run._read(b, pid, seed)
            h1 = b.held_output_record(pid)
            out.update(
                {
                    "refusal": msg,
                    "freeze_named": msg is not None
                    and "G9_SOLVED_FROZEN" in msg
                    and "POSED_TEACH_CAP" not in msg,
                    "teaches_after": a.teaches,
                    "held_out_identical": _same(h0, h1),
                    "held_out_check": held_out_check(b, pid, h0),
                }
            )
        else:
            msg = _one_teach(b, a, pid, seed, E_CAP)
            at_cap = b.posed_port_report().get("unsolved_at_teach_cap", {})
            out.update(
                {
                    "refusal": msg,
                    "cap_named": msg is not None and "POSED_TEACH_CAP" in msg,
                    "unsolved_at_teach_cap": at_cap.get(pid),
                }
            )
        return out

    return tail


def _boot_line(pid):
    """Close for restart, reopen the same home in a FRESH process, return its stderr cap lines."""
    child = r"""
import gc, json
from snn_data_lake.engine.brain import make_brain
b = make_brain(seed=0, persist=True)
try:
    print("CAP REOPEN " + json.dumps({"fault": b._r2_fault,
          "at_cap": b.posed_port_report().get("unsolved_at_teach_cap")}), flush=True)
finally:
    b.close(); del b; gc.collect()
"""
    remaining = (int(os.environ["SNDL_R2_CHILD_DEADLINE_NS"]) - time.time_ns()) / 1e9
    res = subprocess.run(
        [sys.executable, "-B", "-X", "gil=0", "-X", "utf8", "-c", child],
        capture_output=True,
        timeout=max(remaining, 1.0),
        env=dict(os.environ),
    )
    err = res.stderr.decode(errors="replace").splitlines()
    out = res.stdout.decode(errors="replace").splitlines()
    rep = next((x for x in out if x.startswith("CAP REOPEN ")), None)
    return {
        "returncode": res.returncode,
        "boot_lines": [x for x in err if "unsolved at teach cap" in x],
        "reopen": None if rep is None else json.loads(rep[len("CAP REOPEN ") :]),
        "stderr_tail": err[-5:] if res.returncode else [],
    }


def _l2_tail(pid, seed):
    def tail(b):
        from test_r2_replay_hydration import _close_for_restart

        a = b._g9_actors[pid]
        n = len(a.reader.learner.neurons[0].w)

        def share():
            ws = [list(x.w) for x in a.reader.learner.neurons]
            return sum(abs(abs(v) - 4.0) <= SAT_TOL for w in ws for v in w) / (n * len(ws))

        share_200 = share()  # the judged L2 reading's saturation share (A+B 14:09Z)
        rows = run._teach(b, a, pid, seed, E_CAP - run.E_JUDGE, start=run.E_JUDGE)
        msg = _one_teach(b, a, pid, seed, E_CAP)
        at_cap = b.posed_port_report().get("unsolved_at_teach_cap", {})
        out = {
            "tail_rows": rows,  # epochs 201-400: a cap/boundedness tail, never a re-judge
            "tail_floors_at": next(
                (r["epoch"] for r in rows if r["right"] == 4 and r["min_lead"] >= run._d1()),
                None,
            ),
            "teaches_at_cap": a.teaches,
            "ceiling_sum_abs": n * 4.0,
            "saturated_share_200": share_200,
            "saturated_share_400": share(),
            "refusal": msg,
            "cap_named": msg is not None and "POSED_TEACH_CAP" in msg,
            "unsolved_at_teach_cap": at_cap.get(pid),
        }
        assert b._flush_interaction_learner()
        _close_for_restart(b)
        out["reopen"] = _boot_line(pid)
        return out

    return tail


def job_b(kind, pid, seed, arm, rule):
    """The driver's job_part under stage B's L1 horizon and tails."""
    _READS.clear()
    _TAIL["fn"], _TAIL["out"] = None, None
    if kind == "L1":
        _TAIL["fn"] = _l1_tail(pid, seed)
    elif kind == "L2":
        _TAIL["fn"] = _l2_tail(pid, seed)
    old = run.E_L1
    run.E_L1 = E_L1_B if kind == "L1" else old
    try:
        r = _real_job_part(kind, pid, seed, arm, rule)
    finally:
        run.E_L1 = old
        _TAIL["fn"] = None
    if kind == "L2":
        ws_200 = r["rows"][-1]
        r["max_abs_200"] = max(ws_200["max_abs"])
        r["growth_old_name"] = r["verdict"].endswith("GROWTH")
        r["verdict"] = ("SOLVED" if r["right_200"] == 4 else "NOT SOLVED") + ", BOUNDED AT BAND"
    if kind == "L1":
        r["label"] = "SOLVED-HELD by 360" if r["verdict"] == "SOLVED-HELD" else r["verdict"]
    r["tail"] = _TAIL["out"]
    return r


def _safe(fn, *args):
    import traceback

    try:
        return fn(*args)
    except Exception as exc:
        return {
            "verdict": "INSTRUMENT FAULT",
            "error": f"{type(exc).__name__}: {exc}",
            "posed_teach_cap": "POSED_TEACH_CAP" in str(exc),
            "trace": traceback.format_exc()[-3000:],
        }


def _install_b():
    stage_a._install()
    run._home = _home
    run._read = _read
    run.job_part = job_b
    run.SEEDS = SEEDS


def _run_safe(job):
    name, fn, args = job
    return name, _safe(fn, *args)


def main(outdir):
    import multiprocessing
    import pathlib

    outdir = pathlib.Path(outdir)
    outdir.mkdir(exist_ok=True)
    todo = [j for j in run.jobs(SEEDS) if not (outdir / f"{j[0]}.json").exists()]
    with multiprocessing.get_context("spawn").Pool(4, initializer=_install_b) as pool:
        for name, r in pool.imap_unordered(_run_safe, todo):
            (outdir / f"{name}.json").write_text(
                json.dumps(r, indent=1, sort_keys=True, default=str) + "\n"
            )
            print(name, r.get("verdict"), flush=True)


def smoke(outdir, only=None):
    """Dev seed 0 (spent; no claimed seed), FULL horizons (the tails need the real cap), every job
    kind once. Nothing here is a result."""
    import pathlib

    outdir = pathlib.Path(outdir)
    outdir.mkdir(exist_ok=True)
    for name, fn, args in run.jobs((0,)):
        if only and not any(name.startswith(p) for p in only):
            continue
        if (outdir / f"{name}.json").exists():
            continue
        r = _safe(fn, *args)
        (outdir / f"{name}.json").write_text(
            json.dumps(r, indent=1, sort_keys=True, default=str) + "\n"
        )
        print(name, r.get("verdict"), flush=True)


if __name__ != "__main__":
    _install_b()

if __name__ == "__main__":
    import posed_reader_band_stageB as m  # by module name, so pickled jobs resolve in workers

    if sys.argv[1] == "--smoke":
        m.smoke(sys.argv[2], sys.argv[3:] or None)
    else:
        m.main(sys.argv[1])
