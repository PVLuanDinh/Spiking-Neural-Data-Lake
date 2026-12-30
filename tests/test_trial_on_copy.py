"""Decision 2's trial-on-copy guard (P9e design r1 sections 1 and 8): reds G-R2 (planted
out-of-scope loss refused and journaled; an in-scope-only move applies), G-R5 (the live target
never moves) and the retry key, on a constructed carrier."""

import copy

import pytest

from snn_data_lake.growth import feed_readout as fr


class _Ledger:
    def __init__(self):
        self.rows = []

    def events(self):
        return list(self.rows)

    def record_event(self, row):
        self.rows.append(copy.deepcopy(row))


class _Reader:
    def __init__(self, pid, mark=0):
        self.problem_id, self.state_mark, self.solved = pid, mark, True


def _read(target, left):
    return {p: list(v) for p, v in target["answers"].items()}


def _flip(*items):
    def stage(trial):
        for p, i in items:
            trial["answers"][p][i] = not trial["answers"][p][i]
        return ()

    return stage


def _live():
    return {"answers": {"p": [True, True, False], "q": [True]}}


def _trial(live, ledger, stage, scope, key="k1", readers=None, params=None):
    return fr.trial_on_copy(
        "re_teach",
        live,
        stage,
        ledger,
        change_key=key,
        pool_tag="fixture",
        read_held=_read,
        readers=readers or [_Reader("p"), _Reader("q")],
        params={"item": 0} if params is None else params,
        scope=scope,
        n=3,
    )


def test_g_r2_out_of_scope_loss_is_refused_and_journaled():
    live, ledger = _live(), _Ledger()
    row = _trial(live, ledger, _flip(("p", 0), ("q", 0)), scope={"p": [0]})
    assert row["kind"] == "re_teach_hold" and row["verdict"] == "HOLD+VOID"
    assert row["lost"] == {"q": [0]}  # p's item 0 was in scope: not a loss
    cost = ledger.rows[-1]
    assert cost["kind"] == "trial_cost" and cost["verdict"] == "HOLD+VOID"
    assert cost["in_scope_moved"] == {"p": [0]} and cost["read_items"] == 8


def test_g_r2_twin_an_in_scope_only_move_applies():
    live, ledger = _live(), _Ledger()
    got = _trial(live, ledger, _flip(("p", 0)), scope={"p": [0]})
    assert got == ("APPLY", ["p", "q"], {"p": [True, True, False], "q": [True]})
    assert [r["kind"] for r in ledger.rows] == ["trial_cost"]


def test_g_r2_empty_scope_refuses_any_loss_and_wrong_to_right_is_not_one():
    ledger = _Ledger()
    assert _trial(_live(), ledger, _flip(("p", 2)), scope={})[0] == "APPLY"  # False -> True
    assert _trial(_live(), ledger, _flip(("p", 1)), scope={}, key="k2")["lost"] == {"p": [1]}


def test_g_r5_the_live_target_never_moves():
    live, ledger = _live(), _Ledger()
    snap = copy.deepcopy(live)
    _trial(live, ledger, _flip(("p", 0), ("q", 0)), scope={})
    _trial(live, ledger, _flip(("p", 2)), scope={}, key="k3")
    assert live == snap


def test_retry_key_refuses_an_unchanged_held_change_and_a_reader_change_reopens_it():
    live, ledger = _live(), _Ledger()
    _trial(live, ledger, _flip(("q", 0)), scope={})
    with pytest.raises(ValueError, match="is held and no reader changed"):
        _trial(live, ledger, _flip(("q", 0)), scope={})
    readers = [_Reader("p"), _Reader("q", mark=1)]
    assert (
        _trial(live, ledger, _flip(("q", 0)), scope={}, readers=readers)["kind"] == "re_teach_hold"
    )


def test_changed_params_reopen_a_held_change_and_set_params_hash_canonically():
    live, ledger = _live(), _Ledger()
    _trial(live, ledger, _flip(("q", 0)), scope={}, params={"items": {3, 1, 2}})
    with pytest.raises(ValueError, match="is held and no reader changed"):
        _trial(live, ledger, _flip(("q", 0)), scope={}, params={"items": {2, 3, 1}})
    row = _trial(live, ledger, _flip(("q", 0)), scope={}, params={"items": {1, 2}})
    assert row["kind"] == "re_teach_hold"


def test_g_r5_a_tuple_target_is_copied_as_one_object():
    shared = {"p": [True, True, False], "q": [True]}
    live, ledger = ({"answers": shared}, {"answers": shared}), _Ledger()

    def stage(trial):
        trial[0]["answers"]["q"][0] = False
        assert trial[1]["answers"] is trial[0]["answers"]  # shared stays shared on the copy
        return ()

    def read(target, left):
        return {p: list(v) for p, v in target[1]["answers"].items()}

    row = fr.trial_on_copy(
        "re_teach", live, stage, ledger, change_key="t", pool_tag="f", read_held=read,
        readers=[_Reader("p"), _Reader("q")], params=0, scope={}, n=0,
    )  # fmt: skip
    assert row["lost"] == {"q": [0]} and shared == {"p": [True, True, False], "q": [True]}


def test_scope_values_and_keys_are_validated():
    ledger = _Ledger()
    with pytest.raises(ValueError, match="not iterable"):
        _trial(_live(), ledger, _flip(), scope={"p": 0})
    with pytest.raises(ValueError, match="not an iterable of int"):
        _trial(_live(), ledger, _flip(), scope={"p": ["0"]})
    assert ledger.rows == []
    with pytest.raises(ValueError, match="did not judge"):
        _trial(_live(), ledger, _flip(), scope={"zz": [0]})


def test_unknown_kind_and_bad_scope_refuse_before_any_read():
    ledger = _Ledger()
    with pytest.raises(ValueError, match="not a guarded change kind"):
        fr.trial_on_copy(
            "teleport", _live(), _flip(), ledger, change_key="k", pool_tag="f",
            read_held=_read, readers=[], params=0, scope={}, n=0,
        )  # fmt: skip
    with pytest.raises(ValueError, match="scope is a dict"):
        _trial(_live(), ledger, _flip(), scope=None)
    assert ledger.rows == []


def test_guard_sites_are_honest_only_join_and_leave_are_wired():
    assert fr.guard_unwired() == [
        "consolidate",
        "feeding",
        "prune",
        "re_teach",
        "rule_step",
        "sleep_plasticity",
        "widen",
    ]
    for site in filter(None, fr.GUARDED_SITES.values()):
        mod, name = site.rsplit(".", 1)
        assert callable(getattr(__import__(f"snn_data_lake.{mod}", fromlist=[name]), name))


# ---- G-R4: held-out probes are read and journaled, never protected ----
def _ho_read(flip):
    def read(target, left):
        return {"p": [True, True], "h": [not (flip and target.get("staged")), True]}

    return read


def _staged(*items):
    inner = _flip(*items)

    def stage(trial):
        trial["staged"] = True
        return inner(trial)

    return stage


def _ho_trial(live, ledger, stage, read_held_out, key="h1"):
    return fr.trial_on_copy(
        "re_teach", live, stage, ledger, change_key=key, pool_tag="fixture", read_held=_read,
        readers=[_Reader("p"), _Reader("q")], params=0, scope={}, n=3,
        read_held_out=read_held_out,
    )  # fmt: skip


def test_g_r4_a_held_out_drop_never_changes_the_verdict_and_is_journaled():
    ledger = _Ledger()
    assert _ho_trial(_live(), ledger, _staged(), _ho_read(True))[0] == "APPLY"
    assert ledger.rows[-1]["held_out_moved"] == {"h": [0]}
    hold = _ho_trial(_live(), ledger, _staged(("q", 0)), _ho_read(True), key="h2")
    twin = _ho_trial(_live(), _Ledger(), _staged(("q", 0)), None, key="h2")
    assert hold["lost"] == twin["lost"] == {"q": [0]} and hold["judged"] == twin["judged"]
    assert hold["state_digest"] == twin["state_digest"]  # held-out is outside the retry key too
    assert "h" not in hold["judged"] and ledger.rows[-1]["held_out_moved"] == {"h": [0]}


def test_g_r4_a_held_out_read_that_writes_its_copy_cannot_move_the_verdict():
    def meddler(target, left):
        target["answers"]["q"][0] = True  # a warm read: writes the copy it was handed
        return {"h": [True]}

    held = _ho_trial(_live(), _Ledger(), _staged(("q", 0)), meddler)
    assert held["verdict"] == "HOLD+VOID" and held["lost"] == {"q": [0]}


def test_g_r4_mismatched_held_out_reads_refuse_before_any_write():
    calls = []

    def shrinking(target, left):
        calls.append(1)
        return {"h": [True, True][: 3 - len(calls)]}

    ledger = _Ledger()
    with pytest.raises(ValueError, match="REFUSED: the before and after held-out reads"):
        _ho_trial(_live(), ledger, _staged(("q", 0)), shrinking)
    assert ledger.rows == []


def test_g_r4_no_held_out_reader_no_held_out_field():
    ledger = _Ledger()
    _ho_trial(_live(), ledger, _staged(), None)
    assert "held_out_moved" not in ledger.rows[-1]


# ---- G-R1: a wired kind's mutating entry point is called only inside its trial or exempt ----
#: kind -> the mutating entry points (method or function names) of a wired kind. Any reference to
#: one counts (a call, an alias, a conditional callee, an import, a getattr string); only a call
#: with the literal keyword dry=True is a read (the staged params fingerprint).
G_R1_ENTRY = {"join": ("apply_join", "join_fed_unit"), "leave": ("apply_leave",)}
#: (module, enclosing function) -> why the reference is not a live change through the trial. Dated.
G_R1_EXEMPT = {
    ("growth.feed_readout", "join_in_transaction"): "2026-12-15 P9e: the live apply after APPLY",
    ("growth.feed_readout", "join_in_transaction.stage"): "2026-12-15 P9e: the trial's own stage",
    ("growth.feed_readout", "leave_joined_unit"): "2026-12-15 P9e: the live apply after APPLY",
    ("growth.feed_readout", "leave_joined_unit.stage"): "2026-12-15 P9e: the trial's own stage",
    ("growth.feed_readout", "join_fed_unit"): "2026-12-15 P9e: the apply join_in_transaction runs",
    ("growth.feed_readout", "_rebuild_rows"): "2026-12-15 P9e: restore replays journaled rows",
    ("growth.feed_readout", "pool_arm"): "2026-12-15 P9e: dev arm (COIN_DEV_SITES), no live path",
    ("growth.feed_readout", "dose_snapshots"): "2026-12-15 P9e: dev arm (COIN_DEV_SITES)",
    ("reservoir.recurrent_pool", "KernelLsmPool.join"): "2026-12-15 P9e: dev/fixture join",
    ("reservoir.recurrent_pool", "KernelLsmPool._replay_rows"): (
        "2026-12-15 P9e (lens A/B fold 2): restore replays journaled join/leave rows"
    ),
    # merged 2026-12-15 from origin/main bd479a81a (PR 79); owed: a reviewer reading of each
    ("engine.brain", "_replay_record_joins"): (
        "2026-12-15 merge: restore replays the record's own join rows (each its seed's redraw)"
    ),
    ("engine.brain", "_replay_record_leaves"): (
        "2026-12-21 R2 flip owed (lens A HIGH fold): restore replays the record's own leave rows "
        "(each checked against the plan the pool's joins make and its journaled params)"
    ),
    ("instruments.g11_cost", "measure_size.join"): (
        "2026-12-15 merge: G11 cost instrument times a join on its own built pool; no live path"
    ),
    ("instruments.g9_recut_run", "planted_checks"): (
        "2026-12-15 merge: G9 re-cut self-check plants a join on a fixture pool; no live path"
    ),
    ("instruments.g11_scale_run", "worker"): (
        "2026-12-21 combined landing: G11 scale run times draw_join + apply_join on its own worker "
        "process's pool under a scratch NORD_HOME (require_scratch); no live path"
    ),
}
#: Exempt live-apply sites: every reference there must come AFTER the site's trial_on_copy call
#: (the function-wide exemption alone would pass an unrouted build; lens A fold 1).
G_R1_AFTER_TRIAL = (
    ("growth.feed_readout", "join_in_transaction"),
    ("growth.feed_readout", "leave_joined_unit"),
)


def _g_r1_refs(mod, src, names):
    """[(module, enclosing qualname, name, line)] of every reference to an entry name, plus every
    `trial_on_copy` call. A `<...pool...>.join(...)` call (KernelLsmPool.join)
    counts as a join too (a text heuristic: str and path joins are not pools)."""
    import ast

    found, stack, reads = [], [], set()

    class V(ast.NodeVisitor):
        def _scope(self, node):
            stack.append(node.name)
            self.generic_visit(node)
            stack.pop()

        visit_FunctionDef = visit_AsyncFunctionDef = visit_ClassDef = _scope  # noqa: N815

        def _add(self, name, node):
            found.append((mod, ".".join(stack), name, node.lineno))

        def visit_Call(self, node):  # noqa: N802
            f = node.func
            dry = any(
                k.arg == "dry" and isinstance(k.value, ast.Constant) and k.value.value is True
                for k in node.keywords
            )
            if dry:
                reads.add(id(f))
            name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)
            if name == "trial_on_copy":
                self._add(name, node)
            if name == "join" and isinstance(f, ast.Attribute):
                if "pool" in ast.unparse(f.value).lower():
                    self._add("join", node)
            if name == "getattr" and len(node.args) >= 2:
                c = node.args[1]
                if isinstance(c, ast.Constant) and c.value in names:
                    self._add(c.value, node)
            self.generic_visit(node)

        def visit_Attribute(self, node):  # noqa: N802
            if node.attr in names and id(node) not in reads:
                self._add(node.attr, node)
            self.generic_visit(node)

        def visit_Name(self, node):  # noqa: N802
            if node.id in names and id(node) not in reads:
                self._add(node.id, node)

        def visit_ImportFrom(self, node):  # noqa: N802
            for alias in node.names:
                if alias.name in names:
                    self._add(alias.name, node)

    V().visit(ast.parse(src))
    return found


def _g_r1_calls(mod, src, names):
    return [r[:3] for r in _g_r1_refs(mod, src, names) if r[2] != "trial_on_copy"]


def _g_r1_offenders(sources):
    """(module, enclosing qualname, name) of every entry reference outside G_R1_EXEMPT, plus every
    reference at a G_R1_AFTER_TRIAL site that comes before (or without) its trial_on_copy call.
    Exemptions are per function: a second unguarded apply inside an exempt function is caught by
    G-R3's golden and the cost-row red, not here."""
    names = {n for v in G_R1_ENTRY.values() for n in v}
    bad = []
    for mod, src in sources:
        refs = _g_r1_refs(mod, src, names)
        for m, q, name, line in refs:
            if name == "trial_on_copy":
                continue
            if (m, q) not in G_R1_EXEMPT:
                bad.append((m, q, name))
            elif (m, q) in G_R1_AFTER_TRIAL:
                trials = [ln for mm, qq, nn, ln in refs if (mm, qq, nn) == (m, q, "trial_on_copy")]
                if not trials or line < min(trials):
                    bad.append((m, q, name))
    return bad


def _src_modules():
    from pathlib import Path

    import snn_data_lake

    root = Path(snn_data_lake.__file__).parent
    for path in sorted(root.rglob("*.py")):
        mod = ".".join(path.relative_to(root).with_suffix("").parts)
        yield mod, path.read_text(encoding="utf-8")


def test_g_r1_every_wired_kinds_mutating_call_is_inside_its_trial_or_dated_exempt():
    mods = list(_src_modules())
    assert _g_r1_offenders(mods) == []
    names = {n for v in G_R1_ENTRY.values() for n in v}
    hits = {(c[0], c[1]) for mod, src in mods for c in _g_r1_calls(mod, src, names)}
    assert set(G_R1_EXEMPT) <= hits  # no stale exemption
    assert set(G_R1_ENTRY) == {k for k, s in fr.GUARDED_SITES.items() if s is not None}


def test_g_r1_a_planted_unguarded_call_reds():
    planted = (
        "from snn_data_lake.growth.feed_readout import join_fed_unit as jf\n"
        "def sneaky(pool, rec, k):\n"
        "    pool.apply_join(rec)\n"
        "    pool.join(1, 7)\n"
        "    f = pool.apply_leave\n"
        "    (pool.apply_join if k else pool.apply_leave)(rec)\n"
        "    getattr(pool, 'apply_join')(rec)\n"
        "    pool.apply_join(rec, dry=False)\n"
        "    pool.apply_join(rec, dry=True)\n"  # a read: not flagged
    )
    got = _g_r1_offenders([("growth.planted", planted)])
    assert got == [
        ("growth.planted", "", "join_fed_unit"),
        ("growth.planted", "sneaky", "apply_join"),
        ("growth.planted", "sneaky", "join"),
        ("growth.planted", "sneaky", "apply_leave"),
        ("growth.planted", "sneaky", "apply_join"),
        ("growth.planted", "sneaky", "apply_leave"),
        ("growth.planted", "sneaky", "apply_join"),
        ("growth.planted", "sneaky", "apply_join"),
    ]


def test_g_r1_an_exempt_apply_site_that_does_not_route_through_the_trial_reds():
    unrouted = (
        "def join_in_transaction(pool, record):\n"
        "    _transaction_read(pool)\n"
        "    return join_fed_unit(pool)\n"
    )
    late = (
        "def leave_joined_unit(pool, record):\n"
        "    pool.apply_leave(record)\n"
        "    trial_on_copy('leave', pool)\n"
    )
    assert _g_r1_offenders([("growth.feed_readout", unrouted + late)]) == [
        ("growth.feed_readout", "join_in_transaction", "join_fed_unit"),
        ("growth.feed_readout", "leave_joined_unit", "apply_leave"),
    ]
