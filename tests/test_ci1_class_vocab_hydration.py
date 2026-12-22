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


def test_a_crashed_class_target_tail_is_kept_and_the_arm_rebuild_is_not_refused():
    """Reviewer D (PR 133, PR 55 x main): under a class target the prototype journal's proofs are
    in arm-prototype units and the percept rows' categories are class labels. A kill before the
    prototype flush must keep the class-labelled tail (no stale_proto), name the arm's recruits
    as lost, not rebuilt, beside the other residuals (never refused for the class count, no
    lineage drop), and keep the durable count in class units after a landed flush."""
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        b = _brain(class_vocab=20)
        try:
            for i in range(12):
                b.neuro.observe(_vec(i), (17, 18, 19)[i % 3])
            b._flush_prototypes = lambda: None  # the kill: no prototype flush
        finally:
            b.close()
        b = _brain(class_vocab=20)
        try:
            rebuild = b._r2_proto_rebuild or {}
            arm = rebuild.get("stores", {}).get("arm", {})
            assert "refused" not in arm and arm["lost"].startswith("class target"), arm
            assert "lost, not rebuilt (12 rows" in arm["lost"]
            assert rebuild["residual"]["arm"] == arm["lost"]
            assert not b._r2_adopted_drop
            assert rebuild.get("adopted") == "class target: not applicable"
            assert len(b.neuro._buf_x) == 11
            assert not dict(b.neuro.transition_refusals)
            assert b._r2_proto_boot == b._r2_proto_flushed == 20
            b._real_percept, b._audio_percept = [1.0] + [0.0] * 15, None
            b._consume_perception()  # a journaled vision recruit for the flush to write
            assert b._flush_prototypes()
            assert b._r2_proto_flushed == 20  # one unit: K, never the arm's prototype count
        finally:
            b.close()
