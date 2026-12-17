"""POSED-READER BAND row, stage A (design g10-posed-reader-band-DESIGN-1207.md r1 sec 8 Q3): PR 57's
run driver `posed_reader_rule_run.py` on its SPENT seeds 50182-50189 with the band marker on.
Dev, spent seeds, not a reading.

Changes against that driver, and nothing else:
- every MARKED bind (one that carries reader_teach) also carries reader_band ratchet_v1 at the
  canonical accessor's w_max (one class-level wrapper of Brain.bind_part_d_reader; unmarked C1
  binds stay unmarked);
- the per-epoch weight stats of L1/L2/C1/RR rows add `band` and `clipped` (the session count);
- L3 adds per-epoch `band_rows` (reader max |w| and clipped), by a second asserted single-source
  substitution on top of the driver's own.
Stop rule (sec 8 Q3, written before the run): if L1 (RSTDP_D) reaches the D1 floor by 400 on fewer
than 6 of 8 seeds, stage B is not run.

Usage (cloud scratch only, never a live home):
    SNDL_R2_CHILD_DEADLINE_NS=... PYTHONPATH=src:tests python tests/posed_reader_band_stageA.py OUT
    ... python tests/posed_reader_band_stageA.py --smoke OUT_SMOKE
"""

import inspect
import sys

import posed_reader_rule_run as run


def _install():
    """Idempotent per process; the pool runs it in every spawned worker (initializer)."""
    from snn_data_lake.engine.brain import Brain
    from snn_data_lake.readout import posed_problem as pp

    real = Brain.bind_part_d_reader
    if getattr(real, "_band_stage_a", False):
        return

    def bind(self, f, *a, **k):
        if type(f) is dict and "reader_teach" in f and "reader_band" not in f:
            wm = pp.canonical_out_w_max(len(f["labels"]), f["seed"])
            f = {**f, "reader_band": {"form": pp.READER_BAND_FORM, "w_max": wm}}
        return real(self, f, *a, **k)

    bind._band_stage_a = True
    Brain.bind_part_d_reader = bind

    real_ws = run._wstats

    def wstats(a):
        learner = a.reader.learner
        return {
            **real_ws(a),
            "band": learner._g9_reader_band,
            "clipped": learner._g9_reader_clipped,
        }

    run._wstats = wstats

    run.job_l3 = job_l3


def job_l3(seed, start):
    """The driver's job_l3 (marker check re-pointed at the rule, m_r = D1, planted GOAL out)
    with one more asserted substitution: a band row per epoch after the epoch's steps."""
    import alpha_path_learnability as apl
    import alpha_reader_margin as arm_mod

    d1 = run._d1()
    orig = vars(arm_mod).setdefault("_prr_original_one_run", arm_mod.one_run)
    src = inspect.getsource(orig)
    old = '== ("label_1a" if m_r is None else "label_1a_margin")'
    assert src.count(old) == 1, "reader-margin driver changed: L3 substitution refused"
    src = src.replace(old, f'== "{run.RULE}"')
    old2 = "            steps.append(n_steps)\n"
    assert src.count(old2) == 1, "reader-margin driver changed: band-row substitution refused"
    src = src.replace(
        old2, old2 + "            _BAND_ROWS.append(_band_row(home.q.reader.learner))\n"
    )
    ns = vars(arm_mod)
    rows = []
    ns["_BAND_ROWS"] = rows
    ns["_band_row"] = lambda lr: {
        "max_abs": max(abs(x) for n in lr.neurons for x in n.w),
        "band": lr._g9_reader_band,
        "clipped": lr._g9_reader_clipped,
    }
    exec(compile(src, "alpha_reader_margin.one_run[L3+band]", "exec"), ns)
    arm_mod.ARMS = {"d1": d1}

    def q_factory(labels, seed_, start_, arm):
        import alpha_learnability as base

        f = base.q_factory(labels, seed_, start_)
        f["units"][0]["out"] = [1.0 if k == "GOAL" else 0.0 for k in labels]
        from snn_data_lake.readout.posed_problem import teach_cap_for

        cap = teach_cap_for(f["problem_id"], f["seed"])  # PR 57 item 3 merge
        return {**f, "reader_teach": run.RULE, "m_r": d1, "teach_cap": cap}

    arm_mod.q_factory = apl.q_factory = q_factory
    r = ns["one_run"]((seed, start, "d1"))
    return {"kind": "L3", **r, "band_rows": rows}


def main(outdir):
    """The driver's main with the band installed in every pool worker (spawn context)."""
    import json
    import multiprocessing
    import pathlib

    outdir = pathlib.Path(outdir)
    outdir.mkdir(exist_ok=True)
    todo = [j for j in run.jobs(run.SEEDS) if not (outdir / f"{j[0]}.json").exists()]
    with multiprocessing.get_context("spawn").Pool(4, initializer=_install) as pool:
        for name, r in pool.imap_unordered(run._run, todo):
            (outdir / f"{name}.json").write_text(
                json.dumps(r, indent=1, sort_keys=True, default=str) + "\n"
            )
            print(name, r.get("verdict"), flush=True)


_install()


if __name__ == "__main__":
    # import by module name so pickled job functions resolve in spawned workers
    import posed_reader_band_stageA as m

    if sys.argv[1] == "--smoke":
        run.smoke(sys.argv[2])
    else:
        m.main(sys.argv[1])
