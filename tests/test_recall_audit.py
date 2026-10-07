"""specs/022 T102 (R1) -- the bounded-recall audit instrument's brain-free contract.

Each test is one of the pre-registration's constructed reds or positive controls
(specs/022-unified-brain-arc/evidence/r1-bounded-recall.md, 2.3, 2.7 I1/I3-I7 and 2.14).
No test here builds a Brain or touches a lake: the brain-touching arms run only from the
module's `--r1-audit` entry, in child processes under the shared live-home guard.
"""

import hashlib
import json
import os
import time

import pytest

from snn_data_lake.instruments import recall_audit as ra
from snn_data_lake.substrate import home as H

TINY = dict(n_auto=240, boots=3, n_filler=40, filler_bytes=64, capacity=16, counts=ra.TINY_COUNTS)


def _wl(seed=14200):
    return ra.make_workload(seed, **TINY)


def test_generator_is_deterministic_and_seed_sensitive():
    # I6: the same seed is the same record stream and cue list; another seed is not
    a, b, c = _wl(14200), _wl(14200), _wl(14201)
    assert ra.workload_digest(a) == ra.workload_digest(b)
    assert ra.workload_digest(a) != ra.workload_digest(c)


def test_oracle_dedups_on_stringified_slots():
    # pack_episode stringifies every value, so {"when": 5} and {"when": "5"} are ONE record
    recs = [
        ra.Record.auto({"who": "self", "when": 5}),
        ra.Record.auto({"who": "self", "when": "5"}),
    ]
    assert len(ra.Oracle(recs).distinct) == 1


def test_oracle_is_presence_checked_on_the_none_trap():
    # 1.4 (a): an episode LACKING `affect` never matches a cue naming affect="None"
    recs = [ra.Record.auto({"who": "self", "when": "u1"})]
    o = ra.Oracle(recs)
    assert o.match({"when": "u1", "affect": "None"}) == []
    assert o.match({"when": "u1"}) == [0]


def test_planted_wrong_episode_scores_false():
    # I1's red: a returned episode outside the cue's match set is FALSE, never VERIFIED
    wl = _wl()
    o = ra.Oracle(wl.records)
    cue = next(c for c in wl.cues if c.cls == "C3").cue
    right = o.distinct[o.match(cue)[0]].episode
    wrong = next(r.episode for r in o.distinct if r.episode != right and r.label == "auto")
    assert o.score(cue, {"source": "lake", "episode": right}) == "VERIFIED"
    assert o.score(cue, {"source": "lake", "episode": wrong}) == "FALSE"


def test_every_result_shape_has_an_outcome():
    # Codex b3 #1: the outcome set is complete -- refusal and error are outcomes, not gaps
    o = ra.Oracle([ra.Record.auto({"who": "self", "when": "1"})])
    cue = {"when": "1"}
    assert o.score(cue, {"source": "refused", "reason": "x"}) == "REFUSED"
    assert o.score(cue, {"source": "error", "error": "boom"}) == "ERROR"
    assert o.score(cue, None) == "ERROR"
    assert o.score(cue, {"episode": {"when": "1"}}) == "ERROR"  # no source = malformed
    assert o.score(cue, {"source": "miss", "episode": {}}) == "MISS"


def test_refusal_on_an_intact_workload_is_a_lost_record():
    # Codex b3 #1's red: a refused present C7 cue on an intact workload gives L = 1; the same
    # refusal inside a B4 faulted arm is the permitted alternative and is not counted lost
    wl = _wl()
    o = ra.Oracle(wl.records)
    c7 = [c for c in wl.cues if c.cls == "C7"]
    assert c7, "the workload must carry cross-boot duplicates"
    rows = [ra.Row(cue=c, outcome="VERIFIED", tier="deep") for c in c7]
    rows[0] = ra.Row(cue=c7[0], outcome="REFUSED", tier=None)
    assert ra.tally(o, rows)["C7"]["L"] == 1
    assert ra.tally(o, rows, faulted=True)["C7"]["L"] == 0


def test_absent_classes_are_absent_and_present_classes_present():
    wl = _wl()
    o = ra.Oracle(wl.records)
    for c in wl.cues:
        n = len(o.match(c.cue))
        if c.cls in ra.ABSENT_CLASSES:
            assert n == 0, (c.cls, c.cue)
        else:
            assert n >= 1, (c.cls, c.cue)
        if c.cls == "C5":
            assert n >= 2 and "when" not in c.cue
    assert {c.cls for c in wl.cues} >= {"C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"}


def test_resident_classes_sit_in_the_expected_window_and_nonresident_ones_do_not():
    wl = _wl()
    o = ra.Oracle(wl.records)
    window = {ra.episode_key(e) for e in o.expected_window(wl.capacity)}
    for c in wl.cues:
        if c.cls == "C1":
            assert ra.episode_key(c.cue) in window
        if c.cls == "C3":
            assert ra.episode_key(c.cue) not in window


def test_scope_assertion_refuses_a_disagreeing_predicate():
    # 2.3: the generator's own recallability label must equal the imported predicate; a teach
    # record is the positive case (labelled non-recallable)
    o = ra.Oracle(_wl().records)
    with pytest.raises(ra.ScopeMismatch):
        o.assert_scope(lambda ep: True)  # calls every teach record recallable


def test_latency_probe_reads_a_planted_sleep_and_catches_a_span_timed_outside():
    # I3: a 50 ms stub reads >= 50 ms; the red -- a span closed before the call -- reads ~0 and
    # is refused by the probe's own floor check
    _, dt = ra.time_call(lambda: time.sleep(0.05))
    assert dt >= 0.05
    assert not ra.latency_probe_ok(planted=0.05, measured=0.0001)
    assert ra.latency_probe_ok(planted=0.05, measured=dt)


def test_memory_probe_reads_a_known_allocation_within_ten_percent():
    # I4: a known 10 MB allocation inside the traced call
    _, peak = ra.traced_peak(lambda: bytearray(10 * 1024 * 1024))
    assert abs(peak - 10 * 1024 * 1024) <= 0.10 * 10 * 1024 * 1024


def test_load_witness_voids_on_drift_and_passes_when_steady():
    # I5 / B7: a drift beyond 50 % VOIDS the seed's cost reading (never a pass or fail)
    assert ra.load_verdict(1.0, 1.2) == "OK"
    assert ra.load_verdict(1.0, 1.6) == "VOID"
    assert ra.load_verdict(1.0, 0.4) == "VOID"


def test_tier_attribution_reads_the_deep_counter():
    # I2: a lake answer with a deep-tier read is the deep tier; without one it is the window
    assert ra.tier_of({"source": "working", "episode": {"a": "1"}}, deep_calls=0) == "working"
    assert ra.tier_of({"source": "lake", "episode": {"a": "1"}}, deep_calls=1) == "deep"
    assert ra.tier_of({"source": "lake", "episode": {"a": "1"}}, deep_calls=0) == "window"
    assert ra.tier_of({"source": "miss", "episode": {}}, deep_calls=1) is None


def test_wake_window_expectation_reads_the_persisted_lake_not_the_writers_claims():
    # D-c / B5w, cp4 #2: the window must mirror the lake bytes a new process read. A writer that
    # returns True without persisting makes the save log and the window agree -- and the row FAIL.
    a, b = {"when": "5", "what": "rest"}, {"when": "10", "what": "rest"}
    assert ra.expected_wake_window([a, b], capacity=64) == [a, b]
    assert ra.expected_wake_window([a, b], capacity=1) == [b]
    lying = {"saves": [(a, True), (b, True)], "window": [a, b], "capacity": 64}
    assert ra.wake_boot_row(1, lying, lake=[])["window_equals_lake"] is False  # nothing persisted
    assert ra.wake_boot_row(1, lying, lake=[a, b])["window_equals_lake"] is True  # the positive
    over = {
        "saves": [(a, True), (b, True), (a, False), (b, False)],
        "window": [a, b, a, b],
        "capacity": 64,
    }
    row = ra.wake_boot_row(
        2, over, lake=[a, b]
    )  # the pre-F3 over-count: 4 window entries, 2 records
    assert row["window_equals_lake"] is False and row["persisted"] == 2


def test_audit_refuses_without_the_shared_guard(monkeypatch):
    # I7 / ruling 16: the brain-touching run fails CLOSED when the shared guard is absent, and a
    # guard refusal propagates instead of being swallowed
    monkeypatch.delattr(H, "require_isolated_home", raising=False)
    with pytest.raises(ra.GuardMissing):
        ra.require_isolation()

    class Refused(ValueError):
        pass

    def refuse(live_home=None):
        raise Refused("unset")

    monkeypatch.setattr(H, "require_isolated_home", refuse, raising=False)
    with pytest.raises(Refused):
        ra.require_isolation()


def _decoy_live(tmp_path, monkeypatch):
    """A decoy LIVE home plus an isolated NORD_HOME elsewhere (cp4 #1: the guard must see `root`,
    not
    only NORD_HOME). Returns (decoy_live, isolated_home)."""
    live, iso = tmp_path / "live", tmp_path / "iso"
    live.mkdir()
    iso.mkdir()
    monkeypatch.setattr(H, "_default_live_home", lambda: str(live))
    monkeypatch.setenv("NORD_HOME", str(iso))
    return live, iso


def test_run_seed_refuses_a_live_output_root_inside_a_valid_throwaway_home(tmp_path, monkeypatch):
    # cp4 #1 BLOCKER: NORD_HOME passes the guard, but `root` named the live home -- generated lakes
    # would have been written there before any child guard ran. Nothing may be created.
    live, _iso = _decoy_live(tmp_path, monkeypatch)
    with pytest.raises(H.LiveHomeRefused):
        ra.run_seed(14200, str(live), arms=(), wake=False)
    assert list(live.iterdir()) == []


def test_run_seed_refuses_a_root_outside_the_active_throwaway_home(tmp_path, monkeypatch):
    # cp4 #1: a non-live root that is not contained in NORD_HOME is also refused (confinement)
    _live, _iso = _decoy_live(tmp_path, monkeypatch)
    other = tmp_path / "other"
    other.mkdir()
    with pytest.raises(H.LiveHomeRefused, match="outside"):
        ra.run_seed(14200, str(other), arms=(), wake=False)
    assert list(other.iterdir()) == []


def test_run_seed_reports_a_live_home_write_even_when_the_run_itself_raises(tmp_path, monkeypatch):
    # cp4 #8 / I7: a writer that bypasses NORD_HOME and touches the live home changes the registered
    # stamp (gates.move_gate._live_home_stamp); the audit must fail, on the exception path too
    live, _iso = _decoy_live(tmp_path, monkeypatch)
    monkeypatch.setenv("USERPROFILE", str(tmp_path))  # the stamp reads <~>/.snn_data_lake
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setattr(H, "_default_live_home", lambda: str(tmp_path / ".snn_data_lake"))
    stamped = tmp_path / ".snn_data_lake"
    stamped.mkdir()

    def writer(*a, **k):
        (stamped / "brain_lake.bin").write_bytes(b"x")
        return {}

    monkeypatch.setattr(ra, "_run_seed", writer)
    with pytest.raises(ra.LiveHomeWritten):
        ra.run_seed(14200, str(_iso))

    def raiser(*a, **k):
        (stamped / "other.bin").write_bytes(b"y")
        raise RuntimeError("boom")

    monkeypatch.setattr(ra, "_run_seed", raiser)
    with pytest.raises(ra.LiveHomeWritten):
        ra.run_seed(14200, str(_iso))

    monkeypatch.setattr(
        ra, "_run_seed", lambda *a, **k: {"ok": 1}
    )  # the positive: no write, no refusal
    assert ra.run_seed(14200, str(_iso)) == {"ok": 1}


def test_restart_identity_compares_the_returned_episode_not_only_outcome_and_tier():
    # cp4 #3: an ambiguous cue may return a DIFFERENT valid episode after a restart; both read
    # VERIFIED/deep, so outcome+tier equality alone would pass it
    cue = ra.Cue("C5", {"what": "rest"})
    e1, e2 = {"what": "rest", "when": "1"}, {"what": "rest", "when": "2"}

    def mk(ep):
        return ra.Row(cue, "VERIFIED", "deep", 0.0, ra.identity({"source": "lake", "episode": ep}))

    assert ra.restart_identical([mk(e1)], [mk(e1)])
    assert not ra.restart_identical([mk(e1)], [mk(e2)])  # the changed-valid-answer red
    assert not ra.restart_identical([mk(e1)], [])  # never identical on a different cardinality
    assert ra.identity({"source": "miss", "episode": {}}) is None


def test_i1_agreement_on_trap_free_classes_fails_on_any_disagreement():
    # cp4 #5 / I1: scan-only vs the oracle must AGREE on C1-C4/C7; one non-VERIFIED row fails it
    mk = lambda cls, out: ra.Row(ra.Cue(cls, {}), out, "deep")  # noqa: E731
    ok = [
        mk("C3", "VERIFIED"),
        mk("C7", "VERIFIED"),
        mk("C6_none", "FALSE"),
    ]  # trap rows are not I1's
    assert ra.i1_check(ok)
    assert not ra.i1_check(ok + [mk("C4", "FALSE")])
    assert not ra.i1_check([mk("C6_none", "MISS")])  # no trap-free row at all is not agreement


def test_i2_attributes_through_the_real_wrappers_and_the_wrong_attribute_reds(
    tmp_path, monkeypatch
):
    # cp4 #5 / I2: real `_instrumented` + the real chain; the red wraps `save_episode` instead of
    # the
    # deep tier's reader, so the deep cue reads 0 deep calls and is mis-attributed `window`
    monkeypatch.setenv("NORD_HOME", str(tmp_path / "iso"))
    (tmp_path / "iso").mkdir()
    assert ra.i2_check(str(tmp_path / "home_ok")) is True
    assert ra.i2_check(str(tmp_path / "home_red"), deep_attr="save_episode") is False


def test_i6_compares_serialized_lake_bytes_and_a_seed_blind_generator_reds(tmp_path):
    # cp4 #5 / I6: same seed -> byte-identical lake file; the red is a generator that ignores its
    # seed
    assert ra.i6_check(str(tmp_path / "ok")) is True
    real = ra.make_workload
    assert ra.i6_check(str(tmp_path / "blind"), make=lambda seed, **kw: real(14200, **kw)) is False


def test_unknown_source_malformed_episode_and_missing_responses_are_errors():
    # cp4 #6: the ERROR partition is complete -- a correct episode under a bogus source is not
    # VERIFIED, a malformed episode value never raises, and a truncated child report raises L
    o = ra.Oracle([ra.Record.auto({"who": "self", "when": "1"})])
    cue, right = {"when": "1"}, {"who": "self", "when": "1"}
    assert o.score(cue, {"source": "lake", "episode": right}) == "VERIFIED"
    assert o.score(cue, {"source": "bogus", "episode": right}) == "ERROR"
    assert o.score(cue, {"source": "lake", "episode": ["not", "a", "dict"]}) == "ERROR"
    assert o.score(cue, {"source": "lake", "episode": 7}) == "ERROR"
    cues = [ra.Cue("C1", cue), ra.Cue("C1", cue), ra.Cue("C1", cue)]
    answered = [{"result": {"source": "lake", "episode": right}, "tier": "deep", "seconds": 0.0}]
    rows = ra.score_rows(o, cues, answered)  # two of three responses missing
    assert [r.outcome for r in rows] == ["VERIFIED", "ERROR", "ERROR"]
    assert ra.tally(o, rows)["C1"]["L"] == 2
    assert ra.score_rows(o, cues, [None, "x", 3])[0].outcome == "ERROR"


def test_the_table_keeps_the_outcome_by_tier_association():
    # cp4 #10 / D-a: moving a FALSE answer from the working tier to the deep tier must change the
    # reported table (L/F/A alone, plus tier totals, left it identical)
    o = ra.Oracle([ra.Record.auto({"who": "self", "when": "1"})])
    c = ra.Cue("C6", {"when": "9"})
    t1 = ra.tally(o, [ra.Row(c, "FALSE", "working"), ra.Row(c, "MISS", "deep")])
    t2 = ra.tally(o, [ra.Row(c, "FALSE", "deep"), ra.Row(c, "MISS", "working")])
    assert t1["C6"]["by_tier"] == {"working": {"FALSE": 1}, "deep": {"MISS": 1}}
    assert t1["C6"]["by_tier"] != t2["C6"]["by_tier"]
    assert (
        t1["C6"]["F"] == t2["C6"]["F"] and t1["C6"]["tiers"] == t2["C6"]["tiers"]
    )  # the old table


def test_actor_distribution_is_the_registered_p_self_point_nine():
    # cp4 #14: frozen 2.2 says P(self) = 0.9; uniform choice over a 9-of-11 list gave 0.818
    import random

    rng = random.Random(14200)
    who = [ra._episode(rng, i)["who"] for i in range(20000)]
    assert abs(who.count("self") / len(who) - 0.9) < 0.01
    assert {"owner", "arm"} <= set(who)


def test_the_delivered_report_carries_both_thresholds_over_the_same_workload(monkeypatch, tmp_path):
    # cp4 #15: min_conf 1.0 primary, 0.5 beside it, separately labelled; a different workload
    # refuses
    seen = []

    def fake(seed, root, *, size, min_conf, arms=ra.ARMS, wake=True):
        seen.append((min_conf, arms, wake))
        return {"min_conf": min_conf, "lake_sha256": "L", "workload_digest": "D"}

    monkeypatch.setattr(ra, "run_seed", fake)
    out = ra.audit_seed(14200, str(tmp_path))
    assert set(out) == {"min_conf_1.0", "min_conf_0.5"}
    assert [m for m, _a, _w in seen] == [1.0, 0.5]

    def drifted(seed, root, *, size, min_conf, arms=ra.ARMS, wake=True):
        return {"lake_sha256": "L" if min_conf == 1.0 else "other", "workload_digest": "D"}

    monkeypatch.setattr(ra, "run_seed", drifted)
    with pytest.raises(AssertionError):
        ra.audit_seed(14200, str(tmp_path))


def _rows(*specs):
    mk = lambda cls, out, ep: ra.Row(  # noqa: E731
        ra.Cue(cls, {}), out, "deep" if ep else None, 0.0, ra.episode_key(ep) if ep else None
    )
    return [mk(c, o, e) for c, o, e in specs]


def _tbl(by_tier_per_class):
    """A tally-shaped table from {class: {tier: {outcome: n}}}: the by_tier cells B1 reads."""
    return {c: {"by_tier": bt} for c, bt in by_tier_per_class.items()}


def _ok_tbl():
    return _tbl(
        {
            "C1": {"deep": {"VERIFIED": 3}},
            "C3": {"working": {"VERIFIED": 1}, "deep": {"VERIFIED": 2}},
            "C5": {"window": {"VERIFIED": 2}},
            "C6": {None: {"MISS": 4}},
            "C8": {None: {"MISS": 2}},
        }
    )


def test_bars_b1_b2_b5_each_fire_on_a_constructed_violation():
    ok_t = _ok_tbl()
    e1, e2 = {"a": "1"}, {"a": "2"}
    same = _rows(("C3", "VERIFIED", e1), ("C5", "VERIFIED", e1), ("C6", "MISS", None))
    assert ra.bars(ok_t, same, same, True) == {"B1": True, "B2": True, "B5": True}
    # B2's red: a MEMBER of the match set that is not the fixed scan's episode (C5, ambiguous)
    other = _rows(("C3", "VERIFIED", e1), ("C5", "VERIFIED", e2), ("C6", "MISS", None))
    assert ra.bars(ok_t, other, same, True)["B2"] is False
    # B1's reds on the DEEP side: one lost cue (an unanswered present cue), one trusted false, one
    # absent cue not abstained (a trusted false answer, and a refusal on an intact workload)
    for cls, tier, outcome in (
        ("C3", None, "MISS"),
        ("C3", None, "REFUSED"),
        ("C1", "deep", "FALSE"),
        ("C6", "deep", "FALSE"),
        ("C8", None, "REFUSED"),
    ):
        bad = _ok_tbl()
        bad[cls]["by_tier"].setdefault(tier, {})[outcome] = 1
        assert ra.bars(bad, same, same, True)["B1"] is False, (cls, tier, outcome)
    assert ra.bars(ok_t, same, same, False)["B5"] is False  # a restart that changed an answer


def test_b1_is_read_on_deep_attributed_answers_not_the_preserved_tiers():
    # 2.14 D-a (red): a planted working-tier or window-tier FALSE is an incumbent finding (Q5); it
    # shows in the chain-level table and leaves B1 on the successor's own answers unchanged.
    same = _rows(("C3", "VERIFIED", {"a": "1"}))
    for tier in ("working", "window"):
        t = _ok_tbl()
        t["C1"]["by_tier"][tier] = {"FALSE": 1}
        assert ra.bars(t, same, same, True)["B1"] is True, tier
    t = _ok_tbl()
    t["C6"]["by_tier"]["working"] = {"FALSE": 1}  # an absent cue a preserved tier answered falsely
    assert ra.bars(t, same, same, True)["B1"] is True


def test_s8_the_cost_bar_is_reachable_and_an_index_bypass_fails_it():
    # S8: the registered B6 latency bar passes for an index-shaped cost and FAILS for a full pass
    # per query
    scan_p50 = 300.0  # ms: the measured warm incumbent deep path at W_real (1.4 (e))
    assert (
        ra.b6_bars(succ_p95_ms=0.62, scan_p50_ms=scan_p50)["latency"] is True
    )  # the prototype's p95
    assert (
        ra.b6_bars(succ_p95_ms=scan_p50, scan_p50_ms=scan_p50)["latency"] is False
    )  # bypassed index
    assert (
        ra.b6_bars(succ_p95_ms=26.0, scan_p50_ms=5000.0)["latency"] is False
    )  # over the 25 ms ceiling
    assert (
        ra.b6_bars(succ_p95_ms=10.0, scan_p50_ms=50.0)["latency"] is False
    )  # not 10x under the scan
    r = ra.b6_bars(0.62, scan_p50, peak_bytes=2 << 20, ram_per_episode=300, scale_ratio=3.0)
    assert (r["peak"], r["ram"], r["boot"], r["scale"]) == (
        False,
        True,
        None,
        False,
    )  # None = unmeasured


def test_s8_an_index_bypass_is_a_real_arm_and_fails_the_frames_bar_the_index_meets(
    tmp_path, monkeypatch
):
    # Codex P3 lens 1 M6: the old S8 check only fed numbers to b6_bars, so removing the index could
    # not make it fire. The bypass is the successor's recall with the postings ignored (a full scan
    # per query). Frames examined per query is deterministic (no timing): the index examines the
    # candidates it verifies, the bypass examines the lake; the bar is 8 frames.
    from snn_data_lake.substrate import episode_index as E
    from snn_data_lake.substrate import home as H

    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    path = str(tmp_path / "brain_lake.bin")
    for i in range(300):
        ep = {"who": "self", "what": f"w{i % 7}", "where": "p", "when": str(i), "affect": "calm"}
        assert H.save_episode(ep, path=path)
    log = H._log(path)
    ix = E.EpisodeIndex(log, tmp_path / "idx.db")
    ix.sync()
    seen = []
    real = E.decode
    monkeypatch.setattr(E, "decode", lambda payload: (seen.append(1), real(payload))[1])
    cue = {"when": "0"}  # the OLDEST episode: a newest-first scan must pass every other frame
    got = ix.recall(cue)
    idx_frames, seen[:] = len(seen), []
    byp = ra.bypass_recall(log, cue)
    byp_frames = len(seen)
    assert got["episode"] == byp["episode"] and got["source"] == "lake"
    frames_bar = lambda n: n <= 8  # noqa: E731
    assert frames_bar(idx_frames) and not frames_bar(byp_frames), (idx_frames, byp_frames)
    assert byp_frames >= 290  # the bypass really walked the lake


def test_the_cost_run_refuses_below_15_gb_free_before_writing_anything(tmp_path, monkeypatch):
    # 2.10: the preflight refuses to start below 15 GB free; nothing is generated or written first
    import collections

    usage = collections.namedtuple("usage", "total used free")
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    monkeypatch.setattr(ra.shutil, "disk_usage", lambda p: usage(100 << 30, 90 << 30, 10 << 30))
    made, before = [], sorted(os.listdir(tmp_path))
    monkeypatch.setattr(ra, "make_workload", lambda *a, **k: made.append(1))
    with pytest.raises(RuntimeError, match="15 GB"):
        ra._cost_run(14900, str(tmp_path), "W_real", 60)
    assert made == [] and sorted(os.listdir(tmp_path)) == before


def test_the_cost_run_deletes_only_a_directory_strictly_inside_its_confined_root(
    tmp_path, monkeypatch
):
    # The retention census (test_ratified_row_gates) flagged _cost_run as a lake reclaimer: it named
    # brain_lake.bin and called rmtree inline. The deletion now goes through one helper that refuses
    # the root itself, a sibling and anything outside it: only a seed directory is reachable.
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    root = tmp_path / "root"
    inside = root / "cost1"
    inside.mkdir(parents=True)
    (inside / "x.bin").write_bytes(b"x")
    sibling = tmp_path / "other"
    sibling.mkdir()
    for bad in (root, sibling, tmp_path, root / ".." / "other"):
        with pytest.raises(ra.H.LiveHomeRefused):
            ra._drop_scratch(str(bad), str(root))
        assert os.path.isdir(sibling) and os.path.isdir(inside)
    ra._drop_scratch(str(inside), str(root))
    assert not inside.exists() and root.exists()


@pytest.fixture
def decoy_live(tmp_path, monkeypatch):
    """A decoy 'live home' through the guard's own seam: nothing here ever names the real one."""
    live = tmp_path / "decoy" / ".snn_data_lake"
    live.mkdir(parents=True)
    (live / "brain_lake.bin").write_bytes(b"SENTINEL-LIVE-LAKE" * 10)
    monkeypatch.setattr(ra.H, "_default_live_home", lambda: str(live))
    monkeypatch.setenv("NORD_HOME", str(tmp_path / "home"))
    (tmp_path / "home").mkdir()
    return live


def test_s1_a_report_destination_in_or_aliasing_the_live_home_is_refused(decoy_live, tmp_path):
    # Codex safety lens S1 (BLOCKER): --out and every child spec's `out` were opened for write
    # unguarded; --out <live>/brain_lake.bin overwrote the lake with the JSON report.
    lake = decoy_live / "brain_lake.bin"
    sentinel = lake.read_bytes()
    (tmp_path / "out").mkdir()
    for bad in (lake.with_suffix(".json"), decoy_live / "report.json", lake):
        with pytest.raises(ra.H.LiveHomeRefused):
            ra.report_path(str(bad))
    assert lake.read_bytes() == sentinel
    with pytest.raises(ra.H.LiveHomeRefused, match="json"):
        ra.report_path(
            str(tmp_path / "out" / "scratch.bin")
        )  # a lake-shaped name is never a report
    link = tmp_path / "out" / "alias.json"
    os.link(lake, link)  # a hardlink of the lake: writing it would write THROUGH to the lake
    with pytest.raises(ra.H.LiveHomeRefused, match="alias"):
        ra.report_path(str(link))
    with pytest.raises(ra.H.LiveHomeRefused):
        ra.report_path("")
    assert lake.read_bytes() == sentinel
    ok = ra.report_path(
        str(tmp_path / "out" / "ok.json")
    )  # the green: a fresh .json outside the live home
    ra._write_report(ok, "{}")
    assert (tmp_path / "out" / "ok.json").read_text() == "{}"


def test_s1_the_cli_refuses_a_live_report_before_any_run_and_the_child_writers_use_the_guard(
    decoy_live, tmp_path, monkeypatch
):
    ran = []
    monkeypatch.setattr(ra, "cost_run", lambda sd, root, size="W_real": ran.append(sd) or {})
    lake = decoy_live / "brain_lake.bin"
    sentinel = lake.read_bytes()
    parent = tmp_path / "home" / "scratch"
    for argv in (
        ["--r1-cost", "--parent", str(parent), "--seeds", "14000", "--out", str(lake)],
        [
            "--r1-cost",
            "--parent",
            str(parent),
            "--seeds",
            "14000",
            "--out",
            str(decoy_live / "r.json"),
        ],
        ["--r1-audit", "--seeds", "14000", "--out", str(lake)],
        ["--r1-audit", "--seeds", "14000", "--out", str(decoy_live / "r.json")],
    ):
        with pytest.raises(ra.H.LiveHomeRefused):
            ra.main(argv)
    assert lake.read_bytes() == sentinel and ran == []  # refused before the heavy run
    assert not (decoy_live / "r.json").exists()
    import inspect

    for child in (ra._child, ra._wake_child, ra._lake_child, ra._cost_child):
        src = inspect.getsource(child)
        assert "_write_report(spec" in src and 'open(spec["out"]' not in src, child.__name__


def test_s2_a_cost_parent_inside_the_live_home_is_refused_before_it_is_created(
    decoy_live, tmp_path, monkeypatch
):
    # Codex safety lens S2 (BLOCKER): --parent was makedirs'd BEFORE throwaway_home refused it, so
    # the run left a new directory inside the live home.
    monkeypatch.setattr(ra, "cost_run", lambda sd, root, size="W_real": {})
    for bad in (decoy_live / "new-directory", decoy_live / "a" / "b", decoy_live):
        before = sorted(p.name for p in decoy_live.rglob("*"))
        with pytest.raises(ra.H.LiveHomeRefused):
            ra.main(["--r1-cost", "--parent", str(bad), "--seeds", "14000"])
        assert sorted(p.name for p in decoy_live.rglob("*")) == before, bad
    ok = tmp_path / "home" / "scratch" / "deep"  # the green: outside the live home it is created
    ra.make_guarded_dir(str(ok))
    assert ok.is_dir()


@pytest.mark.parametrize("seed", [6000, 300, 7000, 13999, 15000, 6100, -1, "14000", 14000.0, True])
def test_s12_a_seed_outside_the_registered_block_is_refused_before_any_work(
    seed, tmp_path, monkeypatch
):
    # Codex safety lens S12: --seeds 6000 reached cost dispatch; the API and child specs took any
    # seed. 2.8: R1's block is 14000-14999; nothing outside it is ever generated, written or built.
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    touched = []
    monkeypatch.setattr(ra, "make_workload", lambda *a, **k: touched.append(1))
    monkeypatch.setattr(ra, "confine", lambda p: touched.append(1) or p)
    for call in (
        lambda: ra._cost_run(seed, str(tmp_path), "W_c", 1),
        lambda: ra._run_seed(seed, str(tmp_path)),
        lambda: ra._cost_child({"seed": seed}),
        lambda: ra._child({"seed": seed}),
        lambda: ra._wake_child({"seed": seed}),
    ):
        with pytest.raises(ra.SeedOutOfBlock):
            call()
    assert touched == []


def test_s12_the_cli_refuses_foreign_seeds_before_it_creates_or_dispatches_anything(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    dispatched = []
    monkeypatch.setattr(ra, "cost_run", lambda sd, root, size="W_real": dispatched.append(sd) or {})
    parent = tmp_path / "scratch"
    for seeds in ("6000", "300-330", "14990-15001", "7000-7007", "14005-14001"):
        with pytest.raises(ra.SeedOutOfBlock):
            ra.main(["--r1-cost", "--parent", str(parent), "--seeds", seeds])
        with pytest.raises(ra.SeedOutOfBlock):
            ra.main(["--r1-audit", "--seeds", seeds])
    assert dispatched == [] and not parent.exists()
    assert list(ra.seed_range("14000-14002")) == [14000, 14001, 14002]
    assert list(ra.seed_range("14999")) == [14999]


@pytest.fixture(autouse=True)
def _cost_drive_unpinned(monkeypatch):
    """The cost tests run in pytest's tmp_path (C:); only the S4 tests below pin the drive."""
    monkeypatch.setattr(ra, "COST_DRIVE", None)


def test_s4_a_cost_run_refuses_a_home_that_resolves_off_the_registered_drive(tmp_path, monkeypatch):
    # Codex safety lens S4: the preflight checked free space only, so an isolated C: parent (or a D:
    # junction that resolves there) was accepted. 2.10: throwaway homes go on D:.
    import subprocess

    here = os.path.splitdrive(os.path.realpath(tmp_path))[0].upper()
    if here == "D:" or not os.path.isdir("D:/sndl-homes"):
        pytest.skip("needs pytest's tmp_path off D: and an existing D:/sndl-homes")
    monkeypatch.setattr(ra, "COST_DRIVE", "D:")
    touched = []
    monkeypatch.setattr(ra, "make_workload", lambda *a, **k: touched.append(1))
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    with pytest.raises(ra.WrongDrive, match="resolves to"):
        ra._cost_run(14900, str(tmp_path), "W_real", 1)  # a plain C: home
    junction = f"D:/sndl-homes/r1-s4-junction-{os.getpid()}"
    made = subprocess.run(
        ["cmd", "/c", "mklink", "/J", junction.replace("/", "\\"), str(tmp_path)],
        capture_output=True,
    )
    if made.returncode != 0:
        pytest.skip("mklink /J unavailable")
    try:  # spelled on D:, resolving to C: -- the RESOLVED path decides
        monkeypatch.setenv("NORD_HOME", junction)
        with pytest.raises(ra.WrongDrive, match="resolves to"):
            ra._cost_run(14900, junction, "W_real", 1)
    finally:
        os.rmdir(junction)  # removes the link only, never the target
    assert touched == [] and tmp_path.is_dir()


_WL = {}


def _oracle_for(seed):
    if seed not in _WL:
        wl = ra.make_workload(seed, **ra.SIZES["W_c"])
        _WL[seed] = (wl, ra.Oracle(wl.records))
    return _WL[seed][1]


def _answers(spec, kind):
    """What a child would report per cue: a perfect answerer (the oracle's newest match, a miss when
    nothing matches) or one that refuses everything."""
    oracle = _oracle_for(spec["seed"])
    with open(spec["cues"], encoding="utf-8") as f:
        cues = json.load(f)
    out = []
    for c in cues:
        hits = oracle.match(c["cue"])
        if kind == "refuse":
            out.append({"episode": {}, "confidence": 0.0, "source": "refused", "reason": "x"})
        elif hits:
            ep = dict(oracle.distinct[hits[-1]].episode)
            out.append({"episode": ep, "confidence": 1.0, "source": "lake"})
        else:
            out.append({"episode": {}, "confidence": 0.0, "source": "miss"})
    return out


def _fake_child(load, spec=None, kind="perfect"):
    child = {
        "bypass": [300.0] * 20,
        "scan": {"C3": [300.0] * 20},
        "succ": {"C3": [0.5] * 20},
        "mismatch": 0,
        "load": load,
        "boot_s": 1.0,
        "index_cold_build_s": 0.3,
        "index_warm_open_s": 0.05,
        "index_bytes": 1000,
        "rss_delta_index_bytes": 100000,
        "succ_peak_bytes": 1000,
    }
    if spec is not None:
        kinds = kind if isinstance(kind, dict) else {"scan": kind, "succ": kind}
        child["answers"] = {n: _answers(spec, kinds[n]) for n in ("scan", "succ")}
    return child


def _cost_with_children(monkeypatch, tmp_path, loads, kind="perfect"):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    seen = iter(loads)
    spawned = []
    monkeypatch.setattr(
        ra,
        "_spawn",
        lambda mode, spec, *a, **k: (spawned.append(1), _fake_child(next(seen), spec, kind))[1],
    )
    return spawned


def test_b7_a_void_cost_sample_is_rerun_once_and_never_scored(tmp_path, monkeypatch):
    # B7 (2.4): a VOID load witness voids the seed's cost reading; re-run ONCE on the same seed. Red
    # (Codex lens 1, M4): a VOID child result went straight into b6_bars and came out all True.
    spawned = _cost_with_children(monkeypatch, tmp_path, ["VOID", "OK"])
    rep = ra._cost_run(14900, str(tmp_path), "W_c", 60)
    assert len(spawned) == 2 and rep["load"] == "OK" and rep["b6"]["latency"] is True
    assert rep["b6"]["s8_bypass_fails"] is True  # the bypass arm's measured cost fails the bar
    spawned = _cost_with_children(monkeypatch, tmp_path, ["OK"])
    assert ra._cost_run(14900, str(tmp_path), "W_c", 60)["load"] == "OK" and len(spawned) == 1


def test_s3_the_cost_run_owns_a_fresh_directory_and_cleans_it_on_every_exit(tmp_path, monkeypatch):
    # Codex safety lens S3: the seed directory was a fixed name, reused if present and rmtree'd, so
    # unrelated files in root/cost14900 were deleted; a timeout skipped the cleanup altogether.
    import subprocess

    spawned = _cost_with_children(monkeypatch, tmp_path, ["OK"])
    old = tmp_path / "cost14900"
    old.mkdir()
    (old / "keep.txt").write_text("unrelated")
    ra._cost_run(14900, str(tmp_path), "W_c", 60)
    assert spawned and (old / "keep.txt").read_text() == "unrelated"  # not reused, not deleted
    assert not [p for p in tmp_path.iterdir() if p.name.startswith("cost14900-")]  # its own: gone

    def timed_out(*a, **k):
        raise subprocess.TimeoutExpired("child", 1)

    monkeypatch.setattr(ra, "_spawn", timed_out)
    with pytest.raises(subprocess.TimeoutExpired):
        ra._cost_run(14900, str(tmp_path), "W_c", 1)
    assert not [p for p in tmp_path.iterdir() if p.name.startswith("cost14900-")]  # in finally


def test_s5_deleting_a_seed_directory_releases_its_cached_logs(tmp_path, monkeypatch):
    # Codex safety lens S5: home._log keeps a BinLog (with its dedup payload set) per path; the
    # parent of consecutive W_real seeds retained ~0.5 GB per deleted lake.
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    root = tmp_path / "root"
    seed_dir, other = root / "cost1-x", root / "keep"
    for d in (seed_dir / "run", other):
        d.mkdir(parents=True)
    mine, theirs = str(seed_dir / "run" / "brain_lake.bin"), str(other / "brain_lake.bin")
    ra.H._log(mine)
    ra.H._log(theirs)
    assert (mine, True) in ra.H._LOG_CACHE
    ra._drop_scratch(str(seed_dir), str(root))
    assert (mine, True) not in ra.H._LOG_CACHE and (theirs, True) in ra.H._LOG_CACHE
    ra.H._LOG_CACHE.pop((theirs, True), None)


def test_s6_the_lake_digest_is_computed_in_bounded_chunks(tmp_path, monkeypatch):
    # Codex safety lens S6: write_lake read the whole lake into memory to hash it (W_live: 3.32 GB).
    path = tmp_path / "lake.bin"
    data = os.urandom(3_000_000)
    path.write_bytes(data)
    reads = []
    real_open = open

    class Bounded:
        def __init__(self, f):
            self._f = f

        def __enter__(self):
            return self

        def __exit__(self, *a):
            self._f.close()

        def read(self, n=-1):
            assert n is not None and 0 < n <= 1 << 20, f"unbounded read({n})"
            reads.append(n)
            return self._f.read(n)

    monkeypatch.setattr(
        ra, "open", lambda p, m="r", **k: Bounded(real_open(p, m, **k)), raising=False
    )
    assert ra.sha256_file(str(path)) == hashlib.sha256(data).hexdigest() and len(reads) >= 3
    with pytest.raises(AssertionError, match="unbounded"):  # the red: the old whole-file read
        with ra.open(str(path), "rb") as f:
            f.read()


def test_b7_a_child_that_reports_no_load_witness_counts_as_void(tmp_path, monkeypatch):
    # Codex safety lens S10 (the part not already closed by 20f004ea): a missing or unrecognised
    # `load` was scored as a clean reading; only an explicit OK is a witnessed reading.
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    spawned = []

    def no_witness(mode, spec, *a, **k):
        spawned.append(1)
        child = _fake_child("OK", spec)
        del child["load"]
        return child

    monkeypatch.setattr(ra, "_spawn", no_witness)
    with pytest.raises(ra.CostVoid):
        ra._cost_run(14900, str(tmp_path), "W_c", 60)
    assert len(spawned) == 2


def test_s11_a_cost_reading_is_qualified_by_correct_answers_before_any_bar_is_read(
    tmp_path, monkeypatch
):
    # Codex safety lens S11: both arms refusing every present cue gave identity None == None (zero
    # mismatches) and fast refusals satisfied the latency bars. The parent scores the arms' answers
    # against the generator's oracle; the successor must be right on every cue or no bar is read.
    _cost_with_children(monkeypatch, tmp_path, ["OK"], kind="refuse")
    with pytest.raises(ra.CostInvalid, match="C3"):
        ra._cost_run(14900, str(tmp_path), "W_c", 60)
    _cost_with_children(monkeypatch, tmp_path, ["OK"], kind={"scan": "refuse", "succ": "perfect"})
    rep = ra._cost_run(
        14900, str(tmp_path), "W_c", 60
    )  # a wrong INCUMBENT is a finding, not a null
    assert rep["scan_faults"] and rep["b6"]["latency"] is True
    _cost_with_children(monkeypatch, tmp_path, ["OK"])
    assert ra._cost_run(14900, str(tmp_path), "W_c", 60)["scan_faults"] == {}  # the green
    monkeypatch.setattr(ra, "_spawn", lambda *a, **k: _fake_child("OK"))  # a child with no answers
    with pytest.raises(ra.CostInvalid):
        ra._cost_run(14900, str(tmp_path), "W_c", 60)


def test_b7_a_second_void_halts_with_no_bars_and_no_reserve_swap(tmp_path, monkeypatch):
    spawned = _cost_with_children(monkeypatch, tmp_path, ["VOID", "VOID"])
    with pytest.raises(ra.CostVoid, match="14900"):
        ra._cost_run(14900, str(tmp_path), "W_c", 60)
    assert len(spawned) == 2  # one re-run, then it halts: no third sample, no seed swap


def test_the_w_real_workload_has_the_registered_shape():
    # 1.4 (e): 121,000 foreign 4,200 B records + 50,000 live-shaped episodes (~513 MB); 40 cues x 4
    w = ra.SIZES["W_real"]
    assert (w["n_auto"], w["n_filler"], w["filler_bytes"]) == (50000, 121000, 4200)
    c = w["counts"]
    assert c["C3"] == c["C4"] == c["C7"] == 40 and c["C6_novel"] + c["C6_none"] == 40
    assert 50000 * 0 + 121000 * 4200 > 500_000_000  # the filler alone is ~508 MB
