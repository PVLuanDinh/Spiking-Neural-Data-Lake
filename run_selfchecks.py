"""
v0.50 â€” single canonical runner for every module self-check.

(Said "every pure-stdlib self-check" until 2026-07-29, contradicting its own paragraph four lines
down. That was backlog M52: the phrase outlived the rule by nine days.)

The CI module list used to live hand-typed in BOTH .github/workflows/ci.yml and
docs/RUNNING.md â€” add or rename a module and the two silently drift. This is the ONE
source of truth: CI runs `python run_selfchecks.py`, docs point here. Each module's
`if __name__ == "__main__"` block is its own assert-based test; this runs them as
subprocesses (isolation) and fails loudly if any non-zero exits.

numpy + torch are core deps project-wide (the zero-dependency rule was removed 2026-07-20); modules may
import them freely and there is no pure-stdlib purity assertion anymore. Two tiers: CORE = the product
package (src/snn_data_lake/, run as `-m snn_data_lake.<mod>`); RESEARCH = benchmarks / storage / KG demos
(research/). Both CI-green; the MNIST/GPU/cloud scripts need torch/beam and are excluded by design.

  python run_selfchecks.py          # run all, exit non-zero on any failure
  python run_selfchecks.py --list   # print the module list, one per line
"""

import atexit
import contextlib
import os
import sys
import subprocess
import tempfile
import time

# children print Unicode (Ï†, âˆ’, â€¦); force UTF-8 so a Windows cp1252 console can't crash them.
# PYTHONPATH="src" so `snn_data_lake` (the package) + research/ modules importing it resolve.
#
# NORD_HOME added 2026-07-31: an ISOLATED home for the whole gate run. Without it every child
# inherited the operator's `~/.snn_data_lake` -- the same lake the always-on daemon appends to -- so
# the gate both wrote into the live brain and read a file that was changing underneath it. That is
# what made `engine.brain`'s claim 4 ("two seed=0 Brains must be byte-identical") an intermittent
# ~42% failure rather than a stable one; subprocess isolation was UNDER-SAMPLING the race, not
# preventing it, since a cold subprocess leaves a wider window between the two constructions than a
# warm in-process build does. NORD_PERSIST is deliberately NOT set to 0: several self-checks exist to
# prove persistence works, and one shared isolated home lets them do that without touching the
# operator's brain.
# PER RUNNER PROCESS since 2026-10-19 (it was one fixed %TEMP%\snn_selfchecks_home): the battery runs
# the self-checks CONCURRENTLY with pytest, and a fixed path let one runner pre-clear the other's
# E-STOP latch mid-run (Codex closing report, MAJOR 1). Still ONE home for a whole run (all its
# children share it via _ENV). There is deliberately NO env override: a pinned path reaches
# os.remove(<home>/estop.latch) below without home()'s live-home refusal, so a pin pointed at the
# operator's lake would clear the real E-STOP latch (Opus closing review, MAJOR 1). The home is
# removed at exit (registered first, so it runs after every check's own atexit handler), and
# anything that cannot be removed is reported, never silently leaked (Opus MINOR 3).
_HOME_PREFIX = "snn_selfchecks_home_"
_REAP_AFTER_S = 24 * 3600


def _reap_stale_homes(tmp=None, max_age=_REAP_AFTER_S, now=None):
    """Remove `snn_selfchecks_home_*` DIRECTORIES under `tmp` whose mtime is older than `max_age`.

    A runner killed before its atexit handler (taskkill, power loss) leaks its per-process home; the
    battery launches many runners, so the leaks accumulate. Never touches a younger dir (a concurrent
    runner's live home), a symlink, a plain file, or any other name. Best-effort: a dir another reaper
    removed first, or one a straggler still holds, is skipped and retried on the next import."""
    import shutil

    tmp = tempfile.gettempdir() if tmp is None else tmp
    now = time.time() if now is None else now
    reaped = []
    try:
        names = os.listdir(tmp)
    except OSError:
        return reaped
    for name in names:
        p = os.path.join(tmp, name)
        if not name.startswith(_HOME_PREFIX):
            continue
        try:
            st = os.lstat(p)
            if not os.path.isdir(p) or os.path.islink(p) or now - st.st_mtime <= max_age:
                continue
            shutil.rmtree(p)
            reaped.append(p)
        except OSError:
            continue
    return reaped


_reap_stale_homes()  # at import, BEFORE this process makes its own home: it can never reap itself
_HOME = tempfile.mkdtemp(prefix=_HOME_PREFIX)


def _rmtree_report(path):
    """rmtree `path`; return the leftovers as `p (ExcType)` strings. A path that is already gone
    (FileNotFoundError) is not a leftover: the goal -- it is not there -- is met."""
    import shutil

    left = []

    def _note(_fn, p, exc):
        if not isinstance(exc, FileNotFoundError):
            left.append(f"{p} ({type(exc).__name__})")

    shutil.rmtree(path, onexc=_note)
    return left


def _say_at_exit(msg, anchor):
    """Report `msg` even when stderr is closed or None (pythonw, a closed pipe): sys.stderr, then a raw
    os.write(2), then a file beside `anchor` -- so a leaked home is never silent."""
    try:
        sys.stderr.write(msg)
        sys.stderr.flush()
        return "stderr"
    except Exception:
        pass
    try:
        os.write(2, msg.encode("utf-8", "replace"))
        return "fd2"
    except OSError:
        pass
    parent = os.path.dirname(os.path.abspath(anchor))
    with open(os.path.join(parent, "snn_selfchecks_unremoved.log"), "a", encoding="utf-8") as f:
        f.write(msg)
    return "file"


def _remove_home(path=_HOME):
    left = _rmtree_report(path)
    if left:
        _say_at_exit(
            f"run_selfchecks: could not remove {len(left)} path(s) of {path}: {left[:3]}" + chr(10),
            path,
        )


atexit.register(_remove_home)  # at import: before any check can register its own
# SNDL_LIVE_HOME_GUARD arms home()'s live-home tripwire in every child run_all spawns -- every MODULES
# entry on a bare or --carry run (CI's selfchecks job), the subprocess half of --battery, and the
# TOOLS_GATES -- as run_all_in_process arms it in-process: a child that pops NORD_HOME and calls home()
# is REFUSED instead of handed ~/.snn_data_lake (Codex bfix3 MAJOR 1; scope corrected, Opus m4).
# Cost: a guarded home() also stats the live lake to recognise it; it fails CLOSED (refuses) if a
# file vanishes mid-scan, so a racing daemon write can red a check, never green one.
_ENV = {
    **os.environ,
    "PYTHONUTF8": "1",
    "PYTHONIOENCODING": "utf-8",
    "PYTHONPATH": "src",
    "NORD_HOME": _HOME,
    "SNDL_LIVE_HOME_GUARD": "1",
}

# CORE â€” the product: arm-loop + data-lake, clone-and-run (root). As of 3.0 organized by
# anatomical brain region (src/snn_data_lake/<region>/<module>.py); run as
# `-m snn_data_lake.<region>.<module>`. snn_data_lake.brain_atlas renders + verifies the map.
CORE = [
    "brain_atlas",
    "connectome",
    # cortex â€” sensing/encoding, cortical neuron models, microcircuit dynamics, readout, language
    "sensorimotor.rank_order_coding",
    "sensorimotor.population_encoding",
    "sensorimotor.multimodal_encoder",
    "sensorimotor.spike_preprocessing",
    "faculties.theta_gamma_code",
    "sensorimotor.rsnn_encoder",
    "growth.lif_neuron",
    "growth.dendritic_neuron",
    "growth.izhikevich_neuron",
    "growth.hodgkin_huxley",
    "growth.alif_neuron",
    "faculties.divisive_normalization",
    "reservoir.cortical_microcircuit",
    "growth.cortical_prior",  # H01 human reference data: every entry carries its four attributes
    "growth.h01_ingest",  # T062: the c3 synapse graph -- 8 gates, each with its red, offline
    "growth.arealization",  # T040+T041: exhaustive GRN censuses + prosomeric grid + graded arm
    "growth.growth_program",  # T042: sealed view, shared-program counter, dilution, refusal reds
    "instruments.h01_distance_kernel",  # 022 T112 (G4) T3: the reading rows, the optimizer, a planted recovery, a degenerate flat width, the units guard -- synthetic, no H01 file
    "instruments.h01_partb_tangential",  # 022 T112 (G4) Part B: tangential frame, F/G/P arms, the pooling gate, the exposure gate -- synthetic, no H01 file
    "instruments.h01_partb2_shared",  # 022 T112 (G4) Part B2: a planted shared-partner bonus is seen and its absence is not; the H01 read refuses -- synthetic, no H01 file
    "growth.wiring_prior",  # 022 T112 (G4) Part C: the attachment rule on synthetic label records -- population, the directed layer term, the cell id, the kernel, the beta term and both clip sides; no H01 file, no Brain, no lake
    "instruments.prior_drift_harness",  # 022 T063: both reds, the PLANTED positive control, the WRONG validity precondition and every nuisance refusal, on a 64-unit synthetic population
    "growth.placement",  # grown units ordered into cortical layers by measured H01 occupancy
    "growth.growth_stop",  # T047: overgrowth red + four regimes + |LP| veto + measured null clause
    "growth.capacity_certificate",  # G3 P1: XOR fires with an exact witness, twin separable, doubled-multiplier red
    "growth.column_batch",  # G3 P4a: BATCH9 == COL at gamma 0, COL coupling changes an E latency, column assembly refusals
    "growth.grown_code",  # G3 P1: C1 widening red, C17 sign-violating restore red, version on silencing
    "growth.grown_cascade",  # grown cascade (2026-12-05 option A): link fires target, neutered link does not, silencing a read unit refused
    "growth.growth_loop",  # G3 P3: pause at 45/52, attempt cap, ledger rebuild, seq-gap red, live lake refused
    "growth.batch_reconciler",  # G3: real throwaway-lake restart refusal controls.
    "growth.goal_handle",  # G9LIVE: six kinds land once, problem/unit refused by name.
    "growth.feed_law",  # G3 F5 join law (PR 102); NO __main__ -- import smoke only; tests/test_g3_f5_feed_law.py pins it
    "growth.pairs_group",  # NO __main__ -- import smoke only; tests/test_pairs_group.py pins it (it needs a brain)
    "growth.set_steps",  # NO __main__ -- import smoke only; tests/test_g10_set_steps.py pins it (it needs a brain)
    "growth.feed_readout",  # G3: paired-U null/degenerate reds and fixture control.
    "growth.grown_feed",  # G3 P5: C17 sign/dtype reds, C15 random arm norm-matched + seeded + scale-safe, unseeded refused
    "instruments.memory_diagnostic",  # G1 causal contract synthetic reds
    "reservoir.recurrent_pool",  # G1(b)/G1(c) 2.9: the one pool implementation's R-b0 draws, R-b3, R-b4 pool noise, R-b5 and every red
    "instruments.pool_selection",  # G1(b) campaign: ordering, power, R-b7 reds, step order, exit codes
    "instruments.carried_state_campaign",  # G1(c): frozen constants, the contrast row (degenerate NOT MET), the oracle check and their reds
    "instruments.carried_state_stages",  # G1(c) driver part 2a: the scale, the cell keys and readers, use_of and its port refusal
    "instruments.carried_state_controls",  # G1(c) driver part 2b: the separation reading rules and the scored-row count on hand numbers
    "instruments.carried_state_report",  # G1(c) driver part 2c: provenance refusals, digests, the golden check deterministic and moved by a one-ulp leak
    "instruments.carried_state_driver",  # G1(c) campaign driver: preflight, stage chain, the later stages' refusals, REPAIR.txt, the half-moved rule
    "instruments.inseparable_mapping",  # G2(ii)'s generator + G-R2's construction check: A1-A5, every construction and stream red, a smoke A3/A4 on one development seed
    "instruments.generation_twin",  # G10 rung 1: carried vs fresh-start twin on a planted repeat (carried gets cheaper, amnesic does not), determinism, unknown mode refused
    "instruments.engine_generation",  # G10: carried-lake generation driver; bare check = tick budget B refusal, unit keys, no-bind refusal (no Brain)
    "instruments.growth_campaign",  # G3 P4b: failure penalty 54/53, ruling 9 vs 9a, planted verdict, preflight + child refusals
    "instruments.taught_campaign",  # G2 P3: the G-R2 reading and its 9 row reds, preflight's refusals, the presized front-end's determinism, the incumbent on S0C0 / S1C0 at 30 epochs on scratch seed 8900; no Brain
    "instruments.g10_arms",  # G10 prereg section 3: arm runners on a FIXTURE binder; RSI recovers a planted bad value and follows a planted shift after a lock-in lag, twins differ only as named; no Brain
    "instruments.g10_pilot",  # G10 8e E5.11: pilot runner slice 1 on a FIXTURE binder; A/A + redraw read once per LOOP decision at the next begin; bad pins and OWED chooser values refuse; no Brain
    "instruments.g10_engine_binder",  # G10 prereg section 3: engine binder refusals (AMNESIC engine, score store under the engine root) and the A/A margin rule; no Brain
    "instruments.g10_stage0",  # G10 prereg section 8a: stage 0 summary rule on planted rows (tie A/A; a rate that moves nothing is reported); no Brain
    "instruments.g10_design",  # G10 prereg section 6: joint sizing by simulation; planted null at alpha, single-contrast cap under-powers (red), joint cap reaches .8; arithmetic only
    "instruments.problem_generator",  # G10 generator contract r2: bucket count derived (39 used, 5 free), 44 generated words, conveyor rules, no text under two ids, B1 and the per-world witness on every id of worlds 0 and 1, 12 reds; no Brain
    "instruments.capacity_family",  # G10 capacity family r3: served/refused counts per world printed, per-id proof + selective witness re-read, draw and text rules; construction only, no learner taught, no Brain
    "instruments.g10_generator_dev",  # G10 prereg 8d: the dev read's readings on a rote fixture learner; floor red on a free level, planted non-exchangeable block caught, no crossover without a rate; no dev seed, no Brain
    "instruments.g10_shared_weights",  # G10 shared-weights testbed (plan r2): the planted swap loses items on a fixture world; one-seed margin is zero; no dev seed, no Brain
    "instruments.g10_latency_look",  # G10 capacity latency why-look (criteria r1): flatten + label table on planted reads; no seed, no Brain
    "instruments.g10_why_not_learned",  # G10 capacity why-not-learned N-A (criteria r2): margin class + hypothesis table; no seed, no Brain
    "instruments.composition_family",  # G10 rung C composition family (criteria r3): construction only; no seed, no Brain
    "instruments.g10_selection_s1",  # G10 selection row S1 (A+B 21:49Z): dev read, arms 1-0/1a/1b, band ON; no seed, no Brain
    "instruments.g10_selection_s0",  # G10 selection row S0 (criteria r1): logging replay of spent N-B runs; no seed, no Brain
    "instruments.hx_examinee",  # G10 held-out exam X1 B2: the compose examinee adapter; bare = import smoke (a sitting builds a brain: tests/test_hx_exam_b2.py, slow)
    "instruments.hx_exam",  # G10 held-out exam X1: hx.draw's scorer side; C-1, C-2, C-4, C-5 on 4 dev seeds and the C-6 static red
    "instruments.sealed_exam",  # G10 design rule 5: three processes, sealed chained store; rote stable-solved, const censored at the cap, 5 reds (store in home, no home, repeat sitting, dropped tail, tampered row)
    "instruments.arc_task_gen",  # GC (T145): seeded synthetic ARC tasks A1-A2, scorer-side; determinism, rules 1-3 re-checked, A1 ceiling never drops, A2 round-robin, flip_v identity refused; no Brain
    "instruments.arc_alevel_run",  # R3 (A0/A1 prereg): exact k on the committed p0 draw, recount reds on the A0 fixtures; no examinee, no Brain
    "instruments.arc_examinee",  # R3's sealed examinee process: red (h)'s state reading on a stand-in brain; the job form needs --job; no Brain
    "readout.saved_reads",  # G11 decision 2: NO __main__ -- import smoke only; tests/test_saved_reads.py holds the planted changes
    "readout.taught_problems",  # G2 P2 (GAP7 c6: moved from instruments): the Problem contract's B9 (predicate), B11 (cost budget), B12 (learning OFF) and its 4 reds incl. the future_d refusal
    "instruments.delayed_cue",  # G2 P1: the problem generators' construction checks (B1, B2, B2-A, B10, B13, B14, witnesses) on dev seed 8000 and all 17 constructed reds; no learner taught
    "instruments.g5_readout_cells",  # T113 (G5): deterministic runner, frozen generator, the reading's NOT MET cases (Part A deleted at 2.7a)
    "readout.g5_part_d_adaptors",  # T113 (G5) Part D D.2/PD-R3 (GAP7 c7: moved from instruments): the read-out-only DELTA/PC/SOM adaptors' reds (adopted rules, no widen, refusals, PC's twin, SOM0's BMU-only)
    "instruments.g5_part_d_cells",  # T113 (G5) Part D D.1-D.5: the cell runner's halts, determinism, PRODNEUTER == NOTUNE and the seed-block refusal (fixture RNG seeds only)
    "instruments.g3_births_power_sim",  # promoted 2026-12-10 (P4c): the births rows' recorded power cells, seed 1208, stdlib only
    "instruments.readout_staleness",  # 022 L1b-STALE (T121): the R3 operator norm/INERT checks and a rotation, numpy only, no brain, < 1 s
    "instruments.g4_part_d",  # T112 (G4) Part D / T2: W1 afferent draw, positive control SEPARATES on a narrow kernel, REFUSED on a flat one, registered seeds refused (synthetic record, dev seeds)
    "instruments.g5_part_d2",  # T113 (G5) Part D D2 step 1: TSHUF/ZERO context transforms, strict target refusal, PD-P2 reading (no Brain)
    "instruments.g4_t2_cascade",  # T112 (G4) T2 positive control on the grown cascade (PC-X): planted record refusals, delay rule (no learner run)
    "instruments.g4_part_e",  # T112 (G4) Part E / T4 wiring half: Part B record gates, N / M / IMPOSED columns on a synthetic record (no arm scored)
    "instruments.g5_part_d_reading",  # T113 (G5) Part D D.4: the reader of the registered reds PD-R0..R3 over per-seed accuracy records; bare == its constructed-red self-check (pure, no Brain/pool)
    "sensorimotor.lca_sparse_coding",
    "readout.predictive_coding",
    "sensorimotor.pc_cortex_serve",
    "faculties.is_snn_forward",
    "reservoir.neural_sampling",
    "readout.snn_classifier",
    # PROMOTED 2026-08-13 from reasoning/ -- and moved RESEARCH -> CORE with it. It had been
    # registered in RESEARCH, which runs out-of-process with root on PYTHONPATH; leaving a governed
    # cortex/ module there would register it without holding it to the CORE bar (in-process under
    # pytest), which is the bar the promotion exists to impose.
    "readout.snn_moe_classifier",
    "sensorimotor.trained_brain",
    "sensorimotor.learned_matcher",
    "readout.tempotron",
    "substrate.paradigm_b_matcher",
    "substrate.paradigm_b_engine",
    "sensorimotor.gesture_recognition",
    "sensorimotor.nl_interface",
    "faculties.vsa_reasoning",
    "faculties.prefrontal_executive",
    "engine.live_brain",
    "readout.inseparable_problem",  # GAP7 c5: the problem vocabulary + encoder moved out of instruments.inseparable_mapping; NO __main__ -- import smoke only; instruments.inseparable_mapping's self-check and tests/test_inseparable_mapping.py pin it
    "readout.event_code",  # T131 E.S1 posed reader (reader_code marker); self-check learns a fired-mask rule
    "readout.online_ridge",  # T131 vrls r1 posed reader (reader_code event.v3/vrls); self-check equals plain RLS
    "readout.interaction_learning",
    "readout.block_rank",  # readout widening R2.1 BlockRankLearner (opt-in subclass; dated dormancy EXEMPT row); NO __main__ -- import smoke only; tests/test_block_rank_widening.py pins k=0 identity and the widen neutrality red
    "readout.posed_problem",
    "readout.corrections",  # the owner's correction line: read, left as one file, shown
    "readout.own_lessons",  # the owner's own problem: seven lines give all 864 answers of a rule, six of them don't
    "readout.posed_path",  # G9 path hooks: A1 reads units not the pool, a shuffled return sends each answer once and later, bad paths refuse
    "readout.problem_generator_pure",  # G10 generator pure half (PR 86; renamed 2026-12-15 from readout.problem_generator, a bare-name clash with instruments.problem_generator); NO __main__ -- import smoke only; instruments.problem_generator's self-check and tests/test_problem_generator.py pin it
    "sensorimotor.recognizer_bank",
    "growth.neuron_zoo",
    "faculties.access_consciousness",
    "instruments.integration_measure",
    "faculties.self_model",
    "faculties.reasoning_curriculum",
    "growth.autapse_neuron",
    "growth.adex_neuron",
    "growth.resonate_and_fire",
    "growth.srm_neuron",
    "faculties.metacognitive_monitor",
    # PROMOTED from reasoning/brain_adapters/ 2026-08-12 (#10 lane 4c): live-tick percept
    # readout; numpy-only, real cached N-MNIST pack, measured ~2-5s. CORE, not TORCH_GATED.
    "readout.laminar_local_readout",
    "faculties.wholistic_loop",
    "faculties.autotelic_goals",
    "faculties.quality_diversity",
    "faculties.self_improvement_suite",
    "faculties.theory_of_mind",
    "faculties.agency_monitor",
    "faculties.affect_core",
    "faculties.crossmodal_binder",  # W6: categorical emotion + 2nd-order ToM; cross-modal super-additive binding
    "faculties.executive_control",  # W8: ACC conflict + EVC + tree/sequence planning
    "faculties.competence_executive",  # PROMOTED+RENAMED 2026-08-12 (#10 lane 4f): dopamine-RPE lr gate + public competence-planning objects (wrappers retired same day); stdlib-only, ~1s
    "instruments.nef_compute",  # PROMOTED 2026-08-12 (PROMOTE lane): NEF reference implementation / nengo_bridge ground truth; numpy-only, ~0.2s
    "faculties.vsa_structure_mapping",  # PROMOTED 2026-08-12 (PROMOTE lane): Gentner structure-mapping analogy (VSA/resonator); stdlib, ~0.1s
    "faculties.rose_language",  # PROMOTED 2026-08-12 (PROMOTE lane): ROSE fluent-language pipeline (VSA constituency + grounded semantics + SLDA competence); ~0.5s
    "faculties.time_cells",
    "faculties.task_set",
    "faculties.generative_self_model",  # C1: spiking clock / task-set-shift / learned generative self-model
    "faculties.recursive_tom",
    "faculties.counterfactual_sim",  # C1 batch-2: N-agent recursive ToM / counterfactual do()-operator
    "faculties.learned_attention",  # C1 batch-3: learned spiking reticular attention gate
    "instruments.attention_schema",  # specs/022 T078 Part I: G3/G4's six reds on constructed streams (no brain, no lake); the campaign is --t078-campaign only
    "instruments.report_order_probe",  # specs/022 T081 [US4]: 2.4's six reds on constructed workspaces (no brain, no lake); the campaign is --t081-campaign only
    "instruments.everyday_battery",  # specs/022 Phase 4 C0: 2.5's five constructed reds + (k)/(s)/(p)'s constructed arms (no brain, no lake); the campaign is --c0-campaign only
    "faculties.learned_evc",  # C1 batch-4: learned expected-value-of-control (dopamine-gated cost/value)
    "faculties.second_order_access",  # C2 r2: LIF metacognition OF access reliability (knowing THAT it knows)
    "growth.heterogeneous_microcircuit",  # Brain-Cog-adopted: LIF+Izhikevich+AdEx composed live under a local rule
    "faculties.percept_surprise",  # loop C2: online unsupervised Oja-PCA reconstruction-residual surprise (orienting drive)
    "faculties.kb_ranking",  # PROMOTED 2026-08-11 (#10 batch-1): DistMult KB completion; offline fallback keeps it deterministic
    "sensorimotor.corpus_stream",  # PROMOTED 2026-08-11 (#10 family C2): real corpus + CMUdict ingestion; offline fallback deterministic
    "sensorimotor.world_kb_stream",  # PROMOTED 2026-08-11 (#10 family C2b): masked-slot fact completion vs per-relation baseline (0.4s)
    "faculties.language_self_build",  # PROMOTED 2026-08-11 (#10 family C6): real corpus + controls; NORD_EVAL_N bounds only the eval sample
    "readout.language_readout_slda",  # PROMOTED 2026-08-11 (#10 family C5): equal-budget n-gram bar (fair_compare's port) + full-train bar
    "sleep.nightly_skills",  # PROMOTED 2026-08-11 (#10 family C9a, from the RESEARCH list): the ONE standing skills loop, sleep-tick entry
    # hippocampus â€” memory formation, spatial coding, replay
    "faculties.grid_cells",
    # MOVED RESEARCH -> CORE 2026-08-13. It was PROMOTED into hippocampus/ on 2026-08-11 (#10 family
    # C7) and registered in REGIONS, but its run_selfchecks entry stayed in RESEARCH -- so for two
    # days it was a GOVERNED module running out-of-process, outside the in-process pytest set, while
    # every surface said it was governed. Found by census, not by eye: the identical defect had just
    # been fixed for snn_moe_classifier by accident, so the class got mechanized (see the note at
    # RESEARCH's head). Runs in 2.84 s, in line with its CORE neighbours.
    "faculties.open_world_loop",
    "sleep.experience_replay",
    "sleep.sleep_replay",
    "faculties.ring_attractor",
    "growth.growing_learner",
    "growth.function_preserving_growth",
    "growth.grower",  # G3 T1: Grower + PerceptProblem forward to the B1 engine; brain-free, no torch
    "sleep.sleep_consolidation",
    "faculties.affective_memory",
    "faculties.contrastive_episode_analysis",
    "faculties.allocentric_map",
    "faculties.grid_place_map",  # W6: live grid + place cells binding a percept to an allocentric location
    "substrate.episodic_recall",  # W8: reconstructive pattern-completion autobiographical recall
    "substrate.lake_recall",  # T057: recall(cue) -> k episodes with margins from the lake (FR-017)
    "faculties.spiking_grid_can",  # C1: continuous-attractor SPIKING grid network (bump path integration)
    "substrate.content_signature",  # PROMOTED 2026-08-11 (#10 family C1): moved here from the RESEARCH list
    "substrate.proximity_replay",  # PROMOTED+RENAMED 2026-08-11 (#10 family C3): P4b cross-process readback + 2 constructed reds (0.5s)
    "faculties.skill_builder",  # PROMOTED 2026-08-11 (#10 family C4): 2 domains, competence >= baseline, router 99% vs 50% chance (11.6s)
    "sleep.hippocampal_memory",  # PROMOTED 2026-08-11 (#10 lane 4a): balance/no-leak/consolidate/determinism asserts (seconds)
    "sleep.episode_consolidation",  # C1 batch-4: systems-consolidation of real episodes (sparse attractor + sleep replay)
    "sleep.lake_consolidation",  # sleep-time PRUNE of the symbolic durable lake (cap re-derivable bulk, keep learned) -> live + bounded
    "faculties.spiking_storage_prototype",  # factored associative memory; criteria judged vs a do-nothing cue control + permutation null, each with an executed red
    # basal ganglia â€” action selection, reward-modulated learning, decision, Go/NoGo gating
    "faculties.evidence_accumulation",
    "growth.learning_progress",  # T046a: |LP| four regimes + discharged consumer + goal-store reds
    "plasticity.r_stdp",
    "plasticity.valence_stdp",
    "faculties.action_gating",
    "faculties.latent_q",
    "faculties.mlp_q",
    # PROMOTED from reasoning/ 2026-08-12 (#10 lane 4d): selection stage over latent_q. Pure
    # stdlib composition (no torch), sub-second; carries the four-arm fusion A/B whose
    # value-channel verdict is a recorded NULL at the shipped rule (printed, not asserted).
    "faculties.brain_decision",
    # PROMOTED from RESEARCH 2026-08-04. Reward-modulated action selection over its own candidate
    # set: the three-factor RSTDP weights are driven by the GATE verdict (kept +1 / rolled_back -1).
    # Reachable on the live sleep path but only under NORD_SELFMOD=1, so charge is UNMEASURED here.
    "infra.self_build_loop",
    "infra.brain_native_selfbuild",
    # builds + places snn_data_lake._native (the PFC kernel is a hard build dependency); ~12 s warm
    "infra.native_build",
    # amygdala â€” aversive/threat learning (CS-US fear conditioning)
    "faculties.fear_conditioning",
    "faculties.affective_appraisal",  # C1: learned multi-dim affective appraisal (three-factor)
    # cerebellum â€” motor coordination, timing, forward/inverse models, oscillators
    "faculties.forward_model",
    "faculties.spiking_pid",
    "faculties.synfire_chain",
    "sensorimotor.wavefront_planner",
    "faculties.jepa_world_model",
    "faculties.hjepa_serve",
    "faculties.spiking_jepa",
    "faculties.gain_adaptation",
    # PROMOTED from RESEARCH 2026-08-04. It was "reasoning.polychronization" in the RESEARCH list
    # below, which runs it as an isolated subprocess and leaves it outside all three P3 gates. It
    # holds the only delay-matched coincidence detector in the tree; keeping it ungoverned is how
    # two prior audits could record it dormant and nothing was obliged to happen.
    "faculties.polychronization",
    "faculties.microcircuit",  # T054-i: the tissue (granule/PF/Purkinje/MLI; cb_ctx + cb_deep)
    "faculties.mossy_relay",  # T054-i: the pn stage (the pons region's first computing module)
    # brainstem + spinal cord â€” reflexes, actuation, sensorimotor loops, motor pattern generation
    # (the safety envelope lives here)
    "brainstem.reflex",
    "brainstem.serial_arm",
    "brainstem.so101_arm",
    "sensorimotor.arm_hardware",  # torque budget for the arm being built (asserts the shoulder shortfall)
    "brainstem.arm_config",
    "brainstem.interpreter",
    "sensorimotor.live_arm",
    "sensorimotor.arm_bridge",
    "sensorimotor.closed_loop",
    "engine.autonomous_loop",
    "sensorimotor.signal_loop",
    "faculties.cpg_oscillator",
    # thalamus â€” the relay + global-broadcast hub (GWT) + reticular attentional gate
    "faculties.global_workspace",
    "faculties.reticular_gate",
    "faculties.reentrant_workspace",  # W8: de-saturated competitive ignition + re-entry
    "faculties.connectome_router",  # C1 batch-3: live signed/delayed spike propagation over the connectome graph
    "faculties.gwt_deep",  # phase-binding demonstration (spiking-vs-rate control); promoted 2026-08-11
    "faculties.interoceptive_relay",  # T039j: thal_relay -- the declared tract hop that had no module
    "instruments.ignition_instrument",  # T033: dual-derived ignition scorer over the re-entry stage
    "instruments.binding_instrument",  # T080: the live cross-modal binder's report vs its own re-paired features
    # hypothalamus â€” homeostatic timing (the SCN circadian clock)
    "sleep.circadian_clock",
    "faculties.set_points",
    "faculties.homeostatic_drives",  # W8: drives as percepts
    # midbrain â€” dopamine source nuclei (VTA/SNc RPE) + superior-colliculus orienting + deep gaze layers
    "faculties.dopamine_nuclei",
    "faculties.superior_colliculus",
    "faculties.sc_deep_layers",
    "faculties.multisensory_integration",
    # pons â€” cortico-ponto-cerebellar relay + the ascending reticular activating system (ARAS)
    # medulla â€” the autonomic vital nuclei (respiratory / cardiac CPG) + interoceptive arousal
    "faculties.vital_nuclei",
    "faculties.interoceptive_arousal",
    # epithalamus â€” the lateral habenula (anti-reward / negative RPE)
    "faculties.habenula",
    # olfactory â€” bulb decorrelation + piriform association
    # claustrum â€” cortical synchrony / salience hub
    "faculties.claustrum",
    # neuromodulation â€” diffuse chemical modulators + glia (LC noradrenaline, raphe serotonin)
    "faculties.acetylcholine",
    "faculties.astrocyte_modulation",
    "faculties.cortisol",
    "faculties.locus_coeruleus",
    "faculties.raphe_serotonin",
    "faculties.intrinsic_motivation",
    "faculties.spiking_curiosity",
    "faculties.generalizing_novelty",
    "faculties.drive_reduction",
    "plasticity.naca",
    "faculties.empowerment",
    "faculties.developmental_envelope",
    "faculties.affect_integrator",  # C1 batch-2: spiking neuromod fusion -> coupled affect + self-organized emotions
    # plasticity â€” Hebbian/STDP, homeostatic, developmental learning rules
    "plasticity.bcm_plasticity",
    "plasticity.oja_pca",
    "plasticity.homeostatic_scaling",
    "plasticity.inhibitory_stdp",
    "plasticity.intrinsic_plasticity",
    "plasticity.short_term_plasticity",
    "faculties.wm_capacity",  # T056: K = T_max/t_s derived + five guards (wm_attractor retired)
    "sleep.developmental_pruning",
    "sleep.structural_rewiring",  # T048: A/A + budget-conservation + MSP sign arms
    "plasticity.eligibility_algebra",  # T050: incumbent bit-equivalence + mis-declaration red
    "plasticity.rule_composer",  # T051a: naive-sum red + causal/measured LOO + refusals by message
    "plasticity.espp_rule",  # T052-i: delegation-live + BIT/FULL/DELTA equivalence + coefficient pins
    "plasticity.competitive_learning",
    "sleep.lifelong_consolidation",
    "reservoir.criticality_regulator",
    "plasticity.meta_plasticity",
    "plasticity.benna_fusi",
    "plasticity.homeostatic_plasticity_stack",
    "plasticity.plasticity_rule_stack",
    "instruments.sleep_plasticity_ab",  # R3 / T104 P1: rulings 9 / 9a, enumerated flips, K11 reach, K12, census, K14 decoy red
    "instruments.sleep_length_arms",  # G6 T114 (e): night lengths at equal work, flat nights cut as staged ones, shuffled order
    "instruments.snn_mnist_stdp_genn",  # specs/012 GeNN port: codegen-integrity check every box; GPU train is GENN_RUN-gated
    # substrate â€” the spiking data-lake, telemetry, and infra (not a brain region)
    "infra._mathutils",
    "instruments.paired_contrast",  # T077 2.10: the seed-paired t + exact FPR, lifted from the T063 harness
    "infra.paired_statistic",  # GAP7 c2: the statistic moved out of paired_contrast; NO __main__ -- import smoke only; the instrument's self-check above and tests/test_paired_contrast.py pin it
    "instruments.representational_drift",  # D-R0 2.1/2.2: stability_index + aa / dose / mov_vs_mov / agreement, each green with its constructed red; synthetic, ~10 s, no data
    "instruments.d_r0_part_a",
    "sensorimotor.allen_drift",  # final project: records == pins, FROZEN copies AST-identical, R-SIGN, R-C (no network)
    # D-R0 2.3/2.4 Part A driver: seven held-out freeze reds + green control, read-once fail-closed, E1 sign; synthetic, no data
    "instruments.unit_organization",  # G7 T115 P4: six instrument reds (verdict rules, guard, sampler, beta live)
    "substrate.spike_stream_sketch",
    "substrate.spike_cardinality",
    "substrate.reservoir_sampling",
    "substrate.lake_memory",
    "substrate.stream_sketch_panel",
    "substrate.sliding_window_count",
    "substrate.frequency_moment",
    "substrate.streaming_quantile",
    "substrate.minhash",
    "substrate.morris_counter",
    "substrate.proximity_index",
    "instruments.energy",
    "substrate.data_quality",
    "infra.drift_monitor",
    "substrate.spike_telemetry_hub",
    "substrate.streaming_hub",
    "instruments.neuro_chip",
    "instruments.neuro_chip_stream",
    "infra.nir_export",
    "sensorimotor.sensor_csv_ingest",
    "sensorimotor.esp32_encoder_path",
    "sensorimotor.make_sensor_dataset",
    "infra.demo",
    "infra.brain_bundle",
    "sensorimotor.web_ingest",
    "sensorimotor.web_records",  # looked-up facts: two agreeing sources settle, a forged answer refused, never a fact; no network
    "sensorimotor.web_lookup",  # the signed source table's readers on made-up pages; no network
    "sensorimotor.web_inbox",  # the brain's side of a lookup: off by default, a forged answer refused; no network
    "sensorimotor.web_fetch",  # one question fetched and answered on made-up pages, off by default; no network
    "sensorimotor.web_think",  # two web facts give one marked answer, a stand-in for the neurons; no network
    "substrate.lake_working_memory",
    "substrate.chat_memory",
    "substrate.signal_calibrator",
    "infra.device",
    "growth.brian2_backend",  # Brian2 reference dynamics == differentiable Torch bridge
    "growth.brian2_reference",  # its torch-free child (PR 74): one neuron == the hand LIF recurrence
    # PROMOTED from RESEARCH 2026-08-04. Infra, not a brain region: subprocesses + tree copies +
    # crc32, no weight anywhere. Owns _PROTECTED (the 9-file firewall) and the anchored _repo_root().
    "infra.self_mod_harness",
    "substrate.home",
    "substrate.binlog",
    "substrate.learner_events",  # R2: eligible prefix and every typed-refusal red.
    "growth.growable",
    "reservoir.spontaneous_activity",  # T045: OU stationarity + same-path A/B + nulls + refusals
    "gates.growth_coverage_gate",  # T046: coverage ratchet + refusals + sharpness + nulls + Allen
    "infra.region_wiring",  # the always-on daemon's faculty-wiring registry -> charge_all + honest coverage report
    "substrate.arm_view",  # stdlib PNG encoder + demand-gated offscreen arm frames
    "infra.brain_telemetry",  # snapshot contract + recorder + /api/state (no-orphan-panel gate)
    "infra.brain_geometry",  # anatomical layout (hand-authored coords, REAL connectome tracts)
    "infra.cockpit",  # THE one frontend: page + contract gate + queued-not-raced chat turn
    # P4c 2026-08-04: the brain's DRIVE, promoted from the repo root where no gate reached it. Its
    # __main__ is a self-check that never starts the loop (--serve does that), so this entry is safe.
    "engine.learn_daemon",
    "gates.dormancy_gate",  # Policy 3: assert every brain module is reachable from a live path or EXEMPT
    "gates.replication_guard",  # Policy 4: assert one canonical Brain/LiveBrain/AutonomousArm (no replica)
    "gates.import_manifest",  # Policy 3: assert every reasoning/ module the live brain lazily imports still imports
    "gates.method_dormancy_gate",  # Policy 3 amendment: assert no update rule on a live module lacks a live caller
    "gates.null_scale_gate",  # P8 null-scale: bare == --assert (counted records, re-test scale, arc expiry); its --self-check runs in the lint CI job
    "gates.sample_size_gate",  # P1 amendment: bare == --assert (every pre-registration carries its Sample size (P1) section); its --self-check runs in the lint CI job
    "gates.p5b_gate",  # P5b: bare == --assert (native modules cite a six-criterion pre-registration); its --self-check runs in the lint CI job
    "gates.eprop_transport_gate",  # e-prop invariant: assert no governed module transposes a weight into a weight update
    "gates.doc_budget_gate",  # word ceilings on the standing docs: a document may not grow unnoticed
    "gates.smoke_check",  # pre-battery smoke: picker order, safety set present, no repeats
    "gates.delta_battery",  # delta battery: allowlist / 4th-delta / runtime-key refusals and the 1216b lister selection red
    "gates.docs_only_battery",  # docs-only battery: R1/R2 refusals, reader selection, the audit hook's +/- and spawn-injection controls
    "gates.gradient_claim_gate",  # e-prop SCOPE: assert every governed learning rule is classified as owing a cosine or not
    "gates.policy_manifest",
    "gates.capability_bar",  # X1: 4 constructed reds + the REFUSED arm + the surface check
    "gates.immortal_retention",  # L5: label reds, the reclaimer scan, the cross-process round trip
    "gates.unit_label_gate",  # G7 T115 (G-R7): R6 positive control + ten constructed reds, both scans vs their debt tables
    "gates.ast_cache",  # shared content-keyed ast.parse: planted-edit red + filename-keyed mutant
    "gates.rust_facts",  # R0.2: the shared Rust reader -- fixture + edge controls, export map, unparseable-Rust red (needs cargo)
    "gates.native_dormancy",  # R0.2: Rust half of P3 -- D1/D2/M1 RED arm 3, GREEN twin 0, fail-closed (needs cargo)
    "gates.conclusion_protocol",  # C5: row reds, the verdict/aggregate refusals, the prose control  # POLICIES.md manifest: derivation reconciles, committed copy in sync, drift never worsens
    "gates.perf_baseline",  # 022 T001 wiring check: baseline parses + scorer discriminates (cheap; never measures)
    "gates.amdahl_gate",  # specs/008 Gate Zero / 022 S6: the three reds, then the neuter-and-measure ceiling reading
    "substrate.lake_bridge",  # 022 T005b: bridge round-trip red on a constructed temp lake (never the real home)
    "substrate.lake_segments",  # 022 T005: seal round-trip + CRC red on a constructed temp store (never the real home)
    "substrate.lake_index",  # 022 T007: pointer-index round-trip + watermark persistence + divergence red (temp db)
    "substrate.episode_index",  # 022 T102 (R1) P3: index equals the exact scan, None trap refused, tail fold (temp lake)
    "instruments.recall_audit",  # 022 R1 audit: NO __main__ -- import smoke only; behaviour pinned by its tests (ARC 6 G1)
    "instruments.aii_stage_a",  # AII stage A (O-3): RA-1 (+red), RA-2 x4, RA-3 on the stack fixture, Shapley, selection, pins; no brain
    "instruments.aii_confirm",  # AII stage B (Fold 20): decision table at alpha_1, E3 + RD-3/RD-3b on the stack fixture; no brain
    "instruments.aii_o6_design",  # AII O-6 P1 design arithmetic, stdlib: derives section 4 + seeded Monte Carlo (~3 s) (ARC 6 G1)
    "gates.lake_rebuild_gate",  # 022 T008: rebuild equality + planted-divergence red + lake-tracking control (temp)
    "gates.reservoir_rebuild_gate",  # D14 / P4d: reservoir rebuilt from its lake record; byte-flip red + tracking control (temp)
    "substrate.lake_migrate",  # 022 T009: per-tag identity migration + unknown-tag red (constructed multi-tag lake)
    "substrate.lake_engine",  # 022 T010-i: retention/disposition registries agree + constructed flood red
    "engine.learner_records",  # P4b: integer, text and pair keys come back through JSON; bad rows refused
    "engine.signal_ring",  # 022 T011: journaller replay A/B + loud-loss overrun red on scratch rings
    "reservoir.kernel_state",  # 022 T013: SoA alignment/contiguity + scratch-lake round-trip + refusal reds
    "reservoir.kernel_tick",  # 022 T014: delay-ring arrival + T=1==T=4 train equality + imbalance + refusals
    "gates.determinism_gate",  # 022 T015: f32-diverges/int64-agrees control arms + a thread pair (full sweep in CI --assert)
    "gates.replay_gate",  # 022 T017: G5 resume byte-identical + omit-positions/mismatch refusals + re-seed divergence control
    "engine.wiring_manifest",  # 022 T018: five checks + constructed reds + NIR-HDF5 round-trip on a scratch manifest
    "gates.manifest_gate",  # 022 T019: committed-artifact checks + divergence/join/region reds through the gate's verdict path
    "engine.report_channel",  # 022 T034: dark-record honesty + moving strength + release + determinism
    "instruments.episode_driver",  # 022 T035: port drives + trial structure/oracle + G5 restore + refusals
    "sensorimotor.afferent_boundary",  # 022 T036: sentinel->MISSING + 014-normalizer reuse + proprio neuter A/B
    "sensorimotor.efferent_boundary",  # 022 T037: passage counting + paired copy-cut charge + missing-body honesty
    "instruments.port_charge_probe",  # 022 T021: sensitivity flip + specificity hold + margin varied-vs-frozen separation
    "instruments.pool_ir",  # G1C-NEW POOL-IR: l_ir, the 80% rule, the 0.02 cut, floor-half-up counts, three-element seeds; controls pinned by tests
    "instruments.g1c_real_pool",  # G1C-NEW v26 real pool: pin refusal, red (i) identical arms, red (ii) Settled derivation, no-impulse twin, leak-only zero drive
    "instruments.ci1_driver",  # CI1 v6 driver: R schedule at E's count, replay store M per class deterministic
    "instruments.ci1_preseed",  # CI1 v6 s2 pre-seed table: every row names an existing planted test, OWED rows disclosed
    "instruments.g9_recut_run",  # G9 re-cut: planted join refuses G9_POOL_WIDTH_CHANGED, planted pool mismatch/restore note VOID, planted teaching read E_RET_TAUGHT
    "instruments.g9_arms",  # G9 arms: unbuilt arms refuse by name, A10 on a gate-ignoring brain refuses G9_A10_SLEPT, A0/A10T sleep
    "instruments.g9_path_arms",  # G9 path arms: a read shuffle moves every text at chance label share; one text alone and a brain with no percept unit refuse
    "instruments.g9_wiring_freeze",  # G9 A11 + A8: a changed line reads as drift, a flat response, an over-full column wiring and an unregistered wiring refuse by name
    "instruments.g9_feed_controls",  # G9 A2/A6/A9/A0-shuf: a twin taught, a reader never trained and a moved return row refuse by name; weights come back
    "instruments.g9_shams",  # G9 O3 shams: a sham that changes a signal, a planted hook that changes none and a silent path refuse by name
    "instruments.g9_screen",  # G9 screen: a seed under the hold, a rehearsal on another problem and a missing row refuse by name
    "instruments.g11_cost",  # G11 cost instrument: planted dense path, size-refusing restore and O(N^2) cost flagged; clean twins not
    "instruments.g11_scale_run",  # G11 scale run: planted dropped/edited grown record REFUSED, extra tick CONTINUATION_DIFFERS, dense tick, MemoryError MACHINE, unguarded home refused; twins pass
    "instruments.growth_confirm",  # G3 growth confirmation: an unclaimed seed, learned units before the freeze and a missing row refuse by name
    "instruments.grow_on_failure",  # G3 grow on failure: a check that disagrees with the truth stays and counts as not passed
    "instruments.shared_home",  # G3 shared brain: two crashes end a problem, a kill ends it only without progress
    "instruments.curiosity_pick",  # curiosity's picker: a problem waits until one idea fits all its lessons and it holds enough
    "instruments.combined_skill",  # skills by night: one pair of old answers that explains every lesson is found, none is not
    "instruments.hidden_step",  # hidden steps: two of them are found when one rule explains every lesson, none when no rule does
    "instruments.problem_overlap",  # guard across problems: a lost right answer is told from one that was wrong, every fixture overlaps
    "instruments.training_core_check",  # training core judge: the engine's own step passes, one weight a rounding step off and an unexposed seed refuse
    "instruments.p9e_ab",  # P9e A/B reading: tail/mean/teeth/B-learned bars and reds R1/R3/R5/R6/R8/R10/R11 fire on planted cases, clean twins pass
    "instruments.ci1_store_audit",  # CI1 v6 s3.8 census: unlisted stores and missing known positives reported
    "instruments.ci1_census",  # CI1 v6 R-L5 census: holds on the tree, a planted wake-tick reader reds
    "instruments.ci1_ledger",  # CI1 v6 ledger: past-class items red at all 3 sites, R replay exempt, replay outside R red
    "instruments.ci1_eval",  # CI1 v6 eval: an unfitted grower yields None, never a default class
    "instruments.ci1_arms",  # CI1 v6 arms: six arms, one body, fixed-size arms need L_peak, refusals
    "instruments.ci1_stream",  # CI1 v6 stream: 10 disjoint tasks over 20 classes, seed blocks inside the cap, learner-only recordings
    "instruments.ci_in_readout",  # G1C-NEW readout: category, rounded argmax, SD = 0 rule, control recurrence, fresh ridge; known answers pinned by tests
    "instruments.g1c_sequential",  # G1C-NEW design: registered boundaries, the cap null rule, the pilot cut and its one output field, futility mdes
    "instruments.g1c_records",  # G1C-NEW records: bare gate-literal lines, bad sha/units/disposition refused; every line also run through the real gate parsers by its tests
    "instruments.rpe_charge",  # E1b: planted-learning/harm/null controls, MET/VOID status, 3 fixtures, exact mde, neuter scope; no brain
    "instruments.sleep_pruner_census",  # G6 T114 (a): static census = section 1 table + C1 reds, C2, decision branches, C25
    "instruments.joint_mask_search",  # G6 T114 (b): mask_digest, C7-C10, C22, C26 on the planted fixture
    "instruments.g6_mask_binding",  # G6 T114 (b) integration: real domain, reversible apply, work meter, durable judgment, C1-d planted minimum
    "instruments.g6_rem_v2_prereg",  # G6 T114 (e): REM v2 screen driver: pinned aii_confirm blob by hash, fixture v1+C, STAGED plan
    "instruments.g6_legacy_adapters",  # G6 T114 A6: whole-unit reversible overlays for the legacy census populations
    "instruments.g6_posed_binding",  # G6 T114 (b) posed binding: no-old-problem refusal, own-units domain, staged refit leaves live actors untouched (planted red)
    "instruments.sleep_pressure",  # G6 T114 (c): rescheduling budget, C12, A6 shuffle, A7 C23/C24, carrier
    "engine.staged_sleep_bout",  # G6 T114 (e): one-RNG redo, C16, C17, C19, pauses, carriers
    "instruments.replay_hydration",  # R2 T103: verdict rules + every-seed reds + INVALID-seed refusal on planted records, no brain
    "instruments.sleep_mask_apply",  # G6 T114 P4: sleep_mask_prepared producer + commit + the applied_mask check's four O_mask reds
    # G6 (owner answer #1038): the STATIC all-eligible-circuit census. Bare invocation is its own source-only self-check -- AST over the three driver classes, eight in-src P8 criteria, no Brain, no home, no lake
    "instruments.eligible_circuit_census",
    "faculties.interoceptive_integration",  # 022 T021a: deviation-from-self salience + frozen-baseline red + habituation
    "gates.envelope_hash_gate",  # 022 T021b: live five-file control + tamper/stale-approval/unbaselined reds
    "gates.region_charge_gate",  # 022 T022: registration-never-greens + constructed attribution + non-diverged-charges-nothing
    "gates.atlas_node_gate",  # 022 T024: constructed-phantom red + 7 reference-rule probes incl. both landing false-positives
    "gates.selfcheck_cache",  # carry-forward cache (envelope v3): dependency-flip + poison-refusal + envelope + FAIL-never-carries reds, plus the roster-split / data-input / named-env / tree-scanner precision reds and their key-invariance controls
    "gates.safety_envelope",  # THE five approval-gated brainstem files: assert code and SECURITY.md still name the same five
    "sensorimotor.ingest_guard",  # outside-data content boundary: licence deny-by-default + injection flagging
    "sensorimotor.hf_stream",  # streamed HF datasets -> features; offline self-check (no network, no datasets dep)
    "sensorimotor.ophys_ingest",  # D-R0 2.1/2.4: licence / bytes / dirty-tree / lake-write reds on a synthetic .mat in a temp git repo; no data, no lake
    "sensorimotor.organoid_ingest",  # OG1 Stage 0: five refusal gates (licence, bytes, index, time units, exact depositor raster), each red on a synthetic HDF5 fixture; no download, no lake
    "faculties.region_coherence",  # C1 batch-3: cross-region Kuramoto coherence + integration -> ignition bias
    "growth.basic_components",  # Brain-Cog-adopted composition interface (node + local-rule + connection palette)
    "growth.similarity_sized_growth",  # Brain-Cog SCA-adopted: novelty-sized recruit cap + frozen-expert reuse
    "instruments.world_red_probe",  # specs/022 W3: 7 wiring reds (pinned constant dead, absent != zero, 4dp decisive, refit gap arithmetic)
    "gates.move_gate",  # specs/022 G8 G-R8: the diff engine's constructed reds (bare); the tree reds run per stage with --self-check --mover
]
# RESEARCH â€” benchmarks / storage / KG demos (research/), run with root on PYTHONPATH.
RESEARCH = [
    "reasoning.dense_associative_memory",
    "reasoning.sparse_distributed_memory",
    "reasoning.spiking_som",
    "reasoning.spiking_ssm",
    "reasoning.mcr_hdc",
    "reasoning.stats_bounds",
    "reasoning.eprop",
    # "reasoning.polychronization" -> PROMOTED to CORE as "faculties.polychronization" (2026-08-04)
    "reasoning.triplet_stdp",
    "reasoning.weight_perturbation",
    # durable never-forget chat: contradiction reasoning, Hebbian skill wiring, autonomous scholarly
    # enrichment, and the lake-backed chat (all self-checks are deterministic + OFFLINE).
    "reasoning.lake_reason",
    "reasoning.autonomous_enrich",
    "reasoning.spike_chat_lake",
    "reasoning.train_of_thought",
    "reasoning.concept_reflection",
    "reasoning.model_builder",
    # the 5 Gf inducers COMBINED (not merged) into one file: reasoning.gf
    "reasoning.gf",
    # HONEST held-out RPM bench (rendered rasters -> spiking component perception -> derived cells),
    # replacing the old grammar self-test: 80% measured vs 12.5% chance, broken controls near chance.
    # (reasoning.arc_diagnostic is deliberately NOT here -- a ~27 s offline instrument, covered by
    # tests/test_arc_diagnostic.py; the smoke gate stays fast.)
    "reasoning.reasoning_cortex",  # MoE router: ~8 dead reasoning studies made live on the converse path
    "reasoning.derivation",  # multi-hop transitive DEDUCTION (proof-carrying BFS over taught facts)
    "reasoning.reasoning_compose",  # MULTI-STEP composition over the MoE router (bounded expert grammar)
    "reasoning.pc_abduction",  # ABDUCTION (min-free-energy cause selection) + Pearl 3-step counterfactual
    "reasoning.rpm_solver",  # spiking NVSA Raven's-matrix solver: role-filler + example->rule induction (Gf)
    "reasoning.raven_bench",  # honest RPM benchmark (synthetic tasks + failing random control)
    "reasoning.vsa_synthesize",  # OUT-OF-GRAMMAR Gf: synthesizes novel rules as VSA spike-op programs (no fixed menu)
    "reasoning.semantic_memory",  # W6: VSA meaning-based recall (paraphrase-invariant, beyond the lexical crc32 gate)
    "reasoning.pragmatics",  # W8: speech-act recognition + Gricean implicature + indirect-request detection
    "reasoning.impact_analysis",  # pre-mutation blast radius (harness LSP principle, native ast + graphify) -> self-build prefers surgical changes
    "reasoning.ar_spiking_lm_serve",  # forward-only Spiking-RWKV serve: order-sensitive logprob (the BLiMP lever)
    "reasoning.self_improve",
    "reasoning.godel_machine",
    # the two OUTSIDE yardsticks the depth ceilings are measured against. Both SKIP-with-notice when
    # their dataset is not downloaded (data/ is gitignored), so CI stays green either way -- which is
    # also why neither can be treated as a regression test for the ceilings it measures.
    "reasoning.arc_bench",  # ARC-AGI: exact-match pass@2 over 800 tasks; controls must score ~0
    "reasoning.blimp_bench",  # BLiMP: 67 paradigms x 1000 minimal pairs; chance 50%, human 88.6%
    "reasoning.arc_solver",  # test-time program synthesis over 2-D grids (object DSL + iterative deepening)
    "reasoning.arc_scene",  # Gf Phase-2 perceptual VOCABULARY: extensible attribute/relation registry (palette/morph/topo/shape-eq/align) over components() -- measurement only, feeds the Phase-3 mint
    "reasoning.arc_mint",  # Gf Phase-3 MINT: hypothesize out-of-closure primitives from arc_scene + memorization-resistant functional induction (LOO-validated); held-out metric
    "reasoning.arc_residual",  # Design B: the induced descriptor alphabet the mint selects over
]
# TORCH/NUMPY-GATED CORE -- modules that import a heavy numeric dep (torch or numpy); run ONLY where
# it is importable and SKIPPED-with-notice otherwise, so the pure-stdlib CI matrix + the in-process
# pytest purity asserts (which require NO numpy/torch in sys.modules) stay green. torch is an optional
# extra ([gpu]/[train]). growth.ng_snn is the original documented exception; the BRAIN TIER
# (engine.brain the unified brain + growth.neurogenesis_engine) is the user-authorized relaxation
# of the zero-dep-core rule for "the best-performing brain" -- the zero-dep core still runs with no
# torch (Brain degrades to its deterministic narrator + no growth). SpikeGPT was SCRAPPED (v3.77): no
# imported language model; conversation is the narrator + the brain-native faculties.language_acquisition
# (numpy predictive-coding + local plasticity, gated here so it never pollutes the pure in-process test).
TORCH_GATED = [
    "growth.ng_snn",
    "growth.candidate_lifecycle",  # G3 P2: seed 9000 fingerprint byte-identical, reversed tie-break red, prune
    "readout.grid_answer",  # GA/GB 2026-12-15: lossless frame, refusal, learning off on tests, neuter differs
    "readout.online_readout",  # L1c: delta beats batch-only on a drifting chain, sign flip below, neutered bit-identical
    "readout.growable_readout",  # PROMOTED 2026-08-11 (#10 lane 4b): grow-preservation 1.9e-06, freeze retention delta (8.4s)
    "engine.brain",
    "growth.neurogenesis_engine",
    "faculties.language_acquisition",
    "sensorimotor.eprop_nmnist",  # PROMOTED 2026-08-12 (PROMOTE lane 4/4): N-MNIST e-prop perception encoder; bare check ~6s CPU incl torch import
    "sensorimotor.eprop_shd",  # PROMOTED 2026-08-13 (specs/013 C3): SHD e-prop audio perception encoder, the auditory twin
    "plasticity.eprop_kernel",  # NEW 2026-08-13 (specs/013 C4): the ONE e-prop engine both encoders import; two demonstrated reds
    "reasoning.schema_induction",
    "instruments.gap4_cap_printer",  # GAP4 step 7: planted check, then the cap 28 via pool_selection (imports torch)
    "instruments.growth_stop_copy_read",  # promoted 2026-12-10: planted twin replay (engine -> torch)
    "instruments.g3_learnability_classify",  # promoted 2026-12-10: its three reds (learner -> torch)
    "instruments.retention_fresh_block",  # promoted 2026-12-10: go refusal + one-object switch (torch)
    "instruments.widening_runs",  # promoted 2026-12-10: one diagnostic cell on seed 47400 (pool -> torch)
    "instruments.gap4_refusal_count",  # GAP4 step 11: planted lake census + torn tail untouched (imports neurogenesis_engine -> torch)
    "training.many_brains",  # training core 2026-12-27; NO __main__ -- import smoke only; tests/test_many_brains.py pins it to the engine byte for byte
]
# NENGO-GATED -- the Nengo bridge (infra.nengo_bridge) exposes the NEF/LIF/spiking substrate to
# Nengo (sim + NengoLoihi deploy target); it imports `nengo` (optional). Run only where nengo is
# importable, SKIPPED-with-notice otherwise (its own __main__ also self-SKIPs). Zero-dep core unaffected.
NENGO_GATED = ["infra.nengo_bridge"]

# [train]-extra modules (torchvision at module top, the recorded P7 adjudication: torchvision is
# REJECTED for core because a bare pip resolve replaces the cu128 torch with the CPU build -- see
# instruments/snn_mnist_stdp.py's docstring). Run only where torchvision is importable (the gate
# env carries torchvision+cu128), SKIPPED-with-notice otherwise (CI's torch-tier job installs no
# extras, so these skip there -- same contract as NENGO_GATED). Added 2026-08-11 with the
# deep_stdp-lineage promotions (#10 lane 2).
TRAIN_GATED = [
    "instruments.snn_mnist_stdp",  # PROMOTED 2026-08-11 (lane 2a): the Diehl-Cook rule hub (full real train, GPU, 58.8s)
    "instruments.deep_stdp",  # PROMOTED 2026-08-11 (lane 2b): library mechanics check; DEEPSTDP_RUN=1 = the full 8-min benchmark
    "instruments.deep_stdp_latency",  # PROMOTED 2026-08-11 (lane 2c): latency machinery mechanics; DSLATENCY_RUN=1 = the full 6.6-min benchmark
    "instruments.developmental_loop_brain",  # PROMOTED 2026-08-12 (lane 4e): wiring mechanics (~5s); DLB_RUN=1 = the full 5.8-min measurement
]

# The repo root, for resolving ARTIFACT_GATED paths regardless of the cwd the runner was invoked from.
_ROOT = os.path.dirname(os.path.abspath(__file__))

# ARTIFACT-GATED: module -> the repo-relative input it cannot run without.
#
# For a module whose self-check needs a gitignored binary that NOTHING in the tree can produce. Such a
# module must still raise rather than bare-return when its input is missing (a bare return exits 0 and
# is scored PASS -- a gate that cannot fail), so the decision to tolerate the absence is made HERE,
# once and visibly, as a skip that is COUNTED SEPARATELY and never folded into the pass tally.
#
# Writing the producer removes entries from this dict. That is the fix; this is the accounting.
#
# EMPTY as of 2026-07-29, and by the fix rather than by giving up on it: the sole entry was
# `faculties.percept_surprise` -> `models/nmnist_pack.npz`, one of the two perception packs that had five
# reader sites and no producer. `training/make_packs.py` is now that producer -- it rebuilds
# nmnist_pack.npz and shd_pack.npz from tonic, byte-for-byte identical to the artifacts every
# perception number in this repo was measured against (verified: 0 of 8,878,080 and 0 of 17,920,000
# cells differ, crc32 0xb1bd2e57 / 0xaca9f8b2). A fresh clone can satisfy the gate, so it should have
# to. The mechanism stays for the next artifact that genuinely has no producer.
ARTIFACT_GATED = {}


def _torch_ok():
    # torch is a core dependency, so this is normally True and TORCH_GATED runs. It stays a probe
    # rather than an assumption only so a broken install fails with a clear skip notice instead of 6
    # confusing import errors. The NORD_TORCH=0 off-switch was removed 2026-07-29: skipping the torch
    # tier on demand was the zero-dependency rule's last mechanism, and that rule was retired
    # 2026-07-20 when torch became unconditional in pyproject.
    try:
        import torch  # noqa: F401

        return True
    except Exception:
        return False


def _nengo_ok():
    try:
        import nengo  # noqa: F401

        return True
    except Exception:
        return False


def _train_ok():
    # torchvision is the [train]-extra discriminator (snntorch is core); where it is absent the
    # TRAIN_GATED modules cannot even import (module-top import, the recorded deliberate shape).
    try:
        import torchvision  # noqa: F401

        return True
    except Exception:
        return False


_TORCH = _torch_ok()
_NENGO = _nengo_ok()
_TRAIN = _train_ok()
MODULES = (
    CORE
    + (TORCH_GATED if _TORCH else [])
    + (NENGO_GATED if _NENGO else [])
    + (TRAIN_GATED if _TRAIN else [])
    + RESEARCH
)


def _assert_tiers_agree_with_regions():
    """A GOVERNED module may not sit in RESEARCH, and every governed module must be registered.

    RESEARCH runs out-of-process and is outside the CORE + TORCH_GATED set whose subprocess runs
    coverage measures (the in-process pytest copy of that set is retired). So a module that is in
    `REGIONS`/`TORCH_TIER` but listed in RESEARCH *looks* governed at every surface -- right
    directory, REGIONS entry, p4c count falling -- while never being held to the CORE bar. Nothing
    detected that, because each half is individually correct.

    WHY THIS EXISTS, and the count that earned it. Two promotions landed this defect:
    `faculties.open_world_loop` (2026-08-11) and `reasoning.snn_moe_classifier` -> cortex/
    (2026-08-13). The second was caught only because someone happened to read which list the entry
    was in; the first had sat governed-but-out-of-process for two days. A census over REGIONS x the
    tier lists then found exactly ONE remaining (open_world_loop) -- so the class is real, recurring,
    and small enough to close. Output when this check landed: 1, now 0.

    Reachable red: move any REGIONS entry into RESEARCH, or delete a governed module's tier entry.
    Both raise here. (The census that produced this first reported a SECOND finding,
    `infra.nengo_bridge` "registered nowhere" -- a FALSE POSITIVE from its own incomplete tier
    list, which did not know NENGO_GATED existed. Hence `_ALL_TIERS` below is built from every tier,
    not an enumerated guess: a checker with an incomplete denominator manufactures findings.)
    """
    try:
        from snn_data_lake import REGIONS, TORCH_TIER
    except Exception:  # pragma: no cover - import guard raises on a GIL build; not this check's job
        return

    governed = {f"{r}.{m}" for r, mods in REGIONS.items() for m in mods}
    governed |= {f"{r}.{m}" for r, mods in TORCH_TIER.items() for m in mods}
    _ALL_TIERS = set(CORE) | set(TORCH_GATED) | set(NENGO_GATED) | set(TRAIN_GATED) | set(RESEARCH)

    in_research = sorted(governed & set(RESEARCH))
    assert not in_research, (
        "GOVERNED modules registered in RESEARCH -- they run out-of-process and escape the "
        f"in-process battery set while every other surface calls them governed: {in_research}"
    )
    unregistered = sorted(governed - _ALL_TIERS)
    assert not unregistered, (
        f"governed modules in NO run_selfchecks tier -- they are never self-checked: {unregistered}"
    )


_assert_tiers_agree_with_regions()


def latch_in_window(mtime, w0, w1):
    """True iff the E-STOP sidecar's mtime falls inside the running check's own wall-clock slot.

    Attribution rule (chip task_100cb4d5, adjudicated 2026-08-31): batteries had attributed a
    found latch to whatever check's slot it SURFACED in -- existence alone -- which named
    innocent checks: only an arm-driving process tree writes this file (so101_arm owns it),
    and a straggler from an earlier check's tree can leave one during a later check's slot or
    a carried stretch. So a latch is attributed to the running check ONLY when its mtime sits
    inside [w0, w1]; anything else prints as a background straggler, unattributed, instead of
    the runner inventing a name. The counted adjudication record (three batteries' sets, the
    13-run standalone sweeps) lives in the commit that landed this, not here -- re-derive,
    never cite.

    Disclosed limits, each measured: (a) a straggler writing INSIDE the window is
    indistinguishable from the check's own write -- the window NARROWS the smear (inter-slot
    gaps, carried stretches, the first slot), it cannot erase it; full attribution needs
    writer identity inside the latch, which is envelope-owned and out of runner scope.
    (b) NTFS mtime can lag time.time() by ~1 ms, so both boundaries are soft at millisecond
    scale. (c) subprocess.run(capture_output=True) drains pipes to EOF, so it WAITS for
    grandchildren that inherit stdio -- only a grandchild spawned with detached stdio can
    outlive its slot; the straggler class is narrow, not generic. VERDICT SCOPE: this
    variance was never a determinism-contract violation -- the contract binds the substrate
    tick and G5 replay (docs/POLICIES.md, THE DETERMINISM CONTRACT); battery-runner REPORTING
    sits outside it, and the defect was the report naming innocent checks.
    """
    return w0 <= mtime <= w1


def _sweep_latch(latch, m, w0, w1, latch_left, latch_stray):
    """The classify-and-remove step after every LIVE check: read the sidecar's mtime BEFORE
    removing it, then attribute (latch_left) or report unattributed (latch_stray) by
    latch_in_window. Extracted so the attribution WIRING is testable against a real file --
    the pre-fix defect (attribution by existence alone) lived exactly here. TWO production
    call seams consume it (run_all's and run_all_in_process's per-check calls); neither is
    driven by a test, both are stated in the test, and the in-process seam was run-verified
    end-to-end 2026-08-31 (a sentinel-home --in-process run attributed the one real
    latch-leaver in-slot with the sentinel left untouched)."""
    if not os.path.exists(latch):
        return
    latch_mtime = os.path.getmtime(latch)  # read BEFORE remove
    os.remove(latch)
    if latch_in_window(latch_mtime, w0, w1):
        latch_left.append(m)
    else:
        # surfaced during m's slot but written outside it -- see latch_in_window
        latch_stray.append(f"{m}@{latch_mtime - w0:+.1f}s")


def _latch_report_lines(latch_left, latch_stray):
    """The sidecar report, ONE formatter for both runners (subprocess and in-process) so the
    two paths cannot drift into different claims about the same signal."""
    lines = []
    if latch_left:
        lines.append(
            f"GATE-HOME E-STOP SIDECAR left by {len(latch_left)} check(s) and cleared between "
            "checks (a check that exits stopped is information, not a defect; "
            "attribution is mtime-in-slot -- latch_in_window): " + ", ".join(latch_left)
        )
    if latch_stray:
        lines.append(
            f"GATE-HOME E-STOP SIDECAR cleared {len(latch_stray)} time(s) with mtime OUTSIDE "
            "the running check's slot -- background straggler from an earlier arm-driving "
            "check's process tree, UNATTRIBUTED (slot-it-surfaced-in@mtime-offset-from-that-"
            "slot-start): " + ", ".join(latch_stray)
        )
    return lines


@contextlib.contextmanager
def _gate_home(home=None):
    """Point NORD_HOME at the runner's shared isolated home for the duration, then RESTORE the
    caller's value -- never a bare pop of a value that was set (substrate.home records why: a
    bare pop deletes the caller's own isolation). What the 2026-08-31 probe established: home()
    and so101_arm._latch_path() read NORD_HOME at USE time (set-after-import redirects, re-set
    re-resolves), so this redirects every home()-derived path resolved INSIDE the span. What it
    does NOT cover, said plainly: a thread or atexit handler resolving home() AFTER the span
    exits reads whatever the caller's env then holds -- which is why run_all_in_process spans
    its WHOLE loop with one gate and the --in-process CLI dispatch sets the env at PROCESS
    scope (atexit fires after every context manager has restored). Distinct from
    substrate.home.throwaway_home(), which gates a FRESH temp dir per use; this points at the
    runner's one SHARED home so persistence checks can prove persistence (the _ENV rationale)."""
    prev = os.environ.get("NORD_HOME")
    os.environ["NORD_HOME"] = home or _HOME  # home: a per-check fresh home (run_all_in_process)
    try:
        yield
    finally:
        if prev is None:
            os.environ.pop("NORD_HOME", None)
        else:
            os.environ["NORD_HOME"] = prev


# H1 (2026-09-02, owner decision O3): the six `tools/` gates ran only in the CI lint job,
# which has been dark since 2026-08-20 -- `p4c_ratchet --assert` had NO local execution path
# (audit section 8 rank 10). This stage gives every tools gate one, so `run_selfchecks` is
# the whole local gate. Never carried, never run --in-process (a frozen bundle ships no tools/).
TOOLS_GATES = [
    ["tools/p4c_ratchet.py", "--assert"],
    ["tools/p6_gate.py", "--assert"],
    ["tools/dependency_ledger.py", "--assert"],
    ["tools/red_reachability.py", "--assert"],
    ["tools/red_reachability.py", "--self-check"],  # R0.2b Rust NO_RED arms (r02b-verdict)
    ["tools/citation_guard.py"],
    ["tools/doc_command_guard.py", "--assert"],
]


def run_tools_gates(gates=None, emit=print):
    """Run the tools/ gates as subprocesses in the isolated env; return the failed names.

    The red is reachable by construction and asserted by tests/test_run_selfchecks_tools_stage.py:
    a gate argv that exits non-zero comes back in the failed list, one that exits zero does not."""
    gates = TOOLS_GATES if gates is None else gates
    failed = []
    for argv in gates:
        t0 = time.perf_counter()
        r = subprocess.run(
            [sys.executable, *argv],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=_ENV,
            cwd=_ROOT,
        )
        ok = r.returncode == 0
        name = "tools/" + os.path.basename(argv[0])
        emit(f"{'PASS' if ok else 'FAIL'}  {name}  [{time.perf_counter() - t0:.1f}s]")
        if not ok:
            failed.append(name)
            emit(((r.stdout or "")[-2000:] + (r.stderr or "")[-2000:]).strip())
    emit(f"{len(gates) - len(failed)}/{len(gates)} tools gates passed")
    return failed


# Run state, not a roster (an annotated assign, so selfcheck_cache's splitter keeps it in the hash):
# every module a --battery --carry run carried, both halves (the record's count).
CARRIED: list[str] = []


def _carry_env_key():
    """The store sub-directory for --battery --carry: interpreter build, Py_GIL_DISABLED, every
    installed distribution and version, the native extension's bytes and the BLAS/OpenMP thread
    variables. The cache key itself holds the interpreter tag and (for its readers) the extension,
    but not the installed packages (its blind spot 3); keying the store closes that for batteries:
    any change starts an empty store, so nothing carries across it. Same parts as PR 119's env_key."""
    import hashlib
    import importlib.machinery
    import platform
    import sysconfig
    from importlib import metadata

    dists = sorted(f"{d.metadata['Name']}=={d.version}" for d in metadata.distributions())
    pkg = os.path.join(_ROOT, "src", "snn_data_lake")
    native = []
    for name in sorted(os.listdir(pkg)):
        if name.startswith("_native") and name.endswith(
            tuple(importlib.machinery.EXTENSION_SUFFIXES)
        ):
            with open(os.path.join(pkg, name), "rb") as fh:
                native.append(f"{name}:{hashlib.sha256(fh.read()).hexdigest()}")
    threads = [f"{v}={os.environ.get(v, '')}" for v in _THREAD_VARS]
    parts = [sys.version, sys.platform, platform.machine()]
    parts += [f"Py_GIL_DISABLED={sysconfig.get_config_var('Py_GIL_DISABLED')}", *dists]
    parts += [*(native or ["native:none"]), *threads]
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()[:16]


_THREAD_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")


def _under_live_home(path):
    """True when `path` is, or is inside, the live home by EITHER spelling substrate/home.py's guard
    uses (expanduser, and the OS-resolved profile, which a decoy HOME/USERPROFILE cannot move); an
    unreadable OS profile counts as live (fail-closed). `path` need not exist yet."""
    from snn_data_lake.substrate import home as h

    p = h._resolve(path)
    try:
        lives = [h._default_live_home(), os.path.join(h.os_profile_dir(), ".snn_data_lake")]
    except Exception:
        return True
    for live in lives:
        try:
            h._refuse_if_live(p, h._resolve(live), contains=False)
        except h.LiveHomeRefused:
            return True
    return False


def _battery_carry_cache(store):
    """The carry cache for `--battery --carry`. NORD_HOME is left out of its key: --battery sets it
    to this runner's fresh temp home (and every check runs under its own), so keeping it in the
    global NORD_* envelope would flip every key every run and nothing would ever carry. Every
    other NORD_* variable stays global."""
    from snn_data_lake.gates.selfcheck_cache import SelfcheckCache

    env = {k: v for k, v in os.environ.items() if k != "NORD_HOME"}
    return SelfcheckCache(store_path=store, env=env)


def run_all(carry=False, modules=None, store=None):
    """Every module in `modules` (default MODULES) as an isolated subprocess, then the tools gates.
    `store` is the carry cache file (None: the cache's default path)."""
    mods = MODULES if modules is None else modules
    if not _TORCH:
        # torch is a CORE dependency, so this is a BROKEN INSTALL, not a supported configuration.
        # The old message said "zero-dep matrix stays green" and reassured the reader that skipping
        # 6 modules was fine -- true while the zero-dependency rule existed, misleading since it was
        # retired. Left as a skip rather than promoted to a hard failure because that is a separate
        # decision with its own blast radius; the message now says what the skip means.
        for m in TORCH_GATED:
            print(
                f"SKIP  {m}  (torch NOT IMPORTABLE -- broken install: torch is a core dependency)"
            )
    if not _NENGO:
        # nengo genuinely IS optional (the [nengo] extra), so this skip is a supported path.
        for m in NENGO_GATED:
            print(f"SKIP  {m}  (nengo not importable -- optional [nengo] extra not installed)")
    # --carry (specs: the owner-authorized carry-forward cache, 2026-08-21): a PASS whose
    # ENTIRE static import closure, the data files / named env vars / root-package roster /
    # tree surface its closure reads, and the global envelope are byte-identical to a prior
    # green on this host is CARRIED -- a hash verification, never a skip. LOCAL batteries only: nothing
    # in .github/ passes --carry, and exit-certification batteries must not either. Any
    # FAIL in a carrying run is re-run FULL before diagnosis (the cache's own banner and
    # gates/selfcheck_cache.py's docstring carry the full blind-spot disclosure).
    cache = None
    carried = []
    sys.path.insert(0, "src")
    if carry:
        from snn_data_lake.gates.selfcheck_cache import SelfcheckCache

        cache = SelfcheckCache() if store is None else _battery_carry_cache(store)
        print(cache.banner())
    # T037a hygiene: a self-check that E-STOPs its So101Arm and exits leaves the DURABLE latch
    # sidecar in this run's SHARED isolated home; the next subprocess (a different pid) would
    # honour it and come up frozen -- the shared-home sequence coupling, made safety-shaped.
    # Cleared between checks, and SAID: the check that left it is named -- but ONLY when the
    # latch mtime falls inside that check's own wall-clock slot (latch_in_window; a straggler
    # from an earlier arm-driving check's tree is reported unattributed, never named). The
    # real brain's home is never touched by THIS path (NORD_HOME=_HOME rides in _ENV for the
    # child's whole lifetime). The --in-process runners carry their own gates since 2026-08-31
    # (_gate_home per call + a loop-wide span + a process-scope set at the CLI dispatch --
    # three scopes because the per-call gate alone does not cover stragglers that outlive a
    # call; each scope is named where it lives).
    from snn_data_lake.brainstem.so101_arm import ESTOP_LATCH  # the ONE spelling, in the envelope

    latch = os.path.join(_HOME, ESTOP_LATCH)
    latch_left, latch_stray = [], []
    if os.path.exists(latch):
        os.remove(latch)
        print("GATE-HOME E-STOP SIDECAR from a previous run cleared before this battery")
    failed, artifact_skipped = [], []
    for m in mods:
        missing = ARTIFACT_GATED.get(m)
        if missing and not os.path.exists(os.path.join(_ROOT, missing)):
            # ARTIFACT-GATED, added 2026-07-29. A module's own self-check should RAISE when its input
            # artifact is absent -- printing SKIP and bare-returning exits 0 and is scored PASS on exit
            # status alone, which is a CORE gate entry that cannot fail. But when nothing in the tree
            # can produce that artifact, the correct raise turns the whole suite red on every fresh
            # clone for a reason no contributor can act on.
            # So the decision is made HERE, once, visibly, instead of by a bare-return inside the
            # module: a missing artifact is an explicit SKIP that is COUNTED SEPARATELY and never
            # folded into the pass tally. The module keeps its raise for the case that actually
            # matters -- the artifact is present but unreadable. ARTIFACT_GATED is empty today (the
            # perception packs it was built for now have a producer); this stays for the next one.
            print(f"SKIP  {m}  (missing artifact {missing} -- no producer exists in this tree)")
            artifact_skipped.append(m)
            continue
        if cache is not None:
            hit = cache.consult(m)
            if hit is not None:
                saved = float(hit.get("secs", 0.0))
                print(
                    f"CARRY {m}  (inputs unchanged; passed {hit['when']}, {saved:.1f}s not re-spent)"
                )
                carried.append(saved)
                CARRIED.append(m)
                continue
            # the miss is attributed, so a battery log says WHY each module re-ran
            print(f"RERUN {m}  ({cache.why(m)})")
        cmd = [sys.executable, "-m", f"snn_data_lake.{m}"]  # every module runs as a package module
        t0 = time.perf_counter()
        w0 = time.time()  # wall-clock slot start -- latch mtimes compare against THIS clock
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env=_ENV)
        secs = time.perf_counter() - t0
        w1 = time.time()
        ok = r.returncode == 0
        # the wall-clock rides on every line so a battery log IS the per-module histogram
        # (the battery-speed research needed one and none existed), and the cache stores it
        # so a later carry can say what it did not spend -- measured, never claimed.
        print(f"{'PASS' if ok else 'FAIL'}  {m}  [{secs:.1f}s]")
        _sweep_latch(latch, m, w0, w1, latch_left, latch_stray)
        if not ok:
            failed.append(m)
            sys.stderr.write(r.stdout[-2000:] + r.stderr[-8000:] + "\n")
        elif cache is not None:
            import datetime

            cache.record(m, datetime.datetime.now().isoformat(timespec="seconds"), secs)
    ran = len(mods) - len(artifact_skipped)
    print("=" * 56)
    if carried:
        # the split is stated, never folded: "N passed" where some were carried would be
        # the coverage-shaped silence PROVENANCE exists to prevent. live = everything not
        # carried, INCLUDING failures (the first form subtracted failed from live and
        # under-reported live runs by exactly the failure count -- review minor, fixed)
        live = ran - len(carried)
        print(
            f"{ran - len(failed)}/{ran} self-checks passed "
            f"({len(carried)} CARRIED on hash-verified unchanged inputs, "
            f"{sum(carried) / 60:.1f} min of live time not re-spent; "
            f"{live} run live of which {len(failed)} failed)"
        )
    else:
        print(f"{ran - len(failed)}/{ran} self-checks passed")
    if artifact_skipped:
        # Printed as its own line, not merged into the total, so "277/277" can never quietly mean
        # "276 ran and one was skipped".
        print(f"ARTIFACT-SKIPPED ({len(artifact_skipped)}): " + ", ".join(artifact_skipped))
    for line in _latch_report_lines(latch_left, latch_stray):
        print(line)
    tools_failed = run_tools_gates()
    if tools_failed:
        print("FAILED (tools gates): " + ", ".join(tools_failed))
    if failed:
        if carried:
            print(
                "CARRY-RUN FAIL PROTOCOL: rerun this battery WITHOUT --carry before "
                "diagnosing -- a carried-run red is not evidence until the full run "
                "confirms it (shared-home sequence coupling is a disclosed blind spot)."
            )
        print("FAILED: " + ", ".join(failed))
    return not failed and not tools_failed


def run_one_in_process(mod, home=None):
    """Run one module's self-check IN-PROCESS via runpy, capturing its output. Returns (ok, text).

    run_all() uses subprocesses, which is the better isolation and stays the default. This exists for
    one situation subprocesses cannot serve: a frozen PyInstaller build has no interpreter to spawn,
    so `python -m snn_data_lake.<mod>` is unavailable and the packaged app would otherwise have no way
    to verify that the core it bundled is actually runnable.

    sys.argv is isolated to [mod] so a module sees no stray caller flags -- several modules dispatch on
    argv (spike_telemetry_hub runs its CLI when given any, control_panel used to run --smoke on none),
    and leaking the parent's arguments would silently run the wrong entry point.

    NORD_HOME is isolated per call (_gate_home, added 2026-08-31): until then a check run
    through THESE runners hit the operator's REAL ~/.snn_data_lake -- the exact hazard
    run_all's _ENV exists to prevent -- and an E-STOP sidecar landed there uncleared (the
    pytest in-process sibling was never exposed: tests/conftest.py's _hermetic_home has
    isolated it since 2026-07-31). The gate covers home()-derived paths resolved DURING the
    call; a straggler thread or atexit handler outliving the call resolves the CALLER's env,
    so a caller wanting run-wide or process-wide isolation owns it (run_all_in_process spans
    its loop; the --in-process dispatch sets the env at process scope).
    """
    import io
    import runpy
    from contextlib import redirect_stderr, redirect_stdout

    buf = io.StringIO()
    saved_argv = sys.argv
    sys.argv = [mod]
    try:
        with _gate_home(home), redirect_stdout(buf), redirect_stderr(buf):
            runpy.run_module(f"snn_data_lake.{mod}", run_name="__main__")
        return True, buf.getvalue()
    except SystemExit as e:  # a module may sys.exit(0) on success
        # what a real interpreter treats as success, for every code a self-check actually raises:
        # None, or anything PyLong_Check accepts (an int SUBCLASS: bool, an IntEnum) that equals
        # zero. SystemExit(0.0) and a numpy integer are not PyLong, so a real process prints them
        # and exits 1 -- they must FAIL here too (Codex MAJOR 1; bfix3 MINOR 4: the old
        # `type(code) in (int, bool)` refused an IntEnum zero). Not exact at the edges (Opus n1):
        # SystemExit(2**32) exits 0 for real (status truncated) but FAILs here -- the safe side --
        # and an int subclass overriding __eq__ can disagree; no self-check raises either.
        code = e.code
        return (code is None or (isinstance(code, int) and code == 0)), buf.getvalue()
    except BaseException as e:  # AssertionError / any self-check failure
        return False, f"{buf.getvalue()}\n{type(e).__name__}: {e}"
    finally:
        sys.argv = saved_argv
        _drop_own_caches(f"snn_data_lake.{mod}")


def _drop_own_caches(name):
    """Empty the function caches of the module just checked. A `__main__` block that calls its module by its
    own name (capacity_family: a build records functions by module) leaves it imported, so what its
    caches hold outlives the check: 9 neurons, which amdahl_gate then counted beside its own brain's
    (battery of 2026-12-23). A check whose cache sits in `__main__` leaves nothing; this makes them alike."""
    for obj in list(getattr(sys.modules.get(name), "__dict__", {}).values()):
        if callable(getattr(obj, "cache_clear", None)) and getattr(obj, "__module__", None) == name:
            obj.cache_clear()


def _rearm_guard():
    """Re-arm the live-home tripwire and the span's NORD_HOME. Called before EACH in-process check: a
    check that pops SNDL_LIVE_HOME_GUARD / NORD_HOME (and does not restore) would otherwise run every
    later check disarmed -- with NORD_HOME gone, home() falls back to the live lake (bfix3 MAJOR 2)."""
    os.environ["SNDL_LIVE_HOME_GUARD"] = "1"
    os.environ["NORD_HOME"] = _HOME


def run_all_in_process(emit=print, modules=None, store=None):
    """Every CORE (+ TORCH_GATED when torch imports) module's self-check, in-process, each in its own
    temp working directory (so a check's ./data writes never land in the checkout). True iff all
    passed. See run_one_in_process. Owner 2026-10-19 (option A): this is the battery's ONE self-check
    run, under coverage; it replaced tests/test_selfchecks.py's in-process copy, and the subprocess
    isolation run (run_all) is CI's.

    Carries the same E-STOP sidecar discipline as run_all (added 2026-08-31): pre-clear, a
    per-check _sweep_latch against the isolated home, and the shared report lines -- until
    then a latch left by a check run this way sat in the operator's real home, uncleared and
    unattributed. The WHOLE loop runs inside one _gate_home() span, so inter-check windows
    and threads outliving a single check still resolve the isolated home; atexit handlers
    fire after this function returns, which is the --in-process dispatch's process-scope set.
    `store` (selected batteries only, `--battery --carry`) carries a PASS from the SAME in-process
    form when the module's cache key is unchanged (gates/selfcheck_cache.py); its own file, so a
    subprocess PASS never carries here.
    If the arm stack cannot import (a frozen bundle without MuJoCo -- the case this runner
    exists for), the sweep is disabled LOUDLY and the checks still run: so101_arm is the only
    latch writer, so no in-process check can write one either in that configuration."""
    try:
        from snn_data_lake.brainstem.so101_arm import ESTOP_LATCH  # ONE spelling, in the envelope
    except Exception as e:  # pre-diff this import would have aborted the runner with no output
        ESTOP_LATCH = None
        emit(
            f"E-STOP sidecar sweep DISABLED: arm stack unimportable ({type(e).__name__}: {e}); "
            "no in-process check can write a latch without it (so101_arm is the only writer)"
        )
    latch = os.path.join(_HOME, ESTOP_LATCH) if ESTOP_LATCH else None
    latch_left, latch_stray = [], []
    import tempfile

    mods = CORE + (TORCH_GATED if _TORCH else []) if modules is None else list(modules)
    failed, carried = [], []
    cache = None
    if store is not None:
        cache = _battery_carry_cache(store)
        emit(cache.banner())
        emit(
            "IN-PROCESS CARRY: a carried check does not run in this interpreter, so a leak into or "
            "out of it through process state is not exercised (sequence coupling, as above)"
        )
    # home()'s live-lake tripwire, armed for the whole in-process run (Codex re-review MAJOR 2): a check
    # that pops NORD_HOME and calls home() is REFUSED instead of falling back to ~/.snn_data_lake --
    # the guard the retired pytest copy had through PYTEST_CURRENT_TEST.
    prev_guard = os.environ.get("SNDL_LIVE_HOME_GUARD")
    os.environ["SNDL_LIVE_HOME_GUARD"] = "1"
    try:
        with _gate_home():
            if latch and os.path.exists(latch):
                os.remove(latch)
                emit(
                    "GATE-HOME E-STOP SIDECAR from a previous run cleared before this in-process run"
                )
            cwd = os.getcwd()
            for m in mods:
                # one scratch dir per check: its cwd AND its fresh NORD_HOME (as the retired pytest copy
                # had via conftest's _hermetic_home) -- no home state carries between checks or across
                # runs. Between checks (and for stragglers) NORD_HOME still points at the shared _HOME
                # span, and its stale E-STOP latch is pre-cleared there. Cross-module PROCESS-global
                # leaks (env, RNG, singletons) stay visible: every check shares this interpreter.
                if cache is not None:
                    hit = cache.consult(m)
                    if hit is not None:
                        emit(f"CARRY {m}  (inputs unchanged; passed {hit['when']})")
                        carried.append(m)
                        CARRIED.append(m)
                        continue
                    emit(f"RERUN {m}  ({cache.why(m)})")
                _rearm_guard()
                scratch = tempfile.mkdtemp(prefix="selfcheck-")
                home = os.path.join(scratch, "home")
                os.makedirs(home)
                os.chdir(scratch)
                try:
                    w0 = time.time()
                    ok, out = run_one_in_process(m, home=home)
                    w1 = time.time()
                    if ESTOP_LATCH:
                        _sweep_latch(
                            os.path.join(home, ESTOP_LATCH), m, w0, w1, latch_left, latch_stray
                        )
                finally:
                    os.chdir(cwd)
                    left = _rmtree_report(scratch)
                if left:
                    emit(
                        f"run_selfchecks: could not remove {len(left)} path(s) of {m}'s scratch "
                        f"{scratch}: {left[:3]}"
                    )
                emit(f"{'PASS' if ok else 'FAIL'}  {m}")
                if not ok:
                    failed.append(m)
                    emit(out[-8000:])
                elif cache is not None:  # back in the repo cwd, after the scratch is gone
                    import datetime

                    cache.record(m, datetime.datetime.now().isoformat(timespec="seconds"), w1 - w0)
    finally:
        if prev_guard is None:
            os.environ.pop("SNDL_LIVE_HOME_GUARD", None)
        else:
            os.environ["SNDL_LIVE_HOME_GUARD"] = prev_guard
    emit("=" * 56)
    emit(
        f"{len(mods) - len(failed)}/{len(mods)} core self-checks passed (in-process)"
        + (f", {len(carried)} CARRIED on hash-verified unchanged inputs" if carried else "")
        + (f"   FAILED: {', '.join(failed)}" if failed else "")
    )
    if failed and carried:
        emit("CARRY-RUN FAIL PROTOCOL: rerun this battery WITHOUT --carry before diagnosing")
    for line in _latch_report_lines(latch_left, latch_stray):
        emit(line)
    return not failed


# CORE self-checks whose own timed measurement NOISE-REFUSES under parallel load. The battery runs the
# self-checks concurrently with pytest; these run AFTER both finish, serially (`--timing-only`), while
# `--battery --defer-timing` runs everything else. The union of the two runs is exactly `--battery`.
# Roster from ONE incident (2026-10-19), not a census. Other CORE self-checks with wall-clock asserts
# that still run under the overlap, margins measured at the B3 closing review (Opus n8):
# substrate/binlog.py:708 speedup > 5 (357x-835x); instruments/prior_drift_harness.py:1701 < 60 s
# (3.4 s); sensorimotor/spike_preprocessing.py:329 precomputed < on-the-fly (8 epochs vs 1).
TIMING_DEFERRED = ["gates.amdahl_gate"]


def battery_partition(defer_timing=False, timing_only=False):
    """(in-process, subprocess) module lists for --battery: together exactly MODULES, disjoint.

    defer_timing drops TIMING_DEFERRED from both halves; timing_only keeps ONLY TIMING_DEFERRED, in the
    in-process half (the subprocess half is then empty). A TIMING_DEFERRED entry outside the
    in-process set would be silently dropped by timing_only, so that raises instead."""
    in_proc = CORE + (TORCH_GATED if _TORCH else [])
    rest = [m for m in MODULES if m not in set(in_proc)]
    stray = [m for m in TIMING_DEFERRED if m not in in_proc]
    if stray:
        raise ValueError(f"TIMING_DEFERRED entries not in the in-process set: {stray}")
    if timing_only:
        return [m for m in in_proc if m in TIMING_DEFERRED], []
    if defer_timing:
        in_proc = [m for m in in_proc if m not in TIMING_DEFERRED]
    return in_proc, rest


def main(argv=None):
    """The CLI dispatch, returning the exit code (a function so the flag wiring is testable)."""
    argv = sys.argv if argv is None else argv
    if "--list" in argv:
        print("\n".join(MODULES))
        return 0
    # ONE mode per run, and --defer-timing only beside --battery: a one-token typo in the battery
    # script must refuse, never run a narrower set and exit 0 (closing review m2)
    modes = [f for f in ("--battery", "--in-process", "--timing-only", "--carry") if f in argv]
    # --carry beside --battery: SELECTED batteries only (owner 2026-12-17, "Do all those changes";
    # POLICIES, the selected-battery amendment), and only with --carry-store=<dir> OUTSIDE the
    # live home, so a battery never writes the cache's default ~/.snn_data_lake path
    store = next((a.split("=", 1)[1] for a in argv if a.startswith("--carry-store=")), None)
    battery_carry = sorted(modes) == ["--battery", "--carry"]
    if (
        (len(modes) > 1 and not battery_carry)
        or ("--defer-timing" in argv and "--battery" not in modes)
        or (battery_carry != bool(store))
    ):
        sys.stderr.write(
            f"run_selfchecks: incompatible flags {modes}; use one of --battery [--defer-timing] "
            "[--carry --carry-store=<dir>], --in-process, --timing-only, --carry" + chr(10)
        )
        return 2
    if "--timing-only" in argv:
        # the TIMING_DEFERRED half of --battery: in-process, same guard/home/latch discipline
        os.environ["NORD_HOME"] = _HOME
        return 0 if run_all_in_process(modules=battery_partition(timing_only=True)[0]) else 1
    if "--in-process" in argv:
        # PROCESS-scope isolation: atexit handlers registered by in-process checks fire after
        # every context manager has restored, so the env must still point at the gate home
        # when they run. This process exits right after, so no restore is owed.
        os.environ["NORD_HOME"] = _HOME
        return 0 if run_all_in_process() else 1
    if "--battery" in argv:
        # Owner 2026-10-19 option A, as the battery's ONE self-check stage: CORE + TORCH_GATED once,
        # in-process (cross-module leak detector, coverage, the frozen-exe runpy path); every OTHER
        # MODULES tier (RESEARCH, NENGO_GATED, TRAIN_GATED -- they need the repo-root cwd and were
        # never in the in-process set) once as subprocesses; then all TOOLS_GATES. Nothing twice,
        # nothing dropped (Codex closing report on the fold, MAJORs 1+2). --defer-timing leaves
        # TIMING_DEFERRED out; `--timing-only` is the rest, so the two runs together are --battery.
        os.environ["NORD_HOME"] = _HOME
        in_proc, rest = battery_partition(defer_timing="--defer-timing" in argv)
        if battery_carry:
            if _under_live_home(store):
                sys.stderr.write(f"run_selfchecks: --carry-store {store} is in the live home\n")
                return 2
            # the in-process loop changes cwd per check; one sub-directory per runtime key
            store = os.path.join(os.path.abspath(store), _carry_env_key())
            os.makedirs(store, exist_ok=True)
            CARRIED.clear()  # a second main() in one process counts only its own carries (B)
            ok_in = run_all_in_process(modules=in_proc, store=os.path.join(store, "inproc.json"))
            ok_rest = run_all(carry=True, modules=rest, store=os.path.join(store, "subproc.json"))
            # the closing record's count: policy_manifest --certify --selfchecks-carried N
            print(f"SELFCHECKS CARRIED {len(CARRIED)}")
            return 0 if ok_in and ok_rest else 1
        ok_in = run_all_in_process(modules=in_proc)
        ok_rest = run_all(modules=rest)
        return 0 if ok_in and ok_rest else 1
    return 0 if run_all(carry="--carry" in argv) else 1


if __name__ == "__main__":
    sys.exit(main())
