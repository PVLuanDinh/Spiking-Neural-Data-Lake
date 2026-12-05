# REVIEW-B on A-SECTION-CI1-v6-DRAFT.md (sha256 prefix e4a48bb519e9, verified), KERNEL + ENFORCER (2026-12-04)

The A-section binds the frozen CI1 v6 (1ee6d48e, verified). Code was read on claude/project-thread-gseyoc at 3d17ed37
(worktree lanes\ci-in-build-1201): ci1_store_audit, ci1_driver, ci1_ledger, ci1_eval, ci1_stream, plus run_ci1.py and
the reflex path in engine/autonomous_loop.py. Nothing was run.

## Verdict: FIX FIRST (five items). J3 and J6 are acked as written

## J1, the nine stores: ACK all nine as CANNOT CARRY for the ARGUMENTS of the grower's feed, conditional on items 1 and 2

Each row's reading holds. The grower's one entry point is `_wake_tick`'s `grower.observe(res["percept"], target)`, and
none of the nine is an argument of that call or of the refit. That covers the ARGUMENTS only. Two things are not
covered.

**1 (required). The GATE is a channel the table does not cover.** The grower is fed only when
`res.get("unit") is not None`. `AutonomousArm.step` (autonomous_loop.py, `def step`) pulls the frame from
`percept_source` FIRST, then returns `unit: None` on the reflex path (simulated-arm `distance < CONTACT`). That frame is
consumed but the grower never sees it. Arm pose depends on past action selection, and `_task_pref` and `_task_film` are
two of the nine stores. So state carried from earlier tasks can change WHICH frames the grower learns from, differently
per arm. That is not rehearsal, but it is a cross-task carry into the grower's training set. The amygdala also pairs the
frame on contact (`am.pair(pat)`).
- Require, per task per arm: `fed` (frames pulled), `observed` (= len(ledger.inputs)), reflex drops, and
  `_neuro_feed_refusals`.
- Pre-set rule: in a counted run `observed == fed` (minus nothing), else that task is VOID.
- The calibration block shows the count.

**2 (required). Make "not an argument" measured, not read.** The ledger's site (i) records only (class, origin). It
should also assert that `features` is byte-equal (sha256) to the feed's CURRENT frame, and that `category` equals the
feed's label, with a planted substitution that reds. Items 1 and 2 together close J1 by measurement.

Disclose the census's scope: list and deque attributes with ≥ 2 items, on four objects. Dicts, arrays, sets and faculty
objects are not enumerated. The input tap of item 2 is what makes that scope sufficient.

## J2, arm R's schedule: ACK the equal-count reading (it matches s4), with one fix

**3 (required). The replay pick is biased toward the oldest tasks.** `ci1_driver.schedule` interleaves `replay[i]` in
STORE order, and `update_replay_store` appends each task's classes in turn. Once the store holds more than
`len(live)//2` items, only the earliest tasks' recordings are replayed, and the most recent past tasks never are.
- With M = 20 per class, the store grows by 40 per task, so this starts around mid-stream.
- Fix: choose the replayed items per task balanced across ALL past classes, for example round-robin over classes with
  a per-(seed, t) seeded draw inside each class. Add a test that every past class appears in task t's replay when
  capacity allows.
- Disclose that R's live list is truncated by up to half (fewer current-class recordings than E). That is the price of
  the equal-count reading.

**4 (required, enforcer: frozen 8c(ii) and P4b). The replay store is not what the frozen text says.**
- The frozen text: R's STORE "holds the RAW 700-wide stretch frames (v1 codec) ... and IS persisted", with its bytes
  disclosed (about 3.5 MB in the lake).
- As built: `run_ci1.py` keeps recording IDS in a JSON state file outside the lake, and `frames_of(r)` re-reads the
  dataset at replay time.

The content is equivalent, but the memory footprint and lake residency are part of the replay baseline's frozen
definition, and an A-section "never redefines a rule". Build it as frozen: frames into the lake through the v1 codec,
read back at replay, bytes measured. Otherwise a new CI1 version is needed.

## J3, model sha in the invariance record: ACK (a strengthening, allowed)

A model-sha mismatch is a RED of 0b 2b even if the accuracies tie. State that in the record's rule.

## J5, reach count: built (3d17ed37) but with no reachable red

**5 (required).** `ok iff dKT == T_in x dP` over one brain's lifetime is fine as the sum-over-rebuilds form, but:
- Add a planted variant: one extra pool step outside the counted route, which must red. Without it, the check may hold
  by construction (P8 owed item 1).
- State whether D-450 addendum 3's train/eval split (KT_eval == T_in × P_eval) and its planted positive B are kept or
  folded into this window, and why. The window includes eval's `_drive_reservoir` steps, so the combined form needs that
  sentence.

## J4, J6, and other notes

- **J4 (R-L1's ACC-inflation half)** must run on the calibration block BEFORE the first counted seed, with the frozen
  text's bar. List it as a pre-data gate, not as "not yet run".
- **J6** is disclosed. Fine.
- **d01a8424** changes `sensorimotor/spike_preprocessing.encode_latency`, which the default brain uses. State that
  inputs ≤ 1 are unchanged, which makes the default brain byte-identical, and cite the test that shows it. Its current
  test covers the saturating case.
- **Origin token.** `brain.set_percept_origin("live")` before eval: confirm "live" is a legal value meaning "journal
  normally" and not "skip". Eval journals nothing either way.
