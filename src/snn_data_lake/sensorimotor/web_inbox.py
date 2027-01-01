"""web_inbox -- the brain's side of a web lookup: it asks, and it takes in what came back.

The brain never opens a connection. It writes its own answer into the lake first, then puts the name and
the line into <home>/web/outbox. A separate process, `web_fetch`, reads the outbox, fetches, and leaves
one file for each question in <home>/web/inbox. `take_inbox` checks that file and is the only writer of
web records. Nothing here waits: a question without an answer yet is simply not in the inbox.

Off unless the file <home>/web/ON is there. So a scratch home, and with it every counted run of another
row, never looks anything up. A name goes out only if it is the exact title of an English Wikipedia
article in the list on this PC (<home>/web/titles.txt); without a list nothing goes out.

Signed text: specs/022-unified-brain-arc/evidence/web-lookup-ROW-1227.md, section 3.

NOT WIRED: no part of the brain calls `ask` or `take_inbox` yet, and turning the lookup on in the living
brain is the owner's own yes after its test.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.sensorimotor.web_inbox
"""

import hashlib
import json
import mmap
import os
import time
from pathlib import Path

from snn_data_lake.sensorimotor.web_records import (
    LINES,
    WebRecordRefused,
    make_web_record,
    save_guess,
    save_web_record,
)
from snn_data_lake.substrate import home as _home
from snn_data_lake.substrate.binlog import WRITES_OFF

MAX_ANSWER = 100_000  # bytes of one inbox file; the longest record so far has under 10,000
ROOM = 20


def folder(name=""):
    path = Path(_home.home()) / "web" / name
    path.mkdir(parents=True, exist_ok=True)
    return path


def is_on():
    return (folder() / "ON").exists()


def note(text):
    """One line in <home>/web/log.txt, for a person to read."""
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(folder() / "log.txt", "a", encoding="utf-8") as log:
        log.write(f"{stamp} {' '.join(text.split())}\n")


def _path(box, name, line):
    return folder(box) / f"{hashlib.sha256(f'{line}|{name}'.encode()).hexdigest()[:24]}.json"


def put(box, name, line, content):
    """One question's file in a box."""
    save(_path(box, name, line), content)


def save(path, content):
    """One JSON file, whole or not at all, also when the power fails."""
    draft = path.with_suffix(".tmp")
    with open(draft, "w", encoding="utf-8") as file:
        file.write(json.dumps(content))
        file.flush()
        os.fsync(file.fileno())
    os.replace(draft, path)


def question(path):
    """(name, line) of one file in the outbox. None when it is gone, or broken: then it is thrown away."""
    try:
        asked = json.loads(path.read_text(encoding="utf-8"))
        return asked["name"], asked["line"]
    except FileNotFoundError:
        return None
    except (ValueError, TypeError, KeyError):
        note(f"threw away a broken question, {path.name}")
        path.unlink(missing_ok=True)
        return None


def in_titles(name):
    """Is this the exact title of an article? A search by halves in the sorted list on this PC."""
    path = folder() / "titles.txt"
    if (
        "_" in name or not path.exists() or not path.stat().st_size
    ):  # a title is written with spaces
        return False
    want = name.replace(" ", "_").encode("utf-8", "surrogatepass")
    with (
        open(path, "rb") as file,
        mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ) as titles,
    ):
        low, high = 0, len(titles)
        while low < high:
            middle = (low + high) // 2
            start = titles.rfind(b"\n", low, middle) + 1 or low
            end = titles.find(b"\n", start)
            end = len(titles) if end < 0 else end
            title = titles[start:end]
            if title == want:
                return True
            if title < want:
                low = end + 1
            else:
                high = start
    return False


def is_out(name, line):
    """Is this question on its way?"""
    return _path("outbox", name, line).exists()


def ask(name, line, guess):
    """Put one question into the outbox, the brain's own answer into the lake first. False, and nothing
    goes out, when the lookup is off, the table has no such line, no article has this title or the lake
    takes no writes. A question that waits already stays as it is, with its first guess."""
    if not is_on() or line not in LINES or not in_titles(name):
        return False
    if not _path("outbox", name, line).exists():
        if not save_guess(name, line, guess):
            return False
        put("outbox", name, line, {"name": name, "line": line})
    return True


def ask_again(questions):
    """Later looks, only while fewer than ROOM questions wait, so that they don't hold up new ones. Returns
    how many had no room."""
    questions = [asked for asked in questions if not _path("outbox", *asked).exists()]
    for tried, (name, line) in enumerate(questions):
        if len(list(folder("outbox").glob("*.json"))) >= ROOM:
            return len(questions) - tried
        ask(name, line, "don't know")
    return 0


def _checked(name, line, path):
    """The record in one inbox file, or None when the fetching process found none. It must answer the
    question that was asked, and it is made again here from what its sources say."""
    if path.stat().st_size > MAX_ANSWER:
        raise WebRecordRefused(f"more than {MAX_ANSWER} bytes")
    answer = json.loads(path.read_text(encoding="utf-8"))
    if answer is None:
        return None
    record = make_web_record(name, line, answer.get("sources"), answer.get("reader", "none"))
    if record != answer:
        raise WebRecordRefused("not the question that was asked, or not what its sources say")
    return record


def take_inbox():
    """[(name, line, record or None)] for every answer that is here, each checked and written to the lake.
    A file that nobody asked for, or that doesn't pass, is thrown away with a line in the log. While the
    lake takes no writes, everything stays where it is."""
    taken = []
    if WRITES_OFF.get():
        return taken
    for path in sorted(folder("inbox").glob("*.json")):
        waiting = folder("outbox") / path.name
        asked = question(waiting)
        if asked is None:
            note(f"refused {path.name}: nobody asked")
            path.unlink()
            continue
        record = None
        try:
            record = _checked(*asked, path)
        except (ValueError, AttributeError, RecursionError) as exc:
            note(f"refused the answer for {asked[0]}: {exc}")
        if record:
            save_web_record(record)
        taken.append((*asked, record))
        waiting.unlink()  # the question first: a stop between the two must not have it fetched again
        path.unlink()
    return taken


def main():
    source = {
        "source": "en.wikipedia.org",
        "says": "yes",
        "raw": "8611 m",
        "pages": [
            {
                "address": "https://en.wikipedia.org/w/api.php",
                "fetched": "2026-12-27T08:19:00Z",
                "licence": "cc-by-sa-4.0",
                "sha256": "0" * 64,
            }
        ],
    }
    line = "higher than 4,000 m"
    with _home.throwaway_home():
        (folder() / "titles.txt").write_bytes(b"K1\nK2\nMount_Everest\n")
        assert not ask("K2", line, "don't know"), "off is the default"
        (folder() / "ON").touch()
        assert not ask("K3", line, "yes") and ask("K2", line, "don't know")
        assert take_inbox() == [], "no answer yet, and nobody waits"
        put("inbox", "Mount Everest", line, None)
        assert take_inbox() == [], "nobody asked for that one"
        record = make_web_record("K2", line, [source])
        put("inbox", "K2", line, dict(record, answer="yes"))
        assert take_inbox() == [("K2", line, None)], "an answer its sources don't give is refused"
        assert ask("K2", line, "yes")
        put("inbox", "K2", line, record)
        assert take_inbox() == [("K2", line, record)] and take_inbox() == []
    print("self-check OK: off by default, only listed titles go out, only asked answers come in,")
    print("and a forged one is refused. No connection was opened, and nothing calls this yet.")


if __name__ == "__main__":
    main()
