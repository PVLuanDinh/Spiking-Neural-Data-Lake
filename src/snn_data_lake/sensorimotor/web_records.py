"""web_records -- what the brain looked up on the internet, kept apart from what it learns.

A looked-up fact is one WEB RECORD in the one lake, under a tag of its own (home._T_WEB). It is never
a lake fact: the fact format drops trust, licence, date and address, every fourth night the brain
derives new facts from all fact triples, and the chat is taught every fact at its start. No other
reader knows the tag, so nothing learns from a web record and nothing promotes one; a reader has to
ask for it here, by name. Signed text: specs/022-unified-brain-arc/evidence/web-lookup-ROW-1227.md.

The question is `name` plus `line` ("K2", "higher than 4,000 m"). `answer` is worked out here from
what the two sources say, never taken from the caller. A record with one source, or whose sources
disagree or can't tell, is "not settled": the chat may say it, no problem may take it.

The owner's own word about a question stands under the same tag and wins over every web record. The brain
never asks for it. The command below leaves it as a file. It never opens the lake, because on Windows a
second program that reads or writes there can get in the way of the brain. The brain takes the file, and
leaves a list of what stands and what waits, which `--show` prints.

NOT WIRED: no live path writes one. Turning the lookup on is the owner's own yes after its test.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.sensorimotor.web_records             # self-check
  ... web_records --show                                  # what stands, from whom, and what waits
  ... web_records --says "K2" "higher than 4,000 m" yes   # or: no, "leave it", "look it up"
  ... web_records --withdraw 3fa95c10e2b7                 # take back one web record, as --show names it
"""

import argparse
import hashlib
import json
import re
import sys
import unicodedata
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import urlsplit

from snn_data_lake.sensorimotor.ingest_guard import LicenseRefused, guard
from snn_data_lake.substrate import home as _home
from snn_data_lake.substrate.binlog import WRITES_OFF

#: web.v2's tables below never change: a stored record is checked against them again when it is read, so
#: a changed licence or line would hide it. A change is a new schema with tables of its own. web.v1 didn't
#: name the page reader; none was ever written outside a test.
SCHEMA = "web.v2"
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
#: sha256 of web_lookup.py, which reads the pages for these questions, as A, B, C and D signed it on 2026-12-27
#: (web-lookup-ROW-1227-notes.md). Another reader, even with only a comment changed, is signed anew here. The
#: records that the old one made then answer nothing, and their questions go out again. If A and B say that they
#: stand, `Known` has to be told so in the same change.
READER = "14bdc3f68cdb5221c54d158a32ac96041ecebc9164fed66e39bc47764bb65b9e"
MAX_RAW = 300  # characters of the source's own words; a year or a height needs far fewer
MAX_NAME = 255  # Wikipedia's own limit for a title
MAX_ADDRESS = 8000  # the longest so far is a satellite request with 2,050
MAX_PAGES = 3  # a satellite's two requests and Wikidata's
#: The brain's own answer, written before it looks, stands under the same tag with a schema of its own.
GUESS = "web-guess.v1"
#: What the brain worked out from web records, a record that was taken back, and what the owner said about
#: a question. Under the same tag too, so no reader of facts sees them.
ANSWER, WITHDRAWN, OWNER = "web-answer.v2", "web-withdrawn.v2", "web-owner.v2"
NOTES = (GUESS, ANSWER, WITHDRAWN, OWNER)

#: What the owner can say about a question: its answer, that nothing answers it, or that the web is asked.
LOOK_UP = "look it up"
WORDS = ("yes", "no", "leave it", LOOK_UP)
#: Who said a fact that a problem heard.
WEB, HUMAN = "the web", "the owner"
#: Why a question has no answer now. Only the first one is asked again by itself; a person decides the rest.
UNSETTLED, TAKEN_BACK = "not settled", "withdrawn"
DISAGREE, LEFT = "two settled records disagree", "left alone by the owner"
UNREADY = "its page reader isn't the signed one"
#: Days until a question that didn't settle goes out again: 1, 2, 4 and so on, never more than this.
LONGEST_WAIT = 32
#: What a problem hears of a question that nobody asked yet.
NOTHING = {"says": None, "by": None, "record": None, "look": None}
STAMP = "%Y-%m-%dT%H:%M:%S.%fZ"


class WebRecordRefused(ValueError):
    """The record lacks a field, or a field isn't what the signed text allows."""


def reader():
    """sha256 of web_lookup.py as it stands beside this file; Windows' line ends count as LF."""
    data = Path(__file__).with_name("web_lookup.py").read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def ready(line):
    """Whether the web's answer to this question may be trusted: its line is in the signed table and the code
    that reads its sources is the signed one. It needs no network. A part of a web group is a question, so
    this stands where "solved" stands for a part that is a recipe."""
    return line in LINES and reader() == READER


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


def make_web_record(name, line, sources, by=None):
    """The checked record of one lookup. Raises WebRecordRefused. `by`: the sha256 of the page reader that made
    it; None: the one in this tree, which makes it now.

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
    by = reader() if by is None else by
    _need(type(by) is str and re.fullmatch("[0-9a-f]{64}", by), "reader is a page reader's sha256")
    says = [source["says"] for source in sources]
    settled = len(says) > 1 and says[0] == says[-1] != "can't tell"
    return {
        "schema": SCHEMA,
        "name": name,
        "line": line,
        "answer": says[0] if settled else "not settled",
        "trust": "untrusted-data",
        "reader": by,
        "sources": sources,
    }


def _checked(record):
    _need(isinstance(record, dict), "a web record is a dict")
    _need(
        record
        == make_web_record(
            *(record.get(k) for k in ("name", "line", "sources")), record.get("reader", "none")
        ),
        "a field is missing, extra or not what its sources say",
    )
    return record


def _write(held, path):
    payload = _home._T_WEB + json.dumps(held, sort_keys=True).encode("utf-8")
    written = _home._log(path).append(payload)
    if written:
        _home.observe_append(_home._T_WEB, len(payload))
    return written


def _now():
    return datetime.now(UTC).strftime(STAMP)


def record_id(record):
    """The sha256 that an answer names and a withdrawal needs."""
    return hashlib.sha256(json.dumps(record, sort_keys=True).encode("utf-8")).hexdigest()


def save_web_record(record, path=None):
    """Append one web record to the one lake. True if written, False if the same record is there."""
    return _write(_checked(record), path)


def save_guess(name, line, guess, path=None):
    """Append the brain's own answer to one question, with the time. It is no web record and answers
    nothing: it only shows later what the brain thought before it looked. False when writes are off."""
    _need(guess in ("yes", "no", "don't know"), "a guess is yes, no or don't know")
    held = {"schema": GUESS, "name": name, "line": line, "guess": guess, "asked": _now()}
    return _write(held, path)


def save_answer(problem, sentence, heard, yes, answer, recipe, path=None):
    """Append what a group of neurons made of two web facts, and return it, or None when writes are off.
    It carries the mark of what it came from: `heard` names, for each part of the problem, the question and
    the fact that answered it (`Known.now`): what it says, by whom, its row's sha256 and at which look the web
    gave it. It is a log. Nothing answers from it. `answer` None: there is none yet, and the problem waits on
    the practice list (`Known.open`)."""
    held = {
        "schema": ANSWER,
        "problem": problem,
        "sentence": sentence,
        "heard": heard,
        "yes": yes,
        "answer": answer,
        "recipe": recipe,
        "trust": "untrusted-data",
        "at": _now(),
    }
    return held if _write(held, path) else None


def withdraw(record, why, path=None):
    """Take back the web record with this sha256. Every answer that names it is open again from now on. Only
    the owner's command leads here and to `owner_says`: nothing that comes from a page or the inbox does."""
    return _save_word(_checked_word(_row(WITHDRAWN, why, record=record), Known(path)), path)


def owner_says(name, line, says, why, path=None):
    """The owner's own word about one question, one of WORDS. The newest counts, and it wins over every web
    record, also one fetched later."""
    row = _row(OWNER, why, name=name, line=line, answer=says)
    return _save_word(_checked_word(row, Known(path)), path)


def _row(schema, why, **what):
    return {"schema": schema, **what, "why": why, "at": _now(), "id": uuid.uuid4().hex}


def _checked_word(row, known):
    """`known` has the names and the records that there are: `Known`, or for the command `Listed`."""
    from snn_data_lake.sensorimotor.web_inbox import in_titles  # it imports this module

    _need(isinstance(row, dict), "the owner's word is a dict")
    what = {k: v for k, v in row.items() if k not in ("schema", "why", "at", "id")}
    why, name = row.get("why"), row.get("name")
    _need(isinstance(why, str) and len(why) <= MAX_RAW, f"why is at most {MAX_RAW} characters")
    _need(re.fullmatch("[0-9a-f]{32}", str(row.get("id"))), "an id of its own")
    at = str(row.get("at"))
    _need(datetime.strptime(at, STAMP).strftime(STAMP) == at, "the time it was said")
    if row.get("schema") == WITHDRAWN:
        _need(set(what) == {"record"}, "a withdrawal names a record")
        _need(what["record"] in known.records, "no web record has this sha256")
        return row
    _need(row.get("schema") == OWNER and set(what) == {"name", "line", "answer"}, "not a word")
    _need(row["answer"] in WORDS, f"one of {WORDS}")
    _need(row["line"] in LINES, "a line of the signed table")
    _need(  # a misspelled name would change nothing, and nobody would hear of it
        type(name) is str and name.strip() and (name in known.names or in_titles(name)),
        "a name, letter for letter, that a web record or the list of articles has",
    )
    return row


def take_words():
    """The brain's side of the command: check each file in <home>/web/owner and write it to the lake with
    its own time and id, so a file that is taken twice changes nothing. While the lake takes no
    writes, everything stays where it is."""
    from snn_data_lake.sensorimotor.web_inbox import folder, note

    paths = [] if WRITES_OFF.get() else list(folder("owner").glob("*.json"))
    known, words = Known() if paths else None, []
    for path in paths:
        try:
            row = _checked_word(json.loads(path.read_text(encoding="utf-8")), known)
        except (ValueError, TypeError, RecursionError) as exc:
            note(f"threw away a broken word of the owner's, {path.name}: {exc}")
            path.unlink()
        else:
            words.append((row, path))
    for row, path in sorted(words, key=lambda word: word[0]["at"]):
        if row["id"] not in known.taken:
            _save_word(row)
            note(f"the owner's word: {json.dumps(row)}")
        path.unlink()


def _save_word(row, path=None):
    return _write(row | {"taken": _now()}, path)


def _newest(words):
    """The newest of [(place in the lake, word)], by the words' own times. Where one is dated later than the
    moment the next was taken, its clock was ahead, and the next is newer."""
    newest = words[0]
    for word in words[1:]:
        if newest[1]["at"] <= word[1]["at"] or newest[1]["at"] > word[1]["taken"]:
            newest = word
    return newest


def _asks(row):
    return row["name"], row["line"]


class Known:
    """Everything under the web tag, read from the lake once, and what follows from it now.

    now       {(name, line): fact} for every question that was asked, looked up or spoken about. A fact has
              `says`, `by`, `record` and `look`; without an answer `says` is None and `why` tells the reason.
              The owner's newest word goes first, by its own time. Without one, a settled record answers,
              but not
              - when it was withdrawn;
              - when another settled record says the opposite, until one of the two is withdrawn;
              - when one source of a later record says the opposite. A later "can't tell" changes nothing;
              - while the code that reads the pages isn't the signed one (`ready`);
              - when another reader than the signed one made it. It goes out again when it is due.
    records   {sha256: web record}, names: the names in them, gone: the sha256 of the withdrawn ones.
    taken     the ids of the owner's words that are in the lake."""

    def __init__(self, path=None):
        self.records, self.now, self.names, self.gone, self.taken = {}, {}, set(), set(), set()
        self._of, self._looks, self._asked, self._answers = {}, {}, {}, {}
        self._signed = reader() == READER
        self._words, self._said = {}, {}  # the owner's words, without and with the withdrawals
        for place, row in enumerate(_stored(path)):
            schema = row and row.get("schema")
            if schema == GUESS:
                self._asked.setdefault(_asks(row), []).append((place, row["asked"]))
            elif schema == ANSWER:
                asked = tuple(_asks(h) for h in row["heard"])
                self._answers[row["problem"], row["sentence"], asked] = row
            elif schema == WITHDRAWN:
                self.gone.add(row["record"])
                self.taken.add(row["id"])
                if row["record"] in self.records:
                    question = _asks(self.records[row["record"]])
                    self._said.setdefault(question, []).append((place, row))
            elif schema == OWNER:
                self.taken.add(row["id"])
                self._words.setdefault(_asks(row), []).append((place, row))
                self._said.setdefault(_asks(row), []).append((place, row))
            else:
                try:
                    sha = record_id(_checked(row))
                except ValueError:  # `read_web_records` counts these
                    continue
                self.records[sha] = self._of.setdefault(_asks(row), {})[sha] = row
                self._looks[sha] = len(self._asked.get(_asks(row), ()))
                self.names.add(row["name"])
        for question in sorted({*self._of, *self._asked, *self._words}):
            self.now[question] = self._fact(question)

    def of(self, question):
        """The web records of one question that weren't withdrawn, oldest first."""
        return {s: r for s, r in self._of.get(question, {}).items() if s not in self.gone}

    def _word(self, question):
        """The owner's newest word about a question, and its place in the lake."""
        words = self._words.get(question)
        return _newest(words) if words else (-1, {"answer": None})

    def _fact(self, question):
        _, word = self._word(question)
        if word["answer"] in ("yes", "no"):
            return NOTHING | {"says": word["answer"], "by": HUMAN, "record": record_id(word)}
        if word["answer"] == "leave it":
            return NOTHING | {"why": LEFT}
        stands, settled = None, set()
        for sha, record in self.of(question).items():
            if self._signed and record["reader"] != READER:
                continue
            if record["answer"] != UNSETTLED:
                settled.add(record["answer"])
                look = self._looks[sha]
                stands = {"says": record["answer"], "by": WEB, "record": sha, "look": look}
            elif stands and {"yes": "no", "no": "yes"}[stands["says"]] in {
                source["says"] for source in record["sources"]
            }:
                stands = None
        if len(settled) == 2:
            return NOTHING | {"why": DISAGREE}
        said = self._said.get(question)
        if said and not stands and _newest(said)[1]["schema"] == WITHDRAWN:
            return NOTHING | {"why": TAKEN_BACK}
        if stands and not self._signed:
            return NOTHING | {"why": UNREADY}
        return stands or NOTHING | {"why": UNSETTLED}

    def due(self, question):
        """When a question goes out again: 1, 2, 4 and so on days after it last did, at most LONGEST_WAIT. None:
        it never did, or not since the owner said "look it up", which starts the waits anew. Count and time
        come from the guesses, one of which is written before each asking."""
        place, word = self._word(question)
        since = place if word["answer"] == LOOK_UP else -1
        asked = [at for at_place, at in self._asked.get(question, ()) if at_place > since]
        if not asked:
            return None
        if asked[-1] > _now():  # a clock that was ahead
            return ""  # now, before all others
        wait = timedelta(days=min(2 ** (len(asked) - 1), LONGEST_WAIT))
        return (datetime.strptime(asked[-1], STAMP) + wait).strftime(STAMP)

    def open(self, recipes=None):
        """The practice list: every problem without an answer that stands, each as its newest row for the
        sentence and the two questions. Worked out from the lake every time, so no list can miss one. Working
        the problem out again is what closes it. `recipes`: each group's held digest now."""
        return [row for row in self._answers.values() if not self._stands(row, recipes)]

    def is_open(self, problem, sentence, questions):
        row = self._answers.get((problem, sentence, tuple(questions)))
        return row is not None and not self._stands(row, None)

    def _stands(self, row, recipes):
        if row["answer"] is None:
            return False
        if recipes is not None and recipes.get(row["problem"]) != row["recipe"]:
            return False
        for heard in row["heard"]:
            fact = self.now.get(_asks(heard), NOTHING)
            if (
                heard["record"] in self.gone
                or fact["says"] != heard["says"]
                or (heard["by"] == HUMAN and fact["by"] != HUMAN)  # that word was taken back
            ):
                return False
        return True

    def to_ask(self, recipes=None):
        """(what the owner wants looked up, what is due again with the longest overdue first)."""
        told = [
            question
            for question in self._words
            if self._word(question)[1]["answer"] == LOOK_UP and self.due(question) is None
        ]
        waits = {_asks(h) for row in self.open(recipes) for h in row["heard"]}
        waits = {q for q in waits & set(self.now) if self.now[q].get("why") == UNSETTLED}
        due = sorted((self.due(q), q) for q in waits if self.due(q) is not None)
        return told, [question for when, question in due if when <= _now()]


def _stored(path):
    """Everything under the web tag, oldest first; None for what isn't a JSON object."""
    for payload in _home._log(path).replay():
        if payload[:1] == _home._T_WEB:
            try:
                held = json.loads(payload[1:])
            except ValueError:
                held = None
            yield held if isinstance(held, dict) else None


def names(path=None):
    """Every name under the web tag: looked up, guessed about, answered with or spoken about."""
    rows = [row for row in _stored(path) if row]
    rows += [heard for row in rows if row.get("schema") == ANSWER for heard in row["heard"]]
    return {row["name"] for row in rows if type(row.get("name")) is str}


def words(text):
    """The words of `text` in one plain form, a space around each: a name is found whatever the capitals, the
    spaces or hyphens between its words, or the way an accent is typed."""
    plain = unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).casefold())
    plain = "".join(c for c in plain if not unicodedata.combining(c))  # a loose mark splits a word
    return f" {' '.join(re.findall(r'\w+', plain))} "


def leave_list(known, overdue, recipes=None):
    """<home>/web/stands.json: what stands, what waits and how many questions are due again but had no room,
    for the command, which never opens the lake."""
    from snn_data_lake.sensorimotor.web_inbox import folder, save

    def records(question):
        for sha, record in known.of(question).items():
            said = ", ".join(f"{s['source']}: {s['raw'] or s['says']}" for s in record["sources"])
            older = record["reader"] != READER  # answers nothing (`_fact`): the list says why
            yield {"sha256": sha, "answer": record["answer"], "said": said, "older": older}

    questions = [
        {"name": question[0], "line": question[1], **fact, "records": list(records(question))}
        for question, fact in known.now.items()
    ]
    waits = [row["sentence"] for row in known.open(recipes)]
    held = {"at": _now(), "questions": questions, "waits": waits, "overdue": overdue}
    try:
        save(folder() / "stands.json", held)
    except (
        PermissionError
    ):  # Windows, while the command reads the old one: the next step tries again
        pass


class Listed:
    """What the brain left in stands.json, for the command."""

    def __init__(self):
        from snn_data_lake.sensorimotor.web_inbox import folder

        path = folder() / "stands.json"
        held = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        self.at = held.get("at", "never")
        self.questions, self.waits = held.get("questions", []), held.get("waits", [])
        self.overdue = held.get("overdue", 0)
        self.names = {question["name"] for question in self.questions}
        self.records = {record["sha256"] for q in self.questions for record in q["records"]}


def tell(row):
    """The command's side of `take_words`: one file for each word, so none can be lost under another."""
    from snn_data_lake.sensorimotor.web_inbox import folder, save

    save(folder("owner") / f"{row['id']}.json", _checked_word(row, Listed()))


def _print(text):
    """A page's own words can hold line breaks and terminal codes, which could pass for a line of ours."""
    print("".join(c if c.isprintable() else f"\\u{ord(c):04x}" for c in text))


def _show(question):
    fact = f"{question['says']}, {question['by']}" if question["says"] else question["why"]
    if question["look"] is not None:
        fact += f", look {question['look']}"
    _print(f"{question['name']} | {question['line']} | {fact}")
    for record in question["records"]:
        note = ", by an older page reader: it counts no more" if record.get("older") else ""
        _print(f"    {record['sha256'][:12]} {record['answer']} ({record['said']}){note}")


def read_guesses(path=None):
    """Every guess, oldest first."""
    return [held for held in _stored(path) if held and held.get("schema") == GUESS]


def read_web_records(path=None):
    """(every web record, oldest first, how many were skipped). A stored record that doesn't pass the
    checks is no answer to anything, so it is left out, and counted so that somebody sees it."""
    records, skipped = [], 0
    for held in _stored(path):
        if held and held.get("schema") in NOTES:
            continue
        try:
            records.append(_checked(held))
        except ValueError:
            skipped += 1
    return records, skipped


def self_check():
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


def main(argv=None):
    from snn_data_lake.sensorimotor.web_inbox import in_titles  # it imports this module

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    one = parser.add_mutually_exclusive_group()
    one.add_argument("--show", action="store_true")
    one.add_argument("--says", nargs=3, metavar=("NAME", "LINE", "ANSWER"))
    one.add_argument("--withdraw", metavar="SHA256")
    parser.add_argument("--why", default="")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")  # a name the console has no letters for
    if not (args.show or args.says or args.withdraw):
        return self_check()
    listed = Listed()
    if args.show:
        print(f"as the brain left it: {listed.at}")
        for question in listed.questions:
            _show(question)
        for sentence in listed.waits:
            _print(f"waits: {sentence}")
        print(f"due again, but no room yet: {listed.overdue}")
        return
    if args.withdraw:
        full = [sha for sha in listed.records if sha.startswith(args.withdraw)]
        row = _row(WITHDRAWN, args.why, record=full[0] if len(full) == 1 else args.withdraw)
    else:
        name, line, says = args.says
        row = _row(OWNER, args.why, name=name, line=line, answer=says)
    try:
        tell(row)
    except WebRecordRefused as exc:
        raise SystemExit(f"not taken: {exc}") from exc
    print("Taken. It waits for the brain, which writes it down in its next step.")
    if args.says and args.says[2] == LOOK_UP and not in_titles(args.says[0]):
        print("But the web can't be asked: this name isn't in the list of articles on this PC.")
    for question in listed.questions:
        if (
            args.says == [question["name"], question["line"], LOOK_UP]
            and question.get("why") == DISAGREE
        ):
            print(
                "Looking it up can't help here: two settled records disagree. Nothing stands until the"
            )
            print("wrong one is withdrawn (--withdraw), or you say yes or no.")
            _show(question)


if __name__ == "__main__":
    main()
