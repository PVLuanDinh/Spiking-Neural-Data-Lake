"""web_records -- what the brain looked up on the internet, kept apart from what it learns.

A looked-up fact is one WEB RECORD in the one lake, under a tag of its own (home._T_WEB). It is never
a lake fact: the fact format drops trust, licence, date and address, every fourth night the brain
derives new facts from all fact triples, and the chat is taught every fact at its start. No other
reader knows the tag, so nothing learns from a web record and nothing promotes one; a reader has to
ask for it here, by name. Signed text: specs/022-unified-brain-arc/evidence/web-lookup-ROW-1227.md.

The question is `name` plus `line` ("K2", "higher than 4,000 m"). `answer` is worked out here from
what the two sources say, never taken from the caller. A record with one source, or whose sources
disagree or can't tell, is "not settled": the chat may say it, no problem may take it.

NOT WIRED: nothing calls the writer. The fetcher, the inbox and the port into a problem come later,
and turning the lookup on is the owner's own yes after its test.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.sensorimotor.web_records
"""

import json
import re
from datetime import UTC, datetime
from urllib.parse import urlsplit

from snn_data_lake.sensorimotor.ingest_guard import LicenseRefused, guard
from snn_data_lake.substrate import home as _home

#: web.v1's tables below never change: a stored record is checked against them again when it is read, so
#: a changed licence or line would hide it. A change is a new schema with tables of its own.
SCHEMA = "web.v1"
#: The only sites a page may come from, each with the licence its pages carry.
SITES = {
    "en.wikipedia.org": "cc-by-sa-4.0",
    "www.wikidata.org": "cc0-1.0",  # says only which person or place is meant
    "id.loc.gov": "public-domain",
    "d-nb.info": "cc0-1.0",
    "api.opentopodata.org": "lpdaac-aster-gdem-v3",
}
#: The height site serves many maps. Only this one is signed, and the licence is this one's.
ASTER_MAP = "https://api.opentopodata.org/v1/aster30m?"
FIRST = "en.wikipedia.org"
#: The signed table: which second sources can settle which line, in the order they are asked. A line that
#: isn't here can't settle.
LINES = {
    "born before 1850": ("id.loc.gov", "d-nb.info"),
    "higher than 4,000 m": ("api.opentopodata.org",),
}
MAX_RAW = 300  # characters of the source's own words; a year or a height needs far fewer
MAX_NAME = 255  # Wikipedia's own limit for a title
MAX_ADDRESS = 8000  # the longest so far is a satellite request with 2,050
MAX_PAGES = 3  # a satellite's two requests and Wikidata's
#: The brain's own answer, written before it looks, stands under the same tag with a schema of its own.
GUESS = "web-guess.v1"


class WebRecordRefused(ValueError):
    """The record lacks a field, or a field isn't what the signed text allows."""


def _need(ok, why):
    if not ok:
        raise WebRecordRefused(why)


def _check_page(page):
    _need(
        isinstance(page, dict) and set(page) == {"address", "fetched", "licence", "sha256"},
        "a page holds address, fetched, licence and sha256",
    )
    _need(all(isinstance(v, str) for v in page.values()), "a page's fields are text")
    address = page["address"]
    _need(len(address) <= MAX_ADDRESS, f"an address is at most {MAX_ADDRESS} characters")
    m = re.fullmatch(r"https://([a-z.-]+)/[!-~]*", address)  # printable, no space or newline
    _need(m and m.group(1) in SITES, f"not a listed site: {address!r}")
    site = m.group(1)
    _need(
        site != "api.opentopodata.org" or address.startswith(ASTER_MAP),
        "only ASTER's map is signed",
    )
    _need(page["licence"] == SITES[site], f"{site} carries {SITES[site]!r}")
    _need(re.fullmatch(r"[0-9a-f]{64}", page["sha256"]), "sha256 is 64 lowercase hex digits")
    try:
        datetime.strptime(page["fetched"], "%Y-%m-%dT%H:%M:%SZ")
    except ValueError as exc:
        raise WebRecordRefused(f"fetched is a UTC time: {exc}") from exc
    return site


def _check_source(source):
    _need(
        isinstance(source, dict) and set(source) == {"source", "says", "raw", "pages"},
        "a source holds source, says, raw and pages",
    )
    _need(isinstance(source["source"], str), "source is a site's name")
    _need(source["says"] in ("yes", "no", "can't tell"), "says is yes, no or can't tell")
    raw = source["raw"]
    _need(isinstance(raw, str) and len(raw) <= MAX_RAW, f"raw is at most {MAX_RAW} characters")
    _need(
        raw.strip() or source["says"] == "can't tell", "a yes or a no needs the source's own value"
    )
    pages = source["pages"]
    _need(isinstance(pages, list) and 1 <= len(pages) <= MAX_PAGES, f"1 to {MAX_PAGES} pages")
    sites = {_check_page(page) for page in pages}
    _need(
        source["source"] in sites and sites <= {source["source"], "www.wikidata.org"},
        "the pages are the source's own, besides Wikidata's",
    )
    try:
        for page in pages:
            guard(raw, page["licence"], page["address"])
    except LicenseRefused as exc:
        raise WebRecordRefused(str(exc)) from exc


def make_web_record(name, line, sources):
    """The checked record of one lookup. Raises WebRecordRefused.

    `sources` is Wikipedia, then each second source that was asked, in the table's order. The last one
    decides, and each one before it is kept with its own words because it gave no sure answer. A German
    source with no US one before it means that Wikidata holds no US library number for this person.
    """
    for text, what in ((name, "name"), (line, "line")):
        _need(isinstance(text, str) and text.strip(), f"{what} is missing")
        _need(
            len(text) <= MAX_NAME and text.isprintable() and "|" not in text, f"{what}: one title"
        )
    _need(isinstance(sources, list) and 1 <= len(sources) <= 3, "one to three sources")
    for source in sources:
        _check_source(source)
    _need(sources[0]["source"] == FIRST, f"the first source is {FIRST}")
    asked = [source["source"] for source in sources[1:]]
    _need(
        asked == [site for site in LINES.get(line, ()) if site in asked],
        f"the signed table has no such second source, or not in this order, for {line!r}",
    )
    _need(
        all(s["says"] == "can't tell" and s["raw"] != "B.C." for s in sources[1:-1]),
        "a sure answer or a B.C. year ends the asking",
    )
    says = [source["says"] for source in sources]
    settled = len(says) > 1 and says[0] == says[-1] != "can't tell"
    return {
        "schema": SCHEMA,
        "name": name,
        "line": line,
        "answer": says[0] if settled else "not settled",
        "trust": "untrusted-data",
        "sources": sources,
    }


def _checked(record):
    _need(isinstance(record, dict), "a web record is a dict")
    _need(
        record == make_web_record(record.get("name"), record.get("line"), record.get("sources")),
        "a field is missing, extra or not what its sources say",
    )
    return record


def save_web_record(record, path=None):
    """Append one web record to the one lake. True if written, False if the same record is there."""
    payload = _home._T_WEB + json.dumps(_checked(record), sort_keys=True).encode("utf-8")
    written = _home._log(path).append(payload)
    if written:
        _home.observe_append(_home._T_WEB, len(payload))
    return written


def save_guess(name, line, guess, path=None):
    """Append the brain's own answer to one question, with the time. It is no web record and answers
    nothing: it only shows later what the brain thought before it looked. False when writes are off."""
    _need(guess in ("yes", "no", "don't know"), "a guess is yes, no or don't know")
    asked = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    held = {"schema": GUESS, "name": name, "line": line, "guess": guess, "asked": asked}
    payload = _home._T_WEB + json.dumps(held, sort_keys=True).encode("utf-8")
    written = _home._log(path).append(payload)
    if written:
        _home.observe_append(_home._T_WEB, len(payload))
    return written


def _stored(path):
    """Everything under the web tag, oldest first; None for what isn't a JSON object."""
    for payload in _home._log(path).replay():
        if payload[:1] == _home._T_WEB:
            try:
                held = json.loads(payload[1:])
            except ValueError:
                held = None
            yield held if isinstance(held, dict) else None


def read_guesses(path=None):
    """Every guess, oldest first."""
    return [held for held in _stored(path) if held and held.get("schema") == GUESS]


def read_web_records(path=None):
    """(every web record, oldest first, how many were skipped). A stored record that doesn't pass the
    checks is no answer to anything, so it is left out, and counted so that somebody sees it."""
    records, skipped = [], 0
    for held in _stored(path):
        if held and held.get("schema") == GUESS:
            continue
        try:
            records.append(_checked(held))
        except ValueError:
            skipped += 1
    return records, skipped


def main():
    def page(address):
        return {
            "address": address,
            "fetched": "2026-12-27T08:19:00Z",
            "licence": SITES[urlsplit(address).netloc],
            "sha256": "0" * 64,
        }

    def source(site, says):
        address = ASTER_MAP if site in ASTER_MAP else f"https://{site}/x"
        return {"source": site, "says": says, "raw": "8611 m", "pages": [page(address)]}

    line, second = "higher than 4,000 m", "api.opentopodata.org"
    with _home.throwaway_home():
        yes = make_web_record("K2", line, [source(FIRST, "yes"), source(second, "yes")])
        split = make_web_record("K2", line, [source(FIRST, "yes"), source(second, "no")])
        assert yes["answer"] == "yes" and split["answer"] == "not settled"
        assert save_web_record(yes) and save_web_record(split) and not save_web_record(yes)
        assert read_web_records() == ([yes, split], 0)
        assert _home.KnowledgeLog().count() == 0, "a web record must never be a fact"
        try:
            save_web_record(dict(split, answer="yes"))
            raise AssertionError("an answer its sources don't give must be refused")
        except WebRecordRefused:
            pass
    print(
        "self-check OK: two agreeing sources settle, a split doesn't, a forged answer is refused,"
    )
    print("both records come back as stored, and neither is a fact. Nothing calls the writer yet.")


if __name__ == "__main__":
    main()
