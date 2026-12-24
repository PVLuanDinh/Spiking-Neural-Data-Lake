"""The many-problem generator (instruments/problem_generator.py): contract points A, B, F, G, J and
Q1's refusals, and the conveyor both reviewers signed on 2026-12-05 (contract r2)."""

import hashlib
import json
import subprocess
import sys

import pytest

from snn_data_lake.instruments import delayed_cue as dc
from snn_data_lake.instruments import problem_generator as pg
from snn_data_lake.instruments import sealed_exam as se
from snn_data_lake.readout import taught_problems as tp

IDS = pg.all_ids("sep4", 0)
OLD_IDS = (
    "i.S0C0",
    "i.S1C0",
    "i.S0C1",
    "i.S1C1",
    "c1d",
    "ac1d",
    "ii.xor",
    "ii.twin",
    "aii",
    "U",
    "U_S",
)
# sha256 over the five registered bucket dictionaries, and over every episode of the eleven
# registered ids at seeds 8000 to 8002; both taken at 55057c5, BEFORE the generator (point A)
REGISTERED_BUCKETS = "33831dfe96e0da1413094ff00f725f3cb09352114ac1ce7d4bf7201f93bf257f"
REGISTERED_CONTENT = "de29e417860a3779d14cc4b1cefacc54dcaa8f0eb01d474fcb700b3dddb197d6"
GOLDEN_IDS = [pid for family in sorted(pg.FAMILIES) for pid in pg.all_ids(family, 3)]
GOLDEN = "afce4fedb9a9ed25b470380776c5e37c006f273adf2d759ef2390c24580c808a"
GOLDEN_NEW4 = "2007681b19e620282b036fcc0045e8cebf29594133ed270c9bc54ee81af15494"


def _registered_content():
    h = hashlib.sha256()
    for pid in sorted(OLD_IDS):  # g2 2.19.7 item 7: the hash stays on the eleven pre-compose ids
        p = tp.PROBLEMS[pid]
        for seed in (8000, 8001, 8002):
            body = [list(map(list, e)) for epoch in p.teach_epochs(seed, 1) for e in epoch]
            for split in ("validation", "future"):
                body += [list(map(list, e)) for e in p.episodes(seed, split)]
            h.update(json.dumps([pid, seed, body]).encode("ascii"))
    return h.hexdigest()


def _registered_buckets():
    return hashlib.sha256(
        json.dumps(sorted(pg.registered_buckets().items())).encode("ascii")
    ).hexdigest()


def test_the_registered_problems_are_byte_identical_with_the_generator_present():
    assert _registered_buckets() == REGISTERED_BUCKETS
    assert _registered_content() == REGISTERED_CONTENT
    # 17: + hx.draw (G10 held-out exam X1, 2026-12-15)
    # 19: + i.S1C0.f16 and i.S1C0.f64 (G2 2.21 for G5's live-pool row, T131 N8, 2026-12-21)
    # 23: + gc.* (G3 growth confirmation, 2026-12-23)
    assert len(tp.PROBLEMS) == 23 and not any(pg.is_generated(pid) for pid in tp.PROBLEMS)


def test_the_bucket_count_is_derived_not_typed():
    """Of the five free buckets, 10 and 39 are now the compose cue's ("rum ten", g2 2.19.8 item 4),
    and 12, 36 and 46 the `if` fillers' ("axe", "fun", "auk", G2 2.21, T131 N8; 2.21's "ash" took
    10 until N8 r2 re-drew it, 2026-12-22). Neither has a bucket table, so all five stay free in the
    registered tables. "axe" is also this generator's own word for 12 (routed to G2, 2026-12-21)."""
    used = set(pg.registered_buckets().values())
    assert len(pg.registered_buckets()) == len(used) == 39
    assert sorted(set(range(dc.MIN_BUCKET, dc.N_IN)) - used) == [10, 12, 36, 39, 46]
    vocab = pg.vocabulary()
    assert sorted(vocab) == list(range(dc.MIN_BUCKET, dc.N_IN))
    assert not set(pg.WORDS) & set(pg.registered_buckets())


@pytest.mark.parametrize(
    "bad",
    [
        "gen.sep4.v1.w03.i0",  # leading zero
        "gen.sep4.v1.i0.w3",  # field order
        "GEN.sep4.v1.w3.i0",
        "g10.sep4.v1.w3.i0",
        "gen.sep4.v2.w3.i0",  # a version this code does not hold
        "gen.sep6.v1.w3.i0",  # a family outside the closed table
        "gen.sep4.v1.w1000.i0",
        "gen.sep4.v1.w0.i1000",
        "gen.sep4.v1.w0.i5",  # an undefined slot
        "gen.sep4.v1.w3.i0 ",
        None,
    ],
)
def test_only_the_canonical_id_in_range_is_an_id(bad):
    with pytest.raises(pg.Refused):
        pg.parse(bad)


def test_a_draw_outside_the_world_or_before_enough_is_met_is_refused():
    with pytest.raises(pg.Refused):
        pg.problem(f"gen.sep4.v1.w0.i{pg.generations('sep4') * 10 + 9}")  # past the last exam
    with pytest.raises(pg.Refused):
        pg.problem("gen.sep4.v1.w0.i4")  # a redraw slot before the fork has met enough codes
    assert pg.generations("sep4") == pg.generations("sep3") == 17


def test_the_id_set_is_closed_nothing_outside_all_ids_is_served():
    """G2's author's challenge: an id the checks never saw must not be served (the scorer and the
    resolver port accept whatever `resolve` accepts)."""
    for family in pg.FAMILIES:
        known = set(pg.all_ids(family, 0))
        served = set()
        for index in range(pg.MAX_INDEX + 1):
            pid = f"gen.{family}.v1.w0.i{index}"
            try:
                pg.resolve(pid)
            except pg.Refused:
                continue
            served.add(pid)
        assert served == known
    for pid in ("gen.sep4.v1.w0.i170", "gen.sep4.v1.w0.i171", "gen.sep3.v1.w0.i200"):
        with pytest.raises(pg.Refused):
            pg.resolve(pid)


def test_identity_is_the_id_alone_in_a_fresh_process():
    here = pg.set_digest(IDS, (0, 5))
    code = (
        "from snn_data_lake.instruments import problem_generator as pg;"
        "print(pg.set_digest(pg.all_ids('sep4', 0), (0, 5)))"
    )
    there = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert there.stdout.strip() == here
    assert pg.set_digest(IDS, (0, 5)) != pg.set_digest(IDS, (0, 6))


def test_golden_digest_v1_is_rebuildable():
    """Point B(b): the committed content digest of a fixed id list; a changed v1 output is a red."""
    assert pg.set_digest(GOLDEN_IDS, (0, 1)) == GOLDEN


def test_a_changed_label_moves_the_digest(monkeypatch):
    before = pg.set_digest(IDS[:1], (0,))
    # taught_problems reads it there
    from snn_data_lake.readout import problem_generator_pure as pure

    monkeypatch.setattr(pure, "label", lambda item: dc.LABELS[1 - item[2]])
    assert pg.set_digest(IDS[:1], (0,)) != before


@pytest.mark.parametrize("family", sorted(pg.FAMILIES))
def test_every_id_the_version_defines_passes_b1_the_world_witness_and_the_conveyor(family):
    assert pg.check_conveyor(family)["ok"]
    for world in (0, 1, 2):
        ids = pg.all_ids(family, world)
        assert pg.check_texts(family, world)["ok"]
        assert pg.check_world(world, ids)["ok"]
        for g in range(pg.generations(family)):
            roles = pg.ids(family, world, g)
            assert len(roles["train"]) == 1 and len(roles["keep"]) == 2 and len(roles["exam"]) == 1


def test_red_the_witness_of_another_world_does_not_read_this_one():
    other = pg.world_witness(1)
    assert any(other.route_text(pg.text(it)) != pg.label(it) for pid in IDS for it in pg.items(pid))


def _with_phase(monkeypatch, phase):
    monkeypatch.setitem(pg.FAMILIES, "sep4", (phase, phase))


def test_red_a_keep_slot_that_reaches_the_exam_block_fails_the_conveyor(monkeypatch):
    words, table, back = pg.FAMILIES["sep4"][0]
    _with_phase(monkeypatch, (words, {**table, 2: (pg.ZONE, 2)}, back))
    conditions = pg.check_conveyor("sep4")["conditions"]
    assert not conditions["keep_side_and_exam_share_no_new_code"]
    _with_phase(monkeypatch, (words, {**table, 2: (pg.ZONE + 1, 2)}, back))  # the NEXT exam's block
    conditions = pg.check_conveyor("sep4")["conditions"]
    assert not conditions["exam_new_never_sat_before"]
    assert not conditions["keep_new_never_exam_new_later"]


def test_red_a_keep_slot_on_the_minis_block_fails_the_conveyor(monkeypatch):
    words, table, back = pg.FAMILIES["sep4"][0]
    _with_phase(monkeypatch, (words, {**table, 1: (-1, 2)}, back))
    assert not pg.check_conveyor("sep4")["conditions"]["keep_new_not_in_the_mini"]


def test_red_a_context_window_past_the_frontier_is_not_met(monkeypatch):
    words, table, back = pg.FAMILIES["sep4"][0]
    _with_phase(monkeypatch, (words, {**table, 1: (0, -2)}, back))
    assert not pg.check_conveyor("sep4")["conditions"]["labelled_new_contexts_met"]


def test_red_a_window_that_repeats_a_pairing_puts_one_text_under_two_ids(monkeypatch):
    words, table, back = pg.FAMILIES["sep4"][0]
    _with_phase(monkeypatch, (words, {**table, 1: (0, 0)}, back))  # the pairing TRAIN will teach
    assert not pg.check_texts("sep4", 0)["ok"]


def test_shapes_items_and_splits_follow_the_existing_contract():
    for family, n_items in (("sep3", 2), ("sep4", 4)):
        p = pg.problem(f"gen.{family}.v1.w0.i20")
        assert len(p.items(0, "teach")) == n_items
        assert p.presentations(0, "validation") == tp.PASSES * n_items
        assert all(len(e) == 1 and e[0].role == "probe" for e in p.episodes(0, "future"))
        with pytest.raises(ValueError):
            p.episodes(0, "nowhere")
        with pytest.raises(PermissionError):
            p.episodes(0, "future_d")
    shifted = [len(pg.items(f"gen.sep34.v1.w0.i{g * 10}")) for g in (1, 7, 8, 16)]
    assert shifted == [2, 2, 4, 4]


def test_b12_a_learning_off_read_leaves_the_learner_byte_identical():
    unit = tp.canonical_incumbent(0)
    assert tp.check_b12(unit, pg.problem(IDS[0]), 0)["ok"]


def test_same_home_refuses_a_registered_problem_a_second_world_and_a_second_family():
    pg.same_home(IDS[:3], IDS[3])
    pg.same_home(["i.S0C0"], "i.S0C1")
    for history, pid in (
        (IDS[:1], "i.S0C0"),
        (["i.S0C0"], IDS[0]),
        (IDS[:1], "gen.sep4.v1.w1.i0"),
        (IDS[:1], "gen.sep3.v1.w0.i0"),  # a second family of the same world
        (IDS[:1], "gen.sep43.v1.w0.i0"),
    ):
        with pytest.raises(pg.Refused):
            pg.same_home(history, pid)


def test_the_scorer_refuses_a_store_that_would_mix_them(tmp_path):
    store, home = tmp_path / "exam", tmp_path / "home"

    def job(pid, tag):
        return {"tag": tag, "problem": pid, "seed": 0, "split": "validation", "cap": 160}

    se.administer(store, home, job(IDS[0], "a"), se._fixture("rote"))
    (first,) = [r for r in se.read_scores(store) if r["kind"] == "closed"]
    assert first["solved"] and first["problem"] == IDS[0]
    rows = len(se.read_scores(store))
    for pid in ("i.S0C0", "gen.sep4.v1.w1.i0", "gen.sep3.v1.w0.i10"):
        with pytest.raises(se.Unsealed):
            se.administer(store, home, job(pid, "b"), se._fixture("rote"))
        assert len(se.read_scores(store)) == rows  # refused before the sitting opened


def test_interference_is_reported():
    assert pg.interference(IDS) > 0  # every taught block is later a context: by design, reported


# --- the all-unmet family `new4` (contract line of 2026-12-05; the testbed's stream A) ---

NEW = pg.all_ids("new4", 0)


def test_new4_is_eleven_train_problems_that_spend_the_whole_world_and_share_no_code():
    assert NEW == [f"gen.new4.v1.w0.i{g * 10}" for g in range(11)]
    assert pg.generations("new4") == 11
    seen = [b for pid in NEW for b in sorted(pg.buckets(pid))]
    assert len(seen) == len(set(seen)) == pg.N_CODES
    assert pg.interference(NEW) == 0


def test_new4_items_are_four_per_problem_with_both_labels_and_the_witness_reads_them():
    for world in (0, 1, 2):
        ids = pg.all_ids("new4", world)
        assert pg.check_texts("new4", world)["ok"] and pg.check_world(world, ids)["ok"]
        for pid in ids:
            its = pg.items(pid)
            assert len(its) == 4 and len({w for it in its for w in it[:2]}) == 4
            assert sorted(it[2] for it in its) == [0, 0, 1, 1]


@pytest.mark.parametrize("pid", ["gen.new4.v1.w0.i1", "gen.new4.v1.w0.i9", "gen.new4.v1.w0.i110"])
def test_new4_has_only_train_slots_and_ends_at_generation_eleven(pid):
    with pytest.raises(pg.Refused):
        pg.resolve(pid)


def test_new4_never_shares_a_home_with_another_family_of_its_world():
    pg.same_home(NEW[:2], NEW[2])
    for history, pid in ((NEW[:1], IDS[0]), (IDS[:1], NEW[0]), (NEW[:1], "gen.new4.v1.w1.i0")):
        with pytest.raises(pg.Refused):
            pg.same_home(history, pid)


def test_new4_is_not_one_of_the_conveyor_families_and_v1s_golden_list_does_not_hold_it():
    assert "new4" not in pg.FAMILIES and not any(".new4." in pid for pid in GOLDEN_IDS)


def test_golden_digest_new4_is_rebuildable():
    assert pg.set_digest(pg.all_ids("new4", 3), (0, 1)) == GOLDEN_NEW4


def test_the_engine_side_constants_are_pinned_to_the_registered_problems_own():
    """Stack owner's note (2026-12-05): the pure half carries its own literals; pinned here,
    not only inside the instruments self-check."""
    from snn_data_lake.readout import problem_generator_pure as pure

    assert pure.MIN_BUCKET == dc.MIN_BUCKET == 8 and pure.N_IN == dc.N_IN
    assert pure.LABELS == tp.LABELS == dc.LABELS and pure.bucket is dc.bucket
