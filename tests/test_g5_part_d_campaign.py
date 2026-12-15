"""G5 / T113 Part D D1's campaign instrument (evidence/g5-readout-variants.md,
amendment 2026-10-15 A2/A4).

The A4 reds pinned at test granularity. NOTHING here reads a registered seed block: the
fabricated records are fixtures, the real-path run uses fixture seeds (261003-261018) at
one epoch, and every live home is a decoy directory.
"""

import copy
import math
import os
import subprocess
import sys

import pytest

from snn_data_lake.instruments import g5_part_d_campaign as cp
from snn_data_lake.instruments import g5_part_d_cells as cells
from snn_data_lake.instruments.g5_readout_cells import LiveLakeMoved, circular_shift, load_records
from snn_data_lake.substrate import home

FIX = cp.FIXTURE_COHORT


# --------------------------------------------------------------------------------------------------
# isolation: importing the campaign must not reach the pool / cells graph (A2 D.1 isolation)
# --------------------------------------------------------------------------------------------------
def test_importing_the_campaign_reaches_no_pool_cells_or_torch():
    code = (
        "import sys; import snn_data_lake.instruments.g5_part_d_campaign; "
        "bad = [m for m in ('snn_data_lake.instruments.g5_readout_cells', "
        "'snn_data_lake.instruments.g5_part_d_cells', "
        "'snn_data_lake.instruments.carried_state_campaign', "
        "'torch') if m in sys.modules]; print(bad); sys.exit(1 if bad else 0)"
    )
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_an_unisolated_home_is_refused_before_anything_is_recorded(tmp_path, monkeypatch):
    called = []
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    with pytest.raises(home.LiveHomeRefused):
        cp.run_campaign(
            FIX,
            cp.FIXTURE_RESERVE,
            str(tmp_path / "d1.json"),
            live_home=str(tmp_path),  # the "isolated" home IS the live home
            recorder=called.append,
            controls=lambda: called.append("controls"),
        )
    assert called == []


# --------------------------------------------------------------------------------------------------
# the scalar receipt (A2 D.2 vacuity acceptance, A4's scalar red)
# --------------------------------------------------------------------------------------------------
def test_the_sub_tolerance_ramp_replays_exactly_but_is_not_material():
    ramp = [0.5 + i * 1e-9 for i in range(40)]
    r = cells.scalar_receipt(ramp, circular_shift(ramp), ["A"] * 40)
    assert r["f_exact"] == 1.0 and r["f_material"] == 0.0 and r["material"] is False


def test_a_materially_shifted_stream_opens_the_materiality_check():
    m = [0.0] * 20 + [1.0] * 20
    assert cells.scalar_receipt(m, circular_shift(m), ["A"] * 40)["material"] is True


@pytest.mark.parametrize("which", ["unshifted", "short", "nan", "missing"])
def test_a_wrong_delivered_replay_halts_the_instrument(which):
    m = [float(i) for i in range(12)]
    delivered = {
        "unshifted": m,
        "short": circular_shift(m)[:-1],
        "nan": [*circular_shift(m)[:-1], math.nan],
        "missing": None,
    }[which]
    with pytest.raises(cells.CellHalt):
        cells.scalar_receipt(m, delivered, ["A"] * 12)


def test_brain_shuf_is_the_literal_scalar_replay_on_the_real_cell_path():
    """RSTDP_BRAIN_SHUF receives exactly circular_shift of the m RSTDP_BRAIN delivered; the
    shifted-label producer arm is kept separately as RSTDP_BRAIN_LABELSHUF."""
    rec = cells.pd_cell(FIX[0], "S0C1", epochs=3, log=lambda *_: None)
    sc = rec["_receipts"]["scalar"]
    assert sc["delivered"] == circular_shift(sc["m"]) == sc["expected"]
    assert len(sc["answers"]) == len(sc["m"]) == len(sc["brain_answers"])
    assert {"RSTDP_D_SHUF", "RSTDP_BRAIN_LABELSHUF", "RSTDP_BRAIN_SHUF"} <= set(rec)
    assert set(rec["_reads"]) == set(cells._arms_of("S0C1"))


def test_a_late_vocabulary_future_label_halts_the_cell(monkeypatch):
    from snn_data_lake.instruments import taught_problems as tp

    problem = tp.PROBLEMS["i.S0C0"]
    real = problem.episodes

    def late(seed, split, **kw):
        eps = real(seed, split, **kw)
        if split != "future":
            return eps
        last = eps[0][-1]._replace(label="NEVER_TAUGHT")
        return [(*eps[0][:-1], last), *eps[1:]]

    monkeypatch.setattr(problem, "episodes", late)
    with pytest.raises(cells.CellHalt, match="late vocabulary"):
        cells.pd_cell(FIX[0], "S0C0", epochs=1, log=lambda *_: None)


def test_a_wrong_width_vector_anywhere_in_a_path_halts():
    bad = [
        [cells.Turn("t", [0.0] * cells.PD_H, False, None), cells.Turn("p", [0.0] * 8, True, "A")]
    ]
    with pytest.raises(cells.CellHalt):
        cells._check_widths({"carry": (bad, [])})


# --------------------------------------------------------------------------------------------------
# admission, preflight, the read
# --------------------------------------------------------------------------------------------------
def test_admission_refuses_spent_short_overlapping_and_unbound_registered_blocks():
    assert cp.admit(FIX, cp.FIXTURE_RESERVE) == "fixture"
    for args in (
        (FIX[:7], cp.FIXTURE_RESERVE, False),
        (FIX, FIX[:1], False),
        (range(11500, 11508), cp.D1_RESERVE, True),
        (cp.D1_CONFIRMATORY, cp.D1_RESERVE, False),
        (cp.D1_CONFIRMATORY, cp.D1_RESERVE, True),  # SOURCE_BINDING is None in this build
    ):
        with pytest.raises(cp.CampaignRefused):
            cp.admit(*args)


def test_the_readout_hold_refuses_the_confirmatory_block_even_bound_and_with_the_go(monkeypatch):
    _unspend_dev(monkeypatch)
    # AMD-6.11 lifted the hold; the mechanism stays and still refuses when a hold is set
    monkeypatch.setattr(cp, "READOUT_HOLD", "AMD-5 planted hold")
    ident = cp.source_identity()
    binding = {"sources": {f: ident[f]["lf"] for f in cp.BOUND_SOURCES}}
    with pytest.raises(cp.CampaignRefused, match="AMD-5"):
        cp.admit(cp.D1_CONFIRMATORY, cp.D1_RESERVE, True, binding=binding)


def test_a_matching_source_binding_admits_a_registered_block_only_with_the_go(monkeypatch):
    _unspend_dev(monkeypatch)
    monkeypatch.setattr(cp, "READOUT_HOLD", None)  # the path the hold's lifting reopens
    monkeypatch.setattr(cp, "env_key", lambda: cp.CAMPAIGN_ENV)
    ident = cp.source_identity()
    binding = {"sources": {f: ident[f]["lf"] for f in cp.BOUND_SOURCES}}
    assert cp.admit(cp.D1_CONFIRMATORY, cp.D1_RESERVE, True, binding=binding) == "registered"
    with pytest.raises(cp.CampaignRefused):
        cp.admit(cp.D1_CONFIRMATORY, cp.D1_RESERVE, False, binding=binding)
    stale = {"sources": {**binding["sources"], "instruments/g5_part_d_cells.py": "0" * 64}}
    with pytest.raises(cp.CampaignRefused):
        cp.admit(cp.D1_CONFIRMATORY, cp.D1_RESERVE, True, binding=stale)


def test_the_seed_constants_are_bound_by_value():
    """Reviewer fold: RESERVOIR_SEED_BASE / _MAX sit outside the factory functions' segments, so
    they are bound as their own assignment segments; editing either changes the bound hash."""
    import snn_data_lake

    root = os.path.dirname(snn_data_lake.__file__)
    base = cp._source_bytes(root, "engine/brain.py::RESERVOIR_SEED_BASE")
    assert base == b"RESERVOIR_SEED_BASE = 1_000_003"
    assert cp._source_bytes(root, "engine/brain.py::RESERVOIR_SEED_MAX").startswith(
        b"RESERVOIR_SEED_MAX = 999_999"
    )
    with pytest.raises(cp.CampaignRefused):
        cp._source_bytes(root, "engine/brain.py::NO_SUCH_NAME")


def test_the_behavioural_pin_covers_every_registered_seed_and_detects_a_changed_pool(monkeypatch):
    pin = cp.pool_pin()
    assert sorted(int(s) for s in pin) == sorted(cp.REGISTERED_POOL_SEEDS)
    assert len(set(pin.values())) == len(pin)  # every seed draws a different pool
    assert cp.pool_pin_ok({"pool_pin": pin})
    first = str(cp.REGISTERED_POOL_SEEDS[0])
    assert not cp.pool_pin_ok({"pool_pin": {**pin, first: pin[first] ^ 1}})
    assert (
        cp.pool_pin_ok(None) and cp.binding_ok()
    )  # AMD-6.5: the module's own binding matches this tree
    monkeypatch.setattr(cp, "SOURCE_BINDING", None)
    assert not cp.pool_pin_ok({"pool_pin": {}}) and not cp.pool_pin_ok(None) and not cp.binding_ok()


def test_source_identity_records_both_hashes_beside_the_amendment_witness():
    ident = cp.source_identity()
    assert set(ident) == set(cp.SOURCE_FILES)
    for v in ident.values():
        assert len(v["raw"]) == len(v["lf"]) == 64 and isinstance(v["matches_witness"], bool)


@pytest.mark.parametrize(
    "mutation",
    [
        lambda r: r.pop(FIX[0]),
        lambda r: r[FIX[0]].pop("AII"),
        lambda r: r[FIX[1]]["S0C1"].pop("RSTDP_D_SHUF"),
        lambda r: [r[s]["S0C1"].pop("PC") for s in r],
        lambda r: r[FIX[0]]["S1C1"].__setitem__("SOM", 0.5),
        lambda r: r[FIX[0]]["S0C1"].__setitem__("SOM_CTRL", 0.99),
        lambda r: r[FIX[2]]["S0C0"].__setitem__("RSTDP_NOTUNE", float("inf")),
        lambda r: r[FIX[0]]["S0C1"]["_cert"].__setitem__("expansion_solves_s0c1_at_64", None),
        lambda r: r[FIX[0]]["S1C0"]["_cert"].pop("stateless_solved_s1"),
        lambda r: r[FIX[0]]["S0C1"]["_reads"].pop("DELTA"),
        lambda r: r[FIX[0]]["S0C1"]["_receipts"]["scalar"].pop("material"),
    ],
)
def test_preflight_refuses_every_incomplete_record(mutation):
    r = cp.fake_records()
    cp.preflight(copy.deepcopy(r), list(FIX))
    mutation(r)
    with pytest.raises(cp.CampaignRefused):
        cp.preflight(r, list(FIX))


def test_the_read_applies_the_certificates_and_both_refusals():
    q = []
    assert cp.verdict(cp.fake_records(), log=q.append)["PD-R1"] is True
    r = cp.fake_records()
    r[FIX[7]]["S0C1"]["_cert"]["expansion_solves_s0c1_at_64"] = False  # ALL seeds must certify
    assert cp.verdict(r, log=q.append)["PD-R2"]["S0C1"] is None
    r = cp.fake_records()
    r[FIX[3]]["S1C1"]["_cert"]["stateless_solved_s1"] = True  # ANY seed halts
    v = cp.verdict(r, log=q.append)
    assert v["halted"] is True and "S1" in v["HALT"]
    assert cp.verdict(cp.fake_records(material=False), log=q.append)["PD-R1"] == "REFUSED"
    v = cp.verdict(cp.fake_records(label_vacuous=True), log=q.append)
    assert v["PD-R3"]["DELTA"] == "REFUSED" and v["PD-R1"] is True
    assert cp.verdict(cp.fake_records(gaps={}), log=q.append)["halted"] is True  # PD-R0 NOT MET


def test_the_ledger_must_follow_the_ordered_reserve():
    assert cp.accepted_seeds([1, 2, 3], [7, 8], [[2, 2, 7, "a"], [2, 7, 8, "b"]]) == [1, 8, 3]
    with pytest.raises(cp.CampaignRefused):
        cp.accepted_seeds([1, 2, 3], [7, 8], [[2, 2, 8, "a"]])


# --------------------------------------------------------------------------------------------------
# the whole campaign on decoy homes
# --------------------------------------------------------------------------------------------------
@pytest.fixture
def decoy(tmp_path):
    live = tmp_path / "live"
    live.mkdir()
    (live / "brain_lake.bin").write_bytes(b"live")
    with home.throwaway_home(live_home=str(live), parent=str(tmp_path)):
        yield str(live), str(tmp_path / "d1.json")


def test_an_instrument_failure_is_replaced_whole_and_persisted_with_the_ledger(decoy):
    live, out = decoy
    fake = cp.fake_records(seeds=(*FIX, *cp.FIXTURE_RESERVE))

    def recorder(s):
        if s in (FIX[1], cp.FIXTURE_RESERVE[0]):
            raise cells.CellHalt("planted")
        return copy.deepcopy(fake[s])

    v = cp.run_campaign(
        FIX,
        cp.FIXTURE_RESERVE,
        out,
        live_home=live,
        recorder=recorder,
        controls=lambda: None,
        log=lambda *_: None,
    )
    assert v["PD-R0"] is True
    back = load_records(out)
    assert [e[:3] for e in back["replaced"]] == [
        [FIX[1], FIX[1], cp.FIXTURE_RESERVE[0]],
        [FIX[1], cp.FIXTURE_RESERVE[0], cp.FIXTURE_RESERVE[1]],
    ]
    prov = back["recorded"]["provenance"]
    assert prov["accepted"][1] == cp.FIXTURE_RESERVE[1] and prov["controls_ran_first"] is True
    assert (
        prov["source_binding"] == cp.SOURCE_BINDING
    )  # AMD-6.5's binding, recorded even on fixtures
    assert "T117a" in prov["expires"]  # AMD-1 C1's expiry rides on every record
    assert cp.record_citable(out) == (True, [])
    text = cp.result_text(out, v)
    assert cp.D1_CLAIM in text and "T117a" in text and "sha256" in text


def test_a_record_stops_being_citable_once_a_bound_source_changes(decoy, monkeypatch):
    """AMD-1 C1 (reviewers A and B): T117a will change a bound source, and from then on an earlier
    D1 record refuses citation until it is re-read."""
    live, out = decoy
    fake = cp.fake_records()
    cp.run_campaign(
        FIX,
        cp.FIXTURE_RESERVE,
        out,
        live_home=live,
        recorder=lambda s: copy.deepcopy(fake[s]),
        controls=lambda: None,
        log=lambda *_: None,
    )
    real = cp.source_identity()

    def grown():
        out_ = copy.deepcopy(real)
        out_["reservoir/recurrent_pool.py"]["lf"] = "0" * 64
        return out_

    monkeypatch.setattr(cp, "source_identity", grown)
    assert cp.record_citable(out) == (False, ["reservoir/recurrent_pool.py"])


def test_an_exhausted_reserve_stops_the_campaign(decoy):
    live, out = decoy

    def recorder(s):
        raise cells.CellHalt("always")

    with pytest.raises(cells.CellHalt):
        cp.run_campaign(
            FIX,
            cp.FIXTURE_RESERVE[:2],
            out,
            live_home=live,
            recorder=recorder,
            controls=lambda: None,
            log=lambda *_: None,
        )
    assert not os.path.exists(out)  # nothing persisted, so no verdict


def test_a_live_home_change_halts_even_when_hidden_by_an_instrument_failure(decoy):
    live, out = decoy
    fake = cp.fake_records()

    def touch_then_fail(s):
        with open(os.path.join(live, "brain_lake.bin"), "ab") as f:
            f.write(b"!")
        raise cells.CellHalt("hides the write")

    with pytest.raises(LiveLakeMoved):
        cp.run_campaign(
            FIX,
            cp.FIXTURE_RESERVE,
            out,
            live_home=live,
            recorder=touch_then_fail,
            controls=lambda: None,
            log=lambda *_: None,
        )

    def touch_in_controls():
        with open(os.path.join(live, "brain_lake.bin"), "ab") as f:
            f.write(b"?")

    with pytest.raises(LiveLakeMoved):
        cp.run_campaign(
            FIX,
            cp.FIXTURE_RESERVE,
            out,
            live_home=live,
            recorder=lambda s: copy.deepcopy(fake[s]),
            controls=touch_in_controls,
            log=lambda *_: None,
        )


def test_a_failing_constructed_control_stops_the_campaign_before_recording(decoy):
    live, out = decoy
    called = []

    def bad_controls():
        raise AssertionError("a control did not fire")

    with pytest.raises(AssertionError):
        cp.run_campaign(
            FIX,
            cp.FIXTURE_RESERVE,
            out,
            live_home=live,
            recorder=called.append,
            controls=bad_controls,
            log=lambda *_: None,
        )
    assert called == []


def test_the_real_cell_path_runs_end_to_end_on_fixture_seeds(decoy):
    """One epoch, fixture RNG seeds: the assembled instrument records all five cells, persists,
    re-reads and reads. The numbers are fixture diagnostics, never data."""
    live, out = decoy
    v = cp.run_campaign(
        FIX,
        cp.FIXTURE_RESERVE,
        out,
        epochs=1,
        live_home=live,
        controls=lambda: None,
        log=lambda *_: None,
    )
    assert "cert" in v and isinstance(v["halted"], bool)
    back = load_records(out)
    recs = back["recorded"]["records"]
    assert sorted(int(s) for s in recs) == list(FIX) and back["replaced"] == []
    for cell in cp.CELLS:
        r = recs[str(FIX[0])][cell]
        assert set(k for k in r if not k.startswith("_")) == set(cells._arms_of(cell))
        assert r["_receipts"]["scalar"]["delivered"] == circular_shift(
            r["_receipts"]["scalar"]["m"]
        )


def test_the_constructed_controls_pass_on_this_build():
    assert cp.constructed_controls() is True


def test_the_cli_refuses_a_registered_block_and_needs_out():
    assert (
        cp.main(
            ["--seeds", "11410", "11417", "--reserve", "11418", "11425", "--out", "x", "--lead-go"]
        )
        == 2
    )
    assert cp.main(["--fixture"]) == 2


# AMD-4 review folds (reviewers A and B, 2026-12-05): the dev block is gated on its board
# claim, decides no hypothesis, and every dev seed a run touches is EXPOSED.
def _bound(monkeypatch):
    ident = cp.source_identity()
    binding = {"sources": {f: ident[f]["lf"] for f in cp.BOUND_SOURCES}}
    monkeypatch.setattr(cp, "SOURCE_BINDING", binding)
    monkeypatch.setattr(cp, "DEV_PAUSE", None)  # the dev path a lifted AMD-5 pause reopens
    return binding


def test_amd5_pauses_every_dev_run_that_spends_a_dev_seed(monkeypatch):
    _unspend_dev(monkeypatch)
    binding = _bound(monkeypatch)
    monkeypatch.setattr(cp, "DEV_PAUSE", "AMD-5 planted pause")
    with pytest.raises(cp.CampaignRefused, match="AMD-5"):
        cp.admit(cp.D1_DEV, cp.D1_DEV_RESERVE, True, binding=binding)
    assert cp.admit(cp.FIXTURE_COHORT, cp.FIXTURE_RESERVE) == "fixture"  # fixture seeds still run


def test_amd6_lifts_the_dev_pause_keeps_the_hold_and_binds_the_es1_reader(monkeypatch):
    _unspend_dev(monkeypatch)
    assert cp.DEV_PAUSE is None  # AMD-6.11 later lifted READOUT_HOLD (test below)
    assert "readout/event_code.py" in cp.BOUND_SOURCES
    # the pause is gone, but a dev run still needs the lead's go and a matching binding
    with pytest.raises(cp.CampaignRefused, match="lead"):
        cp.admit(cp.D1_DEV, cp.D1_DEV_RESERVE, False, binding=None)
    with pytest.raises(cp.CampaignRefused, match="source binding"):
        cp.admit(cp.D1_DEV, cp.D1_DEV_RESERVE, True, binding={"sources": {}})
    binding = _bound(monkeypatch)
    assert cp.admit(cp.D1_DEV, cp.D1_DEV_RESERVE, True, binding=binding) == "dev"
    with pytest.raises(cp.CampaignRefused, match="AMD-6"):  # the confirmatory stays held
        cp.admit(cp.D1_CONFIRMATORY, cp.D1_RESERVE, True, binding=binding)


def test_amd6_preflight_refuses_a_record_whose_reader_map_is_not_amd6s():
    recs = cp.fake_records()
    s0 = cp.FIXTURE_COHORT[0]
    recs[s0]["S0C1"]["_receipts"]["readers"]["RSTDP_D"]["reader"] = "SpikingInteractionLearner"
    with pytest.raises(cp.CampaignRefused, match="reader map"):
        cp.preflight(recs, list(cp.FIXTURE_COHORT))
    del recs[s0]["S1C0"]["_receipts"]["readers"]
    with pytest.raises(cp.CampaignRefused, match="reader map"):
        cp.preflight(recs, list(cp.FIXTURE_COHORT))


def test_a_dev_block_is_refused_until_the_board_claim_is_recorded(monkeypatch):
    _unspend_dev(monkeypatch)
    binding = _bound(monkeypatch)
    assert cp.DEV_BOARD_CLAIM["line"] == 46  # the claim this build records
    monkeypatch.setattr(cp, "DEV_BOARD_CLAIM", None)
    with pytest.raises(cp.CampaignRefused, match="not claimed"):
        cp.admit(cp.D1_DEV, cp.D1_DEV_RESERVE, True, binding=binding)
    monkeypatch.setattr(cp, "DEV_BOARD_CLAIM", {"date": "2026-12-05", "revision": "test"})
    assert cp.admit(cp.D1_DEV, cp.D1_DEV_RESERVE, True, binding=binding) == "dev"
    for cohort, reserve in (
        (cp.D1_DEV, cp.D1_RESERVE),  # mixed with the held reserve
        ((*cp.D1_DEV[:7], cp.D1_CONFIRMATORY[0]), cp.D1_DEV_RESERVE),  # mixed cohort
        (cp.D1_DEV_RESERVE, cp.D1_DEV),  # reserve used as the cohort
        (cp.D1_DEV, cp.D1_DEV_RESERVE[1:]),  # reserve not drawn in order
    ):
        with pytest.raises(cp.CampaignRefused):
            cp.admit(cohort, reserve, True, binding=binding)
    with pytest.raises(cp.CampaignRefused):
        cp.admit(cp.D1_DEV, cp.D1_DEV_RESERVE, False, binding=binding)  # still needs the go
    monkeypatch.setattr(cp, "EXPOSED", (cp.D1_DEV[0],))
    with pytest.raises(cp.CampaignRefused, match="never run again"):
        cp.admit(cp.D1_DEV, cp.D1_DEV_RESERVE, True, binding=binding)


def test_a_dev_seed_never_reaches_a_registered_verdict():
    with pytest.raises(cp.CampaignRefused, match="decide no hypothesis"):
        cp.verdict(cp.fake_records(seeds=cp.D1_DEV), log=lambda *_: None)
    mixed = (*cp.D1_CONFIRMATORY[:7], cp.D1_DEV_RESERVE[0])
    with pytest.raises(cp.CampaignRefused, match="decide no hypothesis"):
        cp.verdict(cp.fake_records(seeds=mixed), log=lambda *_: None)


def test_a_dev_run_writes_only_a_diagnostic_and_exposes_every_seed_it_touched(decoy, monkeypatch):
    _unspend_dev(monkeypatch)
    live, out = decoy
    _bound(monkeypatch)
    monkeypatch.setattr(cp, "DEV_BOARD_CLAIM", {"date": "2026-12-05", "revision": "test"})
    monkeypatch.setattr(cp, "pool_pin_ok", lambda binding=None: True)
    fake = cp.fake_records(seeds=(*cp.D1_DEV, *cp.D1_DEV_RESERVE))

    def recorder(s):
        if s == cp.D1_DEV[2]:
            raise cells.CellHalt("planted")
        return copy.deepcopy(fake[s])

    v = cp.run_campaign(
        cp.D1_DEV,
        cp.D1_DEV_RESERVE,
        out,
        live_home=live,
        lead_go=True,
        recorder=recorder,
        controls=lambda: None,
        log=lambda *_: None,
    )
    assert v["dev_diagnostic"] is True and not any(k.startswith("PD-R") for k in v)
    prov = load_records(out)["recorded"]["provenance"]
    assert prov["kind"] == "dev" and prov["dev_board_claim"]["revision"] == "test"
    assert prov["instrument_limit"] == cp.INSTRUMENT_LIMIT
    assert prov["instrument_limit_amd6"] == cp.INSTRUMENT_LIMIT_AMD6
    # the failed seed and the reserve seed drawn for it are exposed; no further reserve was drawn
    assert prov["exposed_on_use"] == sorted((*cp.D1_DEV, cp.D1_DEV_RESERVE[0]))
    with pytest.raises(cp.CampaignRefused, match="no D1 result"):
        cp.result_text(out, v)


def test_amd67_pool_pin_is_keyed_by_environment_complete_and_an_unbound_env_refuses(monkeypatch):
    # AMD-6.7 (2026-12-15): each environment needs its own bound, complete pin
    full = {str(s): 7 for s in cp.REGISTERED_POOL_SEEDS}
    assert cp.platform_pin(env="linux|numpy2.5.5") == cp.SOURCE_BINDING["pool_pin"]
    assert cp.platform_pin(env="win32|numpy2.5.1") is None
    monkeypatch.setattr(cp, "pool_pin", lambda seeds=None: dict(full))
    assert cp.pool_pin_ok(env="win32|numpy2.5.1") is False  # unbound: never admitted
    monkeypatch.setattr(cp, "POOL_PIN_BY_ENV", {"win32|numpy2.5.1": "pool_pin_w"})
    monkeypatch.setattr(cp, "SOURCE_BINDING", {**cp.SOURCE_BINDING, "pool_pin_w": full})
    assert cp.pool_pin_ok(env="win32|numpy2.5.1") is True
    one = {"11410": 7}  # an incomplete pin refuses even when every listed seed matches
    monkeypatch.setattr(cp, "SOURCE_BINDING", {**cp.SOURCE_BINDING, "pool_pin_w": one})
    assert cp.pool_pin_ok(env="win32|numpy2.5.1") is False
    bad = {**full, "11410": True}  # a bool is not a crc
    monkeypatch.setattr(cp, "SOURCE_BINDING", {**cp.SOURCE_BINDING, "pool_pin_w": bad})
    assert cp.pool_pin_ok(env="win32|numpy2.5.1") is False


def test_pin_diff_names_each_seed_whose_draws_differ(monkeypatch):
    want = cp.SOURCE_BINDING["pool_pin"]
    moved = {**want, "11410": want["11410"] ^ 1}
    monkeypatch.setattr(cp, "pool_pin", lambda seeds=None: dict(moved))
    assert cp.pin_diff(env="linux|numpy2.5.5") == {
        "11410": {"want": want["11410"], "got": want["11410"] ^ 1}
    }
    monkeypatch.setattr(cp, "pool_pin", lambda seeds=None: dict(want))
    assert cp.pin_diff(env="linux|numpy2.5.5") == {}


def test_amd610_win32_pin_differs_from_linux_only_at_11515_and_is_complete():
    # AMD-6.10 (2026-12-15): the PC's pin_diff named 11515 alone (w_in only)
    lin = cp.platform_pin(env="linux|numpy2.5.5")
    win = cp.platform_pin(env="win32|numpy2.5.5")
    assert cp._complete_pin(win) and lin is cp.SOURCE_BINDING["pool_pin"]
    assert {s for s in lin if lin[s] != win[s]} == {"11515"}
    assert win["11515"] == 1635786979
    assert len(set(win.values())) == len(win)  # AMD-4.1: the draws still differ pairwise
    assert cp.platform_pin(env="win32|numpy2.5.1") is None  # still unbound


def test_amd610_admission_call_reads_the_win32_pin_on_win32(monkeypatch):
    win = cp.SOURCE_BINDING["pool_pin_win32"]
    monkeypatch.setattr(cp, "env_key", lambda: "win32|numpy2.5.5")
    monkeypatch.setattr(cp, "pool_pin", lambda seeds=None: dict(win))
    assert cp.pool_pin_ok() is True and cp.pin_diff() == {}
    monkeypatch.setattr(cp, "pool_pin", lambda seeds=None: dict(cp.SOURCE_BINDING["pool_pin"]))
    assert cp.pool_pin_ok() is False and set(cp.pin_diff()) == {"11515"}


def _unspend_dev(monkeypatch):
    # the dev block ran on 2026-12-15 (EXPOSED/SPENT):
    # pre-run admission tests read the ledger as it stood
    dev = set(cp.D1_DEV_SEEDS) | set(cp.D1_CONFIRMATORY) | set(cp.D1_RESERVE)  # both ran 2026-12-15
    monkeypatch.setattr(cp, "EXPOSED", tuple(s for s in cp.EXPOSED if s not in dev))
    monkeypatch.setattr(cp, "SPENT", tuple(s for s in cp.SPENT if s not in dev))


def test_the_2026_12_15_dev_run_exposed_its_cohort_and_the_reserve_is_spent_unseen():
    assert set(cp.D1_DEV) <= set(cp.EXPOSED) and set(cp.D1_DEV_RESERVE) <= set(cp.SPENT)
    with pytest.raises(cp.CampaignRefused, match="never run again"):
        cp.admit(cp.D1_DEV, cp.D1_DEV_RESERVE, True)


def test_main_ends_a_dev_run_on_its_records_without_a_result_record(monkeypatch, tmp_path):
    # the PC dev run raised CampaignRefused in result_text after recording (exit 1)
    import contextlib

    from snn_data_lake.substrate import home

    monkeypatch.setattr(cp, "admit", lambda *a, **k: "dev")
    monkeypatch.setattr(cp, "run_campaign", lambda *a, **k: {"dev_diagnostic": True})
    monkeypatch.setattr(home, "throwaway_home", lambda parent=None: contextlib.nullcontext())
    out = str(tmp_path / "d.json")
    argv = ["--seeds", "11510", "11517", "--reserve", "11518", "11525", "--out", out, "--lead-go"]
    assert cp.main(argv) == 0
    assert not (tmp_path / "d.json.result.md").exists()


def test_amd611_lifts_the_hold_and_admits_a_registered_block_only_in_the_campaign_env(monkeypatch):
    _unspend_dev(monkeypatch)
    assert cp.READOUT_HOLD is None and cp.CAMPAIGN_ENV == "win32|numpy2.5.5"
    assert cp.binding_ok()
    block = (cp.D1_CONFIRMATORY, cp.D1_RESERVE)
    monkeypatch.setattr(cp, "env_key", lambda: "linux|numpy2.5.5")
    with pytest.raises(cp.CampaignRefused, match="one environment per campaign"):
        cp.admit(*block, True)
    monkeypatch.setattr(cp, "env_key", lambda: "win32|numpy2.5.5")
    assert cp.admit(*block, True) == "registered"
    with pytest.raises(cp.CampaignRefused, match="lead's written go"):
        cp.admit(*block, False)
    # fixtures run anywhere
    assert cp.admit(cp.FIXTURE_COHORT, cp.FIXTURE_RESERVE, False) == "fixture"


def test_amd611_self_check_passes_in_the_campaign_env(monkeypatch):
    # code-lens fold: with the hold lifted, the self-check's unbound-block probe must not lean on it
    monkeypatch.setattr(cp, "env_key", lambda: cp.CAMPAIGN_ENV)
    assert cp.self_check()


def test_the_confirmatory_block_and_its_reserve_are_spent_after_the_2026_12_15_read():
    assert set(cp.D1_CONFIRMATORY) | set(cp.D1_RESERVE) <= set(cp.SPENT)
    with pytest.raises(cp.CampaignRefused, match="never run again"):
        cp.admit(cp.D1_CONFIRMATORY, cp.D1_RESERVE, True)


# ---- AMD-L2 (2026-12-15): the engine ladder's delay cells beside PD_CELLS, never in it ----
def test_l2_cells_restore_the_registry_and_refuse_others(monkeypatch):
    import pytest

    from snn_data_lake.instruments import g5_part_d_campaign as cm
    from snn_data_lake.instruments import g5_part_d_cells as pc

    before, arms_of = dict(pc.PD_CELLS), pc._arms_of
    with pytest.raises(ValueError, match="not an L2 cell"):
        cm.pd_cell_f(261003, "S1C0")

    def boom(seed, cell, log=None, **kw):
        assert pc.PD_CELLS[cell] == "i.S1C0.f16" and pc._arms_of(cell) == list(cm.L2_ARMS)
        assert pc._arms_of("S0C1") == arms_of("S0C1")
        raise RuntimeError("boom")

    monkeypatch.setattr(pc, "pd_cell", boom)
    with pytest.raises(RuntimeError, match="boom"):
        cm.pd_cell_f(261003, "S1C0.f16")
    assert pc.PD_CELLS == before and pc._arms_of is arms_of


def test_l2_cell_reproduces_the_row_b_screen_row():
    """Fixture 261003, S1C0 F=4: the row B screen's row (PR 25 1eee6248, rowB-screen/rows.jsonl)."""
    from snn_data_lake.instruments import g5_part_d_campaign as cm
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        rec = cm.pd_cell_f(261003, "S1C0.f4", log=lambda *_: None)
    got = {a: float(rec[a]) for a in cm.L2_ARMS}
    assert got == {
        "RSTDP_D": 0.84375,
        "RSTDP_BRAIN": 0.875,
        "RSTDP_BRAIN_SHUF": 0.5,
        "RSTDP_D@reset": 0.5,
        "RSTDP_D@neuter_carry": 0.84375,
        "RSTDP_D@neuter_reset": 0.5,
    }
