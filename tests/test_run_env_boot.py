"""Reviewer B (2026-12-13, PR 75 Q1(b)): replay claims hold per (platform, interpreter build, torch
thread count), so a persisting boot records that env in the lake and names a mismatch at boot."""

import pytest

from snn_data_lake.engine import brain as brain_mod
from snn_data_lake.engine.brain import RUN_ENV_STATE, make_brain, run_env, run_env_diff
from snn_data_lake.substrate.home import load_state


def test_run_env_fields():
    env = run_env()
    assert set(env) == {
        "platform",
        "python",
        "free_threaded",
        "torch",
        "torch_threads",
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
    }
    assert env["free_threaded"] is True
    assert isinstance(env["torch_threads"], int) and env["torch_threads"] >= 1


def test_run_env_diff():
    cur = run_env()
    assert run_env_diff(None, cur) == []
    assert run_env_diff(dict(cur), cur) == []
    moved = {**cur, "torch_threads": cur["torch_threads"] + 1}
    assert run_env_diff(moved, cur) == ["torch_threads"]
    assert run_env_diff("junk", cur) == list(brain_mod._RUN_ENV_KEYS)


def test_thread_variables_recorded(monkeypatch):
    monkeypatch.setenv("OMP_NUM_THREADS", "3")
    monkeypatch.delenv("MKL_NUM_THREADS", raising=False)
    env = run_env()
    assert env["OMP_NUM_THREADS"] == "3" and env["MKL_NUM_THREADS"] is None
    assert run_env_diff({**env, "OMP_NUM_THREADS": "1"}, env) == ["OMP_NUM_THREADS"]


def _boot(capsys, persist=True):
    b = make_brain(seed=0, persist=persist)
    try:
        return b, capsys.readouterr().err
    finally:
        b.close()


def test_boot_records_names_and_flags_mismatch(capsys, monkeypatch):
    b, err = _boot(capsys)
    assert "run env: platform=" in err and "first naming boot" in err
    assert "RUN ENV MISMATCH" not in err
    assert load_state(RUN_ENV_STATE) == run_env() == b._run_env["current"]

    _, err = _boot(capsys)  # same env: no mismatch, no first-boot line
    assert "RUN ENV MISMATCH" not in err and "first naming boot" not in err

    real = run_env()
    moved = {**real, "torch_threads": real["torch_threads"] + 7}
    monkeypatch.setattr(brain_mod, "run_env", lambda: moved)
    b, err = _boot(capsys)
    assert "RUN ENV MISMATCH" in err and "torch_threads" in err
    assert b._run_env["mismatch"] == ["torch_threads"] and b._run_env["previous"] == real
    assert load_state(RUN_ENV_STATE) == moved  # this session's env is the one now on record


@pytest.mark.parametrize("persist", [False])
def test_non_persisting_boot_writes_and_names_nothing(capsys, persist):
    b, err = _boot(capsys, persist=persist)
    assert b._run_env is None and "run env:" not in err
    assert load_state(RUN_ENV_STATE) is None
