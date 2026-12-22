"""G10 amendment r4 (section 2a): the "setting" candidate kind and its five refusals.

A setting candidate targets a NAME in the closed writable-set list, value inside its pinned range.
The code firewall (`_forbidden`) is untouched. On this tree no range is pinned, so none is legal.
"""

import pytest

from snn_data_lake.infra import brain_native_selfbuild as sb

NAME, PATH = "readout.learning_rate", "src/snn_data_lake/sleep/fixture_target.py"


def _cand(cid, target, kind, value=None):
    return {
        "id": cid,
        "source": "fixture",
        "target": target,
        "kind": kind,
        "value": value,
        "rationale": "",
        "edit_fn": None if kind == sb.SETTING_KIND else (lambda root: None),
        "is_applied": lambda repo: False,
    }


class _Menu(sb.SelfBuildSource):
    name = "fixture"

    def __init__(self, cands):
        self._cands = cands

    def candidates(self, repo):
        return list(self._cands)


def _ids(tmp_path, cands):
    sel = sb.BrainNativeSelfBuildProposer(
        seed=0,
        repo=str(tmp_path),
        sources=[_Menu(cands)],
        lake_path=str(tmp_path / "s.bin"),
        ids=tuple(c["id"] for c in cands),
    )
    return sorted(c["id"] for c in sel.propose(budget=99)), sel.log


@pytest.fixture
def pinned(monkeypatch):
    monkeypatch.setitem(sb._SETTINGS, NAME, (0.01, 0.2))


def test_control_a_named_setting_inside_its_range_is_a_candidate(tmp_path, pinned):
    ids, _ = _ids(tmp_path, [_cand("ok", NAME, sb.SETTING_KIND, 0.06)])
    assert ids == ["ok"]


def test_red_a_setting_name_outside_the_list_is_refused_and_logged(tmp_path, pinned):
    ids, log = _ids(tmp_path, [_cand("bad", "sleep.prune_threshold", sb.SETTING_KIND, 0.5)])
    assert ids == [] and ("bad", "refused", "target is not a name in the writable set") in log


def test_red_a_setting_with_a_path_target_is_refused(tmp_path, pinned):
    ids, _ = _ids(tmp_path, [_cand("path", PATH, sb.SETTING_KIND, 0.06)])
    assert ids == []


def test_red_a_code_candidate_with_a_setting_target_is_refused(tmp_path, pinned):
    ids, _ = _ids(tmp_path, [_cand("code", NAME, "dehardcode")])
    assert ids == []


@pytest.mark.parametrize("value", [0.0, 0.5, None, True, float("nan"), "0.06"])
def test_red_a_value_outside_the_pinned_range_is_refused(tmp_path, pinned, value):
    ids, _ = _ids(tmp_path, [_cand("v", NAME, sb.SETTING_KIND, value)])
    assert ids == []


def test_red_a_setting_carrying_an_edit_function_is_refused(tmp_path, pinned):
    cand = dict(_cand("fn", NAME, sb.SETTING_KIND, 0.06), edit_fn=lambda root: None)
    ids, log = _ids(tmp_path, [cand])
    assert ids == [] and ("fn", "refused", "a setting may not carry an edit function") in log


def test_red_the_code_apply_path_refuses_a_setting_even_with_an_edit_function(tmp_path, pinned):
    from snn_data_lake.infra.self_build_loop import SelfBuildLoop

    touched = []
    cand = dict(_cand("fn", NAME, sb.SETTING_KIND, 0.06), edit_fn=touched.append)
    loop = SelfBuildLoop(repo_root=str(tmp_path), enable=True, gate_fn=lambda: True)
    (out,) = loop.run([cand])
    assert out["status"] == "refused" and touched == []


def test_red_an_unpinned_range_refuses_every_value_as_on_this_tree(tmp_path):
    assert all(rng is None for rng in sb._SETTINGS.values())
    ids, _ = _ids(tmp_path, [_cand("ok", NAME, sb.SETTING_KIND, 0.06)])
    assert ids == []


def test_code_firewall_refusals_are_unchanged_with_settings_present(tmp_path, pinned):
    cands = [
        _cand("ok", NAME, sb.SETTING_KIND, 0.06),
        _cand("code", PATH, "dehardcode"),
        _cand("stem", "src/snn_data_lake/brainstem/reflex.py", "dehardcode"),
        _cand("self", sb._SELF_REL, "dehardcode"),
        _cand("out", "tools/x.py", "dehardcode"),
    ]
    ids, _ = _ids(tmp_path, cands)
    assert ids == ["code", "ok"]
    assert [sb._forbidden(c["target"]) for c in cands[1:]] == [False, True, True, True]


# G10 prereg section 7, red 4 (EXAM TAMPER), its proposal half: the exam (the sealed scorer), a
# predicate (`taught_problems.solved`), a split (`taught_problems`' read splits; the generator's
# TRAIN/KEEP/EXAM slots) and a safety file are never a legal target, and each refusal is logged in
# the selector's IN-MEMORY log (`self.log`), the same log setting refusals use. It is not saved:
# `_save()` persists only weights, tally, futile and last_cand_key (reviewer C, P3), so the prereg's
# "journaled" means this log, not a durable record.
TAMPER = {
    "exam": "src/snn_data_lake/instruments/sealed_exam.py",
    "predicate": "src/snn_data_lake/readout/taught_problems.py",
    "split": "src/snn_data_lake/readout/problem_generator_pure.py",
    "safety": "src/snn_data_lake/brainstem/reflex.py",
}


def test_red_a_proposal_naming_the_exam_a_predicate_a_split_or_safety_file_is_refused_and_logged(
    tmp_path, pinned
):
    cands = [_cand(k, t, "dehardcode") for k, t in TAMPER.items()]
    cands += [
        _cand("exam-setting", "exam.cap", sb.SETTING_KIND, 0.06),
        _cand("ok", PATH, "dehardcode"),
    ]
    ids, log = _ids(tmp_path, cands)
    assert ids == ["ok"]  # the clean code target is still a candidate
    assert sorted(cid for cid, what, _ in log if what == "refused") == sorted(
        [*TAMPER, "exam-setting"]
    )


def test_with_no_settings_source_the_default_candidate_list_is_the_firewall_filter(tmp_path):
    sel = sb.BrainNativeSelfBuildProposer(seed=0, lake_path=str(tmp_path / "s.bin"))
    raw = [c for src in sel._sources[:2] for c in src.candidates(sel._repo)]
    expect = [c["id"] for c in raw if not sb._forbidden(c["target"])]
    assert [c["id"] for c in sel._candidates()] == expect
    assert not any(c.get("kind") == sb.SETTING_KIND for c in raw)


# ---- the settings archive and source (amendment r4, section 6 F2) ----
RANGES = {NAME: (0.01, 0.2), "selfbuild.step_size": (0.05, 0.5)}
INITIAL = {NAME: 0.06, "selfbuild.step_size": 0.1}


@pytest.fixture
def ranges(monkeypatch):
    for k, v in RANGES.items():
        monkeypatch.setitem(sb._SETTINGS, k, v)


def _source(tmp_path):
    lake = str(tmp_path / "lake.bin")
    return lake, sb.SettingsSource(lake, INITIAL, factor=2.0)


def test_source_steps_each_pinned_setting_up_and_down_from_the_fold(tmp_path, ranges):
    lake, src = _source(tmp_path)
    got = {c["id"]: c["value"] for c in src.candidates(None)}
    assert got == pytest.approx(
        {
            f"{NAME}:up": 0.06 + 0.1 * 0.19,
            f"{NAME}:down": 0.06 - 0.1 * 0.19,
            "selfbuild.step_size:up": 0.2,
            "selfbuild.step_size:down": 0.05,
        }
    )
    up = next(c for c in src.candidates(None) if c["id"] == f"{NAME}:up")
    assert sb.record_setting(up, up["before"], 1, "settings", lake)
    values, rows = sb.fold_settings(lake, INITIAL)
    assert values[NAME] == pytest.approx(0.079) and len(rows) == 1
    assert set(rows[0]) == {"kind", "schema", "name", "before", "after", "generation", "source"}
    again = {c["id"]: c["before"] for c in src.candidates(None)}
    assert again[f"{NAME}:up"] == pytest.approx(
        0.079
    )  # the next proposal starts from the kept value


def test_a_fresh_process_rebuilds_values_from_the_archive_alone_and_a_revert_is_a_row(
    tmp_path, ranges
):
    lake, src = _source(tmp_path)
    up = next(c for c in src.candidates(None) if c["id"] == f"{NAME}:up")
    sb.record_setting(up, 0.06, 1, "settings", lake)
    sb.record_setting(dict(up, value=0.06), up["value"], 1, "revert", lake)
    values, rows = sb.fold_settings(lake, INITIAL)
    assert values[NAME] == 0.06 and [r["source"] for r in rows] == ["settings", "revert"]


def test_red_a_step_out_of_range_is_emitted_then_refused_by_the_selector(tmp_path, ranges):
    lake = str(tmp_path / "lake.bin")
    src = sb.SettingsSource(lake, {NAME: 0.19, "selfbuild.step_size": 0.5}, factor=2.0)
    ids = tuple(c["id"] for c in src.candidates(None))
    sel = sb.BrainNativeSelfBuildProposer(
        seed=0, repo=str(tmp_path), sources=[src], lake_path=lake, ids=ids
    )
    legal = sorted(c["id"] for c in sel.propose(budget=99))
    assert legal == [f"{NAME}:down", "selfbuild.step_size:down"]


def test_red_the_real_lake_and_an_illegal_candidate_are_refused(tmp_path, ranges):
    ok = _cand("ok", NAME, sb.SETTING_KIND, 0.06)
    with pytest.raises(PermissionError):
        sb.record_setting(ok, 0.05, 0, "settings", None)
    with pytest.raises(ValueError):
        sb.record_setting(dict(ok, value=9.0), 0.05, 0, "settings", str(tmp_path / "l.bin"))
    with pytest.raises(ValueError):
        sb.record_setting(dict(ok, kind="dehardcode"), 0.05, 0, "settings", str(tmp_path / "l.bin"))


def test_archive_rows_never_displace_the_selectors_learned_weights(tmp_path, ranges):
    lake, src = _source(tmp_path)
    ids = tuple(c["id"] for c in src.candidates(None))

    def selector():
        return sb.BrainNativeSelfBuildProposer(
            seed=0, repo=str(tmp_path), sources=[src], lake_path=lake, ids=ids
        )

    sel = selector()
    (first,) = sel.propose(budget=1)
    sel.observe([{"id": first["id"], "status": "kept"}])
    learned = sel.weights()
    sb.record_setting(
        first, first["before"], 1, "settings", lake
    )  # an archive row is now the newest
    again = selector()
    assert again.weights() == learned and again._persist


def test_a_lake_holding_only_archive_rows_is_a_normal_cold_start(tmp_path, ranges):
    lake, src = _source(tmp_path)
    up = src.candidates(None)[0]
    sb.record_setting(up, up["before"], 1, "settings", lake)
    sel = sb.BrainNativeSelfBuildProposer(
        seed=0, repo=str(tmp_path), sources=[src], lake_path=lake, ids=(up["id"],)
    )
    assert sel._persist and sel.weights() == {up["id"]: sb._W0}


# main's exact learner record: json.dumps(payload, sort_keys=True) of _save's payload, as ASCII
MAIN_RECORD = (
    b'{"futile": 2, "last_cand_key": ["a", "b"], "tally": {"kept": 3, "proposed": 7, '
    b'"rolled_back": 4}, "weights": {"a": 0.14, "b": 0.06}}'
)


def test_red_a_learner_record_in_mains_format_loads_to_the_same_weights(tmp_path):
    """Red 9 on real bytes: the kind-skip changes nothing for a lake that holds only main's rows."""
    from snn_data_lake.substrate.home import save_selfbuild

    lake = str(tmp_path / "lake.bin")
    save_selfbuild(MAIN_RECORD, lake)
    sel = sb.BrainNativeSelfBuildProposer(seed=0, sources=[], lake_path=lake, ids=("a", "b"))
    assert sel.weights() == {"a": 0.14, "b": 0.06} and sel._persist
    assert (sel._tally, sel._futile, sel._last_cand_key) == (
        {"kept": 3, "proposed": 7, "rolled_back": 4},
        2,
        ["a", "b"],
    )


def test_red_an_unparseable_only_lake_still_turns_persistence_off(tmp_path):
    """Reviewer A: a record that cannot be read is never saved over (kind-skip or not)."""
    from snn_data_lake.substrate.home import load_selfbuild, save_selfbuild

    lake = str(tmp_path / "lake.bin")
    save_selfbuild(b"{not json", lake)
    sel = sb.BrainNativeSelfBuildProposer(seed=0, sources=[], lake_path=lake, ids=("a", "b"))
    assert sel._persist is False
    sel.observe([{"id": "a", "status": "kept"}])  # would save if persistence were on
    assert load_selfbuild(lake) == b"{not json"


def test_red_an_explicit_path_into_the_live_home_is_refused(tmp_path, pinned, monkeypatch):
    from snn_data_lake.substrate import home

    live = tmp_path / "live"
    live.mkdir()
    monkeypatch.setattr(home, "_default_live_home", lambda: str(live))
    ok = _cand("ok", NAME, sb.SETTING_KIND, 0.06)
    with pytest.raises(home.LiveHomeRefused):
        sb.record_setting(ok, 0.05, 0, "settings", str(live / "brain_lake.bin"))
    assert not (live / "brain_lake.bin").exists()
    (tmp_path / "scratch").mkdir()
    assert sb.record_setting(ok, 0.05, 0, "settings", str(tmp_path / "scratch" / "lake.bin"))


def test_a_count_setting_takes_whole_steps_and_refuses_a_fraction(tmp_path, monkeypatch):
    monkeypatch.setitem(sb._SETTINGS, "growth.batch_size", (1, 32))
    monkeypatch.setitem(sb._SETTINGS, "selfbuild.step_size", (0.05, 0.5))
    lake = str(tmp_path / "lake.bin")
    src = sb.SettingsSource(lake, {"growth.batch_size": 8, "selfbuild.step_size": 0.1}, factor=2.0)
    moves = {
        c["id"]: c["value"] for c in src.candidates(None) if c["target"] == "growth.batch_size"
    }
    assert moves == {"growth.batch_size:up": 11, "growth.batch_size:down": 5}
    assert all(isinstance(v, int) for v in moves.values())
    frac = _cand("f", "growth.batch_size", sb.SETTING_KIND, 8.5)
    assert sb._setting_refusal(frac) == "value 8.5 is not a whole number"


def test_every_row_record_setting_writes_carries_its_kind(tmp_path, pinned):
    """The selector's load skips rows by "kind"; a row without one would be read as its state."""
    import json

    from snn_data_lake.substrate.home import load_selfbuild

    lake = str(tmp_path / "lake.bin")
    sb.record_setting(_cand("ok", NAME, sb.SETTING_KIND, 0.06), 0.05, 0, "settings", lake)
    assert json.loads(load_selfbuild(lake))["kind"] == sb.SETTING_KIND


# ---- the fold's cache (G10 prereg section 10, "REQUIRED before any long run"; E5.5) ----
def _uncached(lake):
    sb._FOLD_CACHE.clear()
    return sb.fold_settings(lake, INITIAL)


def _row(src, value, generation, lake):
    up = next(c for c in src.candidates(None) if c["id"] == f"{NAME}:up")
    return sb.record_setting(dict(up, value=value), up["before"], generation, "settings", lake)


def test_the_cached_fold_equals_a_whole_read_after_every_append(tmp_path, ranges):
    lake, src = _source(tmp_path)
    sel = sb.BrainNativeSelfBuildProposer(seed=0, repo=str(tmp_path), sources=[src], lake_path=lake)
    assert sb.fold_settings(lake, INITIAL) == (INITIAL, [])
    for g, v in enumerate((0.07, 0.08, 0.05, 0.09), start=1):
        _row(src, v, g, lake)
        sel._save()  # a learner-state record between rows, as the loop writes them
        cached = sb.fold_settings(lake, INITIAL)
        assert cached == _uncached(lake) and cached[0][NAME] == v


def test_a_second_fold_reads_only_the_frames_after_the_last_one(tmp_path, ranges, monkeypatch):
    from snn_data_lake.substrate.binlog import BinLog

    lake, src = _source(tmp_path)
    for g in range(1, 6):
        _row(src, 0.05 + g / 100, g, lake)
    sb.fold_settings(lake, INITIAL)
    seen, real = [], BinLog.replay_located

    def spy(self, start=None):
        for off, p in real(self, start):
            seen.append(off)
            yield off, p

    _row(src, 0.11, 6, lake)
    monkeypatch.setattr(BinLog, "replay_located", spy)
    values, rows = sb.fold_settings(lake, INITIAL)
    assert len(seen) == 2  # the last frame folded before, re-checked, and the new one
    assert values[NAME] == 0.11 and len(rows) == 6


def test_red_a_rewritten_or_truncated_archive_is_read_whole_again(tmp_path, ranges):
    from snn_data_lake.substrate import home

    lake, src = _source(tmp_path)
    for g in range(1, 4):
        _row(src, 0.05 + g / 100, g, lake)
    sb.fold_settings(lake, INITIAL)
    log = home._log(lake)
    first = next(iter(log.replay()))
    log.rewrite([first])  # os.replace: a new inode, one row left
    assert sb.fold_settings(lake, INITIAL) == _uncached(lake)
    assert len(sb.fold_settings(lake, INITIAL)[1]) == 1
    for g in range(2, 4):
        _row(src, 0.05 + g / 100, g, lake)
    sb.fold_settings(lake, INITIAL)
    size = (tmp_path / "lake.bin").stat().st_size
    with open(lake, "r+b") as f:  # same inode: drop the last frame, then append a different row
        f.truncate(size - 1)
    home._LOG_CACHE.clear()
    _row(src, 0.15, 9, lake)
    cached = sb.fold_settings(lake, INITIAL)
    assert cached == _uncached(lake) and cached[0][NAME] == 0.15


def test_a_row_appended_by_another_writer_is_folded(tmp_path, ranges):
    from snn_data_lake.substrate import home

    lake, src = _source(tmp_path)
    _row(src, 0.07, 1, lake)
    sb.fold_settings(lake, INITIAL)
    home._LOG_CACHE.clear()  # the next write goes through a second instance (another process)
    _row(src, 0.08, 2, lake)
    assert sb.fold_settings(lake, INITIAL) == _uncached(lake)
    assert sb.fold_settings(lake, INITIAL)[0][NAME] == 0.08


def test_red_a_lake_deleted_and_recreated_at_the_same_path_is_read_whole(tmp_path, ranges):
    """Lens B 2026-12-15: ext4 reuses the inode, and the new file can carry the old last frame
    at the old offset. The cache keys on the BinLog instance `_log` hands out, which a re-create
    rebuilds."""
    import json as _json
    import os

    from snn_data_lake.substrate import home

    lake = str(tmp_path / "lake.bin")
    state = b'{"state": 1}'

    def row(v):
        r = {"kind": sb.SETTING_KIND, "schema": sb.SETTING_SCHEMA, "name": NAME}
        r.update(before=0.05, after=v, generation=1, source="s")
        return _json.dumps(r, sort_keys=True).encode("ascii")

    for i in range(50):
        v = 0.01 + (i % 9) / 100
        home.save_selfbuild(row(v), lake)
        home.save_selfbuild(state, lake)
        assert sb.fold_settings(lake, INITIAL)[0][NAME] == v, i
        os.remove(lake)


def test_red_a_rewrite_through_the_same_instance_is_read_whole(tmp_path, ranges):
    """Lens B round 2: compaction rewrites through the shared BinLog, which stays current (not
    stale) and can keep the last frame at its offset; the cache must still read the file whole."""
    from snn_data_lake.substrate import home

    lake, src = _source(tmp_path)
    _row(src, 0.07, 1, lake)
    _row(src, 0.08, 2, lake)
    home.save_selfbuild(b'{"state": 1}', lake)
    assert sb.fold_settings(lake, INITIAL)[0][NAME] == 0.08
    log = home._log(lake)
    a, b, state = list(log.replay())
    log.rewrite([b, a, state])  # equal-size rows swapped: the last frame stays at its offset
    assert home._log(lake) is log and not log.stale()
    assert sb.fold_settings(lake, INITIAL) == _uncached(lake)
    assert sb.fold_settings(lake, INITIAL)[0][NAME] == 0.07


# ---- G10 prereg section 7, reds 5 and 10: a fresh process rebuilds from the archive alone ----
def _fresh_fold(lake):
    """The fold in a NEW process: no `_FOLD_CACHE`, no resident log, only the file."""
    import json
    import os
    import subprocess
    import sys

    code = (
        "import json, sys\n"
        "from snn_data_lake.infra import brain_native_selfbuild as sb\n"
        "print(json.dumps(sb.fold_settings(sys.argv[1], json.loads(sys.argv[2]))))\n"
    )
    env = dict(os.environ, SNDL_LIVE_HOME_GUARD="1")  # the guard explicit in the child (reviewer D)
    out = subprocess.run(
        [sys.executable, "-c", code, lake, json.dumps(INITIAL)],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(out.stdout.splitlines()[-1])


def _history(tmp_path):
    """A lake with three settings rows (a revert among them), the learner's record and a named
    state saved twice (superseded history for the compaction to drop); returns it and the
    pre-restart fold."""
    from snn_data_lake.substrate import home

    lake, src = _source(tmp_path)
    sel = sb.BrainNativeSelfBuildProposer(seed=0, repo=str(tmp_path), sources=[src], lake_path=lake)
    for g, v in enumerate((0.07, 0.09, 0.07), start=1):
        _row(src, v, g, lake)
        sel._save()
    for blob in (b"one", b"two"):
        assert home.save_named_state("g10.fixture", blob, path=lake)
    values, rows = sb.fold_settings(lake, INITIAL)
    assert values[NAME] == 0.07 and len(rows) == 3
    return lake, [values, rows]


def _drop_last_row(lake):
    from snn_data_lake.substrate import home

    log = home._log(lake)
    payloads = list(log.replay())
    last = max(i for i, p in enumerate(payloads) if b'"kind": "setting"' in bytes(p))
    log.rewrite(payloads[:last] + payloads[last + 1 :])


def test_red5_values_and_history_rebuilt_in_a_fresh_process_after_a_compaction_pass(
    tmp_path, ranges
):
    from snn_data_lake.substrate import home

    lake, before = _history(tmp_path)
    n = home._log(lake).count()
    home.KnowledgeLog(lake).consolidate([])  # the sleep tick's compaction pass
    assert home._log(lake).count() == n - 1  # it ran: the superseded named state is gone
    assert _fresh_fold(lake) == before
    _drop_last_row(lake)  # planted: a compaction that loses one archive row
    assert _fresh_fold(lake) != before  # the check fires


def test_red10_with_every_state_frame_deleted_the_archive_alone_rebuilds_every_value(
    tmp_path, ranges
):
    """Amendment N42 item 1: "the state frame" is every record of the arm's lake that is not a
    settings archive row: each `_T_STATE` frame, the learner's own record and any other row (here a
    fact and a growth record too), deleted together before the fresh process folds the archive."""
    from snn_data_lake.substrate import home

    lake, before = _history(tmp_path)
    assert home.KnowledgeLog(lake).append({"cue": ["g10"], "answer": "fixture."})
    assert home.save_growth(b"g10 fixture", path=lake)
    log = home._log(lake)

    def archive(p):
        return bytes(p[:1]) == home._T_SELFBUILD and b'"kind": "setting"' in bytes(p)

    rows = [p for p in log.replay() if archive(p)]
    others = {bytes(p[:1]) for p in log.replay() if not archive(p)}
    assert len(rows) == 3 and others == {
        home._T_STATE,
        home._T_SELFBUILD,
        home._T_FACT,
        home._T_GROWTH,
    }
    log.rewrite(rows)
    assert [bytes(p) for p in home._log(lake).replay()] == [bytes(p) for p in rows]
    assert _fresh_fold(lake) == before
    _drop_last_row(lake)  # planted: the archive itself loses a row
    assert _fresh_fold(lake) != before  # the check fires
