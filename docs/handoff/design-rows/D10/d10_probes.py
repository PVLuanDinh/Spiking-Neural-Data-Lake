"""D10 pre-pilot probes (PREREG c52b66a50a2f): the A5.1 fixture probe (A7.3 bar, A7.4 KP-b refusal) and the
A4.3 birth probe. Same code AGREE as pilot.py; NOT to be run before it (A5.5 / A7.6).

  python d10_probes.py --fixture-probe TREE OUT.json   one process per tree; reads NO outcome (no arm, no teach,
                                                       no brain answer, no label): max_t B_j(t)/theta_j only.
  python d10_probes.py --birth-probe TREE OUT.json     one process per tree; RUNS the canonical birth path.
"""

import argparse
import json
import os
import sys

import pilot

#: A5.1 known positive, hand-made inside the probe (never from im.TEXTS / OFF_TARGET_TEXTS). Words: family "i"
#: P_WORDS + Q_WORDS in declared order (delayed_cue.py:81-83), B1-checked words disjoint from (ii) and aii.
KP_WORDS = ("oak", "elm", "fox", "owl")
KP_A = "oak elm fox owl"
KP_B = "oak elm fox"  # KP-a with its last word dropped (A5.1)


def kp_texts(kp_a=KP_A, kp_b=KP_B, words=KP_WORDS):
    """A5.1 / A7.4: KP texts disjoint from both lists, and both pass the B1 construction; a refusal is VOID."""
    from snn_data_lake.instruments import delayed_cue as dc
    from snn_data_lake.instruments import inseparable_mapping as im

    listed = set(im.TEXTS.values()) | set(pilot.OFF_TARGET_TEXTS)
    used = set(kp_a.split()) | set(kp_b.split())
    if kp_a in listed or kp_b in listed or used & (set(im.WORDS) | set(dc.WORDS_AII)):
        raise pilot.Void("VOID: KP texts must be disjoint from im.TEXTS and OFF_TARGET_TEXTS (A5.1)")
    report = dc.check_b1(words, [kp_a, kp_b], dc._others("i"), {w: dc.BUCKETS_I[w] for w in words})
    if not report["ok"]:
        raise pilot.Void(f"VOID: the B1 construction refuses the KP texts (A7.4): {report['conditions']}")
    return kp_a, kp_b


def basal_ratio(unit, text, tau):
    """max_t B_j(t) / theta_j: the basal (feed-forward) drive only, afferents=None (no return involved)."""
    from snn_data_lake.growth import grown_code as gc
    from snn_data_lake.instruments import inseparable_mapping as im

    ranks = im.ranks(text)
    return max(gc._drive(unit, ranks, tau, t) for t in range(1, unit.window + 1)) / unit.threshold


def fixture_table(units, texts, tau, vfun=basal_ratio):
    return {u.unit_id: [vfun(u, x, tau) for x in texts] for u in units}


def fixture_probe(tree, out):
    src = os.path.join(tree, "src")
    pilot.tree_head(tree)
    from snn_data_lake.engine import brain as brain_mod
    from snn_data_lake.growth import grown_code
    from snn_data_lake.substrate import home

    pilot.show(brain_mod, grown_code, home, src=src)
    texts = pilot.on_texts() + pilot.off_target_texts()
    result = {"tree": tree, "texts": list(texts), "problems": {}}
    readings = []
    for pid in pilot.PILOT_PROBLEMS:
        with home.throwaway_home():
            home.require_isolated_home()
            brain = brain_mod.make_brain(seed=pilot.PILOT_SEEDS[0], persist=True)
            try:
                actor = pilot.bind(brain, pilot.problem(pid), pilot.PILOT_SEEDS[0])  # born weights, before any teach
                tau = actor.reader.learner.tau
                kp_table = fixture_table(actor.units, kp_texts(), tau)
                table = fixture_table(actor.units, texts, tau)
            finally:
                brain.close()
        pilot.require_kp_sighted(kp_table)  # A7.3: KP must clear the same bar, else VOID
        equal = pilot.all_equal(table)
        readings.append("all-equal" if equal else "differ")
        result["problems"][pid] = {
            "table": {str(k): v for k, v in table.items()},
            "s_j_on_off": {str(k): pilot.spread(v) for k, v in table.items()},
            "s_j_kp": {str(k): pilot.spread(v) for k, v in kp_table.items()},
            "reading": readings[-1],
        }
    result["reading"] = "all-equal" if "all-equal" in readings else "differ"
    result["disposition"] = (
        "ALL-EQUAL: the pilot does NOT run on this fixture; a new amendment follows (A5.1)"
        if result["reading"] == "all-equal"
        else "DIFFER on this tree: the pilot may run only if the other tree also reads differ (A5.1)"
    )
    print(result["disposition"], flush=True)
    pilot.write_out(out, result)


# ---------------------------------------------------------------- A4.3 birth probe
def classify(kp_counters_ok, a3_ok, runs):
    """A4.3 step 5 readings, fixed before data."""
    if not kp_counters_ok:
        raise pilot.Void("VOID: the counters' known positive (pilot bind) did not move: instrument fault")
    if not a3_ok:
        raise pilot.Void("VOID: the canonical adapter refused ii.xor/ii.twin or accepted aii: A3's citation is false")
    if any(r["births"] > 0 for r in runs):
        return "b"
    if all(r["births"] == 0 and "G9_A_UNREADY" in r["error"] for r in runs):
        return "a"
    return "unexplained"


def birth_probe(tree, out):
    src = os.path.join(tree, "src")
    pilot.tree_head(tree)
    sys.path.insert(0, os.path.join(tree, "tests"))
    import test_g9_growth_adapter as tga
    from snn_data_lake.engine import brain as brain_mod
    from snn_data_lake.growth import column_batch as cb
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.instruments import inseparable_mapping as im
    from snn_data_lake.substrate import home

    pilot.show(brain_mod, cb, gl, home, src=src)
    counts = {"record_units": 0, "admit": 0, "trace_train": 0, "source": 0}
    originals = (gl.Ledger.record_units, gl.CanonicalGrowthAdapter.admit, gl.trace_train)

    def wrap(name, fn):
        def counted(*a, **k):
            counts[name] += 1
            return fn(*a, **k)

        return counted

    gl.Ledger.record_units = wrap("record_units", originals[0])
    gl.CanonicalGrowthAdapter.admit = wrap("admit", originals[1])
    gl.trace_train = wrap("trace_train", originals[2])

    def births():
        return len(gl.Ledger(home.knowledge_path(), gl.BudgetValues(52, None)).birth_records())

    result = {"tree": tree}
    try:
        # step 2: the counters' known positive (the pilot's own bind, same process)
        with home.throwaway_home():
            home.require_isolated_home()
            brain = brain_mod.make_brain(seed=pilot.PILOT_SEEDS[0], persist=True)
            try:
                b0, r0 = births(), counts["record_units"]
                pilot.bind(brain, pilot.problem("ii.xor"), pilot.PILOT_SEEDS[0])
                kp = {"record_units": counts["record_units"] - r0, "births": births() - b0}
            finally:
                brain.close()
        result["kp_counters"] = kp
        kp_ok = kp["record_units"] >= 1 and kp["births"] == 2
        runs, a3 = [], {}
        with tga._owner() as (brain, _):
            tau = brain.brain._ixn.tau
            labels = tuple(brain.brain._ixn.responses)
            # step 3: A3's citation
            adapters = {}
            for pid in pilot.PILOT_PROBLEMS:
                try:
                    adapters[pid] = tga._bind(brain, pid)
                    a3[pid] = {"constructed": True, "diagnose": adapters[pid].diagnose()}
                except Exception as exc:
                    a3[pid] = {"constructed": False, "error": f"{type(exc).__name__}: {exc}"}
            try:
                tga._bind(brain, "aii")
                a3["aii"] = {"refused": False}
            except ValueError as exc:
                a3["aii"] = {"refused": "registered ii.xor/ii.twin problem required" in str(exc), "error": str(exc)}
            a3_ok = all(a3[p]["constructed"] for p in pilot.PILOT_PROBLEMS) and a3["aii"]["refused"]

            def one_unit(n):
                counts["source"] += 1
                return [GrownUnit(10_000 + k, (0.0,) * 52, 0.5, 12, 1, (0.0,) * len(labels)) for k in range(n)]

            def inner(n):  # builds through trace_train; any threshold here is caller-chosen (never organic)
                counts["source"] += 1
                item = (
                    im.ranks(pilot.on_texts()[0]),
                    (1.0,) + (0.0,) * (len(labels) - 1),
                    (1 / len(labels),) * len(labels),
                )
                return [
                    GrownUnit(
                        20_000 + k,
                        gl.trace_train((0.0,) * 52, 0.5, 12, tau, [item], 0.0, 1, 9048),
                        0.5,
                        12,
                        1 if k < n - 1 else -1,
                        (0.0,) * len(labels),
                    )
                    for k in range(n)
                ]

            # step 4: the canonical birth path, run
            for pid, adapter in adapters.items():
                ledger = gl.Ledger(home.knowledge_path(), gl.BudgetValues(52, None))
                admission = gl.make_admission(
                    site=(0.5 / 14, 1.5 / 4), centre_um=(0.0, 0.0), density_per_mm2=2.7e4, seed=9000
                )
                shapes = {
                    "plain": {"source": one_unit, "batch": 1},
                    "column_source": {
                        "source": cb.column_source(inner, cb.K_PRIMARY),
                        "batch": cb.batch_size("COL", cb.K_PRIMARY),
                    },
                }
                for shape, kw in shapes.items():
                    before, c0 = births(), dict(counts)
                    try:
                        gl.GrowthLoop(
                            adapter,
                            pid,
                            ledger,
                            kw["source"],
                            kw["batch"],
                            admission=admission,
                            resolve_problem=lambda p, pid=pid: p == pid,
                        ).run()
                        error = ""
                    except Exception as exc:
                        error = f"{type(exc).__name__}: {exc}"
                    runs.append(
                        {
                            "problem": pid,
                            "shape": shape,
                            "error": error,
                            "births": births() - before,
                            **{k: counts[k] - c0[k] for k in counts},
                        }
                    )
        result.update(a3=a3, runs=runs, reading=classify(kp_ok, a3_ok, runs))
        result["note"] = (
            "a = organic theta NOT MEASURED at this tree; b = births exist (thresholds labelled by chooser)"
        )
    except pilot.Void as exc:
        result.update(reading="VOID", error=str(exc))
    finally:
        gl.Ledger.record_units, gl.CanonicalGrowthAdapter.admit, gl.trace_train = originals
    print(result["reading"], flush=True)
    pilot.write_out(out, result)


# ---------------------------------------------------------------- reds for pilot.py --selfcheck
def selfcheck_reds(check):
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.instruments import delayed_cue as dc
    from snn_data_lake.instruments import inseparable_mapping as im

    check.fires(lambda: kp_texts(kp_b="cat dog sun sky"), "A5.1 KP-b taken from im.TEXTS is refused")
    check.fires(lambda: kp_texts(kp_b=pilot.OFF_TARGET_TEXTS[0]), "A5.1 KP-b taken from OFF_TARGET_TEXTS is refused")
    try:
        kp_texts()
        check(True, f"A7.4 the B1 construction accepts KP-a {KP_A!r} and KP-b {KP_B!r}")
    except pilot.Void as exc:
        check(False, f"A7.4 KP refused by B1 (the probe would VOID): {exc}")
    tau = im._probe().tau
    owl = dc.bucket("owl")
    specific = GrownUnit(0, tuple(0.5 if k == owl else 0.0 for k in range(52)), 0.5, 12, 1, (0.0,))
    kp = fixture_table([specific], [KP_A, KP_B], tau)
    pilot.require_kp_sighted(kp)
    check(True, f"A7.3 KP pair reads DIFFER under the bar on a word-specific unit: s_j = {pilot.spread(kp[0]):.3g}")
    const = fixture_table([specific], [KP_A, KP_B], tau, vfun=lambda u, x, t: 0.7)
    check.fires(lambda: pilot.require_kp_sighted(const), "A5.1 constant-column probe plant on the KP")
    jitter = {0: [0.7, 0.7 + 1e-15]}
    check(
        pilot.all_equal(jitter) and pilot.spread(jitter[0]) < pilot.SPREAD_BAR,
        f"A7.3 constant+1e-15 jitter column reads all-equal: s_j = {pilot.spread(jitter[0]):.3g}",
    )
    check.fires(lambda: classify(False, True, []), "A4.3 counters' known positive at 0")
    check.fires(lambda: classify(True, False, []), "A4.3 adapter refuses a pilot problem")
    check(classify(True, True, [{"births": 1, "error": ""}]) == "b", "A4.3 births > 0 reads (b)")
    check(classify(True, True, [{"births": 0, "error": "LedgerError: G9_A_UNREADY: x"}]) == "a", "A4.3 reading (a)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixture-probe", nargs=2)
    ap.add_argument("--birth-probe", nargs=2)
    a = ap.parse_args()
    try:
        if a.fixture_probe:
            fixture_probe(*a.fixture_probe)
            return 0
        if a.birth_probe:
            birth_probe(*a.birth_probe)
            return 0
    except pilot.Void as exc:
        print(json.dumps({"VOID": str(exc)}), flush=True)
        return pilot.VOID_RC
    ap.error("one mode required")


if __name__ == "__main__":
    sys.exit(main())
