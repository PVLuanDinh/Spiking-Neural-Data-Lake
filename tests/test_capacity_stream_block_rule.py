"""cap4r stream block rule and worlds 100-123 (contract amendment 5; G10 pre-registration 8e
E5.8 (a)-(d), dated 2026-12-14). Construction only: no learner is taught, no seed is read."""

import hashlib
import json

import pytest

from snn_data_lake.instruments import capacity_family as cf
from snn_data_lake.readout import problem_generator_pure as pg

# Golden digests of the stream worlds' served table and of the committed role map, written at the
# dated commit that generated them; a moved digest means the table or the rule changed without a
# dated amendment.
GOLDEN_STREAM_TABLE = "0ced1bcd7f939c4e248122b48bdc4da0b4b59c4476bdacff301f934238074012"
GOLDEN_ROLES = "428d10fb942daecd0654b2f0b7780c8900a75457a0690f5275127c93d06e534a"
NEED = 2 * cf.STREAM_G + 2 * cf.STREAM_K * (cf.STREAM_G - 1)  # E4: 18 ids at G = 3, K = 3


def _roles_doc():
    return json.loads(cf._table_file().read_text(encoding="ascii"))["roles"]


def test_golden_stream_table_and_role_map():
    assert cf.table_content_digest("cap4r", cf.STREAM_WORLDS["cap4r"]) == GOLDEN_STREAM_TABLE
    blob = json.dumps(_roles_doc()["cap4r"], sort_keys=True).encode()
    assert hashlib.sha256(blob).hexdigest() == GOLDEN_ROLES


def test_the_stream_worlds_are_the_pilot_block():
    assert cf.STREAM_WORLDS == {"cap4r": tuple(range(100, 124))}
    assert NEED == 18


def test_every_stream_world_serves_the_block_rule_one_role_per_id():
    for world in cf.STREAM_WORLDS["cap4r"]:
        roles = pg.cap_roles()["cap4r"][world]
        assert len(roles) == NEED and len(set(roles.values())) == NEED, world
        by_gen = [pg.ids("cap4r", world, g).values() for g in range(cf.STREAM_G)]
        ids = [pid for gen in by_gen for pids in gen for pid in pids]
        assert len(ids) == NEED
        quads = [pg.cap_quad(pid) for pid in ids]
        assert len(set(quads)) == NEED  # no served id in two roles
        by_role = {r: len(p) for r, p in pg.ids("cap4r", world, cf.STREAM_G - 1).items()}
        # the last generation takes no decision
        assert by_role == {"train": 1, "keep": 0, "redraw": 0, "exam": 1}


@pytest.mark.parametrize(
    ("bad", "why"),
    [
        ("gen.cap4r.v1.w100.i7", "not in the cap4r block rule"),  # parse refuses the slot
        ("gen.cap4r.v1.w100.i8", "not in the cap4r block rule"),
        ("gen.cap4r.v1.w100.i21", "not a role id"),  # KEEP in the last generation (no decision)
        ("gen.cap4r.v1.w100.i26", "not a role id"),  # REDRAW in the last generation
        ("gen.cap4r.v1.w100.i30", "not a role id"),  # past G
        ("gen.cap4r.v1.w100.i39", "not a role id"),
        ("gen.cap4r.v1.w0.i1", "TRAIN problems only"),  # TRAIN-only worlds keep their rule
        ("gen.cap4r.v1.w0.i5", "slot 5 is not defined"),
        ("gen.cap4.v1.w100.i0", "world 100 is not in the committed"),  # cap4 has no stream worlds
        ("gen.cap4r.v1.w124.i0", "world 124 is not in the committed"),  # outside the block
        ("gen.cap4r.v1.w99.i9", "TRAIN problems only"),
    ],
)
def test_a_slot_outside_the_block_rule_is_refused(bad, why):
    with pytest.raises(pg.Refused, match=why):
        pg.resolve(bad)


def test_generations_are_world_aware():
    assert pg.generations("cap4r", 100) == cf.STREAM_G
    assert pg.generations("cap4r") == max(len(pg.cap_table()["cap4r"][w]) for w in cf.WORLDS)


def test_an_end_refused_position_keeps_its_place_and_parents_none():
    """Planted: position 1 end-refused (None); position 2 reuses one code of it and one of p0."""
    problems = [(8, 9, 10, 11), None, (14, 15, 10, 12)]
    par = cf.parents(problems)
    assert 1 not in par and par[2] == {10: (0,), 12: ()}
    assert cf._taught_class(par, 2, {0}) == 1


def test_keep_and_redraw_interleave_in_draw_order():
    for world in cf.STREAM_WORLDS["cap4r"]:
        roles = pg.cap_roles()["cap4r"][world]
        for g in range(cf.STREAM_G - 1):
            dealt = [roles[10 * g + s] for s in (1, 4, 2, 5, 3, 6)]
            assert dealt == sorted(dealt), world


def test_the_role_ids_resolve_and_a_train_only_world_is_unchanged():
    for pid in (
        "gen.cap4r.v1.w100.i0",
        "gen.cap4r.v1.w100.i9",
        "gen.cap4r.v1.w100.i6",
        "gen.cap4r.v1.w123.i29",
    ):
        p = pg.resolve(pid)
        assert p.id == pid and len(p.items(0, "teach")) > 0
    assert pg.cap_quad("gen.cap4r.v1.w0.i10") == pg.cap_table()["cap4r"][0][1]


def test_the_rule_refuses_a_world_with_too_few_served_ids_or_no_taught_exam():
    problems = cf.layout("cap4r", 100)["problems"]
    served = [q for q in problems if q]
    assert cf.block_roles(served[: NEED - 1]) is None
    assert cf.block_roles(served[:NEED]) is not None
    # planted: 18 problems with no reused code at all, so no EXAM can have a taught parent
    fresh = [tuple(range(100 + 4 * i, 104 + 4 * i)) for i in range(NEED)]
    assert cf.block_roles(fresh) is None


def test_parents_and_the_exam_preference_on_a_planted_list():
    """Planted: p1 reuses both context codes from p0, p2 one from p0 and one from p1, p3 both
    from p1 and p2."""
    problems = [(8, 9, 10, 11), (12, 13, 8, 9), (14, 15, 10, 12), (16, 17, 13, 14)]
    par = cf.parents(problems)
    assert par[1] == {8: (0,), 9: (0,)} and par[2] == {10: (0,), 12: (1,)}
    assert par[3] == {13: (1,), 14: (2,)}
    assert cf._taught_class(par, 1, {0}) == 0
    assert cf._taught_class(par, 2, {0}) == 1
    assert cf._taught_class(par, 3, {0}) == 2


def test_the_committed_role_map_equals_the_rule_on_the_committed_table():
    for world in cf.STREAM_WORLDS["cap4r"]:
        problems = [tuple(q) if q else None for q in pg.cap_table()["cap4r"][world]]
        assert cf.block_roles(problems) == pg.cap_roles()["cap4r"][world]
        rep = cf.role_report(problems, pg.cap_roles()["cap4r"][world])
        # every EXAM id's reused codes all come from TRAIN ids taught by then (E5.8 (a), strict)
        assert rep["exam"] == {"all": cf.STREAM_G, "some": 0, "none": 0}
