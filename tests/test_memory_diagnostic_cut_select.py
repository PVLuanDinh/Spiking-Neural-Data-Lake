"""The causality check's registered cuts under a VACUITY PRECONDITION (reviewers A+B, 2026-12-12
05:44Z, ruling (i-a); record memory-diagnostic-causality-red-DESIGN-1211.md, dated line).

Registered cuts stay b + 8k (k = 1..3; 24/32/40 on the 48-event fixture). A cut is ADMISSIBLE when,
on the HONEST run alone, the mutation reaches the final W, the pool-act side tap replays (no tap
revision refusal), and pool-act's honest phi first differs at c - 1 -- where it first differs at c
the leaky-activity red (one-slot shift) has nothing to show and is vacuous by construction. A
registered cut that is not admissible steps DOWN within its own 8-step block (c - 7 .. c); a block
with no admissible cut fails the gate by name. With the T4 sign draw off (FINDING T4-ORACLE) the
fixture's 40 is vacuous and 38 is selected (sweep: /mnt/project-files/g3/
memdiag-cut-sweep-t4off-1212.json). The red catches a first difference at exactly c - 1 only; any
broader leak claim is its own owed row (B)."""

import contextlib

import pytest

from snn_data_lake.instruments import memory_diagnostic as md
from snn_data_lake.reservoir import recurrent_pool as rp

SHORT = {"candidate": "lsm", "config": rp.R_B5_PERSISTENCE_WITNESS, "form": "carried", "window": 16}
B = 16
REGISTERED = (24, 32, 40)


@pytest.fixture(scope="module")
def stream():
    s = md._synthetic_stream()
    s["final"] = dict(zip(("head", "dirty"), md._revision(), strict=True))
    return s


@pytest.fixture(scope="module")
def selected(stream):
    return md.select_cuts(stream, SHORT, b=B, registered=REGISTERED)


def test_cut_40_is_refused_as_vacuous_and_stepped_down_to_39(selected):
    # R3 DISPOSITION (2026-12-16, ORACLE-ROUTE-R3-1216.md sec 4): under production flags (main
    # parity) 40 is vacuous and 39 is admissible (cloud). The T4-off landing reading was 38 with 39
    # vacuous too (2026-12-12 sweep); it moved with the refit seed, not with the instrument.
    cuts, log = selected
    assert cuts == (24, 32, 39)
    assert [(r["registered"], r["selected"]) for r in log] == [(24, 24), (32, 32), (40, 39)]
    assert {s["cut"]: s["why"] for s in log[2]["steps"]} == {40: "vacuous"}


def test_the_leaky_activity_mutant_bites_at_the_selected_cut(stream, selected):
    cuts, _log = selected
    r = md.check_transport_causality(stream, SHORT, b=B, cuts=cuts, registered=True)
    assert r["verdict"], r
    assert r["red"]["leaky_activity"] == [True, True, True]
    assert r["red"]["leaky_tap"] == [True, True, True]


def test_the_precondition_reads_the_honest_run_only(stream, monkeypatch):
    """B: selection never reads whether the red fires -- with the planted leak made honest, the
    selection is the same."""
    monkeypatch.setattr(md, "_leaky_activity_tap", lambda: contextlib.nullcontext())
    monkeypatch.setattr(md, "_leaky_tap", lambda: contextlib.nullcontext())
    # re-pinned 2026-12-15 linux/cloud, refit_seed (oracle fix row step 3): was (24, 32, 38)
    # R3 DISPOSITION (2026-12-16): production flags select (24, 32, 39), the same as with the leaks
    # planted (the 2026-12-15 (24, 32, 40) was the refit_seed world)
    assert md.select_cuts(stream, SHORT, b=B, registered=REGISTERED)[0] == (24, 32, 39)


# R3 DISPOSITION (2026-12-16): under production flags 44 reaches the final W (no step), so the
# "did not reach" refusal is exercised on the landing row whose refit seeds make it fail to reach
@pytest.mark.usefixtures("landing_growth_live")  # R3: the dormant row, switched on
def test_a_precondition_refusal_is_inadmissible_and_steps_down(stream):
    """A: a cut whose mutation does not reach the final W (44 here) is inadmissible like a
    vacuous one; 44's block selects 43."""
    cuts, log = md.select_cuts(stream, SHORT, b=B, registered=(24, 32, 44))
    # re-pinned 2026-12-15 linux/cloud, refit_seed (oracle fix row step 3): was (24, 32, 41), with
    # 44, 43 and 42 "did not reach"; now 44 alone does not reach
    assert cuts == (24, 32, 43)
    assert {s["cut"]: s["why"] for s in log[2]["steps"]}[44] == "did not reach"


def test_a_block_with_no_admissible_cut_fails_the_gate(stream, monkeypatch):
    monkeypatch.setattr(md, "_first_diff", lambda a, b: None)  # every cut vacuous
    with pytest.raises(ValueError, match="no admissible cut"):
        md.select_cuts(stream, SHORT, b=B, registered=REGISTERED)
