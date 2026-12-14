"""CI1 driver bug found by the CI0 build thread (2026-12-03): a class-target brain journals the
CLASS LABEL as the percept category, but reopen hydration checked it against the arm learner's
PROTOTYPE count ("vocab") and prototype-durability proofs ("stale_proto"), so every class id >=
n_units was refused and the grower hydrated nothing. Fix: Brain(class_vocab=K) declares the
label space; its percept events carry K as their durability proof and hydration checks
categories against K. Red: the same journal reopened WITHOUT class_vocab hydrates 0 pairs.
Default brain unchanged. Dev seed 15000 (R2 P3 block). RED FIRST: written before class_vocab
existed."""

import random

import pytest

DEV_SEED = 15000


def _vec(seed, width=64):
    rng = random.Random(seed)
    return [rng.random() for _ in range(width)]


def _brain(**kw):
    from snn_data_lake.engine.brain import make_brain

    return make_brain(seed=DEV_SEED, persist=True, device="cpu", **kw)


def _journal_and_reopen(first_kw, second_kw, labels=(17, 18, 19)):
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        b = _brain(**first_kw)
        try:
            for i in range(12):
                b.neuro.observe(_vec(i), labels[i % len(labels)])
        finally:
            b.close()
        b = _brain(**second_kw)
        try:
            return len(b.neuro._buf_x), dict(b.neuro.transition_refusals)
        finally:
            b.close()


def test_a_class_vocab_brain_hydrates_class_labels_above_the_prototype_count():
    n, refusals = _journal_and_reopen({"class_vocab": 20}, {"class_vocab": 20})
    assert n == 11 and not refusals


def test_red_without_class_vocab_the_same_journal_hydrates_nothing():
    n, refusals = _journal_and_reopen({"class_vocab": 20}, {})
    assert n == 0 and set(refusals) <= {"vocab", "stale_proto"} and refusals


def test_a_label_outside_the_vocabulary_is_refused():
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        b = _brain(class_vocab=20)
        try:
            with pytest.raises(ValueError, match="REFUSED"):
                b.set_class_target(20)
            b.set_class_target(19)
        finally:
            b.close()
    with pytest.raises(ValueError, match="REFUSED"):
        _brain(class_vocab=0)
