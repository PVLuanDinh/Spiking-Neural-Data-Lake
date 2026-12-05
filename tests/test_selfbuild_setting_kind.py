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
        "edit_fn": lambda root: None,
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


def test_with_no_settings_source_the_default_candidate_list_is_the_firewall_filter(tmp_path):
    sel = sb.BrainNativeSelfBuildProposer(seed=0, lake_path=str(tmp_path / "s.bin"))
    raw = [c for src in sel._sources[:2] for c in src.candidates(sel._repo)]
    expect = [c["id"] for c in raw if not sb._forbidden(c["target"])]
    assert [c["id"] for c in sel._candidates()] == expect
    assert not any(c.get("kind") == sb.SETTING_KIND for c in raw)
