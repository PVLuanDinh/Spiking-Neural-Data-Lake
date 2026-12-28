"""web_lookup -- reads the signed table's sources and makes one web record for each name asked.

Two questions only: "born before 1850" and "higher than 4,000 m". Source 1 is Wikipedia. Source 2 is a
book quoted in the US Library of Congress's record, else the German national library, for a birth; the
ASTER satellite heights for a mountain. Wikidata only says which person or which place is meant. The
rules are the program A and B signed (specs/022-unified-brain-arc/evidence/web-lookup-ROW-1227.md,
section 4), and they give its 236 readings from its saved pages.

It differs from program 1fc931004412 in three things.

1. A birth in the US record (A and B's joint rule, 2026-12-27; `read_congress`). The record's own heading
   holds the birth year, and a quoted source counts only where it states that same year. The program took
   any year from a quoted source, so also a reign, a job, a page or an Islamic year: "(Senator,
   1881-1885)" alone was a sure "no" for someone born in 1835. The rule was made after looking at the
   236 facts, so they can't confirm it: its own fresh count stands in web-lookup-ROW-1227-notes.md.
   Known weak points, where the heading has no birth year: a bare "b. 1279" (an Iranian solar year),
   "b. York, Senator 1881" and "b. Boston, Harvard, 1881" read as that birth year, and only Wikipedia's
   disagreement stops them. Wikipedia's reader takes the introduction's first year, so it reads "(died
   3 May 1903)" as 1903, and only source 2 stops that.
2. Source 2's doubtful years. The signed text says a year marked "approximately" or "?" counts only 50
   years or more from the line. The program missed a "?" after a catalogue's "b. 1839", and any such
   mark in the German record. A doubtful year near the line is left out, so it does not block a sure
   year from another source. The rule is
   for source 2 only, the B.C. rule is for both: a "c." or "?" beside Wikipedia's year is not read,
   because a settled fact still needs a sure source 2 on the same side. (A and B, yes to all of this,
   2026-12-27.)
3. A number of more than 12 characters in a fact box is no height. (A and B, 2026-12-27.)

It opens no connection: the caller passes `get(address) -> (text, time fetched)`. A page is data. It
never names the next address: every address is built here from the asked name, or from the library
number or place that Wikidata gives for it.

NOT WIRED: nothing calls it. The process that fetches, its limits and its inbox come next.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.sensorimotor.web_lookup
"""

import hashlib
import json
import math
import re
from urllib.parse import urlencode, urlsplit

from snn_data_lake.sensorimotor.web_records import (
    ASTER_MAP,
    FIRST,
    LINES,
    MAX_RAW,
    SITES,
    make_web_record,
)

BORN, HIGHER = LINES
CONGRESS, GERMAN = LINES[BORN]
(ASTER,) = LINES[HIGHER]
YEAR = 1850
METRES = 4000
FOOT = 0.3048
_UNSURE = re.compile(r"approx|ca\.|circa|\?|\bc\. ?\d", re.I)
#: right after a year: "1839?", "1839 ?", "1839 (?)", "1849 or 1850", "1849/1850"
_ASKED = re.compile(r"\s?[(\[]?\?|\s?(?:/|\bor\b)\s?\d")
#: right after a year: is that year, or the range it opens, marked B.C.? Or Islamic, H., A.H. or Q.?
_RANGE = r"\??(?:\s*(?:[-–/]|or|to)\s*(?:(?:approximately|about|ca?\.|circa)\s*)?\d{1,4}\??)?\s*"
_BC = re.compile(_RANGE + r",?\s*(?:B\.? ?C|v\. ?Chr)")
_ISLAMIC = re.compile(_RANGE + r"(?:A\.? ?)?[HQ]\b", re.I)
AFTER = 80  # characters after a year that can still say B.C.
_NUMBER = r"(?<![\d,.])([\d,.]++)"  # one whole number, never a part of one
#: a birth year as a catalogue states it: "b. 12 May 1839", "born in 1839", "1839-1903"
_STATED = re.compile(
    r"\bb(?:\.|orn)\s([^;)]{0,70}?)\b(\d{3,4})\b(?!\s*(?:p\.|cm))"
    r"|(?<![\d-])(\d{3,4})\??\s?[-–]\s?(?:approximately |ca\. ?)?\d{3,4}\b"
)
#: "1310 Hijri", "Shamsi", "S.H.", "Sh.", "(H)", or a year again in brackets, "1310 [1931 or 1932]"
_AGAIN = re.compile(
    _RANGE + r"(?:Hijr|Shams|S\.? ?H\b|[(\[](?:A\.? ?)?[HQ]\b|[(\[][^\d)\]]{0,10}\d{3,4}\b)",
    re.I,
)
#: right after three digits: a hyphen that opens no span, so "186-?" is the 1860s and no year
_DECADE = re.compile(r"[-–](?!\s?(?:approximately |ca\. ?)?\d)")
_SPAN = re.compile(r"\??\s?[-–]\s?\d")  # right after a year: it opens a span
#: the only lower-case words between "born" and its own year; after any other it is another year
_SMALL = set("in on at of near the about around approximately ca circa c".split())
#: the birth year at the start of a heading: not "-1903", "d. 1903", "active 1839" or "jin shi 1839"
_HEADING = re.compile(r"\s*(?:(?:b\.|born|approximately|ca?\.|circa)\s*)*(\d{3,4})\b", re.I)


def _page(get, address):
    text, fetched = get(address)
    return text, {
        "address": address,
        "fetched": fetched,
        "licence": SITES[urlsplit(address).netloc],
        "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
    }


def _api(get, host, **query):
    query.update(format="json", formatversion=2)
    text, page = _page(get, f"https://{host}/w/api.php?{urlencode(query)}")
    return json.loads(text), page


def _source(site, holds, raw, pages):
    says = {True: "yes", False: "no", None: "can't tell"}[holds]
    return {"source": site, "says": says, "raw": raw[:MAX_RAW], "pages": pages}


# ---- which person or place is meant (Wikidata) ----
def _best(claims, prop):
    """The preferred value of one property, else its first that isn't deprecated."""
    held = [
        c
        for c in claims.get(prop, [])
        if c["rank"] != "deprecated" and "datavalue" in c["mainsnak"]
    ]
    held.sort(key=lambda c: c["rank"] != "preferred")
    return held[0]["mainsnak"]["datavalue"]["value"] if held else None


def identify(names, get):
    """{name: (claims, page)} for each name that is an English Wikipedia article's exact title."""
    found = {}
    for i in range(0, len(names), 50):
        answer, page = _api(
            get,
            "www.wikidata.org",
            action="wbgetentities",
            sites="enwiki",
            titles="|".join(names[i : i + 50]),
            props="claims|sitelinks",
            sitefilter="enwiki",
        )
        for item in answer["entities"].values():
            if "claims" in item and "enwiki" in item.get("sitelinks", {}):
                found[item["sitelinks"]["enwiki"]["title"]] = item["claims"], page
    return found


# ---- source 1: Wikipedia ----
def _articles(names, get, size, **query):
    """(asked name, article, page) for each article, `size` names to a request."""
    for i in range(0, len(names), size):
        titles = "|".join(names[i : i + size])
        answer, page = _api(get, FIRST, action="query", **query, redirects=1, titles=titles)
        redirects = answer["query"].get("redirects", [])
        for article in answer["query"]["pages"]:
            title = article["title"]
            for name in [title] + [r["from"] for r in redirects if r["to"] == title]:
                yield name, article, page


def introduction_year(text):
    """(year or None, the words around it): the first year in the introduction, unless it is B.C."""
    m = re.search(r"\b(1[0-9]{3}|20[0-2][0-9])\b", text)
    if not m:
        return None, ""
    words = text[max(0, m.start() - 60) : m.end() + 20]
    return (None if _BC.match(text[m.end() :][:AFTER]) else int(m.group())), words


def fact_box_metres(text):
    """(metres or None, the line it stands in) from the article's fact box."""
    for pattern, unit in (
        (rf"\|\s*elevation_m\s*=\s*{_NUMBER}", 1),
        (rf"\|\s*elevation_ft\s*=\s*{_NUMBER}", FOOT),
        (rf"\|\s*elevation\s*=[^\n]{{0,300}}?{_NUMBER}\s{{0,9}}\|?\s{{0,9}}(?:m|(ft))\b", None),
    ):
        m = re.search(pattern, text)
        if m:
            if len(m.group(1)) > 12:  # no height is that long
                return None, m.group()
            unit = unit or (FOOT if m.group(2) else 1)
            try:
                return float(m.group(1).replace(",", "")) * unit, m.group()
            except ValueError:
                return None, m.group()
    return None, ""


def _wikipedia_births(names, get):
    query = {"prop": "extracts", "exintro": 1, "explaintext": 1, "exlimit": 20}
    out = {}
    for name, article, page in _articles(names, get, 20, **query):
        year, words = introduction_year(article.get("extract", ""))
        out[name] = _source(FIRST, None if year is None else year < YEAR, words, [page])
    return out


def _wikipedia_heights(names, get):
    query = {"prop": "revisions", "rvprop": "content", "rvslots": "main", "rvsection": 0}
    out = {}
    for name, article, page in _articles(names, get, 40, **query):
        text = article["revisions"][0]["slots"]["main"]["content"] if "revisions" in article else ""
        metres, words = fact_box_metres(text)
        out[name] = _source(FIRST, None if metres is None else metres > METRES, words, [page])
    return out


# ---- source 2 for a birth: the two libraries ----
def _fields(marc, tag):
    """The (code, text) pairs of each field with this tag in a library's record. It cuts at the closing
    marks and looks for the opening one in each piece, so an unclosed page is read once, not again and
    again."""
    opens = re.compile(rf'<(?:\w{{1,20}}:)?datafield[^<>]*tag="{tag}"')
    part = re.compile(r'<(?:\w{1,20}:)?subfield code="(.)">', re.S)
    fields = []
    for piece in re.split(r"</(?:\w{1,20}:)?datafield>", marc)[:-1]:
        field = opens.search(piece)
        if field:
            texts = piece[field.end() :].split("</")
            found = [(part.search(text), text) for text in texts]
            fields.append([(m.group(1), text[m.end() :]) for m, text in found if m])
    return fields


def _copies(field):
    """Does this quoted source name Wikipedia, Wikidata, another wiki or DBpedia?"""
    return any(re.search(r"wiki|dbpedia", text, re.I) for _, text in field)


def _before(years):
    """True, False or None from (year, unsure, ...) rows: an unsure year counts 50 years or more from
    the line, and two statements on different sides say nothing."""
    sides = {y[0] < YEAR for y in years if not y[1] or abs(y[0] - YEAR) >= 50}
    return sides.pop() if len(sides) == 1 else None


def _names_only(words):
    """Do only names, a date and small words stand here? Not "d.", "A.H." or "came to America"."""
    starts = [word.strip("()[].,:\"'") for word in words.split()]
    return not re.search(r"\bA\.? ?H\b|\bDied\b", words) and not any(
        word[:1].islower() and word not in _SMALL for word in starts
    )


def stated_years(note):
    """([(year, unsure, the words, after "b." or "born"?, surely its year?)], is any marked B.C.) from
    one quoted source's note."""
    years, bc = [], False
    for m in _STATED.finditer(note):
        after = note[m.end() :][:AFTER]
        bc = bc or bool(_BC.match(after))
        year = int(m.group(2) or m.group(3))
        if 300 < year < 2027 and not _ISLAMIC.match(after):
            unsure = _UNSURE.search(note[max(0, m.start() - 16) : m.end()]) or _ASKED.match(after)
            born = bool(m.group(2))
            other = _SPAN.match(after) or _AGAIN.match(after)
            sure = born and not other and _names_only(m.group(1))
            years.append((year, bool(unsure), m.group(), born, sure))
    return years, bc


def heading_year(dates):
    """(year, unsure) of the birth in the heading's dates, or None. A doubt about the death is none."""
    m = _HEADING.match(dates)
    if not m:
        return None
    year, after = int(m.group(1)), dates[m.end() :]
    if _ISLAMIC.match(after) or (year < 1000 and _DECADE.match(after)):
        return None
    return year, bool(_UNSURE.search(dates.split("-")[0]) or _ASKED.match(after))


def read_congress(marc):
    """(holds, raw) from a Library of Congress name record.

    A quoted source counts where it states the heading's birth year; where none does, the heading alone
    counts if the record shows sources and none is a wiki. Without a birth year in the heading, and only
    then, the words are read narrowly: "b." or "born", then names or a date, then the year; never a span,
    which can be a reign, a job or pages. In both cases any year after "b." or "born" on the other side
    of the line leaves it open."""
    quoted = _fields(marc, "670")
    dates = " ".join(text for field in _fields(marc, "100") for code, text in field if code == "d")
    years, bc = [], bool(re.search(r"B\.? ?C", dates))
    for field in quoted:
        if not _copies(field):
            more, old = stated_years(" ".join(text for code, text in field if code == "b"))
            years, bc = years + more, bc or old
    if bc:
        return None, "B.C."
    own = heading_year(dates)
    if own:
        year, doubt = own
        counted = [(y, doubt or unsure, words) for y, unsure, words, _, _ in years if y == year]
        if not counted and quoted and not any(map(_copies, quoted)):
            counted = [(year, doubt, dates)]
        side = year < YEAR
    else:
        counted = [y for y in years if y[4]]
        side = _before(counted)
    against = [y for y in years if y[3] and side is not None and (y[0] < YEAR) != side]
    holds = _before(counted) if _before(against) is None else None
    return holds, " | ".join(dict.fromkeys(y[2] for y in counted + against))


def read_german(marc):
    """(holds, raw) from a German national library record that shows its sources, none a wiki."""
    quoted = _fields(marc, "670")
    if not quoted or any(map(_copies, quoted)):
        return None, ""
    for field in _fields(marc, "548"):
        if any(text in ("datl", "datx") for _, text in field):
            born = dict(field[::-1]).get("a", "").split("-")[0]
            m = re.search(r"\b(1\d{3}|20\d\d)\b", born)
            if m and not _BC.match(born[m.end() :][:AFTER]):
                return _before([(int(m.group()), bool(_UNSURE.search(born)))]), born
    return None, ""


def _library(claims, page, get):
    """What the libraries say of one birth, in the order asked; [] when Wikidata has no number of either.
    If the US record gives no sure answer, also when its sources stand on both sides of the line, the
    German record is asked. Only a B.C. year stops it. (B, 2026-12-27.)"""
    said = []
    for prop, site, address, read in (
        ("P244", CONGRESS, "https://id.loc.gov/authorities/names/{}.marcxml.xml", read_congress),
        ("P227", GERMAN, "https://d-nb.info/gnd/{}/about/marcxml", read_german),
    ):
        number = _best(claims, prop)
        if not re.fullmatch(r"[0-9A-Za-z-]+", number or ""):
            continue
        marc, record = _page(get, address.format(number))
        holds, raw = read(marc)
        said.append(_source(site, holds, raw, [record, page]))
        if holds is not None or raw == "B.C.":
            break
    return said


# ---- source 2 for a height: the satellite ----
def _around(latitude, longitude):
    """The place itself, then 48 points on a grid of 1.5 km, out to 4.5 km each way."""
    step = 1.5 / 111.2
    wide = step / max(0.1, math.cos(math.radians(latitude)))
    grid = [(i, j) for i in range(-3, 4) for j in range(-3, 4) if i or j]
    return [(latitude, longitude)] + [(latitude + i * step, longitude + j * wide) for i, j in grid]


def read_heights(metres):
    """(holds, raw) from the 49 heights, the place's own first; None where the satellite has none."""
    if metres[0] is None:
        return None, ""
    top = max(z for z in metres if z is not None)
    raw = f"{metres[0]} m at the place, {top} m the highest within 4.5 km"
    if metres[0] > METRES:
        return True, raw
    return (False if top <= METRES - 1000 and None not in metres else None), raw


def satellite(places, get):
    """{name: [source]} for (name, latitude, longitude, Wikidata's page or None), 100 points a request."""
    points = [point for _, lat, lon, _ in places for point in _around(lat, lon)]
    metres, pages = [], []
    for i in range(0, len(points), 100):
        asked = "|".join(f"{lat:.5f},{lon:.5f}" for lat, lon in points[i : i + 100])
        text, page = _page(get, f"{ASTER_MAP}locations={asked}")
        heights = [result["elevation"] for result in json.loads(text)["results"]]
        if len(heights) != asked.count("|") + 1:  # one missing would shift every later mountain
            raise ValueError(f"{len(heights)} heights for {asked.count('|') + 1} points")
        metres += heights
        pages.append(page)
    out = {}
    for k, (name, _, _, named) in enumerate(places):
        first, last = 49 * k, 49 * k + 48
        used = pages[first // 100 : last // 100 + 1] + ([named] if named else [])
        out[name] = [_source(ASTER, *read_heights(metres[first : last + 1]), used)]
    return out


def _place(claims):
    """(latitude, longitude) on Earth, or None."""
    at = _best(claims, "P625")
    if at and at.get("globe", "").endswith("/Q2"):
        return at["latitude"], at["longitude"]
    return None


def look_up(line, names, get):
    """{name: web record} for one line of the signed table, None for a name that no article carries as
    its title. Reads pages, writes nothing."""
    if any("|" in name for name in names):
        raise ValueError("a name is one title")
    known = identify(names, get)
    if line == BORN:
        first = _wikipedia_births(names, get)
        second = {name: _library(*known[name], get) for name in names if name in known}
    elif line == HIGHER:
        first = _wikipedia_heights(names, get)
        at = [(name, _place(known[name][0]), known[name][1]) for name in names if name in known]
        second = satellite([(name, *place, page) for name, place, page in at if place], get)
    else:
        raise ValueError(f"the signed table has no line {line!r}")
    return {
        name: make_web_record(name, line, [first[name], *second.get(name, [])])
        if name in first
        else None
        for name in names
    }


def main():
    """The rules on short made-up pages: no request leaves this process."""
    pages = {
        "www.wikidata.org": {
            "entities": {
                "Q1": {
                    "sitelinks": {"enwiki": {"title": "Ada Example"}},
                    "claims": {
                        "P244": [{"rank": "normal", "mainsnak": {"datavalue": {"value": "n1"}}}]
                    },
                }
            }
        },
        FIRST: {
            "query": {
                "pages": [{"title": "Ada Example", "extract": "Ada (born 3 May 1839) wrote."}]
            }
        },
        CONGRESS: '<datafield tag="670"><subfield code="a">Her letters, 1901</subfield>'
        '<subfield code="b">p. 3 (b. May 3, 1839)</subfield></datafield>',
    }

    def get(address):
        page = pages[urlsplit(address).netloc]
        return page if isinstance(page, str) else json.dumps(page), "2026-12-27T08:19:00Z"

    record = look_up(BORN, ["Ada Example"], get)["Ada Example"]
    assert [s["says"] for s in record["sources"]] == ["yes", "yes"] and record["answer"] == "yes"
    assert record["sources"][1]["raw"] == "b. May 3, 1839"
    pages[CONGRESS] = pages[CONGRESS].replace("Her letters", "Wikipedia")
    assert look_up(BORN, ["Ada Example"], get)["Ada Example"]["answer"] == "not settled"
    print(
        "self-check OK: a book quoted by the library settles a birth, a quoted Wikipedia doesn't."
    )
    print("No connection was opened, and nothing calls this yet.")


if __name__ == "__main__":
    main()
