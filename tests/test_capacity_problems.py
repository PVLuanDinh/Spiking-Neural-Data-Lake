"""The capacity family as real `Problem`s on the engine side (G2's author's items 1-6, Dec 6 01:37Z;
A+B's terms for the committed served table, 01:39Z). Construction only: no learner is taught."""

import concurrent.futures
import json
import shutil
import subprocess
import sys

import pytest

from snn_data_lake.instruments import capacity_family as cf
from snn_data_lake.readout import problem_generator_pure as pg
from snn_data_lake.readout import taught_problems as tp

# G2's B(b) + A golden digests, committed in this file BEFORE the family's readout commit. The
# table digest covers the served index list, every served quad and the refused counts of worlds 0
# and 1; the set digest covers every episode of every split of every served id at seeds 0 and 1.
GOLDEN_TABLE = {
    "cap4r": "bbc685daf4de2e83111ea273a16cde3a21a6a0f36e4d24836206d685c82ccf5d",
    "cap4": "770dbcaf09d9427af794fb313b57e0acfdb68082c73c19b0e9624e8a04357801",
    "cap4d": "aeddf41b5966a06f7ced55eb1e29949c4d694db8bd124501c47e4fdf42131c84",
}
GOLDEN_SET = {
    "cap4r": "498f3c199fc82391cbadf44e16e6dbe0050a6ed57701d96106729c03b3b3d8a0",
    "cap4": "5ad62a6629952deab4f9b053ed31decde45493c0fbe76a132a183ab5ac2ab690",
    # GOLDEN_SET_CAP4D (G2 line section 8)
    "cap4d": "0de74e08ce1374ec5e4f6acc9589c71c47f6a1af5719cb47248a277ad2660844",
}


@pytest.mark.parametrize("family", ["cap4r", "cap4", "cap4d"])
def test_golden_table_and_set_digests_are_rebuildable(family):
    r = cf.record(family)
    assert r["table_content_digest"] == GOLDEN_TABLE[family]
    assert r["set_digest"] == GOLDEN_SET[family]


def test_the_set_digest_rebuilds_in_a_fresh_process():
    here = cf.record("cap4r")["set_digest"]
    code = (
        "from snn_data_lake.instruments import capacity_family as cf;"
        "print(cf.record('cap4r')['set_digest'])"
    )
    there = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert there.stdout.strip() == here


@pytest.mark.parametrize(
    "bad",
    [
        "GEN.cap4r.v1.w0.i0",  # upper case
        "gen.CAP4R.v1.w0.i0",
        "gen.Cap4.v1.w0.i0",
        "gen.cap4r.v1.w00.i0",  # leading zero
        "gen.cap4r.v1.w0.i1",  # TRAIN only
        "gen.cap4.v1.w0.i9",
        "gen.cap4r.v2.w0.i0",
        "gen.cap4r.v1.w0.i0 ",
    ],
)
def test_one_grammar_refuses_every_non_canonical_capacity_id(bad):
    with pytest.raises(pg.Refused):
        pg.parse(bad)


def test_the_id_set_is_closed_to_the_committed_table():
    """resolve refuses by name a world or index the table does not hold; it never computes one."""
    for family in pg.CAPACITY:
        served = set()
        for index in range(pg.MAX_INDEX + 1):
            try:
                pg.resolve(f"gen.{family}.v1.w0.i{index}")
            except pg.Refused:
                continue
            served.add(f"gen.{family}.v1.w0.i{index}")
        assert served == set(pg.all_ids(family, 0)) == set(cf.all_ids(family, 0))
    with pytest.raises(pg.Refused, match="world 2 is not in the committed"):
        pg.resolve("gen.cap4r.v1.w2.i0")
    with pytest.raises(pg.Refused, match="not a served"):
        pg.resolve("gen.cap4.v1.w0.i110")


def test_a_capacity_id_is_a_problem_with_the_existing_splits():
    pid = pg.all_ids("cap4r", 1)[3]
    p = pg.resolve(pid)
    assert isinstance(p, tp.Problem) and p.kind == "gen"
    teach = p.items(0, "teach")
    assert len(teach) == 4 and {it[2] for it in teach} == {0, 1}
    assert [(pg.text(it), pg.label(it)) for it in teach] == cf.items(pid)
    for split in ("validation", "future"):
        eps = p.episodes(0, split)
        assert p.presentations(0, split) == len(eps) == tp.PASSES * 4
        assert {e[-1].text for e in eps} == {
            pg.text(it) for it in teach
        }  # future REPEATS the items
    with pytest.raises(PermissionError):
        p.episodes(0, "future_d")
    assert len(tp.teaching_sequence(p, 0, 2)) == 8
    assert "REPEATS" in cf.record("cap4")["splits"]


def test_the_record_keeps_the_source_blobs_beside_the_set_digest():
    r = cf.record("cap4")
    assert set(r["source_blob"]) == {*pg.CAP_SOURCES, cf.TABLE_PATH}
    assert all(len(v) == 40 for v in r["source_blob"].values())
    assert r["set_digest"] not in r["source_blob"].values()


def test_a_changed_source_makes_the_table_stale_and_the_family_refused(monkeypatch):
    real = pg.blob_sha
    monkeypatch.setattr(
        pg, "blob_sha", lambda rel: "0" * 40 if rel.startswith("growth/") else real(rel)
    )
    with pytest.raises(pg.Refused, match="stale .*capacity_certificate"):
        pg.resolve("gen.cap4.v1.w0.i0")


SMALL = {"cap4r": (0,), "cap4": (0,), "cap4d": ()}  # seconds to rebuild


@pytest.mark.parametrize("family,world", [(f, w) for f in cf.FAMILIES for w in cf.CHECK_WORLDS[f]])
def test_a_rebuilt_world_equals_the_committed_table_byte_for_byte(family, world):
    """The one place a battery rebuilds: one test per world, so slow ones run in parallel."""
    assert cf.check_table({f: (world,) if f == family else () for f in cf.FAMILIES})


def test_the_equality_red_catches_a_hand_edit_and_an_encoder_change(monkeypatch, tmp_path):
    assert cf.check_table(SMALL)
    edited = tmp_path / "capacity_table.json"
    edited.write_text(
        cf._table_file().read_text(encoding="ascii").replace("(", "( ", 1), encoding="ascii"
    )
    monkeypatch.setattr(cf, "_table_file", lambda: edited)
    assert not cf.check_table(SMALL)
    monkeypatch.undo()
    from snn_data_lake.growth import capacity_certificate as cc

    real_keys = cc.current_keys
    monkeypatch.setattr(cc, "current_keys", lambda lr, ts, *a: [k[1:] for k in real_keys(lr, ts)])
    assert not cf.check_table(SMALL)


# ---- the worlds no battery rebuilds (reviewers A and B, 2026-12-22) ----


def _planted(monkeypatch, tmp_path, edit):
    """The committed table with `edit` applied, in generated form, beside the committed record."""
    doc = cf._table_doc()
    edit(doc)
    table = tmp_path / "capacity_table.json"
    shutil.copy(cf._pin_file(), tmp_path / cf._pin_file().name)
    table.write_text(cf._dumps(doc), encoding="ascii", newline="\n")
    monkeypatch.setattr(cf, "_table_file", lambda: table)


def test_the_record_and_the_cheap_checks_hold_every_world_and_the_rebuilt_list_is_dated():
    assert cf.pin_faults() == [] and cf.cheap_faults() == []
    assert cf.CHECK_WORLDS == {
        "cap4r": (0, 1, *range(100, 124)),
        "cap4": (0, 1),
        "cap4d": (0, 1, 200, 300, 400),
    }


def test_the_committed_record_is_a_full_build_of_every_world():
    doc = json.loads(cf._pin_file().read_text(encoding="ascii"))
    want = {f"{f} w{w}" for f, ws in cf.TABLE_WORLDS.items() for w in ws}
    assert set(doc["run"]["seconds"]) == want and doc["run"]["worlds_built"] == len(want)
    files = {k.split(":")[0] for k in doc["parts"]["functions"]}
    assert files >= {*pg.CAP_SOURCES, "growth/grown_cascade.py", "growth/grown_code.py"}
    read = {k.rpartition(".")[2] for k in doc["parts"]["constants"]}
    assert read >= {"EXTRA_K", "T_POST_G", "TRAIN"}


def test_red_a_changed_unit_builder_with_old_rows(monkeypatch):
    from snn_data_lake.instruments import g10_shared_weights as sw

    real = sw.pc_units

    def pc_units(*a, **k):
        return real(*a, **k)

    monkeypatch.setattr(sw, "pc_units", pc_units)
    assert "instruments/g10_shared_weights.py:pc_units" in cf.pin_faults()
    assert cf.cheap_faults() == []  # the rows alone cannot see it


def test_red_the_unit_limit_moves_from_another_file():
    """EXTRA_K is computed at import by grower.unit_batch: its own line and file do not move."""
    code = (
        "from snn_data_lake.growth import grower as gr; real = gr.unit_batch\n"
        "gr.unit_batch = lambda *a, **k: real(*a, **k) + 1\n"
        "from snn_data_lake.instruments import capacity_family as cf; print(cf.pin_faults())"
    )
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "['snn_data_lake.instruments.g10_shared_weights.EXTRA_K']"


def test_red_a_hand_edited_row_in_a_world_no_battery_rebuilds(monkeypatch, tmp_path):
    def swap(doc):
        a, b, c, d = doc["table"]["cap4d"][201][0]
        doc["table"]["cap4d"][201][0] = [b, a, c, d]  # still obeys the draw and text rules

    _planted(monkeypatch, tmp_path, swap)
    assert 201 in cf.PINNED_WORLDS["cap4d"] and cf.check_table(SMALL)  # the rebuild cannot see it
    assert cf.pin_faults() == ["the table"]
    assert cf.cheap_faults() == ["cap4d w201: key digest"]


def test_red_a_changed_b1_rule_reaches_every_world(monkeypatch):
    """B1's own code is not part of the build: the record cannot see it, the cheap checks must."""
    from snn_data_lake.instruments import delayed_cue as dc

    monkeypatch.setattr(dc, "firewall_kind", lambda text: "arm")
    assert cf.pin_faults() == []
    want = [f"{f} w{w}: B1" for f in cf.FAMILIES for w in cf.TABLE_WORLDS[f]]
    assert sorted(cf.cheap_faults()) == sorted(want) and len(want) == 86


def test_red_a_source_hash_updated_by_hand_without_a_rebuild(monkeypatch, tmp_path):
    def stamp(doc):
        doc["provenance"]["source_blob"][pg.CAP_SOURCES[1]] = "0" * 40

    _planted(monkeypatch, tmp_path, stamp)
    assert cf.pin_faults() == ["the table"]


def test_red_a_record_edited_by_hand_and_a_missing_record(monkeypatch, tmp_path):
    _planted(monkeypatch, tmp_path, lambda doc: None)
    assert cf.pin_faults() == []
    pin = json.loads(cf._pin_file().read_text(encoding="ascii"))
    pin["parts"]["functions"].popitem()
    cf._pin_file().write_text(cf._dumps(pin), encoding="ascii")
    assert "the record was edited by hand" in cf.pin_faults()
    cf._pin_file().unlink()
    with pytest.raises(AssertionError, match="no record"):
        cf.self_check()


def test_a_full_build_resumes_and_rebuilds_a_world_built_by_other_code(monkeypatch, tmp_path):
    """`write_table` on two small worlds, its jobs run inline (no process pool inside a battery)."""

    class Inline:
        def __init__(self, *a, **k): ...
        def __enter__(self):
            return self

        def __exit__(self, *a): ...
        def submit(self, fn, *a):
            job = concurrent.futures.Future()
            job.set_result(fn(*a))
            return job

    want = cf.render_table(SMALL)
    monkeypatch.setattr(cf, "ProcessPoolExecutor", Inline)
    monkeypatch.setattr(cf, "TABLE_WORLDS", SMALL)
    monkeypatch.setattr(cf, "_table_file", lambda: tmp_path / "capacity_table.json")
    work, built = tmp_path / "work", []
    real = cf.build_world
    monkeypatch.setattr(cf, "build_world", lambda f, w: built.append((f, w)) or real(f, w))
    cf.write_table(work)
    assert sorted(built) == [("cap4", 0), ("cap4r", 0)] and cf.pin_faults() == []
    assert cf._table_file().read_text(encoding="ascii") == want
    cf.write_table(work)
    assert len(built) == 2  # resumed: nothing is built twice
    path = work / "cap4-w0.json"
    doc = json.loads(path.read_text(encoding="ascii"))
    doc["parts"]["functions"]["growth/grown_code.py:latency"] = "0" * 64
    path.write_text(json.dumps(doc), encoding="ascii")
    cf.write_table(work)
    assert built[2:] == [("cap4", 0)]


def test_the_self_check_names_the_worlds_no_battery_rebuilds(capsys):
    cf.self_check()
    out = capsys.readouterr().out
    assert "2 here, 33 by tests/test_capacity_problems.py" in out
    assert "record: 53 (cap4d w201, cap4d w202," in out and "cap4d w423)" in out


def test_the_instrument_draws_through_readouts_one_mechanism():
    assert not hasattr(cf, "_candidates") and not hasattr(cf, "_ID") and not hasattr(cf, "_XOR")
    assert cf.stream_key is pg.cap_stream_key and cf.Refused is pg.Refused
    table = pg.cap_table()
    for family in pg.CAPACITY:
        for world in cf.WORLDS:
            assert cf.layout(family, world)["problems"] == table[family][world]


def test_b1_holds_on_every_served_capacity_id_and_a_shared_bucket_is_caught(monkeypatch):
    for family in pg.CAP_ALL:  # cap4d added for G2 section 8 (F on cap4d ids)
        for world in cf.WORLDS:
            assert all(cf.check_b1(pid)["ok"] for pid in pg.all_ids(family, world))
    pid = pg.all_ids("cap4", 0)[0]
    a, b, c, d = pg.cap_quad(pid)
    monkeypatch.setattr(
        pg, "cap_quad", lambda _pid: (a, b, a, d)
    )  # planted: one word in both positions
    r = cf.check_b1(pid)
    assert not r["ok"]


def test_b1_refuses_a_text_whose_firewall_kind_is_not_reject(monkeypatch):
    from snn_data_lake.instruments import delayed_cue as dc

    pid = pg.all_ids("cap4r", 0)[0]
    monkeypatch.setattr(dc, "firewall_kind", lambda text: "arm")
    assert not cf.check_b1(pid)["b1"]["firewall_reject"]


def test_b12_a_learning_off_read_on_a_capacity_id_leaves_the_learner_byte_identical():
    unit = tp.canonical_incumbent(0)
    for family in pg.CAP_ALL:  # cap4d added for G2 section 8
        assert tp.check_b12(unit, pg.resolve(pg.all_ids(family, 0)[0]), 0)["ok"]


def test_every_capacity_id_stays_unscoreable_until_g2s_line():
    from snn_data_lake.readout import taught_problems as tp

    for family in pg.CAP_ALL:
        if family not in tp.CAP_SCOREABLE:
            with pytest.raises(pg.Refused, match="outside the registered set"):
                pg.scoreable(pg.all_ids(family, 0)[0])


def test_the_committed_switch_is_exactly_g2s_line():
    """G2 section 8, at SHA_FLIP, no monkeypatch: the committed set is the line's one family, and
    its ids pass; a family added without a dated line fails here."""
    from snn_data_lake.readout import taught_problems as tp

    assert tp.CAP_SCOREABLE == frozenset({"cap4d"})
    pg.scoreable(pg.all_ids("cap4d", 0)[0])
    for family in ("cap4r", "cap4"):
        with pytest.raises(pg.Refused, match="outside the registered set"):
            pg.scoreable(pg.all_ids(family, 0)[0])


def test_the_switch_is_per_family_and_outside_the_table_sources(monkeypatch):
    """G2 section 8: one family in, the others still refused; new4 always refused; the switch's file
    is not a table source, so moving it leaves the committed table fresh."""
    from snn_data_lake.readout import taught_problems as tp

    assert not any("taught_problems" in s for s in pg.CAP_SOURCES)
    monkeypatch.setattr(tp, "CAP_SCOREABLE", frozenset({"cap4d"}))
    pg.scoreable(pg.all_ids("cap4d", 0)[0])
    for family in pg.CAPACITY:
        with pytest.raises(pg.Refused, match="outside the registered set"):
            pg.scoreable(pg.all_ids(family, 0)[0])
    with pytest.raises(pg.Refused, match="testbed-only"):
        pg.scoreable("gen.new4.v1.w0.i0")
