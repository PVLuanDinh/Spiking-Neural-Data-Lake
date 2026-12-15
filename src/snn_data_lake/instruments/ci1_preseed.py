# distinct-from: run_selfchecks.py -- runs every module's __main__ self-check; this runs CI1's pre-seed calibration cases (CALIBRATION-EXPECTED s2) as planted tests and prints one anchored line per case
# distinct-from: faculties/recursive_tom.py -- T082's per-seed belief-vs-control accuracy check; this maps calibration case ids to planted tests (no model, no accuracy)
"""CI1's pre-seed case harness (CALIBRATION-EXPECTED s1-s2; CI1 PREREG v6, frozen sha256 1ee6d48e...d408).

ONE table maps each pre-seed case and red tag to the planted test that proves it on a constructed input, before data.
`--run` executes those tests through pytest (JUnit XML), so every plant goes through the real driver/ledger/eval path
and a wrong tag fails `pytest.raises(match=tag)`. Output, anchored full lines only:

    OK <case> <tag>                 the planted test passed (its red fired with its own tag, or its clean twin held)
    FAIL <case> <tag> <status>      it failed, errored or was skipped
    OWED <case> <what>              a case with no planted test yet (blocks the summary)
    CI1-PRESEED SUMMARY OK|NOT-READY ok=N fail=F owed=W expect_ok=E

The expected OK count (s1: fixed before seed 1) is len(TABLE). Cases that read process memory (2.15, 2.18, 2.20) or
need arm results (2.5-2.12, s3, s4) are not here: they run as their own processes on the calibration lock turn.
"""

import ast
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

TESTS = Path(__file__).resolve().parents[3] / "tests"

# (case, tag, "file::test") -- one row per planted proof; a parametrized test runs all its ids under one row
TABLE = (
    ("2.1", "EAR-OFF+R-PERSIST", "test_ci1_driver.py::test_planted_red_brain_header"),
    ("2.2", "R-PERSIST(i)", "test_ci1_driver.py::test_2_2_i_an_explicit_persist_false_reds"),
    (
        "2.2",
        "R-PERSIST(ii)",
        "test_ci1_driver.py::test_2_2_ii_persist_unset_under_nord_persist_0_reds",
    ),
    (
        "2.2",
        "PERSIST(iii)",
        "test_ci1_driver.py::test_2_2_iii_explicit_persist_wins_over_nord_persist_0_and_e_default_hydrates",
    ),
    (
        "2.3",
        "R-D1",
        "test_ci1_driver.py::test_planted_red_r_d1_the_test_split_path_is_refused_before_open",
    ),
    ("2.3", "R-T1", "test_ci1_driver.py::test_planted_red_r_t1_a_task_restricted_eval_set"),
    (
        "2.3",
        "R-S1",
        "test_ci1_driver.py::test_planted_red_r_s1_a_printed_l_that_is_not_the_built_size",
    ),
    ("2.3", "LT0+LT1", "test_ci1_driver.py::test_planted_red_a_label_fit_front_end_is_refused"),
    (
        "2.3",
        "LT3",
        "test_ci1_driver.py::test_planted_red_lt3_a_future_class_recording_in_the_front_end_fit",
    ),
    ("2.3", "R-IN-K1", "test_ci1_driver.py::test_planted_red_r_in_k1_a_skipped_chain_break"),
    (
        "2.3",
        "R-IN-K2",
        "test_ci1_eval.py::test_planted_red_an_eval_through_observe_changes_the_buffer",
    ),
    (
        "2.3",
        "R-L1+R-L2",
        "test_ci1_ledger.py::test_red_l1_l2_a_past_class_recording_reds_input_refit_and_buffer",
    ),
    (
        "2.3",
        "R-L4",
        "test_ci1_ledger.py::test_r_replay_of_a_past_class_is_exempt_and_a_non_r_replay_is_red",
    ),
    (
        "2.3",
        "SCORER",
        "test_ci1_eval.py::test_scorer_red_a_narrow_beta_scores_all_20_classes_without_a_column_shift",
    ),
    (
        "2.3",
        "SUBST",
        "test_ci1_driver.py::test_planted_red_a_substituted_frame_is_caught_at_site_i",
    ),
    ("2.3", "REFUSED", "test_ci1_driver.py::test_planted_red_a_refused_observe_voids_the_task"),
    ("2.4", "R-L1-clean", "test_ci1_ledger.py::test_a_clean_task_has_no_violations"),
    (
        "2.11",
        "VOID-train",
        "test_ci1_driver.py::test_planted_red_an_uncounted_train_tick_voids_the_train_reach",
    ),
    (
        "2.11",
        "VOID-eval",
        "test_ci1_driver.py::test_planted_red_an_uncounted_kernel_tick_voids_the_task",
    ),
    (
        "2.11",
        "VOID-B",
        "test_ci1_driver.py::test_planted_red_a_blind_tick_counter_voids_via_probe_b",
    ),
    (
        "2.11",
        "B-once",
        "test_ci1_driver.py::test_probe_b_counts_once_and_the_counter_releases_its_tool_id",
    ),
    ("2.13", "R-L5", "test_ci1_census.py::test_a_planted_reader_reds_the_census"),
    ("2.13", "R-L5-removed", "test_ci1_census.py::test_a_removed_reader_reds_the_census"),
    ("2.13", "CENSUS", "test_ci1_census.py::test_the_census_holds_on_this_tree"),
    ("2.13", "STORE-AUDIT", "test_ci1_store_audit.py::test_the_census_on_a_ticking_ci1_brain"),
    ("2.14", "PRESIZE-a", "test_ci0_presize.py::test_presize_gives_exactly_L_seeded_units"),
    ("2.14", "PRESIZE-c", "test_ci0_presize.py::test_presize_zero_is_the_default_engine"),
    ("2.14", "PRESIZE-d", "test_ci0_presize.py::test_planted_dead_draw_is_reported"),
    ("2.14", "PRESIZE-e", "test_ci0_presize.py::test_presize_waits_for_enough_rows"),
    (
        "2.14",
        "BUF+COLS",
        "test_ci1_driver.py::test_2_14_presized_controls_buffer_and_columns_after_the_task_2_reopen",
    ),
    ("2.14", "R-PRUNE", "test_ci1_driver.py::test_planted_red_r_prune_an_event_with_prune_off"),
    (
        "2.14",
        "PRUNE-ON",
        "test_ci1_driver.py::test_2_14_b_a_prune_on_control_holds_fewer_than_l_units",
    ),
    (
        "2.14",
        "R-6b",
        "test_ci1_driver.py::test_planted_red_r_6b_an_unscoped_refit_on_a_scoped_head",
    ),
    ("2.14", "R-P9", "test_ci1_driver.py::test_planted_red_r_p9_a_frozen_head_on_p_naive"),
    (
        "2.5",
        "E_LEAK",
        "test_ci1_driver.py::test_2_5_e_leak_presents_rs_store_as_live_and_the_ledger_sees_it",
    ),
    (
        "2.6",
        "LT2-plant-blind",
        "test_ci1_driver.py::test_2_6_lt2_label_fit_p_plant_cannot_move_the_grower",
    ),
    (
        "2.6",
        "LT2-exact-red",
        "test_ci1_driver.py::test_2_6_lt2_exact_check_reds_on_a_planted_future_category",
    ),
    (
        "2.6",
        "LT2-online-drift",
        "test_ci1_driver.py::test_2_6_the_online_readout_moves_a_never_seen_column",
    ),
    (
        "2.6",
        "LT2-band-bonferroni",
        "test_ci1_driver.py::test_2_6_lt2_band_is_bonferroni_over_every_pair_and_excludes_unseen_class_wins",
    ),
    (
        "2.6",
        "LT2-stream-leak",
        "test_ci1_driver.py::test_2_6_lt2_stream_leak_plant_moves_a_future_column",
    ),
    (
        "2.6",
        "LT2-exact-across-reopens",
        "test_ci1_driver.py::test_2_6_lt2_exact_check_still_names_a_task_2_leak_after_two_reopens",
    ),
    (
        "2.6",
        "UNSEEN-WINS",
        "test_ci1_driver.py::test_unseen_wins_split_future_recordings_from_the_rest",
    ),
    ("0a", "J", "test_ci1_driver.py::test_j_offline_ceiling_fits_every_task_at_once"),
    (
        "3.5",
        "R-P1",
        "test_ci1_driver.py::test_plant_3_5_r_p1_dropping_the_growth_records_loses_old_classes",
    ),
    (
        "3.5",
        "R-P1-refuse",
        "test_ci1_driver.py::test_plant_3_5_refuses_a_home_with_no_growth_record",
    ),
    (
        "2.16",
        "R-FEAT",
        "test_ci1_eval.py::test_2_16_the_wake_grower_input_is_byte_equal_to_the_eval_input",
    ),
    (
        "2.17",
        "NO-RESET",
        "test_ci1_driver.py::test_planted_red_2_17_a_reset_between_eval_recordings_voids",
    ),
    (
        "2.19",
        "EVAL-NO-OBSERVE",
        "test_ci1_eval.py::test_eval_scores_without_touching_training_state",
    ),
    (
        "2.19",
        "EVAL-WRITES",
        "test_ci1_driver.py::test_planted_red_2_19_an_eval_that_writes_into_the_cell_home",
    ),
)

# cases with no planted proof yet: each blocks the summary until it moves into TABLE (or is ruled out in the A-section)
OWED = ()


def _test_names(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}


def check_table():
    """Every row names an existing test function, and no row repeats (the s1 count is len(TABLE))."""
    names = {}
    for _case, _tag, node in TABLE:
        f, fn = node.split("::")
        names.setdefault(f, _test_names(TESTS / f))
        if fn not in names[f]:
            raise ValueError(f"TABLE row names a missing test: {node}")
    if len({n for *_x, n in TABLE}) != len(TABLE):
        raise ValueError("TABLE repeats a test row")
    return len(TABLE)


def _outcomes(xml_path):
    """{file::test (parametrize suffix stripped): [status, ...]} from JUnit XML."""
    out = {}
    for tc in ET.parse(xml_path).getroot().iter("testcase"):
        f = tc.get("classname", "").split(".")[-1] + ".py"
        fn = tc.get("name", "").split("[")[0]
        bad = [c.tag for c in tc if c.tag in ("failure", "error", "skipped")]
        out.setdefault(f"{f}::{fn}", []).append(bad[0] if bad else "passed")
    return out


def run(workers=8):
    expect = check_table()
    with tempfile.TemporaryDirectory() as d:
        xml = os.path.join(d, "preseed.xml")
        nodes = sorted(
            {str(TESTS / n.split("::")[0]) + "::" + n.split("::")[1] for *_x, n in TABLE}
        )
        cmd = [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
            "--no-cov",
            "-n",
            str(workers),
            f"--junitxml={xml}",
            *nodes,
        ]
        subprocess.run(cmd, cwd=TESTS.parent, check=False)  # noqa: S603 - our interpreter, our tests
        got = _outcomes(xml)
    ok = fail = 0
    for case, tag, node in TABLE:
        st = got.get(node, ["missing"])
        if all(s == "passed" for s in st):
            ok += 1
            print(f"OK {case} {tag}")
        else:
            fail += 1
            print(f"FAIL {case} {tag} {','.join(st)}")
    for case, what in OWED:
        print(f"OWED {case} {what}")
    verdict = "OK" if fail == 0 and not OWED and ok == expect else "NOT-READY"
    print(f"CI1-PRESEED SUMMARY {verdict} ok={ok} fail={fail} owed={len(OWED)} expect_ok={expect}")
    return 0 if verdict == "OK" else 1


def main() -> int:
    """Self-check (no pytest run): the table is closed over existing tests, and OWED rows are disclosed."""
    n = check_table()
    print(
        f"ci1_preseed: {n} pre-seed rows name existing planted tests; {len(OWED)} OWED rows block the summary"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(run() if "--run" in sys.argv else main())
