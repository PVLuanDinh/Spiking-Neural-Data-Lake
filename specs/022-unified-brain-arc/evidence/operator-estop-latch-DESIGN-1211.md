# Operator E-STOP holds until the operator clears it (design r1, 2026-12-11)

Owner decision, 15:27Z (card answer relayed by the coordinator): option B, "Yes, fix in the arm's
latch". The rule goes in `brainstem/so101_arm.py` so it survives restarts. Standing rule: a brainstem
change proceeds without a per-change ask, after a backup of the file and both reviewers'
recommendation on record. Owner constraints: reflex stops still clear themselves; an operator stop
holds, shown loudly in the cockpit, until the operator clears it; no return of the 2026-08-03 silent
deadlock.

Branch `claude/operator-estop-latch-1211`, off origin/main 6380fd80. Backup taken before any edit:
`D:\AI-project\lanes\backups\so101_arm.py.bak-opstop-1211`, sha256 prefix 5c3fa4b0665bcd4d, equal to
the file at 6380fd80. Nothing is edited until A and B recommend this design on record.

## The defect (reported earlier today, HIGH)

`learn_daemon.bat` sets NORD_ESTOP_SELF_CLEAR=1. `AutonomousArm.step` block 1b then applies HOME on
every tick whose breach predicate reads clear, and `So101Arm.apply` clears any latch this process
tripped on HOME, whoever sent it. So an operator's cockpit E-STOP is undone on the next safe tick.
Only a latch RESTORED from another process needs `deliberate=True`.

## Who stops, today (main)

| Path | Call | deliberate today | Class after this row |
|---|---|---|---|
| Reflex / breach in `AutonomousArm.step` | `apply_observed("EMERGENCY_STOP")` | False | reflex: self-clears, unchanged |
| Cockpit E-STOP button (`Acts.pump`) | `apply_observed(cmd, deliberate=True)` | True | operator |
| Cockpit chat arm intent, human (`LiveBrain.converse`, intent branch) | `apply_observed(cmd, deliberate=True)` | True | operator |
| Chat stop words (`LiveBrain.converse`, "stop/halt/freeze/...") | raw `arm.arm.apply("EMERGENCY_STOP")` | False | operator when `human=True`; reflex otherwise |
| Daemon ingest text (`human=False`) | the stop-words branch above | False | reflex (self-clears), unchanged |

The ingest row matters: ingested text that contains "stop" latches the arm today by design ("failing
to stop when asked is unsafe"). If that became an operator latch, a web page could hold the arm until
a human noticed: the 08-03 deadlock in a new form. So only a HUMAN stop is an operator stop.

## The rule (brainstem, `so101_arm.py`)

1. An `EMERGENCY_STOP` applied with `deliberate=True` is an OPERATOR stop: `latch_source = "operator"`,
   and the sidecar records `"source": "OPERATOR_STOP"`. Without `deliberate` it is a reflex stop, as
   today (`latch_source = "EMERGENCY_STOP"`).
2. An operator stop on an arm already latched by a reflex UPGRADES the latch to operator (and rewrites
   the sidecar). Today a second stop is a pure no-op; left that way, a reflex latch followed by an
   operator press would still self-clear.
3. A clear (`HOME` / `RETRACT_ALL`) of a latch whose source is `"operator"` or `"restored"` needs
   `deliberate=True`. A refused clear stays frozen and is counted in `latch_refusals`, as the restored
   case already is. Reflex latches clear as today.
4. No other behaviour changes: the stop still holds in-process on the edge, the sidecar failure is
   still swallowed and counted, the restored-latch rule is unchanged.

`deliberate` already means "a human's reset" in this file's docstring; this extends the same word to
"a human's stop". No new parameter.

## Outside the envelope

- `engine/live_brain.py`, stop-words branch: `self.arm.arm.apply("EMERGENCY_STOP", deliberate=human)`.
- `engine/autonomous_loop.py`, block 1b: skip the self-clear while `latch_source == "operator"`, so the
  loop does not refuse-and-count on every tick (the count would read as a storm, and it is not one).
- `infra/cockpit.py`: when `latch_source == "operator"`, the E-STOP row reads
  `OPERATOR STOP -- held until you press HOME` in the warning colour, and the page header shows a
  persistent banner with the same text. The restored case keeps its text and gains the banner.

## Why this is not the 08-03 deadlock

08-03: a cockpit-tripped stop could not be cleared by anything on the live path. Here the operator's
clear is always available and always works: the cockpit HOME button goes through `Acts.pump` with
`deliberate=True` (today's code), as does a human chat "home". The banner says which button. Reflex
and ingest stops keep self-clearing. Across a restart, an operator latch comes back as `"restored"`,
which already needs the same deliberate HOME.

## Reds (each must fail on main before the change)

- O-1 operator holds: `Acts` EMERGENCY_STOP, then N daemon ticks with the breach reading clear and
  NORD_ESTOP_SELF_CLEAR=1: still stopped, `latch_source == "operator"`. Fails on main (cleared tick 1).
- O-2 operator clears: then cockpit HOME through `Acts.pump`: cleared, sidecar removed.
- O-3 reflex still self-clears: a breach stop, breach clears, self-clear on: cleared (unchanged).
- O-4 upgrade: reflex latch, then operator press, then clear ticks: holds.
- O-5 ingest stop is not operator: `respond("please stop", human=False)` latches and self-clears.
- O-6 human chat stop is operator: `respond("stop", human=True)` holds across self-clear ticks.
  2026-12-31 (A + B): a typed line clears a held stop only when the whole line is "home" or "go home"; a word
  in a sentence never does ("my home town" did). Only typed words count, never words from a recording, a
  picture, a page or a file. Tests O-11 to O-13.
- O-7 restart: operator stop in process A; process B constructs the arm: comes up stopped
  ("restored"), a non-deliberate HOME is refused, a deliberate HOME clears.
- O-8 no refusal storm: 50 self-clear ticks under an operator latch leave `latch_refusals` unchanged.
- O-9 cockpit shows it: the state the page renders carries `latch_source == "operator"`, and the page
  source contains the banner text keyed on it.
- Mutants: drop rule 3 for "operator" (O-1, O-4, O-6 red); drop rule 2 (O-4 red); make the stop-words
  call non-deliberate (O-6 red); remove the 1b skip (O-8 red).
- Envelope self-checks (`so101_arm`, `reflex`, `serial_arm`, `arm_config`, `interpreter`) and the
  existing E-STOP suites (`test_estop_self_clear`, `test_cockpit_actuation`, `test_efferent_boundary`,
  the T037a latch tests) stay green.

## Interaction with PR 70 (E-STOP queue order)

Independent mechanism, same files outside the envelope (`cockpit.py`, `live_brain.py`). This row lands
on main first or second; whichever lands second rebases. PR 70's stale-turn swap replaces only
`apply_observed` and passes EMERGENCY_STOP through it unchanged; the stop-words call uses the raw gate,
so an operator stop typed during a stale turn keeps its class either way.

Ships only at a restart, after a verified lake backup.

## Build record r1 (2026-12-11, head e1d78efb9; FINAL CONFIRM from A and B)

- Owner approvals: option B ("Yes, fix in the arm's latch", 15:27Z), the arm-file edit at the permission
  prompt, and "approve everything" (23:32Z) for the envelope-hash baseline. Backup taken before the edit
  (sha256 5c3fa4b0665b...). New `brainstem/so101_arm.py` envelope hash:
  `e2a5a264d85726b5787fc4b714233260b7b6d650f1e7a74b579e8e4d2b098549`.
- Reviewer B's origin check: a per-boot page token (`cockpit._ACT_TOKEN`); `/api/act` refuses a POST
  without it (403). Red O-10.
- Main 6380fd80: O-1, O-2b, O-4, O-6, O-7, O-8, O-9 and O-10 fail. O-2, O-3 and O-5 are GUARD reds: they
  pass on main by design, and each has its own mutant.
- Build: the test file plus test_cockpit_actuation, test_estop_self_clear and test_efferent_boundary
  pass (parallel exit 0). The serial pass exits 5 because NONE of these files has a timing or pool test,
  so nothing is collected. A later exit 5 on this set is not a pass. Self-checks: so101_arm (new case h),
  reflex, serial_arm, arm_config, interpreter, cockpit, live_brain and autonomous_loop all exit 0.
  envelope_hash_gate --assert: new hash 0; main's old baseline against the new file 1.
- Mutants, 8 of 8 bite:
  - rule2-upgrade, chat-stop-not-deliberate, no-1b-skip, no-token-check, GUARD-O3 and GUARD-O5 bit on
    the first run.
  - rule3-operator: O-1 and O-8 cannot see it, because the engine's 1b skip also holds an operator
    stop. O-9, an automated HOME at the arm, reds. So O-1 and O-8 are covered by two mechanisms, each
    with its own mutant and red.
  - GUARD-O2: the first form did not bite. O-2 now sets the human's stop at the arm, then sends a
    cockpit HOME, and reds.
- Finding, pinned: a cockpit ticket that is not `deliberate` turns the cockpit E-STOP into a REFLEX stop,
  which then self-clears. This is intended: `deliberate` is what marks a human. The pin is O-1, which
  asserts `latch_source == "operator"` after a cockpit E-STOP and reds under that mutant.
- Owed: reviewer A's condition 1 on PR 73 (a clear mid-sleep, and a chat HOME against the stale-turn
  rule), run stacked once 72 or 73 lands.
- Ships only at a restart, after a verified lake backup.
