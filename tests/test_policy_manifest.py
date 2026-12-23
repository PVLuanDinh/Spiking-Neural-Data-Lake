"""Tests for gates/policy_manifest.py — parsers, reconciliation, manifest.

Every negative here is CONSTRUCTED and demonstrated (SI 5): the reconciliation
red, the double-count red, the empty-walk red and the junk-token control each
prove the corresponding assert can fire, so the live positives are not vacuous.
"""

import re
from pathlib import Path

import pytest

from snn_data_lake.gates import policy_manifest as pm

REAL = pm.POLICIES.read_text(encoding="utf-8")


# ---------------------------------------------------------------- T007: parsers


def test_the_identity_holds_on_the_real_tree():
    # Assert the IDENTITY, not frozen numbers: parents + table_only == table rows.
    policies = pm.parse(REAL)
    parents = [p for p in policies if not p.subclause_of and not p.table_only]
    table_only = [p for p in policies if p.table_only]
    top = len(parents) + len(table_only)
    assert len(table_only) == len(pm.TABLE_ONLY_IDS)
    # parse() already raised if the identity failed; re-state it from the output:
    n_rows_claimed = len(parents) + len(pm.TABLE_ONLY_IDS)
    assert top == n_rows_claimed
    # And the dated observation (9 + 1 == 10 at HEAD) as a sanity floor, not a pin:
    assert len(parents) >= 9
    assert "e-prop" in {p.id for p in table_only}


def test_a_missing_table_row_is_a_reconciliation_red():
    # Drop P6's enforcement row: parents stays 9, rows drops to 9 -> 9 + 1 != 9.
    broken = "\n".join(line for line in REAL.splitlines() if not line.startswith("| **P6"))
    assert broken != REAL, "fixture did not remove the P6 row"
    with pytest.raises(pm.DerivationError, match=r"parents=\d+ table_only=\d+ table_rows=\d+"):
        pm.parse(broken)


def test_a_table_only_id_gaining_a_heading_is_a_red_too(monkeypatch):
    # The double-count direction: a TABLE_ONLY id that also has a parent heading
    # must refuse, not count twice. PARENT_RE only matches P<digit> so "e-prop"
    # cannot be given a heading textually; drive the guard by pointing the
    # table-only set at P8, which has BOTH a heading and a table row. Identity
    # arithmetic still balances (9 + 1 == 10), so ONLY the double-count guard
    # can catch this shape.
    monkeypatch.setattr(pm, "TABLE_ONLY_IDS", frozenset({"P8"}))
    with pytest.raises(pm.DerivationError, match="double count"):
        pm.parse(REAL)


def test_an_empty_walk_refuses_loudly():
    with pytest.raises(pm.DerivationError, match="0 policies parsed"):
        pm.parse("# nothing here\n\njust prose\n")


def test_junk_tokens_are_citations_not_commands():
    # Accept-filter negative control: prose/citation tokens yield ZERO commands.
    junk = "`dormancy_gate.py:71` and `main()` and `.backward()` and `mlp_q` and `python -m`"
    assert pm.extract_commands(junk) == []
    # Positive control in the same test: a real token IS extracted.
    good = pm.extract_commands("`tools/p6_gate.py --assert` beside `main()`")
    assert [c.source_token for c in good] == ["tools/p6_gate.py --assert"]
    assert good[0].argv[1:] == ["tools/p6_gate.py", "--assert"]


def test_governed_tokens_map_to_module_invocations():
    (cmd,) = pm.extract_commands("`gates/dormancy_gate.py`")
    assert cmd.argv[1:] == ["-m", "snn_data_lake.gates.dormancy_gate"]


def test_a_gate_token_is_the_registrys_call_never_a_package_prefix():
    """G8 F1: `<pkg>/<mod>.py` is a gate command where the live registry places <mod> in <pkg>,
    with its CI standing read from the runner's registry-resolved names; the same module under a
    package it does not live in is a citation, and `tools/` scripts are unchanged."""
    from snn_data_lake import package_of

    pkg = package_of("dormancy_gate")
    (cmd,) = pm.extract_commands(f"`{pkg}/dormancy_gate.py --assert`")
    assert cmd.argv[1:] == ["-m", f"snn_data_lake.{pkg}.dormancy_gate", "--assert"]
    for elsewhere in ("substrate", "gates", "cortex"):
        if elsewhere != pkg:
            assert pm.extract_commands(f"`{elsewhere}/dormancy_gate.py`") == []
    (tool,) = pm.extract_commands("`tools/p6_gate.py`")
    assert tool.argv[1:] == ["tools/p6_gate.py"]
    (checked,) = pm.cross_check([pm.Policy("PX", "t", "absolute", [cmd])])[0].commands
    assert checked.in_selfchecks and checked.in_ci


def test_the_unclaimed_census_keeps_its_pre_g8_surface(monkeypatch, tmp_path):
    """G8 F1 at M1: the census still covers every gate-named module the runner registers from the
    pre-G8 `substrate` label, wherever it now lives: strip a moved gate's name from a copy of
    POLICIES.md and it re-surfaces; move_gate stays out BY NAME (MOVE_GATE_DISPOSITION)."""
    stripped = "\n".join(ln for ln in REAL.splitlines() if "gradient_claim_gate" not in ln)
    assert stripped != REAL, "fixture stripped nothing"
    fake = tmp_path / "POLICIES.md"
    fake.write_text(stripped, encoding="utf-8")
    monkeypatch.setattr(pm, "POLICIES", fake)
    drift = pm.census([])
    assert "gradient_claim_gate" in drift["unclaimed_gates"]
    assert "move_gate" not in drift["unclaimed_gates"]


def test_a_gate_born_in_gates_after_g8_is_counted(monkeypatch, tmp_path):
    """2026-09-29 audit (evidence 3.19): keyed on the frozen label alone, the census could not see
    any gate added after G8. A planted unclaimed gate the live registry places in `gates` must
    surface; the same gate named in POLICIES.md is claimed; move_gate stays exempt by name; a
    gate-named brain module outside `gates` with a non-`substrate` label stays out."""
    plant = "zz_planted_gate"
    real_mods, real_pkg, real_region = pm._selfcheck_modules, pm.package_of, pm.region_of
    monkeypatch.setattr(pm, "_selfcheck_modules", lambda: real_mods() | {plant})
    monkeypatch.setattr(pm, "package_of", lambda m: "gates" if m == plant else real_pkg(m))
    monkeypatch.setattr(pm, "region_of", lambda m: None if m == plant else real_region(m))
    drift = pm.census([])
    assert plant in drift["unclaimed_gates"]
    assert "move_gate" not in drift["unclaimed_gates"]
    assert "reticular_gate" not in drift["unclaimed_gates"]
    assert "developmental_envelope" not in drift["unclaimed_gates"]
    claimed = tmp_path / "POLICIES.md"
    claimed.write_text(REAL + f"\n`{plant}`\n", encoding="utf-8")
    monkeypatch.setattr(pm, "POLICIES", claimed)
    assert plant not in pm.census([])["unclaimed_gates"]


def test_a_post_g8_gate_outside_gates_reds_the_assert(monkeypatch, tmp_path, capsys):
    """Panel fold (evidence 3.19): a gate-named module born after G8 OUTSIDE `gates` (no frozen
    label) is counted too -- fail-closed -- and reds `--assert` at its unclaimed-growth check. The
    committed manifest is re-derived to include the plant so the sync check cannot decide first."""
    plant = "zz_planted_gate"
    real_mods, real_pkg, real_region = pm._selfcheck_modules, pm.package_of, pm.region_of
    monkeypatch.setattr(pm, "_selfcheck_modules", lambda: real_mods() | {plant})
    monkeypatch.setattr(pm, "package_of", lambda m: "instruments" if m == plant else real_pkg(m))
    monkeypatch.setattr(pm, "region_of", lambda m: None if m == plant else real_region(m))
    policies = pm.cross_check(pm.derive())
    manifest = tmp_path / "manifest.json"
    manifest.write_text(pm.committed_payload(policies, pm.census(policies)), encoding="utf-8")
    monkeypatch.setattr(pm, "MANIFEST_JSON", manifest)
    assert pm.run_assert() == 1
    assert "NEW unclaimed gate(s) ['zz_planted_gate']" in capsys.readouterr().out


def test_a_new_gate_named_brain_module_is_caught_until_exempted_by_name(monkeypatch):
    """Codex closing report (evidence 3.19): the no-label arm is fail-closed, so a NEW brain module
    with a gate-shaped name (not a policy gate) is counted -- the disclosed trade-off -- and a named
    exemption is the remedy. An existing brain module with a frozen label stays out."""
    plant = "reticular_gate_v2"
    real_mods, real_pkg, real_region = pm._selfcheck_modules, pm.package_of, pm.region_of
    monkeypatch.setattr(pm, "_selfcheck_modules", lambda: real_mods() | {plant})
    monkeypatch.setattr(pm, "package_of", lambda m: "thalamus" if m == plant else real_pkg(m))
    monkeypatch.setattr(pm, "region_of", lambda m: None if m == plant else real_region(m))
    assert plant in pm.census([])["unclaimed_gates"]
    assert "reticular_gate" not in pm.census([])["unclaimed_gates"]
    monkeypatch.setattr(pm, "CENSUS_EXEMPT", pm.CENSUS_EXEMPT | {plant})
    assert plant not in pm.census([])["unclaimed_gates"]
    assert "Fail-closed by design" in pm.MOVE_GATE_DISPOSITION


# ---------------------------------------------------------- T011: manifest rows


def test_kind_derivation_on_the_real_tree():
    by_id = {p.id: p for p in pm.parse(REAL)}
    # Review-only policies render honest (never green, never a fake red):
    for pid in ("P0", "P1", "P2", "P5"):
        assert by_id[pid].kind == "review-only", pid
        assert by_id[pid].commands == []
    # P6 is a ratchet by its own row/body wording; P3/P4 mechanized:
    assert by_id["P6"].kind == "ratchet"
    assert by_id["P3"].commands, "P3 lists its three gates"
    # e-prop: PARTIAL split, never averaged, with both gates attached:
    assert by_id["e-prop"].kind == "partial"
    assert {c.source_token for c in by_id["e-prop"].commands} == {
        "gates/eprop_transport_gate.py",
        "gates/gradient_claim_gate.py",
    }


def test_p4b_is_not_machine_decided_the_overclaim_control():
    # P4b must NEVER inherit P4's replication_guard: the durable-lake clause is
    # review-only, and rendering it mechanized is the overclaim FR-008 forbids.
    by_id = {p.id: p for p in pm.parse(REAL)}
    p4b = by_id["P4b"]
    assert p4b.subclause_of == "P4"
    assert p4b.kind == "review-only"
    assert p4b.commands == []
    rendered = pm.render(pm.parse(REAL))
    assert re.search(r"^\s+P4b\s+NOT MACHINE-DECIDED\s+.*\sNONE$", rendered, re.M)


def test_p4c_command_comes_from_the_gate_output_table():
    by_id = {p.id: p for p in pm.parse(REAL)}
    p4c = by_id["P4c"]
    assert p4c.kind == "ratchet"
    # The gate-output row names --assert, so the derived command is the
    # ASSERTING form -- a bare report-run would be a PASS that cannot fail.
    assert [c.source_token for c in p4c.commands] == ["tools/p4c_ratchet.py --assert"]
    # And the amendment never borrows it:
    assert by_id["P4c amendment"].commands == []


def test_sc007_a_tenth_policy_appears_with_no_list_edited():
    # Synthetic P9: append a heading AND an enforcement-table row; the manifest
    # gains exactly one top-level row, correctly kinded, still reconciling --
    # with ZERO code edits. A hardcoded policy list fails this.
    doc = REAL.replace(
        "| *(not a policy — repo hygiene)* citations resolve",
        "| P9 synthetic-policy | — | yes |\n| *(not a policy — repo hygiene)* citations resolve",
        1,
    )
    doc += "\n## P9 — synthetic tenth policy for SC-007\n\nprose body.\n"
    assert doc != REAL
    base = {p.id for p in pm.parse(REAL)}
    grown = {p.id: p for p in pm.parse(doc)}
    assert set(grown) - base == {"P9"}
    assert grown["P9"].kind == "review-only"
    assert grown["P9"].commands == []


# ------------------------------------------------------- T011: census + drift


def test_the_unclaimed_census_on_the_real_tree_is_now_empty():
    # FLIPPED at T028 (2026-08-18): this test originally PINNED the three live
    # reds (doc_budget_gate, ingest_guard, safety_envelope); US4 claimed all
    # three in the enforcement table, so the census is now asserted EMPTY. The
    # detector itself is still proven live by the removal fixture below.
    policies = pm.cross_check(pm.parse(REAL))
    drift = pm.census(policies)
    assert drift["unclaimed_gates"] == []


def test_the_unclaimed_detector_is_still_live_after_the_flip(monkeypatch, tmp_path):
    # An empty census must be a CLEAN TREE, never a dead detector (SI 3): strip
    # ingest_guard's claiming row from a copy of POLICIES.md and the census
    # must re-surface it.
    stripped = "\n".join(ln for ln in REAL.splitlines() if "ingest_guard" not in ln)
    assert stripped != REAL, "fixture stripped nothing"
    fake = tmp_path / "POLICIES.md"
    fake.write_text(stripped, encoding="utf-8")
    monkeypatch.setattr(pm, "POLICIES", fake)
    drift = pm.census([])
    assert "ingest_guard" in drift["unclaimed_gates"]
    # The instrument's own exclusion is NAMED, never silent:
    assert pm.SELF_NAME not in drift["unclaimed_gates"]
    assert "policy_manifest" in drift["self_disposition"]
    assert "EXCLUDED" in drift["self_disposition"]
    assert pm.MOVE_GATE_DISPOSITION in pm.render_audit([], drift)


def test_not_in_ci_fires_on_a_constructed_orphan_command():
    # A mechanized policy claiming a command nothing in CI runs -> NOT_IN_CI.
    ghost = pm.Policy(
        id="PX",
        title="constructed",
        kind="absolute",
        commands=[
            pm.GateCommand(
                argv=["python", "tools/ghost_gate.py"], source_token="tools/ghost_gate.py"
            )
        ],
    )
    drift = pm.census(pm.cross_check([ghost]))
    assert "tools/ghost_gate.py" in drift["not_in_ci"]
    # Positive control: the real tree's claimed commands are all CI-reachable.
    real = pm.census(pm.cross_check(pm.parse(REAL)))
    assert real["not_in_ci"] == []


def test_the_gate_predicate_is_stated_and_selective():
    # The predicate must ADMIT the gate-shaped registrations and REJECT the
    # bulk: fewer than half of run_selfchecks' substrate modules are gates.
    mods = pm._selfcheck_modules()
    assert len(mods) > 20, "census surface unexpectedly small -- selfchecks parse broke?"
    gates = {m for m in mods if pm.GATE_NAME_RE.search(m)}
    assert {"dormancy_gate", "replication_guard", "import_manifest", "safety_envelope"} <= gates
    assert "cockpit" not in gates and "chat_memory" not in gates
    assert len(gates) < len(mods) / 2


# ---------------------------------------------------- T017: audit + certify


def _stub(policy_id="PS", kind="absolute", code="pass"):
    import sys as _sys

    return pm.Policy(
        id=policy_id,
        title="fixture",
        kind=kind,
        commands=[
            pm.GateCommand(argv=[_sys.executable, "-c", code], source_token=f"fixture:{code}")
        ],
    )


def test_fail_and_cannot_run_are_distinct_in_one_run():
    # Two constructed rows, one audit: FAIL (ran, exit 1) vs CANNOT_RUN (no exe).
    failing = _stub("PF", code="raise SystemExit(1)")
    missing = pm.Policy(
        id="PM",
        title="fixture",
        kind="absolute",
        commands=[pm.GateCommand(argv=["missing_exe_xyz_021"], source_token="fixture:missing")],
    )
    results, commands_run = pm.run_audit([failing, missing])
    by = {r.policy_id: r for r in results}
    assert by["PF"].verdict == "FAIL" and "exit 1" in by["PF"].detail
    assert by["PM"].verdict == "CANNOT_RUN" and "missing_exe_xyz_021" in by["PM"].detail
    assert by["PF"].detail != by["PM"].detail
    assert len(commands_run) == 2 and all("seconds" in c for c in commands_run)


def test_certify_level_constructed_reds_survive_a_clean_census():
    # SC-004's demonstration must survive US4 clearing the census: with ZERO
    # drift, a FAIL row and a CANNOT_RUN row must each refuse certification
    # and name the policy.
    clean = {"unclaimed_gates": [], "not_in_ci": []}
    for verdict in ("FAIL", "CANNOT_RUN", "NO_GATE"):
        certified, reasons = pm.decide_certified(
            [pm.AuditResult("PX", verdict, "constructed")], clean
        )
        assert not certified, verdict
        assert any("PX" in r and verdict in r for r in reasons), verdict


def test_certify_decision_on_the_real_tree_after_t028():
    # FLIPPED at T028: the census is claimed, so the decide-level real-tree
    # verdict is certifiable (gate execution not exercised here; the refusal
    # red is proven by the constructed certify-level tests above, which is
    # what lets this flip without losing SC-004's demonstration).
    drift = pm.census(pm.cross_check(pm.parse(REAL)))
    certified, reasons = pm.decide_certified([], drift)
    assert certified and reasons == []


def test_green_path_positive_control_certificate_is_issuable(monkeypatch, tmp_path):
    # An all-stub-pass fixture with a clean census: certified true is REACHABLE,
    # commands_run non-empty with durations, review_only disclosed. The writer
    # is pointed at tmp -- a test must never republish a tracked artifact.
    monkeypatch.setattr(pm, "CERTIFICATION_JSON", tmp_path / "cert.json")
    monkeypatch.setattr(
        pm,
        "census",
        lambda policies: {
            "unclaimed_gates": [],
            "not_in_ci": [],
            "self_disposition": pm.SELF_DISPOSITION,
        },
    )
    assert isinstance(pm._tree_state()["dirty"], bool)
    # the real tree is dirty in the middle of a battery, and a dirty record can never be GREEN
    monkeypatch.setattr(pm, "_tree_state", lambda: {"commit": "c" * 40, "dirty": False})
    fixture = [
        _stub("PA"),
        pm.Policy(id="PR", title="fixture", kind="review-only"),
    ]
    rc = pm.certify(fixture, full=False)
    assert rc == 0
    import json as _json

    record = _json.loads((tmp_path / "cert.json").read_text(encoding="utf-8"))
    # certified only once the battery's verdict is in: the gates alone leave it PENDING
    assert record["certified"] is False and record["refusal_reasons"] == []
    assert record["verdict"] == {"result": pm.PENDING, "head": record["tree"]["commit"]}
    assert pm.record_verdict("GREEN", record["tree"]["commit"]) == 0
    record = _json.loads((tmp_path / "cert.json").read_text(encoding="utf-8"))
    assert record["certified"] is True
    assert record["review_only"] == ["PR"]
    assert record["commands_run"] and all("seconds" in c for c in record["commands_run"])


def test_refusing_certificate_is_recorded_not_just_printed(monkeypatch, tmp_path):
    monkeypatch.setattr(pm, "CERTIFICATION_JSON", tmp_path / "cert.json")
    rc = pm.certify([_stub("PF", code="raise SystemExit(1)")], full=False)
    assert rc == 1
    import json as _json

    record = _json.loads((tmp_path / "cert.json").read_text(encoding="utf-8"))
    assert record["certified"] is False
    assert any("PF" in r for r in record["refusal_reasons"])


# ------------------------------------------------ the battery's verdict in the record


def _git(repo, *args):
    import subprocess

    ident = ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
    out = subprocess.run(["git", *ident, *args], cwd=repo, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    return out.stdout.strip()


@pytest.fixture
def battery(monkeypatch, tmp_path):
    """A repository whose HEAD holds the real policy_manifest.py and an older record without a
    verdict; the record is then rewritten as `--certify` leaves it at the start of a battery."""
    import json as _json

    repo = tmp_path / "repo"
    module = repo / "src" / "snn_data_lake" / "gates" / "policy_manifest.py"
    module.parent.mkdir(parents=True)
    module.write_text(Path(pm.__file__).read_text(encoding="utf-8"), encoding="utf-8")
    cert = repo / "tools" / "policy_certification.json"
    cert.parent.mkdir()
    cert.write_text("{}\n", encoding="utf-8")
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "the head under test")
    head = _git(repo, "rev-parse", "HEAD")
    monkeypatch.setattr(pm, "REPO", repo)
    monkeypatch.setattr(pm, "CERTIFICATION_JSON", cert)
    monkeypatch.setattr(pm, "__file__", str(module))
    pm._write_record(
        {
            "tree": {"commit": head, "dirty": False},
            "certified": False,
            "verdict": {"result": pm.PENDING, "head": head},
            "refusal_reasons": [],
        }
    )

    def check():
        record = _json.loads(cert.read_text(encoding="utf-8"))
        heads, _ = pm._git_heads()
        return pm.certification_fresh(record, heads, *pm._verdict_state(record["tree"]["commit"]))

    def close():  # the owner's step after a battery: the record is the last commit
        _git(repo, "commit", "-qam", "closing record")
        return check()

    return head, cert, check, close


def test_a_green_battery_certifies_and_its_closing_record_is_accepted(battery):
    head, _, check, close = battery
    ok, why = check()  # the battery's own later stages run --assert before the verdict exists
    assert ok and "not certified yet" in why
    assert pm.record_verdict("GREEN", head) == 0
    assert close() == (True, f"certified at {head[:8]}")


@pytest.mark.parametrize("result", ["RED", "HALTED"])
def test_a_battery_that_did_not_end_green_is_refused(battery, result):
    head, cert, check, close = battery
    assert pm.record_verdict(result, head) == 0
    assert '"certified": false' in cert.read_text(encoding="utf-8")
    assert not check()[0]
    ok, why = close()
    assert not ok and f"ended {result}" in why
    assert pm.record_verdict("GREEN", head) == 1  # only over PENDING


@pytest.mark.parametrize("result", ["RED", "HALTED"])
def test_a_failed_rerun_replaces_an_old_green(battery, result):
    """Reviewer D: a re-run that fails before its own --certify finds the last run's GREEN."""
    head, cert, _, close = battery
    assert pm.record_verdict("GREEN", head) == 0
    assert pm.record_verdict(result, head) == 0
    assert '"certified": false' in cert.read_text(encoding="utf-8")
    ok, why = close()
    assert not ok and f"ended {result}" in why


def test_a_green_verdict_over_a_dirty_tree_record_is_refused(battery):
    import json as _json

    head, cert, _, _ = battery
    record = _json.loads(cert.read_text(encoding="utf-8"))
    pm._write_record({**record, "tree": {"commit": head, "dirty": True}})
    assert pm.record_verdict("GREEN", head) == 1
    assert '"certified": false' in cert.read_text(encoding="utf-8")


@pytest.mark.parametrize("result, rc", [("GREEN", 0), ("RED", 1), (pm.PENDING, 1)])
def test_a_shallow_clone_still_checks_the_verdict(
    battery, monkeypatch, tmp_path, capsys, result, rc
):
    """Reviewer C: --assert left before reading the record when the parents cannot resolve."""
    head, _, _, close = battery
    if result != pm.PENDING:
        assert pm.record_verdict(result, head) == 0
    close()
    repo, clone = pm.REPO, tmp_path / "shallow"
    _git(tmp_path, "clone", "-q", "--depth=1", repo.as_uri(), str(clone))
    monkeypatch.setattr(pm, "REPO", clone)
    monkeypatch.setattr(pm, "CERTIFICATION_JSON", clone / "tools" / "policy_certification.json")
    monkeypatch.setattr(pm, "__file__", str(clone / Path(pm.__file__).relative_to(repo)))
    assert pm.run_assert() == rc
    out = capsys.readouterr().out
    assert "NOT checked -- shallow" in out and ("ASSERT FAILED: the battery at" in out) == bool(rc)


def test_a_battery_cut_before_its_verdict_is_refused(battery):
    _, _, _, close = battery
    ok, why = close()
    assert not ok and "never recorded its verdict" in why


def test_a_verdict_for_another_head_is_refused(battery):
    head, cert, check, close = battery
    before = cert.read_bytes()
    assert pm.record_verdict("GREEN", "f" * 40) == 1
    assert cert.read_bytes() == before
    assert pm.record_verdict("GREEN", head) == 0
    text = cert.read_text(encoding="utf-8")
    cert.write_text(text.replace(f'"head": "{head}"', f'"head": "{"f" * 40}"'), encoding="utf-8")
    ok, why = close()
    assert not ok and "verdict is for ffffffff" in why


def test_a_green_verdict_cannot_overrule_a_refused_certification(battery):
    import json as _json

    head, cert, check, _ = battery
    record = _json.loads(cert.read_text(encoding="utf-8"))
    pm._write_record({**record, "refusal_reasons": ["PF: FAIL -- exit 1"]})
    assert not check()[0]
    assert pm.record_verdict("GREEN", head) == 1


def test_a_record_without_a_verdict_passes_only_when_its_code_wrote_none(battery):
    head, _, check, _ = battery
    old = {"tree": {"commit": head, "dirty": False}, "certified": True}
    pm._write_record(old)
    ok, why = check()  # this head's code writes verdicts
    assert not ok and "carries no battery verdict" in why
    module = Path(pm.__file__)
    module.write_text("# before verdicts\n", encoding="utf-8")
    _git(pm.REPO, "commit", "-qm", "older code", str(module.relative_to(pm.REPO)))
    pm._write_record(
        {**old, "tree": {"commit": _git(pm.REPO, "rev-parse", "HEAD"), "dirty": False}}
    )
    assert check()[0]


# ------------------------------------------------ Phase 8 convergence: T035/T036


@pytest.mark.pool
def test_audit_json_mode_mirrors_the_schema():
    # T035: --audit --json emits one object (results + drift), per contracts/cli.md.
    import json as _json
    import subprocess as _sp
    import sys as _sys

    proc = _sp.run(
        [_sys.executable, "-m", "snn_data_lake.gates.policy_manifest", "--audit", "--json"],
        capture_output=True,
        text=True,
        cwd=str(pm.REPO),
        timeout=600,
    )
    obj = _json.loads(proc.stdout)
    assert set(obj) == {"results", "drift"}
    assert all({"policy", "verdict", "detail"} <= set(r) for r in obj["results"])
    assert {"unclaimed_gates", "not_in_ci", "self_disposition"} <= set(obj["drift"])


def test_text_render_carries_binds_what():
    # T036: FR-001's "what it binds" appears in the reviewer-facing table too.
    rendered = pm.render(pm.parse(REAL))
    assert "binds" in rendered.splitlines()[2]
    assert "Brain-native" in rendered  # P1's title text visible in the table


def test_battery_line_counts_selected_landings_since_the_last_full_run():
    # reviewers A+B 2026-12-13: each record names what closed the landing
    assert pm.battery_line(None, None, None) is None
    full = pm.battery_line("full", "py3.15.3t-linux", None)
    assert full == {"mode": "full", "selection_key": "py3.15.3t-linux", "selected_since_full": 0}
    one = pm.battery_line("selected", "k", {"battery": full})
    assert one["selected_since_full"] == 1
    assert pm.battery_line("selected", "k", {"battery": one})["selected_since_full"] == 2
    assert pm.battery_line("selected", "k", {"full": False})["selected_since_full"] is None
    with pytest.raises(ValueError):
        pm.battery_line("selected", None, None)
    with pytest.raises(ValueError):
        pm.battery_line("partial", "k", None)


def test_battery_line_records_carried_selfchecks_and_refuses_a_carrying_full_battery():
    # owner 2026-12-17 + reviewer B: the carried count rides on the record; a full battery runs all
    assert pm.battery_line("selected", "k", None, carried=12)["selfchecks_carried"] == 12
    assert pm.battery_line("full", "k", None, carried=0)["selfchecks_carried"] == 0
    assert "selfchecks_carried" not in pm.battery_line("selected", "k", None)
    with pytest.raises(ValueError, match="full battery runs every self-check"):
        pm.battery_line("full", "k", None, carried=1)


def test_a_delta_battery_names_its_chain_and_a_fourth_delta_is_refused():
    """Delta battery (owner 2026-12-17): the record names the selected battery it re-runs and each
    earlier delta on it; delta 4 on one selected battery is refused; no chain, no delta."""
    ok = {"chain_shas": ["f00"], "junit": ["j"]}
    sel = pm.battery_line("selected", "k", {"battery": {"selected_since_full": 2}})
    one = pm.battery_line("delta", "k", {"battery": sel}, ["r3,abc,f00"], ok)
    assert one["chain"] == [{"label": "r3", "head": "abc", "sha": "f00"}]
    assert one["selected_since_full"] == 4 and one["verified"] == ok
    links = ["r3,abc,f00", "d1,abd,f01", "d2,abe,f02"]
    ok3 = {**ok, "chain_shas": ["f00", "f01", "f02"]}
    assert len(pm.battery_line("delta", "k", None, links, ok3)["chain"]) == 3
    with pytest.raises(ValueError, match="differ from --delta-from"):
        pm.battery_line("delta", "k", None, links, ok)
    with pytest.raises(ValueError, match="delta 4"):
        pm.battery_line("delta", "k", None, [*links, "d3,abf,f03"], ok3)
    with pytest.raises(ValueError, match="needs it"):
        pm.battery_line("delta", "k", None, None, ok)
    with pytest.raises(ValueError, match="goes with a delta"):
        pm.battery_line("selected", "k", None, ["r3,abc,f00"])
    with pytest.raises(ValueError, match="label,head,sha"):
        pm.battery_line("delta", "k", None, ["r3,abc"], ok)


def test_a_delta_battery_certifies_only_after_a_passing_verify(tmp_path):
    """Reviewer B: certify --battery delta refuses with no verify pass, a failing one, or a report
    changed after it."""
    with pytest.raises(ValueError, match="only after"):
        pm.battery_line("delta", "k", None, ["r3,abc,f00"], None)
    with pytest.raises(ValueError, match="no readable"):
        pm.delta_verified(tmp_path / "verified.json")
    red, junit = tmp_path / "red.txt", tmp_path / "j.xml"
    red.write_text("tests/test_a.py::test_a\n")
    junit.write_text("<testsuites/>")

    def sha(p):
        import hashlib

        return hashlib.sha256(p.read_bytes()).hexdigest()

    v = {"passed": True, "chain_shas": [sha(red)], "junit": {str(junit): sha(junit)}}
    (tmp_path / "verified.json").write_text(pm.json.dumps(v))
    assert pm.delta_verified(tmp_path / "verified.json")["chain_shas"] == [sha(red)]
    (tmp_path / "verified.json").write_text(pm.json.dumps({**v, "chain_shas": []}))
    with pytest.raises(ValueError, match="no chain result"):
        pm.delta_verified(tmp_path / "verified.json")
    (tmp_path / "verified.json").write_text(pm.json.dumps({**v, "passed": False}))
    with pytest.raises(ValueError, match="did not pass"):
        pm.delta_verified(tmp_path / "verified.json")
    (tmp_path / "verified.json").write_text(pm.json.dumps(v))
    junit.write_text("<testsuites><testsuite/></testsuites>")
    with pytest.raises(ValueError, match="changed since"):
        pm.delta_verified(tmp_path / "verified.json")
