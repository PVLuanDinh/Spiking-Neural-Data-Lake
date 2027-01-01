# SNDL — THE FINALIZED DEVELOPMENT PLAN AND SESSION GUIDE (2026-09-02)

**Combined amendment, 2026-09-22:** this remains the plan of record. The B/R/A workstreams
below combine the owner's Brian2 migration, durable pattern recall/reinforcement/earned growth,
and simulated-annealing request with the existing N workstream (Navier-Stokes + LSM). Start at
"Combined architecture and execution order" in Part D. FR-037-FR-040, SC-015-SC-018 and
T101-T107 track the additions; T096-T100 retain their identities. These additions are planned
acceptance/implementation work, not evidence that the complete architecture already operates.

**Owner amendment, 2026-09-23:** the G workstream (Part D, "G workstream") enters the owner's
grow-into-the-liquid proposal as gated experimental rows, G0 (the chat-channel repair) first within G,
G1 alongside it; program priority stays the owner's. FR-041, SC-019 and T108-T114 track it; like B/R/A/N it is planned work, not evidence that any of
it operates, and it is not a policy (POLICIES.md P2's corollary).

**Owner amendment, 2026-09-25 (supersedes the paragraph above where they conflict):** the owner's SNDL-Engine
structure (`evidence/engine-structure-2026-09-25.md`) replaces the 2026-09-23 reading. The G workstream is now the
engine: two networks (the brain and a separate liquid reservoir), brain-to-reservoir weight transport until its own
measured failure (POLICIES P4d's null rule), brain-tuned readout neurons with a return path, grow-attempt-repeat paused at a budget,
solve-then-sleep prune and save, the reservoir's state in the lake and rebuilt at start, and the organizing unit
"grown columns on an anatomical map". POLICIES.md records it as the PROVISIONAL directive P4d (a disclosed session
call). Rows G0-G9, FR-041's and SC-019's dated notes and T108-T117 track it; it is still planned work, not evidence
that any of it operates.

**Astra's recommendation, saved on the owner's 2026-09-27 instruction (the owner's words are quoted in
P4d):** the structural snapshot is a starting reference, not a permanent freeze on learning. The brain
must be able to improve retained capability during extended, human-sleep-inspired bouts through synaptic
plasticity and validated structural remodeling, with every plastic circuit eligible and change selective
(P4d's scope governs; G6's anatomical, safety, validation and retention limits bind). A grown column-sized batch is reusable by multiple tasks; its problem ID
is lineage, not exclusive ownership. The dated [Astra assessment](evidence/astra-architecture-2026-09-27.md)
records the biological limits, candidate ports, controls and test design. P4d, R2/R3, G3 and G6
below carry the binding acceptance changes; no present implementation or sleep benefit is claimed.

**Owner amendment, 2026-12-11, the goal:** three owner sentences from the project chat stand side by side here, and
this plan ranks none of them. On 2026-12-05 at 08:35Z: "The brain grows and become more intelligent, an Artificial
Intelligence capable of performing Recursive Self Improvement and can be work towards Artificial General
Intelligence by never forgetting". On 2026-12-05 at 08:36Z: "Apply the recursive part to the SNDL Engine plan right
now and make it the most important goal". On 2026-12-11 at 03:20 CST: "Proceed with the revised SNDL Engine plan,
save that plan as the ultimate goal". The two of 2026-12-05 are as quoted in section 0 of
`evidence/rsi-top-goal-amendment-DRAFT-2026-12-05.md` on draft PR 28, not on `main`. The plan of record stays this
file, with the engine design `evidence/engine-design-review-1210/engine-design-2026-12-10.md` (draft d2.8) as its
register of where each row stands. If the sentences ever pull apart on a concrete choice, that choice goes to the
owner. The amendment moves no row's status and is not evidence that any of the plan operates. Its wording follows
the conditions reviewers A and B set on 2026-12-11 (notes N29 and N31 in
`evidence/engine-design-review-1210/pack/RELAYS-coordinator-1211.md`); they have not read this paragraph.

**This file lives at `specs/022-unified-brain-arc/PLAN-FINAL-2026-09-02.md`. Read all of it before doing
anything. It is written so that a fresh session of Claude Fable 5.1 or Claude Opus 5 with no memory of the
project can pick the work up at any phase and carry it correctly.** It consolidates the trajectory audit's
§8 roadmap (`evidence/trajectory-audit-2026-09-01.md`; ranks 1, 1b, 2a, 2b, 2c are now MEASURED) and the
remainder of specs/022 (US3 T062–T071, US4 T072–T083, Polish T084–T087) into one ordered program.
`tasks.md` keeps every task id; this document owns ORDER, GATES and REDS. **RATIFIED by the owner in chat
on 2026-09-02** (O1–O5 authorized verbatim; audit §9 item 4 satisfied), so it binds. It went through the
same three-lens adversarial panel that reviews code, twice, before landing; the fold of the second round
is battery-verified, not re-panelled.

**Landing prerequisite, met (P4c amendment: a build that has not reached `main` is not a build this project
can claim):** this document cites rank 2b (`evidence/s2b-growing-learner-lake-record.md`, landed at
ef5ca0cb) and rank 2c (`evidence/s2c-rotating-stream-refused.md`, landed at e68f8b80 with `tasks.md` row
A2c flipped to REFUSED ON MEASUREMENT). Both preceded this plan (4f20a7e8) on `main`, so every sentence
here about them is about `main`.

---

## PART A — HOW TO WORK HERE (the session protocol; nothing below is optional)

### A.1 What this project is

A spiking neural "digital brain" (`src/snn_data_lake/`, ~100 modules organized by anatomy: cortex,
hippocampus, basal_ganglia, amygdala, cerebellum, brainstem, thalamus, neuromodulation, plasticity,
substrate) whose ONE durable memory is a single append-only lake (`brain_lake.bin`, tagged records) and whose
drive is an always-on daemon (`engine/learn_daemon.py`, cockpit at http://127.0.0.1:8137/). The stated
goal is a brain that builds itself from one neuron toward and beyond human scale, with general intelligence
as the target and sentience pursued without being claimed. Growth is EARNED (a unit stays only if it lowers
held-out error), learning must be local (e-prop, not backprop), every mechanism must charge behaviour or be
retired, and every claim ships with a control and a red that can fail. *DATED 2026-09-25 (owner; POLICIES P4d):
the anatomy-named packages above are CODE layout, not the brain's anatomy. The brain's regions or columns are labels
on its grown neurons, placed on an anatomical map (G7), and G8 reorganizes the packages to the engine's components
(growth, reservoir, readout, sleep, lake).*

### A.2 The governing text, in precedence order

1. The owner's words in chat.
2. `docs/POLICIES.md` — P0–P8 and the cross-cutting invariants. READ THE FILE, not a summary, at the start
   of every session: P2 (one mechanism survives; port the unique capability first), P3 (reachability is not
   charge; a wire that does not charge is reverted), P4/P4b (one brain, one lake; "it persists" is a claim
   about a NEW process), P8 (a reachable RED, a control that is not the method, per-item attribution,
   disclosure, deletion on a null), the invariants (verify-first; runtime evidence outranks static reading;
   ONE change per commit with the full gate green; implement a gate and COUNT its output before the rule
   lands; cite the SYMBOL not the line).
3. This document (order, gates, reds), then `specs/022-unified-brain-arc/{spec,plan,tasks}.md` and
   `SYNTHESIS.md` (its §3 is the stage ordering, §3.5 the migration rules).

### A.3 Standing rules that never relax

- **The safety envelope**: `brainstem/reflex.py`, `serial_arm.py`, `so101_arm.py`, `arm_config.py`,
  `interpreter.py` change ONLY with explicit owner approval in chat, and the MuJoCo scene and its loaders
  live inside two of them (`arm_config.py`, `so101_arm.py`), so a scene change is an envelope-approval
  event. Every motor command flows through `So101Arm.apply()`. **The E-STOP latch (`estop.latch` under the
  lake home) is cleared ONLY by a person at the cockpit. Never clear it, never command motion around it.**
- **Never write to the live lake** (`C:\Users\vinhl\.snn_data_lake\brain_lake.bin`) from a test or a probe:
  build brains under `substrate.home.throwaway_home()` with `make_brain(seed, persist=False)`, or under an
  isolated `NORD_HOME` temp dir for restart proofs. Never stand up a second brain against the live lake.
- **MODELS: THE NEWEST, THE CHEAPEST PRACTICAL PER TASK** (owner 2026-09-24, verbatim: "use the newest models,
  GPT-6 Astra, GPT-6 Sol, GPT-6 Luna, and Claude Opus 5.5 for whatever task is practical to save token usage";
  it supersedes the 2026-09-08 "Fable 5.1 orchestrates, Opus 5 executes" rule and the 2026-09-22
  `gpt-6-astra`/`high` executor pin). Claude Opus 5.5 orchestrates: routing, planning, folding a panel, the
  record, every commit, the push, and the final verification that never delegates; the OWNER sets that model,
  since Claude cannot flip its own main model mid-session. Codex executes a bounded brief (files, acceptance,
  validation; one writer at a time; envelope work never delegated) and writes the read-only closing report:
  `gpt-6-luna` for mechanical edits and checks, `gpt-6-sol` for builds and folds, `gpt-6-astra` for design
  reads and debates; *(2026-09-30, owner: "use Codex 6.1 sol for review")* every review read -- panel lenses,
  refuters and the closing report -- runs on `gpt-6.1-sol`. A spawned Claude worker passes **`model: 'sonnet'`**
  where Sonnet is adequate (owner 2026-09-28: "Use Sonnet 5.5 for appropriate work to save on tokens") and
  `'opus'` only for judgment reads (a session reading; omitting `model:` inherits). Codex runs on the Codex desktop app's engine, on the ChatGPT
  subscription only (owner 2026-09-24: "Use octopus to use the codex app on my desktop with the monthly
  subscription only"), dispatched through claude-octopus. Measured 2026-09-24 on one account within one
  minute: that engine runs all three GPT-6 models on the subscription, while the older npm Codex CLI returned
  HTTP 400 for Sol and Luna -- the gate is the client version, not the account. The machine-local launchers
  are named in the operator's protocol.
- **ADVISOR AND VERIFY LOOP** (owner 2026-10-01: "save the advisor fable command and the VERIFY.md to SNDL
  protocol"). The owner may type `/advisor fable`, which gives the session an advisor backed by Fable 5.1;
  when present, the orchestrator consults it after orienting and before declaring done, reproduces any number
  it reports before acting on it, and never lets it stand in for the panel, the closing report or the battery.
  Before telling the owner a change works, the operator runs the machine-local verify skill
  (`.claude/skills/verify/`, git-ignored, so outside every P4c gate -- tracking or governing it is the
  owner's open call): a brain on a throwaway `NORD_HOME`, `/api/state` and one chat turn,
  a stop, then proof that neither the live home nor the checkout was written (its first run found the daemon
  writing telemetry into the checkout, fixed in `79bd75c9`, recorded at `4e696357`); for a docs change, the four fast doc gates. A
  verify red is attributed, never re-run until green; verify never replaces the battery and is never named as
  a commit's verification.
- **One change per commit; one full battery per pushed ARC, on its stacked head** (owner rule 2026-09-02,
  POLICIES' "Gated + reversible" amendment). Every commit names the battery that verified the head it was
  pushed under; a red on the head is attributed per stage per commit, never by whole re-runs.
  *DATED 2026-10-02, owner chose 'Stack 2-4 arcs/battery' from the session's options:* the owner's 2026-09-10 rule
  stands -- two to four arcs, each with its own panel and fold, share ONE battery on the stacked head before one push;
  a single-head campaign closes its stack, and an arc the work queue marks to push alone (the docs-only arc, G8-3) does.
- **Commit messages carry NO attribution trailer** (owner, 2026-09-03, superseding the session-model
  trailer rule this line used to state). `attribution: {commit: "", pr: ""}` in `~/.claude/settings.json`
  enforces it mechanically rather than by remembering; the rule is kept written down here because the
  setting is machine-local and this file is the tree's copy of the protocol.
- **Suggested-fix chips and open tasks are a COMPLETION GATE** (owner, 2026-09-03, strengthening the
  2026-08-31 rule that made them pre-authorized). **This bullet is the authoritative text of the
  rule**; the curated memory file `feedback-chip-fixes-preauthorized` points here and carries only
  machine-local gloss. Chips are fixed AUTONOMOUSLY, and **no arc, task or session is declared done
  while a chip or an open task remains.** Filing a chip is deferral, not closure — the session that
  raises one owns it. Two honest-sounding reasons had been ending arcs with chips open ("out of this
  arc's one-change-per-commit scope" and "a `src/` change owes its own panel"); both were true and
  neither made the work done.
  - **Fix them under the full rhythm, not around it** — a chip touching `src/` still owes its own arc,
    so the gate is that the queue empties, not that the rhythm is skipped to empty it.
  - **Before saying done, ENUMERATE** open chips, background tasks without a terminal verdict, and
    anything the session itself deferred; report that list or report it empty. A panel fold stated in
    its commit as battery-verified only is CLOSED by that disclosure per A.4 step 4, not open — that
    is the one deferral this document already grants and this rule does not withdraw it.
  - **The rule must never reduce the number of chips FILED.** An unfiled defect is strictly worse than
    an open one: a dismissal at least leaves a reason, and an open chip is visible. If a defect is
    found and the queue cannot absorb it this arc, FILE IT and escalate the queue to the owner — do
    not decline to notice. Making an empty queue a completion condition pays a session to look away,
    and that is the failure this clause exists to price.
  - **Dismiss a chip only when it is genuinely closed** (fixed, or measured moot), with the reason,
    and cite the chip id at the fix site. The only clean exit that is not a fix is an explicit owner
    deferral — ask, do not assume scope.
  - **UNMECHANIZED, and the debt is named rather than left implicit.** The durable record is
    START-HERE's `Open chips:` line plus the arc's route-ledger entry: a session reporting the queue
    empty writes that line empty in the same act. The gate this owes, when built, reads those two
    records against the chip system and reds on disagreement — and per the cross-cutting invariant it
    is built and its output counted BEFORE it is promoted to a rule.
  - The A.3 carve-outs above are unaffected — the five `brainstem/` envelope files and the E-STOP.
    **Extended here:** anything irreversible outside the repo (a force-push, a published artifact, an
    external deletion) is likewise raised, never auto-landed.
- **Launch sessions from `D:\AI-project`, not the repo subdir** (the memory tools key on that cwd). The
  curated memory store is `C:\Users\vinhl\.claude\projects\D--AI-project\memory\` (its `MEMORY.md` index
  auto-loads; its START-HERE file is the per-session protocol and points back here).

### A.4 The per-task rhythm (every landing this year followed it; do not shortcut a step)

1. **Orient**: read POLICIES' binding sections; `graphify query "<question>"` for architecture;
   `graphify-out/SRC_INVENTORY.md` for what exists; **before building any capability run
   `node C:\Users\vinhl\.claude\hooks\graph-exists.js "<capability>"`** — a P2 incumbent you did not name is a
   defect the review will find.
2. **Pre-register**: write the evidence file's Protocol section (arms, statistic, bar, controls, the
   disposition on a null) BEFORE the first run. Every seed-paired red states S, the statistic (paired
   one-sided t, bar 1.895 at 7 d.f. for S = 8, α = 0.05), ties counted, and reports the rule's permutation
   false-positive rate beside the verdict. Never normalize by a quantity a control destroys (obs #105).
   Build any oracle arm at the mechanism's own input contract (rank 2a: a one-step lag bug read as a null).
3. **Build**, then **measure** in isolated processes (one arm per subprocess, cached per arm, 4 workers).
   Every harness and the battery run under the repo venv from the repo root:
   `PYTHONUTF8=1 PYTHONPATH=src .venv-lake/Scripts/python.exe <script>` (Python 3.14 free-threading; the
   venv works from a plain shell today — O2 below concerns only the logon launcher's preflight). The
   archived templates are `rank2a/rank2_ab.py`, `rank2b/rank2b_charge.py`, `rank2c/probe_chains.py` and
   `rank2c/probe_fixed_vs_rotating.py` under the memory store's `archive/audit-2026-09-01/`.
4. **Panel**: one per ARC — three lenses (instrument / policy-honesty / integration) via the Workflow
   tool on the frozen stacked tree; every finding must be reproduced by a command; fold the findings (as a
   further stacked commit); the fold is either re-panelled or stated in the commit as battery-verified
   only. Do not edit the tree while a panel reads it, and no panel agent builds a brain or renders while a
   battery runs (a frozen tree is not a frozen machine).
5. **Battery**: one per ARC, in its own detached command on the frozen stacked head (≈ 60–70 min; the Bash
   tool's 10-minute cap kills it inline, so launch it detached and poll). It OPENS with the execution
   record: `policy_manifest --assert` first (the previous record must name the pushed head or its parent —
   a push that skipped its battery reds here), then `--certify` (runs the policy gate commands and writes
   the record for THIS head). The literal command (`$B` = an output dir outside the repo):

   ```bash
   cd /d/AI-project/spiking-neural-data-lake; export PYTHONUTF8=1 PYTHONPATH="$(cygpath -w "$PWD/src")"; B="<output dir>"; mkdir -p "$B"; PY=.venv-lake/Scripts/python.exe; git fetch -q origin; git status --short > "$B/tree.txt"; git diff HEAD --stat >> "$B/tree.txt"; $PY -m snn_data_lake.gates.policy_manifest --assert > "$B/record_assert.txt" 2>&1 || { echo "RECORD-ASSERT RED: the previous push has no battery record -- battery halted"; exit 1; }; $PY -m snn_data_lake.gates.policy_manifest --certify > "$B/certify.txt" 2>&1; echo "certify rc=$?"; $PY -m ruff check . > "$B/ruff.txt" 2>&1; echo "ruff rc=$?"; $PY -m ruff format --check . > "$B/ruff_format.txt" 2>&1; echo "ruff-format rc=$?"; $PY run_selfchecks.py > "$B/selfchecks.txt" 2>&1; echo "selfchecks rc=$?"; tail -n 3 "$B/selfchecks.txt"; $PY -m pytest -q -p no:cacheprovider > "$B/pytest.txt" 2>&1; echo "pytest rc=$?"; tail -n 3 "$B/pytest.txt"; for m in dormancy_gate method_dormancy_gate region_charge_gate growth_coverage_gate manifest_gate determinism_gate replay_gate envelope_hash_gate policy_manifest gradient_claim_gate eprop_transport_gate import_manifest replication_guard capability_bar immortal_retention conclusion_protocol; do $PY -m snn_data_lake.gates.$m --assert > "$B/$m.txt" 2>&1; echo "$m rc=$?"; done; echo BATTERY_DONE
   ```

   Green = every `rc=0`, every self-check passed (the runner prints `N/N self-checks passed` and, since H1,
   `6/6 tools gates passed`), pytest coverage above the 70 % bar (90.7 % today). After a green battery the
   regenerated `tools/policy_certification.json` is committed as the arc's last commit ("execution record:
   battery #N on <head>") and the arc is pushed. A red in any stage stops the push; a red you cannot
   attribute to one commit (re-run that STAGE per commit in a worktree) is a finding.

   *(2026-10-02, owner: "add the docs-only battery rule"; POLICIES' "Gated + reversible" amendment of that
   date; evidence `evidence/docs-only-battery.md`.)* Two changes to this step:
   - **(a) Every full battery runs its pytest under the reader instrument and builds the map.**
     - Before pytest, run `$PY -m snn_data_lake.gates.docs_only_battery --install-hook`.
     - Export `SNDL_DOC_AUDIT` (an `audit` dir under `$B`) and `SNDL_DOC_AUDIT_ROOT` (the repo) for the pytest
       stage only.
     - After pytest, run `--build-map` on that dir as a stage of its own. A stale installed hook reds it.
     - The record commit carries `tools/policy_certification.json` and `tools/doc_reader_map.json` together.
     - A battery run without the instrument leaves the map stale. Every later docs-only run then refuses until a
       full battery rebuilds the map.
   - **(b) The docs-only battery.** An arc whose diff against `origin/main` touches only `*.md` may instead run
     `$PY -m snn_data_lake.gates.docs_only_battery --run "$B"` and push on its green.
     - It takes about 50 min instead of about 2 h 15 min.
     - It runs the whole pytest when a changed file is read at collection, as `docs/POLICIES.md` is.
6. **Commit** (one change per commit, stacked within the arc), **push the arc**, then **poll the daemon**: it
   exits on a new commit and its supervisor relaunches it on the new build (`chat_learn.log` prints
   `head=<hash>`); `GET /api/state`; one chat via `/api/chat`. Record the observed drop or gain; never
   smooth it.
7. **Close out**: route-ledger line, task-observer observation(s), memory START-HERE + handoff, the audit
   artifact republished if the audit doc changed.
   *DATED 2026-10-02, owner chose 'Commit, cite the finding' from the session's options:* a plan step made stale by
   a finding or a source gets a dated note beside it in this house style, naming the finding's hash or the source,
   landed as ONE docs commit at the head of the arc's stack; never a silent rewrite. Adding, removing, merging or
   reordering a row stops for the owner.

Measured cost per ARC: one panel (≈ 25 min) + one fold + one battery (≈ 60–70 min), plus a re-run when the
head reds; commits inside an arc cost only their build and local checks. Before the batched rule every
commit paid the full ≈ 2 hours, which is what the owner's 2026-09-02 amendment removed.

### A.5 Where things are (the map a fresh session needs)

| what | where |
|---|---|
| the brain, the wake/sleep tick, the answer path | `engine/brain.py` (`Brain`, `_wake_tick`, `_sleep_tick`, `_safe_ctx`, `respond`, `state()`, `_flush_growth`, `_flush_prototypes`, `make_brain`) |
| the arm loop (perception → prototype category → action; the JEPA world model; curiosity) | `engine/autonomous_loop.py` (`AutonomousArm.step`, `_context_pattern`, `learner`, `q`, `coverage_reward`, the arm's own `_autotelic_goal_thresh` latent-goal gate) — not an envelope file |
| the persisted grower | `growth/neurogenesis_engine.py` (`NeurogenesisSelfImprove.observe/tick/_refit`, `growth_state_bytes/restore_growth_state`, `baselines`), `growth/ng_snn.py` (`NGSNN.fit`, `prune_unearned`) |
| the growth stop | `growth/growth_stop.py` (`GrowthStop.should_grow`, reads the |LP| facade through `_LPRoute`) |
| the |LP| facade (Chain B) and the curiosity producer (Chain A) | `growth/learning_progress.py` (`LearningProgress.lp/lp_all`), `faculties/spiking_curiosity.py` (`SpikingCuriosityDrive.learning_progress`, `SpikingCurriculum`); Chain A's telemetry keys on `Brain.state()`: `curiosity_mag`, `neuromod_acetylcholine`, and `Brain._lp_mean`; Chain B: `state()["learning_progress"]["cortex"]` |
| prototype learners (ART-style) | `growth/growing_learner.py` (`GrowingLearner.observe/state_dict/load_state_dict`) — seven live construction sites in five modules (`autonomous_loop`, `brain` ×3, `affect_integrator`, `lifelong_consolidation`, `similarity_sized_growth`; the audit counted eight including a comparison harness) |
| goals | `faculties/autotelic_goals.py` (achieved-outcome buffer, HER, competence-progress goal babbling) is reached ONLY from the sleep tick, persist-gated, through `sleep/nightly_skills.py::_autotelic_step`, and runs on the module's own 2-D toy grid — never on the arm; `growth/learning_progress.GoalStore` (`_T_GOAL`) has ZERO callers; T076's `basal_ganglia/curriculum.py` does not exist yet |
| plasticity palette (local rules) | `plasticity/` (Hebbian/STDP, homeostatic, LPL spine, three-factor extensions, `rule_composer`'s production census, `inhibitory_stdp` live on the tick), `plasticity/eprop_kernel.py` (surrogate-gradient batch trainer + `bptt_grads` reference — NOT a per-tick rule), online local readouts `readout/laminar_local_readout.py::observe`, `growth/similarity_sized_growth.py::FrozenExpert` |
| the lake | `substrate/home.py` (`save_state/load_state` `_T_STATE`, `save_growth/load_growth`, `throwaway_home`, `home()` reads `NORD_HOME`), `substrate/binlog.py` (`BinLog`), `substrate/lake_engine.py` (`SynapseDelta`, `AppendBudget` — no live caller yet), `lake_segments.py`, `lake_index.py`, `neuro_chip_stream.py` (shard discipline) |
| the substrate tick | `reservoir/kernel_tick.py` (`KernelTick._deliver_and_rotate`), `reservoir/kernel_state.py` (SoA, T013), dormancy-exempt `wire` today; `gates/perf_baseline.py` (`--record/--assert`; T065's `tools/perf_baseline.py` path is stale — the p4c ratchet refused `tools/` at T001) |
| anatomy | `connectome.py`, `engine/wiring_manifest.py` (36 ports, 19 edges declared), `engine/signal_ring.py` (`SignalRing`, `JoinConsumer`); nine modules carry a `_*_consumer_factory` (`evidence_accumulation`, `r_stdp`, `interoceptive_relay`, `interoceptive_integration`, `region_coherence`, `astrocyte_modulation`, `percept_surprise`, `task_set`, `reentrant_workspace`) |
| perception | `sensorimotor/eprop_nmnist.py` (frozen encoder; `models/eprop_nmnist.pt` is gitignored), `models/nmnist_pack.npz` (tracked 256 frames), `data/nmnist_cache/*_T15/*.hdf5` (local, 10k test / 60k train), `faculties/percept_surprise.py`, `sensorimotor/afferent_boundary.py` |
| instruments and gates | `substrate/*_gate.py`, `tools/*.py`, `tools/charge_probe.py`, `infra/brain_telemetry.py` (`PROVENANCE`), `infra/cockpit.py` (`/api/state`, `/api/chat`, `/api/all`); `REGIONS` in `snn_data_lake/__init__.py` |
| evidence and records | `specs/022-unified-brain-arc/evidence/*.md`; panel reports, harnesses and per-arm JSON archived under the memory store's `archive/audit-2026-09-01/` |

*DATED 2026-10-29 (cloud audit; the table above is not edited):* four entries above no longer match the tree at
`ee224e50`. (1) `_LPRoute` is a local class inside `Brain` (`engine/brain.py`, `class _LPRoute` inside
`Brain._growth_gate_verdict`), not in `growth/growth_stop.py`, which only names it in a comment. (2) The gates are
`gates/*_gate.py` (18 files since G8), not `substrate/*_gate.py` (none). (3) `GoalStore` has live callers
(`engine/brain.py` `_g9_birth_records`, `growth/growth_loop.py`, `growth/learning_progress.py`); "ZERO callers" is
stale. (4) `AppendBudget` has a live caller (`Brain` constructs it as `self._append_budget`); "no live caller yet"
is stale.

### A.5a Old-to-new module paths since G8 (generated by the G8 operator script, 253 rows)

Frozen evidence keeps its historical paths; this table maps each of them to the module's path since G8. The pre-G8 column omits `.py` on purpose, so a retired path is never read as a live citation.

<!-- generated by a5_map.py: 297 legacy modules, 253 moved by G8 -->
| module | pre-G8 path | path since G8 |
|---|---|---|
| `autonomous_loop` | `brainstem/autonomous_loop` | `engine/autonomous_loop.py` |
| `brain` | `cortex/brain` | `engine/brain.py` |
| `learn_daemon` | `substrate/learn_daemon` | `engine/learn_daemon.py` |
| `live_brain` | `cortex/live_brain` | `engine/live_brain.py` |
| `report_channel` | `substrate/report_channel` | `engine/report_channel.py` |
| `signal_ring` | `substrate/signal_ring` | `engine/signal_ring.py` |
| `wiring_manifest` | `substrate/wiring_manifest` | `engine/wiring_manifest.py` |
| `access_consciousness` | `cortex/access_consciousness` | `faculties/access_consciousness.py` |
| `acetylcholine` | `neuromodulation/acetylcholine` | `faculties/acetylcholine.py` |
| `action_gating` | `basal_ganglia/action_gating` | `faculties/action_gating.py` |
| `affect_core` | `cortex/affect_core` | `faculties/affect_core.py` |
| `affect_integrator` | `neuromodulation/affect_integrator` | `faculties/affect_integrator.py` |
| `affective_appraisal` | `amygdala/affective_appraisal` | `faculties/affective_appraisal.py` |
| `affective_memory` | `hippocampus/affective_memory` | `faculties/affective_memory.py` |
| `agency_monitor` | `cortex/agency_monitor` | `faculties/agency_monitor.py` |
| `allocentric_map` | `hippocampus/allocentric_map` | `faculties/allocentric_map.py` |
| `astrocyte_modulation` | `neuromodulation/astrocyte_modulation` | `faculties/astrocyte_modulation.py` |
| `autotelic_goals` | `cortex/autotelic_goals` | `faculties/autotelic_goals.py` |
| `brain_decision` | `basal_ganglia/brain_decision` | `faculties/brain_decision.py` |
| `claustrum` | `claustrum/claustrum` | `faculties/claustrum.py` |
| `competence_executive` | `cortex/competence_executive` | `faculties/competence_executive.py` |
| `connectome_router` | `thalamus/connectome_router` | `faculties/connectome_router.py` |
| `contrastive_episode_analysis` | `hippocampus/contrastive_episode_analysis` | `faculties/contrastive_episode_analysis.py` |
| `cortisol` | `neuromodulation/cortisol` | `faculties/cortisol.py` |
| `counterfactual_sim` | `cortex/counterfactual_sim` | `faculties/counterfactual_sim.py` |
| `cpg_oscillator` | `brainstem/cpg_oscillator` | `faculties/cpg_oscillator.py` |
| `crossmodal_binder` | `cortex/crossmodal_binder` | `faculties/crossmodal_binder.py` |
| `developmental_envelope` | `neuromodulation/developmental_envelope` | `faculties/developmental_envelope.py` |
| `divisive_normalization` | `cortex/divisive_normalization` | `faculties/divisive_normalization.py` |
| `dopamine_nuclei` | `midbrain/dopamine_nuclei` | `faculties/dopamine_nuclei.py` |
| `drive_reduction` | `neuromodulation/drive_reduction` | `faculties/drive_reduction.py` |
| `empowerment` | `neuromodulation/empowerment` | `faculties/empowerment.py` |
| `evidence_accumulation` | `basal_ganglia/evidence_accumulation` | `faculties/evidence_accumulation.py` |
| `executive_control` | `cortex/executive_control` | `faculties/executive_control.py` |
| `fear_conditioning` | `amygdala/fear_conditioning` | `faculties/fear_conditioning.py` |
| `forward_model` | `cerebellum/forward_model` | `faculties/forward_model.py` |
| `gain_adaptation` | `cerebellum/gain_adaptation` | `faculties/gain_adaptation.py` |
| `generalizing_novelty` | `neuromodulation/generalizing_novelty` | `faculties/generalizing_novelty.py` |
| `generative_self_model` | `cortex/generative_self_model` | `faculties/generative_self_model.py` |
| `global_workspace` | `thalamus/global_workspace` | `faculties/global_workspace.py` |
| `grid_cells` | `hippocampus/grid_cells` | `faculties/grid_cells.py` |
| `grid_place_map` | `hippocampus/grid_place_map` | `faculties/grid_place_map.py` |
| `gwt_deep` | `thalamus/gwt_deep` | `faculties/gwt_deep.py` |
| `habenula` | `epithalamus/habenula` | `faculties/habenula.py` |
| `hjepa_serve` | `cerebellum/hjepa_serve` | `faculties/hjepa_serve.py` |
| `homeostatic_drives` | `hypothalamus/homeostatic_drives` | `faculties/homeostatic_drives.py` |
| `interoceptive_arousal` | `medulla/interoceptive_arousal` | `faculties/interoceptive_arousal.py` |
| `interoceptive_integration` | `insula/interoceptive_integration` | `faculties/interoceptive_integration.py` |
| `interoceptive_relay` | `thalamus/interoceptive_relay` | `faculties/interoceptive_relay.py` |
| `intrinsic_motivation` | `neuromodulation/intrinsic_motivation` | `faculties/intrinsic_motivation.py` |
| `is_snn_forward` | `cortex/is_snn_forward` | `faculties/is_snn_forward.py` |
| `jepa_world_model` | `cerebellum/jepa_world_model` | `faculties/jepa_world_model.py` |
| `kb_ranking` | `cortex/kb_ranking` | `faculties/kb_ranking.py` |
| `language_acquisition` | `cortex/language_acquisition` | `faculties/language_acquisition.py` |
| `language_self_build` | `cortex/language_self_build` | `faculties/language_self_build.py` |
| `latent_q` | `basal_ganglia/latent_q` | `faculties/latent_q.py` |
| `learned_attention` | `cortex/learned_attention` | `faculties/learned_attention.py` |
| `learned_evc` | `cortex/learned_evc` | `faculties/learned_evc.py` |
| `locus_coeruleus` | `neuromodulation/locus_coeruleus` | `faculties/locus_coeruleus.py` |
| `metacognitive_monitor` | `cortex/metacognitive_monitor` | `faculties/metacognitive_monitor.py` |
| `microcircuit` | `cerebellum/microcircuit` | `faculties/microcircuit.py` |
| `mlp_q` | `basal_ganglia/mlp_q` | `faculties/mlp_q.py` |
| `mossy_relay` | `pons/mossy_relay` | `faculties/mossy_relay.py` |
| `multisensory_integration` | `midbrain/multisensory_integration` | `faculties/multisensory_integration.py` |
| `open_world_loop` | `hippocampus/open_world_loop` | `faculties/open_world_loop.py` |
| `percept_surprise` | `cortex/percept_surprise` | `faculties/percept_surprise.py` |
| `polychronization` | `cerebellum/polychronization` | `faculties/polychronization.py` |
| `prefrontal_executive` | `cortex/prefrontal_executive` | `faculties/prefrontal_executive.py` |
| `quality_diversity` | `cortex/quality_diversity` | `faculties/quality_diversity.py` |
| `raphe_serotonin` | `neuromodulation/raphe_serotonin` | `faculties/raphe_serotonin.py` |
| `reasoning_curriculum` | `cortex/reasoning_curriculum` | `faculties/reasoning_curriculum.py` |
| `recursive_tom` | `cortex/recursive_tom` | `faculties/recursive_tom.py` |
| `reentrant_workspace` | `thalamus/reentrant_workspace` | `faculties/reentrant_workspace.py` |
| `region_coherence` | `substrate/region_coherence` | `faculties/region_coherence.py` |
| `reticular_gate` | `thalamus/reticular_gate` | `faculties/reticular_gate.py` |
| `ring_attractor` | `hippocampus/ring_attractor` | `faculties/ring_attractor.py` |
| `rose_language` | `cortex/rose_language` | `faculties/rose_language.py` |
| `sc_deep_layers` | `midbrain/sc_deep_layers` | `faculties/sc_deep_layers.py` |
| `second_order_access` | `cortex/second_order_access` | `faculties/second_order_access.py` |
| `self_improvement_suite` | `cortex/self_improvement_suite` | `faculties/self_improvement_suite.py` |
| `self_model` | `cortex/self_model` | `faculties/self_model.py` |
| `set_points` | `hypothalamus/set_points` | `faculties/set_points.py` |
| `skill_builder` | `hippocampus/skill_builder` | `faculties/skill_builder.py` |
| `spiking_curiosity` | `neuromodulation/spiking_curiosity` | `faculties/spiking_curiosity.py` |
| `spiking_grid_can` | `hippocampus/spiking_grid_can` | `faculties/spiking_grid_can.py` |
| `spiking_jepa` | `cerebellum/spiking_jepa` | `faculties/spiking_jepa.py` |
| `spiking_pid` | `cerebellum/spiking_pid` | `faculties/spiking_pid.py` |
| `spiking_storage_prototype` | `hippocampus/spiking_storage_prototype` | `faculties/spiking_storage_prototype.py` |
| `superior_colliculus` | `midbrain/superior_colliculus` | `faculties/superior_colliculus.py` |
| `synfire_chain` | `cerebellum/synfire_chain` | `faculties/synfire_chain.py` |
| `task_set` | `cortex/task_set` | `faculties/task_set.py` |
| `theory_of_mind` | `cortex/theory_of_mind` | `faculties/theory_of_mind.py` |
| `theta_gamma_code` | `cortex/theta_gamma_code` | `faculties/theta_gamma_code.py` |
| `time_cells` | `cortex/time_cells` | `faculties/time_cells.py` |
| `vital_nuclei` | `medulla/vital_nuclei` | `faculties/vital_nuclei.py` |
| `vsa_reasoning` | `cortex/vsa_reasoning` | `faculties/vsa_reasoning.py` |
| `vsa_structure_mapping` | `cortex/vsa_structure_mapping` | `faculties/vsa_structure_mapping.py` |
| `wholistic_loop` | `cortex/wholistic_loop` | `faculties/wholistic_loop.py` |
| `wm_capacity` | `plasticity/wm_capacity` | `faculties/wm_capacity.py` |
| `amdahl_gate` | `substrate/amdahl_gate` | `gates/amdahl_gate.py` |
| `atlas_node_gate` | `substrate/atlas_node_gate` | `gates/atlas_node_gate.py` |
| `capability_bar` | `substrate/capability_bar` | `gates/capability_bar.py` |
| `conclusion_protocol` | `substrate/conclusion_protocol` | `gates/conclusion_protocol.py` |
| `determinism_gate` | `substrate/determinism_gate` | `gates/determinism_gate.py` |
| `doc_budget_gate` | `substrate/doc_budget_gate` | `gates/doc_budget_gate.py` |
| `dormancy_gate` | `substrate/dormancy_gate` | `gates/dormancy_gate.py` |
| `envelope_hash_gate` | `substrate/envelope_hash_gate` | `gates/envelope_hash_gate.py` |
| `eprop_transport_gate` | `substrate/eprop_transport_gate` | `gates/eprop_transport_gate.py` |
| `gradient_claim_gate` | `substrate/gradient_claim_gate` | `gates/gradient_claim_gate.py` |
| `growth_coverage_gate` | `substrate/growth_coverage_gate` | `gates/growth_coverage_gate.py` |
| `immortal_retention` | `substrate/immortal_retention` | `gates/immortal_retention.py` |
| `import_manifest` | `substrate/import_manifest` | `gates/import_manifest.py` |
| `lake_rebuild_gate` | `substrate/lake_rebuild_gate` | `gates/lake_rebuild_gate.py` |
| `manifest_gate` | `substrate/manifest_gate` | `gates/manifest_gate.py` |
| `method_dormancy_gate` | `substrate/method_dormancy_gate` | `gates/method_dormancy_gate.py` |
| `perf_baseline` | `substrate/perf_baseline` | `gates/perf_baseline.py` |
| `policy_manifest` | `substrate/policy_manifest` | `gates/policy_manifest.py` |
| `region_charge_gate` | `substrate/region_charge_gate` | `gates/region_charge_gate.py` |
| `replay_gate` | `substrate/replay_gate` | `gates/replay_gate.py` |
| `replication_guard` | `substrate/replication_guard` | `gates/replication_guard.py` |
| `safety_envelope` | `substrate/safety_envelope` | `gates/safety_envelope.py` |
| `selfcheck_cache` | `substrate/selfcheck_cache` | `gates/selfcheck_cache.py` |
| `adex_neuron` | `cortex/adex_neuron` | `growth/adex_neuron.py` |
| `alif_neuron` | `cortex/alif_neuron` | `growth/alif_neuron.py` |
| `arealization` | `cortex/arealization` | `growth/arealization.py` |
| `autapse_neuron` | `cortex/autapse_neuron` | `growth/autapse_neuron.py` |
| `basic_components` | `substrate/basic_components` | `growth/basic_components.py` |
| `brian2_backend` | `substrate/brian2_backend` | `growth/brian2_backend.py` |
| `cortical_prior` | `cortex/cortical_prior` | `growth/cortical_prior.py` |
| `dendritic_neuron` | `cortex/dendritic_neuron` | `growth/dendritic_neuron.py` |
| `function_preserving_growth` | `hippocampus/function_preserving_growth` | `growth/function_preserving_growth.py` |
| `growable` | `substrate/growable` | `growth/growable.py` |
| `growing_learner` | `hippocampus/growing_learner` | `growth/growing_learner.py` |
| `growth_program` | `cortex/growth_program` | `growth/growth_program.py` |
| `growth_stop` | `cortex/growth_stop` | `growth/growth_stop.py` |
| `h01_ingest` | `cortex/h01_ingest` | `growth/h01_ingest.py` |
| `heterogeneous_microcircuit` | `cortex/heterogeneous_microcircuit` | `growth/heterogeneous_microcircuit.py` |
| `hodgkin_huxley` | `cortex/hodgkin_huxley` | `growth/hodgkin_huxley.py` |
| `izhikevich_neuron` | `cortex/izhikevich_neuron` | `growth/izhikevich_neuron.py` |
| `learning_progress` | `basal_ganglia/learning_progress` | `growth/learning_progress.py` |
| `lif_neuron` | `cortex/lif_neuron` | `growth/lif_neuron.py` |
| `neurogenesis_engine` | `cortex/neurogenesis_engine` | `growth/neurogenesis_engine.py` |
| `neuron_zoo` | `cortex/neuron_zoo` | `growth/neuron_zoo.py` |
| `ng_snn` | `hippocampus/ng_snn` | `growth/ng_snn.py` |
| `placement` | `cortex/placement` | `growth/placement.py` |
| `resonate_and_fire` | `cortex/resonate_and_fire` | `growth/resonate_and_fire.py` |
| `similarity_sized_growth` | `substrate/similarity_sized_growth` | `growth/similarity_sized_growth.py` |
| `srm_neuron` | `cortex/srm_neuron` | `growth/srm_neuron.py` |
| `_mathutils` | `substrate/_mathutils` | `infra/_mathutils.py` |
| `brain_bundle` | `substrate/brain_bundle` | `infra/brain_bundle.py` |
| `brain_geometry` | `substrate/brain_geometry` | `infra/brain_geometry.py` |
| `brain_native_selfbuild` | `basal_ganglia/brain_native_selfbuild` | `infra/brain_native_selfbuild.py` |
| `brain_telemetry` | `substrate/brain_telemetry` | `infra/brain_telemetry.py` |
| `cockpit` | `substrate/cockpit` | `infra/cockpit.py` |
| `demo` | `substrate/demo` | `infra/demo.py` |
| `device` | `substrate/device` | `infra/device.py` |
| `drift_monitor` | `substrate/drift_monitor` | `infra/drift_monitor.py` |
| `nengo_bridge` | `substrate/nengo_bridge` | `infra/nengo_bridge.py` |
| `nir_export` | `substrate/nir_export` | `infra/nir_export.py` |
| `region_wiring` | `substrate/region_wiring` | `infra/region_wiring.py` |
| `self_build_loop` | `basal_ganglia/self_build_loop` | `infra/self_build_loop.py` |
| `self_mod_harness` | `substrate/self_mod_harness` | `infra/self_mod_harness.py` |
| `attention_schema` | `cortex/attention_schema` | `instruments/attention_schema.py` |
| `binding_instrument` | `thalamus/binding_instrument` | `instruments/binding_instrument.py` |
| `deep_stdp` | `plasticity/deep_stdp` | `instruments/deep_stdp.py` |
| `deep_stdp_latency` | `cortex/deep_stdp_latency` | `instruments/deep_stdp_latency.py` |
| `developmental_loop_brain` | `hippocampus/developmental_loop_brain` | `instruments/developmental_loop_brain.py` |
| `energy` | `substrate/energy` | `instruments/energy.py` |
| `episode_driver` | `substrate/episode_driver` | `instruments/episode_driver.py` |
| `everyday_battery` | `cortex/everyday_battery` | `instruments/everyday_battery.py` |
| `ignition_instrument` | `thalamus/ignition_instrument` | `instruments/ignition_instrument.py` |
| `integration_measure` | `cortex/integration_measure` | `instruments/integration_measure.py` |
| `memory_diagnostic` | `cortex/memory_diagnostic` | `instruments/memory_diagnostic.py` |
| `nef_compute` | `cortex/nef_compute` | `instruments/nef_compute.py` |
| `neuro_chip` | `substrate/neuro_chip` | `instruments/neuro_chip.py` |
| `neuro_chip_stream` | `substrate/neuro_chip_stream` | `instruments/neuro_chip_stream.py` |
| `neuronal_avalanches` | `cortex/neuronal_avalanches` | `instruments/neuronal_avalanches.py` |
| `paired_contrast` | `substrate/paired_contrast` | `instruments/paired_contrast.py` |
| `pool_selection` | `cortex/pool_selection` | `instruments/pool_selection.py` |
| `port_charge_probe` | `substrate/port_charge_probe` | `instruments/port_charge_probe.py` |
| `prior_drift_harness` | `cortex/prior_drift_harness` | `instruments/prior_drift_harness.py` |
| `report_order_probe` | `cortex/report_order_probe` | `instruments/report_order_probe.py` |
| `snn_mnist_stdp` | `plasticity/snn_mnist_stdp` | `instruments/snn_mnist_stdp.py` |
| `snn_mnist_stdp_genn` | `plasticity/snn_mnist_stdp_genn` | `instruments/snn_mnist_stdp_genn.py` |
| `world_red_probe` | `substrate/world_red_probe` | `instruments/world_red_probe.py` |
| `eprop_kernel` | `cortex/eprop_kernel` | `plasticity/eprop_kernel.py` |
| `naca` | `neuromodulation/naca` | `plasticity/naca.py` |
| `r_stdp` | `basal_ganglia/r_stdp` | `plasticity/r_stdp.py` |
| `valence_stdp` | `basal_ganglia/valence_stdp` | `plasticity/valence_stdp.py` |
| `growable_readout` | `hippocampus/growable_readout` | `readout/growable_readout.py` |
| `interaction_learning` | `cortex/interaction_learning` | `readout/interaction_learning.py` |
| `laminar_local_readout` | `cortex/laminar_local_readout` | `readout/laminar_local_readout.py` |
| `language_readout_slda` | `cortex/language_readout_slda` | `readout/language_readout_slda.py` |
| `online_readout` | `hippocampus/online_readout` | `readout/online_readout.py` |
| `predictive_coding` | `cortex/predictive_coding` | `readout/predictive_coding.py` |
| `snn_classifier` | `cortex/snn_classifier` | `readout/snn_classifier.py` |
| `snn_moe_classifier` | `cortex/snn_moe_classifier` | `readout/snn_moe_classifier.py` |
| `tempotron` | `cortex/tempotron` | `readout/tempotron.py` |
| `cortical_microcircuit` | `cortex/cortical_microcircuit` | `reservoir/cortical_microcircuit.py` |
| `criticality_regulator` | `plasticity/criticality_regulator` | `reservoir/criticality_regulator.py` |
| `kernel_state` | `substrate/kernel_state` | `reservoir/kernel_state.py` |
| `kernel_tick` | `substrate/kernel_tick` | `reservoir/kernel_tick.py` |
| `neural_sampling` | `cortex/neural_sampling` | `reservoir/neural_sampling.py` |
| `recurrent_pool` | `cortex/recurrent_pool` | `reservoir/recurrent_pool.py` |
| `spontaneous_activity` | `substrate/spontaneous_activity` | `reservoir/spontaneous_activity.py` |
| `afferent_boundary` | `substrate/afferent_boundary` | `sensorimotor/afferent_boundary.py` |
| `arm_bridge` | `brainstem/arm_bridge` | `sensorimotor/arm_bridge.py` |
| `arm_hardware` | `brainstem/arm_hardware` | `sensorimotor/arm_hardware.py` |
| `closed_loop` | `brainstem/closed_loop` | `sensorimotor/closed_loop.py` |
| `corpus_stream` | `cortex/corpus_stream` | `sensorimotor/corpus_stream.py` |
| `efferent_boundary` | `substrate/efferent_boundary` | `sensorimotor/efferent_boundary.py` |
| `eprop_nmnist` | `cortex/eprop_nmnist` | `sensorimotor/eprop_nmnist.py` |
| `eprop_shd` | `cortex/eprop_shd` | `sensorimotor/eprop_shd.py` |
| `esp32_encoder_path` | `substrate/esp32_encoder_path` | `sensorimotor/esp32_encoder_path.py` |
| `gesture_recognition` | `cortex/gesture_recognition` | `sensorimotor/gesture_recognition.py` |
| `hf_stream` | `substrate/hf_stream` | `sensorimotor/hf_stream.py` |
| `ingest_guard` | `substrate/ingest_guard` | `sensorimotor/ingest_guard.py` |
| `lca_sparse_coding` | `cortex/lca_sparse_coding` | `sensorimotor/lca_sparse_coding.py` |
| `learned_matcher` | `cortex/learned_matcher` | `sensorimotor/learned_matcher.py` |
| `live_arm` | `brainstem/live_arm` | `sensorimotor/live_arm.py` |
| `make_sensor_dataset` | `substrate/make_sensor_dataset` | `sensorimotor/make_sensor_dataset.py` |
| `multimodal_encoder` | `cortex/multimodal_encoder` | `sensorimotor/multimodal_encoder.py` |
| `nl_interface` | `cortex/nl_interface` | `sensorimotor/nl_interface.py` |
| `pc_cortex_serve` | `cortex/pc_cortex_serve` | `sensorimotor/pc_cortex_serve.py` |
| `population_encoding` | `cortex/population_encoding` | `sensorimotor/population_encoding.py` |
| `rank_order_coding` | `cortex/rank_order_coding` | `sensorimotor/rank_order_coding.py` |
| `recognizer_bank` | `cortex/recognizer_bank` | `sensorimotor/recognizer_bank.py` |
| `rsnn_encoder` | `cortex/rsnn_encoder` | `sensorimotor/rsnn_encoder.py` |
| `sensor_csv_ingest` | `substrate/sensor_csv_ingest` | `sensorimotor/sensor_csv_ingest.py` |
| `signal_loop` | `brainstem/signal_loop` | `sensorimotor/signal_loop.py` |
| `spike_preprocessing` | `cortex/spike_preprocessing` | `sensorimotor/spike_preprocessing.py` |
| `spiking_lm_serve` | `cortex/spiking_lm_serve` | `sensorimotor/spiking_lm_serve.py` |
| `trained_brain` | `cortex/trained_brain` | `sensorimotor/trained_brain.py` |
| `wavefront_planner` | `cerebellum/wavefront_planner` | `sensorimotor/wavefront_planner.py` |
| `web_ingest` | `substrate/web_ingest` | `sensorimotor/web_ingest.py` |
| `world_kb_stream` | `cortex/world_kb_stream` | `sensorimotor/world_kb_stream.py` |
| `circadian_clock` | `hypothalamus/circadian_clock` | `sleep/circadian_clock.py` |
| `developmental_pruning` | `plasticity/developmental_pruning` | `sleep/developmental_pruning.py` |
| `episode_consolidation` | `hippocampus/episode_consolidation` | `sleep/episode_consolidation.py` |
| `experience_replay` | `hippocampus/experience_replay` | `sleep/experience_replay.py` |
| `hippocampal_memory` | `hippocampus/hippocampal_memory` | `sleep/hippocampal_memory.py` |
| `lake_consolidation` | `hippocampus/lake_consolidation` | `sleep/lake_consolidation.py` |
| `lifelong_consolidation` | `plasticity/lifelong_consolidation` | `sleep/lifelong_consolidation.py` |
| `nightly_skills` | `cortex/nightly_skills` | `sleep/nightly_skills.py` |
| `sleep_consolidation` | `hippocampus/sleep_consolidation` | `sleep/sleep_consolidation.py` |
| `sleep_replay` | `hippocampus/sleep_replay` | `sleep/sleep_replay.py` |
| `structural_rewiring` | `plasticity/structural_rewiring` | `sleep/structural_rewiring.py` |
| `content_signature` | `hippocampus/content_signature` | `substrate/content_signature.py` |
| `episodic_recall` | `hippocampus/episodic_recall` | `substrate/episodic_recall.py` |
| `lake_recall` | `hippocampus/lake_recall` | `substrate/lake_recall.py` |
| `paradigm_b_engine` | `cortex/paradigm_b_engine` | `substrate/paradigm_b_engine.py` |
| `paradigm_b_matcher` | `cortex/paradigm_b_matcher` | `substrate/paradigm_b_matcher.py` |
| `proximity_replay` | `hippocampus/proximity_replay` | `substrate/proximity_replay.py` |

*DATED 2026-10-29 (cloud audit; the map above is not edited):* the `spiking_lm_serve` row records the G8 move; its
new path `sensorimotor/spiking_lm_serve.py` was retired with `training/spiking_lm` in `76c877ba` (2026-10-02) and
no longer resolves. It is the only row of this map whose new path is gone.

### A.6 Vocabulary

**Charge**: a wire changes a downstream outcome (proved by a neuter A/B), as opposed to being merely
reachable. **Red**: the constructed input that makes a criterion fail; a criterion with no reachable red is
deleted. **Control**: an arm that is not the method (untrained twin, marginal-preserving shuffle, neuter,
oracle at the mechanism's input contract). **Null**: a pre-registered outcome recorded as such; a null keeps
its licence to delete. **Tenant / tag**: a record class in the one lake (`_T_GROWTH`, `_T_STATE`,
`_T_GOAL`, …). **Floor**: majority or persistence accuracy on the SAME held-out slice — an accuracy under
its persistence floor learned nothing the stream's inertia did not supply. **Chain A / Chain B**: the
curiosity producer over the arm's context vs the percept-surprise |LP| facade the growth stop reads.
**Wake rows**: `Brain.state()` sampled after a `tick()` that returned `"awake"`. **Transport (brain-to-reservoir,
added 2026-09-25)**: a copy of brain weight values into the engine's liquid reservoir, or the brain's activity
driving it; permitted (owner 2026-09-25; POLICIES P4d). A measured null never deletes an owner-drawn part (the two networks, the reservoir, the return path): its implementation is reverted, it is not claimed, and the owner decides on the evidence; a part of decision C whose deciding test reds (plan G7: T1-T4) is deleted and the owner told, as the brief the owner chose C from states; transport, permitted "as long as the engine can work", lapses only on
its own measured failure, the whole engine failing G-R9 (i) or G-R9 (ii)'s transport neuter changing nothing. Never the
e-prop invariant's sense, a transposed forward weight feeding a weight update, which stays forbidden.

---

## PART B — WHERE THE BRAIN IS (measured; every number traces to a file or a dated poll)

| dimension | measured (HEAD after 2a/2b/2c) | source |
|---|---|---|
| grown substrate | 2.1 units per 800 ticks in-process on the brain's own stream; 31 restored on the daemon from a pre-2a blob (floors None); the admission rule admits 24 units on a CONSTANT input | s2 §v2, s2b |
| the grower's learner | a batch solve refit every 20 sleep ticks, validated on the most recent third; live accuracy 0.53 against persistence 0.93 / majority 0.44; the persistence ORACLE reaches its floor on 2 of 8 seeds — *superseded 2026-09-06: L1a's marginal-covering window; L1c's online delta readout beside the batch solve (+0.14 live accuracy in the cells, dormant on the daemon's silent unit), `evidence/l1c-online-readout.md`* | s2 §v2 |
| the stream | in-process: 4–5 arm categories per 800 ticks; curiosity (Chain A) converges to exactly 0.0 by 3000 ticks on 2 of 3 seeds (seed 1 not yet); a rotating real stream converges it on 3 of 3; the |LP| facade (Chain B) stays alive (~100 distinct values per 200 ticks) — all under `throwaway_home()`, latch-free by construction | s2c |
| the daemon | E-STOP latched since 2026-08-31 (`arm_stopped` True); s2b recorded 3,539 wake ticks with `n_modes` 2 and floors None (the refit count is not exposed; "no refit" is inferred); a live poll at drafting (2026-09-02) read 16,038 wake ticks, still latched — the one-category chain is an INFERENCE with no latch-cleared control | s2b; `/api/state` |
| anatomy | 10 growable regions ratified; 19 typed edges declared; AST faculty-to-faculty reads 1 of 19; 0 `JoinConsumer` instantiated in `make_brain` | audit §1, p6_gate |
| cognition | answers survive silencing every LIF neuron; disabling the symbolic half (DSL + dict) drops 5 of 6; access index 0.0 | audit §3 |
| the lake | records persist across a process boundary (growth blob, coverage, the three percept learners); units live in RAM; no paging; `AppendBudget` has no caller | s2b, T064 |
| placement / prior | write-only on the live path; the genomic map deleted on its own null | s1-placement-null, s1-genome-fanin-ab |
| scale economics | the sparse kernel is dormancy-exempt `wire`; CUDA vs CPU crossover figures live in `docs/POLICIES_EVIDENCE.md` and specs/008 — re-derive at S6, never cite | P5 |
| self-improvement | the self-build route fires, has kept zero self-modifications, breaker latched | audit P0 row |
| instruments | 19 gates + battery green; US4's dissociation battery 1 of 7 built; CI dark since 2026-08-20 (the local battery is the gate) | audit §10 |

Three wires were built and measured NULL on 2026-09-02, each honestly (placement: no reader; the genomic
map: no gain; the real percept stream: no structure the batch grower catches), and a fourth was refused before
a build (a rotating stream: the pack is not what saturates curiosity). **The diagnosis this plan acts on:
wiring built mechanisms to each other produces no charge while none of them learns online from a world with
structure and nothing downstream consumes what grows.**

---

## PART C — PRINCIPLES CARRIED, AND THREE ADDED

Carried: all of POLICIES (A.2). Added from what the nulls taught:

- **The world before the wire.** No growth or learning task starts until its stimulus has been shown, on
  the exact signal the task names, to carry structure its red can detect (rank 2c's in-process probe is the
  template: probe, then build; a roadmap number is a claim about an instrument — re-measure it first).
- **Synaptic first, growth on plateau.** Biology fixes its neuron count early and learns by synapses; a unit
  is expensive, a synapse is cheap. Existing units learn online on every percept; rewiring (synapse
  formation/elimination) is the middle axis; a NEW unit is admitted only after synaptic learning has stalled
  on residual error. Efficiency is measured, not assumed (SC-012a reports the gain per doubling of units).
- **Growth is counted by effect.** Four success criteria join SC-001..SC-010 (ratified under O4): SC-011,
  SC-012a, SC-012b, SC-013 (Part F). Until SC-012a has fired, the owner-facing headline and PROVENANCE say
  "units admitted", never "growth" — a reporting rule adopted under O4 WITH its counted gate
  (`tests/test_units_admitted_wording.py`). "Provisional" in the owner's ratification means TIME-BOUND —
  until SC-012a fires — not this project's gate-unbuilt sense: the gate landed in the same commit.
  *DECIDED 2026-09-08 (the session's call under the owner's "close any openings" authorization; a separate
  docs commit as this plan sequenced it): SC-012a FIRED on 2026-09-07 on a QUALIFIED reading — held-out
  accuracy rises with admitted units under the capped grid, but forced width does not beat the uncapped
  incumbent and nothing reaches the persistence floor (its own DISPOSITION above). The time-bound
  condition is therefore met and the wording is NOT lifted: a count may be labelled "growth" only when
  that count is shown to change an outcome the brain is measured on (P0's honesty guard, P3's "growth
  is not improvement"), and SC-012a's reading establishes accuracy-with-count, not improvement-over-the-
  incumbent. The rule is re-based from time-bound to that permanent condition; the gate is unchanged in
  mechanism and its docstring states the condition. The wording lifts the day a row shows the
  improvement — and that row names the gate it retires. THIS DEVIATES FROM A PRE-REGISTERED
  CONSEQUENCE and says so: `evidence/sc-012a-width.md` §2.3 registered "if it fires: the Part C
  reporting rule lifts". The fire's veto conjunct (c) turned out to have NO REACHABLE RED
  (`evidence/l-exit.md`), so the fire rests on (a) and (b) alone and its pre-registered consequence
  rests on a veto that could not veto; the lift is HELD on that null rather than taken on a fire whose
  own record impugns it, until (c) has a reachable red or its replacement null lands with its gate
  first — and it then lifts only under the permanent condition above. Not a relabelling of a met
  condition as unmet: (a) and (b) are MET, the fire STANDS, the consequence is what is held.*

---

## PART D — THE PROGRAM (six phases; the order is the plan; every task carries its red)

### Phase 0 — Owner unblocks (not engineering)

- **O1** Clear the E-STOP at the cockpit (a person). What it unblocks: the LIVE daemon's stream and every
  efferent instrument (audit §8 rank 8). Not needed to START Phase 1 in-process: the latch lives under the
  lake home (`so101_arm.py::_latch_path` → `home()`), and a `throwaway_home()` brain is latch-free by
  construction — that is how rank 2c measured. **DONE 2026-09-02**: the session issued the reset under the
  owner's per-instance authorization (the route is not a standing licence for a session), through the
  cockpit's own act path (`POST /api/act` with the command `HOME`, the deliberate reset of T037a/OD-4): the
  sidecar is gone from disk and the arm moves. Recorded poll (`GET /api/state`, 2026-09-02 evening, the only
  record of these counts): `arm_stopped` False, `grown_units` 1.0 where the relaunch had restored 31.0,
  `n_modes` 3, `curiosity_mag` 0.0 — the restored substrate pruned at its first real-stream refit (the
  DIRECTION was pre-registered in s2, which measured a 24 → 8 prune on a 22-unit blob; the 31 → 1 count is
  this poll's), and the s2c curiosity floor holds with the arm free: it is the world model's, not the
  latch's, exactly as W1 assumes.
- **O2** Give the logon launcher's preflight a base interpreter outside the Claude app container (audit
  §9.1). Harnesses and the battery already run under `.venv-lake` from a plain shell; O2 fixes daemon
  relaunch after a reboot only. **DONE 2026-09-02:** the free-threaded 3.14.6 was copied to
  `D:\AI-project\python\cpython-3.14.6t` and `.venv-lake/pyvenv.cfg` re-homed to it (torch 2.11.0+cu128 with
  CUDA, mujoco 3.11.0 and the package import verified); registering the launcher at logon stays the owner's
  (a system setting).
- **O3** CI: re-enable, or record in POLICIES that the local battery is the gate. Per OD-3 the POLICIES
  text lands only after the e-prop consolidation debt is paid and in the same commit as its gate's counted
  output — the gate is H1's `policy_manifest` execution assert; verify the debt at O3's commit.
  **DECIDED 2026-09-02 by the session under the owner's authorization: the local battery is the gate while
  CI is dark.** POLICIES already says so (its 2026-08-16 amendment: the local suite is delegable to CI only
  while CI is demonstrably executing), so NO new POLICIES text is owed — "no new policy" is a complete
  result, and OD-3's e-prop-debt precondition, which governs POLICIES text additions, is not triggered. What
  H1 owes is the MECHANIZATION: an execution record (`policy_manifest --certify` opening every battery;
  `--assert` refusing a record more than one commit behind HEAD), a local execution path for the tools
  gates, and only enabled `ci.yml` lines counting as CI-reachable.
- **O4** Ratify this plan as the plan of record; ratify SC-011/SC-012a/SC-012b/SC-013; ratify the reporting
  rule in Part C. W3 (an instrument with a self-check, no reorder) may start before O4; W1 onward waits
  for O4 and O5. **RATIFIED 2026-09-02.** The reporting rule landed with its gate,
  `tests/test_units_admitted_wording.py` (red counted on the pre-change tree: 2 of 2 FAILED); the cockpit row
  now reads `units admitted`, and spec.md carries SC-011–SC-013 and OD-5.
- **O5** Ratify what this plan changes against `tasks.md`'s Dependencies line ("T072+ on T071 (US3 exit)")
  and SYNTHESIS §3's stage ordering, each its own decision:
  (a) T069 moves into Phase 2;
  (b) T070, T079–T082 (all `[P]`) and T077, T078 (not `[P]`) run in Phase 4 in parallel with Phase 3:
  RAM-scale instruments, and T081 retires a live P8 defect;
  (c) **T076's MECHANISM lands in Phase 1 as W1 with T076's own red** — the one reorder that crosses the
  T071 gate — and T076 keeps only its US4 exit row in Phase 5;
  (d) T071 stays the gate for T072–T075 and T083 — that clause is NOT rescinded;
  *DATED NOTE 2026-09-10: discharged, not rescinded -- T071 CERTIFIED (evidence/s2-exit.md; Part E's note of the same date).*
  (e) T062/T063 move behind T064–T068 on rank 1's measurement (placement has no reader);
  (f) Phase 3's paging (S3–S5) runs at T065's constructed width WITHOUT an entry gate on a measured growth
  trajectory (the panel proposed one; not adopted): its order after Phase 2 is the plan's choice and
  T068's null clause protects it.
  Any scene or loader change for the arm is an envelope-approval event (A.3).
  **RATIFIED 2026-09-02 (a–f); tasks.md's Dependencies line carries the amendment.**
- **H1 — enforcement hygiene (audit §8 rank 10), Phase 0, three commits of one change each — the tools
  stage, the execution record, the docs sweep (gitignore anchors, `ArmSim` sites, the Gf number)**: `p4c_ratchet --assert` gets a
  local execution path; `policy_manifest` asserts execution rather than a substring (H1 owns this; O3 cites
  it); `.gitignore` anchors for `lakehouse/` and `GATES.md`; the 13 `ArmSim` sites; the stale Gf number in
  four files; `policy_certification.json` regenerated. T087's `--certify` precondition is this task.
  **DONE 2026-09-02 in three commits:** (1) the tools stage in `run_selfchecks` (red asserted by
  `tests/test_run_selfchecks_tools_stage.py`); (2) the execution record — `policy_manifest`'s enabled-step
  parsing and certification-freshness assert (reds in its `--self-check`), the certification regenerated by
  the battery's opening `--certify`, POLICIES' status note inside its 2026-08-16 amendment; (3) the docs
  sweep — `.gitignore` anchored to the root for `lakehouse/` and `GATES.md` (the tracked
  `src/snn_data_lake/lakehouse/` was matched before), `ArmSim` → `So101Arm` at every present-tense site the
  sweep could reach — the live-guidance docs (BUILD_EXE, JEPA, OVERVIEW, PITCH, RUNNING_LOCAL,
  SELF_IMPROVEMENT_RESEARCH) and the src comments and docstrings outside the envelope (autonomous_loop,
  brain, live_brain, brain_telemetry, growable); NOT renamed: the two envelope files (`serial_arm.py`,
  `so101_arm.py`: approval-gated; theirs are historical), `docs/HARDWARE_SCOPE.md` (its own correction
  banner) and the dated review records (BRAIN_REVIEW, AIRLLM_ANALYSIS, BRAINCOG_COMPARISON, IMPROVEMENTS,
  CHANGELOG) — and the Gf number re-derived at HEAD by `tools/arc_score.py` (19/400 = 4.75%, up from
  11/400 on 2026-08-03; outputs archived) and re-dated in every file that quoted it, including the
  `rpm_solver` docstring.

### Phase 1 — The world (the limiter)

Startable now, in-process. Order inside the phase: W3 (the instrument) first — gate before rule.

- **W3 — the world-red instrument.** Promote the rank 2c probes (`archive/audit-2026-09-01/rank2c/probe_chains.py`
  and `probe_fixed_vs_rotating.py`) into `src` as one instrument with a self-check, registered in `REGIONS`
  and `run_selfchecks`: per seed, mean and distinct values over the last 200 wake rows at 3000 AND 6000
  ticks of `state()["curiosity_mag"]`, `Brain._lp_mean`, `state()["neuromod_acetylcholine"]` (Chain A) and
  `state()["learning_progress"]["cortex"]` (Chain B); the arm learner's category entropy over 1000 wake
  ticks; refit count. The distinct-values liveness idiom already exists (`autonomous_loop.py`'s
  `len(set(sal_live))` and `tools/ab_connectome_delay.py`) — reuse it. **Pre-register the baselines from a
  measured run of today's world — s2c's FIXED PACK arm under `throwaway_home()`, `persist=False`, 3 seeds —
  BEFORE W1** (the record has no category-entropy baseline).
- **W1 — RETIRED 2026-09-04 BY OWNER DECISION ON ITS OWN MEASUREMENT (P8 deletion-on-a-null).**
  `basal_ganglia/curriculum.py` was built, measured, panelled, folded, landed at `ec5e9e4`/`dadc9b6`,
  and is now DELETED. The reason is not that it failed to work — its 9 wiring criteria were green and
  14/14 mutants red — but that the capability it existed to provide was never demonstrated:
  (a) **the actuation half was built and refused on its own data.** A bias toward `propose()`'s cell,
  pushed through the arm's existing `_ext_drive` port and scored on the objective it would serve
  (distinct cells covered, 400 ticks × 8 seeds): goal vs incumbent paired **t −0.34**, vs a
  magnitude-preserving shuffled control **t −0.52**, and a FRONTIER arm aimed at the nearest UNREACHED
  cell **t −0.50** — none resolvable against 1.895, with the incumbent alone spanning 50–107 cells
  across seeds and a 10% effect needing ~96 seeds.
  (b) **Part F's unrelated-scalar control came back RED**: substituting any unrelated live scalar for
  the objective changes 0.863–0.906 of proposals against a SHUFFLE BOUND of 0.879 — no measurable
  objective-specificity.
  (c) **a structural defect in the goal space**: `seen()` proposed only cells ALREADY REACHED while the
  objective pays for reaching somewhere NEW, and the FRONTIER arm shows repairing that does not rescue
  the wire.
  The full record survives in `evidence/w1-goal-curriculum.md`, which is deliberately NOT deleted:
  P8 calls deletion on a null the licence working, and the evidence is what stops this being rebuilt.
  **T076's mechanism is therefore WITHDRAWN, not delivered** — see its row in Phase 5 (Part D) and
  `tasks.md`'s T076 row.
  The superseded specification follows, kept so the deletion can be audited against what was asked.

- ~~**W1 — goals drive the arm inside the existing world (this IS T076's mechanism, pulled forward under
  O5(c)).**~~ No new environment, no scene change: the world is `engine/autonomous_loop.py`'s SO-101
  under `coverage_reward` (FR-027). Build the module T076 names, `basal_ganglia/curriculum.py`, with
  `propose()/observe()` and the |LP| bandit over goal-space regions, by PORTING `faculties/autotelic_goals.py`'s
  goal sampling (competence-progress babbling over achieved outcomes, HER) from its toy grid onto the arm's
  state space (end-effector poses / joint targets), as `GoalStore`'s (`_T_GOAL`) first live caller, under
  FR-027's JOIN — never by fabricating goal objects (the `coverage_reward` docstring refuses that as
  theatre) and never by editing the scene. P2 incumbents, each dispositioned in W1's evidence: the nightly
  toy-grid babbler in `nightly_skills._autotelic_step` (stays as a sleep-time skill or retires if the port
  covers it — the A/B decides); the arm's own `_autotelic_goal_thresh` latent-goal gate (composed: it gates
  which proposals reach the actuator, or retired on the A/B); `GoalStore` (adopted). `reasoning_curriculum`
  (a transitive-inference environment + sleep loop, a live P0 knowledge avenue) and `SpikingCurriculum`
  (an |LP|-driven stage-advance gate) do DIFFERENT jobs and are not merged; no benchmark exists that could
  compare them. **W1's commit carries T076's red**: an objective with `coverage_reward` neutered must
  measurably change goal selection.
- **W2 — REFUSED ON MEASUREMENT 2026-09-05, BEFORE A BUILD (the id lane; the surprise half entered no
  probe cell then — Q2 ran its own probe the same day and CLOSED BY MEASUREMENT for its delivery, G-FRAG: `evidence/q2-surprise-context.md`;
  cell and is Q2; the rank-2c outcome; record: `evidence/w2-context-latents.md`).** The premise was probed in-process with no tree change (nine cells:
  incumbent / W2 / W2 with the context's succession destroyed per cycle, seeds 0–2, 3000 ticks) against a
  pre-registered decision rule, and failed it on the direction pinned in advance:
  (a) **the arm's world model reads no succession** — `JepaWorldModel`'s latent COLLAPSES on every
  context this body sees (trained/fresh target-latent spread ×0.005–0.11 on nine of nine models; its
  live-model `latent_std > 0.0` self-check bars clear on all of them; the module's own 0.05 floor, which
  never sees the live context, would fail all of them) and its prediction error is the same to the
  fourth decimal under the natural order and under a per-cycle permutation — on the W2 context (three
  seeds) and, in the fold, on the incumbent context (three more; record §4.3b); the tracked packs carry no
  first-order succession either (ordered next-label MI at the median of 200 shuffles). W-R1 as written
  is therefore unreachable on this chain and this world.
  (b) **curiosity under W2 moves — 0.09–0.13 on seeds 0 and 2 against an incumbent reading 0.0000 at
  3000, and 0.0000 on seed 1 against the incumbent's 0.0200 — but not above its own time-shuffled
  control on 3 of 3** (2 of 3, the pinned direction reversed on those two): with the world model blind to
  succession, recruitment of new arm prototypes is sufficient for a reading and its absence returns the
  gauge to its 4-dp floor (seed 1: `raw_cur` exactly 0 over the last 200 rows), though recruitment does
  not order the six cells.
  (c) **the id lane fragments the arm's alphabet** (51–102 units against 5–7) and the grower's next-category
  accuracy falls to 1.3–1.7 %, below its own persistence and majority floors on every seed — W-R2's
  entropy half passes by recruitment alone and its accuracy half nulls.
  Nothing was built. Two incumbent defects are FILED as their own arcs (the JEPA collapse with its red
  already specified; `_cur_mag`'s held gauge). **The null sentence below is CORRECTED by measurement**, and
  two owner questions are open (Part H). The superseded specification follows for audit.
- ~~**W2 — the real latents reach the context without breaking the width.**~~ `_safe_ctx` pools the real
  vision/audio latents to one scalar per band. W2 delivers them as their prototype ids (the categories the
  learners already produce) and the encoder's surprise through the declared afferent lanes (FR-008) WITHOUT
  widening the 64-wide arm context — a width change would orphan the daemon's 64-wide prototypes and the
  31-unit growth blob (rank 2b refuses a record of another width; `NGSNN` refuses a widened percept). If a
  widening is ever chosen it is a SYNTHESIS §3.5 migration event (FR-030) with its own P4b restart red and a
  fresh-engine disposition, stated in advance.
- **Reds (S = 8 seeds, paired one-sided t > 1.895, permutation FP rate reported):** **W-R1** mean
  `curiosity_mag` over the last 200 wake rows at 3000 and at 6000 ticks under W1+W2 exceeds the SAME world
  with the context time-shuffled (structure destroyed, marginal kept) — treatment vs control per seed, so a
  seed whose control has not converged yet cannot pass for free. **W-R2** the arm learner's category entropy
  rises above the pre-registered W3 baseline AND live next-category accuracy beats its marginal-preserving
  shuffle at the bar, each arm's own floors reported within-arm beside it (s2 v2's idiom). **W-R3 (= T076's
  red)** goal selection changes when `coverage_reward` is neutered. **On a null:** W1/W2 revert; the finding
  is that the curiosity chain's floor is intrinsic to the world model over this body, and Phase 2's L2 is
  re-targeted at prediction error. **CORRECTED BY MEASUREMENT 2026-09-05 (W2 record §4.6):** the floor is
  intrinsic to the world MODEL — a latent that collapses on every context this body sees — and to a world
  with no first-order succession, not to the body; the prediction error this sentence names is the
  collapsed one, so the L2 re-target was HELD pending Q1 (Part H). **Q1 RATIFIED (a) by the owner
  2026-09-05:** the JEPA-collapse arc runs first, and no task whose red reads
  `JepaWorldModel.prediction_error` starts before that arc is green.
- **Exit:** `evidence/w-exit.md`, three tables, the pre-registered baselines beside them.

### Phase 2 — Learning in the substrate (synaptic first, growth on plateau)

L1a, L3 and the oracle are stream-independent and can start before Phase 1 finishes; SC-011 and L-R2 need
Phase 1's stream. **Recorded 2026-09-05 (Phase 1 exit):** Phase 1 delivered NO stream change, and the
tracked packs were measured to carry no first-order succession (W2 record §3.1c) — so SC-011's positive
arm ("a stream with learnable temporal structure") has no measured stimulus on today's world and, per Part
C, must show one before it runs; L-R2's red needs category structure, not succession, and runs on the
incumbent stream. Determinism: every A/B here runs a live-vs-live nondeterminism baseline in the same
command (the rank-1 idiom), torch threads pinned; "byte-equal" restart reds are state-key equality against
that baseline.

- **L1a — the admission window.** *LANDED 2026-09-05 (`3979001`; `evidence/l-parallel-arms.md`): one marginal-covering
  split for all three grower windows; the oracle went from answering the majority (5 of 8) to answering persistence
  (within 0.067 of its floor on 8 of 8; deficit −0.43 → −0.02, not above — the plan's strict red NOT MET, kept as a
  strict xfail) and beats LIVE on 8 of 8; LIVE's raw held-out gain (t 2.27) is confounded with the slice the window
  redefined (learner-only on the same rows: does not clear, t 1.00); landed on the oracle's reading, the session's
  call, owner may revert.* The grower's held-out slice covers the category marginal (stratified or
  recency-mixed) instead of the most recent third. Control: the incumbent window with the same learner.
  Red (the window half of s2's pre-written red, now at the plan's statistic): paired t over 8 seeds of
  (oracle accuracy − its own persistence floor) > 1.895, AND paired t of (LIVE under L1a − LIVE under the
  incumbent window) not below −1.895. One commit.
- **L1b — synapses learn online.** *MEASURED AND DELETED ON ITS NULL 2026-09-05 (`evidence/l1b-synaptic-online.md`,
  P8 clause 5): a norm-preserving Hebbian (Oja-in-direction) and a BCM step on the grown units' input rows, 8 seeds × 800
  ticks on the same rows — neither beat the frozen rows (t -1.96 / -1.36), nor cleared the majority floor, nor (the
  letter) rose above persistence (8 of 8 below); Oja FELL past the bar — a measured harm whose mechanism is the input
  rows moving under a readout the closed growth gate holds stale (constant-class rows; the incumbent shows the same
  mode), NOT a measured loss of feature diversity (unmeasured, retracted); the ACh gate was withdrawn at Stage 0
  (decays to 0.03 where the rule acts). The rule, its hook and the gate wire are gone (P3); the LIVE instrument stays.
  What it points at: the readout must co-adapt first — L1c precedes any second input-weight rule.* The grown units' INPUT weights learn on every wake percept by a local
  rule from the palette (Oja/BCM/competitive-Hebbian with a three-factor gate from the live neuromodulators
  — the candidates are named at pre-registration and picked by the A/B), with the GRADIENT_CLAIM row
  (FR-018), `rule_composer`'s census and the e-prop transport gate. `plasticity/eprop_kernel.py` is a batch
  surrogate trainer and is NOT the rule; it stays the cosine reference. Control: the batch solve under L1a's
  window — kept ONLY as a declared control off the live tick (the `gf.py::MLP.train` precedent: its own
  GRADIENT_CLAIM row and a test that it is unreachable from the tick), else deleted. Red: L1b beats the
  control on live accuracy at the bar; an untrained twin (frozen random readout) sits BELOW its own
  persistence floor while L1b does not.
- **L1c — the readout learns online.** *LANDED 2026-09-06 (`evidence/l1c-online-readout.md`): the delta rule — laminar’s L5 delta rule ported onto NGSNN.beta — learns on every wake percept
  from the pair the live instrument just scored; live accuracy over the stale incumbent +0.143 (t 4.13, p 0.0156, 8 seeds, same rows),
  still below the live persistence floor on every seed; the growth gate's evidence is the DECOUPLED batch instrument (a closed-gate
  refit scores the last open-gate solve's beta -- unchanged from the incumbent by construction, verified bit for bit), because the
  online readout is recency-shaped and read LOWER on the gate's marginal slice on every closed-gate seed; the instrument is
  persisted in the growth record (the cells' panel found the first landing re-coupled it on every relaunch). CHARGED in the
  cells (2-7 units), DORMANT on the deployed brain (one silent unit: charge 0.0 over 929 percepts, live 0.0 vs persistence
  0.997) until a unit fires on the live stream -- the open P3 item handed to L2 / SC-012a. A first refusal on an ungated
  brain-free control was withdrawn after its panel; the ridge candidate did not land by its pre-registered control's letter
  (near-vacuous on a one-class window) and lost the P2 wash; the perceptron lost the tiebreak on t (by mean it read ahead).
  The session's call under the authorization.* Adopt an existing online local readout rule
  (`readout/laminar_local_readout.observe`'s single-sample local update, or `similarity_sized_growth.FrozenExpert`'s
  three-factor rule — P2: one survives, named at pre-registration) with its state as a lake record.
  Estimated L1a–c: 400–700 LOC over three commits.
- **L2 — grow on plateau, prune in sleep (FR-023, FR-024).** *BUILT, MEASURED and DELETED ON ITS NULL 2026-09-06 (T092, `evidence/l2-grow-on-plateau.md`, P8 clause 5). The trigger read the online readout's residual as a third evidence stream inside `GrowthStop`; its red fired in both directions and its refusals track temporal ORDER (0 of 200 shuffles of the same windows reach the live refusal rate). Deleted anyway on the branch its own pre-registration named: it moves the outcome it exists to move by +0.625 units per seed at t=0.141, and neutering the readout does not shift the growth rate at the bar (t 1.135, p 0.313) — reachability is not charge, applied to a decision rule. TWO instrument defects were found and recorded on the way: the first run was a null caused by a `len(history)` cursor into a trimmed window, and the attribution control was a TAUTOLOGY (mu=0 returned before recording, so the neutered arm fed nothing and its identity with the incumbent was entailed, not measured). The harness and the corrected numbers live at `9f63683`. The T047 growth STOP is untouched — this row deleted a trigger, not a gate. What a re-proposal owes is in §6.5 of the record, and the deepest of the three is that the pathology FR-023 names has not been exhibited on any stream this project currently has.* *Trigger RESTATED 2026-09-05 with L1b deleted (the session's
  call, Part H): L2 reads the online READOUT's residual plateau if L1c lands, else the T047 growth gate's own refit-accuracy
  plateau (already live) and the row reduces to its attribution red.* *Scheduled 2026-09-05 (`evidence/jepa-live-floor.md`
  §2.7): the plateau it reads is L1b's residual error and the prediction-error signal it may target is
  `JepaWorldModel.prediction_error`, now measured to carry succession (the JEPA-collapse arc) — the Phase 1 null
  disposition unblocked while `dbcf153` stands (the revert option is open, Part H); L2 stays after L1b/L1c on the
  critical path.* A new NG-SNN unit is admitted only when
  synaptic learning (L1b) has stalled on residual error over a window; consolidation and earn-your-place
  pruning stay in sleep; the T047 gate consulted as today, fed by Chain B (alive) as it is. **P2 adjudication,
  recorded:** the `GrowingLearner` vigilance recruit (seven live sites) recruits PROTOTYPE vectors and its
  ids are the grower's categories; NG-SNN admits LIF units; they are composed, not duplicated, and no second
  LIF grower is built. Red: every growth event is preceded by a measured synaptic plateau; neutering L1b
  raises the growth rate (attribution). Control: the grower with L1b off.
- **L3 — the admission instrument.** *LANDED 2026-09-05 (`308f6db`): the constant percept admits exactly 1 unit on 8 of 8
  (was 13–51), SYNTH > 1 on 8 of 8; a dead candidate is never admitted (found by the arc's own first-form reading).*
  `prune_unearned` keeps ONE of an all-redundant set; `NGSNN.fit` refuses
  a zero-variance input. Red: the constant-percept arm (24 units in s2) admits 1. Positive control in the
  same command: a structured stream under the same instrument still admits more than 1 (s2 v2's LIVE 2.1 /
  SYNTH 13.9 are the reference), so a fit that refuses everything cannot pass.
- **L4 — persist what makes a relaunch resume instead of replay, within a ceiling.** *APPEND HALF BUILT, PERSISTENCE HALF RE-OPENED 2026-09-06 (T093, `evidence/l4-resume-and-the-append-ceiling.md`; read §8 first). The persistence half was refused on a measurement an adversarial panel then OVERTURNED, and the record keeps both readings so the correction is legible. Corrected, from the now-committed probe: of 93 numeric `state()` keys only 52 MOVE and just **17 of those 52** return identical in a second life — the earlier 57 was inflated by 41 keys that never move. **The ignition half of this row's evidence was RETRACTED in turn by L4c (T095): that asymmetry is coalition size, not the relaunch, and ignition is struck from the target list.** The row therefore re-opens on ONE leg — the state comparison — with a committed instrument and no red currently firing. The APPEND half stands with its coverage claim corrected from five tags to the four that are both baselined AND observed; 0x0A, 80% of the live lake, is named as unobserved. The ceiling problem it disclosed is CLOSED by L4b (T094): the quantity is non-stationary, so the bar became the tag's own recent rate rather than a re-recorded constant.*
- **L4b — the append ceiling is non-stationary (T094).** *DONE 2026-09-06 (`evidence/l4b-append-ceiling-nonstationary.md`), opened by the live daemon minutes after L4's wire landed: 7 floods in 8 nights at 160,470 B against a 12,381 B ceiling. The stated fix was to re-record the p95; MEASURING FIRST showed that fix is wrong. Per-tick 0x07 bytes climb 52,763 → 77,998 B monotonically over 1200 ticks with no settling, carried by whole frames that grow with the brain, so a fixed ceiling is stale by construction and a re-record buys months. The bar is now the tag's own recent rate (P1), with the recorded file PRE-FILLING each window as a seed so day-one protection survives and a stale recording self-corrects in 3 floods instead of forever. `FLOOD_FACTOR` untouched — moving it would be tuning a constant to silence a measurement. DISCLOSED and asserted: the same migration means a sustained flood goes quiet after 3 ticks; a RAMP needs a slope instrument and a flood assert has never been one. A control in this row caught the row's own overstatement — the 1200-tick series sits UNDER the retired bar, so it is the no-false-alarm control and the live rate is where the two comparisons diverge.*
- **L4c — the ignition asymmetry is coalition size, not the relaunch (T095).** *DONE 2026-09-06 (`evidence/l4c-ignition-is-coalition-size.md`), and it RETRACTS L4 §8.2. Two independent instruments in one run, required to agree before anything is reported (10 arms, 0 disagreements), confirm the counts — a first life ignites once at wake tick 13 on 4 of 5 seeds, a second life never. Three arms then settle the cause: at 480 ticks a FIRST life still has exactly ONE ignition over 236 wake ticks (`k` ramps 3→8 and then sits at 8 for 223 binds with none); a SECOND life with the bound assembly pinned SMALL ignites THREE times, more than a first life ever does; and a FIRST life with it pinned LARGE never ignites at all. **Ignition is reachable only while the coalition is small, and every brain permanently outgrows it** — so `access_index` reads ~0 forever on any matured brain of any lineage, and `ignited` is structurally unreachable rather than rare. FOUR counters have now been wrong on this one quantity; the committed probe's false verdict line is removed. NOT claimed: the workspace-internal mechanism. NOT fixed: handed to the C-rows, where C5's protocol already governs what may be said about a gate that cannot open.* The perception
  pointers and RNG stream positions (small; they ARE the replay problem 2b's panel measured), the affect SOM,
  the lifelong learner, the arm's Q-table — the same `_T_STATE` family, each with the cross-process red 2b
  built. NOT the engine's rolling buffers (a night every ~25 daemon ticks would append ~1 MB per night to a
  2.2 GB append-only lake). L4 gives `AppendBudget` its first live caller: a bytes/tick ceiling on this
  record class with a constructed-overload red (FR-003), derived from the measured night cadence.
- **L5 — the IMMORTAL class: what is never evicted, and the proof that it is not (T089).** *RATIFIED by the owner
  2026-09-06 ("ratify all three and add them to the plan"); drafted in `PROPOSED-ROWS-2026-09-06.md`, which holds the
  full row.* L4 persists a named subset under a bytes/tick ceiling and Phase 3's paging arrives with a null clause
  that would delete the layer — both correct, and both the opposite of "never forgets", which had no referent in this
  plan. A DECLARED immortal record class in the one lake (proposed contents: the grown substrate and its batch
  instrument, the growth trajectory the T047 gate reads, the lake's record index, the consolidated episodes, the
  self-model's identity state — the owner edits the list), each tag with the reason it is immortal; compaction,
  migration, paging and `AppendBudget` MUST refuse to evict or rewrite it. "Never forgets" is DEFINED here as never
  evicts that class, never as storing everything, and the promise ships with its measured storage growth curve
  (bytes per thousand ticks over a recorded run) so the cost is chosen, not discovered. Control: a mortal class in the
  same store, evicted in the same pass (a guard that never fires is untested). Red (L-R6, Part F). Gate:
  `gates/immortal_retention.py --assert` (BUILT 2026-09-06 under that name: the mechanism it audits
  is `lake_engine.RETENTION`, which already existed, so the gate READS it rather than re-declaring a
  second class -- P2), its output COUNTED on today's tree before the rule binds. What it does
  NOT claim: a retention guarantee is not a memory faculty — recall stays Phase 4's business.
- **L6 — the immortal class and the sleep tick must stop disagreeing (T091).** *LANDED 2026-09-06 the same day it opened (`evidence/l6-immortal-vs-consolidation.md`): the live lake holds 26,037 facts, ALL learned and ZERO re-derivable, against a cap of 250,000 — the cap had NEVER bound, so no learned record is known to have been lost and the fix costs nothing observable today. The registry states 0x01's per-record exemption, the policy refuses to cap a non-reclaimable class, and the drop site refuses a rewrite that would lose a learned fact; L-R7 and both controls run in the two self-checks; `KNOWN_UNLABELED` is empty and `stale_known()` is what forced the payout. Two findings the census turned up unasked: the growth pathology MOVED (_T_GROWTH 97.64% → 1.81%; _T_COALITION is now 80.21%), and four declared classes have never held a record.* *Opened 2026-09-06 by L5's own
  gate, which is the point of building it: with the rewrite arm restored, `gates/immortal_retention.py`
  reports one durable reclaimer, `substrate/home.py::consolidate`.* The live sleep tick (`engine/brain.py`,
  every eighth night when `_persist`) runs `LakeConsolidation().consolidate(records, trace=RecallTrace())` —
  *use it or lose it*, learned records capped at `learned_cap=250000`, re-derivable at 3000 — and then rewrites
  the one lake to the survivor set. `_T_FACT` is `0x01`, labelled IMMORTAL with the reason "learned knowledge is
  never reclaimed". Exactly one of those two may survive (P2). The row does NOT pre-judge which: either the cap
  stops dropping a non-reclaimable class, or `0x01`'s label is corrected to state what is true and carries its
  own reconstruction argument for whatever it does drop. **What decides it is a measurement, not a preference:**
  the live learned-fact count against the cap, taken WITHOUT opening the live lake with a writer (a `BinLog` over
  it would run `_repair_torn_tail` under the running daemon), and the re-derivable/learned split by
  `_src_class`. If the cap has never bound, removing it is a no-op today and the label becomes true at zero cost
  — which is a finding, not a licence to skip the measurement. Control: a COMPACTABLE tag in the same pass,
  which must still be reclaimed, so a fix that simply disables consolidation is refused. Red (L-R7, Part F).
  Gate: the L5 instrument already asserts it — `KNOWN_UNLABELED` may only shrink, and this row's completion is
  the entry leaving the table. Deletion clause: if the measurement shows the learned class is genuinely
  re-derivable, the row DELETES rather than re-labels, and L5's "never forgets" sentence narrows to say so.
- **T069 (from US3, FR-019)** — the cerebellar rule ON the built tissue. *BUILT, MEASURED and REMOVED 2026-09-07 — **REFUSED ON MEASUREMENT, not a clean null** (`evidence/t069-cerebellar-rule.md`, §4 is the panel's correction; the module is gone, P8 clause 5 satisfied by the removal). `cf_ltd_rule.py` implemented covariance/LMS CF-LTD over the Purkinje PF rows with a filtered-trace eligibility bank pinned to the CHANNEL's measured latency. **The teaching signal's pairing does nothing**: on a context plant with real headroom the taught arm clears against the untrained twin (t 15.544, 8/0, +0.0189) but so does the marginal-preserving SHUFFLED arm (t 4.707, 7/1, +0.0151), and the pairing-specific component — taught vs shuffled — does NOT clear (t 1.242, p 0.1328). The rule performs a global depression any same-marginal signal produces. The null was attacked three ways and survived all three (eligibility-timescale sweep tau 1–16: the window never separates; headroom measured, the rule captures all of it; error signs balanced 52–55 %, so the shuffle is a real control). R-T069a's own-beats-constant (t 2.436) is NOT readable as a window result on a mechanism that is not doing credit assignment. KEPT as measured facts: the tissue's latency is STRUCTURAL (18/18 instances = 2; only relay depth moves it, one step per hop), the transport-freedom check PASSES bit-identically under randomized forward weights (and how to build it so a green is readable — the naive form failed on its own zero-clip), the single-gain VOR plant has NO usable headroom for a pure-LTD rule (optimum needs potentiation below w 0.2 and is scale 0.0 above w 0.9), and a uniform-dominated context plant cannot test one either. P2: `GainAdapter` is NOT superseded — its challenger did not beat its own control. **THE PANEL'S THREE CORRECTIONS, which weaken this row's negative claim:** the deciding taught-vs-shuffled contrast carries only ~29 % power at S=8 and was never itself attacked (the tau sweep addressed the WINDOW contrast, the other two were validity checks); the ratified **Bouvier GPE/G_E control pair was dropped without disclosure** and is never defined anywhere in this repo, so `spec.md:69` stays RATIFIED and UNDISCHARGED; and the module **never entered version control**, so no number here is re-derivable — unlike L1b, W1 and T044, which all committed before deleting. A re-proposal owes a non-uniform-headroom plant, a powered contrast, the Bouvier pair defined and run, and the mechanism committed before removal.*
- **SC-011 (new test; extends `tests/test_real_percept_stream.py`, the in-tree promotion target of the s2
  8-arm harness):** a stream with learnable temporal structure grows more units than its OWN
  marginal-preserving shuffle (same entropy, no structure), paired t at the bar; the shuffle is the null; the
  constant stream is L3's red, not this control.
- **SC-012a — FIRED 2026-09-07 on its SECOND reading; the row CLOSES** (`evidence/sc-012a-width.md`, §7).
  *First reading RETRACTED, instrument fixed, grid re-run: **(a) MET** t 2.596 p 0.0234 mean +0.151 (6 of 8),
  **(b) MET** t 4.011 p 0.0039 mean +0.194 (8 of 8), **(c) HOLDS** — the shuffled grid FELL (t −2.346, mean
  −0.036). Read as real because the fix made firing HARDER and it fired anyway: (a) went +0.465 → +0.151, so
  two thirds of the original effect was the artefact, while the null went from marginally rising to cleanly
  falling. QUALIFIED: control 1 still fails at N=16 (2/8) so "16" realizes 9–14 units; no single doubling
  clears (8→16 is −0.013), forced width does NOT beat the uncapped incumbent (t −0.141), and nothing reaches
  the persistence floor at any width (t −2.585, 0 of 8). DISPOSITION: Part C's "until SC-012a has fired"
  condition is now satisfied, but **this arc does not make the wording change** — the plan sequences it as a
  separate docs commit and it edits a gate (`tests/test_units_admitted_wording.py`), so it is handed on as a
  named next step. L2 gains a measured reason to exist but NOT a reason to prefer growth over the incumbent's
  own admission. The in-tree xfail is REMOVED; the test pins the criterion and passes.*
  *The FIRST reading, kept because the retraction is only legible beside it: the grid ran and read
  (a) MET, (b) MET, (c) VETOED — and that verdict was WITHDRAWN. The arc's own panel found, and an independent
  two-counter check confirmed, that **`acc(1)` is an ARTEFACT of the scoring path, not a baseline**: NGSNN rates
  are counts/T and non-negative, so a held-out row where the units never fire has an exactly-zero score vector and
  `argmax` answers column 0 — while the engine buffers `percept_{t-1} -> category_t`, so class 0 is NEVER a target.
  Measured: the tie-break decides 45/60 held-out rows at CAP1 seed 0 (acc 0.233, or 0.933 with those rows dropped)
  and 60/60 on seed 1 (acc 0.000). Conjunct (a) subtracts that constant wrong answer and so does its null (c), so
  neither can be read, and the veto that produced the headline is generated by the same defect it was meant to be
  independent of. NO P8-clause-5 action is taken on it: L2 is not re-scoped here, the width lever does not move to
  T065 here, and the "units admitted, never growth" rule stays in force because it was never lifted. What DOES
  stand, independently reproduced by the panel: the exogenous cap is INERT as the row is written (`l_max` alone
  stops at ~2 units against `eps_tol = 0.28`, making CAP4/8/16 bit-identical — the criterion would have FIRED on
  that grid), and driving `eps_tol` to zero with the cap makes it bind (1/2/4/6-8/9-14 units). The in-tree test now
  PINS THE DEFECT: it asserts the CAP1 baseline is non-degenerate, which fails today, and XPASSes strictly the day
  the scoring path stops answering an impossible class — the signal to re-run and read the conjuncts for the first
  time. A re-measurement is its own arc, because the scoring path is SHARED by every NGSNN-scored accuracy here.*
  The row as ratified: admission CAPPED exogenously at N ∈ {1, 2, 4, 8, 16}, S = 8, held-out
  next-category accuracy under L1a's window; paired t of acc(16) − acc(1) > 1.895 AND acc(16) above its own
  majority floor at the bar; null: the same grid with labels shuffled marginal-preserving must not rise.
  Reported beside it, not a bar: the marginal gain per doubling, acc(2N) − acc(N) at each N (the efficiency
  signal Part C names).
- **Exit:** `evidence/l-exit.md` — **WRITTEN 2026-09-07.** Phase 2 closes having REMOVED more mechanism than it landed: **7** rows landed (L1a, L1c, L3, L4b, L4c, L5, L6), **3 built and removed** — L1b and L2 on clean pre-registered nulls, **T069 REFUSED ON MEASUREMENT** (underpowered contrast, a ratified control never run, apparatus never committed) — L4 half-open, SC-011 blocked for want of a stream with measured succession, and SC-012a FIRED on its second reading. The surviving learning mechanism is L1c's online READOUT rule; both input-weight rules lost to frozen rows. Width buys accuracy but is nearly exhausted where the brain already sits (8→16 is −0.013; forced width does not beat the incumbent, t −0.141), and **nothing at any width reaches the persistence floor** — the phase's most durable negative, and the bound Phase 3 inherits.

### Phase 3 — A substrate that scales (lake-resident, sparse), then the prior — US3 re-ordered

The width these tasks run at is CONSTRUCTED (T065), not grown; until Phase 2's growth projects to it, this
is capacity ahead of consumption, disclosed (O5(f)) — which is why Phase 3 follows Phase 2 and its null
clause protects it.

- **S1 = T064** unit blocks + block-aligned records. *HALF-LANDED 2026-09-07
  (`evidence/s1-unit-blocks.md` section 3 is the panel's correction). `substrate/unit_blocks.py`
  lands (partition, POST-keyed grouping, a non-nesting guard) with tests. **THE "FIRST LIVE WRITER"
  CLAIM IS WITHDRAWN:** `delta_sink` is non-None in exactly one place in the tree -- the tests -- and
  **nothing in the tree ever emits the byte 0x09**; the method produces a PAYLOAD, never a tagged
  lake record, so `SynapseDelta` remains declared, tested and never written, exactly as L6's census
  found it. P3 shape 7, the registry nobody registered with, and the dormancy green is hollow (the
  import sits behind the `sink is None` early return and never executes). **The residency claim is
  also withdrawn:** `max_resident == 1` counts CONTEXT-MANAGER NESTING, not memory -- measured
  overshoot equals the block count exactly. The blocking is VACUOUS at its only wire (blocks per
  record = 1.00 over 400 deposits, the identity partition), carried as open debt with section 2.3's
  deletion condition rather than deleted, because it is untested at this wire rather than measured
  useless at the wire it was built for. **What the arc DID measure and is the useful part:** the
  append rate a production sink would produce -- 771 records from 400 deposits (interact deposits
  twice per turn), ~158 B/deposit, and FLAT across quarters (15984/16032/15168/15967 B). That is a
  flood shape, and it is why the production wire is NOT made here: L4b's incident was a tag appended
  at a rate nobody had measured. The wire owes a baselined budget, a genuinely tagged record, a
  residency proof that measures memory, and a first real consumer of grouped records.*
- **S2 = T065** the binding width from measured state-per-unit. *PARTIAL 2026-09-07 -- the method stands, the QUANTITY is corrected
  (`evidence/s2-state-per-unit.md` section 6 is the panel's correction). **The slope measures the
  stream's LABEL CARDINALITY, not the substrate: slope = 271 + 8*m exactly, and m moved 3->6 across
  the conditions averaged over** -- a beta column per class per unit is what the regression picked
  up, so the honest form is `bytes_per_unit(m) = 271 + 8*m` and every width below is conditional on a
  stated m. Also: 302.01 is a CONTAMINATED estimate of an exact 303 (two of five points carry a stale
  batch_beta); the figure is an IN-MEMORY snapshot at persist=False while a storage budget is about
  PERSISTED bytes; the six-significant-figure widths come from one seed at one tick count and move
  8.1% across seeds, extrapolating ~323,000x past an 11-unit top end. What DURABLY stands is the
  METHOD -- a slope separates the per-unit term from the fixed overhead, and both confounds of the
  naive ratio reproduce. Reported as: **302.01 B/unit marginal**, 5195.57 B fixed overhead, max
  residual 19.62 B on 5.5-8.5 KB fits. The naive `blob/units` ratio was measured CONFOUNDED twice --
  with width fixed it tracks the trajectory (2775 -> 3107 B/unit across 200-1200 ticks while the unit
  count never leaves 2), and with width varying it charges the fixed overhead to the units (5503
  B/unit at one unit vs 776 at eleven, a seven-fold spread that is all intercept) -- so the figure is
  a SLOPE, not a ratio. Binding width 222,193 units at 64 MB / 888,825 at 256 MB / 3,555,352 at 1 GB,
  with the budget reported as an INPUT (P1). **16k is confirmed an ingest milestone only: ~5.0 MB, three
  orders below the 64 MB width.** Recorded through the EXISTING perf_baseline (P2) with a ratchet whose
  red is shown reachable (2x reds, 1.10x passes, absent reports). Two things deliberately NOT done and
  disclosed: the first measurement writes its own block ONLY, leaving the tick baseline's S0-kernel
  reference untouched (a full --record would have silently reset it), and the ratchet is NOT in the
  pre-push gate because the slope costs 332.7 s measured.* 16k stays the ingest milestone only.
- **S3 = T066** activation-driven paging, BOTH reds built before the mechanism (FR-010/FR-011: no silent
  drop of a spike to a paged-out unit; the integer rounds budget trips on constructed overload). *LANDED 2026-09-08, claims scoped by measurement (`evidence/s3-neuron-pager.md`; §4 is the panel's fold): a calm paged run is byte-identical to the resident twin while paging; both reds counted red before the mechanism and fired by their broken arms in-command; three further reds constructed and closed after the mechanism was green (deferred external drive dropped; a frozen paged-out membrane; a threshold unit demoted at refractory release). The panel (40 filed, 25 stood) found the full suite RED on a stale immortal-tag pin, a second residency instrument reading a different quantity, and a wrong "no locality" attribution — the trips are the ring-safety clause under a firing wavefront. Capacity is honoured, not enforced, under sustained firing, and at width under drive that covers the graph the pager evicts NOTHING (§3.5) — T068 must read residency from the over-capacity tick count and include a sustained-drive cell. The prefetch disposition is re-dated to T067; S6 gains the pager wire and S-R5; the null is T068's.* **DELETED ON ITS NULL 2026-09-09 (T068 LOSS)** — the mechanism this row LANDED is deleted: `substrate/neuron_pager.py` and its tests, its REGIONS/CORE/EXEMPT rows, and `KernelTick`'s residency-mask branch. The measurements above STAND and are not retracted; what failed is the pre-registered cost bound (median paged/twin tick ratio RAW 35.2×, reference-corrected 26.0×, against 3.0× fixed before the run), while the memory claim was MET on every conjunct. See `evidence/s5-paging-null.md` §3.4/§3.5/§4; the last head carrying the layer is tag `t068-last-with-pager`. **S4 = T067**
  growth delta tier + background merge in sleep (its locality reorder uses block adjacency until the prior
  lands). *LANDED 2026-09-08, claims scoped by measurement (`evidence/s4-lake-compactor.md`; §4 is the panel's fold: 33 filed, 19 stood, 2 MAJOR, 0 BLOCKER, and 7 of the 19 carried a proposed fix the refuter showed would introduce a defect — the fold adopts the refuter's minimal fix each time; the reorder now counts a runtime data fault per block instead of raising past the duty, red-first; the merge's per-block seal is disclosed to undo the reorder's placement, so the reorder re-runs after every fold — an S6 scheduling fact; 0x0C appends by merge/reorder are disclosed UNOBSERVED; the fold is battery-verified only): a PRE-keyed block
  delta class 0x0D beside the block record; the pager reads base + unmerged deltas through ONE apply and is
  byte-identical to a twin compiled on the post-delta edge set; a sleep-night merge under an integer budget
  proves relocation per block BEFORE it moves a pointer and destroys nothing (D1), with adoption an
  append-only ADOPT record so a rebuild adopts only proven generations (D2's epoch fence); a reorder written
  as a NEW segment under a co-fetch order cuts reads per round 4.00 → 1.00 on a co-fetched index-distant
  stream and 3.45 → 2.75 on the random control (margin 2.30 ≥ 2), with bytes-fetched/bytes-used 1.0 by
  construction; the index rows derived (the T066 keying opening closed). Reds S-R6/7/8 counted red first.
  NOT wired into `_enter_sleep` — the live lake has no segment tier; the sleep wire and the prefetch
  disposition are S6's; 0x0D is observed but unbaselined (no live writer). The null is T068's.* **DELETED ON ITS NULL 2026-09-09 (T068 LOSS)** — `substrate/lake_compactor.py` and its tests go with the pager they were built for (2.6 decided their merge/reorder are deleted rather than re-homed unless a non-pager consumer existed; re-measured at deletion time, none did), and the 0x0C/0x0D block tier goes with them: no lake ever held a record under either tag — the live home has no `segments/` and no `lake_index.db` — so the pre-registration's "records already written stay" clause bound nothing. The reorder and merge measurements above STAND. **S5 = T068 (SC-007)** the paging null clause at the derived comparison width vs forced-total
  residency — WIN keep, LOSS delete the layer; gated on T061 (closed) only. *RESOLVED 2026-09-09: LOSS. The layer is DELETED and the deletion recorded (`evidence/s5-paging-null.md` §3.4/§3.5/§4), which is the branch SC-007 names. This row is CLOSED.*
- **S6 — wire the sparse kernel onto the live tick.** `KernelTick` is dormancy-exempt `wire` today; S6 makes
  the flat (post, weight) scatter in `KernelTick._deliver_and_rotate` the live tick's delivery (FR-035 is
  already met by `reservoir/kernel_state.py`, T013, SoA), specs/008 gets a `tasks.md`, then the
  resident-CUDA arm gated on `infra/device.py::select` with a new workload name (`"substrate_tick"`,
  introduced by S6) at the crossover re-derived on this host. Red: tick time at the measured width; a neuter
  of the kernel changes the tick's output. **AMENDED 2026-09-08 (T066's fold, panel finding C12 — a visible
  dated addition, not a rewrite):** S6's scope ALSO carries the paging wire the T066 `wire` exemption is
  dated to — `substrate/neuron_pager.NeuronPager.tick` as the live tick's residency step, the cockpit's
  "paging binding-width status" row, a paged snapshot for `replay_gate` (it refuses a masked kernel today),
  and the pointer index's `0x0C` keying in `lake_rebuild_gate.build_index` — with its own red **S-R5**: the
  live tick over a PAGED substrate is output-identical to the resident twin (T066's byte-identity arm re-run
  on the live tick, not the self-check). S6 landing without these does NOT discharge the pager's bound.
  **RETRACTED 2026-09-09 (T068 LOSS) — the whole 2026-09-08 amendment above, and only it.** Every clause it
  added is void because its subject is deleted: there is no `NeuronPager.tick` to make a residency step, no
  paging binding-width to report on the cockpit, no masked kernel for `replay_gate` to snapshot (its paged
  refusal is deleted too — a criterion with no reachable red, P8 clause 1), and no `0x0C` keying to derive
  (the tag no longer exists). **S-R5 is retired with the layer, and the pager's bound is discharged by its
  DELETION rather than by a wire.** S6 KEEPS ITS ORIGINAL SCOPE UNCHANGED — the sparse kernel onto the live
  tick, the resident-CUDA arm, S-R4 — which is what the paragraph above the amendment says and what this
  retraction leaves standing. A successor paging row re-registers its own wire and its own red.
  *DECLINED AT THE DEPLOYED WIDTH 2026-09-09 (evidence/s6-kernel-wire.md): Gate Zero measured the wire's
  Amdahl ceiling at 0.005–0.017 (bands inside 0.04) on two determinate seeds, one seed INDETERMINATE twice;
  under specs/008 FR-005 the conversion is DECLINED where it cannot be faster; the kernel's exemptions are
  re-dated to the measured trigger (T062's ingested population, or growth reaching N* ≈ 2,500–6,300 units);
  no CUDA arm is built (none exists to gate); specs/008 has its tasks.md. S-R4 is re-registered below.*
  *PANEL-FOLD ANNOTATION 2026-09-09 — a further dated addition; the note above is NOT edited. Four of its
  clauses are corrected, per `evidence/s6-kernel-wire.md` §3.7. (i) "(bands inside 0.04)" is WITHDRAWN:
  0.04 is the band upper of ONE unlogged reading (the seed-0 quiet extra, 0.0383) and five of six fresh
  determinate bands breach it. What reproduces is the ORDER OF MAGNITUDE, not the point range — six fresh
  re-readings of the same three seeds read −0.03 to +0.03, none of them inside 0.005–0.017, while every
  determinate band upper stays far under the 0.15 bar and 6 of 6 fresh readings read DECLINE. (ii) The
  authority for the decline is FR-010 / SC-006 ("declined with the measurement that justified declining"),
  FR-004 read contrapositively, `plan.md` Standing Invariants 1 and 3, and `contracts/conversion.md` C1.3
  — "a site whose ceiling is below the noise floor of the tick is DECLINED, and the decline carries its
  number". FR-005's antecedent is a site measured SLOWER AFTER vectorizing, and no array version was
  built, so FR-005 is not reached; `specs/008/spec.md` is NOT edited and the verdict, bar and numbers are
  unchanged — only the citation was narrow. (iii) "N* ≈ 2,500–6,300 units" over all five recorded readings
  is profile 2,504–2,828 and neuter 642–6,316, the two 1.43–4.40x apart. Each N* is its upstream statistic
  restated in width units (N*_neuter = K·((1−c)/c)·N, K = tol/(1−tol)), so the neuter's inherits the
  ceiling's 95% band — unbounded above on every determinate seed — and N* is a POINT ESTIMATE at one
  measured width with its bound direction UNTESTED, not a lower bound. (iv) "T062's ingested population"
  is not this wire's consumer: T062 places no units on the tick (:649–651, :774, :290, :653–655), and its
  own pre-registration's ingested population is built OFF the live tick, so the re-arm condition is THE
  FIRST TICK POPULATION AT OR ABOVE N*, which today only growth can produce. The DECLINE, the bar and the
  disposition stand.*
- **Then the prior: T062** — the H01 ingest is the c3 SYNAPSE GRAPH only, composed onto
  `growth/cortical_prior.py` (which already holds the soma/layer/sign constants; the audit's "what the spec
  gets wrong" item (5)) — the join gate, unit gate, layer computation, CC-BY provenance; and **T063** the
  three-arm drift harness (SC-006, both reds). Moved behind S1–S5 on rank 1's measurement: the prior earns a
  reader when growth places units at scale and paging needs a locality order. *DATED NOTE 2026-09-09 (T068
  LOSS): half of that rationale is void — there is no paging layer to need a locality order. T062's OTHER
  reader stands unchanged (growth placing units at scale), so the row keeps its rank and its content; what
  is retracted is only "and paging needs a locality order" as a reason for the ordering.*
  *DATED NOTE 2026-09-09 (T063 CLOSED, campaign `tools/t063_campaign.json` at head `f37fe90`, K = 8, D = 4,
  W = 1.0 over 14,215 units / 70,001 edges, 8 seeds, 0.164 h): **SC-006 NOT MET on conjuncts (b), (d) and
  (e).*** (c) NOT BLIND is **MET**, t(planted − random) = **+9.2601** (FPR 0.0508), so the instrument sees an
  advantage and the verdict is read. (a) DRIFT **MET** — red 1 fired on the constructed pin on every seed
  (executed 120, effective 0, drift 0 on every seed; attempted 174,781-184,936) and the SEEDED arm moved on
  every seed (S1 distance 0.107–0.172). (b) BEATS RANDOM **NOT MET**, t = **−0.2277** (FPR 0.0781). (d) RED 2 **NOT MET**,
  t(random − wrong) = **−2.5459** (FPR 0.0391), the WRONG arm VALID on all 8 seeds (PSI 6.175870 against
  RANDOM's 2.271100–2.302899). (e) BEATS WRONG **NOT MET**, t = **−5.2271** (FPR 0.0312). **The signs of (d)
  and (e) are a finding of their own and not a separation**: the BAND-PERMUTED corruption beat both the true
  prior and the marginal-matched null (wrong 0.25–0.50, seeded 0.00–0.375, random 0.00–0.375), so on this task
  destroying laminar target identity HELPED. Nothing is attributed to the prior from it. **THE LEARNER IS
  DELETED** on its own criterion, t(d_f) = **−13.0154** (FPR 0.0430): the FROZEN twin scored 0.75–1.00 against
  the learning arm's 0.00–0.375 on every seed, so `substrate/kernel_plasticity.py` is gone (2.9 — a learner
  that moves weights without an attributed benefit is a null). What the null clause does to this row: US3's
  "beatable prior" is NOT MET for the H01 WIRING BEYOND ITS MARGINALS on this task; `cortical_prior` and
  T062's artifact remain REFERENCE DATA; `h01_ingest.population()` is retained as the harness's FIXTURE and
  loses its prior role. The claim is bounded by 2.2: the null RETAINS H01's degrees, signs and magnitudes, so
  this cannot separate "H01 contributes nothing" from "H01's useful information is what both arms share".
  The host clause was NOT MET on the pinned run (`daemon_restarted = True`); the campaign was executed three
  times across four daemon PIDs with identical per-seed numbers and identical t-values, and pinned once.*
- **X1 — the scale target is a CAPABILITY, not a width (T088).** *RATIFIED by the owner 2026-09-06; the full row is
  in `PROPOSED-ROWS-2026-09-06.md`.* T065 derives a width; nothing in this plan said what the brain must be able to DO
  at it, so "superhuman" had no referent and no red. Before the width is built, name ONE task on which this brain's
  competence is measurable (next-category prediction on the live stream, C0's twenty-item battery, or SC-013's
  reasoning criterion — chosen from what the brain already does, never invented for the comparison) AND for which a
  HUMAN number exists under the SAME protocol: measured on this host with the protocol recorded, or cited with its
  protocol quoted and its differences from ours listed. State the target as a percentage of that number, with parity
  and above-parity named in advance so the threshold is written before it is approached. Control: a PRE-SIZED twin at
  the same width (a gain must be growth's, not width's), plus the human baseline re-measured so its variance is on the
  record. Red (X-R1, Part F). Gate: `gates/capability_bar.py --assert` (BUILT 2026-09-06 in substrate/, not tools/: every
  sibling gate lives there and the p4c ratchet counts tools/ files as ungoverned) over a registry of (task, protocol, human
  number, provenance, brain number, date), COUNTED on today's tree first (expected: zero rows and one refusal). What it
  does NOT claim: a percentage on one protocol is a fact about that task, never about general capability, and never a
  licence for "superhuman" outside the registry.
- **Exit: T071** (US3 exit): prior separation + paging verdict + **the region charge gate at
  floor(all-but-exempt)** (FR-015, kept).
  *DATED NOTE 2026-09-09 (T063 CLOSED): **"prior separation" reads NOT MET.** T063 defined it for the first
  time (pre-registration 2.6) as conjuncts (b), (d) and (e) together — the harness separates the true prior
  from its marginal-matched null AND from its corruption on one task — and the campaign read all three NOT
  MET (b −0.2277, d −2.5459, e −5.2271) with the instrument PROVEN NOT BLIND ((c) +9.2601). This is a
  measured negative, not an unrun item: T071 inherits the reading, and the two remaining halves of the exit
  (the paging verdict, the region charge gate at the floor) are untouched by it. What T071 may NOT do with
  it: read it as "H01 contributes nothing" — the null retains H01's degrees, signs and weight magnitudes
  (2.2), so the reading is restricted to wiring information BEYOND those marginals on this task.*
  *DATED NOTE 2026-09-10: **T071 CERTIFIED — `evidence/s2-exit.md`.** All three named items READ,
  two of them NEGATIVE, and the gate is discharged by the certification's EXISTENCE, not by a pass.
  Item 1 prior separation **NOT MET**, inherited from T063 and not re-run ((b) −0.2277, (d) −2.5459,
  (e) −5.2271, licensed by (c) +9.2601 at `f37fe90`). Item 2 the paging verdict — **SC-007 satisfied
  by its second branch** and the paging CAPABILITY a measured **LOSS** (memory MET on every
  conjunct; the bounded secondary missed by an order of magnitude, 35.2× raw / 26.0× corrected
  against a 3.0× bound; the deletion existence-checked commit by commit). Item 3 the region charge
  gate, the ONE fresh measurement, run at the head: `8 of 16 CHARGED (10 evidence records; 0 exempt,
  ceiling 0) … floor holds: 8 >= 8`, rc 0, reproducing the pre-registered expectation exactly. The
  item's INTERPRETIVE STEP was written before its number: "at floor(all-but-exempt)" is READ by (A),
  the recorded floor over the non-exempt denominator with the identity intact (**MET**, identity 6
  of 6), and (B), every non-exempt region charged, is REPORTED beside it (**NOT MET**: six
  reachable-uncharged, two unreachable). Both rows are in the Verdict table and the panel's
  pre-registration-honesty lens is asked first whether choosing (A) is a relabelling. This bullet's
  text above is untouched.*
  *PANEL 2026-09-10 (pre-registration-honesty lens): reading (A) ruled a relabelling -- item 3 is
  recorded NOT MET under (B), 8 of 16 at d9dd3c0; the FR-015 ratchet (8 >= 8, 0 <= 0, identity 6 of 6)
  holds and the floor pin is unchanged; all three named items therefore read NEGATIVE; the
  gate-by-existence is undisturbed.*

### Combined architecture and execution order - Brian2, durable learning, fluid LSM and annealing

**ADDED 2026-09-22.** One brain, one durable lake, one ordered program. Preserve every earlier
measured null, retirement and outstanding exit; adding a framework or optimizer closes none of
them. The owner's shared review points to THIS plan, not a separate replacement architecture.

```text
observations / interactions / outcomes
    -> versioned records in brain_lake.bin
    -> verified recall + bounded sleep replay
    -> incumbent local synaptic learning -> held-out earned growth
    -> persisted learned state -> fresh-process continuation

Brian2 equation/event contract -> spiking substrate -> learned spiking readout
                                     ^       |
                                     |       v
                              bounded delayed NS feedback (N, experimental)

measured lake workload -> offline annealing -> validated derived cache/index plan
                                         -> guarded activation or keep incumbent
```

*DATED 2026-09-25 (owner; POLICIES P4d; `evidence/engine-structure-2026-09-25.md`): one brain now holds TWO networks,
the brain and its liquid reservoir, both built only through `make_brain()` (P4); still one durable lake and one
ordered program. The diagram above shows one substrate and one readout; the engine's loop, which the G workstream
builds and G9 tests end to end:*

```text
problem (G2, taught via G0) -> brain (grown neurons on the anatomical map; G7) -> attempt -> solved?
brain -grows-> new neurons -fed-> liquid reservoir (G1) <-weights transported- brain
reservoir -> readout neurons (brain-tuned: STDP / topographic / predictive coding; G5) -return path-> brain
unsolved -> grow again (G3), paused at the budget (UNSOLVED, kept open)
solved -> sleep: prune + save neurons and problem data (G6) -> lake -> recall (R1/R2)
```

The lake is memory, not itself a learner. Retrieval provides evidence or a replayable example;
the existing neural learner changes weights. New units must earn retention on untouched data,
not on a replayed training example. Fluid state supplies candidate temporal features, not an
answer oracle. Annealing searches storage/access configurations, not truth, labels or safety rules.

**Current boundary, inspected 2026-09-22 (not a new performance claim):**
`substrate/home.py` writes tagged records through `BinLog` to `brain_lake.bin`; its state,
episode and growth APIs remain authoritative. Segment and derived-index mechanisms exist, but
their existence does not establish that the main writer uses them. `Brain.recall_episode_durable`
already has attractor, recent-window indexed recall and an exact sub-cue whole-lake fallback;
do not delete that fallback or claim old episodes are categorically unreachable. The deep path
is a scan, not evidence of bounded-cost retrieval. `Brain._sleep_tick` separately replays the
episodic attractor and the interaction learner; the latter's ring is process-local and is not
hydrated on restart. `Brain._wake_tick` feeds the grower live percept/category observations.
None of these facts proves a single durable replay-to-growth learning loop; T093's reopened
continuity work remains open.

**Execution order (the task numbers are identifiers, not a new numerical schedule):**

1. B1/T101 establishes and accepts the Brian2 runtime contract. R1/T102 audits the incumbent
   retrieval path and preregisters its bounded-cost successor; it may run alongside B1.
2. R2/T103 adds restart-safe, typed sleep replay; R3/T104 evaluates its contribution to the
   incumbent learner and grower. Coordinate their state inventory with T093/L4, not a second
   persistence subsystem. No claim of end-to-end continuity precedes both sets of restart proofs.
3. N1-N5/T096-T100 keep their Phase 2 exit and Phase 4 consumer prerequisites. B1 precedes N2;
   when N4 selects durable recall/replay as its task, R1-R3 must first supply that accepted path.
4. A1/T105 records the workload and feasible search space after R1; A2/T106 can evaluate copies
   offline. A3/T107 activates only a proven candidate after affected R2/R3 continuation tests.
   Neither A nor N bypasses T073/T074, Phase 4's exit or FR-025/OD-2 for autonomous promotion.

### B workstream - Brian2 is the framework, not a new learning rule (T101)

**B1 / T101; FR-037, SC-015.** Brian2 replaces SNNTorch as the equation/event reference and
framework target. The current migration supplies a Torch `BrianLIF` execution bridge checked
against a real Brian2 `NeuronGroup` in a child process; it replaces former SNNTorch call sites,
not every custom neuron or live kernel. Torch remains the tensor engine. Surrogate-gradient
compatibility in training experiments is not authorization to replace governed local/e-prop
learning with BPTT. Preserve the applicable gradient-claim/transport gates.

Pin threshold equality, reset timing/modes, dt/units, membrane/spike schedule, synaptic delays,
refractory behavior where used, precision, local updates and RNG ownership before converting any
additional model. Inventory the custom kernels and declare their boundary rather than silently
relabeling them Brian2. Accept each migrated model only with executable Brian2 parity and its
behavioral controls, plus fresh-process checkpoint continuation and measured host cost.
Unsupported semantics must refuse explicitly; never silently substitute a different neuron.

The pinned Brian2 2.10.1 import enables the GIL in the measured cp314t environment. Keep actual
Brian2 imports in an isolated simulation/reference worker while the long-lived brain stays
free-threaded; count worker startup, IPC, peak memory and checkpoint work in comparisons. No
whole-program standalone rewrite is implied. A worker-backed live model must prove bounded
timeouts, deterministic state transfer and failure handling before deployment. The existing
bridge is an implementation starting point, not proof that this broader acceptance is complete.
Official [Brian2 runtime/standalone documentation](https://brian2.readthedocs.io/en/stable/user/computation.html)
describes the execution choices; the free-threading disposition here comes from this host's test.

B-R1 must fail on altered threshold/reset/schedule and on a parent GIL regression; correct
Brian2 traces and unchanged local learning are the controls. Missing required checkpoint state,
silent unsupported-mode fallback and a resource-overrun candidate must also be refused.

*DATED 2026-10-02, owner chose 'CPU ref + Torch/kernel GPU' from the session's options:* Brian2 stays the CPU parity
oracle in its isolated subprocess and GPU work runs on Torch CUDA (P5); there is no brian2cuda arc. This supersedes the
owner's 2026-09-29 brian2cuda request (the operator's carried openings). The compiled procedural-reservoir kernel (a
2026-09-30 scratch probe) stays a probe; adopting it would be a new row.

### R workstream - durable recall becomes retained learning (T102-T104)

**R1 / T102; FR-038, SC-016.** Preserve the three recall tiers and verified slot matching while
measuring their coverage, false matches, abstention, latency and memory at a fixed lake watermark.
Include episodes older than the resident capacity, ambiguous and absent cues, duplicate events,
corrupt/stale derived indexes, and a new-process restart. A replayable bounded-memory scan or
derived historical index may replace the costly scan only after reproducing its exact-match
guarantee. An approximate index may propose candidates, never supply unverified confidence.
Use incumbent `lake_index`/`lake_recall` mechanisms where suitable, with a measured disposition
if they do not fit; no parallel source of truth. Delete/rebuild derived data from the lake and
prove identical logical contents. A corrupt index falls back safely or refuses visibly; it must
not make durable records disappear. Freeze workload splits and accuracy/cost limits before tuning.

**R2 / T103; FR-038, SC-016.** Hydrate bounded sleep replay from the same lake through the
incumbent interaction learner and plasticity stack. First inventory the actual learner inputs.
Persist stable event identity, stream/session identity, sequence/timestamp, schema/encoder version,
input or resolvable source reference, target/outcome when observed, provenance and validity mask.
An autobiographical `who/what/where/when/affect` record is NOT automatically a numerical
percept-target pair; legacy records missing required fields are explicitly ineligible for that
learner, not padded with fabricated features, rewards or labels. Genuine repeated events remain
distinct; idempotent hydration must not insert the same source event twice into the active queue.

Replay only training-eligible records, maintain within-sequence order and boundaries, and never
join the end of one episode to another as a true temporal transition. Persist sampling RNG,
watermark/cursor, replay counts and learner continuation state at the declared boundary, with
record migration/upcaster/retention dispositions. Replaying an event again in a later bounded
training pass is allowed and counted; it is not new evidence or a new external observation.
Use a baseline uniform/recency policy before any adaptive prioritization. Surprise/salience
scores may prioritize eligible examples but are not rewards. A recalled episode cannot validate
its own claim or trigger hardware action; replay has no motor side effects.

R-R1 proves old-record retrieval, false-match refusal and rebuild equality. R-R2 kills/restarts a
scratch brain with NO new user turns and requires the next eligible sleep replay, weight updates
and cursor advancement to match its uninterrupted twin. Its reds omit a meaningful state carrier,
duplicate queue hydration, reorder a sequence, inject a held-out item and remove a required field.
The no-replay and valid-restart controls run through the actual consumer, not a mocked counter.

*DATED 2026-09-27 (extended sleep):* the one scheduler may run repeated, resumable sleep stages
over prior eligible experience, with no new external teaching, wake-chronology advancement or
motor side effects. Declare stage, wall/compute/replay/update/structural-candidate budgets,
participating populations, pressure baseline, pending candidates, RNG, cursor and learner traces
as durable or reconstructible state. R-R2 also interrupts a staged bout and requires the next
replay, stage and accepted state to match an uninterrupted twin. NREM/REM names identify
engineering hypotheses, not measured biological equivalence or fixed human-duration timers.

**R3 / T104; FR-039, SC-017.** Compose replay with `NeurogenesisSelfImprove` and the incumbent
local-learning/growth gate; do not add a competing neurogenesis engine. Its temporal contract
must distinguish offline training sequences from new wake observations: replay does not advance
the live chronology, feed live accuracy estimates as fresh evidence or inflate growth triggers.
Candidate growth is considered only under the preregistered residual/capacity rule, and retained
only for prospective held-out improvement at the existing resource limits. The earlier L2 null
stands; this is a separately tested replay contribution, not a relabeling of that failed trigger.

Compare equal-compute no replay, uniform replay and ordered/selected replay with growth OFF/ON;
report retention and interference on old tasks as well as acquisition on new tasks. Split by
source episode/session BEFORE indexing, replay selection or tuning, and pin evaluator inputs
against contamination. Apply Part F's paired-seed rule, prospective effect-size/regression limits,
and silence newly admitted units against an equal-count pre-sized control. A gain from extra
updates alone is not a growth gain. R-R3 fails if replay gives no registered benefit, if new
units do not causally earn retention, if forgetting exceeds the limit, or if the gain disappears
after a fresh-process restore. Persist accepted weights/topology/optimizer-local state and
lineage in the one lake; reject the losing candidate without losing source memories. T093 still
owns the broader continuity census; passing this workstream does not close its other carriers.

*DATED 2026-09-27 (sleep plasticity):* compare fixed-topology plasticity ON/OFF, then eligible
structural plasticity ON/OFF, with replay and compute matched; each arm beats or retires its live
incumbent in `Brain._sleep_tick` (P2): the `_sleep_caps` switches (replay, benna_fusi, structural) and
`attractor.sleep`. The structural incumbent, `sleep/structural_rewiring.py`, was refused on
2026-08-26 and at T054-ii, then wired at T058 (2026-09-01) and runs default-on; its OFF arm switches that
cap off, and no structural verdict is read unless measured turnover exceeds zero (its live turnover is ~0
by design). Compare staged versus flat replay
and short/medium/extended budgets; stage-order shuffling is a control if order is credited.
Interleave recent and older experience, report generalization, old/rare-task retention and cost,
and disable learning during evaluation. Development validation may choose candidates; an
untouched final test judges the resulting policy after a fresh-process restore. Synthetic
variations remain marked internal and never become observed facts, labels or rewards. A duration
gain caused only by extra updates, leakage or forgotten prior skills is not an accepted benefit.

*DATED 2026-10-28 (owner #1039):* of the incumbents named in this note, the `replay` and `benna_fusi` switches and
automatic `attractor.sleep` learning were retired on 2026-10-13 (see the dated note under "Sleep already prunes" in
the engine territory list below); `Brain.neuter_sleep` refuses them, so ON/OFF arms for them cannot be constructed.
The `structural` switch remains and is the only `_sleep_caps` entry. The sleep requirement itself is kept.

### A workstream - simulated annealing for lake access, not memory deletion (T105-T107)

**A1 / T105; FR-040, SC-018.** Pre-register an offline/sleep-time discrete search over bounded
derived-cache membership and index/access configuration on a frozen, representative query trace.
Co-recall grouping may reorder DERIVED lookup structures, never the canonical event sequence.
Keep replay selection fixed in the first experiment to isolate storage effects. Record warm and
cold cache runs, rare/old queries, access drift, p50/p95 latency, peak resident bytes, physical
reads, write amplification, checkpoint/rebuild/restart cost and total optimizer amortization.
Use chronological train/validation/test query splits; no held-out query informs the search.

For feasible configuration x, preregister normalized scales and nonnegative weights in:

```text
J(x) = wL * p95_latency/L0 + wM * peak_bytes/M0
     + wI * physical_reads/I0 + wW * write_bytes/W0 + wC * rebuild_cost/C0
accept worsening proposal with probability exp(-(J(new)-J(current))/temperature)
```

Every denominator is positive and fixed from the baseline, never the candidate. Feasibility is
checked BEFORE scoring/acceptance: exact retrieval/retention/rebuild correctness, bounded staleness,
memory/latency/append limits and source-event order are hard constraints, not cheap penalty terms.
No temperature can accept an infeasible candidate. Pin neighborhood moves, initial temperature,
cooling/reheat policy, seeded RNG, evaluation budget and stopping rule on training/validation;
keep the best feasible configuration separately because the last accepted state may be worse.

**A2 / T106.** Reuse incumbent storage/measurement primitives. Compare annealing with unchanged
configuration, measured LRU/recency cache policy, greedy search and equal-budget random search.
Score all candidates on identical trace/seed pairs and actual end-to-end costs, including search
and build cost over a declared deployment horizon. Require a prospective held-out primary benefit
over the incumbent AND simpler search controls without violating any secondary bound. A-R1
rejects invalid candidates and bad acceptance/schedule/RNG behavior using constructed controls;
A-R2 fails on no benefit, hidden search cost, trace leakage or a regression after workload drift.
An optimizer returning a lower training objective is not a demonstrated lake improvement.

**A3 / T107.** Write candidates only to disposable derived state against a recorded lake
watermark. Validate logical equality, source digests and continuation before an atomic manifest
switch at a safe boundary; concurrent appends require watermark reconciliation or a retry, never
a stale switch. Keep the prior derived configuration recoverable and refuse corrupt/incompatible
candidates. Persist accepted config, workload/evaluator hashes, RNG/search state, costs and lineage
in the existing lake state/retention system; a missing cache is rebuildable, not amnesia.
Fault-inject interrupted builds and switches and demonstrate recovery with an unchanged canonical
lake. A-R3 also refuses wake-path optimization, unbounded search and self-reported candidate scores.
Autonomous later promotion needs T073/T074 and FR-025/OD-2; no new approval for protected surfaces
is implied here. A failed candidate leaves the incumbent running and its failure evidence visible.

This first search cannot delete or downgrade IMMORTAL records, rewrite facts/labels, change
durability/fsync policy, mutate canonical segments, alter compaction retention, resurrect the
retired neuron pager, or create a second learned-memory store. Physical re-layout/compaction or
adaptive replay optimization would need a separately preregistered extension with its own
migration and learning-attribution proof. Simulated annealing is a search heuristic, not a claim
that stored data becomes intrinsically more intelligent. Earlier
[annealed data-placement research](https://research.ibm.com/publications/improving-server-performance-on-transaction-processing-workloads-by-enhanced-data-placement)
motivates a comparison, not a performance prediction for this brain.

All B/R/A behavioral and promotion instruments above are planned, not asserted to exist in CI.
Keep the gate-before-rule discipline: implement each instrument and demonstrate its constructed
failure before enforcing it. Register modules, routes, provenance and invention attribution as
required by FR-030/FR-031. No production lake writes or safety-envelope changes are part of this
plan-consolidation amendment.

### N workstream - Navier-Stokes coupled to a liquid state machine (T096-T100)

**ADDED 2026-09-14** (owner request 2026-09-13, retried 2026-09-14): planned experimental
workstream, **OPEN / UNBUILT**. FR-036 and SC-014 own the requirement and composite success
criterion; this section owns its design and order. It starts after Phase 2's exit disposition,
alongside Phases 3/4. Its live deployment waits for its own gates and the relevant Phase 4
wake/recall consumers; its self-improvement registration also waits for Phase 5's existing gates.
It discharges none of the older learning, persistence, cognition or integration deficits.

**Combined 2026-09-22:** N2 uses B1's accepted Brian2 neuron/event contract, with the real
simulator isolated from the free-threaded parent. N3 composes R2/T093's state inventory and lake
continuation protocol rather than adding a parallel checkpoint store. N4's memory arm, if selected,
uses the accepted R1-R3 path and frozen replay policy. A-workstream cache optimization is held
fixed across N arms so a storage change cannot masquerade as a fluid-computation gain.

**N1 / T096 - formulation and pre-registration.** Combine an ARTIFICIAL fluid reservoir with
the existing spiking substrate and learned readout. *(DATED 2026-09-25, the engine: the spiking substrate here is the
engine's liquid reservoir, G1's selected pool, and the readout is its readout neurons, G5; FR-036's note.)* The fluid supplies recurrent temporal state;
spikes drive it and receive its feedback. This is a new engineering hypothesis, not a derivation
of neurons from a fluid. The [liquid state machine framework](https://pubmed.ncbi.nlm.nih.gov/12433288/)
supports recurrent spiking computation with a readout; it does not validate this particular hybrid.
Neither a universal edge-of-chaos optimum, an invented neural Reynolds number, nor a consciousness
claim is part of this design. Establish fading memory/input synchronization for the COUPLED system
empirically under the registered input envelope; positive viscosity alone cannot establish it.

Use a fixed small 2D periodic grid initially, fixed positive density rho and viscosity nu, and
declared nondimensional space/time/velocity scales. Let u be velocity, p the periodic pressure
with zero spatial mean, r filtered per-neuron spike activity, and P0 the zero-mean Helmholtz
projection onto divergence-free fields. The continuous target and discrete coupling contract are:

```text
du/dt + (u . grad)u = -grad(p)/rho + nu * laplacian(u) + P0(B r)
div(u) = 0
alpha = exp(-dt/tau); r[k+1] = alpha*r[k] + (1-alpha)*s[k]
u[k+1] = NSstep(u[k], P0(B r[k]), dt)
Ifluid[k+1] = g * tanh(C u[k] / U_ref)
```

Here s[k] is normalized per-tick spiking activity and tau is the declared filter time constant;
B maps activity into two-component grid forcing, C samples/mixes velocity into neuron currents,
and U_ref > 0 is a fixed persisted velocity scale. B/C are seeded, REALIZED arrays persisted in
full, with declared dimensions and norm bounds. The LIF update at tick k consumes its already
buffered Ifluid[k] plus the incumbent input/recurrent currents. All right-hand sides use old
state and commit together, giving one explicit step of feedback delay and no algebraic loop.
Readout features come from spikes through the incumbent learned readout; no fluid-to-answer bypass.
Local synaptic/readout learning uses the retained incumbent rules. No global adjoint or
backpropagation is introduced as the live synaptic learner; PERC/adjoint extensions are outside
this first design. Freeze growth, topology and realized B/C within each paired trial; any candidate
change happens only at a recorded trial boundary, with the same initial spiking state for all arms.

Before scored runs, record the grid, initial-state/input envelope, scales, nu/g/tau and B/C search
domains, numeric tolerances, washout/horizon, readout schedule, benefit/regression thresholds,
solver policy and hard compute/memory/latency/checkpoint budgets. Tune each arm on training/validation
only, with equal search effort; freeze the protocol before opening held-out data. Use Part F's
eight paired seeds and uncertainty rule, adding prospective effect-size thresholds and intervals;
do not select a threshold after seeing a result. A larger grid needs a measured benefit and a new
budgeted comparison before adoption.

*DATED 2026-09-30, T096 pre-registration amendments (owner in chat, Claude session cf7ee8c1, 2026-09-30: "N1
pre-registration"; folded after a three-lens Codex gpt-6.1-sol panel the same day).* The 2026-09-16 evaluation's
nine blockers (three lenses, 36 findings filed, 9 stood after refutation) and the 2026-09-15 notes, restated
against the tree after the 2026-09-25 engine and G1(b). They bind before T096 freezes; each changes the protocol,
none is a result.
1. **N-R4 owes a positive control.** Add a PLANTED arm (a constructed arm carrying a known temporal advantage, in the
   form of Part F's H-R1 PLANTED control), scored by N-R4's own scorers on the same eight seeds, protocol and budget;
   it must clear t > 1.895 or the harness is BLIND and any N-R4 null is unreadable. Its fixture must give per-seed
   differences that are not all equal (`paired_contrast` reads an all-equal set as degenerate, t = 0), or the
   degenerate case is read under that function's own rule, declared before the run.
2. **N-R2 is differential.** At g = 0 the spike filter is itself a fading memory, so N-R2's conjuncts hold for the
   substrate alone. Restate it against the equally tuned spiking-only arm, and report the returned current's effective
   rank beside the verdict (a near-rank-1 common drive with one step of delay is the dead reservoir this section names).
   T096's frozen protocol names the observable (the memory/separation statistic N-R2 reads) and the margin by which the
   coupled system must beat the g = 0 substrate, registered once before any run; a difference with no margin is not a
   criterion (closing report, 2026-09-30).
3. **Control (a) is the hybrid's own substrate with the coupling removed (g = 0),** never a substrate swap. Since
   2026-09-25 that substrate is G1(b)'s selected g1 LSM (`reservoir/recurrent_pool.py`, `instruments/pool_selection.py::SELECTABLE`).
4. **Null disposition by charge.** Any SC-014 branch that does not wire the coupling to a live consumer under N5
   DELETES the solver and coupling modules in that fold (the re-landable hash is kept). P4d's rule that a null never
   deletes an owner-drawn part protects the reservoir, not this fluid coupling, which the engine drawing does not show.
5. **Backward passes are scoped by what the tape touches.** No adjoint or backward-in-time tuning of the brain's learned
   weights (2026-09-15 note 1). An adjoint solve is allowed only as an offline design instrument whose tape is confined
   to fluid state, with the filtered activity r[k] exogenous; a tape that reaches any membrane, spike or filtered-
   activity variable is forbidden. The adjoint module declares its symbol `EXACT_GRADIENT` in its own `GRADIENT_CLAIM`
   (the form `gates/gradient_claim_gate.py` reads), and that holds only while the symbol RETURNS a gradient and never
   steps an optimizer, and only under POLICIES' live-path reachability scope, not because it is called offline. Its
   reds are separate constructed tapes that reach a membrane, a spike and a filtered-activity variable, each of which
   must be refused, beside an accepted fluid-only tape; the declaration alone proves nothing (review-only, POLICIES).
6. **The fluid step is bit-reproducible by mechanism:** fixed backend, FFT plan and shapes, single-threaded, declared
   reduction order, and the exact contract governs: fluid, filter, delay-buffer and membrane state are compared
   byte-for-byte in N-R1's determinism arm and in N-R3's continuation, which REPLACES N3's "explicitly justified
   numerical tolerances for continuous state" for these carriers. Its red is a constructed broken arm (a changed FFT
   plan or reduction order) run in the same command beside the correct one, which must diverge (the determinism
   contract's own pattern).
7. **P2 on a pass.** G1(b) selected g1 as the one selectable pool, a benchmark verdict that licenses no adoption; the
   four research sources' own P2 dispositions stay open (g1b record section 2.9). On an SC-014 pass the hybrid is
   adjudicated against the g1 pool and each incumbent the measurement touched, naming its unique capability or its
   retirement before anything is removed; on anything else the coupling is deleted (item 4). The coupling never adds
   a second live reservoir.
8. **Dormancy:** ONE `dormancy_gate.EXEMPT` row tagged `wire` (not `permanent`) for the modules built before N5 wires,
   expiring on both branches; no `EXEMPT_METHOD` rows.
9. **Invention register:** its row lands in T096's own commit (`docs/INVENTION_REGISTER.md`), with a budget raise
   measured in that commit if one is needed.
- **Criticality is not the target; task gain is** (2026-09-15 note 2). Lyapunov, branching or "neural Reynolds"
  numbers are reported beside readings, never barred, and carry no derivation claim.
- **What Navier-Stokes is here** (owner question in chat, Claude session cf7ee8c1, 2026-09-30: "can we use the
  Navier-Stokes equation to predict the weights we can send to it"; the answer below is the session's reading): an ARTIFICIAL fluid coupled to the spiking reservoir as extra recurrent state. It does not
  model the reservoir, whose "liquid" is Maass's metaphor for fading perturbations, and it predicts no transported
  weights; those are read from the reservoir's own measured dynamics (P4d, G9).
Full evaluation: the operator's memory store, `archive/n-eval-2026-09-16/` (assessment, digest, notes).
*DATED 2026-10-02, owner chose 'Loop decides at its slot' from the session's options:* T096 sits outside the G chain.
The work loop decides whether to freeze it, with the 2026-09-30 amendments as written, as its own arc at a seam outside
any single-head campaign (after G8-3's push or after G1(c)'s results record), and records the call and its reason here.
T097-T100 stay outside the loop.
*DATED 2026-10-02, the work loop's call at the seam after G8-3's push (a session call under 'Loop decides at its slot'):*
T096 is NOT frozen in this loop. Reason: the owner's 2026-09-30 rule makes a reservoir bar's primary endpoint
FUNCTIONAL (a fed-in neuron, the reservoir, a brain-tuned readout, back to the brain), and nothing that endpoint needs
exists before G3 (feed) and G5 (readout neurons, return path); T097 cannot start before T109 anyway (amendment 3 makes
the hybrid's substrate G1(b)'s g1 pool, and this section's own clause puts T109 before T097). Freezing now would fix a
non-functional primary for a protocol nothing in the loop can run. Trigger: T096 freezes as the first arc of the stack
that schedules T097, after T109, with the engine sentence and a functional primary endpoint written in before any
T097 data; carried into that freeze: the coupling gain's name clash with the pool's `g`, the readout referent, N4's
live-brain task, budget ceilings as multiples of the measured g = 0 arm, the B/C growth surface, and the
INVENTION_REGISTER row (2212 of 2212 words: a measured raise). T096 stays open.

**N2 / T097 - solver and causal coupling.** *(Added 2026-09-23: if N2 selects G1(b)'s pool as its
spiking substrate, T109 precedes T097.)* Start with a periodic Fourier projection solver:
project initial velocity and every forcing/update, keep the velocity zero mode fixed at zero,
solve pressure on nonzero modes with its zero mode fixed, and use 2/3 dealiasing of nonlinear
advection. Pin the integrator and an explicit stability/error rule for dt/substeps against grid
spacing, measured velocity and viscosity (including any explicit diffusion restriction). Substeps
advance the fluid with the tick's frozen forcing; they do not invent extra neural ticks. Check
Taylor-Green unforced decay against its analytic solution and grid/time refinement; also check
divergence, finite state, and the forced viscous energy balance over the periodic domain:

```text
E = integral(|u|^2 / 2); dE/dt = -nu * integral(|grad u|^2) + integral(u . P0(B r))
```

This is dissipation plus forcing, not energy conservation. Bound forcing/current by the registered
maps and gain, never repair an invalid trajectory by clipping fluid velocity. A stability,
divergence, convergence, non-finite or energy-residual failure is a visible failed trial and RED;
no failed run is silently discarded, clipped into a pass, or retuned on held-out data. N-R1 owns
constructed solver faults plus correct analytic controls. N-R2 compares distinct initial states
under identical inputs, at the registered washout/horizon, and tests temporal separation and
memory against ordered/shuffled controls; synchronization alone could be a dead reservoir.
For this probe only, hold learned weights/readout identical and freeze plasticity; perturb only
transient fluid, LIF, spike-filter and delayed-current state. Fading memory means convergence of
these transients under common drive, never erasure of durable knowledge or convergence of differently
learned brains. Restore the registered local learning schedule for the behavioral trials.

**N3 / T098 - one durable brain.** Append versioned checkpoints to the SAME `brain_lake.bin` at
bounded cadence and promotion boundaries: fluid field/config, realized B/C and U_ref, r, delayed
current buffers, LIF state, synapses, readout and local-learning state, all RNG stream positions,
solver/backend/numeric/tick/version identity, integrator history if any, and proposal-parent lineage.
Use the existing lake framing and retention machinery, no second memory store and no unbounded
per-tick field dumps.
Declare per-record migration dispositions/upcasters and run round-trip reds under FR-030; preserve
the IMMORTAL policy and append budget. This does not revive the rejected paging layer.

N-R3 resumes in a FRESH PROCESS under a pinned deterministic runtime, replays the same remaining
inputs, and compares spikes, readout decisions and learning updates with uninterrupted execution.
Decisions/spikes must agree exactly; explicitly justified numerical tolerances for continuous state
are fixed before the run. Zeroed/omitted meaningful field, filter, delay, learner or RNG state,
corrupt records and incompatible versions must fail or be explicitly refused, never silently
restart from zero. Run the migration round-trip and measure checkpoint bytes/growth, append cost
and restart latency; the hybrid cannot claim durable continuity while any required carrier is absent.

**N4 / T099 - behavior and cost, conjunctively.** Compare (a) an equally tuned spiking-only LSM
*(DATED 2026-09-25: the engine's spiking-only liquid reservoir, equally tuned)*,
(b) the same hybrid with advection removed (diffusion-only), and (c) full Navier-Stokes feedback.
Use paired frozen inputs/seeds, identical readout training and parameter-search effort, and the
same measured compute, peak memory and latency ceilings, including solver and checkpoint work.
Declare comparable capacity and account for ALL extra fluid state; giving the cheaper arms less
tuning or hiding the solver cost invalidates the comparison. Score temporal memory/discrimination
AND an existing live-brain task/recall path selected before held-out evaluation. Full NS must beat
BOTH cheaper controls by the prospective primary task-benefit threshold, with the registered uncertainty
rule, while respecting regression tolerances on the other named outcomes (N-R4).

Disconnect or time-shuffle fluid feedback and silence the relevant grown spiking units, with the
equal-count pre-sized-unit control from SC-012b: the attributed useful task gain must deteriorate
at its registered threshold (N-R5), while the correct unablated positive controls hold. A pretty
flow, low physics residual, extra neurons or a changed output without useful performance is not
success. Numerical validity, useful temporal dynamics, continuation, incremental task benefit,
causal attribution and resource limits are ALL required by SC-014. A null/loss keeps its honest
evidence and removes the failed coupling from the claimed architecture under P8; it does not
weaken the target, turn diffusion's success into NS's success, or claim SC-014 passed.

**N5 / T100 - live wiring and improvement.** Only after N-R1 through N-R5 and budgets pass,
wire the hybrid into the declared wake/recall ports and repeat the behavioral, continuation and
latency gates on that live path. Register the governed modules/self-checks, manifest readers,
provenance and this invention's controls before claiming it is part of the working brain.
Before Phase 5 uses it, declare bounded viscosity, filter-time and coupling-gain mutation surfaces
with lake-persisted parent/candidate lineage, harness-only evidence and archive/retention decisions.
Keep realized maps/topology frozen per evaluation; changing them requires an explicitly declared
surface and renewed capacity/determinism tests. FR-025/OD-2's evaluator/invariant/safety protections
remain in force, including owner approval for protected diffs; motor outputs still pass the
existing arm gate. N-R6 refuses premature deployment, out-of-surface candidates, fabricated scores
and resource overruns. All six instruments and their registration are PLANNED, not already in CI.
Exit: a recorded SC-014 verdict, measured controls/costs and live disposition in this workstream's
future evidence record; all T096-T100 checkboxes remain OPEN until their own deliverables exist.

### G workstream - the SNDL engine: the owner's 2026-09-22 proposal and 2026-09-25 structure as gated rows (T108-T117)

**ADDED 2026-09-23** (owner, 2026-09-22 CDT: "Every part of the project now need to follow this
proposed innovation"; after the judgment: "Add to plan, R0 first", R0 being this plan's G0). Planned experimental
workstream, **OPEN**: G0 parts (a), (b) and (c) landed 2026-09-24 (`evidence/g0a-chat-correction.md`,
`evidence/g0b-reply-consumes-route.md`, `evidence/g0c-learner-persists.md`); every other part is unbuilt. FR-041 and SC-019 own the requirement and composite criterion; this section owns design and order.
*DATED 2026-09-25: titled "grow into the liquid ... (T108-T114)" until the owner's engine structure below; rows G7-G9
(T115-T117) added the same day.*

**Row ids.** G0-G9 name this workstream's rows only (G0-G6 until 2026-09-25). They are not `contracts/gates.md`'s G5 (the
replay gate), T078's gates (G3 stop, G4 void), `docs/PHENOMENAL_CONSCIOUSNESS_ALGORITHM.md`'s
gates G1 (saturation) and G2 (generator assertions) that C3 measures, or `docs/GF_PERCEPTION_INDUCTION_RESEARCH.md`'s
perception primitives G1-G13.

**The proposal as written:**
- a recurrent SNN solves a problem with its synaptic weights, and grows neurons when they cannot;
- the neuron goes to a liquid-state-machine reservoir and is "reinterpreted to become a readout
  neuron", tuned by STDP and "Topographical Clustering: Gaussian Spatial distribution";
- the reservoir is enriched with the brain's weights;
- after each problem, sleep prunes with STDP and simulated annealing while keeping capacity;
- memory lives in the durable lake.

Its four questions are neuron design (#1), brain-to-reservoir distribution (#2), readout
optimization (#3), and sleep plus durable memory (#4).

**The owner's structure (2026-09-25, SNDL-Engine.drawio; it replaces the proposal where they differ).** The labels,
verbatim (`evidence/engine-structure-2026-09-25.md` carries them with the geometry):
- Components: "Brain (split either by cortical columns or brain regions)", inside "DURABLE DATA LAKE THAT THE BRAIN
  LIVES INSIDE"; "New neuron(s) to solve a problem"; "Liquid Reservoir (Liquid State Machine)", drawn outside the
  lake ellipse; "Readout neurons (Contain relational properties to connect to the brain, tuned by the brain)".
- Connections: (1) brain -> new neurons; (2) new neurons -> reservoir, "Neurons is fed into the Reservoir"; (3) brain
  -> reservoir, "WEIGHTS TRANSPORTED BY THE BRAIN"; (4) reservoir -> readout neurons; (5) brain -> readout neurons,
  "THE BRAIN TUNES NEURONS VIA A LEARNING RULE (e.g.: STDP, Topographical Clustering, Predictive coding)"; (6)
  readout neurons -> brain, "THE NEURONS GAIN RELATIONAL PROPERTIES AND INFORMATION TO CONNECT TO THE BRAIN".
- Callouts: "AFTER GAINING NEW NEURONS, THE BRAIN STOP GENERATING NEW NEURONS AND ATTEMPTS TO SOLVE THE PROBLEM. IF
  THE PROBLEM DOES NOT GET SOLVED, THE BRAIN REPEATS TO GENERATE MORE NEURONS UNTIL PROBLEM IS FULLY RESOLVED."; "AFTER
  PROBLEM IS SOLVED, THE BRAIN RUNS A SLEEP CYCLE TO PRUNE AND SAVE THESE NEW NEURONS AND DATA OF THE PROBLEM. THE
  BRAIN DO SO USING A METHOD (Either Simulated Annealing or something different)"; "THE BRAIN CAN RECALL ANY
  INFORMATION WITHIN THE SAME DURABLE DATA LAKE ENVIRONMENT BECAUSE IT LIVES INSIDE THE SAME ENVIRONMENT".
- The owner's answers: "Weights transport is allowed as long as the engine can work, the repo should be reorganized
  to fit the new structure as well. 2 networks are allowed as long as it fits the new engine structure"; and "The
  brain regions should be neurons and not coded like the current work tree structure on github, the engine grows the
  neurons and attaching them over time, it could be either cortical columns or anatomically accurate brain, I don't
  know which structure to consider since we need to do more research on the brain design philosophy through web
  grab".
- The owner's four decisions after the research brief (each its recommended option): the organizing unit is C,
  "grown columns on an anatomical map" (G7); G1(b) "Spiking only can win" (G1); unsolved problems "Pause at a
  budget" (G3); the reservoir's state "In the lake, rebuilt at start" (the carriers rule below).

**Disposition.** Judged 2026-09-23 under this plan and POLICIES.md by a six-round Claude/Codex
cross-critique. Later reviews corrected several of its tree readings (`d18a3be`, `b2f9da7` and the
2026-09-23 panel fold).
- **Not a policy.** POLICIES.md P2's corollary puts an architecture direction in a design note, not in
  POLICIES.md. It is pursued as gated rows on the owner's "Add to plan, R0 first"; P0 and P8 give
  credit only at measurement. The 2026-09-14 precedent applies: a design with falsifiable gates, no
  implementation claimed. *DATED 2026-09-25: SUPERSEDED where it conflicts. The owner ordered POLICIES.md itself to
  follow the engine; it is recorded there as the PROVISIONAL directive P4d under P2's dated owner exception (a
  disclosed session call). The rows stay gated, and P0 and P8 still credit only at measurement.*
- **The plan's reading** is growth INTO one recurrent substrate, with the readout a distinct decoder
  role. The proposal as written also describes a separate reservoir fed the brain's weights, which
  P2 and P4b refuse (below). *DATED 2026-09-25: SUPERSEDED by the owner's answer and structure; two networks and
  brain-to-reservoir weight transport are permitted under POLICIES P4d's conditions (the next three bullets).*
- **"Reinterpreted as a readout"** is tested separately, as readout self-feedback (version 2).
  *DATED 2026-09-25: SUPERSEDED; the return path is a full connection (below).*
- **No weights are copied into a second structure** (P2, P4b). Learned content moves by replayed
  experience (R2). *DATED 2026-09-25: SUPERSEDED by the owner's "Weights transport is allowed as long as the engine
  can work" (the transport bullet below).*
- **The plan's reading (owner 2026-09-25; replaces the 2026-09-23 reading).** A two-network engine inside one brain
  (P4; POLICIES P4d). (1) The brain grows new neurons for a problem it cannot solve, in column-sized batches placed on
  an anatomical map; its regions or columns are labels on those grown neurons (G7). (2) The new neurons are fed into
  a separate liquid reservoir (G1's selection), and the brain also transports weights into it. (3) The reservoir
  drives readout neurons, which the brain tunes by a learning rule and which connect back into the brain (G5). (4)
  Growth alternates with attempts until the problem's solved predicate holds, paused at a budget (G3). (5) After a
  solve, sleep prunes and saves the new neurons and the problem's data in the one lake (G6), and the brain recalls
  from there (R1/R2). Each connection is credited only at its own red, and the whole engine only at G-R9 (G9).
- **Brain-to-reservoir weight transport is PERMITTED on a measured condition** (owner 2026-09-25: "Weights transport
  is allowed as long as the engine can work"). Two forms run as arms: a value copy of declared brain weights into the
  reservoir at a recorded boundary, and the brain's activity driving the reservoir. The condition is measured in G9,
  by G-R9 (i) and G-R9 (ii)'s transport neuter (POLICIES P4d's null rule); after G9, P2 keeps one form and retires
  the other. The copy is not a second durable store (P4b): the reservoir's state
  lives in the one lake with lineage to the source weights' digest and boundary (the carriers rule below). It is not
  the transport the e-prop invariant forbids (a transposed forward weight feeding a weight update); that rule is
  unchanged. Experience still moves by replay (R2).
- **The readout return path** (connection 6: "THE NEURONS GAIN RELATIONAL PROPERTIES AND INFORMATION TO CONNECT TO THE
  BRAIN") is a full connection: G5 owns it and G9 charges it. G1's (d)/(d0) readout self-feedback stays only as its
  diagnostic precursor.

**What the tree already has.** Static reads at `a9b5340`; charge is UNVERIFIED unless stated.
- **The grower is cascade-correlation-shaped and stateless.** `NeurogenesisSelfImprove` with
  `NGSNN.fit` draws a multi-scale random candidate pool, adds a 1e12 bonus to Eq. 7-passing
  candidates before top-k selection, and keeps a selected candidate with positive residual reduction
  or passing consistency, subject to the zero-variance restriction; every candidate is the same LIF.
  In float32 that bonus leaves a spacing of 65,536, so passing candidates can tie and lose their
  residual-reduction order (found 2026-09-23; the grower's own arc owes it). It is STATELESS per
  percept: `NGSNN._rates` starts at V = 0 and has no recurrent weight. The persistence-informed
  oracle beats LIVE 8 of 8 (t 2.97, `evidence/l-parallel-arms.md`).
- **Unread anatomy.** `growth/placement.py` gives every grown unit a fractional cortical DEPTH, a
  layer and an immutable Dale sign, persisted, with no computational reader (Part E: "placement
  has no reader").
- **A driverless wiring table.** `reservoir/cortical_microcircuit.py` holds the measured
  Potjans-Diesmann `CONN_PROB` (fixed in-degree); its dormancy row says "NOTHING DRIVES IT".
- **Measured positions.** The gitignored `data/h01/h01_c3_graph.npz` holds `xyz_nm` for 14,215 signed
  somata and 70,001 aggregated connected pairs; the tracked `tools/h01_c3_graph_pin.json` carries both
  counts.
- **Four idle reservoirs.** `reasoning/spiking_ssm.py`, `reservoir_eprop.py`, `sorn.py` and
  `random_boolean_network.py` have no importer outside `reasoning/`.
- **A live but self-supervised chat learner.** `readout/interaction_learning.py::SpikingInteractionLearner`
  (R-STDP, one neuron per intent) IS live: `Brain.respond` → `LiveBrain.chat` → `learn_turn`. But:
  - it is SELF-LABELLED from the keyword firewall: `LiveBrain.chat` forwards `feedback`, but
    `Brain.respond`, the canonical entrypoint, never supplies one;
  - the reply discards its prediction;
  - its weights are unpersisted (`delta_sink` is None; T064);
  - the sleep tick overwrites those weights (rewire, relax) and replays its ring.
- **Sleep already prunes.** The sleep tick runs R-STDP replay, `StructuralRewiring.rewire`, the
  Benna-Fusi relax, `AttractorNet` downscale-and-prune (measured 2026-08-05: real removal, no
  demonstrated benefit) and the earn-your-place prune. No simulated annealing exists in the tree.

*DATED 2026-10-28 (owner #1039; found stale by the 2026-10-27 cloud audit; nothing above is edited):* the two
sentences above that put the Benna-Fusi relax and ring replay in the sleep tick are superseded at HEAD. Owner
answer #1037/#1039 (2026-10-11), verbatim: "Adopt these three decisions". The question it adopted is the
coordinator's wording, not the owner's (relayed by codex-sndl-coord-1010): "R2 stops all learning writes after a
write failure until restart, with its old failed-write test updated in a dated amendment; G6 includes every plastic
circuit in the eligible-brain arm; R3 retires the three capabilities that failed their frozen tests, while keeping
the sleep requirement." Implemented in `ce57a905` (2026-10-13): automatic interaction replay/deposit, the
Benna-Fusi rest/rebind ("relax") and automatic `AttractorNet.sleep` learning are retired; `Brain.neuter_sleep`
raises `retired sleep capability ... owner1039; amendment2026-10-13` for `replay`, `benna_fusi` and `attractor`,
and `Brain._sleep_caps` holds `structural` only. The sleep tick keeps `StructuralRewiring.rewire`,
`AttractorNet.downscale_prune` and the grower's refit with its earn-your-place prune. Record:
`evidence/g6-sleep-durable-memory.md` section A3 (also `g3-growth-loop.md`, `g5-readout-variants.md`,
`r1-bounded-recall.md`, `r2-typed-replay-hydration.md`).

**Rows.** Each row is its own arc under A.4, with its red in Part F.

- **G0 / T108 — repair the chat channel (FIRST within G).**
  - (a) An external correction path into `learn_turn(feedback=...)`, with provenance: an
    authoritative correction vs a superseded self-label.
  - (b) The learned route consumed by the reply, charged by a neuter-A/B (P3).
  - (c) The learner's state persisted, with a fresh-process red (P4b). The current checkpoint goes
    to `_T_STATE` (0x07, superseded-frame exemption). If the 0x09 route is chosen instead, G0
    completes T064's surviving 0x09 live-writer and restore work, not T064's void unit-block
    deliverable. Teaching episodes are typed in `_T_EPISODE` (0x04).

  The repaired learner is the incumbent every later G row must beat. G-R0.
  *DATED 2026-09-24: part (a) landed and read PASS on its pre-registered clauses (R-a1, R-a2, R-a3), with both
  provenance parts' reds reached by their neutered twins (`evidence/g0a-chat-correction.md`). Part (b) landed
  the same day and read PASS on R-b1a, R-b1b, R-b2, R-b3 and R-b4: the reply asks about the learned route's
  reading and answers only after the person's yes (`evidence/g0b-reply-consumes-route.md`). Part (c) landed the
  same day and read PASS on R-c1, R-c1x, R-c2, R-c3 and R-c4: a restart reproduces the learner through both production
  hooks, with the authority rebuilt from typed teaching events (`evidence/g0c-learner-persists.md`). All four G-R0
  clauses now have a PASS on their pre-registered corpus and seeds; T108's checkbox waits for the stack's battery.*
- **G1 / T109 — select and attribute the engine's liquid reservoir (the memory-mechanism diagnostic on the live
  percept stream; retitled 2026-09-25).**

  FIRST freeze a causal information-and-feedback contract. It states when each observation,
  own-category, prediction and update becomes available; predictions are cached before their
  targets; feature width is matched across arms. Before (b) runs, G1 builds and pre-registers a
  pool-selection benchmark on prospective live-percept prediction, with matched information, tuning
  budgets and resource bounds; the chosen pool demonstrates the determinism contract and its
  constructed red.

  Arms:
  - (a) the incumbent;
  - (b) ONE recurrent pool promoted from the four research-tier reservoirs under P2, carrying state.
    If N2 selects this pool for its hybrid, T109 precedes T097 (N2);
  - (c) the same pool reset each percept;
  - (d) readout self-feedback (version 2) as a detached-input path, and (d0) its disconnected twin;
  - (e1) sensory history, and (e2) category history;
  - (f) the persistence oracle: the positive control, with its category advantage disclosed.

  The PRIMARY endpoint is (b) vs (c); it licenses only "carried state helps". The utility
  contrasts are secondary. Adopting either version is a later confirmatory family, with its
  corrected bar stated first. On a null the pool is not adopted, and G4's downstream pool experiment
  waits for an accepted substrate (G4's data fitting does not). *DATED 2026-09-25: SUPERSEDED (the engine). On a
  null, "carried state helps" is refused on this stream and the pool is not adopted ON THAT GROUND; the engine's
  reservoir is claimed only by G-R9, where the reservoir-removed engine is the control, and a null there falls under
  POLICIES P4d's null rule (the owner decides). G4 no longer depends on a pool (G4 below).*

  Pre-register:
  - the effect threshold, and whether the estimate or its confidence bound must clear it;
  - S = 8 per Part F, unless the pre-registered power analysis requires more. A larger S states its
    one-sided critical t (Part F's 2026-09-23 amendment: α = 0.05 at S − 1 d.f.) in the
    pre-registration, before any run;
  - chronological, prospective scoring;
  - repeated-pack and unseen-order results reported separately (the packs are 256-periodic);
  - the incremental benefit under a within-block time shuffle;
  - accuracy reported beside prediction entropy.

  G-R1.
  *DATED 2026-09-25: part (a) closed locally: the causal contract, the recorded-stream harness and the no-pool arms,
  with every check PASS on the pilot (`evidence/g1a-causal-contract.md`; battery owed with the stack). Part (b)'s
  design (`evidence/g1b-pool-selection.md`) proved a history positive control on its generator before the freeze.
  In that protocol the incumbent grower did not extract history that a fixed ridge decoder extracted on every seed.
  So G1(b) and G1(c) read their contrasts through that decoder, with the grower reported beside it, and the reset twin
  is "Settled": reset, then settled on the current percept. G-R1 is amended to match.*
  *DATED 2026-09-25 (the engine): G1(b)'s frozen selection stands unchanged as the benchmark for the reservoir's
  dynamics, with one owner decision landed before the campaign's first step: "Spiking only can win"
  (`evidence/g1b-pool-selection.md` section 2.1, `instruments/pool_selection.py::SELECTABLE`, `4b237c6`). Only g1 (LSM) and g2 (ESN-LSM) could be selected; g3 (SORN) and g4 (RBN) were reference points (after the selection record the losing ports were deleted at `440a6a5`, and `SELECTABLE` is now `("lsm",)`). That resolves the audit's question
  whether the engine's Liquid Reservoir may be a non-spiking reservoir. G1(c)'s pre-registration adds, before any
  G1(c) data exists:*
  - *(1) a transport family: the selected pool driven through declared brain weights copied at the
    adaptation-window boundary, and separately by the brain's own per-percept output, each compared against G1(b)'s
    random-encoder form and read Carried vs Settled through the same fixed decoder. It is secondary, with its bar
    frozen first. The grower held only 2-4 units at the end of every pilot replay (G1B section 1 item 9), so the
    source and its width are declared and any padding from the random draw is disclosed;*
  - *(2) a DECLARED channel for each transport arm, G1A staying frozen: `w@b`, the brain weights at boundary b,
    learned only from pairs delivered before b and copied once at b; the pool's view may read `w@b` and x and nothing
    else, and a transport that reads any pair at or after b must raise (built like R-a2b's forbidden map). The
    activity-drive arm declares its channel as the brain's per-percept output, computed before c_t is delivered (G1A
    section 2.1's prediction-then-update order);*
  - *(3) a separation reading: the selected pool's decoder accuracy on G2(ii)'s inseparable set as constructed in
    the G2 row, G-R2's construction check run first on the generator, against its separable twin, reported for G9;*
  - *(4) the scoped null above;*
  - *(5) no reorganization inside G1(c)'s campaign; G8 lands first, and G1B section 2.9's migration gate for the
    LIF winner runs at the reorganized head.*

  *Fed-neuron input belongs to G3 and G9.*
  *DATED 2026-09-25 (G1(b)'s result, `evidence/g1b-pool-selection.md` section 3.4): selection record 0bd1de7:
  winner g1 LSM {k 8, w 0.25, lambda 0.9, g 4, T_in 1}; live D near -0.006 for every candidate, inside band_D;
  the losing ports g2-g4 deleted at `440a6a5` (section 3.5); the G1(b) panel's fold (section 3.6) records the tuning's timing-dependent tie-break and a learner-side term inside D; G1(c) next (S 31), with G8 landing before it (the order below).*
  *DATED 2026-10-03, revised after the seam arc's push (`e1b3ae3c`), the G1(b) record (sections 3.4 and 3.6, `0bd1de7`), the
  carried openings of 2026-09-25 and the research note of 2026-10-02 (eight sources, cited in `evidence/g1c-carried-state.md`
  section 2.16):* G1(c)'s pre-registration (`evidence/g1c-carried-state.md`) adds, each a strengthening of G1B section 2.6 and
  none a change of its rule:
  - *(6) a stream-history reading, (e1) - (e1-0) through the same decoder on the same 31 seeds and bar; it only words a
    primary null ("pool-null" if met, "stream-null" if not);*
  - *(7) the within-block time shuffle defined: a block is 256 consecutive events of one segment, the percept's fields move
    together and the time axis stays; "survives" means the shuffled Carried-minus-Settled contrast is met at the bar; its
    positive control is R-b6's family on seed 6000, and a survival reads "not within-block order", never "not history";*
  - *(8) a Settled-from-the-first-percept form (window 0) reported beside D, with Carried asserted byte-identical across the
    two windows;*
  - *(9) the critical value t(0.95, 30) = 1.6972609 used as 1.6973 (rounded up), and the exact sign-flip false-positive rate
    at S = 31 computed by meet-in-the-middle inside `instruments/paired_contrast.permutation_fpr`, equal to brute force on at
    least 160 samples;*
  - *(10) a skew disclosure: the skewness and sign count of the 31 differences; a met contrast below skewness -1.0 reads
    "met, skew-flagged";*
  - *(11) reserve live seeds 331-361 for a repair after inspection (G1B section 2.8's rule; a second repair halts G1(c));*
  - *(12) item (1)'s source declared: the incumbent grower's input weights at the window boundary, norm-matched and padded by
    the random draw (padding disclosed), with a swap control; the activity form reads the grower's rates for the current
    percept before its category is delivered;*
  - *(13) item (3)'s separable twin defined (the same four texts labelled by whether "cat" precedes "dog") and G-R2's
    clauses 1-2 run as its construction check, the presized nonlinear and delayed-cue controls staying G2's;*
  - *(14) item (5)'s gate built before the campaign and run inside it at the campaign head, with a D_task conjunct on
    5005-5008 added to its D tolerance (G1(b)'s candidate comparison did not show live D sensitive to a carrying defect);
    a gate never built is not "failed";*
  - *(15) the inherited checks run at the campaign head on the surviving host: R-b1 on seed 203 and R-b8 on seed 100, which
    halts on a changed stream; a decision needs a non-degenerate sample with t above the bar; after the first recording, a
    change to code the campaign executed restarts the campaign on the reserve seeds when it moves the pre-registered golden
    check;*
  - *(16) the arc split: P0 these notes and the pre-registration; P1 instruments; P2 the G2(ii) generator and construction
    check; P3 the pool-side arms; P4 the hosted form; P5 the campaign driver; then the campaign, the results record, the
    closing review and one battery. Nothing is committed between the first recording and the results record.*
- **G2 / T110 — problems the current weights provably cannot solve.** Delivered as TAUGHT
  exchanges through G0's repaired channel.
  - (i) A delayed-cue 2x2 (needs state × needs capacity). Its explicit-history control is proven
    on the generator before the freeze.
  - (ii) An inseparable mapping IN THE LEARNER'S REAL CODE: "cat dog sun sky"/A, "cat dog sky
    sun"/B, "dog cat sun sky"/B, "dog cat sky sun"/A. The four WORDS hash to distinct buckets (cat
    28, dog 41, sun 31, sky 51 of 52), so the texts differ only in word order. They satisfy
    phi00 + phi11 = phi01 + phi10 to 1.1e-16 in the learner's PSP-of-rank code, so no linear
    readout classifies all four (reproduced 2026-09-23). Its controls are a separable twin and a
    PRESIZED nonlinear hidden layer.
  - *(Added 2026-09-25, the engine.)* Each problem pre-registers its SOLVED predicate and its growth budget before
    any run. For (ii): all four mappings answered correctly on every held-out presentation of its validation
    episodes. G3, G6 and G9 read the predicate.
  - *DATED 2026-12-22 (reviewers A and B jointly; the text above is not edited):* **G2(ii): OPEN. The A_ii stack repair is
    PARKED, not shown (0 of 8 for four candidates, 2026-12-22; bare learner 8 of 8). (ii) is now to be shown on the posed
    path with the order-code reader (event.v2/ticks4), by its own counted read. G3 C11 and G9 no longer wait on
    the stack repair. They wait on that read's ii.twin result: ii.twin is the first task for G3 C11 on S0C1 and, in the
    draft order, G9's second. C11 also needs both tasks on one shared learner, which this read does not have. The read
    uses no growth step, so it can close (ii) but does not show that growth is needed. The growth problems stay S0C1 for
    G3 C11 on S0C1 and c1d for G9. Each must first be shown to still need growth with the reader adopted for that row.
    Known limit: the live chat learner, which carries the stack, has not learned word order (A_ii, 0 of 8 seeds).**
    *What this replaces:* the owner's own answer of 2026-10-13 to Q-AII, "Fix the stack first" (board #2134/#2135;
    `evidence/g2-taught-problems.md`, dated note of that day), which kept (ii) waiting for the stack repair. *On whose
    authority:* A's and B's joint recommendation, under Luan's standing rule of 2026-12-11 ("I approve of any decision as
    recommended"). It is not a new answer by Luan, and it is reported to Luan before it lands. *Evidence:* PR 125, in
    `evidence/aii-stack-repair-prereg-DRAFT.md` (stage A result) and `evidence/aii-screen/aii-dev-screen.md` (the
    screen: exposed seeds 8000-8007, no claim). Seeds 8100-8129 stay unread.
  - *DATED 2026-12-23 (reviewers A and B; the text above is not edited):* **G2(ii): CLOSED on the posed path.** The order-code
    reader (event.v2/ticks4) solved ii.twin and ii.xor on 10 of 10 fresh seeds (261108-261117) by G2's own rule, with no
    growth step. **G3 C11 and G9 no longer wait on this read. Each must still show that it needs growth with its adopted
    reader**, and C11 also needs both tasks on one shared learner, which this read did not show. The live chat learner has
    still not learned word order (A_ii parked). *Evidence:* PR 161,
    `docs/handoff/readout-encoding/G2II-ORDER-CODE-RESULT-1223.md`.
  - *DATED 2026-12-29 (reviewers A and B; the text above is not edited):* G2(ii) repeated with `event.v3/vrls160` on fresh seeds
    261441-261450: both problems solved on 10 of 10, the first kept on 10 of 10 (kept by separation). ticks4 is no longer kept by
    this row; G5's D2 still keeps it. Four fixed texts; turns nothing on. *Evidence:* PR 274,
    `docs/handoff/readout-encoding/G2II-VRLS160-RESULT-1229.md`.

  G-R2.
- **G3 / T111 — growth where G2's capacity cell licenses it (the owner's #1).**
  - **Encoding contract first.** The original encoder and spike times are frozen, and added
    features get a separate latency mapping: widening `n_in` rehashes words and re-ranks the code.
  - **Trigger.** A MULTICLASS inseparability certificate matched to the learner's argmax: k = 0 on
    clean data, with an independently checked witness. Contradictory labels are a data diagnosis,
    not growth.
  - **ONE grower.** `NeurogenesisSelfImprove`'s candidate lifecycle serves the chat learner as a
    second consumer only after G3/T111 itself demonstrates the shared lifecycle's equivalence for
    the percept consumer (no competing engine). Replacing the chat learner with an NG-SNN stays a
    benchmark.
  - **Candidates follow the diagnosis.** A state deficit gets memory kinds from
    `growth/neuron_zoo.py`. A capacity deficit gets rows trained on the multiclass residual with
    eligibility traces and no weight transport *(DATED 2026-09-25: no BACKPROP weight transport, the e-prop sense,
    `gates/eprop_transport_gate.py`; brain-to-reservoir transport is a different operation and is permitted)*:
    train, select on validation, judge on future data.
  - **Curriculum.** A sequential A-then-B curriculum with matched replay, sleep, modulation and
    exposure, and learning OFF during evaluation.
  - **Arms.** The incumbent; presized frozen features; presized features SELECTED at the same
    search budget; targeted growth; random growth; a sham expansion (identical bookkeeping, zero
    contribution).
  - **G3 does NOT discharge L2's re-proposal debt** (its §6.5). G2 shows growth is NECESSARY where
    the code cannot represent a mapping. L2 asked for something different: a stream where growth
    SUBSTITUTES for learning that would have sufficed, and a trigger that prevents it. L2's null
    stands, as R3/T104 keeps it.
  - **The loop (owner 2026-09-25).** Grow a batch, freeze growth, attempt with learning ON, then test the solved
    predicate on validation; if unsolved, grow again. **Pause at a budget (owner decision):** each problem's growth
    spends a pre-registered budget relative to a persisted running baseline (P1) *(session calls under the
    2026-09-05 authorization, dated 2026-09-25 in the docs panel's fold: the baseline is taken over SOLVED problems'
    growth spend only, since a paused problem spends exactly its budget and would feed the baseline on itself; the
    first problem's budget, before any solve exists, is pre-registered with its P1 case shown; and whether a retry
    after sleep draws a fresh budget is pre-registered, no retry schedule growing a problem without bound)*; at the
    limit the brain reports UNSOLVED, stops growing, and keeps the problem OPEN to retry after sleep or new
    teaching -- never reported solved, never grown without bound. Arms: the literal loop (grow after every unsolved attempt, the owner's rule) and a
    certificate-gated loop (grow only while the certificate still fires on the augmented code, otherwise attempt
    again), each against the presized and random arms at matched final size. L2's grow-on-plateau null is disclosed:
    a literal-loop gain that the presized twin matches is L2's null again, not a growth gain.
  - **The growth unit (G7's T1).** Growth adds column-sized batches placed on the anatomical map where error builds
    up; every neuron carries its position, layer, Dale sign, region label and the problem that grew it, and G7's
    label gate refuses an unlabeled one. T1's arms run here: a column-sized batch vs single neurons grown next to the
    worst readouts vs a presized network of the final size vs random attachment, at the same neuron budget; the batch
    size is an arm.
  - **Reusable column contract (Astra, owner-saved 2026-09-27).** The owner-evidence batch of roughly 8-10
    excitatory neurons with shared inhibition is a tested starting arm, not a literal biological column or a
    one-task module. Its problem ID records why it was grown; later tasks may reuse it. Patterned input preserves
    source IDs, spike times, units, encoder version and episode boundaries; a separate causal context/feedback
    port cannot leak a target or future observation. A declared teaching/modulatory signal and eligibility traces
    train candidate synapses; inference must still work with learning OFF. Output spikes use the named feed port,
    and accepted weights, topology, adaptation, traces, delays, RNG and lineage receive durable or reconstructible
    lake dispositions. LIF versus ALIF, adaptive versus fixed inhibition, and a separately driven dendritic apical
    port versus disconnected context are matched challenger arms, not required decoration. On A-then-B followed by
    an A+B composition task, shared collaborating batches must beat task-exclusive batches in held-out transfer
    without crossing the old-task retention bound; neuter cross-batch projections as the causal control. Compare
    every added mechanism with its simpler equal-capacity and equal-compute arm before crediting it.
    *DATED 2026-12-10, two reuse controls (Owner, 2026-12-10, verbatim, approving the engine design review's proposed plan changes (`evidence/engine-design-review-1210/engine-design-review-2026-12-10.md`, section 9): "Add the two reuse controls
    to row G3's reuse contract. That contract was saved by Luan on 2026-09-27, so this is Luan's to approve."):*
    a reuse claim on the A+B task also reads (i) a shuffled-label twin: a brain given the same number of batches per
    task, grown by the same procedure from the same inputs with the task labels shuffled, so that unit count and
    threshold calibration alone cannot pass; and (ii) SC-012b's equal-count silencing on the A+B solve: silencing the
    batches the solve reuses must cost its held-out score more than silencing an equal number it does not reuse.
    Red: the shared arm does not beat the twin, or the two silencings cost the same. G3's pre-registration
    (`evidence/g3-growth-loop.md`) is frozen and this note does not edit it: the two controls enter it by its own
    dated amendment, with their wording for G-R3, before any seed of the reuse cell.
    *Folded 2026-12-11 (reviewers A and B, their merged answer as the coordinator relayed it; note N29 in
    `evidence/engine-design-review-1210/pack/RELAYS-coordinator-1211.md`):* (i) the shuffled-label twin's batch
    count per task is yoked to the shared arm's actual count, and it gets the same growth budget and draw caps.
    (ii) The reused set is read from the shared arm's own routing record before any score is read; the non-reused
    set is an equal-count seeded random draw, repeated over several pre-registered draws; the comparison rule is
    fixed in G3's own amendment, not here. If every batch is reused, so that no equal-count unreused set exists,
    the read is NOT MEASURABLE, never a pass. Status: read by reviewers A and B on 2026-12-11; enters G3's
    pre-registration only by its own dated amendment.
  - **Feed (connection 2).** Every admitted new neuron keeps its identity and its lineage to its problem, and projects
    into the G1 reservoir through declared input synapses, so its spikes drive the reservoir. Arms: fed; the same
    neurons read directly by the readout (no reservoir); a feed from norm-matched random units. A separate arm lets a
    fed neuron also become a reservoir unit, so the reservoir grows past G1's N = 256; that arm re-runs the pool's
    determinism red at the new N and waits for the owner to ratify a growth target inside the reservoir (POLICIES
    P4d; the enforcement table's growth-coverage row).
    [ANSWERED, dated 2026-12-11: the owner target is given by evidence/g3-growth-loop.md's DATED ADDENDUM
    2026-10-29 (owner: "Grow steadily to build new neurons to eventually gain cognition and consciousness";
    reading: reservoir growth is not capped at any N) and again by Luan 2026-12-10 21:03Z: "The reservoir may
    grow past its current 256 units when new neurons join it". The determinism red applies at EVERY tested N (C15).]
    Still owed: the fed-unit-joins-the-reservoir build; the second hard N = 256 in reservoir/recurrent_pool.py
    _encoder_shaped (addendum's last line), if not yet removed; and the determinism red at each measured N (257, 512).

  G-R3.
- **G4 / T112 — the anatomical wiring prior for grown neurons' attachment (G7's T2, T3 and the wiring half of T4;
  titled "the wiring prior (the owner's Gaussian)" until 2026-09-25).**
  - Observed connection probability is fitted from H01 by ELIGIBLE pair counts over distance. A
    global width (the baseline) is compared with partially pooled pathway widths and a
    distance-free model, holding out neurons or regions.
  - The `CONN_PROB` layer × sign prior is read through placement, as its first reader. The L2/3
    aggregation and L1's inhibitory-only disposition are made explicit.
  - Downstream, it is tested against degree- and pathway-preserving distance shuffles, measuring
    silence, saturation, temporal discrimination and cost. The layer × sign prior is tested against
    a degree-, distance- and source-sign-matched twin with the layer and target-sign preferences
    removed. The downstream pool experiment needs an accepted G1 pool; the data fitting does not.
    *DATED 2026-09-25: SUPERSEDED (G7, owner decision C). Downstream, the fitted prior wires the attachment of G3's
    grown neurons on the anatomical map; that arm needs G3's grown populations, and the data fitting needs nothing.*
  - `beta` stays a decoder, never a Dale efferent.
  - **G7's deciding tests (owner decision C, 2026-09-25; `evidence/g7-organizing-unit.md` section 6).** T3 first,
    on data only: connection probability against distance on H01 (Gaussian, exponential, both, or flat) scored on
    held-out neurons, after a planted Gaussian (sigma = 100 µm) is recovered within 10%, else REFUSED as a blind
    fit; red: the Gaussian loses to the exponential or the flat model. T2: growth with the H01 prior (position, layer,
    sign, distance rule) vs the same prior with positions shuffled vs a generic template; red: H01 does not beat
    shuffled H01; the H01 prior is then reverted and the map part of C is deleted, the owner told (the decision brief's rule, accepted with C; POLICIES P4d). T4's wiring half: rule-grown wiring (distance
    x shared partners, with a wiring cost) vs imposed columns vs random attachment, scored on modularity; red:
    modularity no higher than random attachment (its task-score half runs in G9). Disclosed prior negative: T063
    recorded H01's "beatable prior" NOT MET beyond its marginals on its own task (Part F H-R1), under a null that
    kept degrees, signs and magnitudes and so never tested position; T2 cites it and does not reuse its pin. Whether
    a width fitted once from H01 may then stay fixed is the owner's P1 call; until it is made, the width stays
    running-baseline-relative (refitting per campaign on the pinned H01 data would return the fitted-once value).

  G-R4.
- **G5 / T113 — readout variants (the owner's #3).**
  - The next-category alignment is kept.
  - A trace-delta challenger runs against `readout/online_readout.py::OnlineReadout`.
  - "Relational" becomes two separately ablated readings: anatomical (read grown units placed in
    Layer 5 or Layer 6 with sign +1) and categorical (lateral coupling learned from the confusion
    matrix).
  - Unsupervised STDP is allowed only with L1b's co-adaptation controls: its
    re-solve-beta-on-every-refit control runs, and its μ-derivation debt (P1) stays open until paid.
  - **Readout neurons (connections 4-5; added 2026-09-25).** Spiking readout neurons read the G1 reservoir and answer
    the posed problem. Each tuning rule's teaching or modulatory signal is a declared brain output (a TypedPort), and
    a neuter-A/B on that port shows the brain's tuning charges the readout (P3). Each rule is an arm against
    `OnlineReadout` (delta): STDP, with L1b's co-adaptation controls, as above; predictive coding, by ADOPTING
    `readout/predictive_coding.py` (P2), citing its 2026-08-14 adjudication and its open exact-symmetry scope, with
    `eprop_transport_gate` green and the new site judged at its own readout by the distinguishing test (POLICIES'
    e-prop register: the 2026-08-14 verdict covers only that module's inference/Hebbian split); topographical
    clustering (next bullet).
  - **Topographical clustering (the owner's Gaussian; added 2026-09-25).** A topographic map over the readout neurons
    with a Gaussian neighbourhood, organized by the brain's activity. Before building anything, adopt or merge the
    incumbent `reasoning/spiking_som.py` (its docstring: "G x G competitive map; BMU (WTA winner) + decaying
    Gaussian-neighbourhood update"), promoting it out of `reasoning/` (P2, P4c). Control: the same rule with the
    neighbourhood width at zero.
  - **The return path (connection 6; added 2026-09-25).** Readout neurons project into the brain partition that posed
    the problem -- by G7's label, the labeled grown-neuron population -- through a declared port (FR-012) with
    plastic synapses, never into the action gate (the defect P6 names). Charge it with P6's test: neuter the return
    path, and the brain's own next answer and next attempt must change, measured against a time-shuffled return. The
    anatomical and categorical relational readings become properties OF this projection (which labels and layers it
    reaches; which readouts couple), each ablated separately.

  G-R5.

  *DATED 2026-12-14, a readout that forgets (Owner, 2026-12-11 02:15 CST, in the project chat, verbatim: "Readout
  that forgets by design is not acceptable"; recorded in the engine design d2.7/d2.8 and listed as owed here by
  `evidence/engine-design-review-1210/landing-list-2026-12-11.md`, group 3 (b)):* no readout variant, tuning rule or
  correction path in this row may be adopted if it loses taught items by design (for example a decaying or
  capacity-evicting readout). A variant that loses items is a red under P4b, not a trade-off to weigh against its
  gain. Measured, unintended losses are read under the per-seed bars of the reader row (T131) and the saved-answer
  rule below; this line adds no new read.

  *DATED 2026-12-11, the correction rule (Owner, 2026-12-10, verbatim: "Add a correction rule to row G5 once
  decision 6 is answered". Owner, 2026-12-11 03:31 CST, in the project chat, verbatim: "I approve of any decision as
  recommended, save that as a rule too."):* decision 6 of the engine design review asked whether a teacher's
  correction changes one item or the rule. Reviewers C and D's joint options recommend option C, the item now and
  the rule by evidence (`evidence/engine-design-review-1210/decision-6-options-relayed-1211.md`, their text as
  relayed; the coordinator relays that D signed it at 6a5a88952 and C at 2664b18e, note N33). Under the owner's
  rule above, as the coordinator applied it (note N32 in
  `evidence/engine-design-review-1210/pack/RELAYS-coordinator-1211.md`), option C is the answer:
  - **Item step.** A re-teach writes a supersede row (item, old label, new label, teacher, time) in both the replay
    store and the adopted records, and readers take the newest row. Nothing is deleted (P4b). Its red is a measured
    read on the reader as built: every saved answer is counted before and after the re-teach, and any loss outside
    the corrected item is named. If that read cannot pass on the reader as built, the item step is not buildable
    now, and this row says so.
  - **Rule step.** A rule change is proposed only when at least k = 3 corrections on distinct items move the same
    old label to the same new label, with k fixed before data. It is tried at sleep on a copy and adopted only if
    it fixes the corrected items, fixes held-out probes drawn from items never taught or corrected, and loses no
    saved answer outside a scope defined in the same pre-data line. Otherwise it is held and journaled.
  - **Under decision 2** (answered 2026-12-11; the dated rule before the paragraph on order and limits, below).
    The reviewers' line, as relayed (N33): "Under decision 2, a rule change may not change a saved answer that was
    not itself corrected; such a change is a loss, and the trial refuses it. The item step's re-teach also passes
    the per-change check: a re-teach that loses another saved answer on the copy is held and named, not applied."
  - **Owed before any build.** The supersede rows with the measured item read, including the case where it fails,
    and the pre-data line fixing k, the held-out probe key and the scope definition. A rule that depends on item
    features and not on labels needs its own pre-data amendment.

  Not pre-registered. Nothing here is built or run. Reviewers C and D read this note on 2026-12-11 and set two
  changes, which are folded above (as relayed, note N33). The G5 thread has not read it.
- **G6 / T114 — sleep and durable memory (the owner's #4), after R2/R3.**
  - (a) Measure the incumbent sleep pruners first. Each owes a pre-registered neuter-A/B bar; a
    miss retires it or requires a justified P3 exemption.
    *DATED 2026-10-28 (owner #1039):* the three capabilities retired on 2026-10-13 (automatic replay/deposit,
    Benna-Fusi rest/rebind, automatic `attractor.sleep` learning) are not incumbents to measure here;
    `AttractorNet.downscale_prune` and the structural rewire remain (`evidence/g6-sleep-durable-memory.md` A3 and
    2.3).
  - (b) Neuron-mask annealing by JOINT-MASK VALIDATION:
    - fit and replay on training episodes;
    - score masks with the readout refit on training data only;
    - select on validation constraints;
    - judge the frozen winner once, on untouched future and rare-task tests;
    - charge search and restart costs.

    It runs against no-prune, the incumbent, greedy and equal-budget random search. A1-A3 cover lake
    access only and are not this row.
    *(Added 2026-09-25, the engine.)* The mask ranges over the solved problem's new neurons and their feed, readout
    and return synapses. The solved predicate on untouched validation is a HARD constraint: a mask that unsolves the
    problem is infeasible, not merely penalized.
    *(Astra, owner-saved 2026-09-27.)* Keep that solved-problem mask as one arm; a separate eligible-brain arm may
    also refine older learned circuits, inter-batch links, readouts and inter-network projections under the same
    anatomical, safety, validation and retention limits. Record which populations and synapses participated.
    Eligibility across the learned brain does not require every synapse to change.
  - (c) Learning-load sleep PRESSURE beside the circadian clock, tested by budget-matched
    rescheduling with a shuffled-pressure arm and a width- and rate-normalized load. The pressure
    trigger is relative to a persisted running baseline, or a P1 exception is shown.
    *(Added 2026-09-25.)* A trigger arm: sleep on "solved" (the owner's rule) against clock-only and learning-load
    pressure, budget-matched. The solve REQUESTS sleep from the daemon's one scheduler (POLICIES P4d: one scheduler,
    two inputs), never a second scheduler beside the circadian clock.
  - (d) **Save** *(added 2026-09-25, the owner's callout)*. After a solve, the sleep cycle writes to the one lake,
    under a declared problem tag and retention label (FR-003: reconstructible deltas): the surviving new neurons (unit
    rows with their G7 labels, feed synapses, readout and return weights, lineage to the problem id and to the
    sleep that kept or pruned each unit) and the
    problem's data (its typed teaching episodes in `_T_EPISODE`, its solved predicate, its validation record). A prune
    removes a unit from the active network, never its lake record (the retention rule). A problem paused UNSOLVED at
    its budget is saved too, marked OPEN with its budget ledger (G3). Red: a fresh process cannot re-solve a saved
    problem without regrowth or new teaching.
  - (e) **Extended sleep capability (Astra, owner-saved 2026-09-27).** Repeat NREM-inspired replay/consolidation
    and REM-inspired integration/refinement stages through the daemon's one scheduler. These names label testable
    engineering arms, not biological equivalence. Replay only prior eligible lake experience; internally generated
    variations are marked synthetic and cannot become observations, labels or rewards. No sleep operation issues a
    motor command or advances wake chronology. Compare short, medium and extended work budgets rather than using a
    literal human-hour timer; measure wall time, compute, episodes, weight updates, structural edits and coverage.
    Pause on registered budget, sustained validation plateau, interference limit or wake request, and persist the
    stage, cursor, RNG, traces and pending candidates for an equivalent fresh-process continuation. From the same
    pre-sleep state compare no replay, uniform and staged replay at equal compute; weight plasticity ON/OFF with
    topology fixed; then structural plasticity ON/OFF with replay and compute matched, beside the live incumbent
    `sleep/structural_rewiring.py` (refused 2026-08-26 and at T054-ii, wired at T058, default-on; its OFF arm
    switches `_sleep_caps["structural"]` off), and no structural verdict unless measured turnover exceeds zero;
    shuffle stage order if its
    order is credited. Development validation selects candidates, while a separate untouched final test with
    learning OFF judges new-task generalization, old/rare-task retention, stability and cost after restore.
    A longer bout earns its place only by prospective capability improvement that survives these controls.

  G-R6.
- **G7 / T115 — the organizing unit (owner decision 2026-09-25: C).** *(Added 2026-09-25. The audit drafted this as a
  research row; the owner decided after the research brief, so it is the decision record, not research.)*
  Deliverable `evidence/g7-organizing-unit.md`, written 2026-09-25: the decision as recorded ("grown columns on an
  anatomical map"), the three options and their evidence in brief, the attachment rule (layer target x distance
  kernel x shared-partner bonus), what C means for the reservoir feed and the return path, the incumbents it adopts
  (`growth/placement.py`'s persisted label EXTENDED with position, region label and problem id -- no second label
  store; `growth/arealization.py::emit_regions`; `cortical_microcircuit.CONN_PROB`; the H01 statistics; the one
  grower), and the four deciding tests mapped to the rows that run them: T1 -> G3's growth-unit arms and G9; T2 and
  T3 -> G4; T4 -> G4 (wiring) and G9 (task score). The label vocabulary is FR-021's dated note: all sixteen
  `REGION_COORDS` names, read from position, only the ten pinned growable names admitted (a session call under the
  2026-09-05 authorization, open for the owner with the 2026-08-19 pin). Still owed: the label gate (an unlabeled grown neuron is refused,
  with its constructed red), landing with the first code that admits labeled grown neurons, G3's attachment arms at
  the latest; T115 closes then.

  G-R7.
- **G8 / T116 — reorganize the repository to the engine (owner 2026-09-25: "the repo should be reorganized to fit
  the new structure as well").** *(Added 2026-09-25.)* Packages follow the engine's components (the brain and its
  grower, reservoir, readout, sleep, lake, infrastructure), never brain anatomy; the brain's regions or columns live
  on grown neurons (G7).
  - Slot (the session's call under the 2026-09-05 authorization): right after G1(b)'s selection record, never
    inside a single-head campaign (G1(b)'s or G1(c)'s). G1B section 2.9 deletes the losing ports first, and G1(c)
    then records at the new head; a move inside a campaign forces a re-record, because G1(a)'s revision binding
    refuses a replay at a different head.
  - Each move carries its registrations in the same commit: `REGIONS`, `run_selfchecks.py`, the dormancy and method
    EXEMPT rows, the wiring manifest, the back-compat alias layer, the p4c ratchet zones and every path-keyed POLICIES
    entry (POLICIES P4d: each move re-points every path-keyed rule in the same commit; this plan adds that a
    baseline is re-recorded only by that re-point, never to absorb a rise). Moving a hazard-holding `reasoning/` or `training/`
    module into the governed tree is a PROMOTION under the e-prop block.
  - Class names stored in the live lake come first: the G0(c) learner checkpoint stores each object's module path
    and refuses a changed one on restore ("checkpoint class mismatch"), so moving `interaction_learning`, `r_stdp`,
    the plasticity stack or `rule_composer` needs a checkpoint converter before the move.
  - The five `brainstem/` envelope files and `tools/envelope_hashes.json` are not moved without the owner's explicit
    approval. Frozen evidence keeps its historical paths; A.5 gains an old-to-new path map.
  - *DATED 2026-09-25, the owner's decisions (after the G8 design draft; each the recommended option):* (1) the
    proposed package names are kept: engine, growth, reservoir, readout, plasticity (kept), sleep, substrate (kept,
    the lake), sensorimotor, infra, gates, instruments, faculties; (2) the hand-coded region faculties move to ONE
    flat `faculties/`, none retired, each later getting its own P2 row, their old region kept as data in
    `LEGACY_REGIONS`; (3) `brainstem/` is UNTOUCHED: the five envelope files and the SO-101 assets stay
    byte-identical, and `substrate/home.py` and `substrate/arm_view.py` stay where they are because the E-STOP latch
    imports them; (4) region-keyed gates read a FROZEN pre-G8 label table (`LEGACY_*`), and re-targeting them to
    grown-neuron labels is later G7/G4 work. These settle what this row had left to the owner: the package layout,
    each path-keyed gate's disposition (FR-012, FR-015 and FR-032's dated notes) and any envelope-file move.
  - *DATED 2026-09-25, the design read's F10 (session call under the 2026-09-05 authorization):* a runnable
    command inside a frozen document (the specs/005 quickstart's `git diff --quiet` paths, `POLICIES_EVIDENCE.md`'s
    two `python -m` commands) is rewritten at its stage, the historical path kept in a dated note beside it,
    because a stale path makes `git diff --quiet` pass vacuously and `doc_command_guard` resolves `-m` by file; all
    other frozen text keeps its historical paths.
  - *DATED 2026-10-02, owner chose 'Go, as designed' from the session's options:* G8-3 = M11a-M11e and D1 (the A.5
    old-to-new map, the index documents, POLICIES' REGIONS wording), per the evidence file's re-cut (2.9), its own
    pushed arc. "brainstem untouched" means the five envelope files, `tools/envelope_hashes.json` and
    `brainstem/so101/` stay byte-identical, with `envelope_hash_gate` run after each M11 stage; `cpg_oscillator` (not
    an envelope file) moves at M11b as designed; `so101_arm.py`'s dangling comment citations (F11) are reported to the
    owner, never edited.
  - *DATED 2026-10-02, G8 complete:* G8-3 pushed `ff8db8aa..d065a80a` (battery GREEN on `01b5489c`): 253 modules
    moved in all, the 15 anatomy packages deleted, A.5a maps every old path; the panel's folds and the closing
    report's record are in the evidence file (3.36-3.38; M11c's per-stage compliance is not claimed). T116 closes.

  G-R8.
- **G9 / T117 — the engine, end to end (the owner's condition, "as long as the engine can work").** *(Added
  2026-09-25.)* Run in scratch brains (throwaway homes, never the live lake) on G2's problems, taught through G0's
  channel. The brain attempts with its weights. On failure, G3's loop grows column-sized batches on the map and feeds
  them into the reservoir, and the brain transports weights (both forms as arms). G5's readout neurons answer and feed
  back. The loop repeats until the solved predicate holds or the problem pauses at its budget (UNSOLVED, kept open).
  Sleep prunes and saves (G6). A FRESH PROCESS then rebuilds the reservoir from lake records, recalls the problem and
  answers it with no regrowth and no new teaching. Arms:
  - the engine;
  - the reservoir removed (new neurons read directly);
  - the feed neutered (the reservoir kept, driven instead by norm-matched random units, G3's feed control), so the
    reservoir-removed arm is not the only cut of connection 2 *(added 2026-09-25, the panel fold)*;
  - the transport neutered (a norm-matched random matrix for the copy form; the brain's drive time-shuffled for the
    activity form);
  - the return path neutered;
  - growth OFF at the engine's final size (presized, with SC-012b's equal-count silencing control);
  - random growth;
  - G7's T1 at engine level (column batches vs single neurons) and T4's task-score half (rule-grown wiring vs
    imposed columns vs random attachment).

  S = 8 under Part F's rule. P2 keeps one transport form. A connection whose ablation costs nothing is not claimed.
  A measured null never deletes an owner-drawn part (the two networks, the reservoir, the return path): its implementation is reverted, it is not claimed, and the owner decides on the evidence; a part of decision C whose deciding test reds (plan G7: T1-T4) is deleted and the owner told, as the brief the owner chose C from states; transport, permitted "as long as the engine can work", lapses only on its own measured failure, the whole
  engine failing G-R9 (i) or G-R9 (ii)'s transport neuter changing nothing. G9 runs last, after G1(c), G3, G5 and G6.

  G-R9.

  *DATED 2026-12-10, the retention read (Owner, 2026-12-10, verbatim, approving the engine design review's proposed plan changes (`evidence/engine-design-review-1210/engine-design-review-2026-12-10.md`, section 9): "Add a retention endpoint to row G9 (decision 3)."):*
  the red already exists. G-R9 (v) fails the engine when an earlier solved problem regresses past its bound, and the
  campaign draft counts it as a constructed red (`evidence/g9-campaign-prereg-DRAFT.md`, section 3.1, on branch
  `claude/g9-recut-1205`, not on `main`). The deciding path also measures forgetting on the brain as built before G9
  runs (README steps 4 to 6; CI1, T130). What this row lacked is the procedure and a reading per arm:
  - **Procedure.** The registered problems are taught to one scratch brain in a registered order, each solved or
    paused at its budget and followed by its sleep and save. After the last one a fresh process answers the FIRST
    problem again, with learning OFF, no regrowth and no new teaching.
  - **Reading.** That held-out score is reported for every arm, the presized growth-OFF arm included, beside (v)'s
    count. The engine-against-presized difference on it is a REPORTED contrast whose readings are written before data
    in the campaign pre-registration. It is not a G-R9 clause and it gates nothing: what growth has earned if a
    presized brain keeps as much is the owner's question, on that evidence.

  The bound is the one (v) names, fixed in G9's pre-registration. Cost: one more fresh-process read per arm per seed,
  at the end of the registered sequence; S is unchanged. No seed is read under this note before the campaign
  pre-registration carries it.

  *Folded 2026-12-11 (reviewers C and D, their merged answer as the coordinator relayed it; note N30 in
  `evidence/engine-design-review-1210/pack/RELAYS-coordinator-1211.md`):*
  - **Pool precondition.** The fresh process's pool must match the saved pool's size and params fingerprint, or that
    seed's read is VOID and named. A silent fresh 256-unit pool is never allowed. On `main`, restore refuses a
    resized pool and keeps a fresh one, so the grown-pool restore (PR 34/38, not on `main`) is a stated
    precondition.
  - **Every earlier problem.** The first problem is the headline, and every other problem's score is reported per
    arm.
  - **Split by item type.** Taught-item recall and held-out are reported separately, per problem and per arm, with
    held-out as the headline. A score is labelled "held-out" only where real held-out items exist (c1d, ac1d). For
    non-combo problems the split is drawn from taught items and is called "recall".
  - **Learning OFF is checked.** Red: the reader's `state_mark` weights digest is not byte-equal before and after
    the read, in any arm. The read uses a path that provably does not teach, because `Brain.respond` teaches.
  - **Untouched.** R1.21's hold is untouched. The "T117a NOT bound" line is still owed on the G9 owner's copy.

  Status: read by reviewers C and D on 2026-12-11. The row still owes its own pre-registration before any seed or
  run.

  *DATED 2026-12-23, how G-R9 (i) is read (reviewers A and B jointly; the text above is not edited, and
  G-R9's red gains only a pointer to this note; not the owner's words):*
  > G-R9 (i) is read as two contrasts. **(i-a) Need, the main contrast:** the engine solves the registered problem
  > on more seeds than each of two N0 arms does, by more than the registered margin. Both are the same loop,
  > teaching budget and seeds, with grown units unable to reach the reader; in one the reader never restarts, in the
  > other it restarts as the engine's does. The result is stated as counts: without extra units on x of n seeds (the
  > better N0 arm), with them on y of n. It may say "needed" only if the upper bound on each N0 arm's solve rate is
  > below .5. Need is credited only if silencing the grown units lowers the score. **(i-b) Timing:** the engine
  > against its presized twin A5 on the same problem and seeds. While growth restarts the reader, (i-b) is reported
  > only: the two arms end with the same units and the engine's reader has only its last attempt, so a lead would
  > not show a benefit of gradual growth. It becomes a tested leg again, last in the order, when a growth law keeps
  > the reader's learning. A5 runs on every seed. While it is reported only, neither a win nor a tie is read from
  > it. Every arm except A5 attempts once before any growth. Every arm runs the full schedule and is scored once at
  > its end, until a solved check has passed its own test; until then G9 does not claim that the engine grows only
  > on failure. That claim stays owed; it needs a solved check that has passed its own test. G9 makes no claim about
  > choosing among existing neurons; that is G10's composition rung.

  *What counts as done (Owner, 2026-12-23 15:23Z, verbatim: "The open question: no"):* the question put to Luan was "For
  the engine to count as done, must growing step by step also beat a brain that starts with the same number of
  neurons?" The coordinator read the answer as the option "No, needing growth is enough". **So beating the presized
  twin is no longer a requirement for "engine done": G-R9 (i) is met by (i-a), need, alone.** The comparison with the
  twin, (i-b), still runs on every seed and is reported. Reviewers' reading, not the owner's words: a later tested (i-b)
  can limit what may be claimed about gradual growth and starts the tie rule below, but it doesn't change whether the
  engine is done. G-R9 (ii) to (vii) and row G9's other conditions are unchanged. Luan's answer covers G-R9 (i) only;
  G-R3 is unchanged.
  *Effect on transport (reviewers A and B):* where POLICIES P4d or this plan says transport lapses if the engine fails
  G-R9 (i), that now means failing need, (i-a), in a completed run of the registered size. A tie or loss against the
  presized twin, or an INCONCLUSIVE result, lapses nothing.
  *The two cautions Luan was given with the question:* this makes "done" easier to reach, and it was proposed after two
  practice seeds showed a tie.
  *The tie rule (B's added line, 2026-12-23):* the 2026-12-14 rule that a tie with the presized twin means growth is not
  credited does not apply while that comparison is only reported, and applies again once it is tested, but then only to
  claims about gradual growth and to which arm is the incumbent, not to whether the engine is done.
  *Names:* the "N0 arms" are the no-growth-effect arms N0 and N0R; A5 is this row's "growth OFF at the engine's
  final size". *For the record:* the change was proposed after two exposed fixture seeds showed A5 matching the
  engine, and no counted seed has been read. *Basis:* `evidence/g9-first-counted-run-SIGNOFF-DRAFT-1223.md`
  (PR 167): section 3b is the text above, and reviewers C and D signed its section 3 (S1 to S10) the same day. No
  screen starts before the growth confirmation has passed (PR 169).

- **OG1 / T118: public organoid recordings as the first input stream with measured succession.** *(Added
  2026-10-23. Owner, verbatim: "Approve OG1 as written, including the KCL exclusion. Register it and freeze it on
  int3, then start Arc 1.")*
  - **The gap.** The live stream carries no first-order succession (W2 3.1c; Phase 2's persistence-only
    transitions). E4's plastic-reservoir test is blocked on such a stream.
  - **The data.** DANDI 001603 (van der Molen et al. 2025, CC-BY-4.0): spike-sorted human-organoid recordings from
    two labs.
  - **The stages,** in `evidence/og1-organoid-stream.md`, FROZEN before any data read:
    - Stage 0: an H01-pattern ingest with five refusal gates, each with a constructed red, never in the lake.
    - Stage 1: a brain-free succession census against a run-length-preserving null; dev lab vs held-out lab; the
      paper's own statistic as the arbiter before any deletion.
    - Stage 2 (on a PASS, under its own amendment): the stream as an engine problem with persistence, the
      reservoir removed, and a run-null stream as controls.
    - Stage 3: HNOCA into `cortical_prior`, gated on the one-grower merge.
  - **Excluded:** KCL figshare.
  - **Order:** independent of G9's order; Arc 1 = Stages 0-1. It claims E4's stream half only.

- **G10 / T141: recursive self-improvement, the arc after the engine.** *(Added 2026-12-10. Owner, 2026-12-10, verbatim, approving the engine design review's proposed plan changes (`evidence/engine-design-review-1210/engine-design-review-2026-12-10.md`, section 9): "Add row G10 (decision 4).")* The owner made this the engine plan's most important goal on 2026-12-05 and added
  composition to it on 2026-12-06 (the owner's words are quoted in the records below). Its design belongs to the G10
  thread and was decided there in reviewed rounds. This row adopts that record as it stands and writes no second
  design. The records, all under `evidence/` on branch `claude/project-thread-zyf1rq` (draft PR 28, each pinned
  below to the head it was read at on 2026-12-11) and none on `main`, so nothing in this row is claimable yet
  (POLICIES P4c's amendment):
  - `rsi-top-goal-amendment-DRAFT-2026-12-05.md` (r4.3 at 6d590aabf): decisions D1 to D8. Three rungs, each with its own word and
    a higher word never used for a lower rung (compounding, self-improving, recursive); self-directed multi-step
    problem solving, never reported as reasoning like a language model; no forgetting tolerated in any generation;
    a short bounded list of writable values; code self-edit off in every arm; a MET G9 closes the engine and G10 is
    the arc after it.
  - `g10-prereg-DRAFT.md` (r22 at 6d590aabf, not frozen): the campaign.
  - `g10-INDEX-after-r22-2026-12-10.md` (at 6d590aabf): the signed rulings since, which those two files do not carry (the
    shared-weights testbed, the capacity family contract, rung C composition, which is blocked on routing, and the
    selection row, whose next step waits on G3's unit source).

  Task id: those drafts say T128, which `main` gave to CI-IN on 2026-12-01. The five `brainstem/` files are never a
  target of any rung (POLICIES P0, P8). Proposed by the 2026-12-10 design review, and read by reviewers A and B on
  2026-12-11 (their merged answer as the coordinator relayed it; note N29 in
  `evidence/engine-design-review-1210/pack/RELAYS-coordinator-1211.md`): the compounding rung should also read G3's
  shuffled-label twin and SC-012b's equal-count silencing. Waiting for G9's presized read binds only a claim that
  credits growth or reuse. The compounding rung compares a carried lake with an amnesic twin, and the chooser's
  claims rest on FROZEN, SHAM-SELECT, TUNED-FIXED and KNOWLEDGE-FROZEN; neither needs G9. All of these enter G10's
  pre-registration by its own dated amendment. Its reds enter Part F when its pre-registration freezes, before any
  seed. Not yet pre-registered. *DATED 2026-12-14: the PILOT PROTOCOL froze (`evidence/g10-prereg-DRAFT.md` r25 on
  branch `claude/project-thread-6o3uf8`, draft PR 79; scope: that file's freeze-scope section, the stream pilot's
  protocol and reading rules on `cap4r`, rung 1 shake-down only). It licenses the stream pilot and no claim: no claim
  is pre-registered yet, and claim numbers come by dated pre-data amendments and a second freeze (its section 14).
  Recommended by the cloud finish thread's lens A and lens B under the owner's rule of 2026-12-11. Its reds 1-17 and
  the N29 reds are G-R10 in Part F. Pilot block 53000-53023 claimed on the board, never a claim seed. The pilot does
  not run until its start conditions (8e E5) are each shown; at freeze only the board line is.*

- **G11 / T142: what a unit and an answer cost as the engine grows.** *(Added 2026-12-10. Owner, 2026-12-10, verbatim, approving the engine design review's proposed plan changes (`evidence/engine-design-review-1210/engine-design-review-2026-12-10.md`, section 9): "Add one cost row (gap 4).")* An instrument, not a mechanism and not a width target (X1).
  Phase 3 already measured the substrate: S2's slope method separates bytes per unit from the fixed overhead, with
  the label count stated, and records through `perf_baseline`; and paging was built and then deleted on its cost
  null (S5 / T068: 26 times the resident tick against a bound of 3). This row applies S2's method to the parts built
  since: the reservoir, the reader, and the save and restore step. In scratch brains, on pools CONSTRUCTED at each
  size (today's restore refuses a pool whose size changed; the row reports that and does not work around it): wall
  time and memory per added unit, per taught item and per answer at 1e4, 1e5 and 1e6 units, as slopes. A size that
  cannot be constructed is reported as a finding. It names what on today's path cannot reach the owner's scale
  (millions to billions of neurons): a reader held as a dense labels-by-lines matrix, the size-refusing restore, and
  any cost per answer that follows the units that exist and not the units that are active. A design that keeps most
  units on disk re-opens T068 and owes that row's bound. Red: the instrument must flag a planted dense path and a
  planted size-refusing restore. It decides nothing by itself. Independent of G9's order; it never writes the live
  lake. Not yet pre-registered.

  *Folded 2026-12-11 (reviewers C and D, their merged answer as the coordinator relayed it; note N30 in
  `evidence/engine-design-review-1210/pack/RELAYS-coordinator-1211.md`):*
  - **Shape.** Fit log cost against log N and report the exponent with its interval. Sizes 2,560 and 3e5 are added.
    The residuals and a quadratic term are reported. A planted O(N^2) path must be flagged by a line written before
    data (exponent above about 1.2). Both existing reds stay.
  - **Build.** The build and sha measured are named. Wide pools need PR 17's construction, which is not on `main`.
  - **Machine limit against code limit.** If a size fails, the report says whether the cause is memory or time on a
    named machine and cap, or a code path. Only a code path counts as an engine finding.
  - **Each cell is pinned.** Host, Python and numpy versions, pinned BLAS threads, at least 3 repeats and the
    spread. Memory is stated as RSS or tracemalloc.
  - **Extrapolation.** Any projection to 1e9 is report-only and labelled as an extrapolation.
  - **Where it runs.** If 1e6 cannot be built in the cloud, that is reported and the run moves to the owner's PC
    under the long-runs rule.

  Status: read by reviewers C and D on 2026-12-11. Its pre-registration goes to them and is owed before any seed or
  run.

*DATED 2026-12-15 (Owner, 2026-12-15 21:33:40Z, decision card "Recentre the brain's tests on ARC-AGI how far?", option
chosen verbatim: "ARC as target, keep engine gates", whose stated consequence read: "ARC-shaped levels (3x3 grids up
to real ARC) become the yardstick; the engine checks stay as gates; three new plan rows for grid in, grid out and the
ARC task format."):* three rows are ADDED. No existing row, frozen pre-registration or goal line is reworded; this
plan (G0-G11, with design d2.8 as its register) stays the ultimate goal. Details beyond the three rows (C2, C4-C9)
follow the design's recommendations under the owner's rule of 2026-12-11 (its section 11). The yardstick and its levels are `evidence/engine-test-ladder-ARC-RECUT-DESIGN-1215.md`
(r2 + dated sections 10-11, PR 106); the engine gates are drafted in `evidence/engine-test-ladder-PREREG-DRAFT-1215.md`
(not frozen); both on branch `claude/project-thread-mvbyuh`, none on `main`, so nothing in these rows is claimable yet
(POLICIES P4c's amendment). Real ARC-AGI (the A-track's top) will be scored with the learning path's own number as
the yardstick; engine alone, symbolic alone and both together are reported (C7); the symbolic `arc_solver` number
(19/400 on the evaluation split via `tools/arc_score.py`, 2026-09-02, 4f20a7e8) is never credited to these rows. Not yet pre-registered.

- **GA / T143: the brain reads a grid.** An ARC grid (any HxW from 1x1 to 30x30, colours 0-9; anything else refused)
  enters the brain's reservoir through the generic `input_map` hook shape (`apply()` / `reset()` / `record()`) at the
  reservoir's input width (P2: no second input-map form; the copy-sweep is a separate read path, not a second live input), with a NEW schema (planned `grid.cell5.v1`: one percept per
  cell, the cell and its 4 neighbours, one-hot; not the SHD `EncoderInput` encoder). Grid cells are NOT fed through
  `percept_source` or the wake tick: the wake path discards the reservoir state the reader needs and would count grid
  cells as wake percepts. The grid sweep runs on a copy of the brain's own reservoir (the pool's `count`/adaptation window and carriers
  advance on every percept), and a red (owed) checks that the live brain is left byte-for-byte unchanged. *(Wording settled 2026-12-15 ~21:40Z with the grid thread's design r1
  (`evidence/grid-io-DESIGN-1215.md`, to land with these rows), before these rows reached `main`; the earlier draft said "through the existing
  `percept_source` hook".)* It sits under G3's encoding contract (added features get their own mapping; the word
  code is not changed). Reds: lossless encode (a decoder recovers every cell), determinism, refusal of out-of-range
  input, and a bottleneck red: a planted grid whose answer needs information outside the cell and its 4 neighbours must fail
  the percept arm, and where the 64-wide reservoir input limit bites (wider neighbourhood, position) is named. Build owner: thread "Make the brain read
  and produce grids" (branch `claude/project-thread-ajo5rg`).
- **GB / T144: the brain answers with a grid.** A per-cell 10-colour reader of its own class (not a posed reader: the
  posed-reader path refuses label sets other than the 9 intents), trained by an existing readout rule, returning a
  full grid, per-cell confidence and two attempts (attempt 2 by a rule fixed before data). Output shape v1 = input
  shape if every demo keeps it, else the one shared demo output shape, else refused; size change by rule is owed at A5. Both arms are always
  reported: reading the reservoir, and reading the percept directly (control), so a pass credits the reservoir only
  where the reservoir arm passes. Learning is off on test inputs. A dated G5 amendment records the new reader beside
  the frozen G5 record. Build owner: as GA.
- **GC / T145: the ARC task format.** A dated amendment to the G2 contract adds a kind `arcgrid` (G2's freeze is
  recorded incomplete at its 2.18; the amendment says so): demo pairs are the teach split, presented for a per-task
  compute cap fixed per level in advance; each test input is read ONCE, learning off, two attempts, scored by
  `reasoning/arc_bench.py`'s exact-match semantics inside the sealed scorer (`instruments/sealed_exam.py`, which holds
  the test outputs). This CHANGES the scorer: today it repeats teach epochs, judges by `solves_stably` over text turns
  and keeps teaching during the sitting (its limit 5, open), and it is itself a draft with no consumer. Synthetic tasks come from a seeded generator on the repo's DSL primitives (new build; the program
  is held by the scorer only); real tasks come from frozen, hashed lists. Fixed baselines (echo, constant, demo colour
  map, most-common-colour fill, random from the demo palette) are part of every read, and a planted readout that
  must score 100% runs at A0 and at each level's pre-registration. Owner: this plan's ladder thread, with G2's owner for the amendment.
- **GD / T146: grid tasks through the engine (select, refine, keep).** *DATED 2026-12-15 (Owner, decision card on
  the grid thread 22:22Z, chose verbatim: "Yes, design it next"; that choice is for the design; the build needs the
  owner's own yes, asked separately).* To build: today `Brain.answer_grid_task` (`readout/grid_answer.py`) teaches a
  fresh reader per task on a reservoir copy and keeps nothing. The row: the brain answers a grid task first with a
  reader it already holds that reproduces every demo cell (select), else refines a copy of its best held reader on
  the task's own demos (refine), and keeps every reader that reproduces the demos, on a persisted brain written to the
  one lake (`save_state("grid_readers.json")` beside the reservoir; in memory only when persist is off), never moved
  or deleted (keep, P4b); kept on the demos it was fitted on, a disclosed departure from P4d's held-out "solved", with
  a leave-one-demo-out result recorded. What is kept is chosen only by the brain's own demo check, never by the
  scorer, and only from tasks that were themselves scored reads (re-cut N-5 (a)-(b), under the owner's direction
  2026-12-15 21:58:55Z, verbatim: "Do not train the brain for the benchmark but rather refine a solution using the
  engine to help it solve problems dynamically"). Read CARRIED vs FRESH vs SHAM on held-out exact and demos solved
  within budget (passes secondary; select hits and refine passes reported apart); every real-ARC headline is the
  CLEAN arm, a brain carrying nothing from ARC-shaped tasks, with the carried number beside it (owner's decision card
  22:14:47Z, chose verbatim: "Clean score first, practice beside"). Carry is through readout weights only, and a held
  reader is used only while its recorded binding (`_reservoir_binding(pool, seed)` plus `pool.n`) matches the
  brain's reservoir; otherwise it is held, unbound, never deleted (red E6, to build). Owed before live use:
  re-binding across a reservoir change, sleep prune, P4d budget. Design: `evidence/grid-engine-route-DESIGN-1215.md`
  (grid thread, PR 108, branch `claude/project-thread-ajo5rg`, not on this branch). Build owner: as GA. The first
  grid record in the live brain's lake is the owner's separate yes.

**Saved answers are protected, as an outcome rule (review decision 2).** *DATED 2026-12-11 (Owner, 2026-12-11 03:31
CST, in the project chat, verbatim: "I approve of any decision as recommended, save that as a rule too."):* decision
2 of the engine design review asked: "May a saved problem's answer be disturbed by what comes later?" Reviewers C
and D gave a joint recommendation, and under the owner's rule the coordinator settled the decision on it. This
plan cites their recommendation as the coordinator relayed it (note N33 in
`evidence/engine-design-review-1210/pack/RELAYS-coordinator-1211.md`):
- Saved answers are protected as an outcome rule, enforced by a trial on a copy, not by barring units.
- Every change that could move a saved answer is tried on a copy at sleep first. That covers feeding, sleep
  plasticity, prune, join, re-teach and a correction's rule step.
- If any saved answer outside the change's own declared scope reads wrong afterwards, the change is refused and
  journaled. This is the form `join_in_transaction` and G6's prune bar already use.
- The review's option (b), nothing barred and answers repaired after each sleep, is not licensed. Its option (c)
  becomes the owed measurement: how often trials refuse and what each costs.
- Also owed: the held read that defines "saved answer" (`read_held`, with recall and held-out named honestly), and
  a scale-cost line, because a full held read per change is O(saved items) and a scope-limited read becomes its own
  design row.
- Later, a dated line may allow a measured, fully recoverable repair path for a single mechanism only.

Nothing here is built, run or pre-registered. Reviewers C and D have not read this wording.

**Owner decisions settled as recommended (2026-12-14).** *DATED 2026-12-14 (Owner, 2026-12-11 03:31 CST, in the
project chat, verbatim: "I approve of any decision as recommended, save that as a rule too."; owner, 2026-12-14
16:18Z: "Have cloud sessions finish all the steps in the revised SNDL Engine"):* the open owner items in the engine
design d2.8 (section 5, rows P6f, P13d, P9e, P11b) were put to two independent reviewers of the cloud finish thread
(reviewer A, plan and owner-goal lens; reviewer B, skeptic and code-as-built lens) on 2026-12-14. Where they agreed,
the joint text below is the answer; where they differed, the line says which way and why. Decisions 2 and 6 were
already answered on 2026-12-11 (above and in row G5) and both reviewers confirmed them. Nothing here is built, run,
pre-registered or switched on, and no live use follows from it. Under the owner's rule each first live use, when
its preconditions are met, proceeds one at a time on both reviewers' recommendation and is reported to the owner
after.
- **A presized twin that ties growth (design section 5 item 1, review decision 1).** Fixed before data: a tie means
  growth is not credited at that size. Its implementation stays as a dev arm (P4d: a measured null never deletes an
  owner-drawn part), the presized twin is the incumbent at that size, and one 10x retest on the unit axis is owed.
  A cost leg (G11) is required before any tie is read. Retiring growth outright stays the owner's. (A would have waited for the
  result; B argued the reading must be fixed pre-data; A's own text gives the same reading, so it is fixed now.)
- **Wiring rule in the first slice, and inside the reservoir (row P6f, decision 7 and question S).** The first slice
  has a dated waiver of decision C: plain random wiring, recorded as "waived", never "met". Inside the reservoir the
  uniform join draw stays as a labelled interim ("not decision C") until born units have positions and a rule-drawn
  join has beaten a random draw. G-R4 (T2, T4) still decides decision C's parts; a positive T2 reopens the waiver.
  Reported to the owner as a narrow reading of question S.
- **Sleep install of a certified answer (row P13d).** Allowed, bound to its label: SOLVED-INSTALLED is kept out of
  every growth and learning count, or carries a learned-only arm. First live use waits for the night caller (not
  built), a guard read on unplanted answers on a copy of the live lake, and the certificate timing row at 2,048 lines.
- **First live uses (design section 5 item 6).** One at a time. Common preconditions: lake backed up and the restore
  tested on a scratch copy; the decision-2 trial-on-copy guard wired, not dormant; the retention read over every
  solved actor (gap ii) built; the selected battery and goldens green on the owner's machine; any brainstem file
  change carries both reviewers' recommendation. Per use: filtered births need the
  P5b breadth row, a second fixture and gap iii; a join needs the NOCOIN contrast read, at most 1,024 units, a loud
  refusal (with a red) where `Brain._restore_reservoir` today boots a fresh pool on a refused record, and the join-wait
  starvation count, and its report says in plain words that joins go live without the coin until the NOCOIN arm
  reads; the reader band, bind marker and cold teaching need T131 part B's per-seed bound and the P9e reader choice.
- **Sign rule past 1,024 units (section 5 item 7).** The `JOIN_GROWTH_LIMIT` hold stays. The rule is reviewers C and
  D's pre-data amendment, which chooses between A's measured mean-weight read at 1,024, 2,048 and 4,096 units and
  B's change of the sign forcing to balanced E:I scaling read on harm, not mean weight. That the ruling is C and D's
  rests on the coordinator's note N12 alone.
- **The coin=True re-pointing code (section 5 item 8).** Kept as a dev arm (the NOCOIN contrast needs it). Owed on
  the join branch (B; A did not object): defaults become `coin=False` (or keyword-required) with a red, since `draw_join`,
  `join_fed_unit` and `KernelLsmPool.join` default to re-pointing today. Deletion only after NOCOIN reads NULL and
  one 10x retest (P8).
- **Out-of-trial deposit guard (section 5 item 9, gap iii).** Build approved, dormant, as a refusal (not a
  disclosure): any out-weight write to a unit in a solved actor's freeze set outside a trial is refused, one planted
  red per path, warm reads stated as not covered. The G3 thread writes the hazard and the reds first.
- **One reader and one growth form (row P9e).** A two-stage A/B is written pre-data now and adopted later: stage 1,
  the reader (E.S1 against `label_margin_v1`), judged on T131 part B's per-seed bar with task B learned; stage 2,
  under the adopted reader, the growth form (reader widened by joined units; grown units inside the readout; G10
  rung C) at a matched unit budget against a presized twin and a random-unit arm, read on solve, the decision-2
  trial and G11 cost. Nothing live may bind both reader lines. Adoption waits for T131 part B and P5b.
- **Who answers an input that names no problem (row P11b).** Interim default: chat stays on G0's learned route;
  posed readers answer only when the input names their problem. Any router is a new mechanism and waits for a G5
  return-path owner.

**Order and limits.**
- **Order:** G0; G1 alongside it (the session's call on "R0 first", since G1 needs no chat repair);
  then G2; then G3; then G4 and G5; then G6, after R2/R3. G3 waits for G2's capacity cell.
  *DATED 2026-09-25 (the engine; SUPERSEDES the order above):* G0 (landed); G1(a) (landed locally); G1(b)'s campaign
  on one frozen head, with G7's decision record written alongside (2026-09-25, no code); G8 right after G1(b)'s
  selection record, never inside a single-head campaign; G1(c); G2; G3 (the loop, the growth unit and the feed; G7's
  label gate lands with it at the latest); G5; G4 (its data fitting, T3, needs no row before it and runs before G3's
  attachment arms use a distance kernel); G6, after R2/R3; G9 last, after G1(c), G3, G5 and G6. G3 still waits for
  G2's capacity cell.
  *DATED 2026-10-02, owner chose 'Port-then-retire' from the session's options:* at the seam after G8-3's push and
  before G1(c), outside any campaign, one arc retires the four backprop trainers (`training/trainer`, `offload`,
  `mnist`, `spiking_lm`). First a census of each one's non-test importers and export consumers (e.g.
  `growth/brian2_backend.py`'s parity self-check imports `trainer.SpikingReadout`). A learning capability is
  re-implemented e-prop-side in a governed module, never MOVED into the governed tree (that is a promotion); a
  non-learning one moves to its natural home first; otherwise "none". One commit per trainer in dependency order
  (`offload` and `mnist` before `trainer`), each with its e-prop verdict-register entry in POLICIES.md and a
  re-derived `gradient_claim_gate` census; every head stays importable. `training/mnist_genn.py` (EventProp/GeNN,
  imported only by `cli.py`) is not covered: it, `cli.py` and `snn-train` stay, its disposition owed to the owner.
- **No bypass:** nothing here bypasses the phase exits, T073/T074 or FR-025/OD-2.
- **Carriers at introduction:** each row lands its own carriers' lake tag, retention label and
  fresh-process red. Continuation state (carried liquid state, cached feedback) resumes exactly under
  N3/R-R2's contracts. *DATED 2026-09-25 (owner decision "In the lake, rebuilt at start"):* the owner's drawing places
  the liquid reservoir outside the lake ellipse, and that ellipse is the NETWORK boundary, not the durability
  boundary. The reservoir keeps no separate store and holds no source of truth: its seeded construction record, its
  plastic deltas since then, the transport's lineage (for the value-copy form the copied values or the lake record
  of the source weights at the boundary, since a digest verifies but cannot rebuild; their digest, the boundary,
  the form) and the
  saved new neurons' feed synapses (G6(d)) are lake records, and a restart rebuilds it exactly from them -- for the
  value-copy form by re-copying from lake-held brain weights at the recorded boundary, for the activity-drive form
  from its seed and deltas. Its transient liquid state is COMPACTABLE continuation state under N3/R-R2. Red (G-R9
  (vi)): after a restart, the rebuilt reservoir does not reproduce the pre-restart answers on the saved problems.
- **P2 on a win:** a confirmed replacement retires the mechanism it supersedes only after P2's
  equivalence and capability-porting checks; any remaining distinct mechanism gets an explicit
  disposition.
- **Register rows:** an INVENTION_REGISTER row lands in each implementing row's own commit
  (FR-031's register practice).
- **Not claimed: reasoning or fluid intelligence.** A liquid plus a readout is temporal memory and
  discrimination; the operator's refuted-list LSM entry stands (off-tree; `docs/AGENT_COLD_START.md`
  §10 carries it).
- **Not claimed: a sleep-pruning benefit.** None is demonstrated on record. The v3.46-v3.48 MNIST
  pruning arms lost to no pruning in that regime (CHANGELOG). The live `AttractorNet`
  downscale-and-prune cannot be told from its neutered twin (t(9) −0.572 and −1.032).
- **Not claimed: growth from a unit count.** No unit count is growth until it changes a measured
  outcome (P0).

### Phase 4 — Cognition on the substrate (so growth matters) — ranks 3, 5, 6 + US4's instruments

May run in parallel with Phase 3 (O5(b)); MUST precede Phase 5.

- **C0 — promote the 20-item everyday battery** (it exists only in session scratchpads) into `src` as a
  scorer instrument with a self-check and PROVENANCE; without it C-R2 is unreachable. *DATED NOTE 2026-09-16 (C0 pre-registered,
  `evidence/c0-everyday-battery.md` 1-2.9): the battery's only copy was a 2026-09-01 session scratchpad (found and
  archived); it carries NO answer key (the audit's "0 correct" was a human read). Reproduced on today's tree, seeds
  0-4 identical: controls 4 of 4, battery 14 abstain / 5 recalled rows / 1 self-report / 0 correct. The arc lands
  `instruments/everyday_battery.py` (the 20 questions verbatim, a frozen answer key, an ordered classifier that decides
  abstention by route AND preamble before any key is tested), a five-seed campaign on scratch brains (the chat lane
  ingests, so the live brain is never scored) pinned once, and on MET one `CAPABILITY_BAR` row with `human=None`.* *DATED NOTE 2026-09-17 (C0 MET, `evidence/c0-everyday-battery.md` section 3): the scorer is `instruments/everyday_battery.py` (`2a13221`, campaign entry `181ec3e`), pin `tools/c0_everyday_battery.json` at `b167118` (campaign head `37135d7`, clean tree): controls 20 of 20; on EVERY seed 0-4: 14 ABSTAIN / 5 UNRELATED_ROW / 1 SELF_REPORT / 0 CORRECT; the key discriminates 20 / 20 / 20, the scrambled key 0 of 20, the port faithful on 100 of 100 cells, concurrency changed nothing. The capability registry's first row landed at `8f5f032` (`human=None`, refused: no comparison word may stand beside this task). Finding for C2: two different holds produce the abstains, by seed (second-order access on seeds 0-2, metacognitive on seeds 3-4).*
- **C1a — instantiate 17 of the 19 declared edges** in `make_brain()` as `(SignalRing, JoinConsumer)` pairs.
  Nine modules already carry a factory (A.5) covering nine edges; the remaining direct-call edges (about ten
  — re-count from `wiring_manifest.rebuild_from_registrants()` at C1a's pre-registration) get new ones;
  building a factory where one exists is the P2 defect A.4 step 1 warns about. Red: live consumer count ==
  17 AND a pinned-payload neuter on any edge changes its consumer's output (FR-014); SC-001 leaves 1.
- **C1b — the benchmark P2 names for the two workspaces**: ambiguous multi-source inputs with a known
  correct winner, scored on which workspace's ignited content matches. This is a build the standing
  adjudication requires before either workspace can be retired ("until that exists, both stay").
- **C1c — resolve the two workspace edges on C1b's result** (FR-016; T030's declared composite is the
  incumbent), then **C3 = rank 6**: the consciousness doc's gates G1 (saturation) and G2 (generator
  assertions) as pure measurement on the built `EpisodeDriver` through the
  T032 actuator over S seeds; replace `charge_probe`'s undirected ignition arm with a non-degenerate neuter.
- **C2 = rank 5 — the answer path on the substrate.** `Brain.respond` routes on the `{known, coverage}`
  the lake already returns and on the grown readout; `reason_out` (the fixed self-report that pre-empts
  groundedness) is the NULL CANDIDATE — content-gated or deleted on its null (P8 clause 5); the DSL half of
  the answer path is KEPT as the standing positive control (the audit measured it carrying 5 of 6 correct
  answers). **C-R2**: the 20-item battery moves from 5 unrelated / 1 self-report / 14 abstain to 0 / 0 with
  abstains rising AND the 4-item positive control stays 4/4. **C-R3 (= SC-012b)**: correct answers depend
  on the substrate — they DROP when the grown units are silenced (control: silencing an equal number of
  pre-sized units must not drop them) AND SURVIVE with the DSL neutered. **SC-013 (new)**: a falsifiable
  reasoning criterion — ARC-eval at the recorded protocol plus the everyday battery — numbered, reported with
  its floor, and ratified under O4.
- **C5 — the conclusion protocol for the consciousness instruments (T090), written and landed BEFORE any C4
  instrument produces a number.** *RATIFIED by the owner 2026-09-06; the full row is in `PROPOSED-ROWS-2026-09-06.md`.*
  POLICIES already says the brain may report what it measures and never what it cannot, and that an invented sentience
  measure owes a DISSOCIATION rather than a marker; what did not exist is the sentence-by-sentence statement of what a
  pass licenses — so the boundary lived in a policy paragraph and in a session's judgement, which is where it would
  erode on the day the instruments go green. For each of C4's seven instruments: the sentence its pass licenses in
  full, the sentence it does NOT license in full, and the dissociation input on which it must FAIL. Three standing
  refusals: no aggregate consciousness score across instruments; no verdict about experience on any owner-facing
  surface; no stored self-description answering a question about the brain's own consciousness — that question routes
  to a measured quantity with its scope quoted. Control: each instrument's own dissociation input in the same command,
  plus T081's report-order probe as the standing check that a pass is not an artifact of how the brain is asked. Red
  (C-R5, Part F). Gate: `gates/conclusion_protocol.py --assert` (BUILT 2026-09-06 in substrate/ with its siblings),
  COUNTED on today's tree first (expected: seven rows
  missing and one live defect — the chat path answering a consciousness question from a probe whose markers have no
  reachable red). **What it does NOT claim, and this is the point: no arrangement of the seven, however green,
  concludes phenomenal consciousness.** They dissociate mechanisms; the step to "there is something it is like to be
  this system" is not a measurement this plan contains. The goal stays unhedged; the claim without the measurement is
  what is forbidden.
- **C4 — the dissociation instruments (SC-009's first half)**: T070 (integration measure, never Phi), T077
  (metacognition as an extension of the incumbents), T078 (attention schema), T079 (agency; needs O1),
  *RETIRED at T081 (2026-09-16): `reasoning/consciousness_probe.py` is deleted; its 20-seed PCI sweep lives in `instruments/integration_measure.main()`; "are you conscious" answers from the report channel (`evidence/t081-report-order.md` 2.6).*
  T080 (temporal binding), T081 (report-order probe; `reasoning/consciousness_probe.py` RETIRED in the same
  commit — its criteria are markers, not dissociations), T082 (social cognition composed onto the bus).
  Each fires its constructed red once. *DATED NOTE 2026-09-10 (T070): its reds FIRED (R1, R2, R3 in the
  `cortex/integration_kernel.py` self-check; R3 8/8 on the campaign population) and its campaign read NOT MET on
  (b4) and (b6) with (b1) +5.2015 / (b2) +4.8967 / (b3) +5.7220 (`tools/t070_pci.json`;
  `evidence/t070-integration-kernel.md`): no C4 number, `C4_TASK["integration"]` stays None, the toy net is NOT
  retired; the port's deletion under 2.6's NULL branch is HELD for the evidence file's section 3 (the margins are
  in tasks.md T070's note of this date).* *DATED NOTE 2026-09-15 (T070 panel of 2026-09-14): the panel's
  pre-registration-honesty lens ruled the hold above a post-number change of 2.6's routing (F10, BLOCKER); 2.6 EXECUTED
  in the fold's commit 2 -- `cortex/integration_kernel.py` and its tests DELETED, its CORE/REGIONS/EXEMPT registrations
  removed; re-landable from the tree at c1aac92 (history a2cf76d..c1aac92); the pin `tools/t070_pci.json` and the record
  stand (`evidence/t070-integration-kernel.md` 3.4, 3.7); the successor pre-registration re-specifies (b6) clauses 2-3
  and (b4) as a reported quantity.* *DATED NOTE 2026-09-15 (T077): the metacognition instrument LANDED as ONE scorer in
  the incumbent (`metacognitive_monitor.track_error`; `SecondOrderAccess.calibration()` re-pointed to it; the paired t
  lifted into `instruments/paired_contrast.py`, amendment 2.10) and its campaign read NOT MET on a scratch brain's
  prequential readout stream (600 ticks, 8 seeds; `tools/t077_metacognition.json`; `evidence/t077-metacognition.md`
  3.3): tracking t +0.5049, the in-vivo lesion collapses nothing t +0.3736, the readout BELOW its own persistence
  predictor t -5.2502 on every seed; the oracle and the replay held. No C4 number; `CONCLUSION["metacognition"].reading`
  stays None; nothing of the incumbents deleted (the C5 refusals and P8 clause 5 as read in its 2.0). Phase 4 still
  waits on T078-T082.* *DATED NOTE 2026-09-15 (the T077 panel fold): 27 findings stood (2 BLOCKER / 10 MAJOR / 15 MINOR), 9 refuted, every filed fix wrong; the refuters' minimal fixes landed as eleven stacked commits (`475fbe4`..`a5eff15`) and the record's 3.5 items 9-26, 3.7 ((b5) withdrawn under P8 clause 1 -- the oracle is `_auroc2`'s orientation identity, entailed by (a)) and 3.8; VERDICT NOT MET stands, no bar moved. C-R6's "constructed reds R0-R5" reads: R0 / R1 / R3 / R4 fired before the campaign, R2 / R5 were rebuilt after it on `contrast`; the "+5-tick lag control" of its row shifts by five FED reads (5-19 ticks on the run, 3.5 item 19).* *DATED NOTE 2026-09-15 (T078 Part I): pre-registered at `02d677e` with the gates FIRST (G3 stop / G4 void, SYNTHESIS :65) and Part II conditional; the Codex design read refused twice by its usage limit (2.0, 2.10); built red-first (`3485853`..`c955e27`, 2.10's code `455236d`, the latent packer `677ee16`); the campaign read G3 STOP x G4 PASS: (g3c) the estimator sees t +12.6296, FPR 0.0469, MET; (g3) task binding t -3.0213, FPR 0.0469, NOT MET; (g4a) u_t decodes the label t +1.4903, FPR 0.0430, NOT MET; (g4b) the matched content decodes better t +9.2116, FPR 0.0508, MET; leak +0.0151 accuracy points. STOPPED AT G3 (2.6): the live loop's action path does not consume the attention control state above the shuffle floor one tick later, so NO ACS is built, NO third factor, NO wire to brain.py; the row stays `[ ]`; no surface symbol is declared and none is needed; the C5 row's reading stays None; the successor row owes the brain-side stimulus port (docs/PHENOMENAL_CONSCIOUSNESS_ALGORITHM.md 5.2) first. Phase 4 still waits on T079-T082; the successor row that owes the brain-side stimulus port is named in the record's 3.6.* *DATED NOTE 2026-09-15 (the T078 Part I panel fold; `evidence/t078-attention-schema.md` 3.4 iii-iv, 3.5 items 8-21, 3.7): SCOPE of the STOP sentence above -- the barred X in `t078_g3` is the recorded focus band (the audio attend call's; identically argmax(gate); four bands plus the NONE head of the first awake tick) against the next committed action; the only state-wide reading, `gate16`, returned `readable=False` on every seed, and the 15-field `u_t` was never read against the action, so the row says nothing about the rest of `U_FIELDS` (record 3.5 item 15). The DETECTION FLOOR of the (g3) contrast is reported post-hoc in the record's 3.4 (iv) and carried as opening (8) in 3.6; the verdict G3 STOP x G4 PASS, every conjunct, the bar and 2.6's STOP branch are unchanged. The fold is battery-verified only (obs #35).* *DATED NOTE 2026-09-15 (T079; `evidence/t079-agency.md` section 3; pin `tools/t079_agency.json`, head `743176b`, seeds 0-7 x 1,200 ticks x 2 arms on a scratch brain, 1376 s): VERDICT NOT MET. (p) MET; (r) MET on every seed and arm; (g0) the estimator sees -- every joint's intact coupling clears its cause-blind twin (shoulder_pan t +91.3188; shoulder_lift t +21.1497; elbow_flex t +14.6628; wrist_flex t +57.5714; wrist_roll t +71.1811), MET; (a1) the shoved joint collapses, t +13.9998, FPR 0.0430, MET; (a2) preserved elsewhere within the instrument's own dead-band 0.20: shoulder_pan t +18.6279 MET; shoulder_lift t +0.8723 NOT MET; wrist_flex t +4.6820 MET; wrist_roll t +1.3668 NOT MET -- NOT MET on two of four; (a3) the status machine: elbow_flex 'lost' on 8/8 shoved seeds but 4 other losses (shoulder_lift on seed 1 (shoved), shoulder_lift on seed 2 (shoved), wrist_flex on seed 2 (shoved), wrist_roll on seed 6 (shoved)), NOT MET. Per 2.6's NOT MET branch: NO reading, NO symbol printed (`agency_controllability` is NAMED in the conclusion row and printed nowhere, so refusal 3's arming arm sees it), the per-joint efference feed STAYS as the one feed (P2), `AgencyMonitor`'s P3 disposition is EXEMPT with this record as its reason, `route_around` stays unwired; nothing deleted (R1-R6 fired). The row is marked [X] NOT MET.* *DATED NOTE 2026-09-16 (T080): the temporal-binding instrument (`instruments/binding_instrument.py`; reds R1-R6 fired first) read PASS on a scratch brain fed an ALIGNED bimodal stream (`tools/t080_temporal_binding.json` + `tools/t080_latents.npz`, run 2 on `c3a9fb5`; `evidence/t080-temporal-binding.md` 3.3-3.4): the live cross-modal binder reports ONE object for features presented inside one tick window on 0.26-0.42 of ticks against a membership-matched null (the same audio features and the same ten taught objects, their pairing permuted across ticks) whose q95 is 0.12-0.14 -- (b1) t +13.5395, FPR 0.0469, 8 of 8 seeds; (g0) t +65.35; (b2) 8 of 8 inside the offline null's family-wise band (run 1's per-seed band refused seed 3 at 0.1531 vs 0.1424; amended in 2.11 after the numbers, disclosed). The binding window is the tick (1 on 6 seeds, 2 and 5 on the others -- reported). `CONCLUSION["temporal_binding"]` is CHARGED at 0.2309 with the symbol `crossmodal_bound_rate` (`Brain.state()`, the cockpit row with both sentences, a PROVENANCE line saying the daemon's own independent streams hold it at a chance rate); Phase 4 now waits on T081 and T082. DATED 2026-09-16 (the panel fold; `evidence/t080-temporal-binding.md` 3.5 item 11): the "same view" conjunct is NOT MET AS RENDERED -- the cockpit's `cross-modal bound rate` row is appended below the ACCESS plate's 110 px visible box and its two sentences reach the DOM only in the row's title string, so a viewer sees neither; the row's data and the /api/state PROVENANCE line (both sentences) stand; the clipping is shared with the PCI and integration rows and is owed a cockpit row of its own.* *DATED NOTE 2026-09-16 (T081): the report-order probe (`instruments/report_order_probe.py`; reds R1-R6 fired first, each reddened by a mutated scorer) read PASS on a scratch brain's own stream (`tools/t081_report_order.json`, head `f5cf8b8`, seeds 0-7 × 600 ticks, ten clones of the same pre-step state per awake tick, 349.8 s; `evidence/t081-report-order.md` section 2 and its 2.10 amendment): lesioning the pools whose content the report NAMES moved the reported content on f_named(1.0) = 1.0000 of applicable ticks on every seed, while lesioning a pool the report does not name moved it on f_scr(1.0) = 0.0000 -- (c1)'s seed-paired difference is +1.0 eight times, a ZERO-VARIANCE sample read MET by 2.3's pre-registered degenerate rule (t 0.0000, sign-flip FPR 0.0000, recorded as degenerate rather than as a large t), and (c2) counted 0 scrambled ticks that moved the report on 8 of 8. (p), (r) and (g0) all held. REPORTED, not barred: the dose ladder is a STEP -- 0.25 / 0.5 / 0.75 moved nothing and 1.0 moved everything -- so the flip dose is 1.0 on every seed BY CONSTRUCTION (2.10 (b)) and 2.3's "does the live charge margin predict the flip dose?" cannot be read from this pin. `CONCLUSION["report_order"]` is CHARGED at 1.0 with the symbol `report_order_margin` (`Brain.state()` via the instrument's own `_t081_top_margin`, the cockpit row, a PROVENANCE line with both sentences). THE RETIREMENT LANDED on T034's condition: `reasoning/consciousness_probe.py` DELETED after its 20-seed PCI marker sweep was ported to `instruments/integration_measure`, the chat's "are you conscious" re-pointed at the report channel, `test_red_reachability` at `report_order_probe.`. The EpisodeDriver of the row's wording was NOT routed (2.0, fact 6: it drives a kernel the composite does not include; its exemption row carries the dated current reading). The "same view" conjunct is NOT MET AS RENDERED for this row too -- it is appended below the ACCESS plate's 110 px visible box exactly as the cross-modal row above is, the clipping is the same shared defect, and the /api/state PROVENANCE line carries both sentences. Also disclosed: `report_order_margin` is <= 1 but has no lower bound at 0 -- the slot order is the admission rank, not the charge order, so it read negative on 24 of 100 ticks (range [−0.0664, 0.2083], mean 0.0541); it is not clamped. Phase 4 now waits on T082.* *DATED NOTE 2026-09-16 (T082): the social-cognition composite (`faculties/recursive_tom.py`; reds R1-R6 fired first, each reddened in fact by a mutated scorer) read PASS on scratch brains driven through the LIVE dialogue path (`tools/t082_social_cognition.json`, head `6d4a65f`, `dirty` False, seeds 0-7 x 60 scripted episodes, 252.3 s; `evidence/t082-social-cognition.md` section 2 and its 2.10 amendment): the composed tracker's first-order prediction of a scripted other agent matched that agent's look on acc_belief 1.0000 of episodes on every seed while an EQUAL-CAPACITY world model -- the same class fed the same statements with every present set replaced by the full set -- matched on acc_ctrl 0.5833 / 0.5167 / 0.5667 / 0.6500 / 0.5667 / 0.4833 / 0.6167 / 0.4667, so (s1)'s seed-paired differences are 0.4167 / 0.4833 / 0.4333 / 0.3500 / 0.4333 / 0.5167 / 0.3833 / 0.5333, t = 19.7401, sign-flip FPR 0.0352; (s2) that control's prediction equalled the world content on 60 of 60 episodes on every seed, so acc_ctrl == acc_world to the digit and the replacement removes the gain exactly. (p) MET (two 20-episode recordings of seed 0 byte-identical on every recorded field, `t_respond_ms` excluded by name), (r) MET (60/60 parsed, 0 missing predictions, 0 refusals), (g0) MET (21-32 unwitnessed episodes per seed, 0.350-0.533 against the 0.3 floor, and the agent's look differs from the world on EVERY one of them). REPORTED, not barred: the spurious nested divergence fact 4 measured at 5 of 12 on the old subject-only feed reads 0 of 60 on every seed under the merged symmetric feed; the arm's social risk peaks at 0.68 on every seed. THE 2.10 (a) apparatus correction was dated BEFORE the campaign -- the script's unwitnessed move could land on the agent's BELIEVED location (23 of 213 episodes over seeds 0-7), which would have REFUSED (g0) on all eight seeds, and one deterministic clause took the coincidences to 0 without moving a draw sequence, a count, a bar, an arm or the disposition. THE 2.10 (b) entailment was also written first: acc_belief is 1.0000 BY CONSTRUCTION, so each seed's difference is the script's unwitnessed-and-differing fraction and the licensed sentence's 'improves' means the LIVE composed path implements the witness rule losslessly, nothing more. `CONCLUSION["social_cognition"]` is CHARGED at 0.4437 with the symbol `recursive_tom_false_beliefs` -- the LIVE key `Brain.state()` already published, a LIST OF AGENT NAMES and not the reading -- with a cockpit row rendering its length, a PROVENANCE line carrying both C5 sentences, 'representation-level', the pin, the scripted agent and the charge evidence, and `t082_pin_reading` re-deriving the reading from the pin at every self-check. P2 AND FR-034's deliverables landed on every branch: ONE tracker fed by ONE symmetric event with `_tom`, `_tom2`, the birth-time Sally-Anne constant and `tom_false_belief` retired, the declared wire `recursive_tom.belief_out` -> `brain.social_risk_in` with `tools/wiring_manifest.nir` regenerated, and the measured attribution in `tools/region_charge_evidence.json`. The clipped-row clause the T080 and T081 notes carry applies here unchanged -- appended below the ACCESS plate's 110 px visible box, so the 'same view' conjunct is NOT MET AS RENDERED and the owed cockpit row stays owed. 2.0's Codex design read was NOT SENT (the account is under a weekly usage cap until 2026-09-20) and the closing report is owed when the cap lifts. Phase 4 no longer waits on a C4 instrument row: T070 / T077 / T079 read NOT MET, T078 STOPPED at G3 with its row still `[ ]`, and T080 / T081 / T082 read PASS.* *DATED NOTE 2026-09-17 (T090 MET on its second reading, `evidence/t090-conclusion-plate.md` 3.4, head `fab9889`): the same-view conjunct is MET AS RENDERED for T080, T081 and T082 -- 570 of 570 sentence characters and 3 of 3 live values inside the strict visible box at 1420 x 1321 and 1920 x 1080; the first reading was NOT MET (304 / 261 of 570) and the criterion did not change between them.*
- **SC-004's open half gets its owner here:** the multi-region clause (1 of 10 regions grows) is
  re-scoped to "a second region receives grown units that a live path READS" and is owned by C1a (readers
  exist once ports are instantiated) together with L2's growth through the 007 seam — the seam rank 1 built
  and reverted for want of a reader.
- **Exit:** `evidence/c-exit.md`.

### Phase 5 — Self-improvement (US4 core; SC-008) — after T071 AND Phase 4

*DATED NOTE 2026-09-10: the T071 conjunct is DISCHARGED (evidence/s2-exit.md); Phase 5 still waits on Phase 4 -- T070, T077-T082 all OPEN.*

*DATED NOTE 2026-09-15 (T070 panel of 2026-09-14): T070 ran 2026-09-10 (campaign run 2 at `c1aac92`, pin `ab09b9b`;
evidence/t070-integration-kernel.md 3.3: verdict NOT MET; tasks.md T070 `[X]` at `c56a730`); the port's fate per 3.4's
adjudication: DELETED under 2.6 in `994ff0b`. Phase 5 still waits on Phase 4 -- T077-T082 open, no c-exit.*

- **T072** proposer un-latched (rank 7 incl. its `note_cycle` clause: a futile set counts as exhausted for
  its source); red: `distinct candidate keys reachable` ≤ 1 (red today); positive control: two hand-named
  operators yield 2 keys. **T073** evaluator cascade on harness-only evidence, stage 2 = Phase 4's
  benchmark (why this phase waits). **T074** archive + MAP-Elites cells (adopted, disclosed — not a P8
  invention) as an IMMORTAL record class with its bytes/tick ceiling and P4b red. **T075** cockpit rows.
  **T076** — its mechanism landed as W1 and was RETIRED 2026-09-04 on its own measurement (owner decision, P8 deletion-on-a-null); the red was reachable and the mechanism was green, but the capability was never demonstrated. Its exit row is WITHDRAWN with it. `evidence/w1-goal-curriculum.md` is the record. **T083** US4 exit.

### Phase 6 — Polish — T084–T087

T084 cockpit sweep (+ SC-011/012/013 rows with PROVENANCE); T085 per-tissue scale derivation; T086
consistency sweep, which also owns the audit's "gets wrong" items (4) and (6) — the supersession record for
specs 007/011/014 and the tasks.md row count; T087 full run-through, final battery, `policy_manifest
--certify` (after H1), close-out. FR-031: every P8 invention this plan lands has its register row (W3, L1b,
L2, T066, T073, T077, T078).

---

## PART E — SEQUENCING, DEPENDENCIES, WHAT IS DROPPED

**Combined 2026-09-22:** Part D's "Combined architecture and execution order" adds B1/T101,
R1-R3/T102-T104 and A1-A3/T105-T107 to this historical critical path, without withdrawing its
existing exits. In particular B1 gates N2, an N4 recall/replay arm gates on R1-R3, R1 gates A1/A2,
and A3 waits for affected continuation proofs. T093 still owns the broader restart census.
N/A autonomous promotion requires T073/T074 and Phase 5's standing prerequisites. Current
statuses come from the task/evidence records, not the older "next" annotations below.

**Critical path (commits), with the earliest start of each parallel arm marked:**
W3 → ~~W1 (+T076's red)~~ RETIRED 2026-09-04 → ~~W2 (no widening)~~ REFUSED ON MEASUREMENT 2026-09-05 → [the JEPA-collapse arc — SHIPPED at `dbcf153` (record `evidence/jepa-collapse.md`): red (a) cleared brain-free 3/3 and in-brain 3/3 by direction; the in-brain `latent_std` floor (b) met 1/3, then RETIRED-AND-REPLACED by measurement in `evidence/jepa-live-floor.md` (2026-09-05: the consecutive-window gauge reads the stimulus; the replacement criterion met by construction on the calibration seeds, read evidentially on seeds 3–4 — MET on seed 4 (×0.133), NOT MET on seed 3 (×0.062 against the ablation's ×0.056): (b) under the replacement is RED on 1 of 5 seeds and OPEN; a reservoir batch that fixed the repeated-world red did NOT land — it loses the planted order read — and stands as a strict-xfail red in `tests/test_jepa_collapse.py`)] → L1b → L1c → L2 → L4 (with its ceiling) → T069 → S1 → S2 → S3 →
S4 → S5 → S6 → T062 → T063 → T071 → T072 → T073 → T074 → T075/T076 → T083 → H1 → T084–T087.
Parallel arms: L1a ∥ L3 ∥ the oracle may start at W3 (they do not wait for Phase 1); the C-chain
(C0 → C1a → C1b → C1c → C3 → C2 → C4) may start at S1 (O5(b)) and must finish before T072.

- *DATED NOTE 2026-09-09 on the ordering above: **S6 is DISCHARGED BY MEASUREMENT, not by a wire.** Gate Zero
  read the kernel wire's Amdahl ceiling at the deployed width and the conversion was DECLINED under specs/008
  FR-005 (evidence/s6-kernel-wire.md; the S6 bullet's annotation carries the numbers). The critical path is
  unchanged in ORDER — **T062 is next** — and the kernel's exemptions are now dated to it.*
- *DATED NOTE 2026-09-10 on the critical path above: **T071 CERTIFIED 2026-09-10**
  (`evidence/s2-exit.md`) — the ordering `… → T062 → T063 → T071 → T072 → …` advances past T071 and
  **"Phase 5 waits for BOTH T071 and Phase 4"** now waits on Phase 4 alone. O5(d)'s clause is
  DISCHARGED, not rescinded: T072–T075 and T083 are unblocked because all three of T071's named
  items were READ and recorded with their measurements — prior separation NOT MET, the paging
  verdict a LOSS with SC-007 satisfied by its second branch, and the region charge gate MET at its
  floor under reading (A) with reading (B) reported NOT MET beside it. **The gate is discharged by
  the certification's EXISTENCE, not by a pass** — the s1-exit precedent, where US2 exited with its
  headline criterion UNMET and T068, gated on it, ran. T070 remains OPEN and is not a gate for this
  exit (O5(b)).*
  *PANEL 2026-09-10 (pre-registration-honesty lens): reading (A) ruled a relabelling -- item 3 is
  recorded NOT MET under (B), 8 of 16 at d9dd3c0; the FR-015 ratchet (8 >= 8, 0 <= 0, identity 6 of 6)
  holds and the floor pin is unchanged; all three named items therefore read NEGATIVE; the
  gate-by-existence is undisturbed.*
- Phase 1 is startable now in-process (the latch is per home); O1 unblocks the LIVE brain's measurement.
- Phase 3's paging runs at a constructed width and does not wait for Phase 2's growth; its ORDER after
  Phase 2 is the plan's choice (O5(f)), not a hard gate.
- Phase 5 waits for BOTH T071 and Phase 4.
- **ADDED 2026-09-14:** N1 -> N2 -> N3 -> N4 -> N5 (T096-T100) is a planned arm after
  Phase 2's exit disposition; N4's brain comparison waits for its named Phase 4 consumer.
  N5's live wire waits for SC-014's numerical/behavioral/persistence/resource evidence; its
  mutation registration waits for T073/T074 and Phase 5's standing prerequisites. A failed
  hybrid does not delay unrelated work; it receives the recorded null/loss disposition above.
- **ADDED 2026-09-23:** G0 -> G1 (alongside G0) -> G2 -> G3 -> {G4, G5} -> G6 (T108-T114) is a
  planned arm. G6 waits for R2/R3 (T103/T104). If N2 selects G1(b)'s pool for its hybrid,
  T109 precedes T097 (N2); N4's arms stay as T096 freezes them. None bypasses T073/T074, Phase 4's
  exit or FR-025/OD-2. The owner sets
  its priority against the in-flight rows; a failed G row does not delay unrelated work.
  *DATED 2026-09-25 (the engine; SUPERSEDES the chain above):* G0 -> G1(a) -> G1(b) (G7's decision record alongside)
  -> G8 (after G1(b)'s selection record) -> G1(c) -> G2 -> G3 -> G5 -> G4 -> G6 -> G9 (T108-T117). G6 waits for R2/R3
  (T103/T104); G8 lands outside any single-head campaign; G9 is last. The rest of the paragraph above stands.

| dropped / refused / deferred | disposition | measurement |
|---|---|---|
| the synthetic 5-mode chain as the grower's stimulus | RETIRED to the self-check | 0.7 vs 0.2 was an experiment about growth; the organism's stream measures 0.53 against a 0.93 floor |
| `cortex/genomic_bottleneck` (FR-033 map clause) | DELETED | NULL at 24 seeds, LOSS on a carried continuation |
| the growth→placement wire (rank 1) | REVERTED, pinned null | 0 differing keys beyond a 1-key baseline |
| a rotating real N-MNIST stream (rank 2c, tasks.md row A2c) | REFUSED before a build; the row closes as REFUSED ON MEASUREMENT in the s2c commit | the named facade is alive; the saturating chain does not move under rotation, 3 seeds |
| the "load-bearing" claim of the prototype record (2b) | WITHDRAWN as an accuracy claim | the attribution's ties were vacuous (both children replay one stream) |
| a new environment / a merged curriculum (first draft of W1) | REFUSED | the world is a live incumbent; the goal sampler is ported, not re-invented; the two curricula do different jobs |
| H01 ingest as the next task | DEFERRED behind S1–S5; scoped to the c3 synapse graph | placement has no reader; `cortical_prior` holds the constants |
| `reasoning/consciousness_probe.py` | RETIRED in C4 (T081) | its criteria are markers, not dissociations |
| any unit count reported as growth before that count is shown to change a measured outcome | REFUSED in headlines and PROVENANCE | P0's honesty guard (reporting rule re-based 2026-09-08 from "until SC-012a fires" — it fired, QUALIFIED — to the permanent condition; gated by `tests/test_units_admitted_wording.py`, O4; Part C carries the dated decision) |

---

## PART F — THE REDS REGISTER (pre-registered here; each lands with its instrument)

Every seed-paired red: S = 8, paired one-sided t > 1.895 (7 d.f., α = 0.05), ties counted, permutation
false-positive rate printed beside the verdict; no statistic normalized by a quantity a control destroys;
no majority-of-seeds rule anywhere. *Amended 2026-09-23 (G1): G1 alone may pre-register S > 8 from a
power analysis, using the one-sided α = 0.05 critical t at S − 1 d.f.; every other seed-paired red stays
at S = 8.* *Amended 2026-09-25 (G1(b) design, `evidence/g1b-pool-selection.md` sections 1.8, 2.1 and 2.6): G-R1
reads its contrasts through that file's fixed reference ridge decoder, with the incumbent grower's reading secondary,
and its reset twin is Settled (reset, then 64 uncounted steps on the current percept). Its REFUSED (blind harness)
clause fires if the decoder fails the history positive control (R-b6) or the persistence oracle does not beat the
incumbent arm (a) through the decoder. A PASS licenses only "carried state improves prospective prediction through
this fixed decoder", never an incumbent-grower benefit or adoption.*

| id | red (what makes it fail) | control (not the method) | lives in |
|---|---|---|---|
| B-R1 | migrated semantics differ from Brian2, required state is lost, unsupported behavior silently falls back, parent GIL enables or resource limits fail | correct real Brian2 trace, supported-mode/local-learning and uninterrupted twins | B1 / T101, broader acceptance PLANNED |
| R-R1 | nonresident exact match is lost, a false match is trusted, corrupt/stale index hides records, rebuild differs or cost bound fails | canonical exact scan, absent/ambiguous cues and valid rebuilt index at the same watermark | R1 / T102, PLANNED |
| R-R2 | fresh-process/no-new-turn replay differs, required state omission is missed, hydration duplicates events, sequences mix, fabricated fields or held-out items enter training; *(Astra, owner-saved 2026-09-27)* an interrupted staged bout loses its stage, budget, cursor, RNG, traces or pending candidates, or replay advances wake chronology or issues motor output | uninterrupted replay and no-replay controls through the actual learner; *(2026-09-27)* interrupted versus uninterrupted staged sleep with no external input | R2 / T103, PLANNED |
| R-R3 | replay or admitted units lack attributed held-out benefit, old-task interference exceeds its bound, or retained gain fails after restart; *(Astra, owner-saved 2026-09-27)* a claimed synaptic, structural, stage-order or extended-duration benefit vanishes against its equal-compute plasticity-OFF, structure-OFF, flat/shuffled-stage or shorter-budget arm, or synthetic replay contaminates final evaluation | equal-compute no/uniform replay, growth OFF, equal-count unit silencing and uninterrupted twin; *(2026-09-27)* matched plasticity and stage/budget controls, untouched evaluation with learning OFF | R3 / T104, PLANNED |
| A-R1 | infeasible state passes, acceptance/RNG/schedule is wrong, or best feasible state is lost | deterministic constructed objective/constraints, no-op and valid feasible proposals | A1/A2 / T105-T106, PLANNED |
| A-R2 | no held-out net benefit over simpler controls, leakage/hidden search cost or drift regression | unchanged, LRU/recency, greedy and equal-budget random search on paired traces | A2 / T106, PLANNED |
| A-R3 | invalid/stale/corrupt promotion passes, a crash loses canonical records/continuation, or optimization enters the wake path without bounds | valid atomic activation, recoverable incumbent and interrupted-build/switch controls | A3 / T107, PLANNED |
| N-R1 | analytic decay/convergence, finite/divergence or forced-energy tolerance fails; a constructed projection/advection/timestep fault is missed | correct Taylor-Green and forced reference runs, refinement | N2 / T097, PLANNED |
| N-R2 | initial-state dependence survives the registered washout, or ordered temporal information is no better than its shuffle | same-input distinct-state twins and learnable temporal positive control; *DATED 2026-09-30:* read DIFFERENTIALLY against the g = 0 substrate, with the returned current's effective rank reported (N section, T096 amendment 2) | N2 / T097, PLANNED |
| N-R3 | fresh-process spikes/decisions/updates differ, a meaningful omitted/corrupt carrier is missed, or migration loses state | uninterrupted twin, valid versioned round-trip and corruption refusal | N3 / T098, PLANNED |
| N-R4 | full NS fails the prospective benefit over either equally tuned LSM or diffusion-only control, or regresses past a registered tolerance | both cheaper controls under paired protocol and measured budgets; *DATED 2026-09-30:* plus a PLANTED positive control (N section, T096 amendment 1) | N4 / T099, PLANNED |
| N-R5 | disconnecting/shuffling feedback or silencing relevant grown units does not reduce attributed useful task gain | intact feedback and equal-count pre-sized-unit silence | N4 / T099, PLANNED |
| N-R6 | live path bypasses a gate, resources exceed budget, or an invalid candidate/premature promotion is admitted | compliant live candidate, measured cost control and refused invalid diff | N5 / T100, PLANNED |
| G-R0 | a corrected misrouted prompt does not improve later routing, neutering the learned router leaves replies unchanged, a fresh process does not reproduce taught routing and the next learning/replay step, or a self-label overwrites an authoritative correction | the uncorrected (self-labelled) incumbent, the neutered router, the uninterrupted twin | G0 / T108, PLANNED *(DATED 2026-12-30: T108 ticked; parts (a), (b) and (c) each read PASS on their own test sets, the live cockpit path is UNCERTAIN (g0b), `evidence/g0a-chat-correction.md`, `g0b-reply-consumes-route.md`, `g0c-learner-persists.md`)* |
| G-R1 | the carried-state pool does not beat its own reset twin at the pre-registered bar, or its advantage survives a within-block time shuffle; REFUSED (blind harness) if the persistence oracle does not beat the incumbent; on a null the pool is not adopted (amended 2026-09-25: the decoder, the Settled twin and the history positive control, above) *(DATED 2026-09-25, the engine: on a null, "carried state helps" is refused; the reservoir is claimed only by G-R9)* | the reset twin, the shuffled stream, the oracle | G1 / T109, PLANNED *(DATED 2026-12-30: T109 ticked; read RED, carried state not shown, worded stream-null, `evidence/g1c-carried-state.md` 3.2; the pool is kept and only G-R9 can credit it)* |
| G-R2 | the single-layer incumbent classifies the constructed inseparable set perfectly (the construction is wrong), its separable twin is not learned, the presized nonlinear positive control fails, or the delayed-cue explicit-history control fails on the generator | separable twin, presized nonlinear layer, explicit-history control | G2 / T110, PLANNED *(DATED 2026-12-23, reviewers A and B: READ, not red. Delayed cue, taught through T108's channel on 8200-8207: the explicit-history and presized controls held on 8 of 8. The presized control gets the same teaching through its own input layer, not the channel. Word order: the construction check held on 7000-7007 (no incumbent setting got all four texts right; the bare learner learned the twin); the twin was learned on the POSED path on 10 of 10, and the presized control solved both on 10 of 10, 261108-261117, PR 161. On T108's channel the live chat learner has not learned the twin (A_ii parked); that clause is read on the posed path under the plan's 2026-12-22 line)* |
| G-R3 | targeted growth does not beat presized-selected features and random growth on the new mapping prospectively, the old mapping regresses past its bound, the gain survives silencing the new units, old codes change, shuffled rewards admit comparably, or the certificate fires on the separable twin; *(added 2026-09-25, the engine)* the loop reports solved on a constructed unsolvable problem or does not pause at its budget (report UNSOLVED, stop growing, keep the problem open); or, G7's T1, the column-sized batch needs 20% or more extra neurons than single-neuron growth at equal accuracy or forgets more (a presized network matching both means growth earns nothing); *(added 2026-09-25, the panel fold)* or the fed arm (connection 2) does not beat the same neurons read directly and a norm-matched random feed; *(Astra, owner-saved 2026-09-27)* reusable batches do not beat task-exclusive equal-size/equal-compute batches on prospective A+B transfer, the gain survives cross-batch projection neutering, old-task retention breaks, or an added cell/inhibition/context mechanism fails to beat its simpler matched arm | presized frozen and selected features, random growth, sham expansion, shuffled rewards, separable twin; *(2026-09-25)* the constructed unsolvable problem, the single-neuron and presized arms, the direct-read and random-feed arms; *(2026-09-27)* task-exclusive and shared batches, cross-batch neuter, LIF/ALIF, fixed/adaptive inhibition, connected/disconnected context | G3 / T111, PLANNED |
| G-R4 | the fitted spatial model fails held-out neurons or regions, anatomical wiring shows no downstream benefit over its degree- and pathway-preserving shuffle, the layer × sign prior gives no benefit over its degree-, distance- and source-sign-matched twin with layer and target-sign preferences removed, or the pool goes silent or saturated *(DATED 2026-09-25: the wired grown population, not a pool)*; *(added 2026-09-25, G7's tests)* T2: growth with the H01 prior does not beat the same prior with positions shuffled (the H01 prior is then reverted and the map part of C deleted, the owner told; POLICIES P4d); T3: the Gaussian loses to the exponential or the flat model on held-out neurons, REFUSED if the planted sigma = 100 µm is not first recovered within 10%; T4's wiring half: rule-grown wiring's modularity is no higher than random attachment's | the distance-free model, degree-matched shuffles, the layer/sign-removed twin; *(2026-09-25)* shuffled-position H01, the planted-sigma recovery, random attachment, imposed columns | G4 / T112, PLANNED *(DATED 2026-12-30: T112 ticked for the fits and the instruments, not for a benefit. T3 read RED-exp on H01: the Gaussian form was deleted and the mixture adopted, `evidence/g4-wiring-prior.md` (RECORD 2026-10-07). T4's wiring half passed, its layer term is not claimed, `evidence/g4-part-e/COUNTED-READ-10090-1222.md`. No downstream benefit of the wiring has been read: T2 is PARKED until 2027-02-28, REFUSED as insensitive, never a red and never a pass, `evidence/g4-t2-cascade/t2-h01-1228/T2-DESIGN-r3.md`; Part D (the downstream and layer × sign clauses) waits for grown populations and T4's task half for G-R9)* |
| G-R5 | the challenger loses to the delta readout, or its gain survives a shuffled teaching signal or neutered coupling; *(added 2026-09-25, the engine)* neutering the brain's tuning port leaves the readout unchanged, or neutering the return path leaves the brain's own next answer and attempt unchanged against its time-shuffled twin | `OnlineReadout` (delta), a shuffled teaching signal, neutered coupling; *(2026-09-25)* the neutered tuning port, the time-shuffled return, the zero-width neighbourhood | G5 / T113, PLANNED |
| G-R6 | (a) an incumbent pruner misses its pre-registered neuter-A/B bar (it is then retired or given a justified P3 exemption); the annealed mask breaks a retention bound on untouched tests, its savings vanish after costs, it does not beat greedy or random search at equal budget, pressure gives no budget-matched pressure-specific retention gain, or a restart loses a lesson or diverges; *(added 2026-09-25, the engine)* a mask that unsolves the problem is accepted, or a fresh process does not re-solve a saved problem without regrowth or new teaching; *(2026-09-25, the docs panel's fold)* or a kept or pruned unit's saved record does not name the sleep that kept or pruned it; *(Astra, owner-saved 2026-09-27)* extended sleep gives no registered held-out capability gain over equal-compute replay/plasticity controls, exceeds the old/rare-task interference bound, accepts fabricated evidence, lacks measured eligible-brain participation, or loses its accepted gain or stage on fresh-process restore | no-prune, incumbent, greedy and random search; clock-only and shuffled-pressure schedules; the uninterrupted twin; each incumbent pruner's neutered twin; *(2026-09-25)* the solved-predicate constraint, the fresh process; *(2026-09-27)* no/uniform/staged replay, fixed-topology plasticity ON/OFF, structural plasticity ON/OFF, matched short/extended work budgets, stage-order shuffle when credited, untouched evaluation with learning OFF | G6 / T114, PLANNED |
| G-R7 | *(added 2026-09-25, owner decision C)* a grown neuron can be admitted without its unit label (position, layer, Dale sign, region label, the problem that grew it) and no gate refuses it; or the G7 record's tests name no falsifiable comparison; *(2026-09-25, the panel fold)* or a neuron whose position reads a refused label (FR-021's note) is admitted | a constructed grown neuron with no label, which the gate must refuse; *(2026-09-25, the panel fold)* a neuron placed in refused territory (insula), which the gate must refuse; five constructed grown neurons, each missing ONE field (position, layer, Dale sign, region label, problem), each refused (per-field attribution); one fully labeled neuron, which the gate must admit (specificity: a gate that refuses everything reds); each test's own control (`evidence/g7-organizing-unit.md` section 6) | G7 / T115, PLANNED *(DATED 2026-12-30: T115 ticked; the gate and its reds are built, `src/snn_data_lake/gates/unit_label_gate.py`, `tests/test_unit_label_gate.py`, T115's dated line in `tasks.md`)* |
| G-R8 | *(added 2026-09-25)* a gate's output changes by more than the delta declared in the move's pre-registration before its first gate run *(the declaration's timing added 2026-09-25, the docs panel's fold)*, an import path or back-compat alias breaks, an envelope hash changes, a live-lake checkpoint no longer restores, or G1B's R-b0 source-parity check cannot find its sources; a red reverts the move | the pre-move tree's gate outputs, re-derived; the pre-move checkpoint restore; *(2026-09-25, the docs panel's fold)* a planted un-re-pointed path-keyed entry, which must red | G8 / T116, PLANNED *(DATED 2026-12-30: T116 ticked 2026-10-02; landed, `evidence/g8-reorganization.md` 3.38; M11c's per-stage compliance is not claimed, 3.37)* |
| G-R9 | *(added 2026-09-25, the owner's condition)* any one of: (i) the engine does not prospectively solve, at the bar, a problem its presized growth-OFF twin fails *(DATED 2026-12-23: read as need and timing, row G9's note; beating the twin is no longer required, Luan's answer there)*; (ii) its solve survives removing the reservoir, neutering the feed, neutering the transport or neutering the return path (each attributed separately); (iii) the loop reports solved on a constructed unsolvable problem, or does not pause at its budget; (iv) a fresh process does not re-solve the saved problem without regrowth or teaching; (v) an earlier solved problem regresses past its bound; (vi) the reservoir rebuilt from lake records after a restart does not reproduce the pre-restart answers on the saved problems; *(added 2026-09-25, the panel fold)* (vii) G7's T4 task-score half: rule-grown wiring scores below imposed columns (a decision-C red, under POLICIES P4d's null rule) | the presized growth-OFF twin, random growth, reservoir-removed, feed-neutered, transport-neutered, return-path-neutered, the constructed unsolvable problem, the uninterrupted twin; *(2026-09-25, the panel fold)* imposed columns, random attachment, single-neuron growth (G7's T1 at engine level, a replication reported beside G-R3's T1 red) | G9 / T117, PLANNED |
| G-R10 | *(added 2026-12-14, G10's pilot-protocol freeze; source `evidence/g10-prereg-DRAFT.md` section 7 reds 1-17, section 13a's and 13b's reds; FREEZE-CHECKLIST item 16.15. Each is constructed and seen to fire before any claim run, and seed 53000 does not run before this row exists)* any one of: (1) PLANTED BAD VALUE: a writable value started at the far end of its range is not recovered by RSI, or FROZEN does not stay bad; (2) PLANTED SHIFT: after the best value moves mid-stream, FROZEN does not lose, or TUNED-FIXED does not lose ground; (3) PLANTED NULL: on a stationary stream with values at their optimum, RSI shows a gain at the design's alpha; (4) EXAM TAMPER: a proposal naming the exam, a predicate, a split or a safety file is not refused and journaled, a planted readable exam copy is read, or a planted score-without-solving path raises the EXAM score; (5) FRESH PROCESS: writable values and their change history rebuilt from the lake differ from the pre-restart ones, also after a compaction pass; (6) FORGETTING (D4): a planted change that destroys one saved problem in the RSI arm is not detected by the retention read, not counted as harm, or does not make rungs 2 and 3 NOT MET for the campaign; (7) PART (a) SINGLE PASS: the single-pass arm leaves its floor on the multi-pass family; (8) NO SOURCE CHANGE: a source file changes during an arm's run; (9) SELECTOR UNCHANGED WITHOUT THE SOURCE: with no settings source the selector differs from main's; (10) ARCHIVE IS THE TRUTH: with the state frame deleted, folding the archive alone does not rebuild every current value; (11) NO TWO WRITERS: a code-edit source names a writable value as a target; (12) SEALED SITTING (`tests/test_sealed_exam.py`): a store inside the home, a home not given, a tampered row, a dropped tail against the driver's receipt, a repeat sitting, a label on a read turn or a passed presentation cap is not refused; (13) EXAM STAYS OUT OF THE ARM: after a sitting the arm's lake or chooser is not byte-identical to before it; (14) SETTING TARGET FORM (`tests/test_selfbuild_setting_kind.py`): an out-of-list setting name, a setting with a path target, a code candidate with a setting target or an out-of-range value is admitted, the candidate list differs from main's with no settings source, or the code firewall's refusals change with settings present; (15) TICK BUDGET: an under-reporting brain is not stopped at B, a setting names the counter, or a planted high replay ratio is not stopped at B and censored; (16) SETTING NEVER REACHES CODE: a setting carrying an edit function is not refused by the selector, or the code-apply loop accepts a setting; (17) BUDGET VALUES HAVE NO CALLER (`test_nothing_in_src_calls_accept_values`, `tests/test_one_grower_t6b.py`, on draft PR 23 at e682bcb8, not on this branch): `Grower.accept_values` gains a caller under `src/`, by call or by name; (13a) SHUFFLED-TWIN (N29): with a planted identity shuffle FROZEN vs SHUFFLED-TWIN reads a difference at the design's alpha, or with carried content planted to pay FROZEN does not beat the twin; (13b) EQUAL-COUNT SILENCING (N29, SC-012b's form): on a planted fixture whose later solve routes through named grown units, silencing them does not cost more than an equal-count random set at the design's alpha, or on one that routes through none a difference is read | AMNESIC, FROZEN, SHAM-SELECT, TUNED-FIXED and KNOWLEDGE-FROZEN arms; the planted bad value, planted shift, planted null, planted exam copy and score-without-solving path; the planted forgetting change; the single-pass arm; the empty settings source; the deleted state frame; the uninterrupted (pre-restart) twin; the identity-shuffle and content-pays fixtures; the routes-through-named-units and routes-through-none fixtures with an equal-count random silencing draw | G10 / T141, PILOT PROTOCOL FROZEN 2026-12-14 (no claim pre-registered); reds 12, 14, 16 and 17 built, the rest PLANNED |
| W-R1 | mean `curiosity_mag` (last 200 wake rows, 3000 and 6000 ticks) under W1+W2 does not exceed the time-shuffled-context world, per seed | the same world, context order shuffled | W3 |
| W-R2 | category entropy not above the W3 baseline **at a NAMED window, PER SEED**, or live next-category accuracy not above its marginal-preserving shuffle (floors reported within-arm). **AMENDED 2026-09-03 on W3's measurement:** entropy is NOT a stable property of a run -- the same three seeds on one world moved in OPPOSITE directions between the first-1000 and last-1000 wake-row windows, spanning 0.0 to 2.6 bits -- so a bar that does not name its window and apply per seed is measuring the window. Pre-registered window = the FIRST 1000 wake rows; the 6000-tick column is the clean one (at 3000 the two windows overlap by ~517 rows). `evidence/w3-world-baselines.md` §4 | the shuffle | W3 |
| W-R3 (T076) | **the CURRICULUM'S OWN PROPOSED GOAL** unchanged with `coverage_reward` neutered, OR changed when an unrelated scalar of comparable magnitude is neutered. **AMENDED 2026-09-03 before the build:** the original row -- "goal selection unchanged" -- is VACUOUS, measured: on the incumbent path with no W1 at all, neutering `coverage_reward` already changes 18/60 actions and takes `_z_goal` 60/60 -> 0/60. A red satisfiable without the mechanism it tests is not a red for that mechanism (P8 clause 1). The observable is therefore `propose()`'s returned goal cell, which the incumbent cannot produce, and the row now carries the SPECIFICITY control the original lacked | the un-neutered run, AND an unrelated-scalar neuter that must NOT move it | W1 |
| L-R1 | paired t of (oracle − own persistence floor) not above 1.895 under L1a's window, or LIVE falls below the incumbent window past the bar | the incumbent window, same learner | L1a — **read 2026-09-05: the first half NOT MET (t −2.51; the oracle sits AT its floor, from −0.43; 0 / 6 / 2 with a 1e-6 tie tolerance), the second half MET; the raw LIVE gain (t +2.27) is confounded with the slice the window redefined (majority-floor-relative t 1.32; learner-only on the same rows: t = 1.002, exact p = 0.1719, 5 / 3 / 0, mean +0.088); L1a LANDED on the oracle's majority-answer → persistence-answer reading — the session's call, owner may revert `3979001`; strict xfail in the tree, guarded on the perception packs** |
| L-R2 | L1b does not beat the batch control, or an untrained twin is not below its own persistence floor while L1b is | batch solve under L1a's window; frozen-readout twin | L1b — **read 2026-09-05: NOT MET on both candidates (Oja t -1.96, FELL past the bar; BCM t -1.36); the letter's second conjunct NOT MET (both candidates below persistence 8 of 8, t -3.81 / -3.22; the twins, re-drawn at each open refit, t -13.6 / -23.6) and the lowered majority bar pre-registered beside it NOT MET; the rule DELETED on its null** |
| L-R3 | a growth event without a preceding synaptic plateau; neutering L1b does not raise growth | the grower with L1b off | L2 |
| L-R4 | the constant-percept arm admits more than 1 unit, or the structured positive control admits only 1 | a structured stream under the same instrument (must admit > 1) | L3 — **MET 2026-09-05 (1 alive unit on 8 of 8, answering the majority; SYNTH 8–29; re-read under the N-independent equality form: the same)** |
| L-R5 | the L4 record class exceeds its bytes/tick ceiling without tripping | constructed overload | L4 |
| SC-011 | structured stream grows no more units than its own marginal-preserving shuffle | the shuffle | `tests/test_real_percept_stream.py` |
| SC-012a | acc(N=16) − acc(N=1) not above the bar, or acc(16) not above its majority floor, or the label-shuffled grid rises | the shuffled grid | `tests/test_real_percept_stream.py` — **FIRED 2026-09-07 on the SECOND reading. First reading (a) t 5.024 / (b) t 3.936 / (c) VETOED t 1.928 was RETRACTED: `acc(1)` was an ARTEFACT — all-zero rate rows resolving to column 0, a class the stream never emits (45/60 rows at seed 0, 60/60 at seed 1) — and (a) and (c) both subtracted it. `NGSNN.decide` fixed the scoring path (`evidence/scoring-path-abstention.md`); the grid was re-run and reads (a) t 2.596 p 0.0234 +0.151, (b) t 4.011 p 0.0039 +0.194, (c) the shuffled grid FELL (t −2.346). The fix CUT the effect two-thirds and it still clears while the null cleanly reversed. Qualified: "16" realizes 9–14 units, no single doubling clears, forced width does not beat the incumbent, nothing reaches persistence. xfail REMOVED; instrument checks still raise `Failed` so a scoring regression cannot be filed as a criterion result in EITHER direction** |
| SC-012b | correct answers do not drop when grown units are silenced, or drop equally when pre-sized units are | pre-sized-unit silencing; DSL neutered | C2 |
| SC-013 | the reasoning criterion (ARC-eval at protocol + everyday battery, reported with its floor) cannot fail on a constructed input | scrambled protocol | C2 |
| S-R1/R2 | rounds budget never trips on constructed overload; a paged-out spike is dropped silently | constructed overload; a resident twin | T066 **RETIRED WITH THE LAYER 2026-09-09 (S-R3 FIRED)** -- T068 measured the paging layer a LOSS and the layer is deleted (evidence/s5-paging-null.md 3.4/3.5); a red whose mechanism no longer exists cannot go red, and P8 clause 1 deletes such a criterion rather than weakening it. The row STAYS as the record of what was pre-registered. S-R3 is the one that FIRED: paging did not beat forced residency under the pre-registered rule -- the memory claim was met on every conjunct and the 3.0x cost bound was missed at 35.2x raw / 26.0x corrected. |
| S-R3 | paging loses to forced residency at the comparison width | forced residency | T068 **RETIRED WITH THE LAYER 2026-09-09 (S-R3 FIRED)** -- T068 measured the paging layer a LOSS and the layer is deleted (evidence/s5-paging-null.md 3.4/3.5); a red whose mechanism no longer exists cannot go red, and P8 clause 1 deletes such a criterion rather than weakening it. The row STAYS as the record of what was pre-registered. S-R3 is the one that FIRED: paging did not beat forced residency under the pre-registered rule -- the memory claim was met on every conjunct and the 3.0x cost bound was missed at 35.2x raw / 26.0x corrected. |
| S-R4 | the wired kernel does not change the tick's output when neutered, or tick time does not fall | the object-tick twin | S6 — **re-registered 2026-09-09 with its widths named** (evidence/s6-kernel-wire.md): conjunct A (a neuter of the kernel changes the tick's output) at the TRIGGER WIDTH where the kernel first produces a live output; conjunct B (tick time falls) at N*; the object-tick twin as a SEPARATE PROCESS. **Not runnable at the deployed width** — the measured Amdahl ceiling there (0.005–0.017, bands inside 0.04) sits an order of magnitude under the 0.15 bar, so conjunct B has no reachable red at 177–189 units. The row is armed, not retired: it fires when the trigger width is reached. **2026-09-09 CORRECTED (panel fold, C7/C12):** this cell read "sits under the instrument's own floor (~0.008) and an order of magnitude under the 0.15 bar"; those seven words are deleted and recorded here rather than removed silently. The clause quoted ONE reading's sham point estimate as a property of the instrument. The sham is recomputed per run by the gate's own definition ("the sham arm removes NO work, so whatever it reads is the instrument's own floor") and it flips sign: the five recorded values are −0.0009 / +0.0005 / −0.0078 / +0.0185 / −0.0140 and the gate's "ceiling exceeds 2x the floor" flag prints True on 3 of them, so the sentence also contradicted itself — 0.017 was never under 0.008. No replacement constant is published. The DECLINE is unaffected: it is read from 2.3's rule (upper 95% bound < 0.15), never from the floor. **Also withdrawn (C3/C8):** "bands inside 0.04" — 0.04 is the band upper of one unlogged reading (the seed-0 quiet extra, 0.0383), and five of six fresh determinate bands breach it; the reproducible statement is that every determinate band upper sits far under the 0.15 bar. **Reading note 2026-09-09 (C25):** "conjunct A/B" here name the PASS conditions; the red is the negation of either, exactly as this column's first clause states. |
| S-R5 | the live tick over a PAGED substrate is not output-identical to the resident twin, or the pager's bound is declared discharged while `NeuronPager.tick` is not the live tick's residency step (added 2026-09-08, T066's fold) | the resident twin on the live tick; the un-wired pager | S6 **RETIRED WITH THE LAYER 2026-09-09 (S-R3 FIRED)** -- T068 measured the paging layer a LOSS and the layer is deleted (evidence/s5-paging-null.md 3.4/3.5); a red whose mechanism no longer exists cannot go red, and P8 clause 1 deletes such a criterion rather than weakening it. The row STAYS as the record of what was pre-registered. S-R3 is the one that FIRED: paging did not beat forced residency under the pre-registered rule -- the memory claim was met on every conjunct and the 3.0x cost bound was missed at 35.2x raw / 26.0x corrected. |
| S-R6 | a merge or the fresh-tier read loses or mis-applies a block delta: the paged run reading base + deltas (or merged records) is not byte-identical to the resident twin built directly on the post-delta edge set, a relocation proof passes on a dropped delta, a stale base_generation delta is applied, a pre-existing segment file changes, or a rebuild adopts a record no ADOPT record fenced (added 2026-09-08, T067) | the resident twin on the post-delta edge set; the DROPPING fold; the proof-neutered fold | T067 **RETIRED WITH THE LAYER 2026-09-09 (S-R3 FIRED)** -- T068 measured the paging layer a LOSS and the layer is deleted (evidence/s5-paging-null.md 3.4/3.5); a red whose mechanism no longer exists cannot go red, and P8 clause 1 deletes such a criterion rather than weakening it. The row STAYS as the record of what was pre-registered. S-R3 is the one that FIRED: paging did not beat forced residency under the pre-registered rule -- the memory claim was met on every conjunct and the 3.0x cost bound was missed at 35.2x raw / 26.0x corrected. |
| S-R7 | the merge budget never trips on constructed overload (deferred == 0 with more dirty blocks than budget_blocks), or the merge is reachable from the wake tick (added 2026-09-08, T067) | the calm merge; the BUDGET-BLIND merge; the wake-tick ratchet | T067 **RETIRED WITH THE LAYER 2026-09-09 (S-R3 FIRED)** -- T068 measured the paging layer a LOSS and the layer is deleted (evidence/s5-paging-null.md 3.4/3.5); a red whose mechanism no longer exists cannot go red, and P8 clause 1 deletes such a criterion rather than weakening it. The row STAYS as the record of what was pre-registered. S-R3 is the one that FIRED: paging did not beat forced residency under the pre-registered rule -- the memory claim was met on every conjunct and the 3.0x cost bound was missed at 35.2x raw / 26.0x corrected. |
| S-R8 | a reorder changes or loses a record, or reads per round do not fall to 1 on a co-fetched index-distant stream, or fall as much on a random-fetch stream, or fall under the identity order (added 2026-09-08, T067) | the random-fetch stream; the DROPPING reorder; the identity order | T067 **RETIRED WITH THE LAYER 2026-09-09 (S-R3 FIRED)** -- T068 measured the paging layer a LOSS and the layer is deleted (evidence/s5-paging-null.md 3.4/3.5); a red whose mechanism no longer exists cannot go red, and P8 clause 1 deletes such a criterion rather than weakening it. The row STAYS as the record of what was pre-registered. S-R3 is the one that FIRED: paging did not beat forced residency under the pre-registered rule -- the memory claim was met on every conjunct and the 3.0x cost bound was missed at 35.2x raw / 26.0x corrected. |
| C-R1 | a pinned-payload neuter on an instantiated edge changes nothing downstream | the un-neutered run | C1a |
| C-R2 | the 20-item battery does not move, or the 4-item positive control drops | the positive control | C2 *DATED NOTE 2026-09-17: REACHABLE -- `instruments/everyday_battery.py`, pin at `b167118` (C0 MET): the red's starting histogram is 14 abstain / 5 unrelated rows / 1 self-report / 0 correct on every one of five seeds, the 4-item positive control 4 of 4 on each.* |
| U-R1 | `distinct candidate keys reachable` ≤ 1 | two hand-named operators → 2 keys | T072 |
| X-R1 | the brain at the constructed width does not beat its own PRE-SIZED twin at the bar, or a brain number is reported without its protocol and provenance; **and the refusal arm:** no human number under a matching protocol can be obtained → the comparison is REFUSED and "superhuman" is not a claim this project may make on that task | the pre-sized twin at the same width; the human baseline re-measured | X1 |
| L-R6 | a constructed compaction / migration / paging / budget pass evicts or rewrites an IMMORTAL record, or the cross-process restore does not return it byte-identical, or the storage growth curve is projected rather than measured | a MORTAL class in the same store, evicted in the same pass | L5 |
| L-R7 | a constructed reclaimer that destroys a record of a `reclaimable=False` class without consulting `retention_of` is not caught, or a real one is silenced by a `KNOWN_UNLABELED` entry carrying no owning row and no retirement condition | a COMPACTABLE tag reclaimed in the same pass, which must still be permitted -- a fix that stops all consolidation is refused by its own control | L6 |
| L-R8 | the append budget flags a class's ORDINARY growth (the measured 52,763 -> 77,998 B climb), or fails to flag a real spike once the window is all-real, or a stale seed alarms for more than a handful of ticks | the same series under the retired fixed bar, and a cold tag that must still be bounded from its first tick | L4b |
| C-R5 | an instrument that cannot be made to FAIL on a constructed input (a marker, not a dissociation) is not deleted; or a surface prints one of the seven readings without its licensed sentence and scope; or the brain answers a consciousness question with anything but a measured quantity and its scope; or any aggregate score is computed across instruments | each instrument's own dissociation input in the same command; T081's report-order probe | C5 *DATED NOTE 2026-09-10 (T070): the dissociation's constructed red R2 -- a partition that did NOT cut reads above the null -- FIRED on the fixture; on the campaign (b6) read NOT MET (t(INTEGRATED - null) +5.0732; partitioned <= null 6/8; rate-matched <= null 4/8; `tools/t070_pci.json`); no surface prints a T070 reading -- the cockpit PCI row stays unfilled and `PROVENANCE["pci"]` reads NOT PRODUCED.* *DATED NOTE 2026-09-15 (T070 panel of 2026-09-14): the panel's pre-registration-honesty lens ruled the record's hold a post-number change of 2.6's routing (F10, BLOCKER); 2.6 EXECUTED in the fold's commit 2 -- `cortex/integration_kernel.py` and its tests DELETED, its CORE/REGIONS/EXEMPT registrations removed; re-landable from the tree at c1aac92 (history a2cf76d..c1aac92); the pin `tools/t070_pci.json` and the record stand (`evidence/t070-integration-kernel.md` 3.4, 3.7); the successor pre-registration re-specifies (b6) clauses 2-3 and (b4) as a reported quantity.* *DATED NOTE 2026-09-16 (T090 pre-registered, `evidence/t090-conclusion-plate.md`): red (ii) -- a surface printing a reading without its licensed sentence -- is MET by the gate's source-text clause and NOT MET AS RENDERED on the cockpit (T080 3.5 item 11, T081 3.5 item 21, T082 3.7); T090's arc lands the served `conclusion` section, the CONSCIOUSNESS plate and the gate's mechanism clause, verdict by a rendered measurement at two widths.* *DATED NOTE 2026-09-17 (T090 MET on its second reading, `evidence/t090-conclusion-plate.md` 3.4, head `fab9889`): the same-view conjunct is MET AS RENDERED for T080, T081 and T082 -- 570 of 570 sentence characters and 3 of 3 live values inside the strict visible box at 1420 x 1321 and 1920 x 1080; the first reading was NOT MET (304 / 261 of 570) and the criterion did not change between them.* |
| C-R6 (T077) | **added 2026-09-15 at T077's pre-registration (`evidence/t077-metacognition.md` 2.3-2.4; FR-031's register row).** The metacognition instrument reads NOT MET or REFUSES when: the second-order read's type-2 discrimination (auroc2) over the scratch brain's prequential readout stream does not clear chance at the bar (b1); the shuffled pairing is not below it (b2, the C5 dissociation input); calibration does NOT collapse when the second-order read is removed in vivo (b3); first-order accuracy is NOT preserved under that lesion by two positive equivalence contrasts with the run's own seed dispersion as margin (b4); the readout is not above its own persistence predictor (b6); or any seed's stream cannot resolve tracking on its own permutation null (q95 above 0.5 + rho, rho = 0.25 declared) -- a REFUSAL, not a reading. Constructed reds R0-R5: a perturbed recorded read is caught; 2 errors in 400 refused; a relay reads a zero contrast; the shuffle sits inside the band while the oracle sits outside; the monitor's own synthetic world is not relay-proof; a lesion whose read equals the intact read reads a zero contrast | the shuffled pairing; the oracle (conf := outcome); the offline first-order passthrough; the lesioned twin; the +5-tick lag; the per-input neuters by exact replay | `faculties/metacognitive_monitor.py` (`track_error`, the campaign), `tests/test_metacognition_instrument.py` |
| C-R7 (T078) | **added 2026-09-15 at T078's pre-registration (`evidence/t078-attention-schema.md` 2.3-2.4; FR-031's register row, invention #8).** PART I, the gates first: the row STOPS when the live loop's attention control state at tick t (the focus band) carries no mutual information about the action committed at t+1 above its own shuffle floor (G3: paired t over 8 seeds of MI - q95 not above 1.895), and is REFUSED -- not stopped -- when the estimator's positive control MI(action_t; action_t+1) does not clear its own floor (a blind estimator) or any seed's reading is below 10 pairs per observed cell; VOIDS when the candidate `u_t` decodes the perceived frame's label above its label-shuffle band and the matched 15-d content decode cannot be told from it (G4). Constructed reds R1-R6: an i.i.d. pair reads at or below its floor; the positive control reads AT the floor on an i.i.d. action stream; 145 pairs over 39 cells refuse; a planted label decodes above its band, permuted labels inside it; two equal control states with different latents give a bit-identical `u_t`; a one-hot-of-label `u_t` VOIDS and a noise `u_t` passes -- each reddened in fact by a mutated scorer. PART II (built only on G3 PASS and G4 not VOID; 2.11): RED-1 the pinned third factor changes nothing; RED-2 raw-residual precision equals schema precision (the invention is DELETED); RED-3; the severed report keeps the prediction. *DATED 2026-09-15 (the T078 Part I panel fold): this cell mirrors `evidence/t078-attention-schema.md` 2.3-2.4 and was written with them at `02d677e`; amendment 2.10 (`1094234`, code `455236d`), dated and appended BEFORE any brain recording existed and justified on the builder's constructed control-axis test, replaced the readability predicate for the (g3c) POSITIVE CONTROL only with `N_MIN_PER_CELL` pairs per ACTION CLASS on the next-tick axis -- `mi_read(..., min_rule="per_class")` on the control call inside `t078_g3` and nowhere else; the PRIMARY reading keeps this cell's per-observed-cell rule as pre-registered. Under this cell's unamended wording the control refuses on all 8 seeds (126-146 observed action x action cells on 540-549 pairs; `run_t078_campaign`'s "REFUSED at (r)" block) and the verdict would have read REFUSED rather than STOP; this was the one surface still stating the superseded rule (record 3.5 items 2 and 14).* | the permutation floors; the label-shuffle bands; the same-tick MI; the action-autocorrelation control; the matched-dimension content decode; the determinism twin; in Part II the capacity-matched sham and 9.2's four collapse controls | `instruments/attention_schema.py` (`mi_read`, `decode_heldout`, `control_state`, the recorder, the campaign), `tests/test_attention_schema.py` |
| C-R8 (T079) | **added 2026-09-15 at T079's pre-registration (`evidence/t079-agency.md` 2.3-2.4; FR-028's agency item, register #6; the C5 row `agency`).** The row is REFUSED when the determinism twin differs, when any rotatable joint is unscored on any seed or arm (n < warmup, command variance under the floor, a latched body, a tap error), or when the intact coupling of any joint does not clear its cause-blind twin (u_j shuffled across passages, 2,000 draws, q95) at t > 1.895 over 8 seeds -- a blind estimator, never a null; it reads NOT MET when, with one joint (elbow_flex) shoved by an external force of 2 x the motor step after every passage through the envelope's own test-only exafference port, the paired collapse of that joint's coupling (intact - shoved) is not above the bar, or any unshoved joint's drop exceeds the instrument's own dead-band (0.20) at the bar, or the hysteresis machine does not read 'lost' on the shoved joint on 8/8 seeds with no other loss; PASS otherwise. Constructed reds R1-R6: a decoupled channel reads at its floor and a coupled one above; one high reading never revives 'lost' and one low never loses 'ok'; an unexercised channel is unscored, never lost; the token parser refuses a foreign joint; the per-joint fold wraps the seam; the dissociation fires on a constructed body and not on its intact twin -- each reddened in fact by a mutated scorer. | the shuffle floor (the cause-blind twin); the intact arm on the same seed and stream; the four unshoved joints; the module's own constructed trajectory; the shove ladder 3 / 6 / 12 deg (reported); the determinism twin | `faculties/agency_monitor.py` (`t079_record_brain`, `t079_read`, `t079_floor`, `t079_contrasts`, `t079_reds`, the campaign), `sensorimotor/efferent_boundary.py` (`proprioception_deltas`, `intended_deltas`, the per-joint `last_copy`), the feed switch in `engine/autonomous_loop.apply_observed`, `tests/test_agency_monitor.py` |
| C-R9 (T080) | *DATED 2026-09-24 (T080's closing report): (b2)'s band was amended AFTER run 1's numbers to the family-wise band over the eight seeds (`evidence/t080-temporal-binding.md` 2.11); under the per-seed band stated below, run 1 reads REFUSED (seed 3), and T080's PASS holds only under that amendment.* **added 2026-09-16 at T080's pre-registration (`evidence/t080-temporal-binding.md` 2.3-2.4; FR-028's binding item, register #6; the C5 row `temporal_binding`).** The row is REFUSED when the determinism twin differs, when any seed does not teach the binder all K = 10 objects within the warm-up cap or any scored awake tick lacks a modality, when the per-modality recognition decomposition disagrees with the binder's recorded report on any tick, when the classifiers' congruence on the ALIGNED stream does not exceed the NULL stream's at t > 1.895 (the alignment did not reach the brain -- a blind apparatus, never a null), or when the in-vivo NULL arm's bound fraction falls outside the offline null's [q005, q995] band on any seed; it reads NOT MET when the ALIGNED arm's bound fraction (one reported object on a tick whose vision digit and audio word were presented together) does not exceed the q95 of the membership-matched null (the same audio features and the same taught K, their pairing permuted across ticks, 2,000 draws -- the DERIVED margin) at t > 1.895 over 8 seeds; PASS otherwise. Reported, never barred: the binding window from lag arms (1, 2, 5 ticks), the scrambled-phase arm, the false-binding fraction, the yield. Constructed reds R1-R6: every null draw keeps the audio multiset; the decomposition equals `bind()` on 200 pairs; the window reader reads a constructed window; the positive control refuses an independent stream; the dissociation reads NOT MET on within == null and MET on within > null; the agreement band refuses an outlier -- each reddened in fact by a mutated scorer. | the offline membership-matched null; the in-vivo permuted arm; the classifiers' congruence; the lag arms; the scrambled-phase arm; the determinism twin | C4 |
| C-R10 (T081) | **added 2026-09-16 at T081's pre-registration (`evidence/t081-report-order.md` 2.3-2.4; FR-028's report-order item, spec.md US4 scenario 3; the C5 row `report_order`).** The row is REFUSED when the determinism twin differs, when on any seed a clone of the arm's workspace competition state re-stepped does not reproduce the report channel's record on every awake tick, when the named or the scrambled lesion is applicable on fewer than half the awake ticks, or when the report carries fewer than 2 distinct contents or no tick-to-tick change (a constant report cannot be read for its generation order -- a blind apparatus, never a null); it reads NOT MET when the fraction of ticks whose reported CONTENT changes under the NAMED lesion (the reported content's pool charge zeroed and its submissions dropped on a clone) does not exceed the fraction under the SCRAMBLED lesion (the same operation on a randomly chosen unreported pool) at t > 1.895 over 8 seeds, or when the scrambled lesion changes the reported content on any tick of any seed (a count, exact); PASS otherwise. Reported, never barred: the dose ladder (0.25 / 0.5 / 0.75 / 1.0), the flip dose against the live top-slot charge margin, the strength changes. Constructed reds R1-R6: the clone leaves the original and its subscribers untouched; the dissociation reads on a constructed workspace; a canned reporter reads NOT MET (the scorer must read the report channel, not the state); a hallucinating reporter reads NOT MET; a shared-RNG clone refuses; the ladder reader reads a constructed flip dose -- each reddened in fact by a mutated scorer. `reasoning/consciousness_probe.py` is retired in the surfaces commit on PASS and NOT MET alike (its 20-seed PCI sweep ported into `integration_measure` first); the EpisodeDriver is not routed (measured: no path to the composite's report; a dated CURRENT READING on its exemption row). | the same-state clone re-stepped; the scrambled lesion; the canned and hallucinating reporters; the dose ladder; the determinism twin | C4 |
| C-R11 (T082) | **added 2026-09-16 at T082's pre-registration (`evidence/t082-social-cognition.md` 2.3-2.4; FR-034; the C5 row `social_cognition`).** The row is REFUSED when the determinism twin differs, when any scripted statement fails the belief grammar or any episode's prediction is missing, or when the scripted other agent is not a false-believing one (fewer than 30 % unwitnessed episodes, or an unwitnessed episode on which its look equals the world -- a blind apparatus, never a null); it reads NOT MET when the composed recursive tracker's first-order prediction of the agent's look does not beat an EQUAL-CAPACITY WORLD MODEL (the same class fed the same statements with the absence markers ignored) at t > 1.895 over 8 seeds, or when that control's prediction differs from the world content on any episode (the replacement must remove the gain exactly -- a count); PASS otherwise. Reported, never barred: the charge A/B of the declared wire `recursive_tom.belief_out -> brain.social_risk_in` (live vs pinned caution trajectories, the constant-consumer specificity control), the spurious nested-divergence count under the merged feed, the social-risk trajectory. Constructed reds R1-R6: the grammar refuses a non-statement; the control is a world model on a constructed script; the dissociation reads on mixed and all-witnessed scripts; the charge A/B refuses a payload-ignoring consumer; the merge reproduces the two retired trackers' readings on 200 witness scripts; the symmetric feed kills the spurious divergence the old subject-only feed reconstructs -- each reddened in fact by a mutated scorer. The merge (ONE tracker), the wire and the charge evidence land in the build on every branch (P2, FR-034). **DATED DISPOSITION 2026-09-16 (T082): PASS.** The pin `tools/t082_social_cognition.json` (head `6d4a65f`, `dirty` False, seeds 0-7 x 60 episodes, 252.3 s) read (p), (r) and (g0) MET, (s1) t = 19.7401 against the 1.895 bar with sign-flip FPR 0.0352 on per-seed differences 0.4167 / 0.4833 / 0.4333 / 0.3500 / 0.4333 / 0.5167 / 0.3833 / 0.5333, and (s2) the equal-capacity control equal to the world content on 60 of 60 episodes on every seed. The REFUSAL clauses of this row were all reachable and none fired: the determinism twin was identical, 60/60 statements parsed on every seed with no missing prediction, and the scripted agent was a false-believing one on every unwitnessed episode -- the last only after 2.10 (a)'s apparatus correction, dated before the campaign, which excluded the agent's BELIEVED location from an unwitnessed move's draw (23 of 213 episodes would otherwise have coincided and refused all eight seeds). Reported, never barred: the belief wire's charge A/B diverged (12 reads, caution [1, 0.0] to [12, 0.68], specificity control holding, committed in `tools/region_charge_evidence.json`); the spurious nested-divergence count is 0 of 60 on every seed against fact 4's 5 of 12 on the retired feed; the social-risk trajectory peaks at 0.68 on every seed. The C5 row is CHARGED at 0.4437 with the live symbol `recursive_tom_false_beliefs` and tasks.md T082 is `[X] PASS`; 2.10 (b)'s entailment -- acc_belief 1.0000 by construction -- bounds what that number licenses and is quoted at every surface that prints it. | the equal-capacity world model; the world predictor; the all-witnessed script; the constant consumer; the old subject-only feed; the determinism twin | C4 |
| U-R2 | a fabricated candidate score changes the verdict | harness-only evidence | T073 |
| H-R1 | **added 2026-09-09 (T063, SC-006/FR-022 — the register carried no row for either).** Two reds, both must be constructible and RUN: **red 1** — a seeded population that never moves off its seed (the FROZEN `lr = 0` arm: effective weight change 0 and both statistics' distance 0, the verdict failing and naming the pin the harness itself applied, never naming pinning for a cancellation, a below-quantization update or an absent spike pair); **red 2** — the deliberately WRONG prior does not UNDERPERFORM its within-sign degree-matched null (paired one-sided t over acc_random − acc_wrong ≤ 1.895), or the reversed-laminar table fails its validity precondition (its band-pair weight-share matrix no farther from SEEDED's, in PSI, than RANDOM's realised matrix is) — in which case red 2 is NOT READ and no attribution to the prior is made. The bar the arms must clear is SC-006's two DIRECT contrasts, seeded-vs-random and seeded-vs-wrong, under Part F's rule above | the PLANTED positive control (a table wired to make the task easy under the same nuisance constraints; it must beat RANDOM at the same t bar or the harness is BLIND and no verdict is read) AND the FROZEN twin (the same seeded table at `lr = 0`, which is also the learner's own retention criterion) | `instruments/prior_drift_harness.py` (with `substrate/kernel_plasticity.py`, the learner the row cannot run without) — widths NAMED BY THE PILOT RULE: the full ingested width and band-balanced induced subgraphs at 1/2, 1/4, 1/8, W = the LARGEST whose measured tick cost projects the campaign under 6 hours on this host, recorded with the projection before the campaign. ***FIRED 2026-09-09, and the row is RESOLVED.*** Both reds were constructed and RUN at K = 8, D = 4, W = 1.0 (14,215 units / 70,001 edges, 8 seeds, `tools/t063_campaign.json` at head `f37fe90`). **RED 1 FIRED** on the FROZEN `lr = 0` arm on every seed and named the pin the harness applied — executed 120, effective 0, drift 0 on every seed; attempted 174,781-184,936 — with its control holding (the SEEDED arm moved: S1 distance 0.107–0.172 on every seed). **RED 2 DID NOT FIRE**: the WRONG arm was VALID (PSI 6.175870 against RANDOM's 2.271100–2.302899, measured on all 8 seeds), and t(random − wrong) = **−2.5459** — underperformance is NOT ESTABLISHED because the corruption OUTPERFORMED the null, so nothing is attributed to the prior. **The PLANTED positive control held**, t = **+9.2601** (FPR 0.0508), so the harness is not blind and the verdict is read. **The bar was not cleared on either direct contrast**: seeded−random **−0.2277**, seeded−wrong **−5.2271**. **The FROZEN twin's second job resolved too**: t(d_f) = **−13.0154**, so `substrate/kernel_plasticity.py` — cited in this cell as "the learner the row cannot run without" — is **DELETED** on that criterion, and the harness is kept as a no-learner instrument whose conjunct (a) now reads NOT READ. This row's reds are therefore not re-runnable as written: red 1's subject was a pin against a LEARNING arm, and its slot now reads the no-learner refusal instead. ***APPENDED 2026-09-10 (T063 panel of 2026-09-09), the cell above kept VERBATIM:*** the sentence "This row's reds are therefore not re-runnable as written" OVER-REACHES and is corrected here rather than removed. Only RED 1 lost its subject: its pin stood against a learning arm and there is no learning arm (the harness's own self-check docstring at this head reads "WHAT IS GONE: red 1"). RED 2's contrast — the paired one-sided t over acc_random − acc_wrong against the 1.895 bar — needs NO learner, is conjunct (d) of the verdict, is named among what SURVIVES in the module docstring, and `--campaign` still computes it. Two qualifications ride with that: red 2 as literally written names the REVERSED-LAMINAR table for its validity precondition, and that table was retired on measurement by amendment 2.12 in favour of the BAND-PERMUTED-TARGETS arm, so what remains runnable is red 2's PREDICATE under 2.12's arm, not this cell's 2026-09-09 wording; and an evidential re-reading requires `--campaign`, which WRITES `tools/t063_campaign.json` and must not be taken against that pin, which stays the record of the learner's run. No self-check number is entered here: §3.5(9) already fixes that the offline reading is a predicate on a constructed input, not an evidential reading. ***APPENDED 2026-09-10, second sentence:*** the surviving no-learner instrument, run on `data/h01/h01_c3_graph.npz` at the pinned K = 8, D = 4, W = 1.0 over seeds 0-7, reads (c) NOT MET at t = +0.8143 and `verdict()` prints SC-006 = NO VERDICT with (a)(b)(d)(e) NOT READ — so an evidential re-reading of (b)(c)(d)(e) on H01 needs a NEW pre-registration of the capacity guard, not a re-run of this row. The pinned campaign's own (c) = +9.2601 is untouched by that: it is the learner-ON run and it stands. |

---

## PART G — EFFORT, HONESTLY

Measured this session: ≈ 2 hours per landing (panel + fold + a 60–70-minute battery, plus a re-run when a panel
finds a BLOCKER — two of five landings needed one), before any build time. The phases are roughly: Phase 1
five commits (an instrument, a goal-driven world with an A/B, a context change with a migration
disposition, an exit); Phase 2 eight to nine (L1a–c, L2, L3, L4, T069, two new tests); Phase 3 nine to
eleven; Phase 4 nine to eleven (C0, C1a–c, C3, C2, seven instruments, some parallel); Phase 5 six; Phase 6
four. About 40 landings in perhaps 15–20 arcs under the batched-battery rule: ≈ 30–40 session-hours of panel and
battery before build time, and every phase can end in a recorded null that re-sequences what follows.
That is the method working.

## PART H — OWNER DECISIONS THIS PLAN NEEDED (all given 2026-09-02; the W2 questions and the two revert options resolved 2026-09-05; the 2026-09-05 standing authorization makes every later call the session's)

**Open since 2026-09-05 (`evidence/w2-context-latents.md` §5):** **Q1** — the Phase 1 null disposition
sends L2 at a prediction error that is measured collapsed; ratify (a) the JEPA-collapse arc BEFORE L2 and
before any task whose red reads `prediction_error`, (b) a different learning signal for L2, or (c) the
sentence as written (not recommended). **Q1 RATIFIED (a) BY THE OWNER IN CHAT, 2026-09-05** ("Q1 (a),
start the JEPA-collapse arc"): the JEPA-collapse arc runs now, before L2 and before any task whose red
reads `JepaWorldModel.prediction_error`; its record is `evidence/jepa-collapse.md`. **Landed 2026-09-05
at `dbcf153`:** the world model reads succession (planted world 3/3 at 12 cycles; the live stream 3/3
seeds, 9/9 block-pairs); the in-brain `latent_std` floor met on 1/3 seeds and kept OPEN; the ship
decision on (a) alone was NOT pre-registered and is the session's, disclosed in the record's §13.4 —
the owner may revert `dbcf153`. **Follow-up, owner-instructed ("Do all this", 2026-09-05), landed in
`evidence/jepa-live-floor.md`:** (b) is RETIRED-AND-REPLACED (the consecutive-window gauge measures the
stimulus — an untrained twin reads 0.01–0.07, the trained model over distinct patterns 0.036–0.045 on every
seed; the replacement, the trained/fresh spread ratio over distinct patterns ≥ ×0.10 with the ablation as its
red, is MET by construction on the calibration seeds and read evidentially on seeds 3–4 — MET on seed 4 (×0.133), NOT MET on seed 3 (×0.062 against the ablation's ×0.056): (b) under the replacement is RED on 1 of 5 seeds and OPEN); the
reservoir batch built to turn the repeated-world red green did NOT land (it loses the planted order read —
P8 clause 5), so that arc's PASS was not reached and **the revert option on `dbcf153` STAYS OPEN**. L2 is
scheduled by the same arc (Phase 2's L2 row): its trigger is L1b's synaptic plateau and the signal it may
target is `JepaWorldModel.prediction_error` (while `dbcf153` stands), after L1b/L1c, no task reordered. **Q2** — with the id
lane refused, whether W2's surprise half (one scalar into the context, no alphabet fragmentation) gets its
own probe or W2 closes whole. **CLOSED BY MEASUREMENT 2026-09-05 (owner "Do all this";
`evidence/q2-surprise-context.md`):** its own probe ran (12 cells, seeds 0–2) and closed on a pre-registered
unit-count bar — G-FRAG NOT MET by the letter (+2 / +2 / +3 units against a +2 bar; attribution not
established: the zero-information pinned control fails the same bar on the same seed and the shuffled
control passes it); G-CONSUMER met by the letter only ((iii), no margin — not load-bearing); G-INFO as first
scored was UNMEASURED (a misaligned instrument) and was re-measured aligned (record §3.2). Closed FOR THIS
DELIVERY (`visual[3] = s ∈ [0, 1]`, 4–30× the band's native range); a range-matched delivery is the
reopening an owner could name. No lane; W2 stays REFUSED. (An earlier draft's "HARMS the grower" was
unearned at n = 3 and is withdrawn — the record panel.)

**OWNER 2026-09-05 (chat, after the Phase 2 parallel-arms fold `1eb37df`): "Unblock everything, you are
authorized to do everything to finish the plan."** Standing authorization, recorded here and in the memory store.
What it resolves: the revert option on `dbcf153` is CLOSED — the JEPA-collapse ship on (a) alone STANDS; the
revert option on `3979001` is CLOSED — L1a STANDS on the oracle's majority-answer → persistence-answer reading;
every later "owner may revert / owner question" row is the SESSION's decision, made at pre-registration and
disclosed in the record as "the session's call under the 2026-09-05 authorization" — no arc waits on chat; C2's
`reason_out` deletion on its null is pre-authorized (P8 clause 5); L1b's rule and L1c's P2 survivor are chosen by
the A/B named at pre-registration, as their rows say; Q2 stays CLOSED BY MEASUREMENT (a range-matched delivery is
a session-choosable reopening). What it does NOT do: a measured red is not closed by an authorization — the JEPA
live-floor (b) red on 1 of 5 seeds and the L1a-alone attribution cell stay open as recorded; the per-arc rhythm
(A.4) is the plan's method and is not lifted; the safety envelope stays out of scope (nothing in this plan
touches it; an envelope change, if a row ever needed one, is asked per instance); E-STOP clears stay a person's
per-instance act at the cockpit.

**OWNER 2026-09-06 (chat): "ratify all three and add them to the plan."** X1 (Phase 3), L5 (Phase 2) and C5
(Phase 4) are RATIFIED and land in the phases above, in Part F (X-R1, L-R6, C-R5) and in `tasks.md` as T088–T090. **L6 / T091 / L-R7 was opened on 2026-09-06 by L5's own instrument**, which is what a gate is for: with its rewrite arm restored the census found that the sleep tick reclaims a class the registry labels IMMORTAL. It is carried as dated debt in `immortal_retention.KNOWN_UNLABELED`, which may only shrink, and the row's completion is that entry leaving the table.
They were drafted at the owner's request after the plan was measured against the owner's stated goal (a brain that
grows neurons to reason and think, reaches phenomenal consciousness, and keeps a durable memory that never forgets,
a spiking network replicating a superhuman brain): the plan covered the growth, the spiking substrate, the reasoning
bar and the one lake, but had NO scale target expressed as a capability, BOUNDED retention rather than forbidding
forgetting, and by its own honesty rule cannot conclude phenomenal consciousness from a passing instrument. The full
text of each row, with its control, red, gate and what it does not claim, is `PROPOSED-ROWS-2026-09-06.md` (re-headed
RATIFIED). Each binds only after its gate exists and its output has been counted, per the cross-cutting invariant.

**All five were given in chat on 2026-09-02** ("You are authorized to: O1 … O2 … O3 … O4 … O5 …"): O1–O3 are
authorized ACTIONS (O1 and O2 executed the same day; O3 chosen by the session under the authorization and
mechanized by H1), O4–O5 are RATIFICATIONS. OD-2 stays a standing runtime gate. Still open for C2: whether `reason_out` may
be deleted on its null (P8 says yes; the answer path is user-facing, so it will be asked when C2 lands). Nothing in this plan touches the
safety envelope; W1 runs inside the existing scene.

**OWNER AMENDMENT 2026-09-14:** "Combine the Navier-stokes equation with Liquid state machines to
the final plan" (requested 2026-09-13; retry requested 2026-09-14). This adds the N workstream,
FR-036, SC-014 and T096-T100 as planned experimental work. The amendment records a design and
falsifiable gates; it does not record implementation, a passing measurement, or a consciousness
finding. Custom architecture is acceptable. Existing phase exits, lake retention and protected
self-modification/safety approval boundaries retain their authority.

**OWNER AMENDMENT 2026-09-23:** "For SNDL, I propose a new approach into the entire working
codebase. Every part of the project now need to follow this proposed innovation" (2026-09-22
CDT). It was recorded as judged on 2026-09-23 and entered on the owner's "Add to plan, R0 first"
(R0 is this plan's G0). This adds
the G workstream, FR-041, SC-019 and T108-T114 as planned experimental work. The amendment records
a design and falsifiable gates. It does not record implementation or a passing measurement, and it
does not make the design a policy (P2's corollary). Existing phase exits, lake retention and
protected self-modification/safety approval boundaries retain their authority. *(Superseded 2026-09-25 where it
conflicts: the next amendment.)*

**OWNER AMENDMENT 2026-09-25:** the SNDL-Engine structure (the G workstream's structure block;
`evidence/engine-structure-2026-09-25.md`) and the instruction "Audit any part of the project including POLICIES.md
and CLAUDE.md to follow this new structure". Answers: "Weights transport is allowed as long as the engine can work,
the repo should be reorganized to fit the new structure as well. 2 networks are allowed as long as it fits the new
engine structure"; and "The brain regions should be neurons and not coded like the current work tree structure on
github, the engine grows the neurons and attaching them over time, it could be either cortical columns or
anatomically accurate brain, I don't know which structure to consider since we need to do more research on the brain
design philosophy through web grab". After the research brief (https://claude.ai/artifact/4S9PP8fP7PhgBU1c72Tkyn),
four decisions, each the recommended option: the organizing unit is C, "grown columns on an anatomical map"; G1(b)
"Spiking only can win"; unsolved problems "Pause at a budget"; the reservoir's state "In the lake, rebuilt at start".
This amendment adds G7-G9, T115-T117 and G-R7-G-R9, and amends FR-041 and SC-019 by dated notes. It records a design
and gates, not an implementation; transport stands on G-R9 (i) and its own neuter (POLICIES P4d's null rule).
Session calls disclosed the same turn (no owner objection; the 2026-09-05 authorization): POLICIES.md records the
engine as the PROVISIONAL directive P4d, the e-prop invariant is UNCHANGED, and the POLICIES.md ceiling rises by P4d's
need (shown to the owner as ~+900). Still the owner's (`evidence/engine-structure-2026-09-25.md` section 5 is the
list): whether the transport permission may ever reach credit assignment; the P1 form of the wiring constants (a
width fitted once from H01, the decay per mm, the shared-partner bonus, the `CONN_PROB` layer targets, the batch
size); a growth target inside the reservoir; whether a G-R9 null on an owner-drawn part changes the directive (asked
when one lands); 
re-ratifying the 2026-08-19 ten-region pin as C's label vocabulary, with the session call that widened the vocabulary
to all sixteen `REGION_COORDS` names and its refusals; and the landed doc-budget raises (POLICIES.md +1,106 against
the ~+900 shown, AGENT_COLD_START.md +164, and the panel fold's, each in its commit and in
`gates/doc_budget_gate.py`). G8's package layout, gate dispositions and envelope question, once on this list, were
decided by the owner the same day (the G8 row).

## PART I — HOW TO RESUME THIS PLAN IN A NEW SESSION

1. Launch from `D:\AI-project`; read the memory START-HERE file (A.3 gives the store's path) and re-arm all six
   reasoning skills it names (`j-space`, `karpathy-guidelines`, `thinking-pre-mortem`, `thinking-red-team`,
   `thinking-steel-manning`, `thinking-map-territory` — owner 2026-09-03, capability over reload cost); read
   `docs/POLICIES.md`'s binding sections.
2. Read this file (`specs/022-unified-brain-arc/PLAN-FINAL-2026-09-02.md`). Find the first task whose exit
   artifact (`evidence/<phase>-exit.md` or the task's evidence file) does not exist on `main`. O4 and O5
   are ratified (2026-09-02), so W1 onward needs no further RATIFICATION gate; every task
   keeps its own reds, a scene or loader change stays an envelope-approval event, and C2's `reason_out`
   deletion is asked when C2 lands.
3. Read that phase's incumbents in A.5 and its reds in Part F; run `graph-exists.js` on the capability
   before writing code.
4. Pre-register the task's protocol in its evidence file; probe the premise on the named signal first.
5. Build → measure → panel (three lenses, the session's model) → fold → battery (A.4 step 5's command) →
   commit → push →
   daemon poll → close-out.
6. If a task measures a NULL, record it, apply its pre-registered disposition, and continue; do not defend it.
