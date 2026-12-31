"""The daemon restarts itself on a new commit, and on nothing else."""

import inspect

from snn_data_lake.engine import learn_daemon


def _heads(monkeypatch, *answers):
    left = list(answers)
    monkeypatch.setattr(learn_daemon, "_head", lambda: left.pop(0))


def test_no_answer_from_git_is_not_a_new_commit(monkeypatch):
    """`_head()` answers "" when git fails or takes over 15 s; that ended the running brain
    (reviewers B and C, 2026-12-31)."""
    _heads(monkeypatch, "", "aaa", "bbb")
    assert learn_daemon._new_commit("aaa") == (False, "aaa")
    assert learn_daemon._new_commit("aaa") == (False, "aaa")
    assert learn_daemon._new_commit("aaa") == (True, "aaa")


def test_a_start_without_an_answer_takes_the_first_one(monkeypatch):
    _heads(monkeypatch, "", "aaa", "bbb")
    assert learn_daemon._new_commit("") == (False, "")
    assert learn_daemon._new_commit("") == (False, "aaa")
    assert learn_daemon._new_commit("aaa") == (True, "aaa")


def test_the_loop_asks_through_it():
    loop = inspect.getsource(learn_daemon.main)
    assert "new, start_head = _new_commit(start_head)" in loop and "_head() !=" not in loop
