"""A night never writes over a learned skill it can't read back, and NORD_WEB=0 keeps it offline."""

import random
import socket
import tempfile

import numpy as np
import pytest

from snn_data_lake.sensorimotor import web_ingest
from snn_data_lake.sleep import nightly_skills as ns
from snn_data_lake.substrate import home as h
from tests.test_nightly_skills_savez import _SMALL


def _facts(n_ent, n):
    r = random.Random(n_ent)
    return [
        (f"e{r.randrange(n_ent)}", f"r{r.randrange(9)}", f"e{r.randrange(n_ent)}") for _ in range(n)
    ]


WORDS = {"cat": ["K", "AE", "T"], "dog": ["D", "AO", "G"], "sun": ["S", "AH", "N"]}
MORE = {**WORDS, "bird": ["B", "ER", "D"], "fish": ["F", "IH", "SH"], "tree": ["T", "R", "IY"]}
#: What a night reads: the downloaded files, or the small built-in sample when they are missing.
FILES = (MORE, random.Random(1).choices(sorted(MORE), k=2000), _facts(300, 1500), _facts(300, 200))
SMALL = (WORDS, random.Random(2).choices(sorted(WORDS), k=400), _facts(40, 200), _facts(40, 80))


def _start(monkeypatch, data, nights=0):
    """A restart of the process, with `data` to read, and `nights` nights."""
    words, text, train, test = data
    small = data is SMALL
    monkeypatch.setattr(ns, "load_cmudict", lambda: (words, small))
    monkeypatch.setattr(ns, "load_text", lambda: (text, small))
    monkeypatch.setattr(ns, "load_dataset", lambda: (list(train), list(test), small))
    h._LOG_CACHE.clear()
    n = ns.NightlySkills(seed=0)
    n._ensure_domains()
    for _ in range(nights):
        assert "errors" not in n.night()
    n.save()
    n.close()
    return n


@pytest.fixture(autouse=True)
def _home(monkeypatch, tmp_path):
    for k, v in {**_SMALL, "NORD_NIGHT_GOALS": "0", "NORD_NIGHT_OW": "0"}.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setenv("NORD_HOME", str(tmp_path / "home"))


def _record(name):
    return h.load_named_state(ns._skill_state(name))


@pytest.mark.parametrize("name", ["language", "world-kb"])
def test_a_night_on_the_built_in_sample_leaves_a_learned_skill_alone(monkeypatch, name):
    a = _start(monkeypatch, FILES, nights=4)
    learned, said = _record(name), a.state()["domains"][name]
    assert said["visits"] == 1

    b = _start(monkeypatch, SMALL, nights=5)
    assert name not in b._domains and set(b._domains) >= {"math", "physics"}
    assert _record(name) == learned
    assert b._summary["domains"][name] == said and name in b._router_order

    c = _start(monkeypatch, FILES)
    assert c._domains[name].visits == 1 and c.state()["domains"][name] == said
    assert c._exemplars[name] == a._exemplars[name]


def test_the_downloaded_facts_are_learned_beside_the_built_in_ones(monkeypatch):
    _start(monkeypatch, SMALL, nights=4)
    small = _record("world-kb")
    b = _start(monkeypatch, FILES, nights=5)
    (name,) = [n for n in b._domains if n.startswith("world-kb")]
    assert name == f"world-kb-{b._domains[name].n_ent}" and b._domains[name].visits >= 1
    assert _record("world-kb") == small
    assert "language" in b._domains  # the sample's words are learned on, not thrown away

    assert _start(monkeypatch, SMALL)._domains["world-kb"].visits == 1
    assert _start(monkeypatch, FILES)._domains[name].visits == b._domains[name].visits


def test_the_sample_is_learned_on_while_nothing_else_was_learned(monkeypatch):
    _start(monkeypatch, SMALL, nights=4)
    b = _start(monkeypatch, SMALL)
    assert {n: d.visits for n, d in b._domains.items()} == {
        "language": 1,
        "math": 1,
        "physics": 1,
        "world-kb": 1,
    }


def test_words_learned_from_the_files_after_the_sample_are_not_the_sample_s(monkeypatch):
    _start(monkeypatch, SMALL, nights=4)
    _start(monkeypatch, FILES, nights=6)
    learned = _record("language")
    assert "language" not in _start(monkeypatch, SMALL, nights=3)._domains
    assert _record("language") == learned


@pytest.mark.parametrize("name", ["math", "discovered-0", "open_world"])
def test_a_record_that_cannot_be_read_is_kept_and_spares_the_others(monkeypatch, name):
    monkeypatch.setenv("NORD_NIGHT_OW", "120" if name in ("discovered-0", "open_world") else "0")
    a = _start(monkeypatch, FILES, nights=7)
    assert _record(name) is not None
    h.save_named_state(ns._skill_state(name), b"not an npz")
    b = _start(monkeypatch, FILES, nights=3)
    assert _record(name) == b"not an npz"
    assert name not in b._domains
    assert b.night()["left_out"] == [name]
    assert b._domains["physics"].visits >= a._domains["physics"].visits >= 1


@pytest.mark.parametrize("fault", ["dids", "cents", "counts", "pos", "short"])
def test_a_half_readable_open_world_record_is_kept(monkeypatch, fault):
    monkeypatch.setenv("NORD_NIGHT_OW", "120")
    _start(monkeypatch, FILES, nights=5)
    z = ns._load_arrays(ns._skill_state("open_world"))
    assert len(z["dids"]) > 1
    if fault == "short":
        z["counts"] = z["counts"][:-1]
    else:
        del z[fault]
    ns._save_arrays(ns._skill_state("open_world"), **z)
    kept = _record("open_world")
    b = _start(monkeypatch, FILES, nights=3)
    assert _record("open_world") == kept and b._domains["physics"].visits >= 1
    assert b.night()["left_out"] == ["open_world"]


def test_a_left_out_skill_is_named_each_night_and_routed_again_after_a_repair(monkeypatch):
    a = _start(monkeypatch, FILES, nights=4)
    assert "left_out" not in a.night()
    good = _record("math")
    h.save_named_state(ns._skill_state("math"), b"not an npz")
    b = _start(monkeypatch, FILES, nights=2)
    assert b.night()["left_out"] == ["math"] and "math" not in b._router_order
    h.save_named_state(ns._skill_state("math"), good)
    c = _start(monkeypatch, FILES)
    assert "math" in c._router_order and "left_out" not in c.night()


def test_another_table_size_keeps_the_learned_one(monkeypatch):
    _start(monkeypatch, FILES, nights=4)
    learned = _record("physics")
    monkeypatch.setenv("NORD_NIGHT_RFF", "200")
    assert "physics" not in _start(monkeypatch, FILES, nights=2)._domains
    assert _record("physics") == learned
    monkeypatch.setenv("NORD_NIGHT_RFF", _SMALL["NORD_NIGHT_RFF"])
    assert _start(monkeypatch, FILES)._domains["physics"].visits == 1


def test_a_spawned_skill_that_does_not_fit_is_left_out(monkeypatch):
    n = _start(monkeypatch, FILES)
    items = [([str(i % 5)], str(i % 3), "x") for i in range(60)]
    dom = n._spawn_from_cluster(7, items)
    ns._save_arrays(ns._skill_state("discovered-7"), W=np.zeros((2, 2)), ZZt=np.zeros((1, 1)), V=2)
    assert dom.name == "discovered-7"
    assert n._spawn_from_cluster(7, items) is None


@pytest.mark.parametrize("switch, asked", [("0", False), (None, True), ("1", True)])
def test_the_web_switch_covers_every_download_of_a_night(monkeypatch, tmp_path, switch, asked):
    looked_up = []

    def no_answer(host, *a, **k):
        looked_up.append(host)
        raise OSError("offline")

    monkeypatch.setattr(socket, "getaddrinfo", no_answer)
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    from snn_data_lake.sensorimotor import corpus_stream

    monkeypatch.setattr(corpus_stream, "_CACHE_DIR", str(tmp_path))
    monkeypatch.delenv("NORD_WEB", raising=False)
    if switch is not None:
        monkeypatch.setenv("NORD_WEB", switch)
    ns.NightlySkills(seed=0)._ensure_domains()
    assert bool(looked_up) is asked, looked_up


def test_the_web_switch_refuses_before_a_name_is_looked_up(monkeypatch):
    monkeypatch.setenv("NORD_WEB", "0")
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: pytest.fail("looked a name up"))
    for ask in (web_ingest.validate_url, web_ingest.fetch_bytes):
        with pytest.raises(ValueError, match="NORD_WEB=0"):
            ask("https://example.org/a")


@pytest.mark.parametrize("summary", [b"{broken", b'{"last": {"math": "x"}}'])
def test_the_open_world_record_outlives_a_damaged_summary(monkeypatch, summary):
    """Reviewer C: it was read after the summary, so a new empty one was saved over it."""
    monkeypatch.setenv("NORD_NIGHT_OW", "120")
    _start(monkeypatch, FILES, nights=5)
    seen = int(ns._load_arrays(ns._skill_state("open_world"))["pos"])
    h.save_named_state(ns._STATE_JSON, summary)
    _start(monkeypatch, FILES, nights=2)
    assert int(ns._load_arrays(ns._skill_state("open_world"))["pos"]) == seen + 240
