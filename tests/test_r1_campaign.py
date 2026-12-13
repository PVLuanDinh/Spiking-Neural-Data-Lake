"""specs/022 T102 (R1): the campaign apparatus (r1-bounded-recall.md A2, A4) -- the generator
and fixture fixes the real brain needed (DRAFT R1-CAMP-A1/A2), then the campaign driver's arms,
controls and aggregation. Brains run in a tmp NORD_HOME; nothing here reads a confirmatory or
reserve seed."""

import importlib
import os
import sys

import pytest

from snn_data_lake.instruments import recall_audit as ra

sys.path.insert(0, os.path.dirname(__file__))
from r1_c8_fixture import TEACH_TARGETS, distractor_events, legacy_teach_records  # noqa: E402

TINY = dict(n_auto=240, boots=3, n_filler=40, filler_bytes=64, capacity=64, counts=ra.TINY_COUNTS)
DEV = 14000  # exposed dev seed (2.8)


def _wl(seed=DEV):
    return ra.make_workload(seed, teach=legacy_teach_records(), learner=distractor_events(), **TINY)


@pytest.fixture
def H(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    from snn_data_lake.substrate import home

    return importlib.reload(home)


def _write(H, wl):
    for r in wl.records:
        if r.episode is None:
            H._log().append(r.blob)
        else:
            H.save_episode(r.episode)


@pytest.mark.parametrize("seed", [DEV, DEV + 1, DEV + 2])
def test_camp_a1_the_learner_journal_keeps_its_chronology_in_the_stream(seed):
    rows = [r.episode for r in _wl(seed).records if r.label in ("teach", "learner")]
    order = [(int(e["session"]), int(e["seq"])) for e in rows]
    assert order == sorted(order) and len(order) == len(legacy_teach_records()) + len(
        distractor_events()
    )


def test_camp_a1_red_a_scattered_journal_closes_the_r2_writer(H):
    """The red the fix answers: the same records with two teach rows swapped refuse at boot."""
    from snn_data_lake.substrate.learner_events import KIND_SPECS, scan_learner_events

    t = legacy_teach_records()
    for e in [t[1], t[0], *t[2:]]:
        assert H.save_episode(e)
    *_rest, receipt = scan_learner_events(tuple(KIND_SPECS), strict=True, return_receipt=True)
    import json

    assert json.loads(receipt)["complete"] is False


def test_camp_a2_an_intact_workload_boots_with_a_session_and_no_r2_fault(H):
    """A2's INTACT arm through the real consumer: no critical refusal, writer open, session
    installed, the teach targets are the live learner's labels (all nine, in its order), and the
    window equals the oracle's. Since R1-CAMP-A2 the legacy rows APPLY at boot (they teach the
    learner): a change in the intact arm's state, not only its labels."""
    from snn_data_lake.engine.brain import make_brain

    wl = _wl()
    _write(H, wl)
    b = make_brain(seed=0, persist=True)
    try:
        assert b._r2_fault is None and b._session is not None
        assert list(TEACH_TARGETS) == list(b.brain._ixn.responses)
        assert b._episode_consolidator.capacity == TINY["capacity"]
        assert b._episode_window == ra.Oracle(wl.records).expected_window(TINY["capacity"])
    finally:
        b.close()


def test_camp_a2_the_unknown_target_row_is_its_own_refusal_arm(H):
    """Reviewer B: the finding kept. Admission passes the row; the boot refuses it: R2 fault, closed
    writer, no session, and its exact cue is a MISS through the real consumer."""
    from r1_c8_fixture import unknown_target_teach_records

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import learner_events as LE

    (row,) = unknown_target_teach_records()
    assert LE._refusal(LE._upcast(row), LE.KIND_SPECS["teach"], False) is None
    assert H.save_episode(row)
    b = make_brain(seed=0, persist=True)
    try:
        assert b._r2_fault is not None and "unknown target" in b._r2_fault["cause"]
        assert b._session is None
        assert b.recall_episode_durable(dict(row), min_conf=1.0)["source"] == "miss"
    finally:
        b.close()


# ---- the campaign driver -----------------------------------------------------------------------
from snn_data_lake.instruments import r1_campaign as rc  # noqa: E402

#: R1-CAMP-A3 (reviewer A): seed 14000 at W_C, recorded after A1/A2 (fixture sha below)
W_C_14000 = "5f6c195d0cea6e25aca5867d64c2c895e82001ae60c817dd966bcf4381c6d65e"


def test_camp_a3_w_c_yields_every_registered_class_count_and_its_pinned_digest():
    from collections import Counter

    wl = rc.workload(DEV)
    assert Counter(c.cls for c in wl.cues) == Counter(ra.DEFAULT_COUNTS)
    o = ra.Oracle(wl.records)
    formed = sum(1 for r in wl.records if r.label == "auto")
    assert formed == 4000  # 3,978 per-boot + 20 None-trap + 2 collision
    assert len(o.recallable()) == 4000 - ra.N_CROSS_BOOT_DUPS  # the duplicates collapse
    assert ra.workload_digest(wl) == W_C_14000


@pytest.mark.parametrize(
    "seeds",
    [[14100], [14108], [14300], [14000, 14100], [13999], [15000], [14000, 14000], []],
)
def test_admission_refuses_held_mixed_outside_and_malformed_blocks(seeds):
    with pytest.raises(rc.CampaignRefused):
        rc.admit(seeds)


def test_admission_runs_exposed_seeds_and_a_held_block_only_with_a_release():
    assert rc.admit([14000, 14200, 14903]) == "exposed"
    assert rc.admit(list(rc.CONFIRMATORY), release={"campaign_done": "x"}) == "held"


@pytest.fixture(scope="module")
def tiny_seed(tmp_path_factory):
    """One whole TINY-shape seed through every arm and the new-process re-ask (dev seed 14000)."""
    home_dir = tmp_path_factory.mktemp("r1home")
    old = os.environ.get("NORD_HOME")
    os.environ["NORD_HOME"] = str(home_dir)
    try:
        from snn_data_lake.substrate import home

        importlib.reload(home)
        yield rc.run_seed(DEV, shape=TINY, log=lambda *_: None)
    finally:
        if old is None:
            os.environ.pop("NORD_HOME", None)
        else:
            os.environ["NORD_HOME"] = old


def test_a_tiny_seed_reads_b1_b2_b5_and_a_clean_restore(tiny_seed):
    r = tiny_seed
    assert r["kind"] == "exposed" and r["session"] is not None
    assert r["restore"]["ok"] and r["restore"]["expected"] == TINY["capacity"]
    assert r["B1"] and r["B1_incumbent"] and r["B2"] and r["B5"] and r["B5_window"]
    for arm in ("incumbent", "scan_only", "successor", "successor_deep"):
        t = r["tables"][f"{arm}@1.0"]
        assert sum(v["L"] for v in t.values()) == 0 and sum(v["F"] for v in t.values()) == 0, arm
    # the neuters attribute: with the deep scan gone the nonresident classes are lost
    nd = r["tables"]["neuter_deep@1.0"]
    assert nd["C3"]["L"] == nd["C3"]["n"]


def _rows(r, arm):
    return list(r["rows"][(arm, 1.0)])


def _required(r):
    return rc.deep_required(None, _rows(r, "neuter_deep"))


def test_red_a_successor_refusing_a_present_c7_cue_fails_b1_but_not_inside_a_fault_arm(tiny_seed):
    wl = rc.workload(DEV, TINY)
    o = ra.Oracle(wl.records)
    rows = _rows(tiny_seed, "successor")
    i = next(k for k, x in enumerate(rows) if x.cue.cls == "C7")
    rows[i] = ra.Row(rows[i].cue, "REFUSED", "deep", 0.0, None)
    ok, t = rc.b1(o, rows, _required(tiny_seed))
    assert not ok and t["C7"]["L"] == 1
    ok_faulted, _ = rc.b1(o, rows, _required(tiny_seed), faulted=True)
    assert ok_faulted


def test_red_a_planted_working_tier_false_leaves_b1_on_deep_answers_unchanged(tiny_seed):
    wl = rc.workload(DEV, TINY)
    o = ra.Oracle(wl.records)
    rows = _rows(tiny_seed, "successor")
    i = next(k for k, x in enumerate(rows) if x.tier == "working")
    rows[i] = ra.Row(rows[i].cue, "FALSE", "working", 0.0, None)
    assert rc.b1(o, rows, _required(tiny_seed))[
        0
    ]  # D-a: an incumbent finding, not a successor null
    assert sum(v["F"] for v in ra.tally(o, rows).values()) == 1  # but the chain table shows it


def test_red_b2_a_different_member_of_the_match_set_fails(tiny_seed):
    succ = _rows(tiny_seed, "successor_deep")
    scan = _rows(tiny_seed, "scan_only")
    i = next(k for k, x in enumerate(succ) if x.cue.cls == "C5")
    j = next(k for k, x in enumerate(succ) if k != i and x.episode and x.episode != succ[i].episode)
    succ[i] = ra.Row(succ[i].cue, succ[i].outcome, succ[i].tier, 0.0, succ[j].episode)
    ok, bad = rc.b2(succ, scan)
    assert not ok and bad == [i]


def test_red_b5_a_child_answer_that_differs_fails(tiny_seed):
    rows = _rows(tiny_seed, "incumbent")
    other = list(rows)
    other[0] = ra.Row(
        rows[0].cue, None, "deep" if rows[0].tier != "deep" else "window", 0.0, rows[0].episode
    )
    assert rc.b5(rows, rows)[0] and not rc.b5(rows, other)[0]


def test_red_the_restore_census_flags_a_boot_whose_lake_read_raised(H, monkeypatch):
    from snn_data_lake.engine.brain import make_brain

    wl = rc.workload(DEV, TINY)
    rc.materialize(wl)
    o = ra.Oracle(wl.records)

    def boom(*a, **k):
        raise OSError("planted boot read failure")

    monkeypatch.setattr(H, "load_episodes", boom)
    b = make_brain(seed=0, persist=True)
    try:
        c = rc.restore_census(b, o, TINY["capacity"])
    finally:
        b.close()
    assert c["restored"] == 0 and c["expected"] == TINY["capacity"] and not c["ok"]


def test_camp_a1_a_seed_that_boots_refused_is_void_and_never_scored(H, monkeypatch):
    from r1_c8_fixture import unknown_target_teach_records

    assert H.save_episode(unknown_target_teach_records()[0])  # the lake now boots refused
    monkeypatch.setattr(rc, "materialize", lambda wl: "planted")
    monkeypatch.setattr(ra, "i2_check", lambda *a, **k: True)
    with pytest.raises(rc.SeedVoid):
        rc.run_seed(DEV, shape=TINY, new_process=False, log=lambda *_: None)


# ---- B3 / B4 / B5w -----------------------------------------------------------------------------
@pytest.fixture
def tiny_lake(H):
    wl = rc.workload(DEV, TINY)
    rc.materialize(wl)
    return os.environ["NORD_HOME"], wl, ra.Oracle(wl.records)


def test_b3_rebuild_equal_planted_row_and_append_move_it_compaction_logically_equal(tiny_lake):
    ok, det = rc.b3(tiny_lake[0])
    assert ok, det


def test_b4_every_fault_answers_verified_or_refuses_and_the_tracker_is_found(tiny_lake):
    ok, out = rc.b4(*tiny_lake)
    assert ok, {k: v for k, v in out.items() if not v["ok"]}
    assert out["lake_appended_behind"]["tracked"] is True


def test_red_b4_an_index_whose_tail_fold_is_disabled_loses_the_tracker(tiny_lake, monkeypatch):
    from snn_data_lake.substrate.episode_index import EpisodeIndex

    real = EpisodeIndex.sync
    state = {"synced": set()}

    def once(self):  # folds once per index file, never again: the S3 red
        if self._path in state["synced"]:
            return 0
        state["synced"].add(self._path)
        return real(self)

    monkeypatch.setattr(EpisodeIndex, "sync", once)
    ok, out = rc.b4(*tiny_lake, faults=("lake_appended_behind",))
    assert not ok and out["lake_appended_behind"]["tracked"] is False


def test_red_b4_a_miss_on_a_damaged_index_fails_where_a_refusal_passes(tiny_lake, monkeypatch):
    from snn_data_lake.substrate.episode_index import EpisodeIndex

    monkeypatch.setattr(
        EpisodeIndex,
        "recall",
        lambda self, cue: {"episode": {}, "confidence": 0.0, "source": "miss"},
    )
    assert not rc.b4(*tiny_lake, faults=("index_garbled",))[0]
    monkeypatch.setattr(
        EpisodeIndex,
        "recall",
        lambda self, cue: {"episode": {}, "confidence": 0.0, "source": "refused", "reason": "x"},
    )
    assert rc.b4(*tiny_lake, faults=("index_garbled",))[0]


def test_b5w_two_boots_keep_the_window_equal_to_the_lake_read_in_a_new_process(H):
    ok, rows = rc.b5w()
    assert ok, rows
    assert [r["lake"] for r in rows] == [10, 20]  # 1.4 (d)'s schedule with F2 and F3 in place


def test_red_b5w_a_window_that_over_counts_fails(H, monkeypatch):
    from snn_data_lake.engine.brain import Brain

    real = Brain.tick

    def doubling(self):  # the F2-reverted shape: an append the lake did not take
        out = real(self)
        if self._episode_window and len(self._episode_window) % 7 == 3:
            self._episode_window.append(dict(self._episode_window[-1]))
        return out

    monkeypatch.setattr(Brain, "tick", doubling)
    ok, rows = rc.b5w()
    assert not ok


def test_the_new_process_lake_reader_stops_at_a_torn_frame(H):
    wl = rc.workload(DEV, TINY)
    rc.materialize(wl)
    lake = os.path.join(os.environ["NORD_HOME"], rc.LAKE_FILE)
    before = rc._read_lake_window(lake, 64)
    with open(lake, "ab") as f:
        f.write(b"\x64\x00\x00\x00\x04torn")
    assert rc._read_lake_window(lake, 64) == before
    assert before == ra.Oracle(wl.records).expected_window(64)


# ---- B6 / B7: the cost driver at a smoke shape (W_cost_smoke: a harness check, NOT a measurement)
SMOKE = dict(TINY, counts=rc.COST_COUNTS)


class _Usage:
    def __init__(self, free):
        self.free = free


def test_preflight_refuses_the_wrong_drive_and_too_little_room_and_accepts_room(tmp_path):
    with pytest.raises(rc.CampaignRefused, match="not D:"):
        rc.preflight(str(tmp_path))  # this host has no D: drive: the L3 red
    with pytest.raises(rc.CampaignRefused, match="free"):
        rc.preflight(str(tmp_path), drive=None, usage=lambda p: _Usage(rc.MIN_FREE - 1))
    assert rc.preflight(str(tmp_path), drive=None, usage=lambda p: _Usage(rc.MIN_FREE))


def test_the_bulk_writer_is_byte_identical_to_save_episode_framing(H, tmp_path, monkeypatch):
    wl = rc.workload(DEV, TINY)
    one = rc.materialize(wl)
    other = tmp_path / "bulk"
    other.mkdir()
    monkeypatch.setenv("NORD_HOME", str(other))
    importlib.reload(H)
    assert rc.materialize_bulk(wl) == one


@pytest.fixture
def smoke_lake(H):
    wl = rc.workload(DEV, SMOKE)
    rc.materialize_bulk(wl)
    return os.environ["NORD_HOME"], wl, ra.Oracle(wl.records)


def test_a_smoke_cost_arm_reads_every_b6_term_and_leaves_scale_missing(smoke_lake):
    r = rc.cost_arm(*smoke_lake, rounds=1, sample=5, witness=lambda: 1.0)
    assert len(r["incumbent_s"]) == len(r["successor_s"]) == len(rc.cost_cues(smoke_lake[1]))
    assert r["witness"]["verdict"] == "OK" and r["witness"]["attempts"] == 1
    ok, det = rc.b6(r)
    assert det["scale_bar"] is None and not ok  # a missing W_live reading is never a pass


def test_red_b7_a_drifting_witness_voids_then_halts_and_one_void_is_retried(smoke_lake):
    seq = iter([1.0, 3.0, 1.0, 3.0])
    with pytest.raises(rc.ControlFailed, match="second VOID"):
        rc.cost_arm(*smoke_lake, rounds=1, sample=1, witness=lambda: next(seq))
    seq2 = iter([1.0, 3.0, 1.0, 1.0])
    r = rc.cost_arm(*smoke_lake, rounds=1, sample=1, witness=lambda: next(seq2))
    assert r["witness"]["attempts"] == 2


def test_red_cost_invalid_wrong_successor_answers_are_never_timed(smoke_lake, tmp_path):
    # the child is a new process, so the planted fault rides a sitecustomize on its path
    plant = tmp_path / "plant"
    plant.mkdir()
    (plant / "sitecustomize.py").write_text(
        "from snn_data_lake.substrate import episode_index as E\n"
        "E.EpisodeIndex.recall = lambda self, cue: {'episode': {}, 'confidence': 0.0, "
        "'source': 'miss'}\n"
    )
    old = os.environ.get("PYTHONPATH", "")
    os.environ["PYTHONPATH"] = os.pathsep.join(p for p in (str(plant), old) if p)
    try:
        with pytest.raises(rc.CostInvalid):
            rc.cost_arm(*smoke_lake, rounds=1, sample=1, witness=lambda: 1.0)
    finally:
        os.environ["PYTHONPATH"] = old


def _reading(suc=0.001, inc=0.5, peak=1000, rss=1000, n=1000, warm=0.1):
    return {
        "incumbent_s": [inc] * 20,
        "successor_s": [suc] * 20,
        "peaks": [peak],
        "rss_delta": rss,
        "recallable": n,
        "warm_open_s": warm,
        "cold_open_s": 3.0,
    }


@pytest.mark.parametrize(
    ("kw", "bar"),
    [
        (dict(suc=0.030, inc=1.0), "p95_bar"),
        (dict(suc=0.010, inc=0.05), "ratio_bar"),
        (dict(peak=(1 << 20) + 1), "peak_bar"),
        (dict(rss=2000 * 1025, n=2000), "ram_bar"),
        (dict(warm=1.5), "warm_open_bar"),
    ],
)
def test_red_b6_each_bar_fails_on_its_own_planted_reading(kw, bar):
    live = [_reading(), _reading()]
    assert rc.b6(_reading(), live)[0]
    ok, det = rc.b6(_reading(**kw), live)
    assert not ok and det[bar] is False


def test_red_b6_the_scale_bar_needs_two_live_seeds_within_twice_the_real_p95():
    assert not rc.b6(_reading(), [_reading(suc=0.0025), _reading()])[0]
    assert not rc.b6(_reading(), [_reading()])[0]  # one live seed is not two


def test_w_live_scales_both_counts_and_keeps_n_auto_divisible():
    s = rc.w_live_shape(3.32e9, 513.1e6)
    assert s["n_auto"] % s["boots"] == 0 and s["n_filler"] > rc.W_REAL["n_filler"] * 6


def test_decide_adopts_only_on_every_bar_every_seed_and_names_what_failed():
    good = {s: dict.fromkeys(rc.BARS, True) for s in rc.CONFIRMATORY}
    assert rc.decide(good, reds_fired=True, panel_clear=True) == {"decision": "ADOPT"}
    seven = {s: v for s, v in good.items() if s != rc.CONFIRMATORY[-1]}
    assert rc.decide(seven, reds_fired=True, panel_clear=True)["decision"] == "BLOCKED"
    unread = {**good, rc.CONFIRMATORY[1]: dict(good[rc.CONFIRMATORY[1]], B6=None)}
    assert rc.decide(unread, reds_fired=True, panel_clear=True)["decision"] == "BLOCKED"
    fail = {**good, rc.CONFIRMATORY[2]: dict(good[rc.CONFIRMATORY[2]], B4=False)}
    got = rc.decide(fail, reds_fired=True, panel_clear=True)
    assert got == {"decision": "KEEP", "failed": {"B4": [rc.CONFIRMATORY[2]]}}


def test_run_seeds_writes_a_report_with_every_correctness_bar_and_cost_refuses_off_d(tmp_path):
    import json

    out = tmp_path / "r1.json"
    bars = rc.run_seeds([DEV], str(out), parent=str(tmp_path), shape=TINY, log=lambda *_: None)
    got = bars[DEV]
    assert all(got[b] is True for b in ("B1", "B2", "B3", "B4", "B5", "B5w")) and got["B6"] is None
    assert json.loads(out.read_text())["seeds"][str(DEV)]["restore"]["ok"]
    with pytest.raises(rc.CampaignRefused, match="not D:"):
        rc.run_seeds(
            [DEV], str(out), parent=str(tmp_path), shape=TINY, cost=True, log=lambda *_: None
        )
    with pytest.raises(rc.CampaignRefused):
        rc.run_seeds([14100], str(out), parent=str(tmp_path), shape=TINY, log=lambda *_: None)


def _planted_duplicates(H, monkeypatch, f2_reverted, boot1=10):
    """D-c: "the F2 red needs duplicates by construction". On main, F3 neutered is not enough:
    boot 2's episodes differ from boot 1's in content (measured 2026-12-05: 10 then 20 lake
    records with the session slot stripped), so 1.4 (d)'s byte-identical re-formation no longer
    happens by itself. The construction: every autobiographical write after boot 1's ten is
    REFUSED as the lake refuses a duplicate (nothing written, False returned); F2 reverted returns
    True for it anyway. Learner events pass untouched."""
    real, n = H.save_episode, {"auto": 0}

    def save(ep, path=None):
        if not H.is_autobiographical_episode(ep):
            return real(ep, path)
        n["auto"] += 1
        if n["auto"] <= boot1:
            return real(ep, path)
        return bool(f2_reverted)

    monkeypatch.setattr(H, "save_episode", save)


def test_red_dc_b5w_with_planted_duplicates_and_f2_reverted_over_counts_and_fails(H, monkeypatch):
    _planted_duplicates(H, monkeypatch, f2_reverted=True)
    ok, rows = rc.b5w()
    assert (
        not ok and rows[1]["window"] > rows[1]["lake"] == 10
    )  # 20 window entries, 10 lake records


def test_dc_b5w_with_planted_duplicates_and_f2_fixed_passes_so_f2_owns_its_red(H, monkeypatch):
    _planted_duplicates(H, monkeypatch, f2_reverted=False)
    ok, rows = rc.b5w()
    assert ok and [r["lake"] for r in rows] == [10, 10]


def _replayed_content(H, monkeypatch, f3_neutered, boot1=10, f2_reverted=False):
    """R1-CAMP-A5's F3 construction: boot 2's autobiographical writes carry boot 1's CONTENT, in
    order (the 1.4 (d) re-formation, planted because main no longer forms it by itself); F3
    neutered drops the session slot first. The window gets the same dict (the brain appends a copy
    of what it saved), so window and lake stay comparable."""
    real, seen = H.save_episode, []

    def save(ep, path=None):
        if not H.is_autobiographical_episode(ep):
            return real(ep, path)
        if len(seen) < boot1:
            seen.append({k: v for k, v in ep.items() if k != "session"})
        else:
            session = ep.get("session")
            ep.clear()
            ep.update(seen[(len(seen) - boot1) % boot1])
            seen.append(dict(ep))
            if session is not None and not f3_neutered:
                ep["session"] = session
        if f3_neutered:
            ep.pop("session", None)
        saved = real(ep, path)  # the real lake decides; F2 reverted reports True regardless
        return True if f2_reverted else saved

    monkeypatch.setattr(H, "save_episode", save)


def test_main_no_longer_re_forms_boot_ones_episodes_so_f3_neutered_alone_collapses_nothing(
    H, monkeypatch
):
    """The measured premise of R1-CAMP-A5: with the session slot stripped, boot 2 still adds ten
    distinct records (1.4 (d)'s byte-identical re-formation does not happen on main)."""
    real = H.save_episode

    def strip(ep, path=None):
        if H.is_autobiographical_episode(ep):
            ep.pop("session", None)
        return real(ep, path)

    monkeypatch.setattr(H, "save_episode", strip)
    _ok, rows = rc.b5w()
    assert [r["lake"] for r in rows] == [10, 20]


def test_red_f3_neutered_a_replayed_boot_collapses_into_boot_one(H, monkeypatch):
    _replayed_content(H, monkeypatch, f3_neutered=True)
    ok, rows = rc.b5w()
    assert [r["lake"] for r in rows] == [10, 10]  # the P4b loss F3 exists to prevent
    assert ok  # F2 is in place: the window did not over-count the refused duplicates


def test_red_dc_literal_replayed_boot_f3_neutered_real_f2_returning_true_fails_b5w(H, monkeypatch):
    """Reviewers A+B (A5 fold): D-c's literal case composed on the REAL lake. Boot 2 replays boot
    1's content, F3 is neutered, the real save runs and refuses the duplicates, and F2 reverted
    reports True anyway: the window over-counts the lake and B5w fails."""
    _replayed_content(H, monkeypatch, f3_neutered=True, f2_reverted=True)
    ok, rows = rc.b5w()
    assert not ok and rows[1]["lake"] == 10 and rows[1]["window"] > rows[1]["lake"]


def test_f3_on_a_replayed_boot_keeps_twenty_distinct_records(H, monkeypatch):
    _replayed_content(H, monkeypatch, f3_neutered=False)
    ok, rows = rc.b5w()
    assert ok and [r["lake"] for r in rows] == [10, 20]


def test_check_counts_passes_the_shape_and_refuses_a_short_table():
    wl = rc.workload(DEV, SMOKE)
    rc.check_counts(wl, SMOKE["counts"])
    with pytest.raises(rc.ControlFailed):
        rc.check_counts(wl, dict(SMOKE["counts"], C3=41))
