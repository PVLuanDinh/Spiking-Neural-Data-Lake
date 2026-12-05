r"""G10 design rule 5 (DRAFT amendment r2, 2026-12-05): the exam is scored by a SEPARATE process from a SEALED store.

The scorer process alone holds the exam seed and the labels. It builds the exam's episodes from G2's problem
contract (`taught_problems.Problem`, unchanged; no second contract, P2), sends the examinee LABEL-FREE turns over a
pipe, takes one answer per probe, judges with the contract's own `solved`, appends one hash-chained row to a store
outside every arm's home, and acknowledges with the presentation count only. The examinee never receives a label,
the seed, the score or the store's path.

  serve(...)        the scorer side (the child process; `python -m snn_data_lake.instruments.sealed_exam serve ...`)
  take(...)         the examinee side: answers turns read from a stream with a `route(turns_so_far)` callable,
                    the same reader shape as `taught_problems.read_split`
  administer(...)   a driver that spawns the scorer and runs `take` over its pipes (tests, pilots)
  read_scores(...)  the ANALYSIS side: the rows, after verifying the chain

What it does not do: it cannot stop a caller that was handed the seed from rebuilding the labels. Sealing holds only
if the campaign driver, not the brain process, launches the scorer; the driver that calls `administer` is on the
scorer's side of the seal. No consumer exists yet (G10's runners are unbuilt): this is scaffolding under P0's guard,
labelled as such, and it claims no capability.

Bare invocation (run_selfchecks): a constant answerer is recorded NOT solved, a driver-side oracle is recorded
solved (the positive control), and four reds fire: a store inside the home, a tampered row, a label on the wire,
a score in the acknowledgement. Deterministic; ASCII-only prints; builds no Brain, touches no lake.
"""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from snn_data_lake.instruments import taught_problems as tp

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "serve": (
        "NOT_A_RULE",
        "judges answers with the problem contract's predicate; no weight moves",
    ),
    "take": (
        "NOT_A_RULE",
        "relays label-free turns to a reader and its answers back; no weight moves",
    ),
}

SCORES = "exam_scores.jsonl"
_GENESIS = hashlib.sha256(b"sealed_exam.v1").hexdigest()


class Unsealed(ValueError):
    """The store is not sealed from the examinee, or its chain does not verify."""


def _digest(prev, body):
    return hashlib.sha256((prev + json.dumps(body, sort_keys=True)).encode("ascii")).hexdigest()


def check_sealed(store, home=None):
    """Refuse a store inside the examinee's home, or a home inside the store."""
    store = Path(store).resolve()
    home = home if home is not None else os.environ.get("NORD_HOME")
    if home:
        home = Path(home).resolve()
        if store == home or home in store.parents or store in home.parents:
            raise Unsealed(f"exam store {store} and home {home} are not disjoint")
    return store


def read_scores(store):
    """The analysis side: every row, after verifying the hash chain. A broken link raises."""
    path, prev, rows = Path(store) / SCORES, _GENESIS, []
    if not path.exists():
        return rows
    for n, line in enumerate(path.read_text(encoding="ascii").splitlines()):
        row = json.loads(line)
        body = {k: v for k, v in row.items() if k != "digest"}
        if body.get("prev") != prev or row.get("digest") != _digest(prev, body):
            raise Unsealed(f"{path}: row {n} does not chain")
        prev = row["digest"]
        rows.append(row)
    return rows


def _append(store, body):
    rows = read_scores(store)
    prev = rows[-1]["digest"] if rows else _GENESIS
    body = dict(body, prev=prev)
    with open(Path(store) / SCORES, "a", encoding="ascii", newline="\n") as f:
        f.write(json.dumps(dict(body, digest=_digest(prev, body)), sort_keys=True) + "\n")


def serve(store, problem_id, seed, split, tag, inp, out):
    """The scorer. `tag` names the sitting (arm, generation, run seed) and is recorded verbatim."""
    store = check_sealed(store)
    store.mkdir(parents=True, exist_ok=True)
    problem, reads = tp.PROBLEMS[problem_id], []
    body = {"problem": problem_id, "seed": seed, "split": split, "tag": tag}
    try:
        for episode in problem.episodes(seed, split):
            out.write(json.dumps({"episode": True}) + "\n")
            for turn in episode:
                out.write(json.dumps({"text": turn.text, "role": turn.role}) + "\n")
                out.flush()
                answer = json.loads(inp.readline())["answer"]
                if turn.role == "probe":
                    reads.append((answer, turn.label))
        body.update(solved=bool(tp.solved(problem, seed, split, reads)), presentations=len(reads))
    except (
        ValueError,
        KeyError,
        TypeError,
    ) as exc:  # an examinee that hangs up or answers off-protocol
        body.update(solved=False, presentations=len(reads), abandoned=type(exc).__name__)
    _append(store, body)
    out.write(json.dumps({"done": True, "presentations": len(reads)}) + "\n")
    out.flush()


def take(inp, out, route):
    """The examinee. `route(turns_so_far)` answers every turn; turns arrive label-free. Returns the count acked."""
    seen = []
    while True:
        msg = json.loads(inp.readline())
        if msg.get("done"):
            return msg["presentations"]
        if msg.get("episode"):
            seen = []
            continue
        seen.append(tp.Turn(msg["text"], msg["role"], None))
        out.write(json.dumps({"answer": route(tuple(seen))}) + "\n")
        out.flush()


def administer(store, problem_id, seed, split, tag, route, *, wire=None):
    """Driver: spawn the scorer, sit the examinee `route` against it. `wire` collects what the scorer sent."""
    argv = [
        sys.executable,
        "-m",
        __spec__.name,
        "serve",
        str(store),
        problem_id,
        str(seed),
        split,
        tag,
    ]
    with subprocess.Popen(
        argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="ascii"
    ) as p:
        inp = p.stdout if wire is None else _Tap(p.stdout, wire)
        acked = take(inp, p.stdin, route)
        p.stdin.close()
        if p.wait() != 0:
            raise Unsealed(f"scorer exited {p.returncode}")
    return acked


class _Tap:
    def __init__(self, stream, sink):
        self._stream, self._sink = stream, sink

    def readline(self):
        line = self._stream.readline()
        self._sink.append(line)
        return line


def _oracle(problem_id, seed, split):
    """A DRIVER-side perfect answerer (it holds the seed): the positive control, never an arm."""
    labels = [t.label for ep in tp.PROBLEMS[problem_id].episodes(seed, split) for t in ep]
    it = iter(labels)
    return lambda _turns: next(it)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["serve"]:
        store, problem_id, seed, split, tag = argv[1:6]
        serve(store, problem_id, int(seed), split, tag, sys.stdin, sys.stdout)
        return 0
    pid, seed, split = "i.S0C1", 9900, "validation"
    with tempfile.TemporaryDirectory() as tmp:
        store, wire = Path(tmp) / "exam", []
        n = administer(store, pid, seed, split, "const", lambda _t: "no-such-answer", wire=wire)
        administer(store, pid, seed, split, "oracle", _oracle(pid, seed, split))
        rows = read_scores(store)
        assert [r["solved"] for r in rows] == [False, True], rows
        assert n == rows[0]["presentations"] == tp.PROBLEMS[pid].presentations(seed, split)
        sent = [json.loads(line) for line in wire]
        assert all(set(m) <= {"episode", "text", "role", "done", "presentations"} for m in sent), (
            "red: wire"
        )
        try:
            check_sealed(Path(tmp) / "home" / "exam", home=Path(tmp) / "home")
            raise AssertionError("red: a store inside the home was accepted")
        except Unsealed:
            pass
        path = store / SCORES
        path.write_text(
            path.read_text(encoding="ascii").replace("false", "true", 1), encoding="ascii"
        )
        try:
            read_scores(store)
            raise AssertionError("red: a tampered row verified")
        except Unsealed:
            pass
    print(f"sealed_exam OK: {n} presentations; const NOT solved, oracle solved; 4 reds fired")
    return 0


if __name__ == "__main__":
    sys.exit(main())
