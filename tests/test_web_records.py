"""Web records: what the brain looked up is stored apart from what it learns.

Signed text: specs/022-unified-brain-arc/evidence/web-lookup-ROW-1227.md (A and B, 2026-12-27), 3.1,
3.2 and section 4. Nothing calls the writer yet, so the lookup is off.
"""

import copy
import json
import os
import subprocess
import sys

import pytest

from snn_data_lake.sensorimotor import ingest_guard
from snn_data_lake.sensorimotor.web_records import (
    WebRecordRefused,
    make_web_record,
    read_web_records,
    save_web_record,
)
from snn_data_lake.substrate import home
from snn_data_lake.substrate.binlog import BinLog

HEIGHT, BORN = "higher than 4,000 m", "born before 1850"
WIKI, ID = "https://en.wikipedia.org/wiki/K2", "https://www.wikidata.org/wiki/Q43512"
ASTER = "https://api.opentopodata.org/v1/aster30m?locations=35.88,76.51"


def page(address, licence, n=1):
    return {
        "address": address,
        "fetched": "2026-12-27T08:19:00Z",
        "licence": licence,
        "sha256": f"{n:064x}",
    }


def wikipedia(says="yes", raw="8611 m"):
    return {
        "source": "en.wikipedia.org",
        "says": says,
        "raw": raw,
        "pages": [page(WIKI, "cc-by-sa-4.0")],
    }


def satellite(says="yes", raw="8337 m"):
    return {
        "source": "api.opentopodata.org",
        "says": says,
        "raw": raw,
        "pages": [page(ID, "cc0-1.0", 2), page(ASTER, "lpdaac-aster-gdem-v3", 3)],
    }


def library(says="yes", raw="b. 1809"):
    return {
        "source": "id.loc.gov",
        "says": says,
        "raw": raw,
        "pages": [page("https://id.loc.gov/authorities/names/n78095637", "public-domain", 4)],
    }


def german(says="yes", raw="1809"):
    pages = [page("https://d-nb.info/gnd/11X/about/marcxml", "cc0-1.0", 5)]
    return {"source": "d-nb.info", "says": says, "raw": raw, "pages": pages}


@pytest.fixture
def scratch(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))


def test_every_field_comes_back_as_stored(scratch):
    record = make_web_record("K2", HEIGHT, [wikipedia(), satellite()])
    assert record["answer"] == "yes" and record["trust"] == "untrusted-data"
    assert save_web_record(record) and not save_web_record(record)  # the same record once
    home._LOG_CACHE.clear()  # read from disk, not from this process
    assert read_web_records() == ([record], 0)


@pytest.mark.parametrize(
    "line, sources, answer",
    [
        (HEIGHT, [wikipedia(), satellite()], "yes"),
        (HEIGHT, [wikipedia("no"), satellite("no")], "no"),
        (HEIGHT, [wikipedia(), satellite("no")], "not settled"),
        (HEIGHT, [wikipedia(), satellite("can't tell")], "not settled"),
        (HEIGHT, [wikipedia("can't tell", ""), satellite("can't tell")], "not settled"),
        (HEIGHT, [wikipedia()], "not settled"),
        (BORN, [wikipedia(raw="1809"), library()], "yes"),
        ("higher than 5,000 m", [wikipedia()], "not settled"),
        # the US library was asked first and gave no sure answer: the German one decides
        (BORN, [wikipedia(), library("can't tell", "1809 | 1892"), german()], "yes"),
        (BORN, [wikipedia(), library("can't tell", ""), german("can't tell", "")], "not settled"),
        (BORN, [wikipedia(), german()], "yes"),
    ],
)
def test_only_two_agreeing_sources_settle(line, sources, answer):
    assert make_web_record("K2", line, sources)["answer"] == answer


def test_an_unsigned_line_or_a_source_of_another_line_is_refused():
    for line, second in (
        ("higher than 5,000 m", satellite()),
        (BORN, satellite()),
        (HEIGHT, library()),
    ):
        with pytest.raises(WebRecordRefused):
            make_web_record("K2", line, [wikipedia(), second])
    for sources in (
        [wikipedia(), german(), library()],  # not the signed order
        [wikipedia(), library(), german()],  # a sure answer ends the asking
        [wikipedia(), library("can't tell", "B.C."), german()],  # and so does a B.C. year
        [wikipedia(), library("can't tell", ""), library()],
    ):
        with pytest.raises(WebRecordRefused):
            make_web_record("Ada", BORN, sources)
    for sources in ([satellite()], [satellite(), wikipedia()], [wikipedia(), wikipedia()], []):
        with pytest.raises(WebRecordRefused):
            make_web_record("K2", HEIGHT, sources)


def _drop(*path):
    def change(r):
        *head, last = path
        for k in head:
            r = r[k]
        del r[last]

    return change


def _put(value, *path):
    def change(r):
        *head, last = path
        for k in head:
            r = r[k]
        r[last] = value

    return change


@pytest.mark.parametrize(
    "change",
    [_drop(k) for k in ("schema", "name", "line", "answer", "trust", "reader", "sources")]
    + [_drop("sources", 0, k) for k in ("source", "says", "raw", "pages")]
    + [_drop("sources", 1, "pages", 1, k) for k in ("address", "fetched", "licence", "sha256")]
    + [
        _put("trusted", "trust"),
        _put("no", "answer"),
        _put("yes", "extra"),
        _put(None, "reader"),
        _put("signed", "reader"),
        _put("", "name"),
        _put("maybe", "sources", 0, "says"),
        _put("", "sources", 0, "raw"),
        _put("x" * 301, "sources", 0, "raw"),
        _put([], "sources", 1, "pages"),
        _put([page(ID, "cc0-1.0")], "sources", 1, "pages"),
        _put("cc0-1.0", "sources", 0, "pages", 0, "licence"),
        _put("0" * 63, "sources", 0, "pages", 0, "sha256"),
        _put("yesterday", "sources", 0, "pages", 0, "fetched"),
        _put("2026-13-27T08:19:00Z", "sources", 0, "pages", 0, "fetched"),
        _put("http://en.wikipedia.org/wiki/K2", "sources", 0, "pages", 0, "address"),
        _put("https://en.wikipedia.org.evil.org/", "sources", 0, "pages", 0, "address"),
        _put("https://u@en.wikipedia.org/", "sources", 0, "pages", 0, "address"),
        _put("https://[bad", "sources", 0, "pages", 0, "address"),
        _put("ht\ntps://en.wiki\npedia.org/x", "sources", 0, "pages", 0, "address"),
        _put("https://en.wikipedia.org/wiki/K2\n", "sources", 0, "pages", 0, "address"),
        # the same site's other height maps and pages: only ASTER is signed
        _put(ASTER.replace("aster30m", "srtm30m"), "sources", 1, "pages", 1, "address"),
        _put("https://api.opentopodata.org/health", "sources", 1, "pages", 1, "address"),
        _put(["en.wikipedia.org"], "sources", 0, "source"),
        _put({"a": 1}, "sources", 1, "source"),
        # the lake never gives this tag's room back
        _put("K" * 256, "name"),
        _put("K2|Everest", "name"),
        _put("K2\n", "name"),
        _put("x" * 256, "line"),
        _put(WIKI + "x" * 8000, "sources", 0, "pages", 0, "address"),
        _put(
            [page(ID, "cc0-1.0")] * 3 + [page(ASTER, "lpdaac-aster-gdem-v3")], "sources", 1, "pages"
        ),
        _put(" ", "sources", 0, "raw"),
    ],
)
def test_a_missing_or_wrong_field_is_never_stored_and_never_read(change, scratch):
    record = make_web_record("K2", HEIGHT, [wikipedia(), satellite()])
    bad = copy.deepcopy(record)
    change(bad)
    with pytest.raises(WebRecordRefused):
        save_web_record(bad)
    home._log().append(home._T_WEB + json.dumps(bad).encode())
    assert save_web_record(record)
    assert read_web_records() == ([record], 1)  # the bad row is counted and hides no other


def test_the_guard_says_where_a_looked_up_fact_goes():
    said = " ".join(ingest_guard.__doc__.split())
    assert (
        "Fetched text is never stored as a fact. A looked-up fact is stored as a web record, which "
        "nothing promotes and nothing learns from." in said
    )


#: One brain: eight nights, a close, a restart, some more ticks, then the chat's start. Prints every
#: record of the lake but the web ones as a digest, the facts, and what the chat knows.
LIFE = r"""
import hashlib, json, sys
from snn_data_lake.engine.brain import make_brain
from snn_data_lake.sensorimotor.web_records import read_web_records, save_web_record
from snn_data_lake.substrate import home
from snn_data_lake.substrate.binlog import BinLog
from snn_data_lake.reasoning.spike_chat_lake import LakeChat, boot

arm, record = sys.argv[1], json.loads(sys.argv[2])
facts = [("rex", "isa", "dog"), ("fido", "isa", "dog"), ("tom", "isa", "cat"),
         ("kit", "isa", "cat"), ("dog", "isa", "mammal"), ("cat", "isa", "mammal"),
         ("mammal", "isa", "animal")]
if arm == "fact":  # what the old enricher did with a page's sentence
    facts.append(("k2", "isa", "dog"))
for h, r, t in facts:
    home.KnowledgeLog().append(
        {"cue": [h, r], "answer": f"{h} {r} {t}.", "triple": [h, r, t], "src": "taught"})
if arm == "web":
    assert save_web_record(record)
b = make_brain(seed=0, persist=True)
while b._nights < 8:
    b.tick()
assert not any(b._sleep_faults.values()), b._sleep_faults
b.close()
b = make_brain(seed=0, persist=True)
for _ in range(20):
    b.tick()
b.close()
chat = LakeChat(seed=0, persist=True)
boot(chat, wordnet=False)
said = [chat.converse(q)["reply"] for q in ("what is k2?", "is k2 a mammal?", "is rex a mammal?")]
print("RESULT" + json.dumps({
    "rest": [hashlib.sha256(p).hexdigest() for p in BinLog(home.knowledge_path()).replay()
             if p[:1] != home._T_WEB],
    "facts": [[r.get("src"), r["answer"]] for r in home.KnowledgeLog().replay()],
    "known": chat.n_known, "said": said, "web": read_web_records()[0]}))
"""


def own_texts(tmp_path):
    """Settings for brains that run side by side: the nights practise on the texts the repo carries,
    not on the ones all brains of a machine download into one shared folder. On a fresh machine two
    brains can get different ones there (the network, not the brain: seen twice on 2026-12-28)."""
    (tmp_path / "texts").mkdir()
    urls = ("NORD_CORPUS_URL", "NORD_CMUDICT_URL", "NORD_FB_TRAIN", "NORD_FB_TEST")
    return dict.fromkeys(urls, "http://127.0.0.1/") | {"TMPDIR": str(tmp_path / "texts")}


def test_eight_nights_and_a_restart_learn_nothing_from_a_web_record(tmp_path):
    record = make_web_record("K2", HEIGHT, [wikipedia(raw="K2 isa dog."), satellite()])
    runs, nights = {}, own_texts(tmp_path)
    for arm in ("none", "web", "fact"):
        (tmp_path / arm).mkdir()
        env = dict(os.environ, NORD_HOME=str(tmp_path / arm), PYTHONUTF8="1", **nights)
        runs[arm] = subprocess.Popen(
            [sys.executable, "-c", LIFE, arm, json.dumps(record)],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
    got = {}
    for arm, run in runs.items():
        out, err = run.communicate(timeout=600)
        assert run.returncode == 0, err[-2000:]
        got[arm] = json.loads(out.rsplit("RESULT", 1)[1])
    none, web, fact = got["none"], got["web"], got["fact"]
    assert web.pop("web") == [record]  # kept whole through the eighth night's rewrite of the lake
    assert none.pop("web") == []
    assert web == none  # facts, chat, and every other record (weights, states, episodes, goals)
    # The test can see a change: the same sentence stored as a FACT gives the brain a new belief.
    assert ["schema", "k2's isa is mammal."] in fact["facts"]
    assert fact["known"] > none["known"] and fact["rest"] != none["rest"]


def test_the_old_readers_skip_a_web_record(scratch):
    save_web_record(make_web_record("K2", HEIGHT, [wikipedia(), satellite()]))
    assert home.KnowledgeLog().count() == 0 and list(home.KnowledgeLog().replay()) == []
    assert home.load_episodes(all_kinds=True) == []
    assert len(list(BinLog(home.knowledge_path()).replay())) == 1
