# Selected battery closes a landing (owner, 2026-12-13): evidence record

The binding rule is in `docs/POLICIES.md`, cross-cutting invariants, "AMENDED 2026-12-13, owner: A SELECTED BATTERY
CLOSES A LANDING; ONLY THE OWNER ORDERS A FULL ONE". It supersedes the provisional D-434 push-per-part rule
(`d434-push-per-part-2026-11-07.md`, kept as history).

## Owner text
- 2026-12-09: "i want to use this method for main too, I am prioritizing speed ..."; "Test selection replace it
  there too" (the selected battery replaces the full battery before `main`).
- 2026-12-11: "Set that up so it starts automatically after tonight's run" (selected battery per landing build).
- 2026-12-13 09:21Z: "I am the only one who can request a full re run, after the last run to main today, all pushes to
  main should use test-selection only".

## The runner
Lives on the owner's machine, outside the repo: the selected-queue watcher under the engine-1024 lane (its README is
the operating text). A build is enqueued by tree + head + label; the result lands in `done/<label>.result.txt`; a GREEN
result is closed by the build owner with a `policy_manifest --certify` record commit naming the mode.

- Selection: pytest-testmon, `--testmon-forceselect --testmon-nocollect`, against the database the last FULL battery
  wrote on an ancestor of the head. Marker stages need `--testmon-forceselect` (without it testmon selects every test
  when `-m` is given; measured 2026-12-09).
- Always-run set: `always_run.txt`, rebuilt by every full battery from its runtime records: every test file that
  started a Python child, ran a non-Python build or binary, or listed a source-tree root, plus the tests of the five
  brainstem files, boot, journal, lake persistence, the home guard and E-STOP.
- The record names what closed the landing (reviewers A+B, 2026-12-13): `policy_manifest --certify --battery
  full|selected --selection-key <key>` writes `battery: {mode, selection_key, selected_since_full}`, the count carried
  on from the previous record (0 after a full battery; None when the previous record has no such line). A selected
  battery without a key is refused.
- Run in full on every selected battery: ruff, `run_selfchecks.py`, the policy gate commands, `policy_manifest
  --assert` then `--certify`. The coverage floor is not read on a selected battery (a subset cannot measure it).

## Refusals
- No database, a database older than the last full battery, or one written under another interpreter build or
  package set: selection is refused and the landing waits for the owner (no automatic full run, owner 2026-12-13).
- A RED verdict skips the record pass and releases the locks at once (owner 2026-12-12, "Make sure nothing stall
  again").

## Miss log
Every selected battery records its deselected tests. When the owner orders a full battery, its failures are checked
against them; a deselected test that fails there is a MISS, reported to the owner with the landing it rode.

## Counts
- Earned 2026-12-09 on 65b9de7ab (the Dec 8 journal boot failures): selection caught 3 of 3 real failures; selected
  battery estimated at 67 of 72 minutes (the always-run set holds every pool-tier file). A testmon-collecting battery
  costs 1.7x a plain one (121 vs 72 min), so only full batteries collect.
- Selected closes on `main` before this text: f7a899a5 (PR 73), 8869bee4 (PR 72), ddfaf3a6 (PR 76).
- 3.15t: the first selection data is written by the full record pass that carries this amendment (owner-ordered,
  selwrite=1; its record says so). No selected battery runs on 3.15t before that data exists; if it is red, nothing
  lands by selection until the owner orders another full run.
