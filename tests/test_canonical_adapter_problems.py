"""The posed path's closed problem allow-list (growth_loop.CANONICAL_PROBLEMS; record
canonical-adapter-problems-1205.md). Dev seed 9000 is already exposed; no claim is made from it."""

import copy
import hashlib
import pickle

import pytest

from snn_data_lake.growth import capacity_certificate as cc
from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp

SEED = 9000


def _adapter(pid, seed=SEED):
    return gl.CanonicalGrowthAdapter(tp.canonical_incumbent(seed), tp.PROBLEMS[pid], seed=seed)


def test_the_list_is_closed_and_every_new_entry_cites_its_c16_pass():
    assert gl.CANONICAL_PROBLEMS == ("ii.xor", "ii.twin", "c1d")
    assert "c1d" in gc.C16_PROBLEMS  # the port positive control that licensed the entry
    for pid in sorted(set(tp.PROBLEMS) - set(gl.CANONICAL_PROBLEMS)):
        with pytest.raises(ValueError, match="registered ii.xor/ii.twin/c1d problem required"):
            _adapter(pid)
    with pytest.raises(ValueError, match="registered"):  # identity, not a lookalike
        gl.CanonicalGrowthAdapter(
            tp.canonical_incumbent(SEED), copy.deepcopy(tp.PROBLEMS["c1d"]), seed=SEED
        )
    with pytest.raises(ValueError, match="registered"):  # a generated problem
        gl.CanonicalGrowthAdapter(
            tp.canonical_incumbent(SEED), tp.Problem("c1d", "combo", family="c1d"), seed=SEED
        )


def test_c1d_constructs_its_complete_one_epoch_item_set():
    """Reviewer C: a combo-kind problem's single construction epoch is its 32 teach-split items
    (8 of the 16 distractor combos x 4 (p, q)), all distinct probe texts, equal to n_teach_codes."""
    a = _adapter("c1d")
    assert len(a._texts) == len(set(a._texts)) == tp.PROBLEMS["c1d"].n_teach_codes(SEED) == 32
    assert set(a._labels) <= set(a.learner.responses)


def test_s0c1_is_still_refused_and_would_fail_the_item_set_check():
    """i.S0C1 passed C16 through the probe-only arm reader, where its 8 taught episodes read as 4
    texts twice. The adapter's complete-item-set check needs distinct texts equal to the code count,
    so acceptance would need that check changed: not done (it must stay); S0C1 is not listed."""
    problem, reader = tp.PROBLEMS["i.S0C1"], tp.Reader(tp.canonical_incumbent(SEED))
    texts = [reader.text(e) for e in next(iter(problem.teach_epochs(SEED, 1)))]
    assert len(texts) == problem.n_teach_codes(SEED) == 8 and len(set(texts)) == 4
    with pytest.raises(ValueError, match="registered"):
        _adapter("i.S0C1")


@pytest.mark.parametrize(
    "pid, kind", [("ii.xor", "CAPACITY"), ("ii.twin", "SEPARABLE"), ("c1d", "CAPACITY")]
)
def test_first_diagnosis_at_zero_units_equals_the_certificate_called_directly(pid, kind):
    """The recorded first diagnosis on dev seed 9000, and reviewer C's question: with no grown unit
    the adapter's reading is the certificate's own reading of the bare learner on those items."""
    a = _adapter(pid)
    before = hashlib.sha256(pickle.dumps(cc._detached_copy(a.learner))).hexdigest()
    assert a.diagnose() == kind
    direct = cc.diagnose(
        tp.canonical_incumbent(SEED), a._texts, a._labels, history_texts=None, units=()
    )
    log = dict(a.last_diagnosis.log)
    assert log.pop("licence") == gl.FROZEN_ONLY_LICENCE
    assert (direct.kind, direct.log) == (kind, log)
    assert hashlib.sha256(pickle.dumps(cc._detached_copy(a.learner))).hexdigest() == before


#: sha256 of repr((texts, labels)) of the adapter's construction at seed 9000, taken on 8afd76df
#: (before the list gained c1d): ii.xor and ii.twin construct byte-identically before and after
BEFORE = {
    "ii.xor": "5de8c61f7fba275b1c0347139cdaabab24602e7bbcda4dda940aaef22048a5b8",
    "ii.twin": "68b378bc0785a666a93784164d3f9da3b480c18d0541e19b0683192d81946347",
}


@pytest.mark.parametrize("pid", sorted(BEFORE))
def test_the_original_two_construct_byte_identically(pid):
    a = _adapter(pid)
    assert hashlib.sha256(repr((a._texts, a._labels)).encode()).hexdigest() == BEFORE[pid]


@pytest.mark.parametrize("pid", ["i.S1C0", "i.S1C1", "U", "U_S", "i.S0C1", "ac1d"])
def test_state_and_unsolvable_problems_stay_refused(pid):
    """Closed both ways: the adapter's probe-only reader cannot carry the state problems."""
    assert pid in tp.PROBLEMS and pid not in gl.CANONICAL_PROBLEMS
    with pytest.raises(ValueError, match="registered ii.xor/ii.twin/c1d problem required"):
        _adapter(pid)


def test_no_held_out_c1d_item_reaches_the_adapters_texts():
    """c1d has per-seed held-out splits; the adapter reads `teach_epochs(seed, 1)` only."""
    problem, texts = tp.PROBLEMS["c1d"], set(_adapter("c1d")._texts)
    for split in ("validation", "future", "future_d"):
        read = problem.construction_episodes(SEED, split, purpose="construction_check")
        held = {e[-1].text for e in read}
        assert held and not held & texts, split
