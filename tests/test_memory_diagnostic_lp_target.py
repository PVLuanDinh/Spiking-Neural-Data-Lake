"""Reds' intents (reviewers A+B, 2026-12-12 ~07:00Z): the LP-sensitive red's target row is chosen by
an admissibility precondition read on the HONEST run, the (i-a) pattern of the causality cuts.

Win32 finding (landing lane, lp_probe 1212): with T4 off the honest gate stays OPEN through
refit 20 (event 96) and closes at refit 21 (event 100), so LP planted at rows 72/76/80 lands on
open refits and can flip nothing: the red was vacuous there. On linux the gate closes at refit 8
(event 48).

Rule under test (`md.select_lp_target`): start at the registered row, step by the stream's
refit_every, and take the first T whose rows T-8, T-4 and T all land on refits where the honest gate
(no LP planted) is CLOSED, with room for the flips after T. Nothing about the leak's own outcome is
read. Every call logs registered, selected and refusals; an empty block raises REFUSED.

The win32 trajectory is simulated here by holding the gate open for the first 21 refits."""

import pytest

import snn_data_lake.instruments.memory_diagnostic as md

WIN32_CLOSE_REFIT = 21  # lp_probe win32, T4 off: verdict 1 through refit 20, closes at refit 21


def _win32_like(monkeypatch):
    real = md.feed_and_decide

    def gate(stop, trajectory, region="cortex"):
        verdict, refused = real(stop, trajectory, region)
        return (True if len(trajectory) <= WIN32_CLOSE_REFIT else verdict), refused

    monkeypatch.setattr(md, "feed_and_decide", gate)


def test_linux_selects_the_registered_rows():
    assert md.select_lp_target("a", "live")[0] == 80
    assert md.select_lp_target("a", "causal")[0] == 80
    assert md.select_lp_target("f64", "live")[0] == 92


def test_a_gate_open_through_refit_20_moves_the_target_past_the_closure(monkeypatch):
    _win32_like(monkeypatch)
    target, log = md.select_lp_target("a", "live")
    assert target == 108  # rows 100/104/108 all on closed refits
    assert (80, "gate open") in log["refused"]
    assert md._lp_sensitive_red("a", "live")  # the red bites at the selected row


def test_the_fixed_row_is_vacuous_under_the_win32_gate(monkeypatch):
    """The mutant (the pre-fix fixed target 80) says no under the win32-like gate."""
    _win32_like(monkeypatch)
    assert not md._lp_sensitive_red("a", "live", target=80)


def test_the_precondition_reads_the_honest_run_only(monkeypatch):
    seen = []
    real = md.replay

    def spy(stream, arm, mode="causal", **kw):
        rows = stream["sleep"] if mode == "live" else stream["events"]
        field = "live_lp" if mode == "live" else "causal_lp"
        seen.append(any(r.get(field) for r in rows))
        return real(stream, arm, mode, **kw)

    monkeypatch.setattr(md, "replay", spy)
    md.select_lp_target("a", "live")
    assert seen and not any(seen)  # no planted LP in any replay the selection reads


def test_an_empty_block_fails_loudly(monkeypatch):
    monkeypatch.setattr(md, "feed_and_decide", lambda stop, trajectory, region="cortex": (True, 0))
    with pytest.raises(ValueError, match="REFUSED: no admissible LP target"):
        md.select_lp_target("a", "live")
