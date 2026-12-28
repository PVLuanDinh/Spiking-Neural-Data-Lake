"""The signed source table's reading rules (specs/022 evidence web-lookup-ROW-1227.md, section 4).

The rules' own proof is outside this file: on the signed program's 210 saved pages this module
gives 233 of its 236 readings, and the other three follow from A and B's later birth year rule
(2026-12-27: 95 births and 96 heights settled, 0 wrong). The pages are 6 MB of other people's text,
so they stay in the project folder. Here every rule meets a short made-up page that would read the
other way without it.
"""

import json
import time
from urllib.parse import parse_qs, urlsplit

import pytest

from snn_data_lake.sensorimotor import web_lookup as W
from snn_data_lake.sensorimotor.web_records import SITES, save_web_record

NOW = "2026-12-27T08:19:00Z"


def marc(*fields):
    """A library record from (tag, {code: text}) pairs."""
    return "".join(
        f'<datafield ind1=" " tag="{tag}">'
        + "".join(f'<subfield code="{c}">{t}</subfield>' for c, t in subs)
        + "</datafield>"
        for tag, subs in fields
    )


def book(note, title="His letters, 1901"):
    return "670", [("a", title), ("b", note)]


def heading(dates):
    return "100", [("a", "Example, Ada,"), ("d", dates)]


@pytest.mark.parametrize(
    "text, year",
    [
        ("Ada (born 3 May 1839 in York, died 1903)", 1839),
        ("Ada (born 145 BC) was", None),
        ("A king from 1200 BC to 1150 BC", None),
        ("A king from 1200-1150 B.C.", None),
        ("Ada wrote 40 books", None),
        ("", None),
    ],
)
def test_wikipedia_gives_the_first_year_of_the_introduction(text, year):
    assert W.introduction_year(text)[0] == year


@pytest.mark.parametrize(
    "text, metres",
    [
        ("| elevation_m = 8,611\n", 8611),
        ("| elevation_ft = 10000\n", 3048),
        ("| elevation = {{convert|4810|m|ft}}\n", 4810),
        ("| elevation = {{convert|10000|ft|m}}\n", 3048),
        ("| elevation_ft = 99\n| elevation_m = 4000\n", 4000),
        ("| elevation_m = ,\n", None),
        ("| elevation_m = 8611000000000\n", None),  # no height has 13 digits
        ("| elevation = {{convert|8611000000000|m|4810|m}}\n", None),
        ("| prominence_m = 4017\n", None),
    ],
)
def test_wikipedia_gives_the_fact_box_height(text, metres):
    assert W.fact_box_metres(text)[0] == (metres if metres is None else pytest.approx(metres))


@pytest.mark.parametrize(
    "record, holds",
    [
        # the heading holds the birth year: a quoted source counts where it states that same year
        (marc(heading("1839-1903"), book("p. 3 (b. May 3, 1839)")), True),
        (marc(heading("1861-1941"), book("(1861-1941)")), False),
        (marc(heading("1839-1903"), book("(1839-1903)"), book("", title="Wikidata")), True),
        (marc(heading("1839-1903"), book("(b. 1841)"), book("", title="Wikidata")), None),
        # a reign, a job, pages: another year in a span says nothing, and doesn't block
        (marc(heading("1819-1901"), book("(b. 1819)"), book("(queen, 1851-1901)")), True),
        (marc(heading("1835-1901"), book("(Senator, 1881-1885)"), book("", "Wikidata")), None),
        # a "b." or "born" on the other side of the line than the heading does block
        (marc(heading("1839-1903"), book("(b. 1839)"), book("(b. 1861)")), None),
        (marc(heading("1839-1903"), book("(b. 1861)")), None),
        (marc(heading("1839-1903"), book("(b. 1861-1941)")), None),
        (marc(heading("1839-1903"), book("(b. 1839)"), book("(b. ca. 1861)")), True),
        (marc(heading("1839-1903"), book("(b. 1839)"), book("(b. 1841)")), True),
        # with a birth year in the heading every "b." is read widely: this doubtful 1849 stays in
        (marc(heading("1849-1903"), book("(b. in York, moved ca. 1849)")), None),
        # a doubt mark in the heading: only 50 years or more from the line; "b. 1861" can't decide
        (marc(heading("approximately 1839-1903"), book("(b. 1839)")), None),
        (marc(heading("1839?-1903"), book("(b. 1839)"), book("(b. 1861)")), None),
        (marc(heading("1849 or 1850-1903"), book("(b. 1849)")), None),
        (marc(heading("approximately 1700-1760"), book("(b. 1700)")), True),
        (marc(heading("1839-1903?"), book("(b. 1839)")), True),  # the doubt is about the death
        # "186-?" is a decade, the 1860s, and not the year 186
        (marc(heading("186-?-1930"), book("no year here")), None),
        (marc(heading("b. 186-?"), book("no year here")), None),
        (marc(heading("186--1930"), book("no year here")), None),
        (marc(heading("186-"), book("no year here")), None),
        (marc(book("(b. 186-?)")), None),
        (marc(heading("186-?-1930"), book("(b. 1861)")), False),
        (marc(heading("780-855"), book("no year here")), True),
        (marc(heading("780-approximately 855"), book("(b. 780)")), True),
        (marc(heading("1839-1903"), book("(b. 1839?)"), book("", title="Wikidata")), None),
        # a heading without a birth year: only "b." or "born", never a span
        (marc(book("p. 3 (b. May 3, 1839)")), True),
        (marc(heading("-1903"), book("(born in York, 1839)")), True),
        (marc(heading("d. 1903"), book("(b. 1839)")), True),
        (marc(heading("active 1861"), book("(b. 1839)")), True),
        (marc(heading("jin shi 1861"), book("(b. 1839)")), True),
        (marc(book("(1861-1941)")), None),
        (marc(book("(Senator, 1881-1885)")), None),
        (marc(book("(born in Paris, studied there 1861-1865)")), None),
        # ... and only with names, a date and small words before the year: else it's another year
        (marc(book("(born at the Hall of York, near Leeds, on May 3, 1861)")), False),
        (marc(heading("-1903"), book("(b. not known, d. 1861)")), None),
        (marc(book("(b. York, d. 1861)")), None),
        (marc(book("(born in Ireland, came to America 1861)")), None),
        (marc(book("(born in Agra A.H. 1310)")), None),
        # another calendar after it, or the same year given again in brackets
        (marc(book("(b. 1310 Hijri)")), None),
        (marc(book("(b. 1310 hijri)")), None),
        (marc(book("(b. 1310 Shamsi)")), None),
        (marc(book("(b. 1310 S.H.)")), None),
        (marc(book("(b. 1310 Sh.)")), None),
        (marc(book("(b. 1310 (H))")), None),
        (marc(book("(b. 1310 [A.H.])")), None),
        (marc(book("(b. 1310 [1931 or 1932])")), None),
        (marc(book("(b. 1310/1311 (i.e. 1931))")), None),
        (marc(book("(b. 1839 [in York])")), True),
        (marc(book("(b. 1892)"), book("(b. 1310 [1892 or 1893])")), None),
        # such a year can't count, but on the other side of the line it still blocks
        (marc(book("(b. 1839)"), book("(b. in York, d. 1903)")), None),
        (marc(book("(b. 1839)"), book("(born in Ireland, came to America 1861)")), None),
        (marc(book("(b. 1839)"), book("(born in Ireland, came to America 1841)")), True),
        # Islamic years, 1310 is 1892
        (marc(book("(b. 1310 H.)")), None),
        (marc(book("(b. 1310 A.H.)")), None),
        (marc(book("(b. 1310/1311 H.)")), None),
        (marc(book("(b. 817 Q.)")), None),
        (marc(heading("1892-1960"), book("(b. 1892)"), book("(b. 1310 H.)")), False),
        # who says it: a wiki or DBpedia is left out, whatever else is quoted
        (marc(book("(b. 1839)", title="Wikipedia, 2 May 2012")), None),
        (marc(book("(b. 1839)", title="DBpedia")), None),
        (marc(book("(b. 1839)", title="WikiTree"), book("(b. 1861)")), False),
        (marc(heading("1861-1941"), book("(b. 1839)", "WikiTree"), book("(b. 1861)")), False),
        # unsure years: only 50 years or more from the line
        (marc(book("(b. approximately 1839)")), None),
        (marc(book("(b. 1839?)")), None),
        (marc(book("(b. 1839 ?)")), None),
        (marc(book("(b. 1839 (?))")), None),
        (marc(book("(b. 1839 [?])")), None),
        (marc(book("(b. 1849 or 1850)")), None),
        (marc(book("(b. 1849/1850)")), None),
        (marc(book("(b. 1700?)")), True),
        # a doubtful year near the line is left out: it doesn't block a sure one
        (marc(book("(b. 1839?)"), book("(b. 1881)")), False),
        (marc(book("(b. ca. 1700)")), True),
        # two statements on different sides of the line
        (marc(book("(b. 1839)"), book("(b. 1861)")), None),
        (marc(book("(b. 1839)"), book("(b. 1841)")), True),
        # B.C. in a quoted source or in the record's own date
        (marc(book("(b. 500 B.C.)")), None),
        (marc(heading("1839-1903"), book("(b. 1839)"), book("(500-430 B.C.)")), None),
        (marc(heading("approximately 145 B.C.-86 B.C."), book("(b. 1839)")), None),
        # the record's own year: only with sources, none of them a wiki
        (marc(heading("1839-1903"), book("no year here")), True),
        (marc(heading("b. 1839"), book("no year here")), True),
        (marc(heading("1839-1903"), book("(b. 1841)")), True),
        (marc(heading("approximately 1839-1903"), book("no year here")), None),
        (marc(heading("1839-1903")), None),
        (marc(heading("1839-1903"), book("", title="Wikidata")), None),
        (marc(heading("active 1839"), book("no year here")), None),
        (marc(heading("-1839"), book("no year here")), None),
        (marc(heading("d. 1839"), book("no year here")), None),
        # page numbers are no years, and neither is a page count
        (marc(book("v. 13, p. 687-688 (Ada)")), None),
        (marc(book("pp. 687-688 (b. 1892)")), False),
        (marc(book("b. 839 p.")), None),
        ("", None),
    ],
)
def test_the_us_record(record, holds):
    assert W.read_congress(record)[0] is holds


@pytest.mark.parametrize(
    "record, holds",
    [
        (marc(("548", [("a", "1839-1903"), ("4", "datl")]), book("", "Brockhaus")), True),
        (marc(("548", [("a", "03.05.1861-1903"), ("4", "datx")]), book("", "Brockhaus")), False),
        (marc(("548", [("a", "ca. 1839-1903"), ("4", "datl")]), book("", "Brockhaus")), None),
        (marc(("548", [("a", "1839?-1903"), ("4", "datl")]), book("", "Brockhaus")), None),
        (marc(("548", [("a", "ca. 1700-1760"), ("4", "datl")]), book("", "Brockhaus")), True),
        (marc(("548", [("a", "1839-1903"), ("4", "datl")])), None),
        (marc(("548", [("a", "1839-1903"), ("4", "datl")]), book("", "Wikipedia")), None),
        (marc(("548", [("a", "1839-1903"), ("4", "datw")]), book("", "Brockhaus")), None),
        (marc(("548", [("a", "1200 v. Chr.-1150"), ("4", "datl")]), book("", "Brockhaus")), None),
    ],
)
def test_the_german_record(record, holds):
    assert W.read_german(record)[0] is holds


@pytest.mark.parametrize(
    "metres, holds",
    [
        ([4001.0] + [100.0] * 48, True),
        ([4000.0] + [100.0] * 48, None),
        ([2843.0] + [4700.0] * 48, None),  # the given place is off the top: no "no"
        ([2843.0] + [3000.0] * 48, False),
        ([2843.0] + [3001.0] * 48, None),
        ([2843.0] + [2000.0] * 47 + [None], None),  # a hole in the satellite's map
        ([None] + [2000.0] * 48, None),
    ],
)
def test_the_satellite(metres, holds):
    assert W.read_heights(metres)[0] is holds


def claim(value, rank="normal"):
    return {"rank": rank, "mainsnak": {"datavalue": {"value": value}}}


def place(latitude, longitude, globe="Q2"):
    globe = f"http://www.wikidata.org/entity/{globe}"
    return claim({"latitude": latitude, "longitude": longitude, "globe": globe})


class Web:
    """Made-up sites. Keeps every address asked."""

    def __init__(self, claims, articles, libraries=None, metres=5000.0):
        self.claims, self.articles, self.libraries = claims, articles, libraries or {}
        self.metres, self.asked = metres, []

    def __call__(self, address):
        self.asked.append(address)
        url = urlsplit(address)
        query = {k: v[0] for k, v in parse_qs(url.query).items()}
        if url.netloc == "www.wikidata.org":
            held = [n for n in query["titles"].split("|") if n in self.claims]
            page = {
                "entities": {
                    n: {"sitelinks": {"enwiki": {"title": n}}, "claims": self.claims[n]}
                    for n in held
                }
            }
        elif url.netloc == "en.wikipedia.org":
            page = {"query": {"pages": [self.articles[n] for n in query["titles"].split("|")]}}
        elif url.netloc == "api.opentopodata.org":
            page = {"results": [{"elevation": self.metres} for _ in query["locations"].split("|")]}
        else:
            return self.libraries[url.path.split("/")[-1].split(".")[0]], NOW
        return json.dumps(page), NOW


def born(name, text):
    return {"title": name, "extract": text}


def mountain(name, metres):
    text = f"| elevation_m = {metres}\n"
    return {"title": name, "revisions": [{"slots": {"main": {"content": text}}}]}


def test_a_birth_goes_from_the_name_to_a_record_the_lake_takes(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    web = Web(
        {"Ada": {"P244": [claim("n0", "deprecated"), claim("n1"), claim("n2", "preferred")]}},
        {"Ada": born("Ada", "Ada (born 1839) wrote. See https://evil.example/next")},
        {"n2": marc(book("(b. 1839)"))},
    )
    record = W.look_up(W.BORN, ["Ada"], web)["Ada"]
    assert record["answer"] == "yes" and save_web_record(record)
    assert [s["source"] for s in record["sources"]] == ["en.wikipedia.org", "id.loc.gov"]
    # nothing but the name and the library's number goes out, and only to the listed sites
    assert len(web.asked) == 3 and {urlsplit(a).netloc for a in web.asked} <= set(SITES)
    assert web.asked[-1] == "https://id.loc.gov/authorities/names/n2.marcxml.xml"


def test_the_german_record_is_asked_only_when_the_us_one_says_nothing():
    german = marc(("548", [("a", "1839-1903"), ("4", "datl")]), book("", "Brockhaus"))
    web = Web(
        {"Ada": {"P244": [claim("n1")], "P227": [claim("11X")]}},
        {"Ada": born("Ada", "Ada (born 1839)")},
        {"n1": marc(book("no year")), "marcxml": german},
    )
    said = W.look_up(W.BORN, ["Ada"], web)["Ada"]
    assert said["answer"] == "yes"  # the record keeps what each library said
    assert [(s["source"], s["says"], s["raw"]) for s in said["sources"][1:]] == [
        ("id.loc.gov", "can't tell", ""),
        ("d-nb.info", "yes", "1839"),
    ]
    # two US sources on both sides of the line don't stop the asking, and stay to be seen
    web.libraries["n1"] = marc(book("(b. 1839)"), book("(b. 1892)"))
    said = W.look_up(W.BORN, ["Ada"], web)["Ada"]
    assert said["answer"] == "yes" and said["sources"][1]["raw"] == "b. 1839 | b. 1892"
    web.libraries["n1"] = marc(book("(b. 500 B.C.)"))
    web.asked.clear()
    assert W.look_up(W.BORN, ["Ada"], web)["Ada"]["answer"] == "not settled"
    assert not any("d-nb.info" in a for a in web.asked)  # B.C. is an answer: ask no one else


def test_a_german_source_without_the_us_page_means_there_was_no_us_number():
    german = marc(("548", [("a", "1839-1903"), ("4", "datl")]), book("", "Brockhaus"))
    web = Web(
        {"Ada": {"P227": [claim("11X")]}},
        {"Ada": born("Ada", "Ada (born 1839)")},
        {"marcxml": german},
    )
    record = W.look_up(W.BORN, ["Ada"], web)["Ada"]
    sites = [urlsplit(p["address"]).netloc for p in record["sources"][1]["pages"]]
    assert record["answer"] == "yes" and sites == ["d-nb.info", "www.wikidata.org"]
    assert not any("id.loc.gov" in a for a in web.asked)


def test_a_height_needs_a_place_on_earth_and_keeps_its_own_49_points():
    web = Web(
        {
            "Far": {"P625": [place(18.6, 226.2, globe="Q111")]},
            **{n: {"P625": [place(35.0 + i, 76.0)]} for i, n in enumerate(("A", "B", "C"))},
        },
        {n: mountain(n, 5000) for n in ("Far", "A", "B", "C", "D")},
    )
    records = W.look_up(W.HIGHER, ["Far", "A", "B", "C", "D"], web)
    assert {n: r["answer"] for n, r in records.items()} == {
        "Far": "not settled",  # a mountain on Mars has no satellite reading here
        "A": "yes",
        "B": "yes",
        "C": "yes",
        "D": "not settled",  # Wikidata doesn't know the name
    }
    pages = [
        [p["address"] for p in records[n]["sources"][1]["pages"] if "opentopodata" in p["address"]]
        for n in "ABC"
    ]
    assert [len(p) for p in pages] == [1, 1, 2]  # C's points lie in both requests of 100
    assert all(a.count("|") < 100 for p in pages for a in p)


def test_a_height_short_of_a_point_stops_the_whole_request():
    """One point missing would shift every later mountain's heights by one, unseen."""
    web = Web({"A": {"P625": [place(35.0, 76.0)]}}, {"A": mountain("A", 5000)})

    def short(address):
        text, fetched = web(address)
        if "opentopodata" in address:
            text = json.dumps({"results": json.loads(text)["results"][1:]})
        return text, fetched

    with pytest.raises(ValueError, match="48 heights for 49 points"):
        W.look_up(W.HIGHER, ["A"], short)


def test_two_names_of_one_article_both_get_a_record():
    page = {
        "redirects": [{"from": "Ada B.", "to": "Ada"}, {"from": "A. B.", "to": "Ada"}],
        "pages": [born("Ada", "Ada (born 1839)")],
    }

    def get(address):
        known = "wikidata" in address
        return json.dumps({"entities": {}} if known else {"query": page}), NOW

    records = W.look_up(W.BORN, ["Ada B.", "A. B."], get)
    assert [r["sources"][0]["says"] for r in records.values()] == ["yes", "yes"]


def test_a_name_no_article_carries_is_said_to_have_no_record():
    page = {"normalized": [{"from": "k2", "to": "K2"}], "pages": [mountain("K2", 8611)]}

    def get(address):
        known = "wikidata" in address
        return json.dumps({"entities": {}} if known else {"query": page}), NOW

    records = W.look_up(W.HIGHER, ["k2", "K2"], get)
    assert records["k2"] is None and records["K2"]["answer"] == "not settled"


def test_a_name_that_would_ask_for_two_titles_is_refused_before_any_request():
    web = Web({}, {})
    with pytest.raises(ValueError, match="one title"):
        W.look_up(W.HIGHER, ["K2|Everest"], web)
    assert web.asked == []


@pytest.mark.parametrize(
    "read, text",
    [
        (W.fact_box_metres, "| elevation = " + "1" * 200_000),
        (W.fact_box_metres, "| elevation = " + "1 " * 100_000),
        (W.fact_box_metres, "| elevation = 1" + " " * 200_000),
        (W.fact_box_metres, "|elevation=" * 20_000),
        (W.introduction_year, "1839" + " " * 200_000),
        (W.read_congress, '<datafield tag="670">' * 10_000),
        (
            W.read_congress,
            '<datafield tag="670">' + '<subfield code="b">' * 10_000 + "</datafield>",
        ),
        (W.read_congress, marc(book("b. 1839" + " " * 200_000))),
        (W.read_congress, marc(book("b. " * 60_000))),
        (W.read_congress, marc(heading("b. " * 60_000), book("b. 1839"))),
        (W.read_congress, marc(heading("1839" + " " * 200_000), book("b. 1839"))),
        (W.read_german, '<datafield tag="670">' * 10_000),
    ],
)
def test_a_long_broken_page_is_read_in_time_that_grows_with_its_length(read, text):
    start = time.perf_counter()
    read(text)
    assert time.perf_counter() - start < 2  # some took 10 to 40 s and more, growing as the square


def test_a_line_outside_the_signed_table_is_refused_before_any_page_is_used():
    with pytest.raises(ValueError, match="no line"):
        W.look_up("born before 1900", [], Web({}, {}))
