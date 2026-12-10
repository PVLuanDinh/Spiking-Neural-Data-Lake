"""d14_reach.py: the reach probe's header refusals, its code-object KernelTick.tick counter with
planted positive B, and the verdict rules of REACH-PROBE-PLAN ead3c5b30865 sections 2-5.

v4 (A-REPIN-MAIN-1210.md): the counted v3 tests with main's numbers: T_IN 1 (KT - 1 == P), the
settled form 64 + 1 = 65 ticks per percept, the grower fed the percept alone (width d), P from
_drive_reservoir, reservoir refusals in the feed rule. Set D14_REACH_TEST_TREE to a clean worktree
of main 6380fd80 with its pyd for the header and planted tests.

RED FIRST: written before d14_reach.py existed. Tests use a worktree's src for the kernel
classes: set D14_REACH_TEST_TREE (default: the G1C-NEW build worktree with the pinned pyd).
Run: python -I -m pytest test_d14_reach.py -p no:cacheprovider --no-cov (from this directory)."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
TREE = Path(os.environ.get("D14_REACH_TEST_TREE", r"D:\AI-project\lanes\g1c-new-build-1110"))
PY = sys.executable

import d14_reach as dr  # noqa: E402


# ---- pure rules -------------------------------------------------------------------------------
def test_env_snapshot_keeps_only_snn_and_nord_sorted():
    env = {
        "PATH": "x",
        "NORD_HOME": "h",
        "SNN_A": "1",
        "OTHER": "z",
        "NORD_PERSIST": "0",
    }
    assert dr.env_snapshot(env) == [
        ("NORD_HOME", "h"),
        ("NORD_PERSIST", "0"),
        ("SNN_A", "1"),
    ]


def test_env_compare_reports_every_difference():
    a = [("NORD_HOME", "h1"), ("SNN_A", "1")]
    b = [("NORD_HOME", "h2"), ("SNN_B", "2")]
    diff = dr.env_differences(a, b)
    assert diff and any("SNN_A" in d for d in diff) and any("SNN_B" in d for d in diff)
    assert dr.env_differences(a, a) == []


def test_path_must_be_under_the_trees_src():
    tree = Path(r"D:\t\x")
    dr.require_under_tree(tree / "src" / "snn_data_lake" / "__init__.py", tree)  # fine
    with pytest.raises(dr.Void):
        dr.require_under_tree(
            Path(r"D:\AI-project\spiking-neural-data-lake\src\snn_data_lake\__init__.py"),
            tree,
        )


def test_pyd_missing_is_void(tmp_path):
    (tmp_path / "src" / "snn_data_lake").mkdir(parents=True)
    with pytest.raises(dr.Void, match="pyd"):
        dr.pyd_sha12(tmp_path)


def test_base_verdict_rules():
    ok = {"A": 5, "B": 1, "KT": 1, "P": 0, "TI": None, "ticks_done": 800}
    assert dr.base_verdict(ok)[0] == "PASS"
    for key, bad in (("A", 0), ("B", 0), ("KT", 9), ("P", 3)):
        assert dr.base_verdict({**ok, key: bad})[0] == "VOID"
    assert dr.base_verdict({**ok, "ticks_done": 600})[0] == "VOID"  # a cut-off run with P == 0


def test_d14_verdict_rules():
    ok = {"A": 5, "B": 1, "KT": 50 + 1, "P": 50, "TI": 50, "ticks_done": 800}
    assert dr.d14_verdict(ok)[0] == "PASS"
    assert dr.d14_verdict({**ok, "A": 0})[0] == "VOID"
    assert dr.d14_verdict({**ok, "B": 2})[0] == "VOID"  # the filter is not exact
    assert dr.d14_verdict({**ok, "P": 0, "KT": 1, "TI": 0})[0] == "VOID"  # 0 = 1 x 0 proves nothing
    assert dr.d14_verdict({**ok, "TI": 50 - 1})[0] == "VOID"  # profiler blind or kernel rebuilt
    # wire cut BELOW percept: P > 0, no kernel tick reached: FAIL, never VOID, never PASS
    assert dr.d14_verdict({**ok, "KT": 1, "TI": 0})[0] == "FAIL"
    # over-count (t_in = 2): KT - 1 == 2 P: FAIL on the exact equality
    over = dr.d14_verdict({**ok, "KT": 2 * 50 + 1, "TI": 2 * 50})
    assert over[0] == "FAIL" and "1 x P" in over[1]


def test_void_message_names_the_reason():
    verdict, why = dr.d14_verdict({"A": 0, "B": 1, "KT": 1, "P": 0, "TI": 0, "ticks_done": 800})
    assert verdict == "VOID" and "criticality" in why


# ---- the counter on the real KernelTick (needs a tree's src; no pyd for these classes) ----
@pytest.fixture(scope="module")
def kernel():
    sys.path.insert(0, str(TREE / "src"))
    from snn_data_lake.reservoir.kernel_state import KernelState
    from snn_data_lake.reservoir.kernel_tick import KernelTick, Synapses

    return KernelState, KernelTick, Synapses


def test_planted_positive_b_reads_exactly_one(kernel):
    ks, kt, syn = kernel
    prof = dr.ReachProfiler(kt)
    prof.install()
    try:
        dr.plant_positive_b(ks, kt, syn)
    finally:
        prof.uninstall()
    assert prof.counts["KT"] == 1


def test_counter_matches_by_code_object_not_by_name(kernel):
    ks, kt, syn = kernel

    class Impostor:
        def tick(self):  # same name, same basename-free module: must NOT be counted
            return 1

    prof = dr.ReachProfiler(kt)
    prof.install()
    try:
        Impostor().tick()
        dr.plant_positive_b(ks, kt, syn)
    finally:
        prof.uninstall()
    assert prof.counts["KT"] == 1


def test_blind_filter_red_reads_b_not_one(kernel):
    ks, kt, syn = kernel
    prof = dr.ReachProfiler(kt, blind_name_filter="no_such_basename.py")
    prof.install()
    try:
        dr.plant_positive_b(ks, kt, syn)
    finally:
        prof.uninstall()
    assert (
        prof.counts["KT"] != 1
    )  # a mis-spelled basename filter proves nothing; the driver reads this VOID
    assert (
        dr.d14_verdict(
            {
                "A": 5,
                "B": prof.counts["KT"],
                "KT": 1,
                "P": 1,
                "TI": 0,
                "ticks_done": 800,
            }
        )[0]
        == "VOID"
    )


def test_profiler_covers_threads_started_later(kernel):
    import threading

    ks, kt, syn = kernel
    prof = dr.ReachProfiler(kt)
    prof.install()
    try:
        t = threading.Thread(target=dr.plant_positive_b, args=(ks, kt, syn))
        t.start()
        t.join()
    finally:
        prof.uninstall()
    assert prof.counts["KT"] == 1  # threading.setprofile reaches a thread created AFTER install


# ---- the header reds, each in its OWN process (plan section 5) ------------------------
def _run(*args):
    return subprocess.run(
        [PY, "-I", str(HERE / "d14_reach.py"), *args],
        capture_output=True,
        text=True,
        timeout=300,
        cwd=str(HERE),
    )


def test_wrong_tree_red_header_void():
    main_src = r"D:\AI-project\spiking-neural-data-lake"
    r = _run("--tree", str(TREE), "--role", "base", "--insert-src", main_src, "--header-only")
    assert r.returncode == 3, r.stdout + r.stderr
    assert "VOID" in r.stdout and "not under" in r.stdout


def test_missing_pyd_red_header_void(tmp_path):
    (tmp_path / "src" / "snn_data_lake").mkdir(parents=True)
    r = _run("--tree", str(tmp_path), "--role", "base", "--header-only")
    assert r.returncode == 3 and "_native pyd missing" in r.stdout
    assert "not under" not in r.stdout  # refused by the pre-check, not by the wrong-tree check


def test_header_on_the_right_tree_prints_the_pinned_facts_first():
    r = _run("--tree", str(TREE), "--role", "base", "--header-only")
    assert r.returncode == 0, r.stdout + r.stderr
    first = json.loads(r.stdout.splitlines()[0])
    assert first["kind"] == "header" and first["tree"].lower() == str(TREE).lower()
    for key in (
        "script",
        "script_sha12",
        "pyd_sha12",
        "head",
        "porcelain_src",
        "python",
        "gil",
        "env",
        "files",
    ):
        assert key in first
    assert first["files"]["snn_data_lake"].lower().startswith(str(TREE / "src").lower())


def test_env_mismatch_between_the_two_trees_is_void(tmp_path):
    out = tmp_path / "base_header.json"
    r1 = _run("--tree", str(TREE), "--role", "base", "--header-only", "--header-out", str(out))
    assert r1.returncode == 0, r1.stdout + r1.stderr
    env = {**os.environ, "SNN_REACH_PLANTED_DIFF": "1"}
    r2 = subprocess.run(
        [
            PY,
            "-I",
            str(HERE / "d14_reach.py"),
            "--tree",
            str(TREE),
            "--role",
            "d14",
            "--header-only",
            "--compare-header",
            str(out),
        ],
        capture_output=True,
        text=True,
        timeout=300,
        cwd=str(HERE),
        env=env,
    )
    assert r2.returncode == 3 and "SNN_REACH_PLANTED_DIFF" in r2.stdout


# ---- the filter's two reachable ends, each in its OWN process, no brain built ------------
def test_planted_positive_b_alone_reads_exactly_one_without_a_brain():
    r = _run("--tree", str(TREE), "--role", "base", "--planted-only")
    assert r.returncode == 0, r.stdout + r.stderr
    record = json.loads(
        [ln for ln in r.stdout.splitlines() if ln.startswith("D14REACH-PLANTED ")][0].split(" ", 1)[
            1
        ]
    )
    assert record["B"] == 1 and record["filter"] == "code-object" and record["verdict"] == "PASS"


def test_blind_filter_red_reads_void_without_a_brain():
    r = _run("--tree", str(TREE), "--role", "base", "--planted-only", "--red", "blind-filter")
    assert r.returncode == 3, r.stdout + r.stderr
    record = json.loads(
        [ln for ln in r.stdout.splitlines() if ln.startswith("D14REACH-PLANTED ")][0].split(" ", 1)[
            1
        ]
    )
    assert record["B"] != 1 and record["filter"] == "blind-name" and record["verdict"] == "VOID"


# ---- reviewer-b #11088 blockers 1-2: the P and A detectors fire, the rule's boundaries bite ----
class _FakePool:
    def percept(self):
        return 1


def _drive_reservoir(pool):  # v4: main's one caller of pool.percept
    return pool.percept()


def _wake_tick(pool):  # v3's caller: on main it no longer calls percept directly
    return pool.percept()


def _sleep_tick(pool):
    return pool.percept()


class _Dummy:
    def tick(self):
        return 0


def _count_p(fn, pool, pool_ref):
    prof = dr.ReachProfiler(_Dummy, percept_codes=[_FakePool.percept.__code__], pool_ref=pool_ref)
    prof.install()
    try:
        fn(pool)
    finally:
        prof.uninstall()
    return prof.counts["P"]


def test_p_detector_fires_only_from_drive_reservoir_on_the_named_pool():
    pool, other = _FakePool(), _FakePool()
    assert _count_p(_drive_reservoir, pool, None) == 1  # positive: main's caller
    assert _count_p(_sleep_tick, pool, None) == 0  # red: another caller name
    assert _count_p(_wake_tick, pool, None) == 0  # red: v3's caller name is not main's
    assert _count_p(_drive_reservoir, pool, lambda: pool) == 1  # the named pool
    assert _count_p(_drive_reservoir, other, lambda: pool) == 0  # red: a different pool object


def test_a_detector_matches_the_criticality_regulator_file_only():
    def count(filename):
        ns: dict = {}
        exec(compile("def f():\n    return 1\n", filename, "exec"), ns)
        prof = dr.ReachProfiler(_Dummy)
        prof.install()
        try:
            ns["f"]()
        finally:
            prof.uninstall()
        return prof.counts["A"]

    assert count("x/criticality_regulator.py") == 1
    assert count("x/other_module.py") == 0


def test_base_verdict_boundaries():
    ok = {"A": 1, "B": 1, "KT": 1, "P": 0, "TI": None, "ticks_done": 800}
    assert dr.base_verdict(ok)[0] == "PASS"  # A == 1 still passes (A > 0)
    assert dr.base_verdict({**ok, "KT": 2})[0] == "VOID"  # KT - 1 == 1
    assert dr.base_verdict({**ok, "B": 2})[0] == "VOID"  # B must be exactly 1
    assert dr.base_verdict({**ok, "ticks_done": 799})[0] == "VOID"  # one tick short
    assert dr.base_verdict({**ok, "P": 1})[0] == "VOID"
    assert dr.base_verdict({**ok, "A": 0})[0] == "VOID"


def test_d14_verdict_boundaries():
    ok = {"A": 1, "B": 1, "KT": 2, "P": 1, "TI": 1, "ticks_done": 800}
    assert dr.d14_verdict(ok)[0] == "PASS"
    assert dr.d14_verdict({**ok, "KT": 3, "TI": 2})[0] == "FAIL"  # 2 != 1 x 1
    assert dr.d14_verdict({**ok, "KT": 4, "TI": 3, "P": 2})[0] == "FAIL"  # 3 != 1 x 2
    assert dr.d14_verdict({**ok, "TI": 2})[0] == "VOID"  # TI off by one


def test_porcelain_refusal_needs_exactly_zero():
    assert dr.porcelain_refusal(0) is None
    assert dr.porcelain_refusal(1) is not None  # a dirty src
    assert dr.porcelain_refusal(None) is not None  # git unavailable is refused on a counted run


def test_counted_run_refuses_test_only_flags_before_any_brain():
    for extra in (
        ["--red", "blind-filter"],
        ["--ticks", "5"],
        ["--insert-src", str(TREE)],
    ):
        r = _run("--tree", str(TREE), "--role", "base", *extra)
        assert r.returncode == 2 and "D14REACH " not in r.stdout, r.stdout + r.stderr


def test_loop_guard_voids_a_pass_whose_known_positive_never_fired_in_the_window():
    assert dr.loop_guard("PASS", "ok", 1) == ("PASS", "ok")
    assert dr.loop_guard("PASS", "ok", 0)[0] == "VOID"  # blind inside the loop
    assert dr.loop_guard("FAIL", "no", 0) == ("FAIL", "no")  # only a PASS is voided
    assert dr.loop_guard("VOID", "v", 0) == ("VOID", "v")


GOOD_D14 = {
    "A": 5,
    "B": 1,
    "KT": 50 + 1,
    "P": 50,
    "TI": 50,
    "ticks_done": 800,
    "refusals": 0,
    "res_refusals": 0,
    "obs_widths": [64],
    "d": 64,
    "obs": 50,
    "obs_read": 50,
    "same_pool": True,
}


def test_finalize_reads_a_loop_as_a_minus_before_for_both_roles():
    base = {"A": 3, "B": 1, "KT": 1, "P": 0, "TI": None, "ticks_done": 800}
    d14 = {**GOOD_D14, "A": 3, "KT": 2, "P": 1, "TI": 1}
    for role, counts in (("base", base), ("d14", d14)):
        # A fired 3 times at construction and never in the loop: total A > 0, A_loop == 0
        verdict, why, a_loop = dr.finalize(role, counts, {"A": 3})
        assert (verdict, a_loop) == ("VOID", 0) and "A_loop" in why
        verdict, _, a_loop = dr.finalize(role, counts, {"A": 2})  # one in-loop firing
        assert (verdict, a_loop) == ("PASS", 1)


def test_run_reads_its_verdict_through_finalize_only():
    import inspect

    src = inspect.getsource(dr._run)
    assert "finalize(a.role, counts, before, red)" in src
    assert "base_verdict" not in src and "d14_verdict" not in src and "loop_guard" not in src


# ---- driver v2: the D14 feed checks, the 800-tick rule, the planted-red table, the CLI guards ----
def test_d14_extras_fail_on_a_refused_feed_or_a_wrong_feature_width_and_void_when_unmeasured():
    assert dr.d14_extras(GOOD_D14) is None
    assert dr.d14_extras({**GOOD_D14, "refusals": 1})[0] == "FAIL"
    assert dr.d14_extras({**GOOD_D14, "res_refusals": 1})[0] == "FAIL"  # v4: a refused drive
    assert dr.d14_extras({**GOOD_D14, "obs_widths": [64 + 256]})[0] == "FAIL"  # v3's pool-fed feed
    assert dr.d14_extras({**GOOD_D14, "obs_widths": [64, 320]})[0] == "FAIL"  # a mixed feed
    assert dr.d14_extras({**GOOD_D14, "same_pool": False})[0] == "VOID"  # v4 (D): pool swapped
    for key in ("refusals", "res_refusals", "obs_widths", "d", "same_pool"):
        assert dr.d14_extras({**GOOD_D14, key: None})[0] == "VOID", key
        assert dr.d14_extras({k: v for k, v in GOOD_D14.items() if k != key})[0] == "VOID", key


def test_a_d14_pass_needs_clean_extras_and_800_ticks_unless_it_is_a_planted_red():
    before = {"A": 0}
    assert dr.finalize("d14", GOOD_D14, before)[0] == "PASS"
    assert dr.finalize("d14", {**GOOD_D14, "refusals": 2}, before)[0] == "FAIL"
    short = {**GOOD_D14, "ticks_done": 799}
    assert dr.finalize("d14", short, before)[0] == "VOID"  # a shortened run is not a KP1 reading
    assert "799" in dr.finalize("d14", short, before)[1]
    assert dr.finalize("d14", {**GOOD_D14, "KT": 50 + 2, "TI": 50 + 1}, before)[0] == "FAIL"


def test_the_planted_red_table_names_exactly_the_five_reds_and_never_expects_a_pass():
    assert set(dr.D14_REDS) == {
        "wire-cut",
        "over-count",
        "forced-rebuild",
        "settled-form",
        "second-kernel",
    }
    assert dr.D14_REDS["wire-cut"] == ("FAIL",) and dr.D14_REDS["forced-rebuild"] == ("VOID",)
    assert all(set(v) <= {"FAIL", "VOID"} for v in dr.D14_REDS.values())  # a red is never a PASS


def test_the_wire_cut_and_over_count_shapes_read_fail_and_the_certificate_shapes_read_void():
    cut = {**GOOD_D14, "KT": 1, "TI": 0}  # P > 0, the kernel never reached
    assert dr.d14_verdict(cut)[0] == "FAIL"
    over = {**GOOD_D14, "KT": 2 * 50 + 1, "TI": 2 * 50}  # t_in = 2
    assert dr.d14_verdict(over)[0] == "FAIL" and "1 x P" in dr.d14_verdict(over)[1]
    rebuilt = {**GOOD_D14, "TI": 50 - 30}  # N1: the index restarted mid-run
    assert dr.d14_verdict(rebuilt)[0] == "VOID"
    settled = {**GOOD_D14, "KT": 65 * 50 + 1, "TI": 65}  # N2: TI = 65, KT - 1 = 65 P
    assert dr.d14_verdict(settled)[0] == "VOID"
    second = {**GOOD_D14, "KT": 50 + 2}  # N3: a second KernelTick ticked once
    assert dr.d14_verdict(second)[0] == "VOID"


def test_the_cli_refuses_a_d14_red_on_the_base_and_a_d14_run_without_a_pool_attr():
    for argv in (
        ["--tree", "X", "--role", "base", "--red", "wire-cut"],
        ["--tree", "X", "--role", "d14"],
        ["--tree", "X", "--role", "base", "--ticks", "10"],
    ):
        with pytest.raises(SystemExit) as exc:
            dr.main(argv)
        assert exc.value.code == 2, argv


# ---- driver v3 (reviewer-b #11343 issue 1): a width must be read for EVERY observe() call --------
def test_d14_extras_void_unless_a_width_was_read_for_every_observe_call():
    assert dr.d14_extras(GOOD_D14) is None  # 50 observe() calls, 50 widths read
    half = dr.d14_extras({**GOOD_D14, "obs": 10, "obs_read": 5})
    assert half[0] == "VOID" and "5 of 10" in half[1]  # RED on v2: 5 of 10 read PASS
    none = dr.d14_extras({**GOOD_D14, "obs": 0, "obs_read": 0, "obs_widths": []})
    assert none[0] == "VOID"  # RED on v2: an empty obs_widths read FAIL; A25.2 (2) says VOID
    for key in ("obs", "obs_read"):
        assert dr.d14_extras({**GOOD_D14, key: None})[0] == "VOID", key
        assert dr.d14_extras({k: v for k, v in GOOD_D14.items() if k != key})[0] == "VOID", key
    # reviewer #11481 (3): a refused feed is a FAIL (A1.3) and is read BEFORE the missing-width VOID
    assert dr.d14_extras({**GOOD_D14, "obs": 10, "obs_read": 5, "refusals": 1})[0] == "FAIL"
    starved = {**GOOD_D14, "refusals": 5, "obs": 0, "obs_read": 0, "obs_widths": []}
    assert dr.d14_extras(starved)[0] == "FAIL"  # RED on 77cf494a85ad: read VOID (a re-run)
    assert dr.d14_extras({**GOOD_D14, "refusals": 1})[0] == "FAIL"  # complete widths: FAIL stands


def test_run_hands_the_observe_count_and_the_widths_read_to_the_verdict():
    import inspect

    src = inspect.getsource(dr._run)
    counts = src[src.index("counts = {") : src.index("verdict, why, a_loop = finalize(")]
    assert '"obs": prof.counts["OBS"],' in counts and '"obs_read": len(prof.obs_widths),' in counts


# ---- driver v3 (reviewer-b #11343 issue 2): the counted-run CLI ----------------------------------
def _ns(**over):
    import argparse

    base = {
        "role": "d14",
        "red": None,
        "ticks": 800,
        "insert_src": None,
        "pool_attr": "p.q",
        "expect_head": "6380fd8078e44599109345bc46aa370f76065e17",
    }
    return argparse.Namespace(**{**base, **over})


def test_a_counted_run_takes_800_ticks_its_own_role_flags_and_no_blind_filter():
    assert dr.arg_refusal(_ns(), True) is None
    assert "800" in dr.arg_refusal(_ns(ticks=900), True)  # RED on v2: 900 read PASS on counts
    assert "800" in dr.arg_refusal(_ns(ticks=100), True)  # RED on v2: the one run spent as VOID
    assert "--planted-only" in dr.arg_refusal(_ns(red="blind-filter"), True)  # RED on v2 (d14)
    assert "--pool-attr" in dr.arg_refusal(_ns(role="base"), True)  # RED on v2: P filter narrowed
    assert dr.arg_refusal(_ns(role="base", pool_attr=None), True) is None
    assert "--expect-head" in dr.arg_refusal(_ns(expect_head=None), True)  # v4 (C+D)
    assert dr.arg_refusal(_ns(expect_head=None), False) is None  # header-only keeps it optional
    assert "--pool-attr" in dr.arg_refusal(_ns(pool_attr=None), True)  # d14 needs its pool
    assert "--insert-src" in dr.arg_refusal(_ns(insert_src="X"), True)
    assert dr.arg_refusal(_ns(red="over-count", ticks=100), True) is None  # a planted D14 red
    # header-only and planted-only runs keep their test-only flags
    assert dr.arg_refusal(_ns(insert_src="X"), False) is None
    assert dr.arg_refusal(_ns(red="blind-filter", ticks=5, pool_attr=None), False) is None
    # a D14 red on the base role is refused in every mode
    for counted in (True, False):
        why = dr.arg_refusal(_ns(role="base", red="wire-cut", pool_attr=None), counted)
        assert "needs --role d14" in why


def test_main_refuses_through_arg_refusal_and_records_the_args_in_the_header():
    import inspect

    for argv in (
        ["--tree", "X", "--role", "d14", "--pool-attr", "p", "--ticks", "900"],
        ["--tree", "X", "--role", "d14", "--pool-attr", "p", "--red", "blind-filter"],
        ["--tree", "X", "--role", "base", "--pool-attr", "p"],
    ):
        with pytest.raises(SystemExit) as exc:  # RED on v2: each of these went on to build a brain
            dr.main(argv)
        assert exc.value.code == 2, argv
    src = inspect.getsource(dr.main)
    assert "refusal = arg_refusal(a, counted)" in src and "ap.error(refusal)" in src
    assert 'header["args"] = {"ticks": a.ticks, "pool_attr": a.pool_attr, "red": a.red}' in src


# ---- driver v3 (reviewer-b #11343 issue 3): a planted red exits 0 only for its NAMED cause -------
def _c(**over):
    return {"A": 5, "B": 1, "P": 10, "KT": 11, "TI": 10, "planted": False, **over}  # healthy


def test_each_planted_red_has_a_named_cause_read_from_the_counts():
    assert dr.red_cause("wire-cut", _c(KT=1)) and not dr.red_cause("wire-cut", _c())
    assert not dr.red_cause("wire-cut", _c(P=0, KT=1))  # P == 0 is not a cut BELOW percept
    assert dr.red_cause("over-count", _c(KT=21)) and not dr.red_cause("over-count", _c())
    assert dr.red_cause("forced-rebuild", _c(TI=4, planted=True))  # N1: TI < KT - 1
    assert not dr.red_cause("forced-rebuild", _c(TI=4))  # the rebuild was never planted
    assert not dr.red_cause("forced-rebuild", _c(planted=True))  # planted, but TI == KT - 1
    assert not dr.red_cause("forced-rebuild", _c(TI=None, planted=True))
    assert dr.red_cause("second-kernel", _c(KT=12, planted=True))  # N3: KT - 1 exceeds TI
    assert not dr.red_cause("second-kernel", _c(KT=12))
    assert not dr.red_cause("second-kernel", _c(TI=None, KT=12, planted=True))
    assert dr.red_cause("settled-form", _c(KT=651, TI=65))  # N2: TI = 65 against KT - 1 = 65 P
    assert not dr.red_cause("settled-form", _c(KT=651, TI=650)) and not dr.red_cause(
        "settled-form", _c()
    )
    assert not dr.red_cause("settled-form", _c(P=0, KT=1, TI=65))


def test_a_planted_red_exits_zero_only_for_its_verdict_and_its_named_cause_else_four():
    assert dr.red_exit("FAIL", "wire-cut", _c(KT=1)) == 0
    assert dr.red_exit("VOID", "forced-rebuild", _c(TI=4, planted=True)) == 0
    assert dr.red_exit("FAIL", "settled-form", _c(KT=651, TI=65)) == 0
    assert dr.red_exit("PASS", "wire-cut", _c(KT=1)) == 4  # the probe could not tell
    assert (
        dr.red_exit("VOID", "wire-cut", _c(KT=1)) == 4
        and dr.red_exit("FAIL", "forced-rebuild", _c(TI=4, planted=True)) == 4
    )
    # RED on v2: ANY VOID exited 0 for these three reds, e.g. a blind run with P == 0
    for red in ("forced-rebuild", "settled-form", "second-kernel"):
        assert dr.red_exit("VOID", red, _c(P=0, KT=1, TI=0)) == 4, red
        assert dr.red_exit("VOID", red, _c(A=0)) == 4, red  # a healthy shape that VOIDed elsewhere


def test_run_records_the_planted_flag_and_exits_a_red_through_its_cause():
    import inspect

    src = inspect.getsource(dr._run)
    assert '"planted": planted,' in src[src.index("record = {") :]
    assert 'return red_exit(verdict, red, {**counts, "planted": planted})' in src


# ---- driver v3.1 (reviewer #11481 findings 1 and 2): each red its OWN shape, and a live control --
# v4: v3's real N1/N3 counts (P 61; KT 489/490; TI 472/488) carried to T_IN 1 (not yet measured)
FORCED = {"A": 5, "B": 1, "P": 61, "KT": 62, "TI": 45, "planted": True}
SECOND = {"A": 5, "B": 1, "P": 61, "KT": 63, "TI": 61, "planted": True}


def test_forced_rebuild_and_second_kernel_are_told_apart_by_their_own_shape():
    assert dr.red_cause("forced-rebuild", FORCED) and dr.red_cause("second-kernel", SECOND)
    assert not dr.red_cause("second-kernel", FORCED)  # RED on 77cf494a85ad: the same inequality
    assert not dr.red_cause("forced-rebuild", SECOND)  # RED on 77cf494a85ad
    assert dr.red_exit("VOID", "second-kernel", FORCED) == 4
    assert dr.red_exit("VOID", "forced-rebuild", SECOND) == 4
    # N1: KT - 1 == 1 P with TI behind it; N3: TI == 1 P with KT - 1 ahead of it
    assert not dr.red_cause("forced-rebuild", {**FORCED, "KT": 63})
    assert not dr.red_cause("second-kernel", {**SECOND, "TI": 60})


def test_no_planted_red_exits_zero_on_a_dead_known_positive_or_a_bad_planted_b():
    shapes = {
        "wire-cut": _c(KT=1),
        "over-count": _c(KT=21),
        "forced-rebuild": FORCED,
        "settled-form": _c(KT=651, TI=65),
        "second-kernel": SECOND,
    }
    assert set(shapes) == set(dr.D14_REDS)
    for red, shape in shapes.items():
        assert dr.red_cause(red, shape), red
        assert not dr.red_cause(red, {**shape, "A": 0}), red  # RED on 77cf494a85ad
        assert not dr.red_cause(red, {**shape, "B": 2}), red  # RED on 77cf494a85ad
        assert not dr.red_cause(red, {k: v for k, v in shape.items() if k != "A"}), red
        for verdict in dr.D14_REDS[red]:
            assert dr.red_exit(verdict, red, {**shape, "A": 0}) == 4, red


# ---- driver v4 (C+D 2026-12-10): the head pin, the same-pool check, the scope sentence ----------
def test_main_voids_a_counted_run_whose_tree_head_is_not_expect_head_before_any_tick():
    import inspect

    src = inspect.getsource(dr.main)
    i = src.index('if a.expect_head and header["head"] != a.expect_head:')
    assert i < src.index("return _run(")  # refused before the brain is built
    assert "raise Void(" in src[i : i + 200]


def test_the_record_carries_the_scope_sentence_and_the_same_pool_reading():
    import inspect

    src = inspect.getsource(dr._run)
    assert '"scope": SCOPE,' in src and '"same_pool": same_pool,' in src
    assert "kernel-reach clause only" in dr.SCOPE and "NOT MEASURED" in dr.SCOPE
