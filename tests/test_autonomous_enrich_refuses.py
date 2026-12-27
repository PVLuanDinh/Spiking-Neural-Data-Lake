"""The enricher's live path writes nothing until web records exist (reviewers A and B, 2026-12-27).

It stored fetched Wikipedia text as an ordinary lake fact. The fact format keeps no trust, licence,
date or address, every fourth night the brain derives new facts from all triples, and the chat is
taught every stored fact at its start -- so web text could become the brain's own knowledge
(ingest_guard.py: fetched text is "never a fact written into the durable knowledge lake").
Red counted before the change: 4 of 4.
"""

import pytest

from snn_data_lake.reasoning import autonomous_enrich
from snn_data_lake.reasoning.web_ingest_gate import WebAccessGate
from snn_data_lake.substrate.home import KnowledgeLog


@pytest.fixture
def fetched(tmp_path, monkeypatch):
    """A throwaway home, and the real gate with only its network call replaced."""
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    calls = []

    def fetch(self, topic, simple=False):
        calls.append(topic)
        return topic, f"{topic} is a test. More text."

    monkeypatch.setattr(WebAccessGate, "fetch_wikipedia", fetch)
    monkeypatch.setattr("time.sleep", _stop)
    return calls


def _stop(_seconds):
    raise KeyboardInterrupt  # ends --forever on a tree that still loops


@pytest.mark.parametrize("argv", [["--once"], ["--rounds", "2"], ["--forever"]])
def test_live_modes_refuse_without_fetching_or_writing(argv, fetched, capsys):
    assert autonomous_enrich.main(argv) == 2
    assert "REFUSED" in capsys.readouterr().out
    assert fetched == []
    assert KnowledgeLog().count() == 0


def test_the_real_gate_is_refused_at_the_write(fetched):
    enricher = autonomous_enrich.AutonomousEnricher()
    with pytest.raises(RuntimeError, match="web record"):
        enricher.learn_topic("Calculus")
    assert fetched == []
    assert KnowledgeLog().count() == 0
