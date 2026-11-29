"""D14: the reservoir rebuild gate is green on the brain's codec and red on a broken one."""

from snn_data_lake.gates import reservoir_rebuild_gate as G


def test_gate_green():
    assert G.self_check() == 0


def test_gate_reds_when_the_kernel_restore_is_dropped(monkeypatch):
    from snn_data_lake.gates import replay_gate

    monkeypatch.setattr(replay_gate, "restore", lambda blob, kt: {})  # mutant: runtime never seated
    assert G.self_check() == 1
