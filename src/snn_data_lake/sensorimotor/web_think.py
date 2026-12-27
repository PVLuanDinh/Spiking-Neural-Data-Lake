"""web_think -- the brain thinks with what it looked up: two web facts through a rule it has learned.

The rule sits in a group of neurons that hears two answers (readout.posed_problem, form pairs.v1). It was
learned from lessons. Here the two answers come from web records instead, by the group's HELD read: learning
is off in it, it writes no journal row and everything it touched is rolled back. So no lesson, weight or
label can hold a web fact. The group's own factory says which question feeds which part and which label
means yes.

What comes back is the stored answer with its mark: the sha256 of both web records. A fact that is missing,
unsettled, contradicted, withdrawn or closed by the owner gives no answer. A question that was never looked
up goes to the inbox, the brain's guess first.

Design: specs/022-unified-brain-arc/evidence/two-answers-group-DESIGN-1227.md.

NOT WIRED: nothing calls `work_out`, the caller has to name the problem and the two things, and turning the
lookup on in the living brain is the owner's own yes after its test.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.sensorimotor.web_think
"""

from snn_data_lake.readout.posed_problem import is_pairs
from snn_data_lake.readout.taught_problems import LABELS
from snn_data_lake.sensorimotor.web_inbox import ask, is_on
from snn_data_lake.sensorimotor.web_records import (
    LINES,
    WebRecordRefused,
    record_id,
    save_answer,
    standing,
)


def work_out(brain, problem, sentence, names):
    """The marked answer (web_records.save_answer) to `sentence`, which asks `problem`'s rule about the two
    `names`, in the parts' order. None: no answer now. Worked out anew at every call."""
    if not is_on():
        return None
    with brain._r2_lock:
        if brain._r2_fault is not None:  # stopped, maybe in the middle of a change
            return None
        actor = (brain._g9_actors or {}).get(problem)
        if actor is None or not is_pairs(actor.factory) or "web" not in actor.factory["composite"]:
            raise WebRecordRefused(f"{problem}: no group that takes web facts")
        if actor.reader.solved is None:
            raise WebRecordRefused(f"{problem}: its rule isn't learned yet")
        parts, web = actor.factory["composite"]["parts"], actor.factory["composite"]["web"]
        if not set(web["lines"]) <= set(LINES):
            raise WebRecordRefused(f"{problem}: a question that isn't in the signed table")
        questions, now = list(zip(names, web["lines"], strict=True)), standing()
        for name, line in questions:
            if (name, line) not in now:
                ask(name, line, "don't know")  # it has no recipe of its own for these lines
        records = [now.get(question) for question in questions]
        if not all(records):
            return None
        (no,) = set(LABELS) - {web["yes"]}
        label = {"yes": web["yes"], "no": no}
        said = actor.read_held(
            [[sentence, "probe", None]], parts=[label[r["answer"]] for r in records]
        )
        if said not in LABELS:
            return None
        heard = [
            {"part": p, "name": n, "line": q, "says": r["answer"], "record": record_id(r)}
            for p, (n, q), r in zip(parts, questions, records, strict=True)
        ]
        answer = "yes" if said == web["yes"] else "no"
        return save_answer(problem, sentence, heard, web["yes"], answer, actor.held_digest())


def main():
    from contextlib import nullcontext
    from types import SimpleNamespace

    from snn_data_lake.readout.posed_problem import COMPOSITE_PAIRS
    from snn_data_lake.sensorimotor.web_inbox import folder
    from snn_data_lake.sensorimotor.web_records import (
        make_web_record,
        open_answers,
        save_web_record,
        withdraw,
    )
    from snn_data_lake.substrate import home as _home

    line, no, yes = "higher than 4,000 m", *LABELS
    web = {"lines": [line, line], "yes": yes}
    stand_in = SimpleNamespace(  # says yes when its two answers differ
        factory={"composite": {"parts": ["a", "b"], "form": COMPOSITE_PAIRS, "web": web}},
        reader=SimpleNamespace(solved="yes"),
        read_held=lambda turns, parts: yes if parts[0] != parts[1] else no,
        held_digest=lambda: "0" * 64,
    )
    brain = SimpleNamespace(_g9_actors={"rule": stand_in}, _r2_lock=nullcontext(), _r2_fault=None)

    def source(site, says, address, licence):
        page = {"address": address, "fetched": "2026-12-27T08:19:00Z", "licence": licence}
        return {"source": site, "says": says, "raw": "m", "pages": [page | {"sha256": "0" * 64}]}

    def settled(name, says):
        wiki = "https://en.wikipedia.org/w/api.php"
        aster = "https://api.opentopodata.org/v1/aster30m?locations=1,1"
        sources = [
            source("en.wikipedia.org", says, wiki, "cc-by-sa-4.0"),
            source("api.opentopodata.org", says, aster, "lpdaac-aster-gdem-v3"),
        ]
        return make_web_record(name, line, sources)

    with _home.throwaway_home():
        for record in (settled("K2", "yes"), settled("Ben Nevis", "no")):
            save_web_record(record)
        assert work_out(brain, "rule", "?", ["K2", "Ben Nevis"]) is None, "off is the default"
        (folder() / "ON").touch()
        got = work_out(brain, "rule", "?", ["K2", "Ben Nevis"])
        assert got["answer"] == "yes" and open_answers() == []
        withdraw(got["heard"][0]["record"], "self-check")
        assert open_answers() == [got] and work_out(brain, "rule", "?", ["K2", "K2"]) is None
    print(
        "self-check OK: off by default, two web facts give one marked answer, and taking one back"
    )
    print("opens it again. The group here is a stand-in, and nothing calls this yet.")


if __name__ == "__main__":
    main()
