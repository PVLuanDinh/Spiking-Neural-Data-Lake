"""G2 / T110's problem contract (instruments/taught_problems.py, P2): the Problem record, its
splits as episodes (orders, presentation counts, the C1-d disjointness, the future_d guard), the
U / U_S fixtures read through a stateless reader, the predicate (B9), the budget (B11) and
learning OFF (B12), with every P2 red. No Brain is built; seeds are the dev block 8000-8003 and
the exposed scratch seed 8900."""

import pytest

from snn_data_lake.instruments import delayed_cue as dc
from snn_data_lake.instruments import inseparable_mapping as im
from snn_data_lake.instruments import taught_problems as tp

DEV = (8000, 8001, 8002, 8003)


def test_registry_covers_every_registered_problem():
    assert set(tp.PROBLEMS) == {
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
    }
    assert tp.PROBLEMS["i.S1C0"].delay_turns == 1 and tp.PROBLEMS["c1d"].delay_turns == 0


# D5-PRE commit 1 (PREREG A1.3 red (a), A2.N1, T5): every registered problem's episodes are
# byte-identical to the digests captured on the UNTOUCHED int3 2f5a9c22 (sha256 of repr of the
# tuple of Turn tuples, seed 8000; teach = epoch 1; future_d through construction_episodes for the
# combo problems). A changed delay on the problem path reds it.
T5_DIGESTS = {
    ("U", "teach1"): "fe5100cda9c1b28f9f883332034f75adc2070674d3aae8bd08227bde4bb45901",
    ("U", "validation"): "94a6e2d40a36d01c198c2dd30a9fe598d15ccdc259aba5091cb64ba4391f551e",
    ("U", "future"): "5c8a747da30a9675ea59f88e688d0cb558350ffb5bc25c0b1716fabc53390dfb",
    ("U_S", "teach1"): "e5d7e911185bc1c57d19079c08f49e39ffbc2bbb3c6e3a8e9f72939ce1632408",
    ("U_S", "validation"): "0b1422f4c2284c13c5ffbd20b9a26a623aad203634b5ad7cdf44ab8caf132326",
    ("U_S", "future"): "800ab4c5e155e2df4c791d08e4f7d8316838619ab6c688145d7235a2802c7b03",
    ("ac1d", "teach1"): "54bce66982c9968ff93917b450a54df588209c81199826371f3720f6d78b05c3",
    ("ac1d", "validation"): "46cec716b4cce8549a247e424634ee274db16f9e732d20d3143e452826cb8142",
    ("ac1d", "future"): "30e8e0ddebbdcf20ffdd41de992b8f76e9d94addda97f0f86b9063cd31e0a9f1",
    ("ac1d", "future_d"): "505b6632f029e39fca891cfee020d36550fb41d96358940cd557f949e075953b",
    ("aii", "teach1"): "5ab92c0e53aae593b7282a3280a7d9dfe3117ff4f8fb18bf72b873396b5f975f",
    ("aii", "validation"): "c2c651ff6b7d4171b293846557226b81348fe9bf09520b8a63286fd7cc2ae0fb",
    ("aii", "future"): "1ff404da517d14f7f9df4f13160fd0a0fa7aaa5c9d354c25f6dd1cbb8d247cc0",
    ("c1d", "teach1"): "395e209124c53cc8e64d3f190d41e7ca5ab3ff366acae406dc11b7c1dcf6f9c6",
    ("c1d", "validation"): "23c23926c09e7cc08a618a2d5db674e404534790fe29b8a394e3cfd79cf71ee3",
    ("c1d", "future"): "dbc7623fe8375359da62df6d04342342fa52819c0c4631f7ded07fe680421f03",
    ("c1d", "future_d"): "63a07c6caa51f93112b4beb2e0c77ac292186566575621a69599f583f1983a88",
    ("i.S0C0", "teach1"): "099a5e7450cef982573c599425037b8001bb18186652d6a2cf7a54d86543d0e1",
    ("i.S0C0", "validation"): "48fef766d8fea6d9e569c4ffe49ca02609788e003508a778a3496ce637d199cd",
    ("i.S0C0", "future"): "53cfad6bad77e1597ab25f3ffcee8875cab077e3e999f30fa62d805ca874497b",
    ("i.S0C1", "teach1"): "0f61f2b16b4d89663e30b2241cbbf9a49727919198d8d956d7e29bfc857fce4d",
    ("i.S0C1", "validation"): "a0bc81f3ca0b513827f6f42518659bc77d30c9ade33d19e41e04c70023deff81",
    ("i.S0C1", "future"): "7eabbefcd237d7ec67066c7a3504dcef3f183ff8e802b82038c8c538c2b5d505",
    ("i.S1C0", "teach1"): "23247542f1200a63050c00fd757e00b171421ec8c9523ee905bf2abaa70a5e3c",
    ("i.S1C0", "validation"): "5c2c0495a7b7cdd9d77ad6d11c419628b3aa3a5ca6ddfec13beaff2ed4adeb9e",
    ("i.S1C0", "future"): "d90ccb4db919ffbdd3747528a7e45aadf2aba9f81c1a91a91b0fddd7c20854cf",
    ("i.S1C1", "teach1"): "0b3eea4aed8477259c9e65cbd259a09e9ae1d25eb7aa4ef10a0494d65d138618",
    ("i.S1C1", "validation"): "868ac11dfc2f09ef8d7f58e9b2f5a33734ac1fa10a24ae303559e704451a91f5",
    ("i.S1C1", "future"): "67c14969a4934c21327a0cb65d3983b13213033541585e0e6ed90b9a0b8910f3",
    ("ii.twin", "teach1"): "ec939ee4ee55e55ae71c61116d9321b2baf2a6f950c1abf8093f4e56a1cbb66d",
    ("ii.twin", "validation"): "e1129567bdaff5dec746ad898904fba6dd26bcebcbad4fad1cc6f90aab191843",
    ("ii.twin", "future"): "0ed3b8379b05ff084e2bd9c4f7db4be7c6d2b7df6af0f5f86d289302fa95c237",
    ("ii.xor", "teach1"): "7e2b78bbe293989f01409a27064a09ffd4d35e48fa30dea2ae70018f8d4eab66",
    ("ii.xor", "validation"): "8bcf56fad8ac9b7e8cf011179d85e2df2e28ea3f6599d4a0b5bcfff6399ddf65",
    ("ii.xor", "future"): "c88dab2e3a567eb1a1b20bd4af697c778873b0f6ed8847ae94de6875ee0bffb4",
}
# the default-delay episode_i callers (A2.N1): episode_i, history_text, texts_i over all 8 items
T5_CALLER_DIGESTS = {
    "episode_i": "c0fa3bbf518e6403ad13d6b000a8ac47f88ae23494e71cb7b33c7ae3df54356d",
    "history_text": "62945a4e52cd4a32abdb7b1a447196a25c47251745f1a6ce4834f6263815ea57",
    "texts_i": "e9370c2f6ccc8b44725af1722d5241c3861ab2660b47462f08ffe697cda2958b",
}


def _digest(obj):
    import hashlib

    return hashlib.sha256(repr(obj).encode("utf-8")).hexdigest()


def _split_episodes(problem, split):
    if split == "teach1":
        return tuple(next(iter(problem.teach_epochs(8000, 1))))
    if split == "future_d":
        return tuple(problem.construction_episodes(8000, "future_d"))
    return tuple(problem.episodes(8000, split))


def test_t5_digest_table_covers_all_eleven_problems():
    # the table itself is the census: 11 ids, 3 splits each, future_d for the two combo problems
    assert {pid for pid, _ in T5_DIGESTS} == set(tp.PROBLEMS) and len(tp.PROBLEMS) == 11
    assert len(T5_DIGESTS) == 3 * 11 + 2


@pytest.mark.parametrize("pid,split", sorted(T5_DIGESTS))
def test_t5_existing_problems_byte_identical(pid, split):
    assert _digest(_split_episodes(tp.PROBLEMS[pid], split)) == T5_DIGESTS[(pid, split)]


def test_t5_default_delay_callers_byte_identical():
    got = {
        "episode_i": _digest(tuple(dc.episode_i(it) for it in dc.ITEMS_I)),
        "history_text": _digest(tuple(dc.history_text(it) for it in dc.ITEMS_I)),
        "texts_i": _digest(tuple(dc.texts_i())),
    }
    assert got == T5_CALLER_DIGESTS


# D5-PRE commit 1 (A1.3 red (b)): delay_turns DRIVES the episode. An UNREGISTERED test-local
# fx.d2 gives cue, 2 x FILLER, probe with label = c; on the head where delay_turns is inert it
# gives 3 turns (red there).
def _assert_delay_episodes(episodes, problem, delay):
    for episode in episodes:
        assert len(episode) == delay + 2
        cue, *fillers, probe = episode
        assert cue.role == "context" and cue.label is None and cue.text in dc.CUE
        assert fillers == [tp.Turn(dc.FILLER, "context", None)] * delay
        assert probe.role == "probe" and probe.text in {dc.probe_text(it) for it in dc.ITEMS_I}
        if problem.kind == "i":
            c = dc.CUE.index(cue.text)
            assert probe.label == dc.LABELS[c]  # S1C0: the label is the cue


def test_fx_d2_emits_two_fillers_on_every_split():
    fx = tp.Problem("fx.d2", "i", cell="S1C0", delay_turns=2)
    assert "fx.d2" not in tp.PROBLEMS
    teach = next(iter(fx.teach_epochs(8000, 1)))
    assert len(teach) == 8
    _assert_delay_episodes(teach, fx, 2)
    for split in ("validation", "future"):
        eps = fx.episodes(8000, split)
        assert len(eps) == 32
        _assert_delay_episodes(eps, fx, 2)


def test_fx_d2_same_items_and_labels_as_registered_s1c0():
    # only the episode length changes: same order, cues, probes and labels as i.S1C0 (1.1)
    fx = tp.Problem("fx.d2", "i", cell="S1C0", delay_turns=2)
    reg = tp.PROBLEMS["i.S1C0"]
    for split in ("validation", "future"):
        a, b = fx.episodes(8000, split), reg.episodes(8000, split)
        assert [(e[0], e[-1]) for e in a] == [(e[0], e[-1]) for e in b]
        assert all(len(e) == 4 for e in a) and all(len(e) == 3 for e in b)


@pytest.mark.parametrize("kind", ["u", "us"])
def test_delay_turns_drives_u_and_us_episodes(kind):
    fx = tp.Problem(f"fx.{kind}.d3", kind, delay_turns=3)
    _assert_delay_episodes(next(iter(fx.teach_epochs(8000, 1))), fx, 3)
    _assert_delay_episodes(fx.episodes(8000, "validation"), fx, 3)


# D5-PRE commit 1 (T7 refusal half; enforcer #8754 'm'): the constructor refuses a non-int (a
# bool included), never coercing it, and a delay below 1 for the delay kinds "i" / "u" / "us"
@pytest.mark.parametrize("bad", [True, False, 1.5, 2.0, "2", None])
def test_constructor_refuses_non_int_delay_turns(bad):
    with pytest.raises(ValueError, match="delay_turns"):
        tp.Problem("fx.bad", "i", cell="S1C0", delay_turns=bad)
    with pytest.raises(ValueError, match="delay_turns"):
        tp.Problem("fx.bad", "combo", family="c1d", delay_turns=bad)


@pytest.mark.parametrize("kind", ["i", "u", "us"])
@pytest.mark.parametrize("bad", [0, -1])
def test_constructor_refuses_delay_turns_below_one_for_delay_kinds(kind, bad):
    with pytest.raises(ValueError, match="delay_turns"):
        tp.Problem("fx.bad", kind, cell="S1C0" if kind == "i" else None, delay_turns=bad)


def test_constructor_keeps_the_non_delay_kinds_default_zero():
    for pid in ("c1d", "ac1d", "ii.xor", "ii.twin", "aii"):
        assert tp.PROBLEMS[pid].delay_turns == 0
    assert tp.Problem("fx.ok", "i", cell="S1C0", delay_turns=1).delay_turns == 1


@pytest.mark.parametrize("pid,n", [("i.S0C1", 32), ("c1d", 32), ("ii.xor", 16), ("U", 32)])
def test_validation_presentation_counts(pid, n):
    assert len(tp.PROBLEMS[pid].episodes(8000, "validation")) == n


def test_combo_future_read_is_48_and_disjoint_from_validation():
    p = tp.PROBLEMS["c1d"]
    assert p.presentations(8000, "future") == 48
    val = {e[-1].text for e in p.episodes(8000, "validation")}
    fut = {e[-1].text for e in p.episodes(8000, "future")}
    taught = {e[-1].text for epoch in p.teach_epochs(8000, 1) for e in epoch}
    assert not (val & fut) and not (val & taught) and not (fut & taught)


def test_future_d_refused_to_learners_and_open_to_construction_checks():
    p = tp.PROBLEMS["c1d"]
    with pytest.raises(PermissionError):
        p.episodes(8000, "future_d")
    assert len(p.construction_episodes(8000, "future_d")) == 48
    with pytest.raises(ValueError):
        tp.PROBLEMS["i.S0C1"].construction_episodes(8000, "future_d")


def test_future_d_not_reachable_through_any_learner_path():
    # cp1 #11: neither the generic read helper nor items() grants future_d
    p = tp.PROBLEMS["c1d"]
    with pytest.raises(PermissionError):
        tp.read_split(p, 8000, "future_d", lambda turns: dc.GREET)
    with pytest.raises(PermissionError):
        p.items(8000, "future_d")
    with pytest.raises(TypeError):
        tp.read_split(p, 8000, "future_d", lambda turns: dc.GREET, construction_check=True)


def test_episode_shape_and_labels_on_probes_only():
    episode = tp.PROBLEMS["i.S1C0"].episodes(8000, "validation")[0]
    assert [t.role for t in episode] == ["context", "context", "probe"]
    assert episode[0].label is None and episode[1].label is None and episode[2].label in dc.LABELS


def test_orders_deterministic_and_split_streams_differ():
    p = tp.PROBLEMS["i.S0C1"]
    a = p.episodes(8000, "validation")
    assert a == p.episodes(8000, "validation")
    assert [e[-1].text for e in a] != [e[-1].text for e in p.episodes(8000, "future")]
    assert tp.teaching_sequence(p, 8000, 3) == tp.teaching_sequence(p, 8000, 3)
    assert len(tp.teaching_sequence(p, 8000, 3)) == 24


def test_teach_order_is_one_stream_like_ii_schedule():
    # (ii)'s wrapper teaches the same order as inseparable_mapping._schedule (one stream, P2)
    seq = [e[-1].text for epoch in tp.PROBLEMS["ii.xor"].teach_epochs(7100, 5) for e in epoch]
    ref = [im.TEXTS[uv] for order in im._schedule(7100, 5) for uv in order]
    assert seq == ref


@pytest.mark.parametrize("seed", DEV)
def test_u_never_solved_by_a_stateless_reader(seed):
    p = tp.PROBLEMS["U"]
    for answer in dc.LABELS:  # every constant reader and the probe-keyed reader below
        reads = tp.read_split(p, seed, "validation", lambda turns, a=answer: a)
        assert not tp.solved(p, seed, "validation", reads)
    unit = tp.canonical_incumbent(seed)
    reads = tp.read_split(p, seed, "validation", lambda turns: unit.route_text(turns[-1].text))
    assert not tp.solved(p, seed, "validation", reads)


@pytest.mark.parametrize("pid", ["U", "U_S", "i.S0C1", "c1d"])
def test_a_label_reading_reader_sees_no_labels(pid):
    # cp1 #4: route(turns) receives label-free turns, so reading the target cannot solve anything
    p = tp.PROBLEMS[pid]
    seen = []

    def cheat(turns):
        seen.extend(t.label for t in turns)
        return turns[-1].label

    reads = tp.read_split(p, 8000, "validation", cheat)
    assert set(seen) == {None} and not tp.solved(p, 8000, "validation", reads)


def test_us_reads_draw_fresh_labels():
    p = tp.PROBLEMS["U_S"]
    r0 = [e[-1].label for e in p.episodes(8000, "validation", read_index=0)]
    r1 = [e[-1].label for e in p.episodes(8000, "validation", read_index=1)]
    assert r0 != r1 and len(r0) == 32


def test_us_teaching_runs_on_its_own_stream():
    # cp1 #8: U_S had no teaching labels (labelling None); a full teaching attempt must run
    p = tp.PROBLEMS["U_S"]
    seq = tp.teaching_sequence(p, 8000, 3)
    assert len(seq) == 24 and set(lab for _, _, lab in seq) == set(dc.LABELS)
    assert seq == tp.teaching_sequence(p, 8000, 3)
    teach_labels = [lab for _, _, lab in seq[:8]]
    assert teach_labels != dc.us_labels(8000, "validation", 0, 8)  # its own stream, not a read's
    unit = tp.canonical_incumbent(8000)
    for epoch in p.teach_epochs(8000, 2):
        for episode in epoch:
            unit.learn_turn(episode[-1].text, None, feedback=episode[-1].label)


def test_solved_refuses_a_short_read():
    p = tp.PROBLEMS["i.S0C1"]
    with pytest.raises(ValueError):
        tp.solved(p, 8000, "validation", [(dc.GREET, dc.GREET)] * 31)


def test_stability_helpers():
    assert tp.solves_stably([False] + [True] * 10)
    assert not tp.solves_stably([True] * 9 + [False])
    assert tp.never_solves([False] * 5) and not tp.never_solves([False, True])


def test_b9_b11_b12():
    assert tp.check_b9()["ok"]
    result = tp.check_b11()
    assert result["ok"]
    assert result["floors"] == {
        "i.S0C0": 8,
        "i.S1C0": 8,
        "i.S0C1": 8,
        "i.S1C1": 8,
        "c1d": 32,
        "ac1d": 32,
        "ii.xor": 4,
        "ii.twin": 4,
        "aii": 4,
    }
    assert tp.check_b12(tp.canonical_incumbent(8000), tp.PROBLEMS["i.S1C1"], 8000)["ok"]


def test_open_budget_refuses_an_undersized_positive_baseline():
    # cp1 #12: the registered formula is kept; an opening below the teach-code floor is refused
    c1d = tp.PROBLEMS["c1d"]
    with pytest.raises(ValueError):
        tp.open_budget(c1d, [0, 0, 12], beta=2)  # 24 < 32
    assert tp.open_budget(c1d, [0, 0, 16], beta=2) == 32
    assert tp.open_budget(c1d, []) == 52


def test_budget_rule():
    p = tp.PROBLEMS["c1d"]
    assert tp.budget(p, []) == tp.FIRST_BUDGET == 52
    assert tp.budget(p, [0, 0]) == 52  # zero-spend solves never enter the baseline
    assert tp.budget(p, [10, 30, 20], beta=2) == 40
    with pytest.raises(ValueError):
        tp.budget(p, [10])  # BETA unset until the pre-data amendment


def test_canonical_incumbent_carries_the_brain_stack():
    unit = tp.canonical_incumbent(8000)
    assert (
        type(unit.stack).__name__ == "PlasticityRuleStack"
        and unit.n_in == 52
        and unit.t_post == 6.0
    )


def test_every_p2_red_fires():
    reds = tp.construction_reds(tp.canonical_incumbent)
    assert reds["all_fired"], reds["fired"]
    assert len(reds["fired"]) == 5
