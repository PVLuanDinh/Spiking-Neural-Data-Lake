"""cap4d long-stream block rule, stream worlds 200-223 and 300-307, and the shift (G10
pre-registration amendment N30 18d items 1, 2, 4 and 5; design g10-cap4d-shift-DESIGN-1214, dated
2026-12-14). Construction only: no learner is taught, no seed is read."""

import hashlib
import json

import pytest

from snn_data_lake.instruments import capacity_family as cf
from snn_data_lake.readout import problem_generator_pure as pg

# Golden digests of the cap4d stream worlds' served table and role map, written at the dated commit.
GOLDEN_STREAM_TABLE = "ff8b6f36e0450797249265111e62bbd33e81349e862333ad9f89685b684a92dc"
GOLDEN_ROLES = "98ce08283b0437d80b1e4153aca46b7cfb537a904eaa7d49cda3e7a26166dbb6"
GOLDEN_CLAIM_TABLE = "2da5fcc7c7a943273ab6ecf445d2cd53a16e758ead03da861cf21870aee96e39"
GOLDEN_CLAIM_ROLES = "3e1213eb071199b43b0b65df7337cb8c7481811c924291bfd1c5bdde8a559bb5"
K = cf.STREAM_K
WORLDS = (*range(200, 224), *range(300, 308))  # the pilot and check worlds, pinned (lens A fold 2)
CLAIM = cf.CLAIM_WORLDS["cap4d"]


def _problems(world):
    return pg.cap_table()["cap4d"][world]


def _gens(roles):
    return 1 + max(i // 10 for i in roles if i % 10 == 9)


def test_golden_stream_table_and_role_map():
    assert cf.table_content_digest("cap4d", WORLDS) == GOLDEN_STREAM_TABLE
    doc = json.loads(cf._table_file().read_text(encoding="ascii"))["roles"]["cap4d"]
    old = {w: m for w, m in doc.items() if int(w) in WORLDS}
    assert hashlib.sha256(json.dumps(old, sort_keys=True).encode()).hexdigest() == GOLDEN_ROLES


def test_the_dated_worlds_are_unchanged_and_the_claim_worlds_have_their_own_golden():
    """Adding 400-423 left the table and the map of 200-223 and 300-307 byte-identical (the
    goldens above are the ones written at 9076b1ab); the claim worlds carry their own."""
    assert cf.STREAM_WORLDS["cap4d"] == (*WORLDS, *CLAIM)
    assert cf.table_content_digest("cap4d", CLAIM) == GOLDEN_CLAIM_TABLE
    doc = json.loads(cf._table_file().read_text(encoding="ascii"))["roles"]["cap4d"]
    new = {w: m for w, m in doc.items() if int(w) in CLAIM}
    assert len(new) == len(CLAIM)
    assert (
        hashlib.sha256(json.dumps(new, sort_keys=True).encode()).hexdigest() == GOLDEN_CLAIM_ROLES
    )


def test_the_shift_check_walks_its_dev_worlds_only():
    from snn_data_lake.instruments import g10_generator_dev as dev

    assert dev.CHECK_WORLDS == tuple(range(300, 308))
    assert not set(dev.CHECK_WORLDS) & set(CLAIM)


def test_the_cap4d_stream_worlds_are_fresh():
    assert WORLDS == (*range(200, 224), *range(300, 308))
    assert not set(WORLDS) & {0, 1, *cf.STREAM_WORLDS["cap4r"]}
    assert (cf.DENSE_G, cf.DENSE_SHIFT) == (20, 6)  # construction numbers (design r1, section 5)
    assert set(pg.cap_table()["cap4d"]) == {0, 1, *WORLDS, *CLAIM}


def test_the_committed_map_is_the_rule_on_the_committed_table():
    for world in WORLDS:
        want = cf.dense_roles(_problems(world), shift=cf.DENSE_SHIFT)
        assert pg.cap_roles()["cap4d"][world] == want, world


def test_every_world_prints_its_bound_and_obeys_the_rule():
    """One role per id; TRAIN in draw order; every EXAM's context codes taught by TRAIN 0..g; ids
    spent are exactly E4's 2G + 2K(G - 1) per world, whichever way the world's stream ended."""
    for world in WORLDS:
        problems, roles = _problems(world), pg.cap_roles()["cap4d"][world]
        g_max = _gens(roles)
        assert pg.generations("cap4d", world) == g_max >= cf.DENSE_G
        assert len(set(roles.values())) == len(roles), world
        assert len(roles) == 2 * g_max + 2 * K * (g_max - 1), (
            world
        )  # E4, the last takes no decision
        trains = [roles[10 * g] for g in range(g_max)]
        assert trains == sorted(trains), world
        rep = cf.role_report(problems, roles)
        assert rep["exam"] == {"all": g_max, "some": 0, "none": 0}, world
        served = sum(1 for q in problems if q)
        assert g_max <= (served + 2 * K) // (2 + 2 * K)  # E4 at K with REDRAW


def test_a_shorter_stream_is_a_prefix_of_the_longer():
    problems = _problems(WORLDS[0])
    full = cf.dense_roles(problems, shift=cf.DENSE_SHIFT)
    for g in (1, 3, 10, cf.DENSE_G):
        short = cf.dense_roles(problems, generations=g, shift=cf.DENSE_SHIFT)
        assert _gens(short) == g
        assert all(full[i] == p for i, p in short.items())
    assert cf.dense_roles(problems, generations=_gens(full), shift=cf.DENSE_SHIFT) == full


def test_a_pool_built_layout_equals_a_serial_one():
    """`warm` builds the table's layouts in worker processes; one world rebuilt here, serially."""
    assert cf._layout("cap4d", 300)["problems"] == _problems(300)


def test_ids_resolve_through_the_map_and_other_slots_refuse():
    world = WORLDS[0]
    roles = pg.cap_roles()["cap4d"][world]
    ids = pg.ids("cap4d", world, 0)
    assert {r: len(p) for r, p in ids.items()} == {"train": 1, "keep": K, "redraw": K, "exam": 1}
    assert pg.cap_quad(ids["exam"][0]) == _problems(world)[roles[9]]
    with pytest.raises(pg.Refused, match="slot 7 is not in the cap4d block rule"):
        pg.parse(f"gen.cap4d.v1.w{world}.i7")
    last = _gens(roles)
    with pytest.raises(pg.Refused, match="not a role id"):
        pg.cap_quad(f"gen.cap4d.v1.w{world}.i{10 * last + 9}")


def test_red_an_untaught_exam_ends_the_stream():
    """A fixture with no problem whose context codes TRAIN 0 taught: the stream ends at once;
    then one such problem: one generation."""
    p0 = (8, 9, 10, 11)
    untaught = [p0, (12, 13, 14, 15), (16, 17, 12, 14)]
    assert cf.dense_roles(untaught) == {}
    taught = [p0, (12, 13, 10, 11), (16, 17, 12, 14)]
    assert cf.dense_roles(taught) == {0: 0, 9: 1}


def test_red_decision_ids_short_make_the_generation_last():
    p0 = (8, 9, 10, 11)
    problems = [p0, (12, 13, 10, 11), (14, 15, 8, 9), (16, 17, 12, 13)]
    roles = cf.dense_roles(problems)
    assert _gens(roles) == 1 and set(roles) == {0, 9}


def test_the_shift_holds_on_every_role_of_every_world():
    """Before the shift (generations 0..s) no labelled code is met on the home the problem meets;
    from s + 1 at least one is: EXAM(g) and TRAIN(g + 1) on TRAIN 0..g, KEEP(g) and REDRAW(g)
    on the fork."""
    s = cf.DENSE_SHIFT
    for world in WORLDS:
        problems, roles = _problems(world), pg.cap_roles()["cap4d"][world]
        trains = [roles[10 * g] for g in range(_gens(roles))]
        for i, p in roles.items():
            g, slot = divmod(i, 10)
            if slot == 0:
                home, phase = trains[:g], g
            elif slot == 9:
                home, phase = trains[: g + 1], g
            else:
                home, phase = trains[: g + 2], g
            if not home:
                continue  # TRAIN(0) meets an empty home
            met = cf.labelled_met(problems, p, home)
            assert (met == 0) if phase <= s else (met >= 1), (world, i, met)


def test_red_the_phase_lever_on_a_fixture():
    p0 = (8, 9, 10, 11)
    problems = [p0, (12, 13, 10, 11), (8, 14, 10, 11)]
    assert cf.labelled_met(problems, 1, [0]) == 0 and cf.labelled_met(problems, 2, [0]) == 1
    assert cf.dense_phase_ok(problems, 1, [0], before=True)
    assert not cf.dense_phase_ok(problems, 2, [0], before=True)
    assert cf.dense_phase_ok(problems, 2, [0], before=False)
    # shift = -1: every generation is "after", so EXAM(0) must have a met labelled code: problem 2
    assert cf.dense_roles(problems, shift=-1) == {0: 0, 9: 2}
    assert cf.dense_roles(problems, shift=0) == {0: 0, 9: 1}


def test_the_shift_check_walks_a_dev_world_and_reads_the_crossover_at_s_plus_1():
    from snn_data_lake.instruments import g10_generator_dev as dev

    rows = dev.walk(lambda seed, rate: dev._Rote(slow=2), 0, 300, "cap4d", 0.02, generations=3)
    roles = {(r["arm"], r["role"], r["generation"]) for r in rows}
    assert ("carried", "exam", 2) in roles and ("carried", "keep", 1) in roles
    assert ("carried", "keep", 2) not in roles  # the last generation takes no decision
    s = cf.DENSE_SHIFT
    planted = [
        dict(
            arm=arm,
            family="cap4d",
            role=role,
            seed=seed,
            rate=rate,
            generation=g,
            cost=c,
            solved=True,
            minimum=False,
        )
        for arm in ("carried", "fresh")
        for role in ("keep", "exam")
        for seed in range(8)
        for g in range(cf.DENSE_G)
        for rate, c in zip(
            dev.RATES,
            (10 + seed % 3, 20, 30) if g <= s else (30 + seed % 3, 20, 10),
            strict=True,
        )
    ]
    out = dev.cap_shift_reading(planted)
    assert out["positive_control"]["ok"] and out["shift"]["comparisons"]["families_read"] == 1
    assert all(v["ok"] for k in ("P2_floor_sat", "P3_cost_to_lose") for v in out[k].values())
    out = out["shift"]
    assert out["ok"] and (out["best_before"], out["best_after"]) == (0.02, 0.20)


def test_red_the_shift_read_splits_at_s_plus_1():
    """Generations s - 1 and s + 2 cost the same at every rate; s carries the BEFORE shape and s + 1
    the AFTER shape. Only the split at s + 1 puts each decisive generation on its own side; a split
    one generation early or late leaves a phase with no rate difference, so it cannot cross. The
    reading itself (`cap_shift_reading`) must split there."""
    from snn_data_lake.instruments import g10_generator_dev as dev

    s = cf.DENSE_SHIFT
    shapes = {s - 1: None, s: "before", s + 1: "after", s + 2: None}
    rows = []
    for arm in ("carried", "fresh"):
        for role in ("keep", "exam"):
            for seed in range(8):
                for g, shape in shapes.items():
                    x = seed % 3
                    costs = {
                        None: (20, 20, 20),
                        "before": (10 + x, 20, 30),
                        "after": (30, 20, 10 + x),
                    }
                    for rate, c in zip(dev.RATES, costs[shape], strict=True):
                        rows.append(
                            dict(
                                arm=arm,
                                family="cap4d",
                                role=role,
                                seed=seed,
                                rate=rate,
                                generation=g,
                                cost=c,
                                solved=True,
                                minimum=False,
                            )
                        )
    assert dev.cap_shift_reading(rows)["shift"]["ok"]
    assert not dev.crossover(rows, "cap4d", shift_at=s)["ok"]
    assert not dev.crossover(rows, "cap4d", shift_at=s + 2)["ok"]


def test_the_claim_worlds_are_fresh_and_serve_g_27_without_redraw():
    """N32 + N33: worlds 400-423, no REDRAW, K = CLAIM_K, the same lever and s = 6, EXAM(g + 1) held
    before KEEP(g) is dealt; every one of the 24 worlds >= 27 (none dropped, none swapped)."""
    assert CLAIM == tuple(range(400, 424)) and pg.CLAIM_K == 3
    assert not set(CLAIM) & {0, 1, *cf.STREAM_WORLDS["cap4r"], *range(200, 224), *range(300, 308)}
    assert (cf.CLAIM_G, cf.CLAIM_SHIFT) == (27, cf.DENSE_SHIFT)
    for world in CLAIM:
        problems, roles = _problems(world), pg.cap_roles()["cap4d"][world]
        g_max = _gens(roles)
        assert g_max >= cf.CLAIM_G, world
        assert roles == cf.dense_roles(problems, k=pg.CLAIM_K, shift=6, redraw=False, reserve=True)
        assert len(roles) == 2 * g_max + pg.CLAIM_K * (g_max - 1), world
        assert {i % 10 for i in roles} == {0, 1, 2, 3, 9}, world  # no REDRAW slot


def test_red_without_n33_world_401_starves_at_one_generation():
    """The finding N33 answers: dealt greedily, KEEP(0) takes the only positions a later EXAM
    could use."""
    roles = cf.dense_roles(_problems(401), k=pg.CLAIM_K, shift=6, redraw=False)
    assert _gens(roles) == 1 and roles == {0: 0, 9: 1}
    assert pg.generations("cap4d", 401) >= cf.CLAIM_G


def test_claim_ids_have_no_redraw_and_slot_4_refuses():
    world = CLAIM[0]
    ids = pg.ids("cap4d", world, 0)
    assert {r: len(p) for r, p in ids.items()} == {"train": 1, "keep": 3, "redraw": 0, "exam": 1}
    with pytest.raises(pg.Refused, match="slot 4 is not in the cap4d block rule"):
        pg.parse(f"gen.cap4d.v1.w{world}.i4")


def test_the_k_slot_table_holds_k_up_to_8_and_a_k5_claim_map_builds():
    """The K = 5 slot table (N32 item 3): KEEP 1-5, no REDRAW; K > 8 cannot fit the grammar. A K = 5
    map BUILDS on world 400; it is not servable on every claim world (N33: world 401 serves 3 at
    K = 5), so K = 5 needs its own world check before use."""
    assert pg.claim_roles(5) == {"train": (0,), "keep": (1, 2, 3, 4, 5), "redraw": (), "exam": (9,)}
    assert pg.claim_roles(8)["keep"] == tuple(range(1, 9))
    with pytest.raises(pg.Refused, match="do not fit the id grammar"):
        pg.claim_roles(9)
    roles = cf.dense_roles(_problems(CLAIM[0]), k=5, shift=6, redraw=False, reserve=True)
    g_max = _gens(roles)
    assert g_max >= cf.CLAIM_G and {i % 10 for i in roles} == {0, 1, 2, 3, 4, 5, 9}
    assert len(roles) == 2 * g_max + 5 * (g_max - 1)
    short = cf.dense_roles(_problems(401), k=5, shift=6, redraw=False, reserve=True)
    assert _gens(short) == 3 < cf.CLAIM_G


def test_cap_shift_run_walks_end_to_end_shortened(tmp_path, monkeypatch):
    """Red for the PC failure of 2026-12-15 (9076b1ab: an attribute the run path's generator
    lacks): the run path itself, shortened to one world, one rate, two generations, writes rows."""
    from snn_data_lake.instruments import g10_generator_dev as dev

    monkeypatch.setenv("NORD_HOME", str(tmp_path / "home"))
    monkeypatch.setattr(dev, "CHECK_WORLDS", (300,))
    monkeypatch.setattr(dev, "RATES", dev.RATES[:1])
    monkeypatch.setattr(cf, "DENSE_G", 2)
    out = tmp_path / "rows.jsonl"
    dev.cap_shift_run(str(out), [1])
    rows = dev.load(str(out))
    assert rows and {r["world"] for r in rows} == {300} and {r["family"] for r in rows} == {"cap4d"}
