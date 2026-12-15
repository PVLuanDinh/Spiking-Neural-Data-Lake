"""Decision 2's trial-on-copy guard (P9e design r1 sections 1 and 8): reds G-R2 (planted
out-of-scope loss refused and journaled; an in-scope-only move applies), G-R5 (the live target
never moves) and the retry key, on a constructed carrier."""

import copy

import pytest

from snn_data_lake.growth import feed_readout as fr


class _Ledger:
    def __init__(self):
        self.rows = []

    def events(self):
        return list(self.rows)

    def record_event(self, row):
        self.rows.append(copy.deepcopy(row))


class _Reader:
    def __init__(self, pid, mark=0):
        self.problem_id, self.state_mark, self.solved = pid, mark, True


def _read(target, left):
    return {p: list(v) for p, v in target["answers"].items()}


def _flip(*items):
    def stage(trial):
        for p, i in items:
            trial["answers"][p][i] = not trial["answers"][p][i]
        return ()

    return stage


def _live():
    return {"answers": {"p": [True, True, False], "q": [True]}}


def _trial(live, ledger, stage, scope, key="k1", readers=None, params=None):
    return fr.trial_on_copy(
        "re_teach",
        live,
        stage,
        ledger,
        change_key=key,
        pool_tag="fixture",
        read_held=_read,
        readers=readers or [_Reader("p"), _Reader("q")],
        params={"item": 0} if params is None else params,
        scope=scope,
        n=3,
    )


def test_g_r2_out_of_scope_loss_is_refused_and_journaled():
    live, ledger = _live(), _Ledger()
    row = _trial(live, ledger, _flip(("p", 0), ("q", 0)), scope={"p": [0]})
    assert row["kind"] == "re_teach_hold" and row["verdict"] == "HOLD+VOID"
    assert row["lost"] == {"q": [0]}  # p's item 0 was in scope: not a loss
    cost = ledger.rows[-1]
    assert cost["kind"] == "trial_cost" and cost["verdict"] == "HOLD+VOID"
    assert cost["in_scope_moved"] == {"p": [0]} and cost["read_items"] == 8


def test_g_r2_twin_an_in_scope_only_move_applies():
    live, ledger = _live(), _Ledger()
    got = _trial(live, ledger, _flip(("p", 0)), scope={"p": [0]})
    assert got == ("APPLY", ["p", "q"], {"p": [True, True, False], "q": [True]})
    assert [r["kind"] for r in ledger.rows] == ["trial_cost"]


def test_g_r2_empty_scope_refuses_any_loss_and_wrong_to_right_is_not_one():
    ledger = _Ledger()
    assert _trial(_live(), ledger, _flip(("p", 2)), scope={})[0] == "APPLY"  # False -> True
    assert _trial(_live(), ledger, _flip(("p", 1)), scope={}, key="k2")["lost"] == {"p": [1]}


def test_g_r5_the_live_target_never_moves():
    live, ledger = _live(), _Ledger()
    snap = copy.deepcopy(live)
    _trial(live, ledger, _flip(("p", 0), ("q", 0)), scope={})
    _trial(live, ledger, _flip(("p", 2)), scope={}, key="k3")
    assert live == snap


def test_retry_key_refuses_an_unchanged_held_change_and_a_reader_change_reopens_it():
    live, ledger = _live(), _Ledger()
    _trial(live, ledger, _flip(("q", 0)), scope={})
    with pytest.raises(ValueError, match="is held and no reader changed"):
        _trial(live, ledger, _flip(("q", 0)), scope={})
    readers = [_Reader("p"), _Reader("q", mark=1)]
    assert (
        _trial(live, ledger, _flip(("q", 0)), scope={}, readers=readers)["kind"] == "re_teach_hold"
    )


def test_changed_params_reopen_a_held_change_and_set_params_hash_canonically():
    live, ledger = _live(), _Ledger()
    _trial(live, ledger, _flip(("q", 0)), scope={}, params={"items": {3, 1, 2}})
    with pytest.raises(ValueError, match="is held and no reader changed"):
        _trial(live, ledger, _flip(("q", 0)), scope={}, params={"items": {2, 3, 1}})
    row = _trial(live, ledger, _flip(("q", 0)), scope={}, params={"items": {1, 2}})
    assert row["kind"] == "re_teach_hold"


def test_g_r5_a_tuple_target_is_copied_as_one_object():
    shared = {"p": [True, True, False], "q": [True]}
    live, ledger = ({"answers": shared}, {"answers": shared}), _Ledger()

    def stage(trial):
        trial[0]["answers"]["q"][0] = False
        assert trial[1]["answers"] is trial[0]["answers"]  # shared stays shared on the copy
        return ()

    def read(target, left):
        return {p: list(v) for p, v in target[1]["answers"].items()}

    row = fr.trial_on_copy(
        "re_teach", live, stage, ledger, change_key="t", pool_tag="f", read_held=read,
        readers=[_Reader("p"), _Reader("q")], params=0, scope={}, n=0,
    )  # fmt: skip
    assert row["lost"] == {"q": [0]} and shared == {"p": [True, True, False], "q": [True]}


def test_scope_values_and_keys_are_validated():
    ledger = _Ledger()
    with pytest.raises(ValueError, match="not iterable"):
        _trial(_live(), ledger, _flip(), scope={"p": 0})
    with pytest.raises(ValueError, match="not an iterable of int"):
        _trial(_live(), ledger, _flip(), scope={"p": ["0"]})
    assert ledger.rows == []
    with pytest.raises(ValueError, match="did not judge"):
        _trial(_live(), ledger, _flip(), scope={"zz": [0]})


def test_unknown_kind_and_bad_scope_refuse_before_any_read():
    ledger = _Ledger()
    with pytest.raises(ValueError, match="not a guarded change kind"):
        fr.trial_on_copy(
            "teleport", _live(), _flip(), ledger, change_key="k", pool_tag="f",
            read_held=_read, readers=[], params=0, scope={}, n=0,
        )  # fmt: skip
    with pytest.raises(ValueError, match="scope is a dict"):
        _trial(_live(), ledger, _flip(), scope=None)
    assert ledger.rows == []


def test_guard_sites_are_honest_only_join_and_leave_are_wired():
    assert fr.guard_unwired() == [
        "consolidate",
        "feeding",
        "prune",
        "re_teach",
        "rule_step",
        "sleep_plasticity",
        "widen",
    ]
    for site in filter(None, fr.GUARDED_SITES.values()):
        mod, name = site.rsplit(".", 1)
        assert callable(getattr(__import__(f"snn_data_lake.{mod}", fromlist=[name]), name))
