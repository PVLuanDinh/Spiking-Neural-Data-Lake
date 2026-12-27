"""web_fetch -- the separate process that answers the brain's web questions. The only part of the lookup
that opens a connection.

It reads <home>/web/outbox, fetches the pages the signed table names, lets `web_lookup` read them, and
leaves one file for each question in <home>/web/inbox. It never writes to the lake: `web_inbox` checks
the file and does that. The tick, the arm and the brainstem never import it and never wait for it.

What holds it back:
  * It asks nothing unless <home>/web/ON is there, and it looks before every page.
  * It asks only the five sites of the signed table, and a redirect can't lead anywhere else.
  * What goes out is a listed article title, and the library number or the place Wikidata gives for it.
  * At most PER_HOUR pages an hour, counted from the log, so a restart doesn't start the count again. At
    most ten a minute to the Library of Congress, and to Wikipedia and Wikidata together: that is what
    they allow somebody who doesn't say who they are.
  * When a site says wait, it waits. When it gives no answer or no whole page, or the PC is offline, the
    questions stay where they are and it tries again later, each time after a longer pause. A question
    that has waited for a day is closed without an answer.
  * A page of more than MAX_BYTES is dropped while it loads.
  * Every page is a line in <home>/web/log.txt before it is asked for.

Signed text: specs/022-unified-brain-arc/evidence/web-lookup-ROW-1227.md, section 3.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.sensorimotor.web_fetch              # self-check, no network
  ... web_fetch --titles enwiki-latest-all-titles-in-ns0.gz   # once: the list of article titles
  ... web_fetch --run                                         # answer questions until it is stopped

NOT WIRED: nothing starts it. Creating the ON file in the living brain's home is the owner's own yes
after the row's test.
"""

import argparse
import gzip
import json
import os
import random
import re
import time
import urllib.error
from datetime import UTC, datetime
from urllib.parse import unquote_plus, urlsplit

from snn_data_lake.sensorimotor.web_inbox import folder, in_titles, is_on, note, put, question
from snn_data_lake.sensorimotor.web_ingest import TooLong, fetch_bytes
from snn_data_lake.sensorimotor.web_lookup import look_up
from snn_data_lake.sensorimotor.web_records import ASTER_MAP, LINES, SITES
from snn_data_lake.substrate import home as _home
from snn_data_lake.substrate.binlog import lock_one

USER_AGENT = "generic-research-client/1.0"  # neither the project's name nor a browser's
MAX_BYTES = 8_000_000  # Wikidata's page for ten names has about 2,000,000
BATCH = 10  # names to a request
PER_HOUR = 120
#: Seconds between two pages of one site. https://www.mediawiki.org/wiki/Wikimedia_APIs/Rate_limits, read
#: 2026-12-27: ten a minute for a client without contact data.
GAP = {"id.loc.gov": 6.5, "www.wikidata.org": 6.5}
SAME = {"en.wikipedia.org": "www.wikidata.org"}  # one owner, one limit, one waiting time
OTHER_GAP = 1.0
TRIES = 4
LONGEST_WAIT = 300  # seconds inside one lookup; a site that wants more is asked in a later round
PAUSE, LONGEST_PAUSE = 600, 7200  # seconds between two rounds after one that had to stop
LIBRARIES = ("id.loc.gov", "d-nb.info")
GIVE_UP = 86_400  # seconds a question waits at most


class Stopped(Exception):
    """This round is over: switched off, the hour's pages are used up, or a site doesn't answer. The
    questions stay where they are."""


def listed(address):
    """Refuse any address that isn't on one of the signed table's sites. Also run on every redirect."""
    url = urlsplit(address)
    ok = url.scheme == "https" and url.netloc in SITES
    if not ok or (url.netloc in ASTER_MAP and not address.startswith(ASTER_MAP)):
        raise ValueError(f"not a listed site: {address[:200]!r}")


def download(address):
    return fetch_bytes(
        address, max_bytes=MAX_BYTES, extra_check=listed, chunk=1 << 16, user_agent=USER_AGENT
    )


def pages_this_hour(now):
    """How many pages the log says were asked for in the last hour."""
    log = folder() / "log.txt"
    if not log.exists():
        return 0
    with open(log, "rb") as file:
        file.seek(max(0, log.stat().st_size - 1_000_000))  # far more than an hour can fill
        lines = file.read().decode("utf-8", "replace").splitlines()
    since = datetime.fromtimestamp(now - 3600, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    return sum(line[20:27] == " asked " and line[:20] > since for line in lines)


def _no_page(site, text):
    """What is wrong with a page that came as "200 OK", or None. It may have been cut short, and a site
    or a hotel's network may say "not now" that way."""
    if site in LIBRARIES:
        return None if re.search(r"</(\w+:)?record>\s*$", text) else "not a whole record"
    try:
        page = json.loads(text)
    except ValueError:
        return "not a whole page"
    if not isinstance(page, dict) or "error" in page:
        return f"it says {text[:200]}"
    return None


class Getter:
    """get(address) -> (text, time fetched), with every limit in it."""

    def __init__(self, download=download, clock=time.time, sleep=time.sleep):
        self.download, self.clock, self.sleep = download, clock, sleep
        self.free = {}  # when each site's owner may be asked again

    def _ask(self, address, site):
        owner = SAME.get(site, site)
        wait = self.free.get(owner, 0) - self.clock()
        if wait > LONGEST_WAIT:
            raise Stopped(f"{site} wants us to wait {wait:.0f} s")
        self.sleep(max(0, wait))
        if not is_on():
            raise Stopped("switched off")
        if pages_this_hour(self.clock()) >= PER_HOUR:
            raise Stopped(f"{PER_HOUR} pages this hour")
        note(f"asked {site}: {unquote_plus(address.split(site, 1)[1])[:200]}")
        self.free[owner] = self.clock() + GAP.get(owner, OTHER_GAP)
        return self.download(address)

    def _page(self, address):
        listed(address)
        site = urlsplit(address).netloc
        for tried in range(1, TRIES + 1):
            wait = 20 * tried
            try:
                text = self._ask(address, site).decode("utf-8", "replace")
                why = _no_page(site, text)
                if why is None:
                    return text
            except (Stopped, TooLong):
                raise
            except urllib.error.HTTPError as exc:
                if exc.code in (404, 410):  # the site has no such page: it says nothing
                    return ""
                if exc.code in (400, 414):  # it is this page's fault, not the site's
                    raise ValueError(f"{site} refused this page: {exc}") from exc
                asked = exc.headers.get("Retry-After") or ""
                wait = max(wait, int(asked) + 1 if asked.isdecimal() else 0)
                why = f"{exc}"
            except Exception as exc:  # no answer, a broken line, a login page, or the PC is offline
                why = f"{type(exc).__name__}: {exc}"
            self.free[SAME.get(site, site)] = self.clock() + wait
            note(f"{site} did not answer, {why}. Waiting {wait} s")
        raise Stopped(f"{site} did not answer {TRIES} times")

    def __call__(self, address):
        text = self._page(address)
        now = datetime.fromtimestamp(self.clock(), UTC)
        return text, now.strftime("%Y-%m-%dT%H:%M:%SZ")


def _answers(line, names, get):
    """{name: record or None}. A page that can't be read spoils only its own name's answer."""
    try:
        return look_up(line, names, get)
    except Stopped:
        raise
    except Exception as exc:  # whatever a page made of other people's text can cause
        if len(names) > 1:
            return {name: _answers(line, [name], get)[name] for name in names}
        note(f"no answer for {names[0]}: {type(exc).__name__}: {str(exc)[:200]}")
        return {names[0]: None}


def fetch_once(get, batch=BATCH):
    """One round: every question that waits in the outbox, `batch` names at a time. False when it had to
    stop. The order is random, so that a page that never loads can't keep the same questions waiting."""
    if not is_on():
        return True
    waiting = {}
    paths = [p for p in folder("outbox").glob("*.json") if not (folder("inbox") / p.name).exists()]
    random.shuffle(paths)
    for path in paths:
        asked = question(path)
        if asked is None:  # the brain has just taken it back, or it was broken
            continue
        name, line = asked
        if get.clock() - path.stat().st_mtime > GIVE_UP:
            note(f"no answer for {name}: it has waited for a day")
            put("inbox", name, line, None)
        elif line in LINES and in_titles(name):  # looked at again here, where it would leave the PC
            waiting.setdefault(line, []).append(name)
        else:
            note(f"not asked, no such article or line: {name}, {line}")
            put("inbox", name, line, None)
    try:
        for line, names in waiting.items():
            for i in range(0, len(names), batch):
                for name, record in _answers(line, names[i : i + batch], get).items():
                    put("inbox", name, line, record)
                    note(f"{name}, {line}: {record['answer'] if record else 'no answer'}")
    except Stopped as exc:
        note(f"stopped: {exc}")
        return False
    return True


def install_titles(source):
    """Keep the list of article titles from Wikipedia's own file (gzip, sorted, one title a line)."""
    draft, last, count = folder() / "titles.tmp", b"", 0
    with gzip.open(source, "rb") as titles, open(draft, "wb") as out:
        for title in titles:
            if title == b"page_title\n":
                continue
            if title <= last or not title.endswith(b"\n"):
                raise ValueError(f"the list isn't sorted at {title[:80]!r}")
            out.write(title)
            last, count = title, count + 1
    os.replace(draft, folder() / "titles.txt")
    return count


def run():
    lock = lock_one(folder() / "web_fetch.lock")
    if lock is None:
        raise SystemExit("another web_fetch is running for this home")
    get, pause = Getter(), 0
    print(f"web_fetch: {'on' if is_on() else 'off, waiting for the ON file'} in {folder()}")
    while (
        True
    ):  # after a round that had to stop, one name at a time: a few answers, then the next pause
        done = fetch_once(get, 1 if pause else BATCH)
        pause = 0 if done else min(max(PAUSE, 2 * pause), LONGEST_PAUSE)
        time.sleep(pause or 2)


def self_check():
    """The whole way on made-up pages: question, fetch, answer, record. No request leaves this process."""
    from snn_data_lake.sensorimotor.web_inbox import ask, take_inbox

    line, asked = "born before 1850", []
    item = {
        "sitelinks": {"enwiki": {"title": "Ada Example"}},
        "claims": {"P244": [{"rank": "normal", "mainsnak": {"datavalue": {"value": "n1"}}}]},
    }
    article = {"title": "Ada Example", "extract": "Ada (born 3 May 1839) wrote."}
    pages = {
        "www.wikidata.org": json.dumps({"entities": {"Q1": item}}),
        "en.wikipedia.org": json.dumps({"query": {"pages": [article]}}),
        "id.loc.gov": '<record><datafield tag="670"><subfield code="b">b. 1839</subfield></datafield>'
        "</record>",
    }

    def made_up(address):
        asked.append(address)
        return pages[urlsplit(address).netloc].encode()

    get = Getter(made_up, sleep=lambda seconds: None)
    with _home.throwaway_home():
        put("outbox", "Ada Example", line, {"name": "Ada Example", "line": line})
        fetch_once(get)
        assert not asked, "off is the default: a waiting question must not leave"
        (folder() / "ON").touch()
        (folder() / "titles.txt").write_bytes(b"Ada_Example\n")
        assert ask("Ada Example", line, "don't know")
        fetch_once(get)
        [(name, _, record)] = take_inbox()
        assert name == "Ada Example" and record["answer"] == "yes" and len(asked) == 3
    for wrong in (
        "https://example.org/",
        "http://id.loc.gov/",
        "https://api.opentopodata.org/v1/x?",
    ):
        try:
            get(wrong)
            raise AssertionError(f"{wrong} is not on the list")
        except ValueError:
            pass
    print(
        "self-check OK: off by default, one question went out as three pages of listed sites and came"
    )
    print(
        "back as a settled record. No connection was opened, and nothing starts this process yet."
    )


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="web_fetch", description="Answer the brain's web questions."
    )
    parser.add_argument(
        "--titles", metavar="FILE.gz", help="keep Wikipedia's list of article titles"
    )
    parser.add_argument("--run", action="store_true", help="answer questions until stopped")
    given = parser.parse_args(argv)
    if given.titles:
        print(f"{install_titles(given.titles)} titles kept in {folder()}")
    elif given.run:
        run()
    else:
        self_check()


if __name__ == "__main__":
    main()
