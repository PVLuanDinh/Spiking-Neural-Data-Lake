"""D3 Change A (gate before rule, PREREG A1 Q4 / A8): the hosted KernelLsmPool arms of the
determinism and replay gates, each with its red fired on the same pool. Written BEFORE the arms
exist (red first)."""

from snn_data_lake.gates import determinism_gate, replay_gate


def test_the_determinism_gate_holds_the_hosted_pool_equal_across_threads_and_its_float_red_fires():
    got = determinism_gate.pool_arm(percepts=32)
    assert {"P": determinism_gate.GATE_P, "threads": 1} in got["settings"]
    assert {"P": determinism_gate.GATE_P, "threads": 4} in got["settings"]
    assert got["equal"] is True, got
    # the red, through the SAME comparator family: the float-accumulation twin summed in an unseeded
    # order must change the continuation chain (recurrent_pool.check_r_b3_hosted_red)
    assert got["red_fired"] is True, got


def test_the_replay_gate_resumes_the_hosted_pool_byte_identically_and_its_reds_fire():
    got = replay_gate.run_pool_arm(pre_steps=12, post_steps=20)
    assert got == {
        "replay_equal": True,
        "reseed_diverged": True,
        "mismatch_refused": True,
    }, got


def test_a_failing_pool_arm_turns_each_gate_assert_red(monkeypatch):
    monkeypatch.setattr(
        determinism_gate, "thread_sweep", lambda bits, threads=None, **_: (True, 0.0, 0.0, "stub")
    )
    monkeypatch.setattr(
        determinism_gate,
        "pool_arm",
        lambda **_: {"settings": [], "equal": False, "red_fired": True},
    )
    assert determinism_gate.main(["--assert"]) == 1
    monkeypatch.setattr(
        determinism_gate,
        "pool_arm",
        lambda **_: {"settings": [], "equal": True, "red_fired": False},
    )
    assert determinism_gate.main(["--assert"]) == 1
    monkeypatch.setattr(
        replay_gate,
        "run_pool_arm",
        lambda **_: {"replay_equal": True, "reseed_diverged": False, "mismatch_refused": True},
    )
    assert replay_gate.main(["--assert"]) == 1
