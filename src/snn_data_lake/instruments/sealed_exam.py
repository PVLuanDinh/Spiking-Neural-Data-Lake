r"""G10 design rule 5 (DRAFT amendment, 2026-12-05): the exam is scored by a SEPARATE process from a SEALED store.

THREE processes (reviewers A+B, 2026-12-05). The DRIVER (`administer`) spawns the SCORER and the EXAMINEE and relays
lines between their pipes; the examinee (the brain) is reached only by pipes and is handed nothing else. The scorer
alone holds the labels of the held-out read. The seed reaches the scorer as the first line on its stdin, never on a
command line. A sitting is G2's problem contract (`taught_problems.Problem`, unchanged; no second contract, P2):

  repeat: one TEACH epoch (labels on the wire: teaching is what a learner is given), then one label-free read of
  the split with a fresh read index, judged with the contract's own `solved`. The sitting is SOLVED when the
  contract's `solves_stably` holds (solved at each of the last `STABLE` epoch-end reads; a first solved read alone
  would be a first-passage test that favours noisy settings, reviewer A) AND one confirming read of the `future`
  split is solved. It stops there, or when the next epoch would pass the presentation cap.

The COST is counted by the scorer itself: `presentations` = taught presentations when the stable run of solved
reads began (G10's primary cost, reviewers' round 2). The examinee cannot write that counter. The scorer stops at a
presentation `cap`; that is a backstop, NOT G10's compute budget B. Ticks the examinee reports ride along as
`reported_ticks`, UNSEALED, for a cross-check only. G10's tick budget B is enforced by harness code in the
brain's process; when it stops, `take` tells the scorer and the row is closed `budget_spent`, censored.
The scorer appends an "opened" row before the first turn and a "closed" row at the end, both
hash-chained, in a store disjoint from the arm's home (the home is passed explicitly; an absent home is refused).
The first sitting counts: a repeat (tag, problem, seed, split) is refused. The driver gets a receipt (row count,
head digest) to record in the campaign record; `read_scores(store, receipt)` refuses a dropped tail.

  serve(...)        the scorer side (`python -m snn_data_lake.instruments.sealed_exam serve STORE HOME`)
  take(...)         the examinee side: `teach(turns)` on teach turns, `route(turns)` on read turns
  administer(...)   the driver: spawns both, relays, returns (taught presentations acked, receipt); the receipt
                    also carries the examinee's CPU seconds at its first turn (boot) and at the end, and its
                    live child-process count, as the driver measured them (the compute guard)
  read_scores(...)  the ANALYSIS side: the rows, after verifying the chain (and the receipt when given)

Limits, stated. (1) The seal is that the examinee is never TOLD the store's path or the seed; nothing here stops a
process that goes looking on the same machine. (2) ONE scorer per store at a time: two scorers appending to one
store break the chain, so a run uses its own store and its driver sits arms one after another. (3) The positive
control is a rote memoriser, so this exam measures how FAST a problem is learned, not generalisation; licensed
sentences stay inside that. (4) A killed scorer leaves an "opened" row with no "closed" row: `void_sittings` lists
them, and each voids that seed for every arm. (5) The stop itself tells the examinee it was solved, and the examinee is taught during the
sitting; so the campaign must sit the exam on a COPY of the arm's home that is discarded afterwards (proposed to the
reviewers, not yet ruled), or the exam leaks into the arm. It does not measure compute: `reported_ticks` is the
examinee's word. No consumer exists yet (G10's runners are unbuilt): scaffolding under P0's guard, no capability
claimed.

Bare invocation (run_selfchecks): a rote examinee (a separate process that only memorises what it is taught) is
recorded solved, its stable run starting at the first epoch (the positive control), a constant answerer is censored at the cap, and the reds fire:
store inside the home, home absent, tampered row, dropped tail, repeat sitting, a label on a read turn.
Deterministic; ASCII-only prints; builds no Brain, touches no lake.
"""

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from snn_data_lake.readout import problem_generator_pure as pg
from snn_data_lake.readout import taught_problems as tp

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "serve": (
        "NOT_A_RULE",
        "judges answers with the problem contract's predicate; no weight moves",
    ),
    "take": (
        "NOT_A_RULE",
        "relays turns to the caller's teach and route callables; moves no weight itself",
    ),
}

SCORES = "exam_scores.jsonl"
_GENESIS = hashlib.sha256(b"sealed_exam.v2").hexdigest()
_KEY = ("tag", "problem", "seed", "split")


class _Spent(Exception):
    """The examinee reported that its tick budget B ran out: the sitting ends censored."""


class Unsealed(ValueError):
    """The store is not sealed from the examinee, a sitting is repeated, or the chain does not verify."""


def _digest(prev, body):
    return hashlib.sha256((prev + json.dumps(body, sort_keys=True)).encode("ascii")).hexdigest()


def check_sealed(store, homes):
    """Refuse no home, or a store that is inside (or contains) any of the examinee's homes. `homes` is one
    path or several: the arm's home AND the discarded copy the sitting runs on."""
    homes = [homes] if isinstance(homes, (str, Path)) else list(homes or ())
    if not homes or not all(homes):
        raise Unsealed("the examinee's home must be passed explicitly")
    store = Path(store).resolve()
    for home in (Path(h).resolve() for h in homes):
        if store == home or home in store.parents or store in home.parents:
            raise Unsealed(f"exam store {store} and home {home} are not disjoint")
    return store


def read_scores(store, receipt=None):
    """The analysis side: every row, after verifying the hash chain; with a driver `receipt`, also that
    no tail was dropped. A broken link or a mismatch raises."""
    path, prev, rows = Path(store) / SCORES, _GENESIS, []
    lines = path.read_text(encoding="ascii").splitlines() if path.exists() else []
    for n, line in enumerate(lines):
        row = json.loads(line)
        body = {k: v for k, v in row.items() if k != "digest"}
        if body.get("prev") != prev or row.get("digest") != _digest(prev, body):
            raise Unsealed(f"{path}: row {n} does not chain")
        prev = row["digest"]
        rows.append(row)
    if receipt is not None:
        n = receipt["rows"]
        if len(rows) < n or (rows[n - 1]["digest"] if n else _GENESIS) != receipt["head"]:
            raise Unsealed(f"{path}: does not match the receipt {receipt}")
    return rows


def void_sittings(rows):
    """Sittings with an "opened" row and no "closed" row: the scorer was killed. Each makes its (problem,
    seed) VOID for every arm; it is counted and never retaken."""
    closed = {tuple(r[k] for k in _KEY) for r in rows if r["kind"] == "closed"}
    return [r for r in rows if r["kind"] == "opened" and tuple(r[k] for k in _KEY) not in closed]


def receipt(store):
    """What the driver records OUTSIDE the store after a sitting: the row count and the head digest."""
    rows = read_scores(store)
    return {"rows": len(rows), "head": rows[-1]["digest"] if rows else _GENESIS}


def _append(store, body):
    rows = read_scores(store)
    prev = rows[-1]["digest"] if rows else _GENESIS
    body = dict(body, prev=prev)
    with open(Path(store) / SCORES, "a", encoding="ascii", newline="\n") as f:
        f.write(json.dumps(dict(body, digest=_digest(prev, body)), sort_keys=True) + "\n")


def serve(store, home, inp, out):
    """The scorer. The job (tag, problem, seed, split, cap) is the first line on `inp`; `tag` names the
    sitting (arm, generation, run seed) and is recorded verbatim. `home`: one path or several."""
    store = check_sealed(store, home)
    store.mkdir(parents=True, exist_ok=True)
    job = json.loads(inp.readline())
    key = {k: job[k] for k in _KEY}
    if any(all(r[k] == key[k] for k in _KEY) for r in read_scores(store)):
        raise Unsealed(f"repeat sitting {key}: the first sitting counts")
    try:  # one world per store, registered problems never beside generated ones, no testbed-only family
        pg.scoreable(key["problem"])
        pg.same_home([r["problem"] for r in read_scores(store)], key["problem"])
    except pg.Refused as exc:
        raise Unsealed(str(exc)) from exc
    problem, seed, split = pg.resolve(key["problem"]), key["seed"], key["split"]
    hx = key["problem"] == tp.HX_ID
    if hx:  # G10 X1 B2: the rule is drawn HERE, held only in the scorer's copy (design sec 12 A-1, 13 B-2)
        from snn_data_lake.instruments import hx_exam

        replaces, rows = job.get("replaces"), read_scores(store)
        hx_rows = [r for r in rows if r["problem"] == tp.HX_ID]
        opened = [r for r in hx_rows if r["kind"] == "opened"]
        # one reserve per replaced read seed, one replaced read seed per reserve (across tags)
        if replaces is not None and any(
            r.get("replaces") == replaces and r["seed"] != seed for r in opened
        ):
            raise Unsealed(f"read seed {replaces} is already replaced")
        if any(r["seed"] == seed and r.get("replaces") != replaces for r in opened):
            raise Unsealed(f"seed {seed} was already sat with another replaces=")
        try:
            rule, source = hx_exam.rule_for(seed, replaces)
        except ValueError as exc:
            raise Unsealed(str(exc)) from exc
        if source == "counted" and not hx_exam.tshuf_screen(seed, rule):
            raise Unsealed(
                f"read seed {seed} is screened out under {rule}: NOT READ, sit a reserve"
            )
        if (
            source == "reserve"
        ):  # sec 12 A-3: only a seed NOT READ for a scorer-recorded reason is replaced
            ruled_out = not hx_exam.tshuf_screen(replaces, rule)
            hung_up = any(  # abandoned, or NOT READ on its parts' pre-read (sec 5 amendment)
                r["seed"] == replaces
                and r["kind"] == "closed"
                and r.get("rule_source") == "counted"
                and (r.get("abandoned") or r.get("not_read") == "parts_pre_unsolved")
                for r in hx_rows
            )
            if not (ruled_out or hung_up):
                raise Unsealed(
                    f"read seed {replaces} is read: a reserve replaces only a screened-out, "
                    "abandoned or parts-pre-unsolved read seed"
                )
            if not hx_exam.tshuf_screen(seed, rule):
                raise Unsealed(f"reserve seed {seed} is screened out under {rule}")
            # B5 pinned reserve order: the replaced read seed and the reserve due next (a pairing
            # already opened under another tag sits again)
            if not any(r["seed"] == seed and r.get("replaces") == replaces for r in opened):
                due = hx_exam.reserve_due(hx_rows)
                if due != (replaces, seed):
                    raise Unsealed(
                        f"reserve {seed} for {replaces} is out of the pinned order: due {due}"
                    )
        problem = hx_exam.scorer_problem(rule)
    if job["cap"] < tp.STABLE * len(problem.items(seed, "teach")):
        raise Unsealed(
            f"cap {job['cap']} is below the stable run's length: no sitting could be solved"
        )
    opened = dict(key, kind="opened", cap=job["cap"])
    if hx:
        opened.update(rule=rule, rule_source=source, replaces=job.get("replaces"))
    _append(store, opened)
    count = {"taught": 0, "ticks": 0}

    def parts_of(item):  # the wire extension (sec 11 B-H1): each part's label-free episode with Q's
        return [
            [[t.text, t.role] for t in tp.part_episode(part, x)]
            for part, x in problem.part_items(item)
        ]

    def ask(turn, phase, parts=None, arm=None, part=None):
        msg = {"text": turn.text, "role": turn.role, "phase": phase}
        if phase == "teach" and turn.label is not None:
            msg["label"] = turn.label
        if parts is not None:
            msg["parts"] = parts
        if arm is not None:
            msg["arm"] = arm
        if part is not None:
            msg["part"] = part
        out.write(json.dumps(msg) + "\n")
        out.flush()
        reply = json.loads(inp.readline())
        count["ticks"] += int(reply.get("ticks", 0))
        if reply.get("spent"):
            raise _Spent
        return reply["answer"]

    def read(which, read_index, arm="INTACT", by_pair=None):
        reads = []
        episodes = problem.episodes(seed, which, read_index=read_index)
        items = problem.items_in_order(seed, which) if hx else [None] * len(episodes)
        sent = hx_exam.tshuf_order(problem, seed)[1] if arm == "TSHUF" else {}
        for item, episode in zip(items, episodes, strict=True):
            out.write(json.dumps({"episode": True}) + "\n")
            for turn in episode:
                parts = parts_of(sent.get(item, item)) if hx and turn.role == "probe" else None
                # the examinee is told an arm only when it must act on it; TSHUF is scorer-side delivery
                told = arm if arm in ("NEUTER", "RESET", "CONST") else None
                answer = ask(turn, "read", parts, told)
                if turn.role == "probe":
                    reads.append((answer, turn.label))
                    if by_pair is not None:
                        by_pair.setdefault(repr(item), answer)
        return tp.solved(problem, seed, which, reads)

    def part_reads():
        """G10 X1 B4 (design sec 5, G3's R-PART-CHANGE form): each part read cold and label-free on its OWN
        validation split; its labels stay here. -> {part: solved}. Differs from G3's alpha-route form
        (brain.py R-PART-CHANGE composite held check, ~7408: per-probe ANSWER change on the first
        teach epoch vs a solve baseline): one all-correct verdict per part, so a wrong -> other-wrong
        change is not caught (sec 5's text); ii.* splits hold the same 4 items, so validation ==
        held-out at X1."""
        solved = {}
        for part in tp.CQ_PARTS:
            own, reads = tp.PROBLEMS[part], []
            for episode in own.episodes(seed, "validation"):
                out.write(json.dumps({"episode": True}) + "\n")
                for turn in episode:
                    answer = ask(turn, "read", part=part)
                    if turn.role == "probe":
                        reads.append((answer, turn.label))
            solved[part] = tp.solved(own, seed, "validation", reads)
        return solved

    body, ends, taught_at = dict(key, kind="closed", solved=False), [], []
    try:
        pre_unsolved = []
        if hx:  # B4: before Q's teach
            body["part_reads"] = {"pre": part_reads()}
            # sec 5 amendment (PR 106 852d39c27): a part unsolved on its pre-read is a precondition
            # failure: the sitting ends before Q's first teach and the seed is NOT READ
            pre_unsolved = [p for p in tp.CQ_PARTS if not body["part_reads"]["pre"][p]]
            if pre_unsolved:
                body.update(not_read="parts_pre_unsolved", parts_pre_unsolved=pre_unsolved)
        epochs = () if pre_unsolved else problem.teach_epochs(seed, job["cap"])
        for k, epoch in enumerate(epochs):
            if count["taught"] + len(epoch) > job["cap"]:
                break
            items = problem.items_in_order(seed, "teach", k + 1)[-len(epoch) :] if hx else None
            for j, episode in enumerate(epoch):
                out.write(json.dumps({"episode": True}) + "\n")
                for turn in episode:
                    parts = parts_of(items[j]) if hx and turn.role == "probe" else None
                    ask(turn, "teach", parts)
                count["taught"] += 1
            ends.append(read(split, k))  # a fresh read index each epoch
            taught_at.append(count["taught"])
            if tp.solves_stably(ends):  # the contract's rule, not a first passage
                if hx:  # the held-out reads follow the loop, stable or not (sec 4.4)
                    break
                # INTENDED: a failed confirming read ENDS the sitting, unsolved, censored at the cap
                body["confirmed"] = read("future", 0)
                body["solved"] = body["confirmed"]
                break
        if (
            hx and pre_unsolved
        ):  # NOT READ: no Q teach, no held-out read; the release is still asked
            try:
                out.write(json.dumps({"diagnostics": True}) + "\n")
                out.flush()
                body["examinee_reported"] = json.loads(inp.readline())
            except (ValueError, OSError) as exc:
                body["examinee_reported_error"] = type(exc).__name__
        elif hx:  # sec 12 B-1: ONE taught Q, then the held-out set under every arm; INTACT confirms
            arms = {}
            for arm in hx_exam.ARMS:
                pairs = {}
                arms[arm] = {"solved": read("future", 0, arm, pairs), "by_pair": pairs}
            body.update(
                arms=arms, stable=tp.solves_stably(ends), confirmed=arms["INTACT"]["solved"]
            )
            # B4: after the held-out reads; a part solved before and unsolved after = task FAIL + P4b red
            body["part_reads"]["post"] = post = part_reads()
            pre = body["part_reads"]["pre"]
            body["p4b_red"] = [p for p in tp.CQ_PARTS if pre[p] and not post[p]]
            body["solved"] = body["stable"] and body["confirmed"] and not body["p4b_red"]
            try:  # UNSEALED (sec 12 B-1): a bad reply is recorded, never changes the scored verdict
                out.write(json.dumps({"diagnostics": True}) + "\n")
                out.flush()
                body["examinee_reported"] = json.loads(inp.readline())
            except (ValueError, OSError) as exc:
                body["examinee_reported_error"] = type(exc).__name__
    except _Spent:  # the brain-side harness stopped at B: unsolved, censored, not abandoned
        body.update(solved=False, budget_spent=True)
    except (ValueError, KeyError, TypeError) as exc:  # the examinee hung up or went off-protocol
        body.update(solved=False, abandoned=type(exc).__name__)
    # the cost: presentations taught when the stable run of solved reads BEGAN
    # an unsolved sitting is censored at the scorer's FIXED cap, so no arm's score depends on another's
    onset = taught_at[len(ends) - tp.STABLE] if body["solved"] else job["cap"]
    if hx:
        body.update(rule=rule, rule_source=source)
    body.update(
        presentations=onset,
        taught=count["taught"],
        censored=None
        if body.get("not_read")
        else not body["solved"],  # NOT READ is no censored FAIL
        reported_ticks=count["ticks"],
    )
    _append(store, body)
    out.write(json.dumps({"done": True, "presentations": count["taught"]}) + "\n")
    out.flush()


def take(inp, out, route, teach=None, ticks=None, stop=(), diagnostics=None):
    """The examinee. `teach(turns_so_far)` sees teach turns (labels attached), `route(turns_so_far)` answers
    read turns (label-free); `ticks()` may report ticks spent since its last call. If either callable raises
    an exception of a type in `stop` (the harness's budget-spent error), the scorer is told the budget is
    spent and closes the sitting censored. Returns the count acked. A compose sitting (G10 X1) also sends
    `parts=` (each part's label-free episode) and on some reads `arm=`, passed as keywords, and before
    and after Q its parts' own reads with `part=` (B4: answer as that part, cold); at its end the
    scorer asks for `diagnostics()` (a dict, recorded unsealed)."""
    seen = []
    while True:
        line = inp.readline()
        if not line:  # the driver hung up (a refused sitting)
            return None
        msg = json.loads(line)
        if msg.get("done"):
            return msg["presentations"]
        if msg.get("episode"):
            seen = []
            continue
        if msg.get("diagnostics"):
            out.write(json.dumps(diagnostics() if diagnostics else {}) + "\n")
            out.flush()
            continue
        seen.append(tp.Turn(msg["text"], msg["role"], msg.get("label")))
        kw = {k: msg[k] for k in ("parts", "arm", "part") if k in msg}
        try:
            if msg["phase"] == "teach":
                reply = {"answer": teach(tuple(seen), **kw) if teach else None}
            else:
                reply = {"answer": route(tuple(seen), **kw)}
        except stop:
            reply = {"answer": None, "spent": True}
        if ticks:
            reply["ticks"] = ticks()
        out.write(json.dumps(reply) + "\n")
        out.flush()


def _spawn(argv, stderr=None):
    return subprocess.Popen(
        argv,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=stderr,
        text=True,
        encoding="ascii",
    )


def administer(store, home, job, examinee_argv, *, transcript=None, raw=None):
    """The driver: spawn the scorer and the examinee, relay between them. `transcript` collects every line
    the examinee was sent. Returns (taught presentations acked, receipt). Given a dict `raw`, the
    examinee's stderr goes to a temporary file (not a pipe, which could fill and stall the relay) and
    `raw` receives {"returncode", "stderr"} after the examinee exits. 2026-12-15: `raw` added for the
    engine's `keep`, whose `sit` must return the examinee's raw (returncode, stdout, stderr) since
    e99b80a6f (C+D)."""
    check_sealed(store, home)
    homes = [home] if isinstance(home, (str, Path)) else list(home)
    scorer = _spawn([sys.executable, "-m", __spec__.name, "serve", str(store), *map(str, homes)])
    err = None if raw is None else tempfile.TemporaryFile("w+", encoding="ascii", errors="replace")
    examinee = _spawn(list(examinee_argv), stderr=err)
    with scorer, examinee:
        scorer.stdin.write(json.dumps(job) + "\n")
        scorer.stdin.flush()
        acked = cpu = boot = kids = None
        while line := scorer.stdout.readline():
            if transcript is not None:
                transcript.append(line)
            msg = json.loads(line)
            reply = ""
            if (
                "text" in msg and boot is None
            ):  # the first turn: CPU so far is boot on the lake copy
                boot, _ = _cpu_seconds(examinee.pid)
            if msg.get("done"):  # the examinee still waits for this line: read its CPU now
                cpu, kids = _cpu_seconds(examinee.pid)
            answered = "text" in msg or msg.get(
                "diagnostics"
            )  # G10 X1: diagnostics get a reply too
            try:
                examinee.stdin.write(line)
                examinee.stdin.flush()
                if answered:
                    reply = examinee.stdout.readline()
            except OSError:  # the examinee is gone: the scorer records the sitting abandoned
                pass
            if msg.get("done"):
                acked = msg["presentations"]
                break
            if answered:
                scorer.stdin.write(reply if reply.endswith("\n") else "\n")
                scorer.stdin.flush()
        for p in (scorer, examinee):
            try:
                p.stdin.close()
            except OSError:
                pass
        if scorer.wait() != 0:
            raise Unsealed(f"scorer exited {scorer.returncode}")
    if err is not None:
        with err:
            err.seek(0)
            raw.update(returncode=examinee.returncode, stderr=err.read())
    return acked, dict(
        receipt(store), examinee_cpu_s=cpu, examinee_boot_cpu_s=boot, examinee_children=kids
    )


def _cpu_seconds(pid):
    """(user + system CPU seconds, live child-process count) of the examinee, read by the DRIVER (the
    compute guard's reading; works on Windows and POSIX). Children's CPU is NOT counted, so the count is
    returned: a sitting with any child at its end is flagged (the tree has a growth backend that runs in a
    child process; a G10 arm must grow in-process). (None, None) if the examinee is gone."""
    import psutil

    try:
        proc = _past_launcher(psutil.Process(pid))
        t = proc.cpu_times()
        return t.user + t.system, len(proc.children(recursive=True))
    except psutil.Error:
        return None, None


def _past_launcher(proc):
    """The examinee itself: a Windows venv's python.exe is a launcher that runs the base interpreter
    as its one child with the same arguments, so the launcher shows ~0 CPU and one child (PC battery
    2026-12-14). That hop is followed; any other child is the examinee's own and is counted."""
    kids = proc.children()
    if len(kids) == 1 and kids[0].cmdline()[1:] == proc.cmdline()[1:]:
        return kids[0]
    return proc


_HELD = []  # the forker fixture's child, kept alive for the whole sitting


def _examinee(kind):
    """Fixture examinees, each its own process. `rote` memorises (episode texts -> label) from teaching;
    `const` answers one string; `quit` hangs up; `forker` is rote with a live child process; `fadeN` is
    rote for its first N probe answers, then wrong; `spendN` is rote whose budget ends after N taught items."""
    if kind == "quit":
        return 0
    if kind == "forker":  # red: an examinee that holds a child process through the sitting
        # held in _HELD: CPython drops an unreferenced Popen on Windows (subprocess._active is None
        # there), its stdin pipe closes and the child exits at once (PC battery 2026-12-14: 0 children)
        _HELD.append(
            subprocess.Popen(
                [sys.executable, "-c", "import sys; sys.stdin.read()"], stdin=subprocess.PIPE
            )
        )
    if kind == "cellhx":
        return _cell_examinee()
    fade = int(kind[4:]) if kind.startswith("fade") else None
    spend = int(kind[5:]) if kind.startswith("spend") else None
    rote, answered, memory = kind != "const", [0], {}

    def key(turns, parts):  # rotehx (G10 X1 C-1): keyed on the cue AND both parts' texts
        return tuple(t.text for t in turns) + tuple(t for p in parts or () for t, _r in p)

    def teach(turns, parts=None):
        if spend is not None and len(memory) >= spend:
            raise OverflowError("fixture budget spent")
        if turns[-1].label is not None:
            memory[key(turns, parts)] = turns[-1].label

    def route(turns, parts=None, arm=None, part=None):
        if part is not None:  # an hx part read: planted parts (sec 5 amendment: else NOT READ)
            return _planted_part(part, turns[-1].text)
        answered[0] += turns[-1].role == "probe"
        if not rote or (fade is not None and answered[0] > fade):
            return "x"
        return memory.get(key(turns, parts), "no-such-answer")

    take(sys.stdin, sys.stdout, route, teach, stop=(OverflowError,))
    return 0


def _planted_part(part, text):
    """A planted X1 part's cold answer: its own label of the item its text names."""
    from snn_data_lake.readout import inseparable_problem as im

    x = {im.TEXTS[u]: u for u in im.UV}[text]
    return im.label_xor(*x) if part == "ii.xor" else im.label_twin(*x)


def _cell_examinee():
    """G10 X1's learner-free positive control: planted parts (each part's text answers its own label) and a
    Q that learns cell -> label from the taught demos. It acts on the arms the way a composing brain should:
    NEUTER and CONST deliver nothing (answers GREET), RESET forgets the table (answers GREET)."""
    from snn_data_lake.readout import inseparable_problem as im

    texts = {im.TEXTS[x]: x for x in im.UV}
    table = {}

    def cell(parts):
        (x,), (t,) = ([texts[text] for text, _r in p] for p in parts)
        return (im.label_xor(*x), im.label_twin(*t))

    def teach(turns, parts=None):
        if parts and turns[-1].label is not None:
            table[cell(parts)] = turns[-1].label

    def route(turns, parts=None, arm=None, part=None):
        if part is not None:  # B4: a planted part answers its own label by text
            return _planted_part(part, turns[-1].text)
        if not parts or arm in ("NEUTER", "CONST", "RESET"):
            return tp.GREET
        return table.get(cell(parts), tp.GREET)

    take(sys.stdin, sys.stdout, route, teach, diagnostics=lambda: {"cells": len(table)})
    return 0


def _fixture(kind):
    return [sys.executable, "-m", __spec__.name, "examinee", kind]


def _refused(fn, what):
    try:
        fn()
    except Unsealed:
        return
    raise AssertionError(f"red: {what}")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["serve"]:
        try:
            serve(argv[1], argv[2:], sys.stdin, sys.stdout)
        except Unsealed as exc:
            print(f"sealed_exam REFUSED: {exc}", file=sys.stderr)
            return 2
        return 0
    if argv[:1] == ["examinee"]:
        return _examinee(argv[1])
    pid, seed, split = "i.S0C1", 9900, "validation"
    epoch = len(tp.PROBLEMS[pid].items(seed, "teach"))
    with tempfile.TemporaryDirectory() as tmp:
        store, home, transcript = Path(tmp) / "exam", Path(tmp) / "home", []
        job = {"tag": "rote", "problem": pid, "seed": seed, "split": split, "cap": 12 * epoch}
        n, first = administer(store, home, job, _fixture("rote"), transcript=transcript)
        administer(store, home, dict(job, tag="const"), _fixture("const"))
        closed = [r for r in read_scores(store) if r["kind"] == "closed"]
        got = [(r["solved"], r["presentations"], r["taught"]) for r in closed]
        stable = tp.STABLE * epoch
        assert got == [(True, epoch, stable), (False, 12 * epoch, 12 * epoch)], closed
        assert n == stable and closed[0]["confirmed"] and closed[1]["censored"]
        assert not void_sittings(read_scores(store))
        sent = [json.loads(line) for line in transcript]
        assert not any("label" in m for m in sent if m.get("phase") == "read"), "red: wire"
        _refused(lambda: check_sealed(home / "exam", home), "a store inside the home was accepted")
        _refused(lambda: check_sealed(store, None), "an absent home was accepted")
        _refused(
            lambda: administer(store, home, job, _fixture("rote")), "a repeat sitting was served"
        )
        end = receipt(store)
        path = store / SCORES
        text = path.read_text(encoding="ascii")
        path.write_text("".join(text.splitlines(True)[:-1]), encoding="ascii")
        _refused(lambda: read_scores(store, end), "a dropped tail verified")
        assert read_scores(store, first)  # an earlier receipt still holds on the longer chain
        path.write_text(text.replace("true", "false", 1), encoding="ascii")
        _refused(lambda: read_scores(store), "a tampered row verified")
    print(
        f"sealed_exam OK: rote stable from {epoch} taught; const censored at {12 * epoch}; 5 reds fired"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
