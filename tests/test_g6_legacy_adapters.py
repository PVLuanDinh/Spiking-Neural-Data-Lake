"""G6 / T114 A6 legacy reversible adapters (Luan's Dec 5 ruling: whole units, reversible overlay):
in-place zero-and-restore overlays for the census's REQUIRED_UNMAPPED legacy populations, and their
use inside `g6_mask_binding.BoundMaskProblem`'s reads."""

import pytest

from snn_data_lake.instruments import g6_legacy_adapters as la
from snn_data_lake.instruments import g6_mask_binding as g
from snn_data_lake.instruments import joint_mask_search as jms

SEED = 12101


def test_self_check_runs():
    la.main()


def test_builders_cover_every_required_unmapped_population_but_the_born_one():
    from snn_data_lake.instruments.eligible_circuit_census import RECORDS

    required = {r.owner_path for r in RECORDS if r.disposition == "REQUIRED_UNMAPPED"}
    covered = set(la.BUILDERS) | {p for p, a in la.ALIASES.items() if a in la.BUILDERS}
    assert required - covered == {"Brain._g9_actors"}


class _Toy:
    def __init__(self):
        self.W = [[0.0, 1.0, 2.0], [3.0, 0.0, 4.0], [5.0, 6.0, 0.0]]


def _toy_adapter(obj):
    acc = la.Accessor(obj, "W")
    return la.UnitOverlay("toy.legacy", [("neuron", 3, [(acc, 0), (acc, 1)])])


def _bound_with_toy():
    bound, spec = g.planted_bound(SEED)
    toy = _Toy()
    ad = _toy_adapter(toy)
    domain = bound.domain + tuple(("legacy", "toy.legacy", e) for e in ad.elements())
    b2 = g.BoundMaskProblem(
        bound.factory,
        domain,
        bound.problem,
        SEED,
        bound.reader,
        bound.retention,
        retention_route=bound.retention_route,
        adapters={"toy.legacy": ad},
    )
    return b2, toy


def test_bound_problem_refuses_a_legacy_element_without_its_adapter():
    bound, _ = g.planted_bound(SEED)
    domain = bound.domain + (("legacy", "toy.legacy", ("neuron", 0)),)
    with pytest.raises(g.MaskRefused, match="needs its adapter"):
        g.BoundMaskProblem(
            bound.factory,
            domain,
            bound.problem,
            SEED,
            bound.reader,
            bound.retention,
            retention_route=bound.retention_route,
        )


def test_reads_run_with_the_legacy_units_masked_and_restore_after():
    b, toy = _bound_with_toy()
    seen = []
    refit = b.reader.refit

    def spy(fac, teach):
        seen.append([row[:] for row in toy.W])
        return refit(fac, teach)

    b.reader.refit = spy
    mask = list(jms._full(b.n))
    mask[-3] = False  # legacy neuron 0 off
    b.evaluate(mask)
    assert seen[-1][0] == [0.0, 0.0, 0.0] and seen[-1][1][0] == 0.0
    assert toy.W == _Toy().W, "restored after the read"
    b.check_reversible()


def test_cost_counts_legacy_units_and_their_surviving_weights():
    b, _ = _bound_with_toy()
    full = list(jms._full(b.n))
    off = full[:]
    off[-3] = False
    assert b.cost(full) - b.cost(off) == (3 + 6) - (2 + 2)


def test_work_read_discloses_a_dropped_legacy_unit_as_unmetered():
    b, _ = _bound_with_toy()
    full = list(jms._full(b.n))
    b.work_per_tick(full)
    assert b.unmetered_legacy == set()
    off = full[:]
    off[-1] = False
    b.work_per_tick(off)
    assert b.unmetered_legacy == {"toy.legacy"}


def test_a_write_to_a_masked_legacy_population_inside_a_read_is_refused_and_restored():
    b, toy = _bound_with_toy()
    refit = b.reader.refit

    def writes(fac, teach):
        toy.W[2][0] = 99.0
        return refit(fac, teach)

    b.reader.refit = writes
    mask = list(jms._full(b.n))
    mask[-3] = False
    with pytest.raises(la.AdapterRefused):
        b.evaluate(mask)
    assert toy.W == _Toy().W


@pytest.mark.timing
def test_real_brain_adapters_mask_one_unit_each_and_restore_exactly(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    from snn_data_lake.engine.brain import make_brain

    brain = make_brain(seed=7, persist=False)
    try:
        fresh = la.adapters_for(brain)
        # lazily built populations (NGSNN: first refit; PC, JEPA: first tick) start with ZERO units
        assert (
            fresh["Brain.neuro._model"].elements() == []
            and fresh["Brain.neuro._model"].cost(()) == 0
        )
        for _ in range(60):
            brain.tick()
        # the held grid readers fill only when a grid task is carried (a toy recolour task, scored
        # stamp: toy values; a scratch home, so the live-home refusal does not apply)
        demos = [([[1, 2], [2, 1]], [[3, 4], [4, 3]]), ([[2, 1], [1, 1]], [[4, 3], [3, 3]])]
        stamp = {"stream": "scored", "level": "toy", "seed": 0, "sitting": "g6-test"}
        brain.answer_grid_task(demos, [[[1, 1], [2, 2]]], carry=True, source=stamp)
        ads = la.adapters_for(brain)
        assert set(ads) == set(la.BUILDERS)
        before = {p: a.digest() for p, a in ads.items()}
        first = {p: {a.elements()[0]} for p, a in ads.items()}
        for p, a in ads.items():
            assert a.cost(first[p]) < a.cost(()), p
        with la.overlays(ads, first):
            assert {p: a.digest() for p, a in ads.items()} != before
        assert {p: a.digest() for p, a in ads.items()} == before
    finally:
        brain.close()


def test_grid_held_overlay_masks_a_reader_and_restores_it():
    """Brain._grid_held (main merge into PR 108): unit = held reader; an off reader reads as a
    zero beta with a matching sha256 inside the overlay, every byte back after; no held set = zero
    units."""
    import hashlib

    import numpy as np

    def rec(i, vals):
        raw = np.asarray(vals, dtype="<f4").tobytes()
        return {"index": i, "beta_hex": raw.hex(), "sha256": hashlib.sha256(raw).hexdigest()}

    from snn_data_lake.readout.grid_answer import HeldSet

    held = HeldSet()
    held.readers = [rec(0, [1.0, 0.0, 2.0]), rec(1, [0.0, 3.0, 0.0])]
    ad = la.GridHeldOverlay("Brain._grid_held", held)
    assert ad.elements() == [("reader", 0), ("reader", 1)]
    before, first = ad.digest(), held.readers[0]
    assert ad.cost(()) == 2 + 3 and ad.cost({("reader", 0)}) == 1 + 1
    with ad.overlay({("reader", 0)}):
        r = held.readers[0]
        assert r is first and bytes.fromhex(r["beta_hex"]) == bytes(12)
        assert hashlib.sha256(bytes(12)).hexdigest() == r["sha256"]
    assert ad.digest() == before
    with pytest.raises(la.AdapterRefused):
        with ad.overlay({("reader", 1)}):
            held.readers[0]["beta_hex"] = "00" * 12  # a write while masked
    with pytest.raises(la.AdapterRefused):  # D low 2: a use appended inside is a write too
        with ad.overlay({("reader", 1)}):
            held.uses.append({"task": "t", "reader": 0})
    held.uses.clear()
    assert la.GridHeldOverlay("Brain._grid_held", None).elements() == []


def test_the_night_flush_writes_nothing_while_a_grid_overlay_is_open(tmp_path, monkeypatch):
    """Reviewer D low 1: a reader kept this session sits past the flush's head check, so the flush
    must refuse while an overlay holds zero betas (they would be permanent under P4b)."""
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    from snn_data_lake.engine.brain import make_brain

    brain = make_brain(seed=7)
    try:
        demos = [([[1, 2], [2, 1]], [[3, 4], [4, 3]]), ([[2, 1], [1, 1]], [[4, 3], [3, 3]])]
        stamp = {"stream": "scored", "level": "toy", "seed": 0, "sitting": "g6-test"}
        brain.answer_grid_task(demos, [[[1, 1], [2, 2]]], carry=True, source=stamp)
        ad = la.adapters_for(brain)["Brain._grid_held"]
        assert ad.elements()
        first = ad.elements()[0]
        with ad.overlay({first}):
            assert brain._flush_grid_held() is False
        assert brain.state()["grid_held_flush_skipped"] == 1  # D: a skipped night shows
        # C F1: a second overlay on the same set closing while the first is open leaves it closed
        # to the flush (a single flag would have let the zero beta through)
        other = la.adapters_for(brain)["Brain._grid_held"]
        with ad.overlay({first}):
            with other.overlay(()):
                pass
            assert brain._flush_grid_held() is False
            assert brain._grid_held.readers[0]["beta_hex"].strip("0") == ""
        assert brain.state()["grid_held_flush_skipped"] == 2
        assert brain._flush_grid_held() is True
    finally:
        brain.close()


def test_a_mask_with_legacy_units_is_judged_under_its_own_prepared_row():
    """The second arm freezes each winner as a prepared row: the row alone gives the mask back. The
    save step applies a row to the born population only: a domain with legacy units is refused."""
    bound, _ = _bound_with_toy()
    full = jms._full(bound.n)
    mask = (*full[:-2], 0, 1)  # one legacy unit off
    row = g.prepared_row(bound.domain, mask, "g6b:test", 0)
    assert g.mask_from_prepared(bound.domain, row) == mask
    assert row["mask_digest"] != g.prepared_row(bound.domain, full, "g6b:test", 0)["mask_digest"]
    with pytest.raises(g.MaskRefused, match="born population"):
        g.MaskedNetwork(bound.factory, bound.domain)
