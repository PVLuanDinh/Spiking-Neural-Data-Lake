# Wake-store rotation fix: every reader of attractor recall or sleep replay, with dispositions

Written 2026-12-05 on the landing branch `claude/project-thread-1sesx2`. One record, as the decided text
asks. It adds no rule and edits no other file: the frozen G6 plan, the R3 file, the coverage notes and the
brain.py comment are untouched here; each owed edit is listed in section 7 with its owner.

## 1. The defect and the fix

- **Defect.** `engine/brain.py::Brain._wake_tick` stores one sleep-replay assembly every `STORE_EVERY` (3)
  wake ticks. The index was taken from the wake-tick count modulo 3 inside a gate that is only open when that
  count is a multiple of 3, so the index was always 0. Only assembly 0 was ever stored on the live path.
- **Fix.** Commit `469c7678`: the index is `(self._wake_ticks // STORE_EVERY) % 3`. brain.py blob
  `11a074f15143bcf9c0e5f63b58e0f348a9b1addb` before, `1145d7d60074c0b1703ffd53a0c95cfcc7570c55` after.
  Regression test `tests/test_wake_store_rotation.py` (stored assemblies over 18 wake ticks are 0,1,2,0,1,2).
- **Why it reaches further than one line.** On this build `Brain` no longer calls `AttractorNet.sleep`
  (the owner's #1039 ruling, landed in `ce57a905`). The attractor's calls on the live path are
  `attractor.store` in `_wake_tick`, and `attractor.downscale_prune` plus
  `attractor.accuracy(self._patterns, 100)` in `_sleep_tick`. The wake store is therefore the attractor's
  ONLY learning. With assembly 0 alone stored, `_consolidation_acc` answered assembly 0 for every cue:
  12 of 36 trials, exactly 0.333333. **0.333333 was this defect's signature on the current build, not a
  sleep-off floor.**
- **More brain.py commits are queued on this branch** (the posed-carrier binding items). An amendment that
  re-pins a plan names the FINAL landing head, not `469c7678`.

## 2. What was measured (dev seeds, throwaway homes, never the live lake)

Old behaviour is emulated on the fixed build by pinning the stored pattern to assembly 0 at the instance
(`b.attractor.store` wrapped), so both arms run the same code. Each run has a same-seed twin of the fixed
arm; the twins' state digests are equal on every line, so a difference between arms is the store, not
run-to-run noise. Scripts in the appendix; raw lines in `wake-store-rotation-keydiff-1205.log`,
`wake-store-rotation-sleepoff-1205.log`, `wake-store-rotation-before-1205.log`,
`wake-store-rotation-after-1205.log`.

| scale | seeds | stores per assembly | pooled recall, last night | state keys moved |
|---|---|---|---|---|
| 120 ticks | 9060-9066 (7) | [19-20, 0, 0] to [7, 6-7, 6] | 0.333333 to 1.0 on 7 of 7 | 5 of 211 at 9060 |
| 300 ticks | 9060 (1) | not counted | 0.333333 to 1.0 | 4 of 211 |
| 900 ticks | 9060, 9061 (2) | not counted | 0.333333 to 1.0 on 2 of 2 | 4 of 211 on each |

- **Nightly series.** 300 ticks, 12 nights: old 0.0 then 0.333333 on 11 of 11; new 0.0, 0.666667, then 1.0
  on 10 of 10. 900 ticks, 36 nights, both seeds: old 0.0 then 0.333333 on 35 of 35; new 0.0, one partial
  night (0.666667 on 9060, 0.333333 on 9061), then 1.0 on 34 of 34. The leading 0.0 is the value at the first night-counter advance, before any accuracy read.
- **Keys that moved, the same four on all three runs:** `consolidation_acc` (0.333333 to 1.0 on each),
  `reliability` (9060: 0.2604 to 0.2318 at 300, 0.1901 to 0.2005 at 900; 9061 at 900: 0.276 to 0.2891),
  `self_state.surprise` and `self_surprise_gen` (9060: 0.0152 to 0.0606 at 300, 0.0455 to 0.0303 at 900;
  9061 at 900: 0.0303 to 0.0). **The direction of the last three is not the same at 300 and at 900
  ticks.** On two seeds this record claims that they move, not which way.
- **Keys that did not move:** every retention key (`lifelong_retention`, `integration_retention`,
  `rungs.consolidation_retention`, `rungs.sleep_retention_gap`, `episode_retained`) is identical in both
  arms on all three runs. 207 of 211 flattened state keys are identical on each.
- **Sleep-off control** (`b.attractor.sleep` replaced by a no-op, 120 ticks, seeds 9060-9062): old arm
  0.333333 on every night of every seed; fixed arm reaches 1.0 by the third night on all three. The series
  equals the un-neutered fixed arm's, as it must: nothing on this build calls `attractor.sleep`, so
  neutering it changes nothing.
- **Tests on the fixed build:** 288 passed (30 deselected by marker) over the nine sleep and attractor test
  files. No test asserts the 0.333333 value on a real run.
- **Not measured here:** more than one seed at 300 ticks or two at 900, the T0 five-arm test, any G6 arm, any
  campaign seed. Three seeds is a sizing, not a verdict on anything.

## 3. The path from the fix to behaviour

Direct: `Brain._consolidation_acc`, read from `attractor.accuracy` in `_sleep_tick`.
Transitive, by reading the code and confirmed by the moved keys above:
`_consolidation_acc` feeds `self_model.observe(consolidation=...)` and the generative self-model's input
(`Brain._self_surprise`), which sets `self_surprise_gen` and `self_state`; those feed the metacognitive
monitor (`Brain._update_metacog`, state key `reliability`); `reliability` is read by HOLD and by the
lifelong learn gate in `Brain._enter_sleep`. So a plan that reads any of those four keys, or that pins a
whole-state digest, reads this fix. A plan that reads only retention keys showed no movement at these scales.

## 4. Readers and their dispositions

The decided rule, applied row by row: (a) a measured result stands as a measurement of the build it ran on,
with a one-line disclosure; (b) the 2026-08-05 three-arm comparison and any null read on this score are
INCONCLUSIVE under P8 item 4 (a precondition made the check vacuous); (c) a frozen plan not yet run that reads
the attractor is re-pinned by a dated pre-data amendment naming old and new head, confirmed by both
reviewers; (d) a plan whose bar or SD came from a pilot that read attractor recall or sleep replay re-runs
that pilot.

| # | reader | what it reads | disposition |
|---|---|---|---|
| 1 | The 2026-08-05 ten-seed three-arm comparison recorded in the comment above `attractor.downscale_prune` in `Brain._sleep_tick` (A-B t(9) -0.572, A-C t(9) -1.032), and its positive control (neutering `AttractorNet.sleep` pinned 0.333333 on 7 of 7) | last-night `_consolidation_acc` | **INCONCLUSIVE, rule (b).** Wake stored assembly 0 only, so 24 of the 36 trials cued assemblies that were never stored; the score could not separate the arms for a reason unrelated to pruning. The numbers stand as measurements of that build. Note the positive control's 0.333333 is the same value the defect alone produces on the current build. |
| 2 | `PLAN-FINAL-2026-09-02.md`, the sleep-pruner line citing "measured 2026-08-05" | row 1 | Same as row 1. Text edit owed to the plan's owner; not made here. |
| 3 | `evidence/r3-replay-growth-composition.md`, family F3 (C6 NOT MET, t 1.303, mean 0.0306, confirmatory seeds 16120-16127) | attractor recall after constructed stores | **INCONCLUSIVE, rule (b), but for a different reason than the live defect.** F3's stores are the instrument's own (`instruments/sleep_plasticity_ab.py`, `F3_STORES = 1`, set by its dev ladder), built by the instrument's own loop. Its pre-state is taught through `learn_turn` and it drives `_enter_sleep`, `_sleep_tick` and `_enter_wake` directly; the file holds no `tick(` call and its chronology check requires `_wake_ticks` unchanged, so `Brain._wake_tick` (and the defect) never ran in its arms. With one store, only assembly 0 is stored there too, by design. The measurement stands; this record reopens nothing. The file's prose describes the wake store as rotating, which the live code did not do; a one-line disclosure is owed there. Its 2026-10-04 note that the 0.333 pin "did NOT reproduce at W = 30" is now explained: 30 constructed stores rotate, the live path did not. |
| 4 | Owner ruling #1039 (automatic `AttractorNet.sleep` learning retired, `docs/AGENT_COLD_START.md` ties it to R3's F1 and F3) | row 3 | **Luan's.** Rows 1 and 3 are among the inputs to that ruling. This record changes nothing about it and does not ask for it to be reopened; it is named so the ruling's owner sees it once. |
| 5 | `evidence/g6-sleep-durable-memory.md` (frozen on main, P-DP not run): prior-measurement paragraph citing row 1; the C4 harness-alive control (`instruments/sleep_pruner_census.py`, `FLOOR_DP = 1.0 / 3.0`, `C4_floor_pinned`, the `dp_floor` arm) | `_consolidation_acc`; a floor pinned at 0.333333 | **Rule (c): dated pre-data amendment, old head to the FINAL landing head, both reviewers.** On the fixed build the `dp_floor` arm no longer pins 0.333333 (section 2, 3 seeds), so `C4_floor_pinned` is expected False and the control needs replacing, as that plan's own later text already says. Owned by the G6 thread (PR 24); its `docs/handoff/G6-AMENDMENTS-1205.md` sections C and E already state that P-DP is read only on a brain carrying this fix. |
| 6 | G6 dev calibration (`G6-DEV-CALIBRATION-1205.md` on PR 24; dev seeds 12001-12008, 900 ticks) | P-DP numbers; possibly P-EY and P-LL through `reliability` | **Rule (d): the pilot re-runs on the fixed build.** Owned by the G6 thread, which has already marked its P-DP numbers void for that purpose. |
| 7 | `evidence/g3-t0-baseline.json` (7 arms, seeds 0-2, 300 ticks) and `tests/test_grower.py::test_brain_five_arm_matches_t0` | whole view; pins `state.consolidation_acc` 0.333333 and `snap.cognition.consolidation_acc` 0.3333 on 21 of 21 arms, plus `reliability` and `self_surprise_gen` | **Predicted RED until one integrator re-capture.** Not run here. The capture stands as a measurement of its build (rule (a)). D-650 (the owner's ruling for key-ADDING commits) does not by itself cover this case: here pinned VALUES change on 21 of 21 arms, which the test's `_admitted` allowance for added keys does not admit. **Decided 2026-12-05 by reviewers A and B, relayed by the coordinator (10:37Z): one re-capture by the integrator at the final battery, under the six conditions of section 7a.** Not an owner ruling: D-650 is extended once, to this one named fix, and that is reported to Luan as such. |
| 8 | `evidence/s2-real-percept-stream.md` | `self_surprise_gen`, `reliability` | Rule (a): stands as measured on its build; one-line disclosure owed. No bar in it was set from attractor recall. |
| 9 | `docs/coverage/Memory.md` (`_consolidation_acc` "sat at 0.3333"), `docs/coverage/Imagination.md`, `docs/coverage/artifacts/imagination_ab.py` | `_consolidation_acc`, `AttractorNet.W` checksums | Rule (a). The Memory note's 0.3333 is this defect observed and not recognised; disclosure owed. |

## 5. Checked and not affected

- specs/009 and specs/019 B3.10: a bare `AttractorNet` module metric that stores its own patterns.
- `evidence/e1c-plan-w-powered.md`: mentions only the accuracy stream's constant seed base.
- `instruments/ci1_store_audit.py` (PR 14): a static description of the store call.
- `instruments/eligible_circuit_census.py`: a structural declaration.
- `substrate/lake_memory.py`: its `attractor` attribute is an unrelated list.
- R2 / T103 interaction replay ring: a different mechanism.
- `tests/test_sleep_fault_report.py`, `tests/test_sleep_pruner_census.py`: patch `downscale_prune` only.
- **P8 null-scale records.** No `NULL-RECORD` or `RETEST-RECORD` line in `specs/022-unified-brain-arc/evidence/*.md`
  or `docs/*.md` names the attractor, `_consolidation_acc`, `downscale_prune`, F1 or F3 (130 record lines
  seen, so the scan fires). `evidence/null-scale-triage.md` has three rows on the G6 and R3 files (its items
  5, 6 and 19); none is about this score, and each records that no removal happened. So calling rows 1 and 3
  INCONCLUSIVE changes no recorded re-test state. R3's F3 line carries no null-scale record of its own;
  whether it owes one is for that file's owner under ruling #1039 (row 4), not decided here.

## 6. Plans that cite a pre-fix landing head (re-pin is each owning thread's)

Scan of the 29 other open PR branches on 2026-12-05. **No file on any of them cites the old brain.py blob
`11a074f1`.** These files cite a landing head older than `469c7678`; each is re-pinned by its own thread's
dated pre-data amendment at the final landing head, and only those among them that read section 3's keys
need rule (c):

| file | head cited |
|---|---|
| `g10-prereg-DRAFT.md`, `instruments/engine_generation.py` | 9416996a |
| `one-grower-d1-standing-renewal-1205.md` | c4e693c0, 304b40f3 |
| `one-grower-t2t3-admission-1205.md` | 25c4cbcc |
| `g3-growth-loop.md` (PR 23) | 9416996a |
| `GROWN-CASCADE-DESIGN-1205.md`, `b8-restart-persist-1205.md` | 062796df |
| `g9-campaign-prereg-DRAFT.md` | 062796df, 2ac796e6 |
| `DESIGN-POSED-CARRIER-BINDING-1205.md` (this thread) | this branch |

Older shared-history hashes (cefb75a6, f37dd1bf, 7b1d7053) appear in many drafts and are not landing-only.

**Losing position, recorded as decided:** void every plan that pins brain.py on landing (the G2 pattern).
Not adopted: the moved keys are four of 211, and a plan that reads none of them is not changed by the fix.

## 7. Owed, by owner

1. G6 thread: the rule (c) amendment for row 5 with both reviewers; the rule (d) pilot re-run for row 6.
2. Row 7's T0 re-capture: the integrator's, at the one final battery, under section 7a. Until then the
   predicted red of `test_brain_five_arm_matches_t0` is carried as an owed row, not silenced.
3. This thread, as later commits: a one-line disclosure in the brain.py comment of row 1 (a brain.py commit
   of its own); battery-owed rows in `docs/handoff/BATTERY-OWED-steps-6-8.md`.
4. Owners of the files in rows 2, 3, 8, 9: the one-line disclosures.
5. **Luan:** the first restart of the live brain on this fix needs Luan's own yes, to be asked together
   with B8 in one ask. Nothing here restarts the live brain or writes the live lake.

## 7a. The T0 re-capture: the decision, and the keys expected to change (written 2026-12-05, before any re-capture)

**The decision (reviewers A and B, two rounds; relayed by the coordinator 2026-12-05 10:37Z).** Losing
positions recorded by the coordinator: a dated expected-difference entry alone; ask Luan first. The joint
text, as relayed:

1. Before the capture, this thread writes a dated list of every key the store fix is expected to change,
   each with a one-line reason. That list is the table below.
2. The re-capture commit carries a check that old-versus-new differences are confined to added keys plus
   the listed keys. Any other changed value fails the re-capture and is investigated as a finding.
3. The commit lists old and new values for every changed key, and the OLD capture stays in the tree under a
   dated name; it is not overwritten.
4. The test keeps admitting added keys only. No general tolerance for value changes: this is one dated
   exception tied to the fix's commit (`469c7678`).
5. Until the final battery the predicted red of `test_brain_five_arm_matches_t0` is an owed row with this
   reason (it is in `docs/handoff/BATTERY-OWED-steps-6-8.md`).
6. The new capture is recorded as a dated pre-data line in G3's plan with both reviewers. No G3 confirmatory
   seed has been spent.

**The list (a prediction; the T0 driver has NOT been run on the fixed build).** Key names are the T0 view's
(`tests/test_g3_t0_baseline.py::_view`: `state.` is `Brain.state()`, `snap.` is the telemetry snapshot). T0's
seeds are 0-2; the measurements behind this list are dev seeds 9060 and 9061 (section 2), so the list states
WHICH keys move and, for the first pair only, the value.

| # | keys (both views) | old value in the capture | expected | reason |
|---|---|---|---|---|
| 1 | `state.consolidation_acc`, `snap.cognition.consolidation_acc` | 0.333333 / 0.3333 on 21 of 21 arms | 1.0 on every arm | the attractor now holds all three wake patterns, so `attractor.accuracy` over them is no longer one in three; 1.0 from the third night on in every measured run, and 300 ticks is past the third night |
| 2 | `state.self_state.surprise`, `snap.cognition.self_state.surprise` | varies by arm | changes; value and direction not predicted | the self-model reads `_consolidation_acc` (`Brain._self_surprise`); the direction differed between 300 and 900 ticks |
| 3 | `state.self_surprise_gen`, `snap.cognition.self_surprise_gen` | varies by arm | changes; not predicted | same source as row 2 |
| 4 | `state.reliability`, `snap.cognition.reliability` | varies by arm | changes; not predicted | the metacognitive monitor reads the self-model's surprise (`Brain._update_metacog`) |

Eight view keys in all. An arm on which a row 2-4 key happens NOT to move is inside the list (the check in
item 2 bounds what may change; it does not require every listed key to change). Row 1 is different: it must
change on every arm, and an arm still reading 0.333333 after the fix is a finding.

**Deliberately NOT listed, so that item 2's check fails and they are looked at if they move:**
`metacog_hold`, `metacog_explore`, `lifelong_units`, `lifelong_retention`, `rungs.consolidation_retention`
(both views), and every field outside the view (`fingerprint`, `trajectory_crc`, `grown_units`,
`predict_accuracy`, `engine_state`, `placement`). Section 3's path reaches HOLD and the lifelong learn gate in
`Brain._enter_sleep` through `reliability`, so a flip there is possible in principle; none was seen (every
retention key was identical in both arms on all three measured runs). A flip would be a change in what the
brain does, not in what it reports, and it is not waved through by this list. The red arms' verdicts
(`test_g3_t0_baseline.py::verdicts`) are expected unchanged for the same reason: they read
`fingerprint`, `state.grown_units` and `state.predict_accuracy`, none of which is listed.

## 8. How the survey was done, and its limits

- Searches for attractor, `_consolidation_acc`, sleep replay and the four moved keys across `src/`,
  `tests/`, `specs/`, `docs/` on this branch, then across the 29 other open PR branch heads (each ref
  resolved before use). The search was first shown to fire on a known positive
  (`instruments/sleep_pruner_census.py`, 3 hits) before any zero was believed.
- Limits: a reader that reaches these keys only through a whole-state digest and names none of them in its
  text would be missed by a text search; section 3 states the rule for those. Branches opened after the scan
  are not covered. The transitive path in section 3 is read from code and confirmed on two seeds.
- One overlap disclosed, and corrected on 2026-12-05 (the first version of this line named the wrong
  run). The three key-diff runs (9060 at 300 ticks, 9060 at 900, 9061 at 900) ran one after another in
  a single job started at 09:57:37Z. While that job ran, this worktree was edited: `readout/posed_problem.py`
  at 10:16:52Z (commit `59c47ca5`, a refusal that no unlinked unit reaches), one stash and restore, and
  test-file edits, all before 10:25Z. The log carries no time per line, so it cannot say which 900-tick
  run was importing during those edits. Both 900-tick runs were therefore repeated on a quiet tree
  (HEAD `ae7cf5d0`, only this record modified, nothing stashed; the 9061 run from 10:48:56Z to
  11:01:25Z). Each repeated line is byte-identical to its original, digests included; the two repeated
  lines are in `wake-store-rotation-keydiff-rerun-1205.log`. The 9060 line at 300 ticks was not
  repeated: it is the first run of the job, and the job's start precedes the first edit by 19 minutes,
  which is longer than a 900-tick run took on the quiet tree (about 12 minutes).

## Appendix: the two measurement scripts (kept as text; no script is added to the tree)

`keydiff2.py SEED TICKS`, one JSON line per run:

```python
import hashlib, json, sys
from snn_data_lake.engine.brain import make_brain
from snn_data_lake.substrate import home

SEED, TICKS = int(sys.argv[1]), int(sys.argv[2])

def flat(o, p=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from flat(v, f"{p}.{k}" if p else str(k))
    else:
        yield p, json.dumps(o, sort_keys=True, default=str)

def run(old):
    with home.throwaway_home():
        b = make_brain(seed=SEED)
        try:
            real, pats = b.attractor.store, b._patterns
            if old:
                b.attractor.store = lambda pattern, reps: real(pats[0], reps)
            nights, last = [], b._nights
            for _ in range(TICKS):
                b.tick()
                if b._nights != last:  # sampled at the tick the night counter advances
                    last = b._nights
                    nights.append(round(b._consolidation_acc, 6))
            st = b.state()
            dig = hashlib.sha256(json.dumps(st, sort_keys=True, default=str).encode()).hexdigest()[:16]
            return st, dig, nights
        finally:
            b.close()

new, dn, nn = run(False)
new2, dn2, _ = run(False)
old, do, no = run(True)
a, b = dict(flat(old)), dict(flat(new))
moved = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
tops = {}
for k in moved:
    tops.setdefault(k.split(".")[0], []).append(k)
print(json.dumps({
    "seed": SEED, "ticks": TICKS, "digest_new": dn, "twin_equal": dn == dn2, "digest_emulated_old": do,
    "keys": len(set(a) | set(b)), "moved": len(moved),
    "moved_by_top": {t: len(v) for t, v in sorted(tops.items())},
    "moved_values": {k: [a.get(k), b.get(k)] for k in moved[:40]},
    "nights_old": no, "nights_new": nn,
    "retention": {k: [a.get(k), b.get(k)] for k in a if "retention" in k or "retained" in k},
}), flush=True)
```

The sleep-off control is the same loop at 120 ticks on seeds 9060-9062 with
`b.attractor.sleep = lambda *a, **k: None` set on both arms, printing the nightly series per arm.
