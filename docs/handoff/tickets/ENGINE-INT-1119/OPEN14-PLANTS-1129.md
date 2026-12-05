# OPEN-14 planted positives, one per gate (design only, nothing run)

Author: read-only plant design lane. Nothing was run, no repo file was edited, only this file was written. Sources read: region_charge_gate.py (whole), dormancy_gate.py (lines 1-135, 1123-1260, 1296-1322, 1405-1507), method_dormancy_gate.py (whole), tools/region_charge_floor.json, growth/neurogenesis_engine.py (370-380 and grep hits), growth/growth_loop.py (grep hits), growth/ng_snn.py (160-200), instruments/gap4_cap_printer.py (def list), PREREG-GAP4-STANDING-PROBLEM.r11.md (108-122, 476-490). All paths below are under D:\AI-project\lanes\int3-land-1123\src\snn_data_lake\ unless stated. A fact not read in a file is tagged HYPOTHESIS. Numbers marked (hand) are hand-computed.

Run every plant on a SEPARATE THROWAWAY COPY of the head worktree (never this one). Undo = restore the named file from the copy's source (or delete the copy). No plant touches a registry or baseline file (section 5).

## 0. Read first: two of the three gates ignore `--assert`

- dormancy_gate.py has `main()` with no parameters (line 1440) and `if __name__ == "__main__": main()` (1505). It never reads argv. Its "assert mode" is its asserts; a red is an uncaught AssertionError (traceback, exit 1), not a printed RED line.
- method_dormancy_gate.py is the same shape (`main()` line 377, guard 409); a red is the assert at 395-399.
- Only region_charge_gate.py reads `--assert` (line 244). The orchestrator's "RC 0" for the other two therefore means "no assert fired", the same as running them bare.

## 1. region_charge_gate

(1) Plant (tracked-file edit, one line, in the gate file itself; no new file reaches it, see section 5):
- File: gates\region_charge_gate.py, line 62.
- Existing line: `EXEMPT: dict = {}`
- Replacement: `EXEMPT: dict = {"cortex": {"reason": "OPEN-14 plant", "owner": "plant", "date": "2026-11-29", "expiry": "2026-12-01"}}`
- Command: the same `--assert` invocation. Expected exit 1.

(2) Expected output, in order:
- `region charge: 7 of N CHARGED (K evidence records; 1 exempt, ceiling 0)` then the per-region rows. 7 is (hand) 8 minus cortex, HYPOTHESIS that cortex is still in the charged set at the head (floor json "charged_at_recording" lists cortex; the live head census was only reported as "8 >= 8"). N was 16 at day one (docstring), HYPOTHESIS for the head.
- `  REGION CHARGE GATE RED: exemptions 1 > ceiling 0` (this exact line is the one to grep for; it does not depend on which region is charged). Exit 1.
- Optional second plant to show the floor conjunct fires too: also change line 66 `EXEMPT_CEILING = 0` to `EXEMPT_CEILING = 1`. Then the ratchet passes and the expected last line is `  REGION CHARGE GATE RED: 7 charged < floor 8` (HYPOTHESIS on the 7, as above; if cortex were not charged the count would stay 8 and the gate would stay green, which is itself a useful reading, so print the rows and check cortex reads EXEMPT).

(3) Why the gate sees it: gates\region_charge_gate.py:62 and 66 (EXEMPT, EXEMPT_CEILING), ratchet `exemption_ratchet_ok` at 144-145, tested at 247-251 (red print at 249). Floor test at 260-261 (red print 261). Census marks an exempt region at 127-128.

(4) Why it does NOT see the five GAP4 pieces (the gate only counts REGIONS, never slots, keywords or functions):
- admission slot (growth\neurogenesis_engine.py:469, comments 458-464, readers 688, 762, 768): the census is per region (122-135). Its inputs are region membership from the frozen LEGACY_REGIONS (79-93) and measured edge attribution in tools/region_charge_evidence.json (96-119). An attribute on an object inside a module is neither a port edge nor a region. Cortex stays CHARGED or not by its port edges alone (HYPOTHESIS that neurogenesis_engine sits in cortex: it is in the cortex census per growth_coverage_gate.py:561, read by grep only).
- transitions_buffered (neurogenesis_engine.py:454, 558, 609): same as above, a counter attribute, no port.
- encoder keyword of Ledger.record_units (growth\growth_loop.py:283): a function parameter; invisible to a region census for the same reason.
- ng_snn.episode_boundary (growth\ng_snn.py:166): a module-level function; region granularity, not function granularity.
- instruments\gap4_cap_printer.py: not a brain region member (HYPOTHESIS: not in __init__.py tables; a grep of __init__.py for the name found nothing), so it is outside the denominator at 79-93 and 122-135.

## 2. dormancy_gate

(1) Plant (tracked-file edit, one line, in the gate file itself). Two variants, both one line at line 130:
- Variant A, guaranteed red: replace the existing line `EXEMPT = {` (dormancy_gate.py:130, column 0, appears once) with
  `EXEMPT = {"open14_planted_phantom": ("permanent", "OPEN-14 planted positive"),`
  (the next existing line, `"feed_readout": (`, continues the dict; a trailing comma makes this valid Python).
- Variant B, a discriminating probe of GAP4 reachability, not a guaranteed red: same line replaced with
  `EXEMPT = {"ng_snn": ("permanent", "OPEN-14 probe"),`
  If ng_snn is reachable (the stale arm) the gate reds; if it prints "dormancy gate OK" then ng_snn is not on the live walk and the whole "reachable" premise for the GAP4 pieces needs re-reading. Use it only as a reading, not as the planted positive.
- Command: bare `python -m snn_data_lake.gates.dormancy_gate` (the `--assert` flag changes nothing).

(2) Expected output:
- Variant A: the banner and `brain modules T  reachable R  exempt E  dormant 0` print, then the process ends in a traceback whose last line starts `AssertionError: Policy 3: 1 phantom EXEMPT row(s) name no brain module (absent from REGIONS and the torch/train tiers) -- a key that exempts nothing hides the module it once named; re-key the row or retire it: ['open14_planted_phantom']`. Exit 1. The success line `dormancy gate OK: every brain module...` must NOT appear.
- Variant B: last line starts `AssertionError: Policy 3: 1 stale EXEMPT entry/entries -- now REACHABLE, so their stated reason no longer holds` ending `['ng_snn']`. Exit 1. Plus the NOTE line `NOTE: 1 EXEMPT entries are now reachable (retire them): ['ng_snn']` before it.

(3) Why the gate sees it: phantom arm dormancy_gate.py:1298-1308 (`_phantom_rows`, `_assert_no_phantom`), called at 1486; keys are checked against `_CANON` (54-56). Stale arm 1414-1419 (`coverage`), asserted at 1480-1485. Neither needs a registry change. HONEST LIMIT: the core arm (a registered brain module that is unreachable and unexempted, assert at 1464-1468) cannot be planted without touching the registry (a new name in REGIONS in __init__.py feeds BRAIN_MODULES, 54-57), which section 5 forbids. The phantom arm is also already exercised on a COPY of EXEMPT by `_phantom_selfcheck` (1311-1321), so Variant A proves the real table is checked, not that the dormant-module arm fires. If the exemption row needs the dormant arm proven, that is a registry-touching plant on a throwaway copy and is an orchestrator choice (not recommended here).

(4) Why it does NOT see the five GAP4 pieces: the walk is module granular. `reachable()` (1237-1248) returns `seen & BRAIN_MODULES`, a set of module paths; `coverage()` (1414-1437) subtracts exempt modules; nothing below the module is inspected. The gate says so itself (docstring lines 11-15: "reachability proves a module is IMPORTED... it does NOT prove the module's output changes behaviour"; 1251-1260: permissive by construction).
- admission slot (neurogenesis_engine.py:469): the module is a brain module (__init__.py:742) and reachable (HYPOTHESIS; the gate is green with it governed). An attribute is not a node of the import graph (`_imports` 1161-1182 reads only Import and ImportFrom).
- transitions_buffered (neurogenesis_engine.py:454): same, attribute.
- encoder keyword (growth_loop.py:283): same, a parameter of a function in a registered module (__init__.py:496).
- ng_snn.episode_boundary (ng_snn.py:166): a module-level function in a registered module (__init__.py:743); its own docstring (174-175) says "test-reachable only", which this gate cannot tell from live use, since `_external_roots` (1208-1234) and the roots (61-75) are module-level and tests are not scanned only as ROOTS, not as a statement about functions.
- gap4_cap_printer.py: not in REGIONS, TORCH_TIER or TRAIN_TIER (HYPOTHESIS, grep of __init__.py found no hit), so it is not in BRAIN_MODULES (57) and is not governed at all; the printer is a benchmark harness outside the brain tables.

## 3. method_dormancy_gate

(1) Plant: a tracked-file edit is required, because the audit scans only modules that are reachable AND registered (method_dormancy_gate.py:292-298), so an untracked new file can never be scanned.
- File: engine\brain.py (a live root, dormancy_gate.py:62; the gate's own EXEMPT_METHOD key "engine.brain.Brain.learn_part_d_episode" at method_dormancy_gate.py:65 shows the audit scans this module). Append these lines at the END of the file (after any `__main__` guard; the class lines are not under the guard):

```python


class _Open14Plant:
    def update_open14_planted(self):
        return None
```

- Command: bare `PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.gates.method_dormancy_gate`.

(2) Expected output: in the dormant list `  DORMANT   engine.brain.py:<N> _Open14Plant.update_open14_planted()` where N is the def line (old line count plus 4, hand; unknown to me, print it), `dormant (asserted)              : 1`, then a traceback ending `AssertionError: update rules with no live-path call site: engine.brain.py:<N> _Open14Plant.update_open14_planted() -- wire them and prove the charge, retire them, or add an EXEMPT_METHOD entry with a reason`. Exit 1. The line `self-check OK: ... none dormant` must NOT appear. HYPOTHESIS: if engine/brain.py ever stopped being in the reachable set the plant would go unseen; the dormant count line is the check.

(3) Why the gate sees it: `is_learn_verb` 209-211 (`update` is in LEARN_VERBS, 48-60); def collection of class methods only, 300-314; no use of the name anywhere (uses map 317-331, same-module 335, importers 336-340); not exempt (358-363); asserted 395-399.

(4) Why it does NOT see the five GAP4 pieces (it lists only learning-verb METHODS inside classes, 300-306):
- admission slot (neurogenesis_engine.py:469): an attribute assignment, not a `def`; and the name has no learning verb (209-211).
- transitions_buffered (neurogenesis_engine.py:454): same, attribute and no verb.
- encoder keyword of record_units (growth_loop.py:283): a keyword parameter, not a def; the method name `record_units` carries no verb from 48-60 (HYPOTHESIS on the spelling check: read by hand against the list, none of learn, update, train, adapt, consolidate, reinforce, fit, plast, potentiate, depress, calibrate occurs in it).
- ng_snn.episode_boundary (ng_snn.py:166): a module-level function, not inside a class (301-304), and no verb in the name.
- gap4_cap_printer.py: module not scanned unless live and registered (294-298); its defs (lines 40-107) are module-level functions plus one exception class with no methods (HYPOTHESIS on the class body; only the def list was read).
- A near miss worth recording: neurogenesis_engine's existing `_refit` carries the verb `fit`, so it IS in scope, but it has same-module call sites, so it is never dormant (335, 342-346). The GAP4 edits to its body (admission calls at 688, 762, 768) change nothing for this gate.

## 4. The finding the exemption row needs

All three gates are blind BY DESIGN, by granularity, to the GAP4 pieces: dormancy sees modules, method sees learning-verb methods in classes, region sees regions via measured port edges. None of the five pieces (attribute slots, a counter, a keyword arm, a module-level function in a reachable module, a benchmark instrument) is a unit any of the three can name. So "nothing reds" is expected from the source alone; the planted positives show each gate can red at all (instrument shown to fire), so the zero on the head is a read of a live detector and not of a dead one. The gates' own text agrees: dormancy 11-15 and 1251-1260; the region gate "registration alone never greens" (docstring); the method gate guard (a) "a call site proves a CALLER, not a CHARGE" (30-32).

Which exemption list holds the GAP4 row, by the gates' own rules: NONE.
- region_charge_gate EXEMPT (62) is keyed by region and a row reds at the ratchet (66, 247-251): adding one is the red, not a record. It is also the wrong grain (it would exempt all of cortex, HYPOTHESIS on membership).
- dormancy_gate EXEMPT (130) is for modules NOT reachable; a row for a reachable module reds as stale (1480-1485). The GAP4 modules are reachable, so a row would be the stale red (Variant B above reads this directly).
- method_dormancy_gate EXEMPT_METHOD (64) exempts update-rule METHODS that are dormant; none of the five is one, so a row would exempt nothing (HYPOTHESIS: I did not find a phantom check for this table, so an unneeded row would sit there silently, which is clutter, not protection).
So the row follows the prereg's own "none reds" branch (r11 line 482): a dated orchestrator decision row carrying reason "awaiting T2 (a prerequisite)", owner, date, expiry and a retirement trigger, with NO gate-list entry and no ceiling touched. The code-level exemption text already in the source (ng_snn.py:174-177: owner D-715, date 2026-11-29, expiry 2026-12-13 by D-716; growth_loop.py:291 same) is the visible record in the code. Caveat to state in the row: the gates cannot enforce the expiry, so the expiry is held by the decision row only; nothing mechanical reds on 2026-12-13.

## 5. Registry or baseline files

None of the three plants touches a registry or baseline file. Files edited, all tracked, all on the throwaway copy: gates\region_charge_gate.py (line 62, optionally 66), gates\dormancy_gate.py (line 130), engine\brain.py (appended class). Deliberately NOT used: tools/region_charge_floor.json (raising its floor from 8 to 9 is the documented red, but it is the ratchet baseline, so it was rejected), tools/region_charge_evidence.json, and the REGIONS tables in __init__.py (needed for a real dormant brain module; rejected, section 2 limit). No plant can be a new untracked file alone: every gate scores only registered, reachable modules or fixed tables.
