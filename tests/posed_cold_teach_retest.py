"""POSED COLD TEACH sec 5 re-test, the L1 (ii.twin) and L3 (composite AND) half (design
posed-cold-teach-DESIGN-1207.md sec 12.1 bar 2; A+B GO 19:50Z). Dev, report-only, on SPENT stage A
dev seeds 50182-50189, compared with stage B's signed numbers (L1 SOLVED-HELD by 360 16/16, L3 16/16).

Stage B's driver (band on every marked bind, registered teach cap, L1 judged at 360 with its freeze
tail) and ONE change: every bind that carries a gated reader_teach also carries teach_key cold_v1, so
every teach of it is a cold teach (teach_v 2, stamped by learn_part_d_episode). The L1 tail adds the
KEY_MISMATCH count (posed_keys vs read_held on the held episodes; 0 = they agree).

Usage (cloud scratch only): PYTHONPATH=src:tests python tests/posed_cold_teach_retest.py OUT
"""

import json
import pathlib
import re
import sys

import posed_reader_band_stageB as stage_b
import posed_reader_rule_run as run

SEEDS = tuple(range(50182, 50190))  # stage A dev seeds, SPENT (report-only)


def _install_c():
    from snn_data_lake.engine.brain import Brain
    from snn_data_lake.readout import posed_problem as pp

    stage_b._install_b()
    real = Brain.bind_part_d_reader
    if getattr(real, "_cold_teach_c", False):
        return

    def bind(self, f, *a, **k):
        if type(f) is dict and f.get("reader_teach") in pp.READER_TEACH_GATED:
            f = {**f, "teach_key": pp.TEACH_KEY_COLD}
        return real(self, f, *a, **k)

    bind._cold_teach_c = True
    Brain.bind_part_d_reader = bind
    real_tail = stage_b._l1_tail

    def l1_tail(pid, seed):
        inner = real_tail(pid, seed)

        def tail(b):
            from snn_data_lake.readout.taught_problems import PROBLEMS

            a = b._g9_actors[pid]
            eps = [
                [[t.text, t.role, None] for t in ep]
                for ep in next(iter(PROBLEMS[pid].teach_epochs(seed, 1)))
            ]
            try:
                a.posed_keys(eps)
                mism = {"key_mismatch": 0, "n": len(eps)}
            except pp.PosedRefused as exc:
                m = re.search(r"KEY_MISMATCH on episodes \[([0-9, ]*)\]", str(exc))
                mism = {
                    "key_mismatch": None if m is None else len(m.group(1).split(",")),
                    "n": len(eps),
                    "refused": str(exc)[:300],
                }
            out = inner(b)
            return {"keys": mism, "teach_key": a.factory.get("teach_key"), "freeze": out}

        return tail

    stage_b._l1_tail = l1_tail


def jobs():
    return [j for j in run.jobs(SEEDS) if j[0].startswith(("L1-", "L3-"))]


def _run_safe(job):
    name, fn, args = job
    return name, stage_b._safe(fn, *args)


def main(outdir):
    import multiprocessing

    outdir = pathlib.Path(outdir)
    outdir.mkdir(exist_ok=True)
    todo = [j for j in jobs() if not (outdir / f"{j[0]}.json").exists()]
    with multiprocessing.get_context("spawn").Pool(2, initializer=_install_c) as pool:
        for name, r in pool.imap_unordered(_run_safe, todo):
            (outdir / f"{name}.json").write_text(
                json.dumps(r, indent=1, sort_keys=True, default=str) + "\n"
            )
            print(name, r.get("verdict"), flush=True)


if __name__ != "__main__":
    _install_c()

if __name__ == "__main__":
    import posed_cold_teach_retest as m  # by module name, so pickled jobs resolve in workers

    m.main(sys.argv[1])
