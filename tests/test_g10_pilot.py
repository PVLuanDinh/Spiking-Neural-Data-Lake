"""G10 stream pilot runner, slice 1 (design g10-pilot-runner-DESIGN-1215 r2): pins, refusals and
the LOOP A/A + redraw wrapper, on a fixture binder. No Brain."""

import pytest

from snn_data_lake.infra import brain_native_selfbuild as sb
from snn_data_lake.instruments import g10_arms as ga
from snn_data_lake.instruments import g10_pilot as gp


def _run(tmp_path, spec=None, make=None, seed=1, done=(), save=None):
    spec = spec or gp.fixture_spec()
    binders = {}

    def default(arm, world):
        binders[arm] = gp.FixtureLoopBinder(gp.RATE, best=0.03, shifted=0.15, shift_at=2)
        return binders[arm]

    lake = lambda arm: str(tmp_path / f"{arm}.bin")  # noqa: E731
    out = gp.run_seed(spec, seed, make or default, lake, done=done, save=save)
    return out, binders


def test_the_arms_run_in_e3_order_and_only_loop_reads_aa_and_redraw(tmp_path):
    out, binders = _run(tmp_path)
    assert list(out["arms"]) == list(gp.ARMS) and out["world"] == 100 and out["void"] is None
    made = [r["generation"] for r in out["arms"]["LOOP"] if r["id"]]
    assert (
        made and [r["generation"] for r in out["loop_reads"]] == made
    )  # one pair per decision MADE
    calls = binders["LOOP"].calls
    for g in made:  # keep(g), then at begin(g + 1): aa then redraw, then the inner begin
        i = calls.index(("keep", g))
        assert calls[i + 1 : i + 4] == [("aa", g), ("redraw", g), ("begin", g + 1)]
    for arm in gp.ARMS:
        if arm != "LOOP":
            assert not {c[0] for c in binders[arm].calls} & {"aa", "redraw"}, arm


def test_nothing_is_pending_after_the_last_generation(tmp_path):
    out, binders = _run(tmp_path)
    last = gp.fixture_spec()["G"] - 1
    assert out["arms"]["LOOP"][last]["id"] is None  # run_arm makes no decision there
    w = gp.LoopReads(binders["LOOP"])
    w.pending = ({}, {}, last)
    with pytest.raises(gp.PilotRefused, match="never read"):
        w.finish()


@pytest.mark.parametrize(
    "bad",
    [
        {"range": (0.01, 0.20)},
        {"range": (0.02, 0.21)},
        {"start": 0.05},
        {
            "range": ga.FIXTURE_RANGES[gp.RATE],
            "start": ga.FIXTURE_INITIAL[gp.RATE],
        },  # the likely leak
    ],
)
def test_red_a_range_or_start_other_than_the_pilots_refuses_before_any_home(tmp_path, bad):
    with pytest.raises(gp.PilotRefused, match="0.02, 0.2"):
        _run(tmp_path, spec=dict(gp.fixture_spec(), **bad))
    assert not list(tmp_path.glob("*.bin"))  # no arm archive was made


def test_red_the_specs_chooser_values_are_n34s_and_a_real_seed_waits_for_e5(tmp_path):
    for name in ("cap4r", "cap4d"):
        gp.check_spec(gp.SPECS[name])  # N34's values: accepted
        with pytest.raises(gp.PilotRefused, match="N34"):
            gp.check_spec(dict(gp.SPECS[name], chooser=dict(gp.N34, factor=3.0)))
    assert gp.N34["selfbuild.select_lr"] == 1 / 6 and not gp.E5_SHOWN
    with pytest.raises(gp.PilotRefused, match="not all shown"):
        gp.world_of(gp.SPECS["cap4r"], 53000)


def test_red_every_pilot_row_runs_at_n34s_values_and_loop_proposes_no_chooser_id(tmp_path):
    out, _ = _run(tmp_path)
    for arm, rows in out["arms"].items():
        for r in rows:
            assert r["step"] == 0.1, arm
            assert r["values"]["selfbuild.step_size"] == 0.1, arm
            assert r["values"]["selfbuild.select_lr"] == 1 / 6, arm
    ids = {r["id"] for r in out["arms"]["LOOP"] if r["id"]}
    assert ids and not any(i.startswith("selfbuild.") for i in ids)
    with gp.pinned(gp.fixture_spec()):
        assert all(sb._SETTINGS[k] is None for k in gp.CHOOSER)


def test_the_runtime_range_is_the_pilots_and_the_tree_pin_is_put_back(tmp_path):
    seen, starts = [], {}

    def make(arm, world):
        seen.append(sb._SETTINGS[gp.RATE])
        b = gp.FixtureLoopBinder(gp.RATE, best=0.03)
        inner = b.begin

        def begin(values, generation):
            starts.setdefault(arm, values[gp.RATE])
            inner(values, generation)

        b.begin = begin
        return b

    before = sb._SETTINGS[gp.RATE]
    _run(tmp_path, make=make)
    assert set(seen) == {gp.PILOT_RANGE} and sb._SETTINGS[gp.RATE] == before
    assert starts == dict.fromkeys(gp.ARMS, gp.PILOT_START)  # every arm, FROZEN included


def test_red_a_tree_pin_other_than_the_pilots_refuses(monkeypatch, tmp_path):
    monkeypatch.setitem(sb._SETTINGS, gp.RATE, (0.01, 0.41))
    with pytest.raises(gp.PilotRefused, match="the tree pins"):
        _run(tmp_path)


def test_red_seeds_outside_the_block_and_reserve_seeds_refuse(tmp_path):
    with pytest.raises(gp.PilotRefused, match="reserve seed"):
        _run(tmp_path, seed=17)
    with pytest.raises(gp.PilotRefused, match="not in the pilot's run block"):
        _run(tmp_path, seed=0)
    spec = dict(gp.SPECS["cap4d"])
    with pytest.raises(gp.PilotRefused, match="not all shown"):
        gp.world_of(spec, 1)
    assert gp.world_of(gp.fixture_spec(), 16) == 115
    assert not set(gp.FIXTURE_BLOCK) & set(range(53000, 53024))  # the reds burn no board seed


def test_both_specs_name_the_first_16_stream_worlds():
    for name in ("cap4r", "cap4d"):
        gp.check_spec(gp.SPECS[name])


def test_a_seed_void_ends_the_seed_for_every_arm_and_is_recorded(tmp_path):
    def make(arm, world):
        b = gp.FixtureLoopBinder(gp.RATE, best=0.03)
        if arm == "LOOP":

            def boom(values, generation):
                raise RuntimeError("SEED VOID: an unjudged candidate is in the record")

            b.begin = boom
        return b

    out, _ = _run(tmp_path, make=make)
    assert out["void"]["arm"] == "LOOP" and "unjudged" in out["void"]["why"]
    assert out["arms"] == {} and out["records"] == {}  # the whole seed is VOID, FROZEN's rows too


def test_any_other_error_is_not_swallowed(tmp_path):
    def make(arm, world):
        b = gp.FixtureLoopBinder(gp.RATE, best=0.03)
        b.cost = lambda values, g: 1 / 0
        return b

    with pytest.raises(ZeroDivisionError):
        _run(tmp_path, make=make)


def _plant(arm_at, exc, training=()):
    def make(arm, world):
        b = gp.FixtureLoopBinder(gp.RATE, best=0.03)
        if arm == arm_at:
            b.training = list(training)

            def boom(values, generation):
                raise exc

            b.begin = boom
        return b

    return make


def test_red_no_carry_substrate_is_a_seed_outcome_and_the_run_goes_on(tmp_path):
    """N40.7 item 10: decided on FROZEN (the first arm); its gen-0 TRAIN rows stay in outcome."""
    from snn_data_lake.instruments.g10_engine_binder import NoCarrySubstrate

    row = {"generation": 0, "problem": "p0", "solved": False}
    make = _plant("FROZEN", NoCarrySubstrate("NO CARRY SUBSTRATE: planted"), [row])
    out, _ = _run(tmp_path, make=make)
    assert out["void"] is None and out["arms"] == {} and out["records"] == {}
    assert out["outcome"]["arm"] == "FROZEN" and out["outcome"]["what"] == gp.NO_CARRY
    assert out["outcome"]["gen0_train"] == [row]
    nxt, _ = _run(tmp_path, seed=2)  # the next seed runs
    assert nxt["outcome"] is None and list(nxt["arms"]) == list(gp.ARMS)


def test_red_no_carry_on_a_later_arm_after_frozen_carried_is_a_seed_void(tmp_path):
    from snn_data_lake.instruments.g10_engine_binder import NoCarrySubstrate

    out, _ = _run(tmp_path, make=_plant("LOOP", NoCarrySubstrate("NO CARRY SUBSTRATE: planted")))
    assert out["outcome"] is None and out["arms"] == {} and out["records"] == {}
    assert out["void"]["arm"] == "LOOP" and out["void"]["why"].startswith("SEED VOID: ")
    assert "after FROZEN carried" in out["void"]["why"]


def test_red_unequal_generation0_population_digests_void_the_seed(tmp_path):
    def make(arm, world):
        b = gp.FixtureLoopBinder(gp.RATE, best=0.03)
        b.gen0_population_digest = "b" * 64 if arm == "SHAM-SELECT" else "a" * 64
        return b

    out, _ = _run(tmp_path, make=make)
    assert out["void"]["arm"] == "SHAM-SELECT" and "digests differ" in out["void"]["why"]
    assert out["arms"] == {} and out["outcome"] is None


def test_red_one_arm_with_no_gen0_digest_voids_the_seed(tmp_path):
    """Reviewer D: a None digest beside a real one is never a vacuous pass."""

    def make(arm, world):
        b = gp.FixtureLoopBinder(gp.RATE, best=0.03)
        b.gen0_population_digest = None if arm == "LOOP" else "a" * 64
        return b

    out, _ = _run(tmp_path, make=make)
    assert out["void"]["arm"] == "LOOP" and "no gen-0 digest" in out["void"]["why"]


def test_red_an_n40_arm_with_no_gen0_digest_voids_even_when_every_arm_has_none(tmp_path):
    """PR 103 final: an N40 binder (n40_path True) with a None gen-0 digest is "no gen-0
    digest", even when every arm's digest is None (equal Nones are never a vacuous pass)."""

    def make(arm, world):
        b = gp.FixtureLoopBinder(gp.RATE, best=0.03)
        b.n40_path, b.gen0_population_digest = True, None
        return b

    out, _ = _run(tmp_path, make=make)
    assert out["void"]["arm"] == gp.ARMS[0] and "no gen-0 digest" in out["void"]["why"]
    assert out["void"]["why"].startswith("SEED VOID: ")
    assert out["arms"] == {} and out["records"] == {} and out["outcome"] is None


def test_red_arms_that_disagree_on_the_n40_path_void_the_seed(tmp_path):
    """PR 103 final: every arm of one seed runs the same path; arms that disagree on n40_path are a
    SEED VOID, even with equal digests."""

    def make(arm, world):
        b = gp.FixtureLoopBinder(gp.RATE, best=0.03)
        b.n40_path, b.gen0_population_digest = arm != "LOOP", "a" * 64
        return b

    out, _ = _run(tmp_path, make=make)
    assert out["void"]["arm"] == "LOOP" and "disagree on the N40 path" in out["void"]["why"]
    assert out["void"]["why"].startswith("SEED VOID: ")
    assert out["arms"] == {} and out["outcome"] is None


def test_an_off_n40_seed_with_no_digest_on_every_arm_runs(tmp_path):
    """The control: binders off the N40 path (n40_path False) hold no digest and the seed runs."""

    def make(arm, world):
        b = gp.FixtureLoopBinder(gp.RATE, best=0.03)
        b.n40_path, b.gen0_population_digest = False, None
        return b

    out, _ = _run(tmp_path, make=make)
    assert out["void"] is None and list(out["arms"]) == list(gp.ARMS)


def test_red_the_binders_durable_engine_void_text_is_a_seed_void(tmp_path):
    """Reviewer C O1: the binder writes "SEED VOID: " + the engine's own "VOID seed N ..." text."""
    from snn_data_lake.instruments.g10_engine_binder import BinderRefused

    why = "SEED VOID: VOID seed 1: an examinee VOID in keep"
    out, _ = _run(tmp_path, make=_plant("SHAM-RANDOM", BinderRefused(why)))
    assert out["void"] == {"arm": "SHAM-RANDOM", "why": why} and out["arms"] == {}


def _done(n_no_carry):
    return [
        {"seed": s, "void": None, "outcome": {"what": gp.NO_CARRY} if s <= n_no_carry else None}
        for s in gp.FIXTURE_BLOCK[:4]
    ]


def test_red_the_2_of_4_stop_refuses_seed_5_before_it_runs(tmp_path):
    with pytest.raises(gp.PilotRefused, match="BLOCKED"):
        _run(tmp_path, seed=5, done=_done(2))
    with pytest.raises(gp.PilotRefused, match=r"first 4 run seeds' results: \[4\]"):
        _run(tmp_path, seed=5, done=_done(1)[:3])
    assert _run(tmp_path, seed=5, done=_done(1))[0]["void"] is None  # 1 of 4: seed 5 runs
    assert _run(tmp_path, seed=4)[0]["void"] is None  # the first 4 need nothing before them


def test_red_sham_random_moves_the_same_with_its_shadow_keep_on_or_off(tmp_path):
    """E3 (r11/r12): SHAM-RANDOM's verdicts are recorded, never applied."""
    spec = gp.fixture_spec()
    rows = {}
    with gp.pinned(spec):
        for on in (True, False):
            b = gp.FixtureLoopBinder(gp.RATE, best=0.03)
            lake = str(tmp_path / f"s{on}.bin")
            init = gp.initial_values(spec)
            rows[on] = ga.run_arm("SHAM-RANDOM", 3, b, lake, init, 2.0, 5, shadow_keep=on)
    assert [{k: v for k, v in r.items() if k != "verdict"} for r in rows[True]] == rows[False]
    assert all("verdict" in r for r in rows[True] if r["id"])


@pytest.mark.parametrize("key,value", [("G", 8), ("K", 5), ("world_base", 101), ("shift", 2)])
def test_red_a_spec_that_moved_from_the_amendment_refuses(key, value):
    with pytest.raises(gp.PilotRefused, match="differ from the amendment"):
        gp.check_spec(dict(gp.fixture_spec(), **{key: value}))


def test_red_a_margin_other_than_zero_or_a_foreign_archive_refuses(tmp_path):
    def margin(arm, world):
        b = gp.FixtureLoopBinder(gp.RATE, best=0.03)
        b.margin = 0.1
        return b

    with pytest.raises(gp.PilotRefused, match="margin 0"):
        _run(tmp_path, make=margin)

    def foreign(arm, world):
        b = gp.FixtureLoopBinder(gp.RATE, best=0.03)
        b.archive = tmp_path / "elsewhere.bin"
        return b

    with pytest.raises(gp.PilotRefused, match="not its binder's"):
        _run(tmp_path, make=foreign)


def test_the_wrapper_checks_void_before_its_forks_and_forwards_the_rest(tmp_path):
    b = gp.FixtureLoopBinder(gp.RATE, best=0.03)
    b.engine = type("E", (), {"void": [("row", 3)]})()
    b.name_seen = "inner"
    w = gp.LoopReads(b)
    assert w.name_seen == "inner"
    w.begin({gp.RATE: 0.06}, 0)
    w.keep({gp.RATE: 0.06}, {gp.RATE: 0.07}, 0)
    with pytest.raises(gp.PilotRefused, match="SEED VOID: taught_refusal"):
        w.begin({gp.RATE: 0.07}, 1)
    assert ("aa", 0) not in b.calls


def test_red_8_a_source_file_changed_during_an_arms_run_refuses(tmp_path, monkeypatch):
    src = tmp_path / "src"
    src.mkdir()
    (src / "m.py").write_text("X = 1\n")
    monkeypatch.setattr(gp, "SRC_ROOT", src)
    out, _ = _run(tmp_path)  # clean: nothing written to the source tree, every arm runs
    assert list(out["arms"]) == list(gp.ARMS)

    def make(arm, world):
        b = gp.FixtureLoopBinder(gp.RATE, best=0.03)
        if arm == "SHAM-SELECT":
            cost = b.cost

            def edit(values, g):  # the planted violation: a source file changes mid-run
                (src / "m.py").write_text(f"X = {g + 2}\n")
                return cost(values, g)

            b.cost = edit
        return b

    (tmp_path / "planted").mkdir()
    with pytest.raises(gp.PilotRefused, match="SHAM-SELECT: a source file changed.*red 8"):
        _run(tmp_path / "planted", make=make)


@pytest.mark.parametrize("name", ["_native.cpython-315t-x86_64-linux-gnu.so", "_native.pyd"])
def test_red_8_a_native_extension_byte_change_changes_the_digest(tmp_path, monkeypatch, name):
    """Reviewer C fold 3: only the `_native` extension's bytes change, and the digest moves."""
    (tmp_path / "m.py").write_text("X = 1\n")
    native = tmp_path / name
    native.write_bytes(b"\x7fELF-one")
    monkeypatch.setattr(gp, "SRC_ROOT", tmp_path)
    before = gp.source_digest()
    assert gp.source_digest() == before  # nothing changed: the same digest
    native.write_bytes(b"\x7fELF-two")  # planted: only the native bytes change, same name and size
    assert gp.source_digest() != before


def test_red_8_the_digest_covers_the_real_package():
    assert (gp.SRC_ROOT / "instruments" / "g10_pilot.py").is_file()
    assert gp.source_digest() == gp.source_digest()


def test_red_cap4d_block_is_the_board_claim_and_avoids_the_other_blocks():
    """N31 E2' / E5.7' (dated 2026-12-21): SEEDS.md line 192 = 51200-51223, run 16 + reserve 8,
    outside the cap4r pilot block 53000-53023 and the shift check's dev seeds 54048-54055."""
    spec = gp.SPECS["cap4d"]
    assert spec["block"] == tuple(range(51200, 51216))
    assert spec["reserve"] == tuple(range(51216, 51224))
    taken = set(range(53000, 53024)) | set(range(54048, 54056))
    assert not taken & set(spec["block"] + spec["reserve"])


def test_only_frozen_reads_live_before_each_next_generation(tmp_path):
    out, binders = _run(tmp_path)
    g_last = gp.fixture_spec()["G"] - 1
    assert [r["generation"] for r in out["live_reads"]] == list(range(g_last))
    calls = [c for c in binders["FROZEN"].calls if c[0] != "keep"]
    want = [("begin", 0)]
    for g in range(
        g_last
    ):  # on generation g's closed state, before g + 1 begins; never on the last
        want += [("live", g), ("begin", g + 1)]
    assert calls == want
    for arm in gp.ARMS[1:]:
        assert "live" not in {c[0] for c in binders[arm].calls}, arm
    # the two ends of the range, read on the fixture's cost |rate - best| (best 0.03, 0.15 from g2)
    assert out["live_reads"][0]["cost"] == {
        "before": pytest.approx(0.01),
        "after": pytest.approx(0.17),
    }


def test_the_rate_frozen_stream_runs_no_live_comparison(tmp_path):
    spec = dict(gp.SPECS["cap4d"], block=gp.FIXTURE_BLOCK, reserve=tuple(range(17, 25)))
    out, binders = _run(tmp_path, spec=spec)
    assert out["live_reads"] == [] and "live" not in {c[0] for c in binders["FROZEN"].calls}


def test_13c_is_priced_once_after_the_four_arms_and_a_failure_costs_no_seed(tmp_path):
    """The arms are saved before the first price; a later seed takes only the missing price."""
    asked = []

    def save(out):
        asked.append(("saved", list(out["arms"]), list(out["records"]), dict(out["prices_13c"])))

    class Priced(gp.FixtureLoopBinder):
        training = [{"problem": "p"}]

        def silenced_price(self):
            asked.append("silenced")
            raise RuntimeError("planted")

        def twin_price(self, frozen_train):
            asked.append(("twin", frozen_train))
            return {"status": "PRICED", "wall_s": 1.0, "cpu_s": 1.0}

    names = []

    def make(arm, world):
        names.append(arm)
        return Priced(gp.RATE, best=0.03, shifted=0.15, shift_at=2)

    saved = ("saved", list(gp.ARMS), list(gp.ARMS), {})
    with pytest.raises(gp.PilotRefused, match="save"):
        _run(tmp_path, make=make)
    names.clear()
    out, _ = _run(tmp_path, make=make, save=save)
    assert names == [*gp.ARMS, gp.TWIN] and list(out["arms"]) == list(gp.ARMS)
    assert asked == [saved, ("twin", [{"problem": "p"}]), "silenced"] and out["void"] is None
    assert out["prices_13c"]["silenced"] == {
        "status": "NOT RECORDED",
        "why": "RuntimeError: planted",
    }
    asked.clear()
    (tmp_path / "b").mkdir()
    again, _ = _run(tmp_path / "b", make=make, seed=2, done=[out], save=save)
    assert asked == [saved, "silenced"] and names[-1] != gp.TWIN
    assert list(again["prices_13c"]) == ["silenced"]
    asked.clear()
    (tmp_path / "c").mkdir()
    both = {**out, "prices_13c": {k: {"status": "PRICED"} for k in ("twin", "silenced")}}
    last, _ = _run(tmp_path / "c", make=make, seed=2, done=[both], save=save)
    assert last["prices_13c"] == {} and asked == []
