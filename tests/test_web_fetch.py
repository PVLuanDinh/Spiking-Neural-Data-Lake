"""The web lookup's two sides: the brain asks and takes answers in, a separate process fetches.

Signed text: specs/022-unified-brain-arc/evidence/web-lookup-ROW-1227.md, section 3. No test opens a
connection: every page is made up here.
"""

import gzip
import http.client
import io
import json
import os
import re
import subprocess
import sys
import urllib.error
from pathlib import Path
from urllib.parse import unquote_plus, urlsplit

import pytest

from snn_data_lake.sensorimotor import web_fetch, web_inbox, web_ingest
from snn_data_lake.sensorimotor.web_fetch import Getter, Stopped, fetch_once, install_titles
from snn_data_lake.sensorimotor.web_inbox import ask, folder, in_titles, note, put, take_inbox
from snn_data_lake.sensorimotor.web_records import read_guesses, read_web_records
from snn_data_lake.substrate import home

BORN, HEIGHT = "born before 1850", "higher than 4,000 m"
NOW = 1_798_000_000.0
SRC = Path(web_fetch.__file__).parents[2]


@pytest.fixture
def web():
    """A scratch home with the lookup switched on and a short list of titles."""
    with home.throwaway_home():
        (folder() / "ON").touch()
        (folder() / "titles.txt").write_bytes(b"Ada_Example\nBo_Example\nK2\nZo\xc3\xab\n")
        yield folder()


class Site:
    """Made-up pages, a clock that moves only when somebody sleeps, and every request made."""

    def __init__(self, year="1839", trouble=()):
        self.year, self.trouble, self.now = year, list(trouble), NOW
        self.asked, self.slept = [], []

    def download(self, address):
        self.asked.append((address, self.now))
        trouble = self.trouble.pop(0) if self.trouble else None
        if isinstance(trouble, Exception):
            raise trouble
        if trouble is not None:
            return trouble.encode()
        url = urlsplit(address)
        if url.netloc == "id.loc.gov":
            quoted = f'<subfield code="b">b. {self.year}</subfield>'
            return f'<record><datafield tag="670">{quoted}</datafield></record>\n'.encode()
        names = [n for n in ("Ada Example", "Bo Example") if n in unquote_plus(url.query)]
        if url.netloc == "www.wikidata.org":
            number = {"rank": "normal", "mainsnak": {"datavalue": {"value": "n1"}}}
            items = {
                n: {"sitelinks": {"enwiki": {"title": n}}, "claims": {"P244": [number]}}
                for n in names
            }
            return json.dumps({"entities": items}).encode()
        pages = [{"title": n, "extract": f"{n} (born 3 May 1839) wrote."} for n in names]
        return json.dumps({"query": {"pages": pages}}).encode()

    def sleep(self, seconds):
        self.slept.append(seconds)
        self.now += seconds

    def getter(self):
        return Getter(self.download, clock=lambda: self.now, sleep=self.sleep)


def refusal(code, wait=None):
    headers = {} if wait is None else {"Retry-After": wait}
    return urllib.error.HTTPError("https://id.loc.gov/", code, "no", headers, io.BytesIO())


def time_of(seconds):
    return web_fetch.datetime.fromtimestamp(seconds, web_fetch.UTC).timetuple()


def boxes():
    return [len(list(folder(box).iterdir())) for box in ("outbox", "inbox")]


# ---- off, and what may go out ----------------------------------------------------------------


def test_off_by_default_nothing_is_asked_written_or_fetched():
    site = Site()
    with home.throwaway_home():
        (folder() / "titles.txt").write_bytes(b"Ada_Example\n")
        assert not ask("Ada Example", BORN, "yes")
        put("outbox", "Ada Example", BORN, {"name": "Ada Example", "line": BORN})
        fetch_once(site.getter())
        with pytest.raises(Stopped):
            site.getter()("https://id.loc.gov/x")
        assert not site.asked and read_guesses() == [] and boxes() == [1, 0]
        assert not (folder() / "log.txt").exists()


def test_switched_off_between_two_pages_the_next_one_is_not_asked(web):
    site = Site()
    ask("Ada Example", BORN, "yes")

    def download(address):
        (web / "ON").unlink()
        return site.download(address)

    assert not fetch_once(Getter(download, clock=lambda: site.now, sleep=site.sleep))
    assert len(site.asked) == 1 and boxes() == [1, 0]
    (web / "ON").touch()
    fetch_once(site.getter())
    assert take_inbox()[0][2]["answer"] == "yes"


@pytest.mark.parametrize(
    "name",
    [
        "Cy Example",
        "ada example",
        "Ada_Example",
        "Ada Example ",
        "K2\nK3",
        "K",
        "K2|K2",
        "",
    ],
)
def test_a_name_that_is_no_exact_title_never_goes_out(web, name):
    site = Site()
    assert not in_titles(name) and not ask(name, BORN, "yes")
    put("outbox", name, BORN, {"name": name, "line": BORN})  # even if it got into the outbox
    fetch_once(site.getter())
    assert not site.asked and take_inbox() == [(name, BORN, None)]


def test_every_listed_title_is_found_and_without_a_list_nothing_goes_out(web):
    assert all(in_titles(name) for name in ("Ada Example", "Bo Example", "K2", "Zo\u00eb"))
    assert not ask("K2", "born before 1900", "yes"), "the table has no such line"
    assert not ask("\ud800", BORN, "yes"), "no text that could stand in the list"
    (web / "titles.txt").write_bytes(b"A\nK2")  # no last line end: found, and the search ends
    assert in_titles("K2") and not in_titles("K3") and not in_titles("K")
    (web / "titles.txt").unlink()
    assert not ask("K2", HEIGHT, "yes")


def test_the_search_finds_exactly_the_titles_of_a_longer_list(web):
    titles = sorted(
        {f"{i * 7919 % 1000:x}" for i in range(300)} | {"\u00e9", "\u6771"}, key=str.encode
    )
    (web / "titles.txt").write_text("".join(f"{t}\n" for t in titles), encoding="utf-8", newline="")
    assert [t for t in titles if not in_titles(t)] == []
    assert not any(in_titles(f"{i:x}") for i in range(1200) if f"{i:x}" not in titles)


def test_only_the_name_and_the_property_go_out(web):
    site = Site()
    ask("Ada Example", BORN, "don't know")
    fetch_once(site.getter())
    sent = [unquote_plus(address) for address, _ in site.asked]
    assert [urlsplit(address).netloc for address in sent] == [
        "www.wikidata.org",
        "en.wikipedia.org",
        "id.loc.gov",
    ]
    assert not any(word in " ".join(sent) for word in ("1850", "before", "guess", "don't"))


def test_the_guess_is_in_the_lake_before_the_question_is_in_the_outbox(web, monkeypatch):
    seen = []
    monkeypatch.setattr(
        web_inbox, "put", lambda *a: seen.append([g["guess"] for g in read_guesses()])
    )
    assert ask("K2", HEIGHT, "no") and seen == [["no"]]
    [guess] = read_guesses()
    assert (guess["name"], guess["line"]) == ("K2", HEIGHT) and guess["asked"].startswith("20")
    assert read_web_records() == ([], 0), "a guess is no answer, and no damaged record either"
    with pytest.raises(ValueError):
        ask("K2", HEIGHT, "8611 m")


# ---- what the fetching process may do ----------------------------------------------------------


@pytest.mark.parametrize(
    "address",
    [
        "https://example.org/",
        "http://en.wikipedia.org/",
        "https://en.wikipedia.org.example.org/",
        "https://en.wikipedia.org@example.org/",
        "https://en.wikipedia.org:8443/",
        "https://api.opentopodata.org/v1/srtm30m?locations=1,1",
        "file:///etc/passwd",
    ],
)
def test_no_other_address_is_asked(web, address):
    site = Site()
    with pytest.raises(ValueError):
        site.getter()(address)
    assert not site.asked


def test_a_redirect_is_checked_too_and_the_plain_name_and_size_limit_go_along(monkeypatch):
    seen = {}
    monkeypatch.setattr(web_fetch, "fetch_bytes", lambda address, **how: seen.update(how) or b"")
    web_fetch.download("https://id.loc.gov/x")
    assert seen["extra_check"] is web_fetch.listed and seen["max_bytes"] == web_fetch.MAX_BYTES
    assert not re.search("snn|lake|spik|sndl|nord|mozilla", seen["user_agent"].lower())


def test_the_download_sends_that_name_and_stops_at_the_limit(monkeypatch):
    class Page(io.BytesIO):
        def geturl(self):
            return "https://id.loc.gov/x"

    page, sent = Page(b"x" * 1000), []

    class Opener:
        def open(self, request, timeout):
            sent.append(request.get_header("User-agent"))
            return page

    monkeypatch.setattr(web_ingest, "validate_url", lambda url: None)
    monkeypatch.setattr(web_ingest.urllib.request, "build_opener", lambda *handlers: Opener())
    how = {"max_bytes": 100, "chunk": 10, "extra_check": web_fetch.listed}
    with pytest.raises(ValueError, match="100-byte cap"):
        web_ingest.fetch_bytes("https://id.loc.gov/x", user_agent="plain/1", **how)
    assert sent == ["plain/1"]


@pytest.mark.parametrize(
    ("head", "body", "whole"),
    [
        (b"Content-Length: 5000", b"x" * 5000, True),
        (b"Content-Length: 5000", b"x" * 500, False),
        (b"Transfer-Encoding: chunked", b"3\r\nxxx\r\n0\r\n\r\n", True),
        (b"Transfer-Encoding: chunked", b"3\r\nxxx\r\n", False),
    ],
)
def test_a_download_that_breaks_off_is_no_page(monkeypatch, head, body, whole):
    class Line:
        def makefile(self, *how):
            return io.BytesIO(b"HTTP/1.1 200 OK\r\n" + head + b"\r\n\r\n" + body)

    page = http.client.HTTPResponse(Line())
    page.begin()
    page.url = "https://id.loc.gov/x"
    opener = type("Opener", (), {"open": lambda self, request, timeout: page})
    monkeypatch.setattr(web_ingest, "validate_url", lambda url: None)
    monkeypatch.setattr(web_ingest.urllib.request, "build_opener", lambda *handlers: opener())
    if whole:
        assert set(web_fetch.download(page.url)) == {ord("x")}
    else:
        with pytest.raises((OSError, http.client.IncompleteRead)):
            web_fetch.download(page.url)


@pytest.mark.parametrize(
    "addresses",
    [["https://id.loc.gov/x"], ["https://www.wikidata.org/w", "https://en.wikipedia.org/w"]],
)
def test_the_library_and_wikipedia_are_asked_at_most_ten_times_a_minute(web, addresses):
    site = Site()
    get = site.getter()
    for address in addresses * 25:
        get(address)
    times = [when for _, when in site.asked]
    assert all(sum(t <= u < t + 60 for u in times) <= 10 for t in times)


def test_the_hourly_limit_holds_across_a_restart_and_the_question_waits(web, monkeypatch):
    site = Site()
    monkeypatch.setattr(web_fetch, "PER_HOUR", 5)
    monkeypatch.setattr(web_inbox.time, "gmtime", lambda: time_of(site.now))
    ask("Ada Example", BORN, "yes")
    assert fetch_once(site.getter()) and len(site.asked) == 3
    ask("Bo Example", BORN, "yes")
    assert not fetch_once(site.getter()) and len(site.asked) == 5
    assert not fetch_once(site.getter()) and len(site.asked) == 5
    assert [name for name, _, _ in take_inbox()] == ["Ada Example"] and boxes() == [1, 0]
    site.now += 3601
    assert fetch_once(site.getter()) and len(site.asked) == 8
    assert [name for name, _, _ in take_inbox()] == ["Bo Example"]


@pytest.mark.parametrize(
    ("trouble", "slept"),
    [
        ([refusal(429)], [20]),
        ([refusal(429, "90")], [91]),
        ([refusal(503, "Wed, 21 Oct 2026 07:28:00 GMT")], [20]),
        ([TimeoutError(), refusal(429), urllib.error.URLError("reset")], [20, 40, 60]),
    ],
)
def test_it_waits_longer_each_time_and_as_long_as_the_site_says(web, trouble, slept):
    site = Site(trouble=trouble)
    text, when = site.getter()("https://id.loc.gov/x")
    assert "1839" in text and re.fullmatch(r"20\d\d-\d\d-\d\dT\d\d:\d\d:\d\dZ", when)
    assert [s for s in site.slept if s >= 10] == slept


def test_what_wikipedia_asks_for_holds_for_wikidata_too(web):
    site = Site(trouble=[refusal(429, "3000")])
    get = site.getter()
    for address in ("https://en.wikipedia.org/w", "https://www.wikidata.org/w"):
        with pytest.raises(Stopped, match="wants us to wait"):
            get(address)
    assert len(site.asked) == 1 and get("https://id.loc.gov/x")


@pytest.mark.parametrize(("code", "text"), [(404, ""), (410, ""), (400, None), (414, None)])
def test_a_missing_page_says_nothing_and_a_refusal_is_not_asked_again(web, code, text):
    site = Site(trouble=[refusal(code)])
    if text is None:
        with pytest.raises(ValueError, match="refused this page"):
            site.getter()("https://id.loc.gov/x")
    else:
        assert site.getter()("https://id.loc.gov/x")[0] == text
    assert len(site.asked) == 1


@pytest.mark.parametrize(
    ("trouble", "asked"),
    [
        ([refusal(429) for _ in range(9)], 4),
        ([refusal(429, "86000")] * 2, 1),
        ([OSError()] * 9, 4),
        ([ValueError("cannot resolve host")] * 9, 4),
        ([ValueError("blocked host -> non-public IP")] * 9, 4),
        ([refusal(403) for _ in range(9)], 4),
        ([refusal(500) for _ in range(9)], 4),
        ([refusal(302) for _ in range(9)], 4),
        ([http.client.IncompleteRead(b"{")] * 9, 4),
        ([http.client.BadStatusLine("")] * 9, 4),
        (['{"error": {"code": "ratelimited"}}'] * 9, 4),
        (['{"error": {"code": "maxlag"}, "entities": {}}'] * 9, 4),
        (["<html>Please log in</html>"] * 9, 4),
        (['{"entities": {"Q1": '] * 9, 4),
        ([""] * 9, 4),
        ([None, None] + ["<html>We are busy</html>"] * 9, 6),
        ([None, None] + ["<record><datafield"] * 9, 6),
    ],
)
def test_when_a_site_does_not_answer_the_questions_wait_for_a_later_round(web, trouble, asked):
    site = Site(trouble=trouble)
    ask("Ada Example", BORN, "yes")
    ask("Bo Example", BORN, "yes")
    get = site.getter()
    assert not fetch_once(get) and len(site.asked) == asked and boxes() == [2, 0]
    site.trouble = []
    site.now += 600
    assert fetch_once(get) == (asked > 1), "a site that wants a day gets its day"
    site.now += 85_600
    assert fetch_once(get) and [r["answer"] for _, _, r in take_inbox()] == ["yes", "yes"]


def test_a_page_that_never_loads_does_not_keep_another_name_waiting(web):
    site = Site()

    def download(address):
        if "Ada" in address:
            raise OSError
        return site.download(address)

    ask("Ada Example", BORN, "yes")
    ask("Bo Example", BORN, "yes")
    get = Getter(download, clock=lambda: site.now, sleep=site.sleep)
    for _ in range(50):  # by chance alone it fails once in 10 ** 15
        site.now += web_fetch.PAUSE
        fetch_once(get, 1)
    assert [name for name, _, _ in take_inbox()] == ["Bo Example"] and boxes() == [1, 0]


def test_a_question_that_waited_for_a_day_is_closed(web):
    site = Site(trouble=[OSError()] * 9)
    ask("Ada Example", BORN, "yes")
    [question] = folder("outbox").iterdir()
    os.utime(question, (site.now, site.now))
    assert not fetch_once(site.getter()) and boxes() == [1, 0]
    site.now += web_fetch.GIVE_UP + 1
    assert fetch_once(site.getter()) and take_inbox() == [("Ada Example", BORN, None)]


def test_after_a_stopped_round_it_pauses_longer_each_time_and_asks_one_name_at_a_time(monkeypatch):
    rounds, slept = [False] * 6 + [True, True, False, None], []
    sizes = []

    def once(get, batch):
        sizes.append(batch)
        done = rounds.pop(0)
        if done is None:
            raise KeyboardInterrupt
        return done

    monkeypatch.setattr(web_fetch, "fetch_once", once)
    monkeypatch.setattr(web_fetch.time, "sleep", slept.append)
    with home.throwaway_home(), pytest.raises(KeyboardInterrupt):
        web_fetch.run()
    assert slept == [600, 1200, 2400, 4800, 7200, 7200, 2, 2, 600]
    assert sizes == [10, 1, 1, 1, 1, 1, 1, 10, 10, 1]


def test_a_page_too_long_refused_or_broken_spoils_only_its_own_name(web):
    for trouble in (web_ingest.TooLong("over the cap"), refusal(400), "{}"):
        first = [trouble] if trouble == "{}" else [None, None, trouble]
        site = Site(trouble=[*first, None, None, None, *first])
        ask("Ada Example", BORN, "yes")
        ask("Bo Example", BORN, "yes")
        assert fetch_once(site.getter())
        answers = [(record or {}).get("answer", "none") for _, _, record in take_inbox()]
        assert sorted(answers) == ["none", "yes"]


def test_a_broken_or_vanished_question_stops_neither_side(web, monkeypatch):
    path, record = fetched("Ada Example")
    [waiting] = folder("outbox").iterdir()
    waiting.write_bytes(bytes(60))  # what a power cut can leave
    assert take_inbox() == [] and boxes() == [0, 0]
    for content in (b"", bytes(60), b"[]", b"{}", b"7"):
        waiting.write_bytes(content)
        assert fetch_once(Site().getter()) and boxes() == [0, 0]
    gone = folder("outbox") / "gone.json"
    monkeypatch.setattr(Path, "glob", lambda *a: [gone])
    assert fetch_once(Site().getter())


def test_while_the_lake_takes_no_writes_nothing_goes_out_and_no_answer_is_lost(web):
    path, record = fetched("Ada Example")
    with home.writes_off():
        assert not ask("Bo Example", BORN, "yes") and take_inbox() == []
    assert boxes() == [1, 1] and take_inbox() == [("Ada Example", BORN, record)]
    assert read_web_records() == ([record], 0)


def test_asking_again_while_a_question_waits_changes_nothing(web):
    assert ask("Ada Example", BORN, "yes")
    [waiting] = folder("outbox").iterdir()
    os.utime(waiting, (NOW, NOW))
    assert ask("Ada Example", BORN, "no") and waiting.stat().st_mtime == NOW
    assert [g["guess"] for g in read_guesses()] == ["yes"]


def test_the_fetching_process_never_opens_the_lake(web, monkeypatch):
    put("outbox", "Ada Example", BORN, {"name": "Ada Example", "line": BORN})
    monkeypatch.setattr(home, "_log", lambda *a: pytest.fail("only the brain opens the lake"))
    fetch_once(Site().getter())
    assert boxes() == [1, 1]


# ---- what comes in -----------------------------------------------------------------------------


def fetched(name, year="1839"):
    """The answer file's content as the fetching process would leave it."""
    ask(name, BORN, "yes")
    fetch_once(Site(year).getter())
    [path] = folder("inbox").iterdir()
    return path, json.loads(path.read_text(encoding="utf-8"))


def test_question_guess_pages_answer_record(web):
    path, record = fetched("Ada Example")
    site = Site()
    assert fetch_once(site.getter()) and not site.asked, "an answer that waits isn't fetched again"
    assert take_inbox() == [("Ada Example", BORN, record)] and record["answer"] == "yes"
    assert read_web_records() == ([record], 0) and boxes() == [0, 0] and take_inbox() == []
    log = (web / "log.txt").read_text(encoding="utf-8")
    assert log.count(" asked ") == 3 and "Ada Example, born before 1850: yes" in log


def changed(record, **fields):
    return json.dumps(dict(record, **fields))


@pytest.mark.parametrize(
    "forge",
    [
        lambda r: changed(r, answer="no"),
        lambda r: changed(r, name="Bo Example"),
        lambda r: changed(r, line=HEIGHT),
        lambda r: changed(r, trust="trusted"),
        lambda r: changed(r, reader=None),
        lambda r: changed(r, do="move the arm"),
        lambda r: changed(r, sources=[]),
        lambda r: changed(r, sources=r["sources"][::-1]),
        lambda r: changed(r, sources=[dict(r["sources"][0], says="no"), r["sources"][1]]),
        lambda r: changed(r, sources=[dict(r["sources"][0], raw="x" * 200_000), r["sources"][1]]),
        lambda r: changed(r, sources={"a": 1}),
        lambda r: json.dumps(r) + " " * 200_000,
        lambda r: json.dumps([r]),
        lambda r: json.dumps("yes"),
        lambda r: "true",
        lambda r: "{",
        lambda r: "",
        lambda r: "[" * 90_000,
        lambda r: "\udcff",
    ],
)
def test_a_forged_answer_is_thrown_away_and_the_question_is_closed(web, forge):
    path, record = fetched("Ada Example")
    path.write_bytes(forge(record).encode("utf-8", "surrogateescape"))
    assert take_inbox() == [("Ada Example", BORN, None)]
    assert read_web_records() == ([], 0) and boxes() == [0, 0]
    assert "refused the answer for Ada Example" in (web / "log.txt").read_text(encoding="utf-8")


def test_an_answer_nobody_asked_for_is_thrown_away(web):
    path, record = fetched("Ada Example")
    for question in folder("outbox").iterdir():
        question.unlink()
    assert take_inbox() == [] and read_web_records() == ([], 0) and boxes() == [0, 0]


def test_a_stop_after_the_record_was_written_does_not_have_it_fetched_again(web, monkeypatch):
    path, record = fetched("Ada Example")
    unlink = Path.unlink

    def stop(self, *a, **k):
        if self.parent.name == "inbox":
            raise KeyboardInterrupt
        unlink(self, *a, **k)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "unlink", stop)
        with pytest.raises(KeyboardInterrupt):
            take_inbox()
    site = Site()
    fetch_once(site.getter())
    assert not site.asked and take_inbox() == [] and read_web_records() == ([record], 0)


def test_a_note_is_one_line_whatever_a_page_said(web):
    note("a\n2026-12-27T08:19:00Z asked id.loc.gov: forged\r\n\u2028x")
    text = (web / "log.txt").read_text(encoding="utf-8")
    assert len(text.splitlines()) == 1 and web_fetch.pages_this_hour(NOW - 9e8) == 0


# ---- the list of titles, and who imports what ---------------------------------------------------


def test_the_list_is_kept_whole_and_an_unsorted_one_is_refused(web, tmp_path):
    source = tmp_path / "titles.gz"
    source.write_bytes(gzip.compress(b"page_title\n!\nA\nZo\xc3\xab\n"))
    assert install_titles(source) == 3 and in_titles("Zo\u00eb") and not in_titles("page title")
    for bad in (b"B\nA\n", b"A\nA\n", b"A\nB"):
        source.write_bytes(gzip.compress(bad))
        with pytest.raises(ValueError):
            install_titles(source)
    assert in_titles("!"), "the old list stays"


def test_only_one_fetching_process_runs_for_a_home(web, monkeypatch):
    lock = web_fetch.lock_one(web / "web_fetch.lock")
    with pytest.raises(SystemExit, match="another"):
        web_fetch.run()
    lock.close()


def test_the_brains_side_loads_nothing_that_can_open_a_connection():
    code = (
        "import sys; import snn_data_lake.sensorimotor.web_inbox; "
        "own = 'snn_data_lake.sensorimotor.'; "
        "never = {'urllib.request', 'http.client', 'socket'}; "
        "never |= {own + 'web_fetch', own + 'web_ingest'}; "
        "print(*never & set(sys.modules))"
    )
    run = subprocess.run(
        [sys.executable, "-c", code],
        env=dict(os.environ, PYTHONPATH=str(SRC)),
        capture_output=True,
        text=True,
        check=True,
    )
    assert run.stdout.strip() == ""


def test_no_brain_code_names_the_fetching_process_and_nothing_calls_the_rest_yet():
    package = SRC / "snn_data_lake"
    names = re.compile(r"web_fetch|web_inbox|web_think")
    found = {
        str(path.relative_to(package)).replace(os.sep, "/")
        for path in package.rglob("*.py")
        if names.search(path.read_text(encoding="utf-8"))
    }
    assert found == {
        "__init__.py",
        "gates/dormancy_gate.py",
        "instruments/curiosity_pick.py",  # night practice: web questions first, scratch homes only
        "sensorimotor/web_fetch.py",
        "sensorimotor/web_inbox.py",
        "sensorimotor/web_records.py",  # the owner's correction looks a name up in the title list
        "sensorimotor/web_think.py",
    }
