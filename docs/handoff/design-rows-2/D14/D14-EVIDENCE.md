# D14 EVIDENCE (ARC8 row 1, "the reservoir runs by default"): what the build has shown so far

Written by t1110-builder, 2026-11-10 (the clock of the writing host); brought to the PREREG A26 state by t1110-orchestrator, 2026-11-11 11:26 CST (rows c4b to c8c, section 3's R4 and no-record paragraphs, sections 4 to 6 of that version), and folded for reviewers #11526, #11528, #11529; brought to the PREREG A48 state by t1110-orchestrator, 2026-11-12 19:46 CST on the owner's word "Write evidence file" (new sections 6 and 7, section 8 rewritten; sections 1 to 5 not touched; folded for reviewers #12231, #12232). A running record, not a rule: the PREREG
(`PREREG.md`, the current sha in `PREREG-INDEX.md`) governs, and where this file and it differ the PREREG wins.
It exists because D-489 (iii) asks that the construction-contract change be written in the D14 evidence file and
in the landing post. Nothing here is gate-green until the integrator's compose gate (D-486 Q3); nothing is pushed.

## 1. The stack (lane worktree `D:\AI-project\lanes\d14-build-1110`, branch `claude/d14-build`, base f93f94f9afc0)

| commit | what | per-commit cheap gate (`d14_gate.ps1`, detached worktree of the commit) |
|---|---|---|
| 21e5524b | (a) R1: the default wake tick drives a brain-owned pool through the kernel; projection P | red_steps 0 of 22 (`gate-21e5524b.log`) |
| 1a7dac7f | (b) `reservoir_projection.json` under `_T_STATE`; restore, flush; R3' restart determinism | 0 of 22 (`gate-1a7dac7f.log`) |
| b061cda3 | fold of reviewer #11184 / reviewer-b #11186 (allowlist, refusal vs fault, A1.5 posed guard, reds) | 0 of 22 (`gate-b061cda3.log`) |
| fb8a4338 | (c) the grower consumes the pool: features = percept + phi; the 256-column hydration rule; R4; R2 | 0 of 23 (`gate-fb8a4338.log`) |
| 5c164dca | (c2) D-489 baseline refusal by name, reviewer (b) blocker, flush failures counted, crc byte order | 0 of 23 (`gate-5c164dca.log`) |
| fae6f8af | (c3) reviewer-b #11223: a present record that does not decode is refused and kept; MAX_D red; cross-process width refusal; crash durability; no sidecar | 0 of 23 (`gate-fae6f8af.log`) |
| 5ac0e8a9 | (c4) reviewer #11250 B1-B3 (D14-written events hydratable, the record before every journal), D-490 post-hoc R4 check | never gated alone (the first attempt was stopped: host out of memory); superseded in design by c4b + c5 |
| fc2af84f | (c4b) the encoder registry (`substrate/learner_events.py` KIND_SPECS) knows width 320; the sink journals the true width (D-491 item 3) | 0 of 24 (`gate-fc2af84f.log`) |
| 350dbfae | (c5) one hydration rule, widen guard, blocked padding, `zero_tails`, R4 strict on one device | 0 of 24 (`gate-350dbfae.log`) |
| b003a2f5 | (c6a) with no projection record only a registered pre-D14 width is padded (reviewer-b #11334 B1) | 0 of 24 (`gate-b003a2f5.log`) |
| c9346fcc | (c6b) a False save is a flush only when the lake, read back, holds the record (reviewer-b #11334 B2) | 0 of 24 (`gate-c9346fcc.log`) |
| 7d930053, 411008f5, 4ca86806 | (c7a-c) tests only: a True save pins the flush; the blocked test blocks through a refused record; device reported | 0 of 24 on 4ca86806 (`gate-4ca86806.log`); c7a, c7b not gated alone |
| 4d5c40c0, 2097464a, e0958ec3 | (c8a) test: the R4 device is read inside the probes; (c8b) the skip of an untagged blob of another width is counted; (c8c) test: the disclosed no-record asymmetry is pinned | 0 of 24 on e0958ec3 (`gate-e0958ec3.log`); c8a, c8b not gated alone |

**The code tip is e0958ec3c14c5e157ff5aae4cd8c3a79a90148cf.** Who wrote what (PREREG A26.1): up to c5, t1110-builder; from c6
on, the source functions were written by the local Qwen model from the orchestrator's prompts and red tests (owner D-494,
D-496), pasted unchanged (then `ruff format` where A26.1 says so); the tests from c6 on are the orchestrator's.

**Who read which commit (per commit, by post; this replaces an earlier sentence that overstated it, reviewers #11526, #11528).**
c4 5ac0e8a9 was never read alone. c4b fc2af84f: AGREE on the code diff by t1110-reviewer only (#11323), on the condition
that it lands only with c5. c5 350dbfae: no code AGREE by either reviewer on that sha; both CHALLENGED it (#11332, #11334)
and it is covered only as part of the later stack reads. c6a + c6b: t1110-reviewer AGREE (#11388); t1110-reviewer-b a
partial re-check with B1 and B2 met (#11381). c7a to c7c: t1110-reviewer-b AGREE (#11406); t1110-reviewer AGREE on c7a and
c7b and CHALLENGE on c7c (#11408), folded by c8a. c8 at the tip e0958ec3: AGREE by both (#11426, #11432), which is the only
sha both reviewers agreed as code. CHALLENGEs and where their challengers closed them: #11223 (#11320), #11269 (#11315),
#11250 (#11510), #11334 (#11508), #11343 and #11472 (#11499), #11408 (#11432), #11481 (#11503).

The stack touches nothing under `brainstem/`. `engine/brain.py` carries call sites only; all D14 logic is in
`reservoir/brain_reservoir.py` (PREREG A8.3). The neurogenesis engine is NOT edited: the hydration rule is applied
to the growth blob and the lake events before the engine reads them.

## 2. Construction-contract change (D-489, option 1 accepted by the orchestrator)

Building ANY Brain now builds its reservoir pool in `Brain.__init__` (C1, A3.4 (ii)). That reads two committed lineage
baselines through `make_pool` -> `_lineage_host`: `tools/determinism_baseline.json` and
`tools/kernel_partition_baseline.json`. **`make_brain` REFUSES (a ValueError) when either is missing, and the refusal
names the missing path and the command that writes it** (`python -m snn_data_lake.gates.determinism_gate --measure`;
`python -m snn_data_lake.reservoir.kernel_tick --derive-p`). An install with only `src` no longer constructs a Brain.
Both files are on the closed hermeticity allowlist (`tests/test_brain_hermeticity.py`). Reachable reds: each file
removed in turn (a monkeypatched path) makes `make_brain` and `BrainReservoir` refuse with the path and the command
(`test_make_brain_refuses_without_a_lineage_baseline_naming_the_path_and_the_command`, both parametrizations).
The outside judges are the integrator's compose gate and a daemon start on the D14 tree; a Brain caller that fails there
returns to the orchestrator (D-489 (iv)). Other contract changes: a Brain seed outside [0, 999_999] is refused at
construction (A1.5); the grower's feature width is now d + 256; `state()` gains a `reservoir` key.

## 3. What each test showed

- **R1 (red on the base, formal).** `tests/test_default_tick_kernel_reach.py` imports no D14 module. On the clean base
  `d14-base-1110` (f93f94f9): 0 reservoir percepts for 4 feed ticks (`assert 0 == 4`) while the counter's planted positive
  (one direct pool percept = 1 percept, 8 kernel ticks) and the no-engine control pass. On the D14 tree: one percept per
  feed tick, `KernelTick.tick == 8 x percepts`, refusals == faults == 0. Feed ticks are counted by the code object of
  `Brain._wake_tick`.
- **R3' (restart determinism, real process boundary).** A child on the same `NORD_HOME` reads back the same pool-params
  fingerprint and the same {d, crc32, seed} record. Planted reds: a perturbed seed derivation, a skipped read of the record,
  and (c2) a flush that ignores `blocked`; controls: an empty lake has no record, a brain of another seed refuses the record
  and does not overwrite it (the foreign child feeds, so it has a P to flush).
- **R4 (the ONE hydration rule, a BASE-tree home restored by the D14 tree): MET AS PRE-REGISTERED, STRICT (PREREG A26.4,
  which corrects A24.3; D-491 item 2).** An earlier version of this paragraph said the rates differed by 1 float32 ulp and
  named the restart's own noise as the cause. Both were wrong. The 1 ulp was a device artefact: one arm of the probe ran on
  CUDA and the other on CPU (an empty `CUDA_VISIBLE_DEVICES` reads as unset on Windows, so CUDA was never hidden). On ONE
  named device (CPU, `CUDA_VISIBLE_DEVICES=-1` on every child) the rates AND the decisions are byte-equal: 0 ulp on the
  10-input probe and on the engine's own hydrated old inputs; `MAX_ULP = 0`; no tolerance exists and D-490's post-hoc
  replacement check is withdrawn. The device is asserted where the rates are computed (c8a). The restored model is width
  d + 256; the old transitions hydrate with no width refusal; ticking on refuses nothing. Planted reds: the rule absent (the
  feed is refused: width d != d + 256) and the zero columns padded in the wrong place. **D14-written events:** a D14
  brain's percept events now declare their true width (320, registered in `learner_events.py`), and the D14 -> D14 restart
  test shows they hydrate, the model is not widened twice, refusals 0 (red first on fae6f8af: hydrated == 0).
- **The no-record rules (PREREG A26.5, A26.6).** A widened event may exist without its record while the first percepts are
  refused or faulted, or while the lake declines the record; it hydrates untouched. With no usable record an event is padded
  only when the encoder it would get is registered (64 -> 320 is; 320 -> 576 is not). A False save counts as flushed only
  when the lake read back holds exactly this record; otherwise it is a counted failure and the next flush retries. DISCLOSED,
  not fixed, and pinned by a test (c8c): with no record an untagged model already 320 wide is widened again to 576 while a
  320-wide event stays 320, so that model refuses those events as `width` (counted). It needs no record AND an untagged
  320-wide blob, i.e. a base-build round trip of a D14 home whose record never landed. The other disclosures and their inputs
  are in A26.6 (i) to (v).
- **R2 (the wire's neuter).** A test-only constant 0.5 in every one of the 256 phi slots changes the grown model beyond a
  live-vs-live noise floor that AGREED (same weights hash and trajectory across two processes on the same seed).
- **Refusals and faults** (width change, a raising pool) are counted apart, on `state()["reservoir"]`, through the brain's own
  wake tick; a failing pool feeds the grower a zero tail ("pool absent"), never nothing.

## 4. KP1, the reach reading (PREREG A26.10; the ONE counted run)

Run once by t1110-orchestrator, 2026-11-11 05:15:01 -06:00, on a clean detached worktree of e0958ec3 (removed after), driver
`d14_reach.py` eecec49b8c31: rc 0, **PASS**. A 5211 (A_loop 3616), B 1, KT 3145, P 393, TI 3144, so KT - 1 == TI == 8 x P ==
3144; d 64; `_neuro_feed_refusals` 0; `observe()` widths read for 393 of 393 calls, all 320; 800 ticks; 51 s. Header: head
e0958ec3, porcelain 0, pyd 81e1208d4041, args ticks 800, pool_attr `_reservoir.pool`, red null. Log `kp1_run.log` sha256
f9b11e8784d292893016cc285f7e4a381c80e1e557d162202fe58e42f3f4dc6b; re-counted and AGREEd by both reviewers (#11515, #11517).
With the base run of A17 (KT - 1 == 0, P == 0 on f93f94f9, #11121): the default loop reaches `KernelTick.tick` on the D14
tree, 8 ticks per percept, and does not on the base. The two halves ran on two driver pins: the base run on e7a07f361b8c,
this run on eecec49b8c31 (`base_verdict` is byte-identical between them, A26.8). Not hidden: two sessions (the orchestrator,
#11492, and t1110-reviewer, #11503) had already seen the control read PASS in rehearsals on this tip, so the counted run is a
confirmation under fixed terms; and the caller set no `CUDA_VISIBLE_DEVICES` for it, so the device was whatever the host
gave (A25.4 fixes no device; the readings are tick counts). **This is reach, not charge and not cost.**

## 5. A base build on a D14-written home (PREREG A30 to A34; MEASURED once, at ONE scale)

Scope of everything in this section: ONE home, ONE seed (7), a base session of 60 ticks with no night. One pre-registered run
(`d14_base_read.py` a8b4788cd711; started 2026-11-11 13:14:58 -06:00; rc 0, 111 s; log `base_read.log` sha256
8b5de7e527bcfe14cff29b0863be69f59ccf702421c5c417c8b5f4301dec1778; re-counted by both reviewers, #11577, #11578). Every validity
condition held: the D14 build hydrated 37 events from its own copy of the home, the base build hydrated 37 from a home it wrote
itself, and the probe child saw a clean boot on both builds.
- **At that scope the base build could not use a home a D14 brain had written.** Its strict boot scan refused all 38 D14-written
  percept events as `unknown_encoder` (the base registry knows only width 64); the receipt read not complete (38 critical); its R2
  fault latch was set at boot (phase `reconcile`, cause `ValueError: R2 incomplete or mismatched same-pass receipt`) and still
  set after the 60 ticks; 0 events were restored; 27 feeds were refused in the 60 ticks while the 320-wide model was loaded (the
  cause of those refusals, and the number of feed ticks, were not measured).
- **After that session the D14 build still used the home.** It restored the 320-wide model (not 576) and hydrated all 37 events
  with no refusal. Its restore counted one skipped widening (`growth_widen_failures` 1 against 0 in the control). Inferred from
  that counter, not measured: the base re-saved the model without the tag and the D14 restore skipped it (c8b).
- **The "one-way door" is neither shown nor ruled out (A34).** A 60-tick session with no night cannot say what a base build does
  to the home when it runs long enough to flush its own growth or reach a night. It stays an open risk for the landing text.
- **Not measured:** any longer base session; more than one seed or home; that the latch closes the base's whole learner-event
  writer, chat events included (a static read, A32.5).
## 6. The neuter A/B: the grower READS the pool columns (PREREG A35 to A39; ONE run, three seeds)

One pre-registered run (`d14_neuter_ab.py` 28221998c546 on the detached e0958ec3 tree; 2026-11-11; rc 0 and 171 s as observed
by the orchestrator and re-counted by nobody, A39.3). Its log `nab_run.log`, sha256
5264b9b1d457515c88460b0cfe3c6cfea1f79dd8e36e882439137f7947f37db1, was re-counted blind by both reviewers (A39).
Scope: the default loop, CPU, seeds 0 to 2, 800 ticks. All three seeds valid; the two live runs of every seed agree on all
three outputs (the noise floor). With the pool's output held constant (FROZEN) an engine output differs from live in 3 of 3
seeds (accuracy in all three, units after the first night in two), so the row reads **CHARGED** as registered: the grower's
measured outputs change when the 256 pool columns are held constant. That is PREREG section 6's condition (the consumer is charged)
met AS REGISTERED (A39.2). It is not a claim that the pool improves anything, nor that what the grower reads is this pool's
information (a constant differs from any varying 256-vector).
Counted in that run and registered as nothing: the FROZEN arm's accuracy was higher than the live arm's in all three seeds
(by 0.15, 0.15, 0.35). No direction was registered and none could be read from three seeds (A39.1); it was carried to the
owner as an open risk, and section 7 is the test the owner then ordered (D-514, D-515).

## 7. The directional accuracy test: HARM (PREREG A40 to A48; a pilot, ONE guard, ONE sequential campaign)

**The question, one direction only:** is the grower's held-out accuracy LOWER with the live pool columns than with zero
columns? d = E(ZEROTAIL) - E(LIVE) per seed, E = the mean accuracy of refits 11 to 20; positive is the harm direction.
Tree e0958ec3 (detached, `lanes\d14-nab-e0958ec3`), CPU, 800 ticks, one child process per arm on a throwaway home.

- **Pilot (A40 to A42; seeds 100 to 123).** It measured the planning SD (0.186), showed the endpoint works (every refit scored
  on 60 held-out rows; the two live runs of a seed equal in 24 of 24), and showed that the grower's input feeds back into
  what the brain perceives in a minority of seeds. NOTHING in the pilot is a finding about the pool's effect.
- **Instrument (A43.2).** `d14_acc_dir.py`, sha12 d681d91f6acc (sha256 d681d91f6acca2ca803c91667de29c54c3dadc7286d719ddf8ee8ca193ff38aa),
  143 tests; functions written by the local model from the orchestrator's prompts and tests (A44.7 lists what is not the
  model's), every piece acked blind by both reviewers, the full pin by #12173 and #12175. It lives in the ticket folder, not
  in the repo; it is not part of the D14 stack.
- **Text before data.** A43 (campaign) and A44 (fold of both reviewers' text challenges #12180, #12181; closed #12186,
  #12188) were appended and agreed BEFORE the guard and before any seed numbered 200 or above.
- **The guard of record (A45; ONE run, exit 0).** A simulation of the decision rule on the 23 two-arm-valid pilot differences
  (`acc_guard_shape_23.json`, sha256 cd1a338b...fb3886a8; the list computed independently by both reviewers), 10,000
  simulated campaigns per rate: delta fixed at **0.035** (the guard's sequential mde 0.0341, the smallest effect with power .8 at
  240 valid seeds, rounded UP to the 1/600 grid); the five
  planted nulls read .031 to .048 against the bar .0544; the re-run power .826 against the floor .796. Out file
  `acc_guard_a43.json`, sha256 ede654af04f3b808fa52f2e1f1da8d88011446e35f55f360659790c5ce69d1fd; recounted equal by both
  (#12196, #12197). The boundaries use alpha 0.03 because on this shape boundaries at .04 read about .054 to .063 (above the bar) and at .035
  about .049 to .0555 with one of two guard pre-runs failing; the CLAIM stays one-sided .05 (A43.4).
- **The campaign (A47, corrected by A48; ONE campaign).** Seeds 200 to 338 in order, 139 attempts, 120 VALID under the
  two-arm rule, 19 void. At the first registered look (120 valid seeds) the tree's own `seq_record` returned **harm**: t 10.61
  against the boundary 2.91; 99 of 120 seeds with d above zero (minimum 60). File `acc_campaign_a43.jsonl`, sha256
  fa0caa924c0475396b24ab0cd1c5f0705fc744ac598f62884c99c0c50a84c2b5. Both reviewers recounted every number blind with their
  own code and re-ran `seq_record` on the stored d: the decision is reproduced (#12223, #12225).
- **The registered reading.** On the D14 tree at e0958ec3, CPU, 800 ticks, 145 to 339 training rows against 320 features, 60
  held-out rows per refit, the grower's held-out accuracy (mean of refits 11 to 20) is lower with the live pool columns than
  with zero columns by **0.1249** (mean E(LIVE) 0.6400, mean E(ZEROTAIL) 0.7649; observed SD 0.1289; 120 valid seeds of 139
  attempts; two-sided 90 percent t interval 0.1054 to 0.1444, NOT adjusted for the sequential stopping). The sign is not in
  doubt for these seeds; the size is an overestimate by an unknown amount (a mean read at an early stop on a crossing).
  Scale of it: 3.6 times delta, and about 27 percent of the 0.46 by which the zero-column grower beats the constant-input
  control (BLIND, 13 seeds; descriptive only: a 120-seed mean beside a 13-seed mean, different seed sets).
- **Selection, said plainly.** The valid set excludes 13 seeds in which the zero-column arm changed the label stream and 6
  seeds fed 401 or more ticks (19 refit rows instead of the registered 20; found during the campaign and disclosed in A46
  with no rule changed). The labelled secondary reading on all 133 seeds whose two arms are each valid gives 0.1228, and on
  the 13 label-stream voids alone 0.1038: the effect is not confined to the selected seeds.
- **What it does NOT show.** Why. "256 live columns act as noise features against a few hundred training rows" is one
  possible reading among others; the arms that could separate causes (FROZEN, SHIFTED, OTHERSEED) were pilot-only. Nothing
  about another scale, tick count, tree or readout, and nothing about the base tree at width 64. The pilot's two-arm mean
  (0.081, 23 other seeds) has the same sign; the campaign is not described as a replication of it.
- **Consequence: NONE WAS REGISTERED (owner D-515, "Decide at the result").** The result was put to the owner 2026-11-12.
  POLICIES P8 amendment item 4 says "A **measured harm** (past its pre-registered bar in the harm direction) is deleted
  without a re-test." and, in the same item, "Owner-drawn P4d parts are never deleted on a null; they still get a
  NULL-RECORD." Which governs a measured harm of the D14 pool is the owner's decision and is OPEN at this writing. Nothing
  in the D14 stack was changed because of this result.

## 8. Stated, not done

PREREG section 7's cost pairs (the tick cost; HEAVY, an integrator opened for it, the owner's window): not run; the
per-feed cost is unmeasured. The compose gate is owed. The P crc pin is self-derived (guards drift, not correctness). A
base session on a D14-written home longer than 60 ticks (a growth flush, a night) is not read (section 5). **The harm
result of this file's section 7 is a measured harm at the tested scale: on the 120 valid seeds of the one campaign (tree
e0958ec3, CPU, 800 ticks) the default D14 would switch on lowers the grower's held-out accuracy by a measured 0.12 (an
overestimate by an unknown amount). No consequence is registered. Whether it bars landing D14, and what follows (delete,
re-test at another scale, change the wire, or land with the cost stated), is the owner's call and is not made here.** The stack must not land alone or before ARC7 closes and the owner gives the push go
(D-486 Q1).

Settled since the earlier version of this list: the two rulings A26.7 left open (PREREG A27.2, A27.3, with A28.5 as corrected
by A29: the zero tail after a refused width change is permanent by design; the blocked flush and `_keep_refused` both
stay); the A4.2 call-site list is re-pinned on the tip (A28: 118 `.tick(` sites on the base and on e0958ec3, equal with
line numbers stripped).