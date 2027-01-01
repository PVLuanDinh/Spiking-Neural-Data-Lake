"""A downloaded text takes its place whole or not at all (sensorimotor/web_ingest.fetch_corpus).

The brain's nights learn from texts that every brain on the machine shares in one temporary folder.
Two brains that start together on a fresh machine both download them; until 2026-12-28 the second
emptied the file while the first was reading it, and the two learned from different texts."""

import os

import pytest

from snn_data_lake.sensorimotor import web_ingest
from snn_data_lake.sensorimotor.corpus_stream import load_text

WORDS = "one two three four five " * 40


@pytest.fixture
def fetch(tmp_path, monkeypatch):
    """Stand in for the download only; the write is the real one."""
    out = tmp_path / "texts" / "corpus.txt"
    out.parent.mkdir()

    def fetch(text):
        monkeypatch.setattr(web_ingest, "fetch_text", lambda *a, **k: text)
        web_ingest.fetch_corpus("https://example.org/", str(out), license_id="public-domain")

    fetch.out = out
    return fetch


def test_a_write_that_breaks_off_leaves_the_old_text_whole(fetch):
    fetch(WORDS)
    with pytest.raises(UnicodeEncodeError):
        fetch("new words " * 40 + "\ud800")  # no UTF-8 for this one: the write itself fails
    assert load_text(path=str(fetch.out)) == (WORDS.split(), False)
    assert os.listdir(fetch.out.parent) == ["corpus.txt"]


def test_a_reader_that_holds_the_file_for_a_moment_does_not_stop_the_download(fetch, monkeypatch):
    """What Windows does while another brain has the file open."""
    fetch(WORDS)
    real, held = os.replace, [1, 1]

    def replace(src, dst):
        if held:
            held.pop()
            raise PermissionError(13, "in use")
        real(src, dst)

    monkeypatch.setattr(os, "replace", replace)
    fetch("new words " * 40)
    assert not held and fetch.out.read_text(encoding="utf-8") == "new words " * 40
