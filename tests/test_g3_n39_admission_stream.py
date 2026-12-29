"""G10 N39 B4 (prereg section 28, docs PR 92 db0d693d1; A and B confirm): make_admission's
placement stream offsets by the ledger-GLOBAL batch id, so it leaves any claimed sub-range and
differs across arms whose ledgers differ (N37.2's common random numbers break). Opt-in fix:
`make_admission(..., per_problem_ledger=ledger)` offsets by the problem's OWN batch ordinal on that
ledger (0 for its first batch), so equal admission seeds give equal streams on any two ledgers. The
default (no ledger) keeps the global offset byte for byte (G3's callers and pins unchanged). Reds'
intents, committed first; scripted learners on tmp_path lakes; nothing measured."""

import pytest
from test_growth_loop import VALUES, GrowthLoop, ScriptedLearner, _born, _source

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.growth_loop import Ledger, make_admission
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2

S = 9950


def _adm(seed=S, **kw):
    return make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=seed,
        **kw,
    )


@pytest.fixture
def seeds(monkeypatch):
    seen = []
    real = gl.place_labeled

    def spy(*args, **kw):
        seen.append((kw["problem_id"], kw["seed"]))
        return real(*args, **kw)

    monkeypatch.setattr(gl, "place_labeled", spy)
    return seen


def _call(adm, problem, batch_id, units=None):
    units = _source(9)(9) if units is None else units
    return adm(units, problem, batch_id, resolve_problem=lambda p: True, known_unit=lambda u: False)


def _other_births(ledger, n, draw):
    for b in range(n):
        _born(ledger, draw(9), "other", b)


def _grow(ledger, adm, problem, draw):
    """One admitted batch of `problem`, journaled with the units the admission labelled."""
    batch, units = ledger.next_batch_id(), draw(9)
    labels, _t = _call(adm, problem, batch, units)
    ledger.record_units(units, list(labels), problem, batch)


def test_the_problem_stream_is_equal_on_ledgers_with_different_histories(tmp_path, seeds):
    busy, fresh = Ledger(tmp_path / "a.bin", VALUES), Ledger(tmp_path / "b.bin", VALUES)
    _other_births(busy, 4, _source(9))
    _call(_adm(per_problem_ledger=busy), "p", busy.next_batch_id())
    _call(_adm(per_problem_ledger=fresh), "p", fresh.next_batch_id())
    assert [s for p, s in seeds if p == "p"] == [S, S]  # global ids 4 and 0, one stream


def test_the_problem_stream_counts_only_the_problems_own_batches(tmp_path, seeds):
    ledger, draw = Ledger(tmp_path / "a.bin", VALUES), _source(9)
    _other_births(ledger, 3, draw)
    adm = _adm(per_problem_ledger=ledger)
    for _ in range(3):
        _grow(ledger, adm, "p", draw)
        _born(ledger, draw(9), "other", ledger.next_batch_id())  # interleaved foreign batches
    assert [s for p, s in seeds if p == "p"] == [S, S + 1, S + 2]


def test_the_default_stream_still_offsets_by_the_global_batch_id(tmp_path, seeds):
    """Pin (built behaviour): no ledger given, G3's own callers keep seed + global batch id."""
    _call(_adm(), "p", 4)
    assert [s for p, s in seeds if p == "p"] == [S + 4]


def test_a_growth_loop_with_the_problem_stream_draws_ordinals_zero_up(tmp_path, seeds):
    """Loop level: five batches under first=52 after four foreign batches draw S..S+4."""
    for name in ("busy", "fresh"):
        ledger, draw = Ledger(tmp_path / f"{name}.bin", VALUES), _source(9)
        if name == "busy":
            _other_births(ledger, 4, draw)
        loop = GrowthLoop(
            ScriptedLearner(["CAPACITY"]),
            "p",
            ledger,
            draw,
            9,
            admission=_adm(per_problem_ledger=ledger),
        )
        loop.run()
    got = [s for p, s in seeds if p == "p"]
    assert got == [S, S + 1, S + 2, S + 3, S + 4] * 2


def test_the_problem_stream_never_leaves_seed_block(tmp_path, seeds):
    ledger, draw = Ledger(tmp_path / "a.bin", VALUES), _source(9)
    adm = _adm(seed=9999, per_problem_ledger=ledger)
    for _ in range(2):
        _grow(ledger, adm, "p", draw)
    assert [s for p, s in seeds if p == "p"] == [9999, 9000]
