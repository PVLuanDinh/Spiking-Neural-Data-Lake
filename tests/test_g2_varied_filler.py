"""G2 2.21 r1 (2026-12-15): varied-filler delayed cue `i.S1C{0,1}.f{F}` and the
C1-d lead-in `c1d.lead`.

Byte pins (2.21.8 item 6): every id registered before 2.21 is byte-identical (teaching
sequence, episodes of all splits, stimulus texts, history text), digests taken on the
base tree ba975c28a before the build.
"""

import hashlib
import json
import random

import pytest

from snn_data_lake.instruments import delayed_cue as dc
from snn_data_lake.instruments import taught_campaign as tc
from snn_data_lake.instruments import taught_problems as tp

NEW = tuple(f"i.{c}.f{f}" for c in ("S1C0", "S1C1") for f in dc.DELAYS)
PINS = {
    "U": "041048ab547d0c5e48688bac73cc8a455d8420232e62dc0eb55c8fc4e2eff5d3",
    "U_S": "cbc98e1377cc62a433daa4bbb77ca39b4df0a57f03430708b9a013a1d85e1d52",
    "ac1d": "44407f203b3b36737b6e86b494cd91645d0d2bffb46e667e11167d60c8773497",
    "aii": "bf6910e9e1ba25faf737ca8614f081ce32ec6271ffbd8d553d431c25dcdd5f25",
    "c1d": "63fa92df1cb4af41972768f9bddfb3f8aa77a25729345eb6b2ccef0cd73670cf",
    "history_text": "2d8ae31c9cc7ad156c26f63266948c2e7d486ceab11b0eb68830bd5390cec078",
    "i.S0C0": "150e9ae9f044fe742bfc880e91d37fed4faf37ddda836e35060e5ca898dcfbc6",
    "i.S0C1": "d8963a625c1d6bf94d039803447bc9ea35c634a92c29b7b739cf9c562381b78f",
    "i.S1C0": "caa82adf8694b620f69d339345e0ca97ed74e5f7d531f8fd132223bec3d3b125",
    "i.S1C1": "73aa63d6e52f26a08d69cbab8e4ed5fe37bf3e4afdea0eaa145a280e078b77cc",
    "ii.twin": "1df845ce2e01ef2840fcfe10e784bf819b60d7a1f260f17cb385e5a3e66acbbd",
    "ii.xor": "c87765883e033828f3e0c22f938c062b5cdd473691637e3a86efd8c956cfb81f",
}

# teach epochs with context turns, and the history reader's and constant-cue red's text on
# every validation prefix, for the eleven existing ids (lens B fold 3), taken on ba975c28a
PINS_READERS = {
    "U": "1c47a04103a043c3fa5ba34a07df0cd51654bc9143a21257b056407d216670bd",
    "U_S": "1f17373bf7c300f1120fef8822bc838ec62bfc523757dee599653dbd76157503",
    "ac1d": "72ad78da68fd965faeb5e2b71217bb8dfe3ea4e25ce72e2d72c9b340847860c6",
    "aii": "97046fe9a9b5f93203b70b69dcf58b1c9d2f5d44902e495968cd261b935803ff",
    "c1d": "f53ee1d17bd55ae7eb1dfc97fb673cb41a444051f4671480dbe3b76db8603e8a",
    "i.S0C0": "1220778f446facc5e142e415adc2d60f0503a7a022f3f36068f84d0c535aba9a",
    "i.S0C1": "d60796f7edaa058be2ea62f6d24ede4d838c0c1ff3bc204d188bd970f9db20d6",
    "i.S1C0": "3584e3180e21665732f3b862aa065a4406c6c83680d1a4eb479d676892a80255",
    "i.S1C1": "efd1fb824054f495de73f490d7e7913470a46a76596db30d3d9cb85001974208",
    "ii.twin": "6f3113227be510a7b01c2a2a1da5939e755a633a76ac44a1786e94c3baec01a0",
    "ii.xor": "b8beb247dbd45014d60c7b13e42fe6b78eabe7847e5da1281f2a99c60246caac",
}
# the seven new ids' own content (lens A fold 1): 2 teach epochs, validation and future at seed 8000
GOLDEN_NEW = {
    "c1d.lead": "e4616bcc7b572c417158bc01b03bfca851c4bb3f6dcaf5c257ccd53869591913",
    "i.S1C0.f16": "b77ee6bd93fe6ebe1679854393e3c35ef3ce6a07426827540b3f8fd90dfadda5",
    "i.S1C0.f4": "177baa768763059cb9845523904dc879367f7651408f02d79a152be34217f054",
    "i.S1C0.f64": "f258f63756d909a0ebc2e26efcf246d3b691a683fa7019c258cccf3f4ed20fef",
    "i.S1C1.f16": "09291dac0a808f5a05f96abc7852c9bbac18ae085ccda396b51385a7414be1b9",
    "i.S1C1.f4": "4e1c400f703191978871bdbfb033262106a429a872a0a36a11800ff5759ad851",
    "i.S1C1.f64": "d245f45dc2f8cb9496051851e830faddd8b05e22e92668dd09457fd89c9cec40",
}


def _digest(pid):
    p = tp.PROBLEMS[pid]
    rec = {"teach": tp.teaching_sequence(p, 8000, 3)}
    for split in tp.SPLIT_OFFSETS:
        try:
            rec[split] = [list(map(list, e)) for e in p.construction_episodes(8000, split)]
        except ValueError:
            pass
    rec["stim"] = tc.stimulus_texts(p, 8000)
    rec["stim_h"] = tc.stimulus_texts(p, 8000, history=True)
    return hashlib.sha256(json.dumps(rec, sort_keys=True).encode()).hexdigest()


@pytest.mark.parametrize("pid", sorted(k for k in PINS if k != "history_text"))
def test_existing_ids_are_byte_identical(pid):
    assert _digest(pid) == PINS[pid]


def test_history_text_is_byte_identical():
    got = json.dumps([dc.history_text(it) for it in dc.ITEMS_I]).encode()
    assert hashlib.sha256(got).hexdigest() == PINS["history_text"]


def test_registry_and_fields():
    assert set(tp.PROBLEMS) == set(PINS) - {"history_text"} | set(NEW) | {"c1d.lead"}
    for pid in NEW:
        p = tp.PROBLEMS[pid]
        assert p.kind == "if" and p.delay_turns == int(pid.rsplit(".f", 1)[1])
    lead = tp.PROBLEMS["c1d.lead"]
    assert (lead.kind, lead.family, lead.lead_in, lead.delay_turns) == ("combo", "c1d", "egg", 0)


def test_b1_vocabulary_and_families():
    r = dc.check_b1_if()
    assert r["ok"], r
    assert r["families"]["if"]["buckets"] == {**dc.BUCKETS_I, **dc.BUCKETS_V}
    assert dc.BUCKETS_V == {"ash": 10, "axe": 12, "fun": 36} and dc.BUCKETS_LEAD == {"egg": 46}
    # the new buckets join (i)'s and c1d's sets, so every other family's forbidden set holds them
    for fam in ("ii", "aii", "ac1d"):
        assert {10, 12, 36, 46} <= dc._others(fam)
    assert dc.check_b1_all()["ok"]


def test_b2_on_the_cue_plus_probe_history():
    r = dc.check_b2(history=dc.history_if)
    assert r["ok"], r
    assert r["witness_reads"]["S1C0_history"] == 8 and r["witness_reads"]["S1C1"] <= 6


@pytest.mark.parametrize("pid", NEW)
@pytest.mark.parametrize("seed", (8000, 8001))
def test_b3_cue_balanced_clean_and_length(pid, seed):
    r = tp.check_b3_if(tp.PROBLEMS[pid], seed)
    assert r["ok"], r


def test_fillers_vary_across_epochs_and_seeds():
    p = tp.PROBLEMS["i.S1C0.f16"]
    e0, e1 = list(p.teach_epochs(8000, 2))
    first = {tuple(t.text for t in ep[1:-1]) for ep in e0}
    assert len(first) == 4  # j = 0: one sequence per (p, q), shared by both cues (2.21.8 item 2)
    assert first != {tuple(t.text for t in ep[1:-1]) for ep in e1}
    assert first != {tuple(t.text for t in ep[1:-1]) for ep in next(p.teach_epochs(8001, 1))}


def test_labels_ride_on_the_probe_only():
    for pid in NEW:
        p = tp.PROBLEMS[pid]
        for ep in p.episodes(8000, "validation"):
            assert all(t.label is None for t in ep[:-1]) and ep[-1].role == "probe"
            c, pq = dc.CUE.index(ep[0].text), ep[-1].text.split()
            item = (c, dc.P_WORDS.index(pq[0]), dc.Q_WORDS.index(pq[1]))
            assert ep[-1].label == dc.label_i(p.cell, item)


def test_history_selector_and_b6_red():
    p = tp.PROBLEMS["i.S1C1.f4"]
    ep = p.episodes(8000, "validation")[0]
    reader = tc.make_reader("history", p, 8000)
    assert reader.text(ep[:1]) == ep[0].text
    assert reader.text(ep) == f"{ep[0].text} {ep[-1].text}"
    red = tc.constant_cue_reader(p, 8000)
    assert red.text(ep) == f"{dc.CUE[0]} {ep[-1].text}"
    want = sorted(dc.history_if(it) for it in dc.ITEMS_I)
    assert tc.stimulus_texts(p, 8000, history=True) == want


def test_c1d_lead_equals_c1d():
    for seed in (8000, 8001):
        assert tp.check_lead(seed)["ok"]


# ---- reds: each check fires on its constructed fault ----------------------------------
def test_red_a_cue_keyed_filler_breaks_balance(monkeypatch):
    def keyed_on_cue(delay, seed, stream, item, j):
        rng = random.Random(f"red:{delay}:{seed}:{stream}:{item}:{j}")
        return tuple(rng.choice(dc.FILLERS_V) for _ in range(delay))

    monkeypatch.setattr(dc, "filler_draw", keyed_on_cue)
    r = tp.check_b3_if(tp.PROBLEMS["i.S1C0.f4"], 8000)
    assert not r["ok"] and not r["conditions"]["cue_balanced"]


def test_red_a_cue_word_filler_is_caught(monkeypatch):
    monkeypatch.setattr(dc, "filler_draw", lambda delay, *a: (dc.CUE[1],) * delay)
    r = tp.check_b3_if(tp.PROBLEMS["i.S1C0.f4"], 8000)
    assert not r["ok"] and not r["conditions"]["fillers_clean"]


def test_red_a_window_slice_history_breaks_the_horizon():
    p = tp.PROBLEMS["i.S1C0.f4"]
    sliced = [" ".join(t.text for t in ep) for ep in p.episodes(8000, "validation")]
    words = (*dc.CUE, *dc.FILLERS_V, *dc.P_WORDS, *dc.Q_WORDS)
    r = dc.check_b1(words, sliced, dc._others("i"))
    assert not r["ok"] and not r["conditions"]["texts_within_horizon"]


def test_red_a_shifted_lead_is_caught(monkeypatch):
    monkeypatch.setattr(tp.PROBLEMS["c1d.lead"], "lead_in", dc.FILLER)
    assert not tp.check_lead(8000)["ok"]


@pytest.mark.parametrize("pid", sorted(PINS_READERS))
def test_existing_ids_teach_context_and_reader_texts_are_byte_identical(pid):
    p = tp.PROBLEMS[pid]
    teach = [[list(map(list, e)) for e in ep] for ep in p.teach_epochs(8000, 3)]
    hist, red = tc.make_reader("history", p, 8000), tc.constant_cue_reader(p, 8000)
    texts = [
        [hist.text(ep[: i + 1]), red.text(ep[: i + 1])]
        for ep in p.episodes(8000, "validation")
        for i in range(len(ep))
    ]
    assert hashlib.sha256(json.dumps([teach, texts]).encode()).hexdigest() == PINS_READERS[pid]


@pytest.mark.parametrize("pid", sorted(GOLDEN_NEW))
def test_new_ids_content_is_pinned(pid):
    p = tp.PROBLEMS[pid]
    body = [[list(map(list, e)) for e in ep] for ep in p.teach_epochs(8000, 2)]
    body += [[list(map(list, e)) for e in p.episodes(8000, s)] for s in ("validation", "future")]
    assert hashlib.sha256(json.dumps(body).encode()).hexdigest() == GOLDEN_NEW[pid]


def test_the_filler_key_string_is_the_registered_one():
    # 2.21.3's key written out: p, q are item indices; j counts the item's earlier episodes
    rng = random.Random("g2.if:4:8000:teach:0:01:0")
    want = tuple(rng.choice(dc.FILLERS_V) for _ in range(4))
    assert dc.filler_draw(4, 8000, "teach:0", (0, 0, 1), 0) == want
    assert dc.filler_draw(4, 8000, "teach:0", (1, 0, 1), 0) == want


def test_the_presized_history_arm_uses_the_selector():
    p = tp.PROBLEMS["i.S1C0.f16"]
    ep = p.episodes(8000, "validation")[0]
    reader = tc.make_reader("presized_history", p, 8000)
    assert reader.text(ep) == f"{ep[0].text} {ep[-1].text}" and reader.text(ep[:1]) == ep[0].text
