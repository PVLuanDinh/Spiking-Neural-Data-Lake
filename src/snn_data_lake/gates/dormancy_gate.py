"""Policy-3 dormancy gate -- no part of the brain may remain SILENTLY dormant.

Policy 3 (user, 2026-07-24): "every part of the brain must never remain dormant; all present AND
future builds must be wired and utilized appropriately." This gate MECHANIZES that, the same way
brain_atlas mechanizes "every module on disk is in the map": it builds the static import graph over
snn_data_lake, computes which REGIONS/TORCH_TIER modules are REACHABLE from the live-behaviour roots
(the autonomous tick) or a shipped console entrypoint, and ASSERTS that every brain module is either
REACHABLE or explicitly EXEMPT (with a reason). A new build that is never imported by any live path
and is not exempted FAILS this self-check in CI -- so dormancy cannot ship silently.

Honest framing (this is the guard that keeps Policy 3 from manufacturing theater): reachability proves
a module is IMPORTED by a live path; it does NOT prove the module's output changes behaviour. "Utilized
appropriately" (does the wire actually charge behaviour) is proven separately, per faculty, by the
runtime neuter-A/B probe (`tools/charge_probe.py`) during a wiring wave -- too expensive for CI. So
this gate is the CHEAP first tier (catch built-but-never-imported); the A/B is the second tier.

(That citation read `scratchpad/smoke_drive_charge.py` until 2026-08-04. `scratchpad/` is gitignored,
so the file named here as the runtime instrument is ABSENT FROM A CLONE -- the same dead citation
POLICIES.md records correcting in its own text and in this file, where it survived. It is the exact
defect `tools/citation_guard.py`'s narrow rule exists for, and the guard does not catch it here
because a prose mention is outside its STRICT scope. The tracked instrument is `tools/charge_probe.py`.)

The EXEMPT allowlist is the honest record of "not reachable from a live path, and why": every entry is
one of four dispositions -- "retire" (superseded, pending deletion in a Policy-2/3 wave), "wire"
(valuable, pending a verify-first wiring wave), "scale-retest" (unwired after a null, awaiting one 10x
re-test; null_scale_gate.exempt_problems decides the entry and it expires before the next pushed arc), or "permanent" (legitimately not on the live tick:
[train]-tier offline trainers, benchmark/measurement harnesses, arm/GUI/serve entrypoints reached only
by a console script, or a faculty awaiting a prerequisite such as a real sensor). The gate FAILS if a
brain module is neither reachable nor exempt; it also reports (soft) any EXEMPT entry that has since
become reachable (retire the exemption) so the list shrinks honestly as waves land.

A row may also carry an EXPIRY: a specs/022 tasks.md row id, as a third element. Once that row is
ticked ([X] or [x]) in tasks.md (the plan's own completion signal, the file conclusion_protocol reads) with the
module still unreachable, the gate REDS, so "wire it before the row closes, else delete it" is mechanical (launcher
D-90, enforcer #7333). The key fails CLOSED: an expiry id that names no tasks.md row, or a tasks.md
that cannot be read, is itself a red, on every audit and not only after the tick.

  python -m snn_data_lake.gates.dormancy_gate   # (also run by run_selfchecks.py)
"""

import ast
import os

from snn_data_lake import REGIONS, TORCH_TIER, TRAIN_TIER, module_path
from snn_data_lake.gates import ast_cache, conclusion_protocol, null_scale_gate

_PKG = "snn_data_lake"
_PKG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # .../snn_data_lake

# canonical path per governed basename, over all three live tables (both annexes are brain modules,
# 2026-08-11: +TRAIN_TIER). G8 S1e (P2): derived from module_path(), the package's ONE
# basename-to-path mapping, which this gate used to compute a second time; basenames are unique
# (G8 invariant 3), so the two agreed entry for entry and one survives.
_CANON = {
    m: module_path(m) for t in (REGIONS, TORCH_TIER, TRAIN_TIER) for ms in t.values() for m in ms
}
BRAIN_MODULES = set(_CANON.values())

# The live-behaviour roots (the autonomous brain) + the shipped console-script entrypoints. A brain
# module reachable from ANY of these is "wired"; reachable only from tests/__main__ is dormant.
_LIVE_ROOTS = (
    f"{_PKG}.engine.brain",
    f"{_PKG}.engine.live_brain",
    f"{_PKG}.engine.autonomous_loop",
    f"{_PKG}.faculties.reentrant_workspace",
)
_ENTRYPOINTS = (  # pyproject [project.scripts] + the always-on daemon's in-package deps
    f"{_PKG}.infra.demo",
    f"{_PKG}.sensorimotor.live_arm",
    f"{_PKG}.sensorimotor.closed_loop",
    f"{_PKG}.infra.cockpit",  # THE frontend (served by the daemon); replaced control_panel
    f"{_PKG}.sensorimotor.web_ingest",
    f"{_PKG}.infra.nengo_bridge",
    f"{_PKG}.infra.region_wiring",  # the daemon charges faculties through this registry
)

# The S6 panel's dated correction, appended VERBATIM to both kernel `wire` rows. It is a SUCCESSION,
# never a rewrite: each row keeps its earlier reading word for word, because a row that quietly swaps
# in a new justification erases the evidence that the old one was wrong -- the discipline those two
# rows already apply to their own T064/T066/T070 reading. Full entries: evidence/s6-kernel-wire.md
# S3.7 (C1, C2, C3, C6, C8, C11, C12, C20, C21, C27).
_S6_PANEL_CORRECTION = (
    "CORRECTED 2026-09-09 (PANEL FOLD; everything above is kept VERBATIM). "
    "(1) T062 PLACES NO UNITS. PLAN-FINAL scopes its H01 ingest to the c3 SYNAPSE GRAPH composed "
    "onto growth/cortical_prior.py (:649-651), its decision table reads 'placement has no reader' "
    "(:774, :290), and its own same-arc dated note names GROWTH as the placer -- 'T062's OTHER "
    "reader stands unchanged (growth placing units at scale)' (:653-655); ~16k is a measured "
    "INGEST MILESTONE only (~5.0 MB at 302 B/unit, three orders under the 64 MB binding width; "
    "evidence/s2-state-per-unit.md 61-63, tasks.md T065). T062's own pre-registration DOES define "
    "an ingested population -- a KernelState + Synapses built from the H01 graph, off the live "
    "tick, consumed by T063 -- but this row's consumer is the first population ON THE TICK, which "
    "T062 does not put there. The live consumer is THE FIRST TICK POPULATION AT OR ABOVE N*, which "
    "today only growth can produce; T062 supplies the prior, not the population. This row is now "
    "dated to that CONDITION and not to a task id -- the third naming of this clause in two days "
    "-- so it names a measurable state that discharges itself instead of a row whose landing would "
    "leave it stale again. "
    "(2) N* by the profile derivation 2,504-2,828 across the five recorded readings (2,565 on the "
    "quiet extra), by the neuter derivation 642-6,316 (1,788 on the quiet extra), the two "
    "1.43-4.40x apart across those five (a panel re-read on a loaded host read 1.34). Each is its "
    "upstream statistic restated in width units -- N*_profile = K*((1-s)/s)*N with s the "
    "profiler's object-path share, N*_neuter = K*((1-c)/c)*N with c the Amdahl ceiling, "
    "K = tol/(1-tol) -- so the neuter's N* inherits the ceiling's 95% band, which is unbounded "
    "above on every determinate seed (seed 0 boot maps to [2,049, +inf), seed 1 to [2,045, +inf)); "
    "seed 2 boot's 642 is that formula at its INDETERMINATE ceiling 0.049. A POINT ESTIMATE at one "
    "measured width, its bound direction UNTESTED (c_u is measured at one width; the LOWER-bound "
    "reading holds only while the object path grows at most linearly in N). The committed "
    "'2,500-6,300 / 1.5-2.5x' above dropped seed 2 boot's 642 and 4.40 and the quiet extra's 1,788 "
    "and 1.43 while keeping 2,828 from that same boot reading; no single reading rule produced it. "
    "(3) THE CEILING, restated as what reproduces: measured at the deployed width (177-189 live "
    "LIF units) BELOW WHAT THE INSTRUMENT RESOLVES -- 0.005 raw on the two determinate recorded "
    "seeds (bands to 0.015), 0.017 on an UNREGISTERED quiet re-read of seed 0 (band to 0.038); the "
    "point estimate is not stable across readings (six panel re-readings of the same seeds read "
    "-0.03 to +0.03) and is NOT quotable as a number; the instrument's own matched A/A null reads "
    "0.01-0.03 run to run; every determinate 95% band's upper bound sits far under the 0.15 bar. "
    "The clause '95% bands inside 0.04' above is WITHDRAWN -- it is a property of one unlogged "
    "reading, and five of six fresh determinate bands breach it. Per-reading table: "
    "evidence/s6-kernel-wire.md S3.2. "
    "(4) The DECLINE, the 0.15 bar and this row's disposition are UNCHANGED by all of it."
)

# ------------------------------------------------------------------------------------------------
# EXEMPT: brain modules that are legitimately NOT reachable from a live path, each with a disposition
# and a reason. Dispositions: "retire" (pending deletion), "wire" (pending a verify-first wave),
# "permanent" (train-tier / benchmark / entry-serve / awaiting-prerequisite), "scale-retest" (P8 null-scale:
# a null awaiting its one 10x re-test, checked by null_scale_gate, expires before the next pushed arc). The gate shrinks this
# list as Policy-3 waves land; a "retire"/"wire" entry that outlives its wave is a standing TODO.
# ------------------------------------------------------------------------------------------------
# key = module basename (unique across REGIONS per brain_atlas); value = (disposition, reason[, expiry]).
# expiry (optional) = a specs/022 tasks.md row id; ticked with the module unreachable -> "expired", asserted.
EXEMPT = {
    "feed_readout": (
        "wire",
        "G3 reservoir/direct/random first-spike segment plumbing and paired-U rule; "
        "same-label-neuron teaching consumer remains unbound. Retire this exemption "
        "after measured consumer wiring; fixture reachability is not a charge claim. "
        "The reservoir join seam (join_fed_unit, leave_joined_unit, rebuild_joined_pool; G3 grow, launcher D-90) "
        "lives here too, with R4's copy-read-commit join and leave and replay_reader_leaves (2026-12-05, no live "
        "caller until the posed reader binding of the steps 6-8 thread; mark_left and replay_reader_leaves "
        "have no real target until readout widening R2 exists; same owner and retire condition). OWNER: T117a, binding the reservoir join into the live grower (it ticks "
        "before G9's first pilot and gates it; launcher D-92). RETIRE CONDITION: the module is "
        "reachable when T117a ticks (GrowthLoop's admission calls the join and its restart "
        "rebuilds the joined pool and feed), otherwise the seam is DELETED. A call site proves "
        "a caller, not a charge (P3 honesty guard a): the charge is G9's own neuter-A/B. "
        "2026-12-17 PR 102 (lens A+B): the F5 join law moved to growth/feed_law.py (live through "
        "bind_engine's check_feed_law; feed_readout re-exports it); the T117a seam stays here, unreachable.",
        "T117a",
    ),
    "rpe_charge": (
        "permanent",
        "E1b's governed measurement harness (record evidence/e1b-rpe-harm.md, FROZEN before any run): the neuter arms for "
        "ValenceLearner.learn and the `_plan_w` update (that update and its nudge are deleted by T125, E1d route (iii); on a "
        "head without `_plan_w` every arm refuses by name, so E1b/E1c/E1d are read on their pinned bases c1df3887 / ee224e50 / "
        "c4c10b28), the tier pin, the replay, the compare and cross-tier rules. A campaign "
        "instrument like g5_part_d_reading: it patches ONE live learning rule (ValenceLearner.learn; the `_plan_w` rule is deleted) in-process, instance-scoped (only the positive-control `pc` arm stubs PrefrontalExecutive.top_down_bias class-wide, rotating the bound arm's own PFC vector by one and passing every other instance through), all restored on exit, and "
        "adds no rule and no tick path. Consumers: run_selfchecks (its brain-free self-check), tests/test_rpe_charge.py and the "
        "E1b campaign CLI (`python -m snn_data_lake.instruments.rpe_charge run|replay|compare|cross|fixture`), which the integrator "
        "runs once on the pushed head of the engine arc; never on a tick. Decided after E1d (H-P1 HARM MET, look 10): the harm "
        "disposition deleted the `_plan_w` rule it measured (T125), not this harness. Retire this row when no E1b/E1c/E1d record "
        "still needs a replay on its pinned base (the records are closed, or T126's replacement row supersedes them).",
    ),
    "pool_ir": (
        "permanent",
        "G1C-NEW's POOL-IR delay-line controls and trace rule (PREREG-NEW.md section 4, frozen sha256 555fe10d...20e8 (v26)): a governed "
        "measurement instrument, not a mechanism. It builds two feed-forward banks on a harness-built Synapses (delays 8..40 ticks, "
        "which KernelLsmPool cannot carry) and reads the 0.02 / 80% impulse-response rule, so the registered controls can fire "
        "before any CI-IN datum; it adds no learning rule and no tick path and is never reached from a live root. Consumers: "
        "tests/test_pool_ir.py, run_selfchecks (its brain-free self-check) and the G1C-NEW campaign harness "
        "(the production POOL-IR measurement on KernelLsmPool: NOT BUILT yet, it is built in the following commits and does not exist at the commit that adds this row). This row is an instrument "
        "row, not the dormancy EXEMPT the owner ruled out for the nulled implementation (D-472, (d)). Retire this row when "
        "the G1C-NEW record (NULL-RECORD, RUN-RECORD or PASS) is closed and no replay needs the controls.",
    ),
    "g1c_real_pool": (
        "permanent",
        "G1C-NEW's measurement on the brain's own pool (PREREG-NEW v26, frozen sha256 555fe10d...20e8, sections 0a, 4, 6): the "
        "Carried / Settled / NoRec arms driven by the CI-IN input map, the real-pool POOL-IR (zero-start and warmed, zero-drive and "
        "driven) and ENCODER-IR. A governed measurement instrument, not a mechanism: it builds pools through make_reservoir / "
        "make_pool and adds no learning rule and no tick path, and is never reached from a live root. Consumers: "
        "tests/test_g1c_real_pool.py, run_selfchecks (its synthetic-drive self-check) and the G1C-NEW campaign run (T129). "
        "This row is an instrument row like pool_ir, not the dormancy EXEMPT the owner ruled out for the nulled implementation "
        "(D-472, (d)). Retire this row when the G1C-NEW record (NULL-RECORD, RUN-RECORD or PASS) is closed and no replay needs it.",
    ),
    "ci1_driver": (
        "permanent",
        "CI1's per-task driver (CI1 PREREG v6, frozen sha256 1ee6d48e...d408, s3, s4, 0b 8c): builds one task's brain from "
        "the arm table, feeds recordings with break_chain then set_class_target, interleaves arm R's replay, waits for a "
        "refit and evaluates last. A governed measurement instrument, not a mechanism, never reached from a live root. "
        "Consumers: tests/test_ci1_driver.py, run_selfchecks and the CI1 campaign (T130). Retire with CI1's terminal record.",
    ),
    "ci1_preseed": (
        "permanent",
        "CI1's pre-seed case harness (CALIBRATION-EXPECTED s1-s2): maps each pre-seed case and red tag to its planted test "
        "and prints anchored OK/FAIL/OWED lines plus one summary. A governed measurement instrument, not a mechanism, never "
        "reached from a live root. Consumers: tests/test_ci1_preseed.py, run_selfchecks and the CI1 calibration script. "
        "Retire with CI1's terminal record.",
    ),
    "g11_scale_run": (
        "permanent",
        "G11 scale run (evidence/g11-cost/SCALE-RUN-DESIGN-1216.md): a scratch brain whose reservoir is planted at n units "
        "through the brain's own restore path, timed through ticks, joins, saves and fresh-process restarts. A governed "
        "measurement instrument, not a mechanism, never reached from a live root. Consumers: tests/test_g11_scale_run.py "
        "and run_selfchecks.",
    ),
    "g11_cost": (
        "permanent",
        "G11 / T142's cost instrument (evidence/g11-cost/PREREG-G11-DRAFT.md): constructs the reservoir, reader and "
        "save/restore at each pool size in a scratch home and fits per-unit slopes and exponents. A governed measurement "
        "instrument, not a mechanism, never reached from a live root. Consumers: tests/test_g11_cost.py and run_selfchecks.",
    ),
    "g9_recut_run": (
        "permanent",
        "G9 re-cut run driver (evidence/LIFTING-AMENDMENT-1214.md s3, s5): the pilot-row G9_POOL_WIDTH_CHANGED check, "
        "E-RET's pool and learning-OFF reds and its fresh-process read, in scratch homes only. A governed measurement "
        "instrument, not a mechanism, never reached from a live root. Consumers: tests/test_g9_recut_run.py and run_selfchecks.",
    ),
    "g9_arms": (
        "permanent",
        "G9 re-cut arms (g9-campaign-prereg-DRAFT.md 2.1, 2.3): A0, A7, A10 and A10's transparency twin teach on the "
        "grower's posed loop and sleep through Brain.tick, for g9_recut_run.run_row in scratch homes only. A governed "
        "measurement instrument, not a mechanism, never reached from a live root. Consumers: tests/test_g9_arms.py and run_selfchecks.",
    ),
    "g9_wiring_freeze": (
        "permanent",
        "G9 controls (g9-campaign-prereg-DRAFT.md 2.1, 2.3): A11 (whole-engine freeze), A11-planted, A8-imp, A8-rand and "
        "the drawn reference A8-rule, run by g9_arms.G9Arm in scratch homes only; the three wiring arms are off (WIRING is "
        "None). A governed measurement instrument, not a mechanism, never reached from a live root. Consumers: "
        "tests/test_g9_wiring_freeze.py and run_selfchecks.",
    ),
    "g9_feed_controls": (
        "permanent",
        "G9's feed and source controls (g9-campaign-prereg-DRAFT.md 2.1, 2.2): A2 and A6 pose A0 on a matched random growth "
        "source, A9 and A0-shuf re-read A0's saved brain with other reader weights, through g9_arms' Control hook in scratch "
        "homes only. A governed measurement instrument, not a mechanism, never reached from a live root. Consumers: "
        "tests/test_g9_feed_controls.py and run_selfchecks.",
    ),
    "g9_shams": (
        "permanent",
        "G9's O3 shams (g9-campaign-prereg-DRAFT.md 2.2, 3.4): the hooks of A1, A2, A3c, A3a and A4 passing the signal unchanged, and "
        "a planted twin of each, through g9_arms' Control hook in scratch homes only. A governed measurement instrument, not "
        "a mechanism, never reached from a live root. Consumers: tests/test_g9_shams.py and run_selfchecks.",
    ),
    "g9_path_arms": (
        "permanent",
        "G9's path arms (g9-campaign-prereg-DRAFT.md 2.1): A1, A4 and its shuffled control, A0c, A3c, A0a and A3a, each "
        "A0's pose with one path of the posed read changed, for g9_arms in scratch homes only. A governed measurement "
        "instrument, not a mechanism, never reached from a live root. Consumers: tests/test_g9_path_arms.py and run_selfchecks.",
    ),
    "g9_screen": (
        "permanent",
        "G9's screen driver (g9-first-counted-run-SIGNOFF-DRAFT-1223.md S5): four arms per seed through g9_recut_run.run_row "
        "in scratch homes only, locked by HOLD until the growth confirmation passes. A governed measurement instrument, not "
        "a mechanism, never reached from a live root. Consumers: tests/test_g9_screen.py and run_selfchecks.",
    ),
    "growth_confirm": (
        "permanent",
        "G3's growth confirmation driver (plan r4, 2026-12-23): poses one new problem per unit source on copies of one "
        "saved brain, in throwaway homes only, and reads the pre-registered verdict. A governed measurement instrument, not "
        "a mechanism, never reached from a live root. Consumers: tests/test_growth_confirm.py and run_selfchecks.",
    ),
    "grow_on_failure": (
        "permanent",
        "G3's grow-on-failure driver (g3-grow-on-failure-ROW-1223.md r3): runs exam.v1 on three test-only problems in "
        "throwaway homes and counts right and wrong first growth decisions. A governed measurement instrument, not a "
        "mechanism, never reached from a live root. Consumers: tests/test_g3_grow_on_failure.py and run_selfchecks.",
    ),
    "shared_home": (
        "permanent",
        "G3's shared-brain driver (g3-five-word-shared-home-DESIGN-1223.md r3): marks a throwaway home's ledger under "
        "amendment (p). A governed measurement instrument, not a mechanism, never reached from a live root. "
        "Consumers: tests/test_g3_shared_budget.py and run_selfchecks.",
    ),
    "curiosity_pick": (
        "wire",
        "Curiosity's picker (curiosity-pick-DESIGN-1228-r3.md, signed by A and B 2026-12-28): which unsolved problem of a "
        "list night practice teaches next, after the web questions that are due. Off by default, throwaway homes only; its one caller, shared_home.night_practice, "
        "is itself never reached from a live root. Consumers: tests/test_curiosity_pick.py and run_selfchecks. A list run used "
        "it on 2026-12-29 (five practice brains). The owner is asked by 2027-05-15 whether list nights may run on the living "
        "brain, also if growth is still closed there; goes by 2027-05-31 on a no, or when A and B find something that does "
        "the job better (P2). Without an answer it stays off, and A and B set the next look.",
    ),
    "combined_skill": (
        "wire",
        "Combined skills by night: when the answers of exactly one pair of solved problems explain a new problem's lessons, "
        "the brain gets the group that hears them (growth/pairs_group.py). Off by default, throwaway homes only; its one "
        "caller, shared_home.night_practice, is itself never reached from a live root. Consumers: "
        "tests/test_combined_skill.py and run_selfchecks. Used and ends like curiosity_pick above (asked by 2027-05-15).",
    ),
    "hidden_step": (
        "wire",
        "Hidden steps by night (hidden-step-DESIGN-1229.md): when no old answer explains a new problem, but one rule made of "
        "two simple steps does, night practice teaches these first and then combines them. A counting program finds them. Off "
        "by default, throwaway homes only; its one caller, shared_home.night_practice, is itself never reached from a live "
        "root. Consumers: tests/test_hidden_step.py and run_selfchecks. Used and ends like curiosity_pick above (asked by "
        "2027-05-15).",
    ),
    "problem_overlap": (
        "permanent",
        "The guard across problems (overlap-guard-PLAN-1228.md, row P5b): teaches one problem beside solved ones that share "
        "its sentences, in throwaway homes only, and reads what changed. A governed measurement instrument, not a mechanism, "
        "never reached from a live root. Consumers: tests/test_problem_overlap.py and run_selfchecks.",
    ),
    "training_core_check": (
        "permanent",
        "The training core's judge (training-core-same-answers-RULE-1227.md): records whole engine attempts on exposed "
        "seeds in throwaway homes and refuses a core with one differing byte. A governed measurement instrument, not a "
        "mechanism, never reached from a live root. Consumers: tests/test_training_core_check.py and run_selfchecks.",
    ),
    "p9e_ab": (
        "permanent",
        "P9e's two-stage A/B reading (evidence/p9e-one-reader-one-growth/PREREG-P9E-DRAFT.md): reads per-seed rows "
        "the arm runners write, applies the stage 1 bars and stage 2 contrasts and refuses on the draft's reds. A governed "
        "measurement instrument, not a mechanism, never reached from a live root. Consumers: tests/test_p9e_ab.py and "
        "run_selfchecks.",
    ),
    "ci1_store_audit": (
        "permanent",
        "CI1's closed store-audit census (CI1 PREREG v6, frozen sha256 1ee6d48e...d408, s3.8): enumerates sequence-holding "
        "attributes on a ticking CI1 brain against a disposition table; OWED rows block data until adjudicated. A governed "
        "measurement instrument, not a mechanism, never reached from a live root. Consumers: tests/test_ci1_store_audit.py, "
        "run_selfchecks and the CI1 harness (T130). Retire this row when CI1's terminal record is closed.",
    ),
    "ci1_census": (
        "permanent",
        "CI1's R-L5 census (CI1 PREREG v6, frozen sha256 1ee6d48e...d408, s3.3): an AST walk counting readers of the "
        "four past-episode stores per (enclosing function, attribute), pinned. A governed measurement instrument, not a "
        "mechanism, never reached from a live root. Consumers: tests/test_ci1_census.py, run_selfchecks and the CI1 harness "
        "(T130). Retire this row when CI1's terminal record is closed.",
    ),
    "ci1_ledger": (
        "permanent",
        "CI1's origin-tagged ledger (CI1 PREREG v6, frozen sha256 1ee6d48e...d408, s3.3): taps the grower's observe and "
        "refit and reads CI0's buffered_pairs to check every item's class against the current task (R's replay exempt). "
        "A governed measurement instrument, not a mechanism, never reached from a live root. Consumers: "
        "tests/test_ci1_ledger.py, run_selfchecks and the CI1 harness (T130). Retire this row when CI1's terminal record is closed.",
    ),
    "ci1_eval": (
        "permanent",
        "CI1's one eval path (CI1 PREREG v6, frozen sha256 1ee6d48e...d408, s3.5 K2): per-bin pool step through "
        "Brain._drive_reservoir and grower scores summed over a recording, never observe, never a journal write. A governed "
        "measurement instrument, not a mechanism, never reached from a live root. Consumers: tests/test_ci1_eval.py, "
        "run_selfchecks and the CI1 harness (T130). Retire this row when CI1's terminal record is closed.",
    ),
    "ci1_arms": (
        "permanent",
        "CI1's arm table (CI1 PREREG v6, frozen sha256 1ee6d48e...d408, s4, 0b 8c): maps the six arm names to CI0's "
        "grower_kwargs and the shared make_brain kwargs. A governed measurement instrument, not a mechanism: no learning rule, "
        "no tick path, never reached from a live root. Consumers: tests/test_ci1_arms.py, run_selfchecks and the CI1 harness "
        "(T130). Retire this row when CI1's terminal record is closed and no replay needs it.",
    ),
    "ci1_stream": (
        "permanent",
        "CI1's class-incremental task stream (CI1 PREREG v6, frozen sha256 1ee6d48e...d408, 0b items 1, 4, 8b): the class "
        "order, task recordings, seed blocks and the in-stream PROJ front-end fit. A governed measurement instrument, not a "
        "mechanism: pure functions over SHD indices, no learning rule, no tick path, never reached from a live root. "
        "Consumers: tests/test_ci1_stream.py, run_selfchecks and the CI1 harness (T130). Retire this row when CI1's terminal "
        "record is closed and no replay needs the stream.",
    ),
    "ci_in_readout": (
        "permanent",
        "G1C-NEW's pool-free reference readout, Gate 1's e1 / e2 contrast and the registered known answers (PREREG-NEW.md "
        "sections 1b, 3 and 5, frozen sha256 555fe10d...20e8 (v26)): a governed measurement instrument, not a mechanism. It reuses "
        "memory_diagnostic.ReferenceReadout (G1B 2.2's online ridge) with the registered rounded argmax and reads category sequences only (never the pool), so the "
        "TAG 202 / 242 / 101 known answers can be reproduced before any CI-IN datum; it adds no learning rule and no tick path and "
        "is never reached from a live root. Consumers: tests/test_ci_in_readout.py, run_selfchecks (its brain-free self-check) and "
        "the G1C-NEW campaign harness (the production Gate 1 / Gate 2 reads: NOT BUILT yet, built in the following commits). An instrument row "
        "like pool_ir, not the dormancy EXEMPT the owner ruled out for the nulled implementation (D-472, (d)). Retire this row "
        "when the G1C-NEW record (NULL-RECORD, RUN-RECORD or PASS) is closed and no replay needs the readout.",
    ),
    "g1c_sequential": (
        "permanent",
        "G1C-NEW's sequential decision rule, SD pilot and cap null rule (PREREG-NEW.md section 8, frozen sha256 555fe10d...20e8 (v26)): "
        "the four registered looks and final boundaries, the pilot's single SD_pilot output with its STOP cut, the mde_cap rule at the "
        "cap and the futility mdes, as pure functions so the registered numbers can be asserted before any CI-IN datum; it adds no "
        "learning rule and no tick path and is never reached from a live root. Consumers: tests/test_g1c_sequential.py, run_selfchecks "
        "(its brain-free self-check) and the G1C-NEW campaign harness (NOT BUILT yet: it is built in the following commits and does not exist at the commit that adds this row). An instrument row like "
        "pool_ir, not the dormancy EXEMPT the owner ruled out for the nulled implementation (D-472, (d)). Retire this row when the "
        "G1C-NEW record (NULL-RECORD, RUN-RECORD or PASS) is closed and no replay needs the rule.",
    ),
    "g1c_records": (
        "permanent",
        "G1C-NEW's record-line writers (PREREG-NEW.md section 9, frozen sha256 555fe10d...20e8 (v26)): the NULL-RECORD (retest=PENDING "
        "since the arc's base commit), NULL-DETAIL, the 10 x N unit RETEST-RECORD, the PENDING-to-REF rewrite, RUN-RECORD and "
        "GATE2-DRAW lines in the null_scale_gate's literal form (every line is run through the real gate parsers in its tests, and every "
        "free-text field refuses text that could smuggle a second record); it adds no learning "
        "rule and no tick path and is never reached from a live root. Consumers: tests/test_g1c_records.py, run_selfchecks (its "
        "brain-free self-check) and the G1C-NEW campaign harness (NOT BUILT yet: it is built in the following commits and does not "
        "exist at the commit that adds this row). An instrument "
        "row like pool_ir, not the dormancy EXEMPT the owner ruled out for the nulled implementation (D-472, (d)). Retire this row "
        "when the G1C-NEW record (NULL-RECORD, RUN-RECORD or PASS) is closed and no replay needs the writers.",
    ),
    "g5_part_d_reading": (
        "permanent",
        "G5 / T113 Part D D1's reader (a governed benchmark instrument; record evidence/g5-readout-variants.md D.4 and notes (c)-(f)): "
        "pure functions over per-seed accuracy records that print the registered reds PD-R0..PD-R3; consumers: Part D's cell runner "
        "(a later slice) and tests/test_g5_part_d_reading.py; never on a tick",
    ),
    "g5_part_d_cells": (
        "permanent",
        "G5 / T113 Part D D1's cell runner (a governed benchmark instrument; record evidence/g5-readout-variants.md D.1-D.5). "
        "Until GAP7 commit 8 (2026-12-31) the engine reached it only by importing shared parts from the g5_* instruments; those parts are readout/part_d now. "
        "Consumers: g5_part_d_reading's records, instruments/retention_fresh_block.py and tests/test_g5_part_d_cells.py. "
        "D1's counted read was made on 2026-12-15, NOT MET, on PR 25 (its campaign file is not on main); "
        "never on a tick",
    ),
    "g5_readout_cells": (
        "permanent",
        "G5 / T113's readout-variant cells (a governed benchmark instrument; record evidence/g5-readout-variants.md, frozen at 500d3f58). "
        "Off the engine's import path since GAP7 commit 8, as g5_part_d_cells. "
        "Consumers: g5_part_d_cells, g5_part_d_reading, instruments/readout_staleness.py and tests/test_g5_readout_cells.py; "
        "never on a tick",
    ),
    "g5_part_d_adaptors": (
        "permanent",
        "G5 / T113 Part D D1's read-out-only comparator arms DELTA, PC and SOM (record evidence/g5-readout-variants.md D.2, D.4 PD-R3). "
        "Off the engine's import path since GAP7 commit 8, as g5_part_d_cells. "
        "Consumers: g5_part_d_cells and tests/test_g5_part_d_adaptors.py; never on a tick. "
        "DELTA, PC and SOM read REVERT in D1 (2026-12-15, at the ceiling: the incumbent had 1.000 on every seed); "
        "kept as comparators, never candidates for the live reader",
        "T113",
    ),
    "delayed_cue": (
        "permanent",
        "G2 / T110's problem construction checks (a governed instrument; record evidence/g2-taught-problems.md 2.2-2.8). "
        "Off the engine's import path since GAP7 commit 8, as g5_part_d_cells. "
        "Consumers: taught_campaign, instruments/problem_generator.py and tests/test_delayed_cue.py; "
        "never on a tick",
    ),
    "taught_campaign": (
        "permanent",
        "G2 / T110's taught campaign (a governed benchmark instrument; record evidence/g2-taught-problems.md 2.4-2.13). "
        "Off the engine's import path since GAP7 commit 8, as g5_part_d_cells. "
        "Consumers: its CLI, g5_part_d_cells, aii_confirm, aii_stage_a, g10_generator_dev, g10_shared_weights and tests/test_taught_campaign.py; "
        "never on a tick",
    ),
    "eligible_circuit_census": (
        "permanent",
        "G6 / T114's all-eligible-circuit census under owner answer #1038 (a governed static instrument; record "
        "rows/g6-owner-adopted-circuit-mapping-2026-10-11.md and board #1287/#1291): pure AST over the three driver "
        "classes (engine/brain.py, engine/live_brain.py, engine/autonomous_loop.py) plus declared records; it imports "
        "no engine, constructs no Brain or population, opens no home and reads no lake, so it has no tick behaviour to "
        "charge. Consumers: run_selfchecks (bare, source-only) and tests/test_eligible_circuit_census.py. Its RUNTIME "
        "half is deliberately UNBUILT: the guarded throwaway sequence was APPROVED by the owner at #1084 and "
        "accepted at #1086 with hygiene cleared at #1226, but that approval does not implement runtime "
        "eligible-brain mapping and admission, which needs its own separate grant -- so this row stays "
        "permanent and not 'wire', having no tick behaviour to charge",
    ),
    "carried_state_stages": (
        "permanent",
        "G1(c)'s migrate, causality and primary stages (a governed benchmark; evidence g1c-carried-state.md 2.9, 2.10, 2.3); it recorded G1(c)'s RED (g1c 3.2) and stays as that record's re-runnable benchmark; consumers: carried_state_driver's CLI and tests/test_carried_state_stages.py",
    ),
    "carried_state_controls": (
        "permanent",
        "G1(c)'s controls, transport and separation stages (a governed benchmark; evidence g1c-carried-state.md 2.6-2.8); it recorded G1(c)'s RED (g1c 3.2) and stays as that record's re-runnable benchmark; consumers: carried_state_driver's CLI and tests/test_carried_state_stages.py",
    ),
    "carried_state_report": (
        "permanent",
        "G1(c)'s report stage and golden check (a governed benchmark; evidence g1c-carried-state.md 2.3, 2.5, 2.11); it recorded G1(c)'s RED (g1c 3.2) and stays as that record's re-runnable benchmark; consumers: carried_state_driver's CLI and tests/test_carried_state_report.py",
    ),
    "carried_state_driver": (
        "permanent",
        "G1(c)'s campaign driver (a governed benchmark; evidence g1c-carried-state.md 2.13); it recorded G1(c)'s RED (g1c 3.2) and stays as that record's re-runnable benchmark; consumers: its CLI and tests/test_carried_state_driver.py",
    ),
    "h01_distance_kernel": (
        "permanent",
        "specs/022 T112 (G4) T3, DATED 2026-10-04: the pre-registered H01 distance-kernel instrument "
        "(evidence/g4-wiring-prior.md section 2 + 2.14, frozen at 857163d4). A CI/run_selfchecks "
        "MEASUREMENT INSTRUMENT on positions and the pinned artifact -- it builds no Brain, ticks "
        "nothing and never touches the lake, which is the prior_drift_harness / paired_contrast "
        "shape. Reachable from run_selfchecks (its synthetic self-check) and its campaign CLI, "
        "never from a tick. Its CONSUMERS are records, not imports: tools/g4_t3_campaign.json's "
        "reading and width decide the kernel FORM of growth/wiring_prior.py (Part C, BUILT on "
        "fixtures; DATED 2026-10-10 stack correction: instruments/unit_organization.py:40 "
        "imports its layer_term_sym) and gate G7's T2/T4 kernel arms (2.14 A13)",
    ),
    "h01_partb_tangential": (
        "permanent",
        "specs/022 T112 (G4) Part B, DATED 2026-10-07: the tangential-kernel and pathway-width "
        "instrument (evidence/g4-wiring-prior.md, dated pre-data amendment 2026-10-07). A "
        "MEASUREMENT INSTRUMENT on positions, layer and sign and the pinned artifact -- it builds "
        "no Brain, ticks nothing and never touches the lake (the h01_distance_kernel shape). "
        "Reachable from run_selfchecks (its no-argument self-check) and its campaign CLI, never "
        "from a tick. It has NO live reader yet: its output record (planned "
        "tools/g4_partb_campaign.json) is NOT written -- the H01 campaign awaits the lead's go and "
        "its entry point refuses until the planted record holds. The record SHAPE it emits "
        "(source 'part_b', frame 'tangential') is what growth/wiring_prior.py accepts as an "
        "argument, but no code loads that file; wiring_prior's caller is G7's T1/T4 decision "
        "instrument (instruments/unit_organization.py:40, used at :272), which is itself an "
        "EXEMPT wire row pending G3's/G4's campaign import -- DATED 2026-10-10 stack "
        "correction. Revisit this row when the campaign record lands.",
    ),
    "h01_partb2_shared": (
        "permanent",
        "specs/022 T112 (G4) Part B2, DATED 2026-12-28: the shared-partner instrument "
        "(docs/handoff/g4-partb2-shared-partners-DESIGN-1228.md). A MEASUREMENT INSTRUMENT on positions and "
        "the pinned artifact -- it builds no Brain, ticks nothing and never touches the lake (the "
        "h01_partb_tangential shape). Reachable from run_selfchecks and its CLI, never from a tick. Its "
        "consumer is a record: growth/wiring_prior.py's beta, through a later clearance step",
    ),
    # wiring_prior's "wire" row RETIRED 2026-12-22 (landing batch 5): PR 123's growth_loop reads the
    # wiring record through grown_cascade.wiring_um_per_step, which imports this module's _check. It is
    # REACHABLE, not charged: no live caller passes a wiring_record yet, and _check still refuses T3's
    # 3-D record and any Part B-L record its clearance does not name.
    "brian2_backend": (
        "permanent",
        "the CI-asserted Brian2 reference simulator, the CPU parity oracle (owner decision 2, 2026-10-02: 'CPU ref + Torch/kernel GPU'); its last live-rooted importers (training/trainer, training/spiking_lm) retired 2026-10-02 (specs/022 evidence trainer-retirement.md); consumers: its __main__ self-check (run_selfchecks, ci.yml) and the call sites still listed in its MIGRATED_CALL_SITES",
    ),
    "brian2_reference": (
        "permanent",
        "brian2_backend's torch-free child (PR 74, owner option 2 of 2026-12-12): every Brian2 reference call spawns it as `python -m snn_data_lake.growth.brian2_reference` (brian2_backend.REFERENCE_CHILD), so it is reached through a child process, which this static import walk does not follow; same standing as brian2_backend (CPU parity oracle, owner decision 2)",
    ),
    # so101_arm's "wire" exemption is GONE, as its own text predicted it should be: the gate is
    # on the live tick now (autonomous_loop, serial_arm's mirror, live_arm, cpg_oscillator,
    # spiking_pid, ring_attractor and the planner all drive it), so it is reachable and needs no
    # exemption. Leaving the entry would have been the quiet lie the soft-report exists to catch.
    # reaction_diffusion_compute: RETIRED AND DELETED 2026-08-02, as its own entry said it should be.
    # The exemption existed for one reason -- so the deletion would be a decision taken on its merits
    # rather than a side effect of the specs/004 planner rewrite -- and that decision is now taken.
    # What was checked before deleting, because "no consumer" is a claim and not an observation:
    #   * the only historical consumer, sensorimotor/wavefront_planner.py, is now a bidirectional RRT;
    #     the grid it needed is 36**6 ~ 2.2e9 cells at six joints against 2592 at two, so the wave
    #     cannot run on the arm this repo actually has. Dimension retired it, not preference.
    #   * there is no OTHER 2-D occupancy grid anywhere live. The brain's only spatial surface is the
    #     allocentric landmark map behind `map_position`, which carries positions and landmarks and no
    #     obstacles, so there is nothing over which a wavefront would compute a geodesic.
    # Wiring it to the landmark map to keep it alive would have been a fake consumer, which P3 names
    # explicitly. The primitive was correct, self-checked and cross-validated against an independent
    # BFS; none of that is a reason to keep an unused mechanism (P2). It is recoverable from history.
    # NOTE: the 17 "retire"-tagged modules (wilson_cowan/RBM/kalman/kuramoto/cue_integration/olfactory x2/
    # 3 redundant seq-memories/neurogenesis-stdlib/language_brain+brain_reasoning/adaptive_spiking/lt_gate/
    # feedback_alignment/sensor_demo/coordinated_growth) were DELETED in the Policy-2/3 retirement wave --
    # they are gone from REGIONS, so they are no longer brain modules and need no exemption.
    # ---- "permanent": legitimately not a tick faculty, each with the evidence that settled it ----
    # afferent_boundary (T036) needs NO entry: Brain._safe_ctx's import makes it
    # REACHABLE and the gate proved it (a first draft added an exemption claiming the
    # walk could not see the lazy import -- the stale-EXEMPT guard fired the same run,
    # which is that guard earning its keep). Its neuter A/B lives in its self-check.
    "episode_driver": (
        "permanent",
        "TRIAL DRIVER (specs/022 T035): owns the trial-phase schedule and the stimulus "
        "port over scratch KernelTick subjects; the same/different oracle is ESPP's "
        "supervisory source. Consumers: its __main__ self-check (in-regime charge, "
        "oracle-truth, G5-restore and refusal reds), T052's ESPP adoption benchmark "
        "(names this oracle in its task row), and T081's report-order probe windowing "
        "over its trials -- dated forward clients, each landing WITH its task (an "
        "earlier draft cited 'T077+', which does not route through this driver -- "
        "corrected at review). Wiring it into the live tick would make the experiment "
        "part of the organism it measures. "
        "CURRENT READING 2026-09-16 (T081 landed; evidence/t081-report-order.md 2.0 and "
        "fact 6, quoted): 'the row's wording says the probe runs on the T034/T035 report "
        "channel + EpisodeDriver. The report channel yes; the driver no -- fact 6 measures "
        "that the driver drives a kernel the composite does not include, and routing its "
        "trial patterns into the arm's bus would be a second stimulus mechanism beside the "
        "percept packs (P2).' Measured there: the composite the report channel reads has no "
        "KernelTick and no EpisodeDriver (grep over engine/brain.py and engine/live_brain.py "
        "found neither). T081 therefore did NOT route this driver, and the forward-client "
        "sentence above -- 'T081's report-order probe windowing over its trials' -- is "
        "SUPERSEDED, not deleted: it stands as the dated expectation this row disposed of in "
        "the open. The remaining forward client is T052's ESPP adoption benchmark",
    ),
    "ignition_instrument": (
        "permanent",
        "MEASUREMENT INSTRUMENT (specs/022 T033, P8 invention #6's ignition scorer): drives "
        "scratch ReentrantWorkspace subjects through the T032 actuator and scores the "
        "all-or-none transition (dual-derived gate + external controls). Its consumers are "
        "its __main__ self-check (five reachable failure-mode reds), tools/"
        "ignition_baseline.json (drift-checked every self-check run), and T039's exit "
        "certification. Wiring it into the live tick would make the observer part of the "
        "observed -- the same reason charge probes are not tick faculties",
    ),
    "binding_instrument": (
        "permanent",
        "MEASUREMENT INSTRUMENT (specs/022 T080 [US4], the C5 row temporal_binding): reads the "
        "LIVE CrossModalBinder's own per-tick report off a SCRATCH brain (throwaway_home, "
        "persist=False) whose audio pack is re-ordered at the STIMULUS, and scores it against a "
        "membership-matched permutation of that same recording at matched K. Its consumers are "
        "its __main__ self-check (2.4's six reachable reds on constructed inputs), "
        "tests/test_binding_instrument.py, and the T080 campaign (--t080-campaign, which pins "
        "tools/t080_temporal_binding.json once). Wiring it to the tick would make the observer "
        "part of the observed -- the same reason ignition_instrument is not a tick faculty",
    ),
    # SUPERSEDED 2026-11-19 (GAP7 commit 3): `_t081_top_margin` moved to engine/report_channel, so
    # Brain.state no longer imports the probe and the module is NOT reachable any more; it carries
    # the `report_order_probe` EXEMPT row below again. The dated history that follows is kept.
    # `report_order_probe` RETIRED from EXEMPT 2026-09-16 (T081's PASS surfaces,
    # evidence/t081-report-order.md 2.6): it is REACHABLE now, because `engine/brain.py::Brain.state`
    # imports `_t081_top_margin` from it to publish `report_order_margin`. The reason is kept here
    # rather than deleted, because the gate's own advice is that an exemption may be the only record
    # of a waived invariant -- VERBATIM: "MEASUREMENT INSTRUMENT (specs/022 T081 [US4], the C5 row
    # report_order): reads the LIVE arm's report channel off a SCRATCH brain (throwaway_home,
    # persist=False) and scores it against LESIONED CLONES of the very workspace state that produced
    # it -- the reported content's attractor charge zeroed on one clone, an unreported pool's on
    # another. THE LESION IS APPLIED TO A COPY: the live workspace is never perturbed, and a clone's
    # subscribers and output ring are detached, so no copy can deliver a broadcast or write a lake
    # byte. Its consumers are its __main__ self-check (2.4's six reachable reds on constructed
    # workspaces), tests/test_report_order_probe.py, and the T081 campaign (--t081-campaign, which
    # pins tools/t081_report_order.json once). Wiring it to the tick would make the observer part of
    # the observed -- the same reason ignition_instrument and binding_instrument are not tick
    # faculties."
    #
    # WHAT CHANGED AND WHAT DID NOT, stated exactly rather than waved through. The RECORDER, the
    # CLONES and the CAMPAIGN are untouched: they still run on a scratch brain and still lesion only
    # copies, so "the lesion is applied to a copy" stands. What is now reachable is ONE pure reader,
    # `_t081_top_margin(ws)`, which takes `ws._slot()` and returns a ratio -- it mutates nothing,
    # clones nothing, and submits nothing. It is read on `Brain.state()`, the TELEMETRY view, and
    # its value is consumed by exactly two surfaces (brain_telemetry.PROVENANCE and the cockpit's
    # report-order row, measured by grep at this commit) and by no decision anywhere. So the
    # observer has NOT been wired into the tick; a number it computes is printed on the state the
    # cockpit renders, which is what 2.6's PASS branch requires and what P4c requires of any
    # reported quantity. If a future caller feeds this margin back into an action, THAT is the wire
    # the sentence above forbids, and it owes its own adjudication.
    "gwt_deep": (
        "permanent",
        "BENCHMARK DEMONSTRATION (promoted reasoning/ -> the thalamus package 2026-08-11; now faculties/): the tree's "
        "phase-binding spiking-vs-rate control, credited 2026-08-07 on the benchmark that killed "
        "the workspace bind_* family. Nothing on the live tick binds K (color,shape) objects; its "
        "consumers are its __main__ self-check (4 reachable reds) and "
        "tests/instruments/gwt_deep_split_ab.py. Wiring it to the tick would be the fake "
        "consumer P3 names",
    ),
    "growable_readout": (
        "permanent",
        "TORCH-TIER growable readout (promoted 2026-08-11, #10 lane 4b): function-preserving "
        "Net2Net (1,0) growth + bit-exact freeze. T022 DISCHARGED HERE 2026-08-12: the one "
        "torch (1,0)-split helper lives in this file, and LaminarColumns (per-task isolated "
        "columns) was ported in at the laminar merge (laminar_readout.py deleted). The old "
        "'converts to reachable when its consumers promote' clause was MEASURED FALSE at the "
        "dlb promotion (2026-08-12): its importers are reasoning/autonomous_brain (the kept "
        "A/B control) and the now-governed TRAIN-TIER developmental_loop_brain -- whose "
        "DEFAULT path never constructs it (NORD_GROWABLE/NORD_COLUMNS opt-in; the full 348.8s "
        "run printed 'readout grew 0x'). Honest disposition: permanent train-tier library "
        "+ the instrument tests/instruments/ensemble_rbf_ab.py",
    ),
    "brain_decision": (
        "permanent",
        "SELECTION-turned-CONTROL stage over faculties/latent_q's value table (promoted "
        "2026-08-12, #10 lane 4d): fuses value + metacognition on the loop's curiosity; "
        "composition-only. The EXEC-bypass P2 this entry used to record was ADJUDICATED "
        "2026-08-12: the consumer (instruments/developmental_loop_brain) deleted NORD_EXEC "
        "and the fused choose() branch on a measured tie plus this module's recorded fusion "
        "null -- choose() keeps exactly ONE external call site, the consumer's "
        "mechanics-check split criterion, executed by gate command #1. On that consumer's "
        "default path observe() trains a table nothing reads (bit-identical A/B, 3 seeds) "
        "-- presence-not-participation, recorded plainly with NO conversion clause: the "
        "consumer is itself EXEMPT-permanent TRAIN-TIER and reachable() seeds only from "
        "live roots/entrypoints (measured 2026-08-12: its promotion converts NOTHING to "
        "reachable). Wiring anything else would be the fake consumer P3 names",
    ),
    "hippocampal_memory": (
        "permanent",
        "ADAPTER over this region's own governed mechanisms (promoted 2026-08-11, #10 lane 4a): "
        "per-digit ReplayBuffers + a SleepConsolidator pass for the developmental training loop. "
        "Its ONE consumer (instruments/developmental_loop_brain, all three methods on its main "
        "path) promoted 2026-08-12 -- and the 'converts to reachable the commit that loop "
        "promotes' clause this entry used to carry was MEASURED FALSE at that commit: "
        "reachable() seeds only from _LIVE_ROOTS/_ENTRYPOINTS/_external_roots, and the "
        "promoted consumer is EXEMPT-permanent TRAIN-TIER, not a live root. Adding it to the "
        "roots would launder dormancy for its whole import closure. Honest disposition: "
        "permanent, same shape as deep_stdp_latency",
    ),
    "developmental_loop_brain": (
        "permanent",
        "TRAIN-TIER brain-integrated developmental loop (promoted 2026-08-12, #10 lane 4e): "
        "continual MNIST learning via balanced hippocampal replay, offline by design (Adam "
        "readout -- the specs/010 e-prop adjudication permits it ONLY while no live root "
        "reaches it; its docstring carries the binding constraint). Consumers: none by "
        "design -- it IS the train-tier measurement loop (bare __main__ = 5s wiring "
        "mechanics, DLB_RUN=1 = the 5.8-min benchmark reproducing 93.3% / -0.2% vs "
        "DEEP_LOOP_REF). Wiring it to a live root would convert the permitted offline "
        "trainer into an e-prop violation",
    ),
    "deep_stdp_latency": (
        "permanent",
        "TRAIN-TIER perception feature learner (promoted 2026-08-11, #10 lane 2c, region "
        "settled in the cortex package, now faculties/ -- its consumer set IS the perception "
        "tier): ConvLatencyStdp is "
        "consumed by the reasoning-tier loops (autonomous_brain, developmental_*, "
        "fast_features) until their own rungs; nothing governed reaches it yet. Mechanics "
        "check in TRAIN_GATED; DSLATENCY_RUN=1 = the full benchmark with both measured bars",
    ),
    "deep_stdp": (
        "permanent",
        "TRAIN-TIER LIBRARY + recorded honest negative (promoted 2026-08-11, #10 lane 2b): "
        "FcStdp/OneLayerNet/assign_labels/evaluate are imported verbatim by the lineage's "
        "superseders (deep_stdp_latency, deep_stdp_2stage -- reasoning-tier until their own "
        "rungs); nothing on the live tick trains it. Full real self-check in TRAIN_GATED "
        "wherever torchvision imports",
    ),
    "snn_mnist_stdp": (
        "permanent",
        "TRAIN-TIER HARNESS (promoted 2026-08-11, #10 lane 2a): the Diehl-Cook rule-family hub; "
        "nothing on the live tick trains MNIST. Its constants ARE the GeNN port's oracle source "
        "of truth (snn_mnist_stdp_genn.oracle() lazy-imports them -- a function-level import "
        "inside an EXEMPT module, which the reachability walk does not traverse). Its full real "
        "self-check (58.8s GPU train) runs in the run_selfchecks TRAIN_GATED tier wherever "
        "torchvision is importable",
    ),
    "snn_mnist_stdp_genn": (
        "permanent",
        "TRAIN-TIER HARNESS (specs/012, MANDATED BUILD 2026-08-07): opt-in GPU training run via "
        "__main__ + GENN_RUN=1 on a GeNN box; nothing on the live tick trains MNIST. The gate "
        "self-check covers its codegen integrity on every box, toolchain or not",
    ),
    "hodgkin_huxley": (
        "permanent",
        "equation owner kept by D4 section 3 (2026-12-05: 'hh DROP ... equation owner stays'; the zoo's "
        "HH cell is retired, so the package re-export is its only importer; A22.10 dated correction)",
    ),
    "heterogeneous_microcircuit": (
        "permanent",
        "PALETTE EXAMPLE: a worked demo of the basic_components composition palette (itself permanent). "
        "The REGIONS comment claiming it is 'composed live under a local rule' was FALSE and is corrected",
    ),
    # arealization's "wire" row RETIRED 2026-08-25 by its own stated condition: T043 landed
    # growth/placement.py's module-top import, which is what this gate walks (placement is
    # itself counted reachable through neurogenesis_engine's function-body imports -- the
    # PERMISSIVE conditional-import walk the banner discloses). Reachability, not charge:
    # region_prior's GRN arm has no live-path caller yet (the sleep-tick grower takes the
    # cortex arm); its callers today are placement's own __main__, which every gate run
    # executes. No waived invariant was recorded in the row beyond that TODO.
    #
    # growth_program's "wire" row RETIRED 2026-08-25 the same way, with a REAL consumer this
    # time: placement.place_grown BRANCHES on growth_program.SCAFFOLD (the admission refusal
    # inherits T042's closure) and the self-check asserts every grower route sits inside
    # GROWABLE -- functional consumption of the ratified partition, not import-only. Recorded
    # because this row's TODO print dies with it: the program's step/divide machinery remains
    # __main__-only. RE-ADJUDICATED at T047: growth_stop.py gates the REFIT grain and does
    # not compose the division machinery (the earlier "until T047 composes it" was a promise
    # at the wrong grain); composition is owed to the task that wires region-wide growth
    # from seed -- the growth-coverage gate's 1-of-10 red is its standing driver.
    # espp_rule's `wire` row RETIRED at T053-ii (2026-08-31): the module is REACHABLE through
    # rule_composer's census imports (which inhibitory_stdp's composed production path now
    # reaches), so an EXEMPT row would be the stale-exemption red. The T052-ii MIXED-NULL
    # adjudication (no production wire on that measurement; the exact in-gate assert re-opens
    # it the day espp starts helping) lives in the module's own benchmark section and the
    # T052 tasks.md rows -- reachability changes none of it.
    # rule_composer's `wire` row RETIRED at T053-ii (2026-08-31): InhibitorySTDP's production
    # step() now applies THROUGH the kernel (the first tick-charged composed rule -- the very
    # consumer this row dated), so the module is reachable from a live path and the row's
    # excuse is discharged, not merely stale. Still OPEN and carried where they live: P2
    # merge-must-reduce (both stacks remain production -- module docstring + tasks.md T051b-iv
    # row) and the T051c-wave disposition WAVE (its own tasks.md row). check_producers /
    # rule_charge remain module-level functions invisible to method_dormancy_gate's ClassDef
    # scan -- the module docstring says so; rule_charge's tick-live reading landed with this
    # same commit's stack harness.
    # eligibility_algebra's `wire` row RETIRED at T053-i (2026-08-31): istdp_synapse_rule
    # (plasticity/inhibitory_stdp.py, a reachable registered module) now imports the algebra
    # on its authoring path, so module-grade reachability is SATISFIED and an EXEMPT row here
    # would be the stale-exemption red this gate exists to catch. What reachability does NOT
    # discharge, said where the gate reader looks: the algebra's first TICK-live composition
    # is T053-ii's, and its P1 harness-constant exception carries that date in its own
    # DISCLOSURES (one expiry, one date, both siblings -- the rule_composer row below still
    # holds the composer's half).
    # structural_rewiring's `wire` row RETIRED at T053-ii (2026-08-31): reachable through
    # rule_composer's harness imports, so an EXEMPT row would be the stale-exemption red.
    # THE WIRE LANDED AT T058 (2026-09-01), mandated by FR-024's sleep-owned structural
    # slow clock. DATED 2026-10-13 R3: Brain._sleep_tick calls _r2_sleep_learning;
    # its _r2_sleep_step retains MSP-steered IXN rewire + PlasticityRuleStack.adopt_structural.
    # Automatic interaction replay/rest are retired by owner1039. Structural errors propagate,
    # roll back, and latch persistent learning/checkpoints until complete-prefix reconciliation;
    # refusals are reported in state(). T058 history and the retained wire remain. T048's live-regime measurement stands as the EXPECTATION,
    # not a refusal: an all-positive-birth substrate crosses sign rarely, so live
    # turnover ~0 is the mechanism holding; the reachable red is the constructed
    # sign-flip arm in tests/test_sleep_capabilities.py. T054-ii's tissue-side refusal
    # is unmoved (pf_w is its own state of record; nothing writes it -- that half stays
    # re-dated to FR-019's cerebellar rule). Both module docstrings carry the record.
    "microcircuit": (
        "wire",
        "specs/022 T054-i: the cerebellar TISSUE (granule codon expansion + PF bundle + "
        "Purkinje + the MLI opposite-sign pathway; names cb_ctx and cb_deep, retiring "
        "their atlas phantoms). Charged surface today: its own registered self-check "
        "(regenerable basis, exact-arithmetic codon gate, sparsity + supra-input capacity "
        "each against its own ablation control, the FR-019 window pinned to MEASURED "
        "channel latency with a discriminating weakened-twin red, the MLI weight neuter, "
        "the deep readout held to its identity per step, and FR-018's per-element "
        "neuter A/B). NO DATED CONSUMER -- said plainly rather than dressed as one. "
        "T054-ii MEASURED AND REFUSED the structural wire this row previously dated "
        "(nothing writes pf_w: 0 sign crossings and 0 of 512 weights changed over 2200 "
        "driven steps, so DEEP-R's prune trigger cannot fire and wiring anyway is P6 "
        "force-wiring). Both remaining consumers are undated by construction: the "
        "structural wire waits on the first mechanism that WRITES pf_w, and the "
        "brain-side consumer -- FR-019's cerebellar rule in the live motor loop -- has "
        "no task id in specs/022 tasks.md yet (the T044 panel form).",
    ),
    "mossy_relay": (
        "wire",
        "specs/022 T054-i: the pn stage (cortico-ponto-cerebellar mossy fan-out; the "
        "pons region's first computing module -- names pn, retiring its atlas phantom). "
        "Charged surface today: its own registered self-check (regenerable structure, "
        "fan-in normalization, determinism, one-channel locality, discrimination vs a "
        "full-fan-out control, refusals) plus the tissue self-check's end-to-end "
        "ctx->pn->cb_ctx->cb_deep arm. Same disposition as the microcircuit row above "
        "and for the same measured reason: NO dated consumer -- T054-ii refused the "
        "structural wire on measurement, and the live-brain consumer carries no task "
        "id yet, both said plainly.",
    ),
    # wm_attractor: RETIRED AND DELETED (specs/022 T056). The T055 row that stood here
    # carried the settled P2 verdict (the delayed-match benchmark could not separate the
    # two stores; two wrong verdicts recorded); T056 executed the row's own disposition --
    # the unique capability (the decoupled u/tau_f retention vs R/tau_d release pair, its
    # elapsed-time bookkeeping, and the neuter idiom) is PORTED into
    # faculties/prefrontal_executive, the capacity is DERIVED there (K = T_max/t_s,
    # faculties/wm_capacity, five guards), and the file is gone. Exactly one mechanism
    # survives; the full record lives in wm_capacity's docstring and specs/022 tasks.md.
    # genomic_bottleneck left this table 2026-09-02: the FR-033 wire it named landed at
    # 847c5f6a (the engine imported it; NGSNN.fit read the map through a candidate hook), its
    # paired A/B at 24 seeds was a NULL, and the module was DELETED in the following commit per
    # its own pre-registered disposition. Record: specs/022 evidence/s1-genome-fanin-ab.md.
    # cortical_microcircuit's "permanent" row RETIRED 2026-12-22 (landing batch 5) on THIS GATE'S OWN BAR
    # ONLY: wiring_prior, now reachable, imports its CONN_PROB table. The model itself is still a
    # REFERENCE MODEL that nothing drives: thalamic_drive has no live caller, so specs/019 [B2.08]
    # (wire a live driver) stays OPEN.
    # NOTE: plasticity_rule_stack + homeostatic_plasticity_stack + bcm_plasticity + inhibitory_stdp +
    # homeostatic_scaling + intrinsic_plasticity + short_term_plasticity are WIRED (Brain.__init__ attaches
    # PlasticityRuleStack to the live intent learner; _sleep_tick relaxes the cascades) -> exemptions retired.
    "competitive_learning": (
        "permanent",
        "LIBRARY: a whole competitive LAYER (own LIF neurons + lateral weights), NOT a .pre_gain/.stabilize "
        "wrapper -- contract-incompatible with the learner hook, and neither stack composes it; its one "
        "plausible consumer (recognizer_bank) is itself not live and the brain already has clustering paths",
    ),
    "developmental_pruning": (
        "permanent",
        "BENCHMARK: no class and no reusable surface -- only run(seed)/main() over module-level constants "
        "hard-tied to a synthetic task; it already delivered its finding (magnitude +53% over random at "
        "11.9% density). Wiring it would mean writing a NEW module, not wiring this one",
    ),
    # NOTE: 11 more "wire" candidates were RETIRED after probing (entropy_coder, population_vector,
    # stochastic_resonance, hippocampus, legendre_memory, spiking_recurrent_cell, sensory_encoder_bank,
    # spike_slicer, spike_pooling, pontine_relay, reticular_formation) -- each had no honest consumer or
    # duplicated a live+charged path. They are gone from REGIONS, so they need no exemption.
    "neural_sampling": (
        "permanent",
        "LIBRARY: posterior sampling from a DEFINED energy model; the live tick has no such model and "
        "no query asking for samples from one (it is also the retired RBM's replacement, on demand)",
    ),
    "sensor_csv_ingest": (
        "permanent",
        "TOOL: offline CLI ingest aimed at signal_loop, not the brain tick",
    ),
    # esp32_encoder_path's EXEMPT row retired at T036 on THIS GATE'S OWN BAR ONLY --
    # import-graph reachability (the afferent boundary imports its `normalize`, and this
    # gate's stale-EXEMPT check fires on a reachable module with a standing row). Said
    # exactly, because the first retirement comment overclaimed 'reachable from the live
    # tick' and the review measured the call level: transduce_temperature has no live
    # caller yet, so 014's SEPARATE clear-the-exemption bar (SC-008: a live consumer,
    # decided by FR-010's neuter-A/B) remains OPEN -- the milestone is NOT claimed, and
    # its dated record plus the awaiting-hardware invariant live in specs/022 SYNTHESIS
    # section 6. Reachability satisfied the gate; charge still owes its A/B.
    "sc_deep_layers": (
        "permanent",
        "AWAITING EFFECTOR: a gaze MOTOR PLANT (burst pool -> neural integrator -> displacement); the "
        "brain has no eyes/gaze motor, so there is nothing for it to drive",
    ),
    "superior_colliculus": (
        "permanent",
        "AWAITING EFFECTOR: orienting/saccade WTA map; its selection role on the percept is already "
        "filled by the live attention gate, and there is no gaze effector to orient",
    ),
    "neuro_chip": (
        "permanent",
        "HARDWARE TWIN: software model of Loihi/SpiNNaker silicon, targeted for real via nir_export",
    ),
    "neuro_chip_stream": (
        "permanent",
        "HARDWARE TWIN: out-of-core shard-streaming sibling of neuro_chip",
    ),
    "rsnn_encoder": (
        "permanent",
        "TRAIN-TIER: recurrent-spiking encoder trained offline and SERVED frozen; emits no live-tick value",
    ),
    # spiking_jepa + is_snn_forward `permanent` rows RETIRED at T053-ii (2026-08-31): both
    # reachable through rule_composer's census imports, so EXEMPT rows would be the
    # stale-exemption red. The adjudications stand where they live: jepa is NOT a drop-in
    # for the live rate JepaWorldModel (encode() invariant across 24 live-width patterns --
    # its own docstring's record; kept, unadopted, honestly), and is_snn_forward remains a
    # library primitive tied to it. Reachability is import-topology, not adoption.
    # ---- "permanent": legitimately not on the live tick, with a reason (infra / tool / library) ----
    "basic_components": (
        "permanent",
        "Brain-Cog composition PALETTE (a library/interface, not a tick faculty)",
    ),
    "data_quality": ("permanent", "lake data-quality monitor (substrate infra util)"),
    "make_sensor_dataset": ("permanent", "offline dataset-builder tool (invoked out-of-band)"),
    "lake_memory": (
        "permanent",
        "substrate lake primitive used by reasoning tools/apps, not the tick",
    ),
    "nir_export": ("permanent", "neuromorphic NIR export -- an offline hardware-export tool"),
    # dormancy_gate needs no exemption: region_wiring.live_coverage() delegates to it -> reachable.
    "replication_guard": (
        "permanent",
        "the Policy-4 guard itself -- a CI self-check, not a tick faculty",
    ),
    "eprop_transport_gate": (
        "permanent",
        "the e-prop invariant's tree-level gate -- a CI self-check, not a tick faculty. Asserts no "
        "GOVERNED module reads a weight transposed into a weight update; reports the ungoverned "
        "tier without asserting on it (1 finding at reasoning/gf.py::train, hand-written backprop "
        "with no .backward() anywhere, which is why promotion_sweep's marker grep cannot see it)",
    ),
    # placement: EXEMPTION RETIRED 2026-08-16, the wire landed. `growth/neurogenesis_engine` calls
    # place() for every unit a refit adds, reindexes by the model's survivor mask after each prune,
    # and persists (depth, layer, sign) with the substrate. It is reachable from a live root and
    # needs no exemption -- which is the disposition P3 actually wants, rather than a standing TODO.
    # cortical_prior: EXEMPTION RETIRED 2026-08-16, and the GATE ASKED FOR IT -- once placement was
    # wired it reported "1 EXEMPT entries are now reachable (retire them): ['cortical_prior']". The
    # chain neurogenesis_engine -> placement -> cortical_prior reaches a live root, so the H01 human
    # reference data is consumed rather than merely present. P4b still forbids it entering the lake:
    # it is what a microscope saw, not what the brain learned.
    "doc_budget_gate": (
        "permanent",
        "word ceilings on the STANDING documents -- a CI self-check, not a tick faculty. Budgets "
        "five docs read every session; deliberately does NOT budget the historical records "
        "(CHANGELOG, specs/, docs/coverage/, vendored papers) where growth is CORRECT, nor "
        "CLAUDE.md, which is untracked and would report MISSING in every clone",
    ),
    "smoke_check": (
        "permanent",
        "the under-5-minute smoke RUNNER a build agent runs before it queues a battery (owner "
        "2026-12-17), invoked from the command line -- not a tick faculty; its self-check runs in "
        "run_selfchecks",
    ),
    "delta_battery": (
        "permanent",
        "a battery RUNNER for re-running a selected battery's head after test-only fixes (owner "
        "2026-12-17), invoked by the operator's watcher -- not a tick faculty; its self-check runs in "
        "run_selfchecks",
    ),
    "docs_only_battery": (
        "permanent",
        "a battery RUNNER for docs-only pushes (owner 2026-10-02), invoked from the command line by the "
        "operator before a push -- not a tick faculty; its self-check runs in run_selfchecks",
    ),
    "hf_stream": (
        "permanent",
        "TOOL: offline data-prep CLI -- streams a licensed HF dataset into feature rows for a "
        "trainer. Same disposition as sensor_csv_ingest: it feeds the [train] tier, not the tick, "
        "and the brain must never make a blocking network call mid-control",
    ),
    # method_dormancy_gate + gradient_claim_gate `permanent` rows RETIRED at T053-ii
    # (2026-08-31): both reachable through rule_composer's cross-check imports (check_claim
    # holds claim_keys to gradient_claim_gate's own surface), so EXEMPT rows would be the
    # stale-exemption red. Both remain CI self-checks, never tick faculties -- their own
    # docstrings say so; nothing about their disposition moves with reachability.
    "policy_manifest": (
        "permanent",
        "the POLICIES.md manifest + release-audit instrument (specs/021) -- a CI self-check, not "
        "a tick faculty. Derives the per-policy enforcement manifest from the governing document, "
        "audits gate commands, certifies releases. Same disposition as gradient_claim_gate above: "
        "reachable from run_selfchecks and CI, never from a tick",
    ),
    "capability_bar": (
        "permanent",
        "specs/022 X1 (T088): the capability-claim register -- every claim of a human-comparable "
        "or superhuman capability carries its protocol, both numbers and both provenances, or it "
        "is REFUSED and no tracked surface may compare. A CI/run_selfchecks instrument, never on "
        "a tick -- the policy_manifest disposition. RETIRES when a tick faculty reads the "
        "register, which nothing should: a claim is about the brain, not an input to it",
    ),
    "sample_size_gate": (
        "permanent",
        "POLICIES P1 amendment: every pre-registration carries its Sample size (P1) section (planted-missing "
        "reds, closed GRANDFATHERED list by name). A CI/run_selfchecks instrument, never on a tick -- the "
        "p5b_gate / policy_manifest disposition. RETIRES only with the P1 amendment, never by a tick reading it",
    ),
    "p5b_gate": (
        "permanent",
        "POLICIES P5b: every native Rust module cites a pre-registration recording all six criteria with "
        "their numbers (planted-missing red, closed GRANDFATHERED table). A CI/run_selfchecks instrument, "
        "never on a tick -- the policy_manifest disposition. RETIRES only with P5b "
        "itself (the PROVISIONAL marker already retired), never by a tick reading it",
    ),
    "native_build": (
        "permanent",
        "the build step for snn_data_lake._native (native/sndl-python via maturin, cp314t wheel TAG "
        "asserted, extension placed in the package): a developer/CI/run_selfchecks tool, never on a "
        "tick -- the brain IMPORTS what it builds (_native.pfc_decide). RETIRES only if the native "
        "extension does",
    ),
    "immortal_retention": (
        "permanent",
        "specs/022 L5 (T089): the never-forgets gate -- every lake tag labelled IMMORTAL or "
        "COMPACTABLE with its reason, no durable reclaimer outside the scratch homes, and a "
        "cross-process byte-identity round trip per IMMORTAL tag. Reads lake_engine.RETENTION and "
        "lake_migrate.TAG_DISPOSITIONS rather than re-declaring them (P2). A CI/run_selfchecks "
        "instrument, never on a tick -- the policy_manifest disposition. RETIRES if the tick ever "
        "consults retention to decide what to write, which would make the label load-bearing live",
    ),
    # `conclusion_protocol` RETIRED from EXEMPT 2026-09-16 (T081, evidence/t081-report-order.md 2.6)
    # ON ITS OWN STATED CONDITION, kept here verbatim rather than paraphrased: "RETIRES when C4's
    # instruments import it to gate their own reporting, which would make it live-reachable and the
    # row the stale-exemption red". That is exactly what landed -- `reasoning/spike_chat_lake.py`'s
    # "are you conscious" reply now reads CONCLUSION for the rows that CARRY A READING and prints
    # each one's licensed AND refused sentence together, which is the row's own "no surface printing
    # a reading without its licensed sentence in view" clause enforced at the one surface where a
    # consciousness claim reaches a human. The gate read the stale entry on the same commit; the
    # entry is retired, never the gate.
    "lake_rebuild_gate": (
        "permanent",
        "specs/022 T008: the index-is-derived gate (delete -> rebuild -> logical equality, "
        "planted-divergence red, lake-tracking control). A CI/run_selfchecks instrument, never "
        "on a tick -- the policy_manifest disposition",
    ),
    "reservoir_rebuild_gate": (
        "permanent",
        "D14 / P4d's reservoir rebuild check (lake record -> rebuilt pool == live by fingerprint and "
        "continuation, planted byte-flip red, lake-tracking control). A CI/run_selfchecks "
        "instrument, never on a tick -- lake_rebuild_gate's disposition",
    ),
    # ---- FOUR `wire` ROWS RETIRED 2026-09-06 by the stale-exemption arm (specs/022 L6, T091) --------
    # lake_engine, lake_migrate, lake_bridge and lake_segments all went reachable in one commit, and the
    # gate refused their rows the same run. What made it happen: L6 put `lake_engine.retention_of` on the
    # SLEEP TICK -- `sleep/lake_consolidation.consolidate` and `substrate/home.KnowledgeLog.consolidate`
    # both read the retention label before any record is dropped -- and `lake_engine` imports
    # `lake_migrate.TAG_DISPOSITIONS` at module top, which carries the other three in behind it.
    #
    # THE HONEST PART, and the reason this comment exists instead of four deleted lines. Only ONE of the
    # four is CHARGED: `lake_engine`. Its `retention_of` decides whether a learned fact survives the night,
    # which is an outcome, and L-R7 in `lake_consolidation.main()` is the constructed red that proves it --
    # flip 0x01 to reclaimable and the same call caps again.
    #
    # `lake_migrate`, `lake_bridge` and `lake_segments` are reachable through an IMPORT and nothing more.
    # Their rows promised a live consumer at the US3 kernel paging tier (T064/T066) and that consumer has
    # NOT arrived; the BOUND EXPIRED AT T039 UNMET is still true of all three, and their standing-TODO
    # lines are gone with the rows, so it is recorded here instead. Reachability is not charge (P3), and a
    # retired exemption must not be read as a satisfied promise. The debt these rows carried:
    #   lake_migrate  (T009) per-tag dispositions + identity migration -- consumers are still instruments
    #                 (lake_engine's registry-consistency assert, the T009 full-scale proof); the live
    #                 cutover migration belongs to T066.
    #   lake_bridge   (T005b) read-old/write-new format bridge -- consumers still instruments
    #                 (lake_migrate.iter_records); the live path is T013+'s paging tier.
    #   lake_segments (T005) segment writer (WAL + sealed Arrow IPC) -- the migrator and the bridge read it
    #                 as instruments; the live-path consumer is T066.
    # All three keep BOUND EXPIRED AT T039 UNMET, recorded and not re-dated.
    "episode_index": (
        "permanent",
        "specs/022 T102 (R1) P3, r1-bounded-recall.md 2.11: the SUCCESSOR deep tier, DORMANT BY DESIGN "
        "until the deciding run adopts it (nothing in engine/ calls it; on KEEP the module is reverted "
        "per P3). It is the candidate the audit measures, so it is exempt with that reason, not wired",
    ),
    "recall_audit": (
        "permanent",
        "specs/022 T102 (R1), r1-bounded-recall.md A4: the bounded-recall audit's MEASUREMENT "
        "INSTRUMENT core (P3 disposition 3, benchmark harness, permanent). It imports no retrieval or "
        "storage reader at module level and is never constructed BY a brain; the brain-touching arms "
        "are owed to the campaign build arc",
    ),
    "lake_index": (
        "wire",
        "specs/022 T007: the derived pointer index (sqlite WAL, stdlib). EXPIRY RE-EVALUATED "
        "AT T012: the rebuild gate (T008) consumes it as a CI instrument and the close-out "
        "did not cut the live lake over, so the live-path consumer is the US3 kernel block's "
        "paged reads (T064/T066). BOUND EXPIRED AT T039 UNMET (US1 audit B3, 2026-08-25; "
        "recorded, not re-dated). Printed by the standing-TODO arm every run",
    ),
    "unit_organization": (
        "wire",
        "specs/022 G7 (T115) P4: the T1 / T4 decision instrument -- a benchmark harness, never on a "
        "tick (lead ruling, 2026-10-04). Its consumers are G3's growth-loop campaign runner (T1's "
        "arms on G3's seeds 9300-9307) and G4's wiring run (T4's arms on G7's seeds 13210-13217). "
        "RETIRES from EXEMPT when either consumer imports it on its campaign path",
    ),
    "region_charge_gate": (
        "permanent",
        "specs/022 T022: the region-granularity charge verdict (reachable AND measured "
        "port-edge attribution; registration never greens). BINDING since T039 wrote the "
        "floor (2026-08-22; asserts charged_count >= tools/region_charge_floor.json -- this "
        "row said report-only for three days after, US1 audit m4); a CI/run_selfchecks "
        "instrument, never on a tick -- the policy_manifest disposition",
    ),
    "atlas_node_gate": (
        "permanent",
        "specs/022 T024: connectome-node naming census (every NODES id named by >=1 module "
        "in its region or dated-EXEMPT; 23 day-one phantoms recorded, ratchet down only). "
        "A CI/run_selfchecks instrument, never on a tick -- the policy_manifest disposition",
    ),
    # selfcheck_cache needs NO exemption: run_selfchecks.py is an external root and its
    # --carry import makes the module live-reachable -- the stale-exemption arm proved it
    # by refusing the row this comment replaces (the gate working, twice in one spec).
    # envelope_hash_gate's `permanent` row RETIRED at T053-ii (2026-08-31): reachable through
    # the same rule_composer import cluster, so an EXEMPT row would be the stale-exemption
    # red. It remains a CI/run_selfchecks instrument that reads and compares the five
    # brainstem files' bytes -- never on a tick, the envelope never its target (its docstring
    # and the T021b record carry that); reachability changes nothing about the approval act.
    # interoceptive_integration: EXEMPTION RETIRED 2026-08-22 (specs/022 T039f), and it is the
    # measurement that retired it, not the wire. The row promised a coalition consumer at
    # T030/T031; T039b measured that sink OUT OF RANGE and refused it. The row then named the
    # sink that does work -- threshold modulation, the producer's own claim -- and bound its own
    # retirement to "the measurement that shows a consumer's own output changing, and by nothing
    # else". That measurement is tests/test_interoceptive_ignition.py. DISCLOSED because it would
    # otherwise read as work: the single import in engine/brain.py flips this region to CHARGED on
    # its own, consumer or no consumer. The import is the cheap half; the charge is the measured
    # one, and only the second is evidence.
    "organoid_ingest": (
        "permanent",
        "specs/022 OG1 (T118) Stage 0, DATED 2026-10-23: the DANDI 001603 organoid NWB ingest -- "
        "refusal gates (licence, streamed bytes, index incl. non-finite/negative times, time units "
        "and the raster-edge span, exact depositor raster), each with its constructed red in its own "
        "self-check (run_selfchecks), no download in CI. NEVER on a tick. Pushed WITHOUT a consumer "
        "(owner 2026-10-23, path 1 of the OG1 debate verdict, board #4729; Amendment A6). OUTCOME, "
        "re-dated 2026-10-23 (A9): the ONE Stage 1 candidate ran ONCE on the independently frozen "
        "acceptance battery and FAILED it (#4854: P-b25 7/10 against a bar of 8; every red row "
        "rejected), so Stage 1 is NOT BUILT, no NULL-RECORD, and Stage 0b (A8) is NOT BUILT. OWNER "
        "RULING 2026-10-23 (A10, verbatim): 'Keep organoid_ingest as a reference-data ingest for a "
        "possible new Stage 1 pre-registration; its dormancy row stands, re-dated.' Re-dated "
        "2026-10-23. Retire conditions: a NEW Stage 1 pre-registration that consumes it -> this row "
        "follows that pre-registration (a PASS retires it when Stage 2's afferent modality row reaches "
        "the module; a readable FAIL -> A4.9's arbiter amendment and NULL-RECORD, 'scale-retest' under "
        "the P8 amendment, then A8 section 11); no new Stage 1 pre-registration frozen within 3 pushed "
        "arcs -> the owner is asked again whether to keep it or retire it by deletion with its pin and "
        "tests (an integrator review trigger, disclosed in A10; REVIEW-ONLY, since nothing counts arcs, "
        "and 3 is a chosen interval, not derived). Disposition 'wire' -> 'permanent' (awaiting-prerequisite: no wiring wave is pending after A9; rv-arc1-b B-m11), OWNER 2026-10-25, verbatim: 'I approve ... the organoid exempt wording'; the module, its pin and its tests are unchanged.",
    ),
    "representational_drift": (
        "permanent",
        "specs/022 D-R0 (pre-registration d-r0-representational-drift-instrument.md 2.1), DATED 2026-11-03: the "
        "Marks & Goard stability index (stability_index, mov_index, DriftReading) and its four synthetic "
        "criteria. Consumers: run_selfchecks (the synthetic reds) and instruments/d_r0_part_a.py (Part A E1); never on "
        "a tick. RETIRE CONDITION: the verdict INSTRUMENT BLIND -> repair (a NEW pre-registration) or delete; "
        "no D-R* study consuming stability_index registered within 3 pushed arcs after the verdict -> the owner "
        "is asked whether to keep it (an integrator review trigger; nothing counts arcs).",
    ),
    "ophys_ingest": (
        "permanent",
        "specs/022 D-R0 (pre-registration 2.1, 2.4), DATED 2026-11-03: the Marks & Goard .mat reader; only the "
        "loadmat reading is new (licence, pin and bytes are organoid_ingest's). Appends every read to "
        "tools/d_r0_dev_log.jsonl, refuses a dirty src/ or tools/ tree, never writes the lake (P4b; its "
        "self-check carries the constructed red). Consumers: run_selfchecks and instruments/d_r0_part_a.py (ophys_layout retired 2026-11-15); never on "
        "a tick. RETIRE CONDITION: the verdict INSTRUMENT BLIND -> repair (a NEW pre-registration) or delete; "
        "no D-R* study consuming it registered within 3 pushed arcs after the verdict -> the owner is asked.",
    ),
    "d_r0_part_a": (
        "permanent",
        "specs/022 D-R0 (pre-registration 2.3, 2.4; evidence section 11), DATED 2026-11-04: the Part A driver "
        "(E1 per mouse, the held-out freeze gate, read-once), moved from tools/d_r0_partA.py (owner 'Move D-R0 "
        "tools'; P4c). Consumers: run_selfchecks (seven freeze reds on synthetic input) and the launcher's "
        "`python -m` run; never on a tick. RETIRE CONDITION: the verdict INSTRUMENT BLIND -> repair (a NEW "
        "pre-registration) or delete; the D-R0 verdict read -> the owner is asked whether to keep it.",
    ),
    "allen_drift": (
        "permanent",
        "Final project (owner 2026-11-15), DATED 2026-11-15: D0 Part A on Allen V1 -- the frozen range-read "
        "extraction and the held-out analysis (prereg d0-partA-heldout-prereg.md), moved from tools/d0_allen (P4c); "
        "the frozen code is kept as sha256-pinned records in tools/d0_allen/frozen-code and AST-checked by the "
        "self-check. Consumers: run_selfchecks and the `python -m` run; never on a tick. RETIRE CONDITION: no "
        "D-R* study consumes it within 3 pushed arcs after the final project -> the owner is asked.",
    ),
    "h01_ingest": (
        "wire",
        "specs/022 T062, DATED 2026-09-09: the H01 c3 synapse-graph ingest and the population it "
        "constructs. Reachable from run_selfchecks (the offline gate: 8 refusals, each with its "
        "constructed red, on synthetic fixtures plus the tracked real-release header), NEVER from "
        "a tick -- the artifact is read ONCE at construction of a population and nothing on a live "
        "path reads it again, which is the specs/011 data-model.md 3 rule that makes a seeded "
        "value MOVABLE rather than pinned. THE NAMED CONSUMER IS T063, the three-arm "
        "seeded/random/wrong drift harness (instruments/prior_drift_harness.py), which is the row that "
        "turns this population into a beatable prior; this exemption retires the day T063 lands. "
        "Stated as a wire and not as 'permanent' deliberately: an ingest whose output nothing ever "
        "consumes is exactly the dormancy P3 names, and cortical_prior's own exemption is the "
        "precedent for how such a row is RETIRED once a live root reaches the module. Note what "
        "this row does NOT claim -- it is not the kernel wire. kernel_state's and kernel_tick's "
        "rows name T062's ingested population as their live consumer; constructing that population "
        "here does not by itself re-arm those, because a population built inside a self-check is "
        "an instrument, not a tick. "
        "APPENDED 2026-09-09, the text above kept VERBATIM (a row that rewrites its own "
        "justification destroys the record of what it used to claim): T063 LANDED AND ITS ANSWER "
        "WAS NO, so this row is RE-DATED rather than retired. The campaign read the PLANTED "
        "control MET at t = +9.2601 -- the instrument is NOT blind, so the verdict is read -- and "
        "then conjunct (b) NOT MET at t = -0.2277: the H01 WIRING BEYOND ITS MARGINALS does not "
        "beat its degree-, sign- and magnitude-matched null on that task. 2.9's clause for that "
        "combination is exact, and it is applied here: US3's beatable prior is recorded NOT MET "
        "for that component; `cortical_prior` and T062's artifact remain REFERENCE DATA, "
        "untouched; and THE SEEDED POPULATION CONSTRUCTOR `h01_ingest.population()` LOSES ITS "
        "PRIOR ROLE. What the sentence above calls 'the row that turns this population into a "
        "beatable prior' is the row that measured it is not one. THE CONSUMER IS UNCHANGED AND "
        "THE ROLE IS NOT: `instruments/prior_drift_harness` still reaches this module, now as the "
        "harness's FIXTURE -- the population an instrument constructs and scores -- and no longer "
        "as a prior anything is seeded from. This exemption therefore does NOT retire the day "
        "T063 lands, as the text above promised: T063 landed, and what it changed is the role, "
        "not the reachability. The narrowness of the claim is 2.2's own and is restated because "
        "it bounds what was just recorded -- the null RETAINS H01's degrees, signs and weight "
        "magnitudes, so this cannot separate 'H01 contributes nothing' from 'H01's useful "
        "information is exactly what both arms share', and nothing beyond that component is "
        "claimed. Also unchanged: this is still not the kernel wire, and kernel_state's and "
        "kernel_tick's rows are untouched by any of it -- an instrument that ticks a scratch "
        "population is not the live consumer those rows name (T063 2.8)",
    ),
    "prior_drift_harness": (
        "permanent",
        "specs/022 T063, DATED 2026-09-09: the three-arm seeded/random/wrong drift harness with "
        "SC-006's two reds, the PLANTED positive control and the FROZEN twin. A "
        "CI/run_selfchecks MEASUREMENT INSTRUMENT on a SCRATCH population -- it constructs its "
        "own artifact and its own KernelState/Synapses/KernelTick under a throwaway NORD_HOME and "
        "is never constructed BY a brain, which is the amdahl_gate / determinism_gate / "
        "perf_baseline shape exactly. Reachable from run_selfchecks (the offline check: red 1 on "
        "the constructed lr = 0 pin, red 2's predicate on its constructed input, the PLANTED "
        "control, the WRONG arm's measured validity precondition, and every nuisance refusal), "
        "never from a tick. It is the CONSUMER kernel_plasticity's row names; it is NOT the live "
        "consumer kernel_tick's and kernel_state's rows name, and T063 2.8 records that an "
        "instrument that ticks a scratch population discharges neither. "
        "APPENDED 2026-09-09 (the text above is kept VERBATIM, including the sentence about "
        "kernel_plasticity's row, because a row that rewrites its own justification destroys the "
        "record of what it used to say): THAT ROW IS GONE. `substrate/kernel_plasticity` was "
        "DELETED on its own retention criterion -- T063's campaign read t(d_f) = -13.0154 with "
        "the FROZEN twin ahead of the learning arm on every one of the 8 seeds, and 2.9 says a "
        "learner that moves weights without an attributed benefit is a null. The exemption's own "
        "warning was the thing that came true: it was stated as a wire and not as permanent "
        "BECAUSE a learner whose only caller is a measurement instrument is exactly the dormancy "
        "P3 names, and it retired by DELETION rather than by a live path reaching it. This module "
        "is unchanged in disposition -- still a CI/run_selfchecks instrument on a scratch "
        "population, still never on a tick -- but it is now a NO-LEARNER instrument: its offline "
        "check reads the no-learner refusal in red 1's slot (never the word PINNED), measures per "
        "arm that four diagnostic lines and both distances are zero, and keeps PLANTED, the WRONG "
        "arm's validity precondition, the D ladder, the projection, the settling clause, the "
        "campaign guard and every nuisance refusal. Conjunct (a) reads NOT READ from here on: "
        "drift is not measurable without a learner, and specs/011's FR-008/FR-009 stay OPEN",
    ),
    "readout_staleness": (
        "permanent",
        "specs/022 L1b-STALE (T121, LS-R1), DATED 2026-10-29: the readout-staleness instrument -- "
        "shadow re-solve and calibration readings, the OJA/RAND comparison operators, the "
        "rotation/null-split drift readings and the instance-level `instrument_engine` wrapper. A "
        "CI/run_selfchecks MEASUREMENT INSTRUMENT on SCRATCH brains: its bare invocation builds no "
        "brain, touches no lake and no network, and the wrapper is attached to a scratch engine's "
        "instance by a campaign driver, never constructed BY a brain and never on a tick; the shadow "
        "re-solve writes nothing back (R2's hash holds it). That is the prior_drift_harness / "
        "report_order_probe shape exactly, so it is `permanent`, not a wire. Pre-registration: "
        "evidence/d1-readout-staleness.md",
    ),
    "paired_contrast": (
        "permanent",
        "GAP7 commit 2, DATED 2026-11-19: what remains of the seed-paired-statistic module after "
        "the statistic itself (T_BAR, paired_t, permutation_fpr, contrast, the MITM constants) "
        "moved to the shared infra/paired_statistic, which the live faculties import: the seeded "
        "Monte-Carlo FPR mode (permutation_fpr_mc, mc_label; the sample sizes beyond the exact "
        "path) and the g9 constructed-record fixture logic (evaluate_g9_primary_records, which "
        "refuses every real or deciding purpose). A CI/run_selfchecks MEASUREMENT INSTRUMENT, "
        "pure functions over supplied diffs and records, no brain, no lake, never on a tick: "
        "the g5_part_d_reading shape. Consumers: run_selfchecks (its own self-check), "
        "readout_staleness (the MC mode; itself a permanent instrument) and "
        "tests/test_paired_contrast.py. Before the move this module was reachable only because "
        "it HELD the statistic the faculties import; that reachability was never a charge of the "
        "campaign half, and the row says so rather than claiming a wire. The g9 constructed-record "
        "half (evaluate_g9_primary_records and its _g9_* fixtures) has no consumer outside "
        "tests/test_paired_contrast.py and refuses every deciding purpose. RETIRE CONDITION: delete "
        "that half (P2/P3 deletion) once the G9 campaign's own record reader supersedes it or it "
        "has no test left that needs it, and drop this row when the module is the MC mode alone and "
        "readout_staleness reaches a live path, or when the module is deleted",
    ),
    "report_order_probe": (
        "permanent",
        "RE-EXEMPTED 2026-11-19 (GAP7 commit 3): the one pure reader that made this module reachable, "
        "`_t081_top_margin`, moved to engine/report_channel (engine code never imports an instrument, "
        "P4d); Brain.state reads it there, so nothing live imports this module any more. The reason "
        "retired on 2026-09-16 stands again, VERBATIM: MEASUREMENT INSTRUMENT (specs/022 T081 [US4], "
        "the C5 row report_order): reads the LIVE arm's report channel off a SCRATCH brain "
        "(throwaway_home, persist=False) and scores it against LESIONED CLONES of the very workspace "
        "state that produced it -- the reported content's attractor charge zeroed on one clone, an "
        "unreported pool's on another. THE LESION IS APPLIED TO A COPY: the live workspace is never "
        "perturbed, and a clone's subscribers and output ring are detached, so no copy can deliver a "
        "broadcast or write a lake byte. Its consumers are its __main__ self-check (2.4's six "
        "reachable reds on constructed workspaces), tests/test_report_order_probe.py, and the T081 "
        "campaign (--t081-campaign, which pins tools/t081_report_order.json once). Wiring it to the "
        "tick would make the observer part of the observed -- the same reason ignition_instrument and "
        "binding_instrument are not tick faculties",
    ),
    "attention_schema": (
        "permanent",
        "specs/022 T078 Part I instrument, DATED 2026-09-15: the G3 task-binding gate (MI between "
        "the attention control state at t and the committed action at t+1, against a "
        "2,000-permutation floor) and the G4 content-leakage gate (a held-out decode of the frame "
        "label from the candidate u_t against a 200-draw label-shuffle band, beside the matched "
        "content decode), plus their six reds on CONSTRUCTED streams. A CI/run_selfchecks "
        "MEASUREMENT INSTRUMENT on a SCRATCH brain (make_brain under throwaway_home, "
        "persist=False) -- it constructs its own brain and is never constructed BY one, which is "
        "the amdahl_gate / determinism_gate / perf_baseline shape exactly. Reachable from "
        "run_selfchecks (the six reds run on constructed streams with no brain and no lake), "
        "never from a tick. PART I ADDS NO WIRE: there is no attention schema in it, and "
        "brain.py's `_attend_real_stream` keeps `goal=None` byte-identical. The ONE live wire "
        "(Head A's endogenous band preference fed to LearnedAttention.attend as the top-down "
        "goal) lands in Part II (2.11) -- or the row STOPS at G3 / VOIDS at G4, in which case no "
        "ACS is ever built and THIS EXEMPTION IS RETIRED WITH THE ROW. It is stated as permanent "
        "rather than as a wire because the instrument is legitimately an instrument on either "
        "branch; what is conditional is whether a SECOND, live module follows it. "
        "2026-09-15, AFTER the campaign (the sentences above were written at 3485853, BEFORE it): "
        "the STOP branch fired -- G3 STOP beside a G4 PASS, "
        "specs/022-unified-brain-arc/evidence/t078-attention-schema.md 3.4 -- so Part II (2.11) is "
        "not built and no live wire follows this instrument",
    ),
    "amdahl_gate": (
        "permanent",
        "specs/008 Gate Zero / specs/022 S6: the Amdahl ceiling of a delivery-path conversion, read "
        "by neutering the per-object neuron path on a SCRATCH brain (throwaway NORD_HOME, "
        "persist=False) and re-timing paired wake ticks. A CI/run_selfchecks MEASUREMENT "
        "INSTRUMENT, never on a tick -- it constructs its own brains and is never constructed BY "
        "one. Same disposition as determinism_gate and perf_baseline: reachable from "
        "run_selfchecks, never from a tick",
    ),
    "perf_baseline": (
        "permanent",
        "the pinned-host performance ratchet (specs/022 T001) -- a measurement instrument, not a "
        "tick faculty. Records/asserts wake-tick p50/p95 + D: IOPS against tools/perf_baseline.json; "
        "bare invocation is a cheap wiring check. Same disposition as policy_manifest above: "
        "reachable from run_selfchecks and CI, never from a tick",
    ),
    "import_manifest": (
        "permanent",
        "the cross-tier canary -- a CI self-check covering the governed -> ungoverned lazy imports "
        "this gate cannot see (reasoning/ and training/ are outside BRAIN_MODULES), not a tick faculty",
    ),
    "world_red_probe": (
        "permanent",
        "the world-red instrument (specs/022 Phase 1 W3) -- a measurement instrument, not a tick "
        "faculty. Same disposition as perf_baseline above: reachable from run_selfchecks (bare "
        "invocation is a 0.07 s wiring check over synthetic series), never from a tick. Wiring it "
        "into a live path would be the dead consumer P3's own honesty guard forbids -- it OBSERVES "
        "the two curiosity chains and must not perturb them",
    ),
    "web_lookup": (
        "wire",
        "the web lookup's readers, 2026-12-27, second slice of the row A and B signed "
        "(evidence/web-lookup-ROW-1227.md, section 3; its record type and inbox have no entry since "
        "2026-12-28: the brain's teach door asks web_records whether a web group may be taught). The signed "
        "source table's rules, given pages by a caller. No live caller by design. Consumers "
        "today: web_fetch, run_selfchecks and tests/test_web_lookup.py. OWNER: the web lookup row, whose own test passed "
        "on 2026-12-28 (one brain). RETIRE CONDITION: the owner is asked by 2027-05-15 whether the lookup may be switched "
        "on; on a no, or when A and B find something that does the job better (P2), the row is withdrawn and the module "
        "and its tests are deleted by 2027-05-31. Without an answer it stays off, and A and B set the next look.",
    ),
    "web_fetch": (
        "wire",
        "the web lookup's fetching process, 2026-12-27, third slice of the same row as web_lookup (which "
        "see). A process of its own that no brain code may import, so this row can only end with the "
        "lookup: nothing starts it before the row's test has passed and the owner says yes. Consumers "
        "today: run_selfchecks and tests/test_web_fetch.py. OWNER: the web lookup row. RETIRE CONDITION: "
        "a start script names it as a process entry point, or the row is withdrawn and the module and its "
        "tests are deleted. Decided with web_lookup.",
    ),
    "pairs_group": (
        "wire",
        "the brain grows the group of neurons that web_think thinks with, 2026-12-27, same row as "
        "web_lookup (which see; evidence/pairs-group-born-DESIGN-1227.md). No live caller by design: it "
        "refuses the living brain. Consumers today: combined_skill, in scratch homes only, and "
        "tests/test_pairs_group.py; the row's own test used it on 2026-12-28. OWNER: the web lookup row. RETIRE "
        "CONDITION: it goes on the day when combined_skill and web_think are both gone.",
    ),
    "web_think": (
        "wire",
        "two web facts through a rule that a group of neurons learned, 2026-12-27, fourth slice of the same "
        "row as web_lookup (which see; evidence/two-answers-group-DESIGN-1227.md and "
        "web-again-and-corrections-DESIGN-1227.md). Called by curiosity_pick, in scratch homes only. No live caller by "
        "design: the living brain refuses such a group. Consumers today: run_selfchecks and "
        "tests/test_web_think.py. OWNER: the web lookup row. RETIRE CONDITION: work_out and look_again are called from a "
        "live path after the row's test and the owner's yes, or the row is withdrawn and the module and its "
        "tests are deleted. Decided like web_lookup, by a second question to the owner: may such a group be grown on the "
        "living brain?",
    ),
    "everyday_battery": (
        "wire",
        "specs/022 Phase 4 row C0, DATED 2026-09-17: the L12 audit's 20-item everyday battery as a "
        "governed SCORER -- the frozen answer key, 2.3's ordered classifier and 2.5's five "
        "constructed reds. A CI/run_selfchecks MEASUREMENT INSTRUMENT: its bare invocation touches "
        "no brain, no lake and no network, and its only brain-touching path (`run_seed`, reached "
        "from `--c0-campaign` alone) constructs its own scratch brains -- make_brain(persist=False) "
        "under throwaway_home -- and is never constructed BY one. That is the attention_schema / "
        "report_order_probe / prior_drift_harness shape exactly. "
        "IT CANNOT BE WIRED TO A TICK, and the reason is P4b, not convenience: the answer path it "
        "scores is `Brain.respond(q, human=True)`, the chat lane, which INGESTS every question into "
        "the one durable lake. Twenty-four synthetic questions per run written into brain_lake.bin "
        "would be the instrument contaminating the thing it measures (C0 pre-registration fact 4), "
        "so its number reaches a surface only as a PINNED campaign reading that says so. "
        "THE RETIREMENT CONDITION, and it is a wire rather than a permanent BECAUSE one exists "
        "(2.6): the plan's C-R2 is the named consumer -- this scorer is what makes that red "
        "reachable at all, C-R2 CONSUMES it, and THIS EXEMPTION RETIRES THE DAY C2 LANDS. A scorer "
        "whose only caller is its own self-check past that day is exactly the dormancy P3 names",
    ),
    "move_gate": (
        "permanent",
        "specs/022 G8's G-R8 instrument (evidence g8-reorganization.md 2.6, landed at S1a): the gate "
        "census of a tree, its diff against a stage's pre-registered delta, and the planted reds "
        "that prove it can see. A CI/run_selfchecks instrument run once per G8 stage, never on a "
        "tick and never constructed by one: it is stdlib-only and imports nothing of the package "
        "it measures, because the tree it censuses is an export, not the running brain -- the "
        "policy_manifest disposition",
    ),
    "replay_hydration": (
        "permanent",
        "specs/022 R2 (T103), evidence r2-typed-replay-hydration.md 2.2 + the dated pre-data amendment 2026-10-15: the "
        "R2 campaign INSTRUMENT (K0-K4 kill points, twins, base-head I_K1/I_K2, the 2.4 reds, FAILWRITE, "
        "P3's K1g arms). A benchmark harness run as an entrypoint (--campaign/--seed, confirmatory seeds "
        "refused unless R2_CONFIRMATORY_GO names ONE part, P1, P2 or P3, and every seed is in that part's "
        "block or reserve); it measures the brain's R2 mechanism and is never on the live tick by design",
    ),
    "sleep_pressure": (
        "wire",
        "specs/022 G6 (T114) part (c), evidence g6-sleep-durable-memory.md 2.5/2.16 A6/A7: the "
        "learning-load pressure HARNESS (budget-matched rescheduling over the brain's own Brain.tick, "
        "the gate answered from a plan). Retires at G6's P4: the pressure input lands in "
        "sleep/circadian_clock.py + Brain.tick after the deciding test (C13), or the input is deleted "
        "on its null and this harness with it",
    ),
    "sleep_length_arms": (
        "retire",
        "specs/022 G6 (T114) part (e), docs/handoff/G6-SOLVE-SLEEP-DESIGN-1228.md section 3, dated 2026-12-28: "
        "the PRACTICE harness for longer sleep in stages (equal-work arms on R3's exposed seeds, each arm its own "
        "scratch home and processes), run by hand, never on a tick. Owner = the thread 'Let solved problems ask "
        "for sleep'; removed in the first batch after 33, at the latest 2027-03-31. Removal agreed by A and B on "
        "2027-01-01; nothing uses it",
    ),
    "g5_part_d2": (
        "permanent",
        "specs/022 T113 (G5) Part D D2 step 1 (dated 2026-12-14, g5-d2-DESIGN-DRAFT-1214.md): a governed "
        "measurement instrument (the return path's INTACT / NEUTER / ZERO / TSHUF arms and PD-P2's planted "
        "reds) on a private throwaway Brain; consumers: run_selfchecks (bare self-check, no Brain) and "
        "tests/test_g5_part_d2.py; never on a tick",
    ),
    "engine_generation": (
        "permanent",
        "G10 (DRAFT, PR 28): the driver for a full engine generation on a carried lake -- a real brain in a "
        "persisted throwaway home, restarted and re-read in a fresh process between generations, with the tick "
        "budget B counted by the driver. A governed measurement instrument run by a campaign driver, never on the "
        "live tick (P3); claims no capability. RETIRE CONDITION: the G10 pre-registration is withdrawn, or G10's "
        "campaign imports it (then reachability or the campaign's own row replaces this entry)",
    ),
    "generation_twin": (
        "permanent",
        "G10 rung 1 (evidence rsi-top-goal-amendment-DRAFT-2026-12-05.md on PR 28, D1): the generation stream and "
        "its fresh-start (AMNESIC) twin over G3's arm adapter. A governed measurement instrument run by a campaign "
        "driver, never on the live tick (P3). Scaffolding under P0's guard: no campaign calls it yet, and the grown "
        "segment does not carry until G9's unique unit keys land. RETIRE CONDITION: the G10 pre-registration is "
        "withdrawn, or G10's campaign imports it (then reachability or the campaign's own row replaces this entry)",
    ),
    "g6_mask_binding": (
        "wire",
        "specs/022 G6 (T114) part (b), evidence g6-sleep-durable-memory.md 2.4/2.16 A3/A13/A14 and the "
        "2026-10-15 pre-data amendment A4 (b): the deciding-integration HARNESS (real mask domains over "
        "born units and their feed/readout/return synapses, reversible apply, measured work, durable "
        "once-only final judgment, campaign_b). Pre-data: run_selfchecks and tests/test_g6_mask_binding.py "
        "only. Retires at G6's P4: the adopted pruner is ported into the sleep path after the deciding "
        "read, or the search is deleted on its null and this harness with it",
    ),
    "g6_legacy_adapters": (
        "wire",
        "specs/022 G6 (T114), 2026-10-15 pre-data amendment A6 (legacy reversible adapters) and Luan's "
        "Dec 5 ruling (whole units, reversible overlay): masks the census's REQUIRED_UNMAPPED legacy "
        "populations for g6_mask_binding's eligible domain. Pre-data: run_selfchecks and "
        "tests/test_g6_legacy_adapters.py only. Retires with g6_mask_binding at G6's P4",
    ),
    "g6_posed_binding": (
        "wire",
        "specs/022 G6 (T114) part (b), 2026-10-15 pre-data amendment A4 (b) and Luan's Dec 5 ruling (one "
        "teaching pass with the brain's own rule): binds g6_mask_binding's reader contract to staged "
        "copies of the posed actors. Pre-data: tests/test_g6_posed_binding.py only; the deciding read "
        "waits on a solved population. Retires with g6_mask_binding at G6's P4",
    ),
    "g6_rem_v2_prereg": (
        "permanent",
        "specs/022 G6 (T114) part (e): the REM v2 adoption screen's driver (docs/handoff/"
        "G6-REM-V2-PREREG-DRAFT-1221.md, reviewers A+B confirmed 2026-12-21): one counted read on "
        "50640-50647, spent. A measurement harness, kept: NOT ADOPTED and INCONCLUSIVE on benefit (unsized "
        "read, record docs/handoff/g6-rem-v2-screen-1221/), so P8 item 4 allows no deletion. rem_v2 stays "
        "refused for new plans (LIFECYCLE) and waits for a sized pre-registration; held plans still redo",
    ),
    "g4_part_d": (
        "permanent",
        "specs/022 T112 (G4) Part D / T2: a governed measurement instrument (DRAFT amendment "
        "g4-part-d-amendment-DRAFT-1205.md): the W1 afferent draw and T2's positive control; consumers: "
        "run_selfchecks (bare self-check, synthetic record) and tests/test_g4_part_d.py; never on a tick",
    ),
    "g4_t2_cascade": (
        "permanent",
        "specs/022 T112 (G4) T2: a governed measurement instrument (DRAFT design "
        "g4-t2-cascade/DESIGN-PCX-1214.md): T2's positive control on the grown cascade; consumers: "
        "run_selfchecks (bare self-check, planted record) and tests/test_g4_t2_cascade.py; never on a tick",
    ),
    "g4_part_e": (
        "permanent",
        "specs/022 T112 (G4) Part E: a governed measurement instrument (DRAFT amendment "
        "g4-part-e/PART-E-AMENDMENT-DRAFT-1221.md): T4's wiring half on a Part B record; consumers: "
        "run_selfchecks (bare self-check, synthetic record) and tests/test_g4_part_e.py; never on a tick",
    ),
    "growth_campaign": (
        "permanent",
        "specs/022 T111 (G3) P4b: a governed measurement instrument (the growth campaign's score, verdict and "
        "isolation), reached by its own CLI and its arm runners, which launch subprocess arms and must never "
        "sit on the live tick",
    ),
    "g10_arms": (
        "permanent",
        "G10 pre-registration DRAFT (evidence g10-prereg-DRAFT.md section 3): the part (b) arm runners over a binder. "
        "A governed campaign harness run by a driver on scratch archives, never on the live tick (P3); it refuses the "
        "live home through record_setting. Only a fixture binder exists. RETIRE CONDITION: the G10 pre-registration is "
        "withdrawn, or the engine binder imports it (then this entry is replaced by the campaign's own row)",
    ),
    "g10_pilot": (
        "permanent",
        "G10 pre-registration 8e E5.11 (design g10-pilot-runner-DESIGN-1215 r2): the stream pilot runner. Reached only "
        "by the pilot's command line, no live path by design (P3); it composes g10_arms with a binder on throwaway "
        "homes. RETIRE CONDITION: the G10 pre-registration is withdrawn or the pilot is superseded by amendment",
    ),
    "g10_engine_binder": (
        "permanent",
        "G10 pre-registration DRAFT (evidence g10-prereg-DRAFT.md section 3): the engine binder for the arm runners. "
        "A governed campaign harness over throwaway homes, never on the live tick (P3); the engine driver and the "
        "settings archive both refuse the live home. It is also the ONLY caller of Brain.adopt_harness_settings "
        "(prereg 2b): that method, the Brain._harness_settings field and its one other reader, "
        "Brain.posed_reader_lr (G3 N37.0: the bind-time reader_lr stamp), have no live consumer (P3), dated "
        "2026-12-05, expiring with G10's disposition and no later than 2027-04-30 (was 2026-12-31, then 2027-02-28; A+B "
        "2027-01-01). Only the binder of the G10 generation pilot sets them; the pilot waits for the growth verdict, the "
        "selection exam and a practice sitting on a served cap4d id. They go at once if the G10 pre-registration is "
        "withdrawn. This is the last move: no third move without a run, or a start date signed by A and B that lies "
        "within 30 days. RETIRE "
        "CONDITION: the G10 pre-registration is withdrawn",
    ),
    "g10_stage0": (
        "permanent",
        "G10 pre-registration DRAFT (evidence g10-prereg-DRAFT.md section 8a): stage 0 of the pilot, a governed "
        "run on throwaway homes with board-claimed dev seeds, never on the live tick (P3). RETIRE CONDITION: the "
        "stream pilot replaces it, or the G10 pre-registration is withdrawn",
    ),
    "problem_generator": (
        "permanent",
        "G10 generator contract (evidence g10-generator-contract-DRAFT-2026-12-05.md): the construction checks, "
        "per-world witness, content digest and self-check of the many-problem generator. Its pure half is live "
        "through readout/problem_generator_pure.py (read by readout/taught_problems.py); this half is a governed "
        "checking instrument run by run_selfchecks and the tests, never on the live tick (P3). RETIRE CONDITION: "
        "the generator contract is withdrawn",
    ),
    "capacity_family": (
        "permanent",
        "G10 capacity family contract r3 (evidence g10-capacity-family-contract-DRAFT-2026-12-06.md): construction "
        "only, out of the registered set; run by run_selfchecks, the tests and, since the 2026-12-23 read (A+B: the "
        "no-consumer line dated to 2026-12-31 is closed), instruments/g10_generator_dev.py and g10_latency_look.py; "
        "never on the live tick (P3). RETIRE CONDITION: the contract is withdrawn",
    ),
    "g10_generator_dev": (
        "permanent",
        "G10 pre-registration DRAFT (evidence g10-prereg-DRAFT.md section 8d): the generator's dev read, run once by "
        "hand on the claimed dev block and by run_selfchecks on a fixture learner; a governed measuring instrument, "
        "never on the live tick (P3); it builds no Brain and touches no lake. RETIRE CONDITION: the dev read's "
        "result note is committed and the stream pilot's script replaces it, or the G10 pre-registration is withdrawn",
    ),
    "g10_shared_weights": (
        "permanent",
        "G10 shared-weights testbed (evidence g10-shared-weights-testbed-PLAN-2026-12-05.md, r2): run once by hand "
        "on the claimed dev block and by run_selfchecks on a fixture world; a governed measuring instrument, never "
        "on the live tick (P3); it builds no Brain and touches no lake. RETIRE CONDITION: the testbed's result "
        "note is committed and no dated amendment asks a second look, or the G10 pre-registration is withdrawn",
    ),
    "g10_latency_look": (
        "permanent",
        "G10 capacity family latency why-look (evidence g10-capacity-latency-why-look-CRITERIA-2026-12-06.md, r1): "
        "replays the 3 arm-path solves once on the spent tree; a governed measuring instrument, never on the live "
        "tick (P3); it builds no Brain and touches no lake. RETIRE CONDITION: the why-look's result note is signed",
    ),
    "g10_why_not_learned": (
        "permanent",
        "G10 capacity family why-not-learned look N-A (evidence g10-capacity-why-not-learned-NA-CRITERIA-2026-12-06.md, "
        "r2): hands the arm-path run-end states to the carried certificate once; a governed measuring instrument, "
        "never on the live tick (P3); it builds no Brain and touches no lake. RETIRE CONDITION: the look's result "
        "note is signed",
    ),
    "composition_family": (
        "permanent",
        "G10 rung C composition family (evidence g10-composition-criterion-DRAFT-2026-12-06.md, r3): construction "
        "only (item-unit witness, proofs 1-4 and 6, in-band proof 2); a governed instrument, never on the live tick "
        "(P3); it builds no Brain and touches no lake. CONSUMER (renewed 2026-12-21): composition criterion "
        "amendment 3 r1 (draft, docs PR 92, unmerged; 0ca68c020 / 49df99828), whose b1 line takes ground truth from "
        "composition_family.proofs beside the E5.10 routing record; report-only; NOT MEASURABLE until rung C's served "
        "binding. RETIRE CONDITION: tasks.md T147 (the b1/b2 reader is built, or rung C's gates open) ticks; the "
        "commit that ticks T147 must rewrite or remove this row (a tick reds the gate either way). Target "
        "2027-01-31 is prose only: nothing turns red on that date",
        "T147",
    ),
    "g10_design": (
        "permanent",
        "G10 pre-registration DRAFT (evidence g10-prereg-DRAFT.md section 6): the design instrument that sizes a rung on "
        "its JOINT requirement by simulation. A governed design calculation run by hand and by run_selfchecks, never on "
        "the live tick (P3). RETIRE CONDITION: the G10 pre-registration is withdrawn, or frozen with its sizing "
        "recorded (then this entry cites the freeze)",
    ),
    "hx_examinee": (
        "permanent",
        "G10 held-out exam rung X1 B2 (evidence g10-heldout-exam-DESIGN-1215.md sec 11 B-H1, 12 B-1): the compose "
        "examinee adapter, the brain side of an hx.draw sitting spawned by sealed_exam.administer on a throwaway "
        "home. A governed measurement instrument, never on the live tick (P3). RETIRE CONDITION: the held-out exam "
        "design is withdrawn, or G10's runners import it (then this entry is replaced by reachability)",
    ),
    "hx_exam": (
        "permanent",
        "G10 held-out exam rung X1 (evidence g10-heldout-exam-DESIGN-1215.md sec 11-13): the scorer-only side of "
        "hx.draw (the 6-rule table, the seeded draw, the scorer's copy of the problem and construction checks "
        "C-1..C-6). A governed measurement instrument read by the exam scorer, never on the live tick (P3), and "
        "by design never imported by an examinee. RETIRE CONDITION: the held-out exam design is withdrawn, or "
        "sealed_exam's scorer imports it (then this entry is replaced by reachability)",
    ),
    "sealed_exam": (
        "permanent",
        "G10 design rule 5 (evidence rsi-top-goal-amendment-DRAFT-2026-12-05.md section 2): the exam scorer, a separate "
        "process over a sealed hash-chained store that sends the examinee label-free turns. A governed measurement "
        "instrument launched by a campaign driver, never on the live tick (P3). Scaffolding under P0's guard: no "
        "consumer until G10's runners exist. RETIRE CONDITION: the G10 pre-registration is withdrawn, or G10's "
        "runners import it (then this entry is replaced by reachability or by the runner's own row)",
    ),
    "aii_o6_design": (
        "permanent",
        "O-6 of the A_ii stack-repair pre-registration (evidence aii-stack-repair-prereg-DRAFT.md section 4 + Fold 2/3): "
        "the committed P1 sample-size arithmetic (exact binomial lattice, sequential design, joint three-arm lattice, "
        "seeded Monte Carlo), stdlib only and brain-free. An entrypoint-only design tool "
        "(`python src/snn_data_lake/instruments/aii_o6_design.py`, reds in tests/test_aii_o6_design.py), run before data "
        "and never on the live tick (P3). RETIRE CONDITION: the A_ii stack-repair pre-registration is resolved "
        "(its sample-size section is closed by a recorded verdict, or the pre-registration is withdrawn); then the "
        "module is deleted with its reds",
    ),
    "aii_stage_a": (
        "permanent",
        "Stage A of the A_ii stack-repair pre-registration (evidence aii-stack-repair-prereg-DRAFT.md 2.3, O-3, Fold 11): "
        "the per-mechanism loss decomposition instrument, ported from the round-6 row (P4c). It captures each POST "
        "stage by wrapping the stack instance (no stack file edited) and is run by the pre-registered stage-A read, "
        "never on the live tick (P3). RETIRE CONDITION: the A_ii stack-repair pre-registration is resolved (stage A "
        "and the confirmatory block have a recorded verdict, or the pre-registration is withdrawn); then the module "
        "is deleted with its reds",
    ),
    "aii_confirm": (
        "permanent",
        "Stage B of the A_ii stack-repair pre-registration (evidence aii-stack-repair-prereg-DRAFT.md sections 3-5, "
        "Fold 20): the confirmatory runner over seeds 8100-8129, run once by the pre-registered read "
        "(`python -m snn_data_lake.instruments.aii_confirm` is its self-check), never on the live tick (P3). "
        "RETIRE CONDITION: the A_ii stack-repair pre-registration is resolved (the confirmatory block has a recorded "
        "verdict, or the pre-registration is withdrawn); then the module is deleted with its reds",
    ),
    "gap4_cap_printer": (
        "permanent",
        "GAP4 build step 7 (PREREG-GAP4-STANDING-PROBLEM r11 section 9.2a, OPEN-9): the entrypoint-only "
        "sample-size tool that prints the per-condition seed cap (smallest n with 3 t(.95, n - 1) <= "
        "sqrt(n - 1)) and the seed total, after a planted check on constructed quantile tables. It reads "
        "no data, reuses pool_selection.t_quantile, and is run before data "
        "(`python -m snn_data_lake.instruments.gap4_cap_printer`, reds in tests/test_gap4_cap_printer.py), "
        "never on the live tick (P3). RETIRE CONDITION: the GAP4 pre-registration's count is frozen and its "
        "main report is recorded, or the pre-registration is withdrawn; then the module is deleted with "
        "its reds",
    ),
    "growth_stop_copy_read": (
        "permanent",
        "the growth-stop COPY READ (growth-stop-copy-read-PLAN-DRAFT-1205.md r1): a twin replay of a COPY of a home's percept pairs, read-only (`python -m snn_data_lake.instruments.growth_stop_copy_read COPY OUT --seed S --seed-source ...`; bare invocation is its planted self-check; reds in tests/test_growth_stop_copy_read.py). RETIRE CONDITION: the growth-stop eps rule is decided (adopted or withdrawn) and its read is recorded; then the module is deleted with its reds. Promoted 2026-12-10 under P4c (A+B compose ruling); an operator/evidence tool, never on the live tick (P3).",
    ),
    "g3_learnability_classify": (
        "permanent",
        "the G3 learnability look's classifier (g3-learnability-look-1208.md, plan r3): classifies a replay log's stuck teaching codes C1/C2/C4/MOVING (`python -m snn_data_lake.instruments.g3_learnability_classify LOG.jsonl`; bare invocation runs its three reds). RETIRE CONDITION: the filtered-births row (g3-filtered-births-DESIGN-1208.md) is closed; then the module is deleted. Promoted 2026-12-10 under P4c (A+B compose ruling); an operator/evidence tool, never on the live tick (P3).",
    ),
    "retention_fresh_block": (
        "permanent",
        "the retention fresh-block plan's driver (g3-retention-fresh-block-PLAN-DRAFT-1205.md r2, A+B): refuses the block 9440-9447 without the written go (growth_campaign.preflight); smoke on 9900-9999 only. Bare invocation is its self-check; reds in tests/test_one_grower_retention.py. RETIRE CONDITION: the block's rows are read and recorded, or the plan is withdrawn; then the module is deleted with its reds. Promoted 2026-12-10 under P4c (A+B compose ruling); an operator/evidence tool, never on the live tick (P3). "
        "MET 2027-01-01: the plan is withdrawn (A+B). Module and tests go with the first batch after 33, at the latest "
        "2027-03-31. Owner: the G3 growth thread.",
    ),
    "widening_runs": (
        "permanent",
        "the runner for docs/handoff/phase-b/widening/PLACEMENT-TEST-AND-DIAGNOSTICS-1205.md (frozen text; RESULT-1205.md records its runs, copy pinned at f517a617fbc7): fixture seeds only, never opens a lake. Bare invocation is its self-check. RETIRE CONDITION: the widening row is closed in PLAN-FINAL; then the module is deleted. Promoted 2026-12-10 under P4c (A+B compose ruling); an operator/evidence tool, never on the live tick (P3).",
    ),
    "g3_births_power_sim": (
        "permanent",
        "the pre-claim power simulations that sized the G3 births rows in force (g3-filtered-births-DESIGN-1208.md r2: rule B n = 24, fallback rule A n = 20, and the r1 >= 6 bar's 0.53); stdlib only (`python -m snn_data_lake.instruments.g3_births_power_sim table`; bare invocation asserts the 19 recorded cells at seed 1208 within 0.0055 and the FILTERED guard row's 20/24 floor as an exact binomial). RETIRE CONDITION: the filtered-births rows (POOL and the FILTERED guard row) are closed and read; then the module is deleted. Promoted 2026-12-10 under P4c (A+B compose ruling, round 3); an evidence tool, never on the live tick (P3).",
    ),
    "gap4_refusal_count": (
        "permanent",
        "GAP4 build step 11 (r21-FROZEN 3.3a item 12, reviewers A and B 2026-12-05): the READ-ONLY count "
        "of what the percept transition fold refuses on a COPY of a real lake (D-1 record section 18, rule "
        "3a). An operator tool run on a lake copy "
        "(`python -m snn_data_lake.instruments.gap4_refusal_count COPY.bin`; bare invocation is its "
        "planted self-check; the fold is pinned by tests/test_gap4_fold_count.py), never on the live "
        "tick (P3). Promoted 2026-12-10 from specs/022 evidence under P4c. RETIRE CONDITION: the boot's "
        "own strict scan reports the same refusals by reason, or GAP4 step 11 is withdrawn; then the "
        "module is deleted with its reds",
    ),
    # 2026-10-13 owner2106: staged_sleep_bout (now engine/staged_sleep_bout, GAP7 commit 4) is now reachable through Brain's common R2
    # bout boundary; its instrument-only exemption is retired. Automatic R3 sleep is unchanged.
    # 2026-12-05 one-grower T5: sleep_mask_apply's EXEMPT row is retired under its own condition -- the
    # mask rows reach the live sleep path (growth/grower.commit_percept writes the prepared and commit
    # rows from the percept refit). R2's learner_events import of check_applied_mask is still owed.
}


def _mpath(pyfile):
    return (
        os.path.relpath(pyfile, os.path.dirname(_PKG_DIR)).replace("\\", "/")[:-3].replace("/", ".")
    )


def _all_paths():
    """Every in-package module path on disk (packages excluded -- an `__init__` is not a target)."""
    paths = set()
    for root, _d, files in os.walk(_PKG_DIR):
        for f in files:
            if f.endswith(".py") and f != "__init__.py":
                paths.add(_mpath(os.path.join(root, f)))
    return paths


# The second element of the old (paths, pkgs) return was bound to `_PKG_PATHS` and read by nothing
# tree-wide -- a computed value with no consumer, which is the shape this very gate exists to name.
_ALL_PATHS = _all_paths()


def _resolve(dotted, names):
    out = set()
    if not (dotted and dotted.startswith(_PKG)):
        return out
    if dotted in _ALL_PATHS:
        out.add(dotted)
    for nm in names:  # from PKG.a.b import c  -> submodule PKG.a.b.c
        if f"{dotted}.{nm}" in _ALL_PATHS:
            out.add(f"{dotted}.{nm}")
    if dotted == _PKG:  # from snn_data_lake import <flat alias>
        out |= {_CANON[nm] for nm in names if nm in _CANON}
    last = dotted.split(".")[-1]  # import snn_data_lake.<flat alias>
    if dotted not in _ALL_PATHS and last in _CANON:
        out.add(_CANON[last])
    return out


def _imports(pyfile):
    try:
        tree = ast_cache.parse(open(pyfile, encoding="utf-8").read())
    except (OSError, SyntaxError):
        return set()
    cur_pkg = ".".join(_mpath(pyfile).split(".")[:-1])
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                out |= _resolve(a.name, [])
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                parts = cur_pkg.split(".")
                base = (
                    ".".join(parts[: len(parts) - (node.level - 1)]) if node.level > 1 else cur_pkg
                )
                mod = f"{base}.{node.module}" if node.module else base
            else:
                mod = node.module or ""
            out |= _resolve(mod, [n.name for n in node.names])
    return out


def _graph():
    g = {}
    for root, _d, files in os.walk(_PKG_DIR):
        for f in files:
            if f.endswith(".py"):
                p = os.path.join(root, f)
                mp = _mpath(p)
                key = mp[: -len(".__init__")] if f == "__init__.py" else mp
                g.setdefault(key, set())
                g[key] |= _imports(p)
    return g


# distinct-from: gates/method_dormancy_gate.py -- its per-file import list serves the
#   METHOD gate's own narrow scan; this exposes the whole-package graph _graph() already
#   builds. Alias, not a second walk. Read.
def import_graph():
    """THE static import graph (module -> in-package imports), public. Consumers reuse
    this ONE walk rather than re-deriving it: selfcheck_cache's closure hashing rides on
    it (P2 -- one graph)."""
    return _graph()


def _external_roots():
    """In-package modules imported by REAL consumers that live OUTSIDE the scanned package.

    Why this exists: `_ENTRYPOINTS` is hand-maintained, so anything the daemon or an app under
    `integrations/` imports had to be remembered by a person. It was not, and the gate paid for it --
    `integrations/chat_app/web_server.py` held the ONLY working attachment of the plasticity stack
    while this gate reported that stack dormant. A hand-maintained allowlist cannot see a wire nobody
    wrote down, so derive the roots from the source instead of trusting memory.

    Scanned: repo-root scripts (learn_daemon.py and friends, non-recursive) + everything under
    `integrations/`. Deliberately NOT tests/ or research/ -- reachable only from a test is dormant,
    which is the distinction this whole gate exists to draw.
    """
    repo = os.path.dirname(os.path.dirname(_PKG_DIR))
    out = set()
    try:
        for f in os.listdir(repo):
            if f.endswith(".py"):
                out |= _imports(os.path.join(repo, f))
    except OSError:
        pass
    integ = os.path.join(repo, "integrations")
    for root, _d, files in os.walk(integ):
        for f in files:
            if f.endswith(".py"):
                out |= _imports(os.path.join(root, f))
    return out


def reachable():
    """Brain modules reachable (transitively) from any live root, console entrypoint, or an
    out-of-package consumer (root scripts + integrations/) discovered by _external_roots()."""
    g = _graph()
    seen = set(r for r in _LIVE_ROOTS + _ENTRYPOINTS + tuple(_external_roots()) if r in g)
    stack = list(seen)
    while stack:
        for dep in g.get(stack.pop(), ()):
            if dep not in seen:
                seen.add(dep)
                stack.append(dep)
    return seen & BRAIN_MODULES


def conditional_import_count():
    """How many in-package imports across the tree sit INSIDE a conditional.

    THIS GATE IS PERMISSIVE BY CONSTRUCTION, and the number is here so the headline `dormant 0`
    is read with that in mind. `_imports()` walks the AST unconditionally, so an import nested in
    `if <flag>:` confers reachability whether or not the flag is ever true -- and this tree has
    genuinely dead flags: `gain_adapt` is never passed True ANYWHERE, and `develop_env` is only
    passed True inside `engine/live_brain.py`'s own `main()`.

    Making the walk guard-aware was tried and rejected: naively dropping every conditional import
    moves the count from `reachable 169 / dormant 0` to `reachable 94 / dormant 75`, which is
    nonsense -- most of those guards are flags the Brain DOES pass. Deciding which guards are dead
    needs per-flag constructor tracing, and a static pass that guesses would fail in the direction
    that retires live faculties. So the honest move is to report the surface, not to pretend to a
    precision this analysis does not have.

    An audit (2026-07-28, backlog H2) claimed honouring the two dead flags turns `dormant 0` into
    `dormant 9`. It does not reproduce: NEITHER dead flag guards an import. The mechanism it
    describes is real; the specific number was not."""
    n = 0
    for dp, _dn, fn in os.walk(_PKG_DIR):
        for f in fn:
            if not f.endswith(".py"):
                continue
            try:
                tree = ast_cache.parse(open(os.path.join(dp, f), encoding="utf-8").read())
            except (OSError, SyntaxError):
                continue
            for node in ast.walk(tree):
                if not isinstance(node, ast.If):
                    continue
                for c in ast.walk(node):
                    if isinstance(c, (ast.Import, ast.ImportFrom)):
                        mod = c.module if isinstance(c, ast.ImportFrom) else c.names[0].name
                        if mod and _PKG in str(mod):
                            n += 1
    return n


# distinct-from: brain_atlas.py, gates/selfcheck_cache.py -- phrase overlap only, as with
#   sensorimotor/arm_hardware.py, instruments/everyday_battery.py and growth/ng_snn.py (a region file
#   list, a keying word, a torque, a concurrency conjunct, a unit prune); all five read. The nearest
#   real sibling, gates/eprop_transport_gate.py's stale_exemptions(), checks THAT gate's transport
#   registry against gradient findings; this checks THIS table's keys against _CANON.
# G8 S0b (specs/022 evidence g8-reorganization.md 2.4): `coverage()` reads only the EXEMPT keys that
# resolve (`m in _CANON`), so a key naming NO brain module -- a rename, a retirement, a typo --
# exempts nothing and was invisible. That is the phantom row, and main() asserts it.
def _phantom_rows(exempt):
    """EXEMPT keys absent from `_CANON`: rows that name no brain module at all."""
    return sorted(m for m in exempt if m not in _CANON)


def _assert_no_phantom(rows):
    assert not rows, (
        f"Policy 3: {len(rows)} phantom EXEMPT row(s) name no brain module (absent from REGIONS "
        f"and the torch/train tiers) -- a key that exempts nothing hides the module it once named; "
        f"re-key the row or retire it: {rows}"
    )


def _phantom_selfcheck():
    """The phantom assert's reachable red: a row naming a module that does not exist, planted in a
    COPY of EXEMPT (never the real table), must red the gate; the unplanted table must stay green."""
    planted = {**EXEMPT, "g8_s0b_planted_phantom": ("permanent", "planted; names no module")}
    try:
        _assert_no_phantom(_phantom_rows(planted))
    except AssertionError as exc:
        assert "g8_s0b_planted_phantom" in str(exc), f"the planted red names no row: {exc}"
    else:
        raise AssertionError("dormancy self-check: a planted phantom EXEMPT row did not red")
    _assert_no_phantom(_phantom_rows(EXEMPT))


# distinct-from: null_scale_gate.py -- that module OWNS the one check (`exempt_problems`); the two functions
#   below only apply it to this gate's EXEMPT rows and carry this gate's planted red, the same split as
#   `_phantom_rows` / `_phantom_selfcheck` above. reservoir/recurrent_pool.py, instruments/taught_campaign.py,
#   faculties/recursive_tom.py, growth/growth_program.py, growth/h01_ingest.py, growth/batch_reconciler.py --
#   phrase overlap on "planted red" only; each builds a fixture for its own domain.
# P8 null-scale amendment (specs/022 evidence p8-null-scale-gate.md, R-EXEMPT): a "scale-retest" row is a
# method unwired after a null and awaiting its larger-scale re-test. Its reason must name the NULL-RECORD and
# the `since=<full sha>` it was created on, and it expires before the next pushed arc. The check is
# null_scale_gate's one `exempt_problems`; this gate imports it and never restates the rule.
def _assert_scale_retest(exempt, history=null_scale_gate.git_history, root=null_scale_gate.REPO):
    problems = [
        p
        for m, (disposition, reason, *_expiry) in sorted(exempt.items())
        if disposition == "scale-retest"
        for p in null_scale_gate.exempt_problems(m, reason, history, root)
    ]
    assert not problems, f"P8 null-scale: bad scale-retest EXEMPT row(s): {problems}"


# The assert's reachable red: a bad row planted in a COPY of EXEMPT must red, the real table must not.
def _scale_retest_selfcheck():
    planted = {
        **EXEMPT,
        "g_p8_planted_scale_retest": ("scale-retest", "planted; no record, no sha"),
    }
    try:
        _assert_scale_retest(planted)
    except AssertionError as exc:
        assert "g_p8_planted_scale_retest" in str(exc), f"the planted red names no row: {exc}"
    else:
        raise AssertionError("dormancy self-check: a planted scale-retest EXEMPT row did not red")
    _assert_scale_retest(EXEMPT)


# distinct-from: gates/null_scale_gate.py, growth/growth_loop.py -- null_scale_gate.expiry_problem is keyed to a
#   pushed arc's closing record (a sha walk) for "scale-retest" rows; this one to a tasks.md row (the
#   file is conclusion_protocol.TASKS_MD).
# ONE helper for both gates (enforcer #7333); still_open(key) is the gate's own predicate. Rows read via
# conclusion_protocol.task_state (enforcer #7373 MINOR-1); fails CLOSED on an unreadable file, where
# _task_done fails open.
def expired_rows(exempt, still_open, tasks_md=None):
    """-> sorted findings for every row carrying an expiry (see the module docstring for the rule).
    `tasks_md` is the tasks text (default: conclusion_protocol.TASKS_MD, read from disk)."""
    out = []
    for k, t in sorted((k, v[2]) for k, v in exempt.items() if len(v) > 2):
        try:
            state = conclusion_protocol.task_state(t, tasks_md)
        except (OSError, UnicodeDecodeError) as exc:
            out.append(f"{k} (expiry {t}: tasks.md unreadable: {exc})")
            continue
        if state is None:
            out.append(f"{k} (expiry {t} names no tasks.md row)")
        elif state == "x" and still_open(k):
            out.append(f"{k} (expiry {t} ticked; still open)")
    return out


def _assert_no_expired(rows):
    assert not rows, (
        f"Policy 3: {len(rows)} EXEMPT row(s) past or unable to check their expiry -- wire the module "
        f"on a live path or delete it (the row's own retire condition), or fix the key: {rows}"
    )


def _expiry_selfcheck():
    """The expiry assert's reachable reds, one per arm, each planted in its own one-row table and its own tasks
    text: a typo'd key must red whatever the predicate says (the key check runs first), and a key ticked in
    the planted text must red while still open (enforcer #7373 NIT-1). Not a copy of EXEMPT, unlike the
    sibling self-checks: a real row's own red would then mask an arm that no longer fires. The real table
    is asserted by main() on coverage()'s walk."""
    arms = (
        ("typo'd expiry key", "T1111", lambda m: False, "", "names no tasks.md row"),
        (
            "ticked expiry, still open",
            "T1112",
            lambda m: True,
            "- [X] T1112 planted\n",
            "ticked; still open",
        ),
    )
    for arm, key, still_open, tasks_md, finding in arms:
        planted = {"g3_planted_expiry": ("wire", f"planted; {arm}", key)}
        try:
            _assert_no_expired(expired_rows(planted, still_open, tasks_md))
        except AssertionError as exc:
            assert finding in str(exc), f"the planted {arm} red is not '{finding}': {exc}"
        else:
            raise AssertionError(f"dormancy self-check: a planted {arm} did not red")


# WIRED, NOT YET CHARGED (D14, owner 2026-11-29: "log the reservoir honestly in the dormancy gate
# rather than wait for the readout"). EXEMPT cannot hold these: they ARE reachable, so a row there is
# the stale-exemption red. P3's honesty guard -- reachability is not charge -- is recorded here
# instead: a live-path module whose OUTPUT no consumer reads yet. Report-only (printed as a
# standing TODO); asserted only that each key names a brain module that is actually reachable (a
# row on a dormant or absent module would hide a real P3 failure). A row retires when its consumer
# lands and a neuter-A/B shows that consumer's own output change.
# key = module basename; value = (task, reason).
UNCONSUMED = {
    "recurrent_pool": (
        "D14",
        "reservoir ticked on the default wake path (engine/brain.py::Brain._drive_reservoir); "
        "output not yet consumed; consumer is the readout return step (deciding path after D14)",
    ),
}


# Sites the duplicate-capability hook flagged, docstrings read; none checks this table:
# distinct-from: gates/selfcheck_cache.py -- names a module's cache-key class
# distinct-from: readout/interaction_learning.py -- the real-brain converse() cores
# distinct-from: brain_atlas.py -- lists module files on disk beside a region
# distinct-from: faculties/self_model.py -- folds one tick of brain signals
# distinct-from: substrate/home.py -- reads the newest blob under a name
# The nearest real sibling is `_phantom_rows` above (EXEMPT keys vs _CANON); this adds reachability.
def _unconsumed_problems(rows, reach):
    """UNCONSUMED keys that name no brain module or an unreachable one."""
    return sorted(m for m in rows if m not in _CANON or _CANON[m] not in reach)


def _unconsumed_selfcheck(reach):
    """Planted red: a row on a module that does not exist must red; the real table must not."""
    planted = {**UNCONSUMED, "d14_planted_unconsumed": ("D14", "planted; names no module")}
    assert _unconsumed_problems(planted, reach) == ["d14_planted_unconsumed"], (
        "dormancy self-check: a planted UNCONSUMED row on no module did not red"
    )
    problems = _unconsumed_problems(UNCONSUMED, reach)
    assert not problems, (
        f"Policy 3: UNCONSUMED row(s) name a dormant or absent module, hiding a real dormancy: "
        f"{problems}"
    )


def coverage():
    reach = reachable()
    exempt = {_CANON[m] for m in EXEMPT if m in _CANON}
    dormant = sorted(BRAIN_MODULES - reach - exempt)
    reached = {m for m in EXEMPT if m in _CANON and _CANON[m] in reach}
    stale = sorted(reached)  # exempt but now reachable
    return {
        "total": len(BRAIN_MODULES),
        "reachable": len(reach),
        "exempt": len(exempt),
        "dormant": [d.replace(_PKG + ".", "") for d in dormant],
        "stale_exempt": stale,
        "phantom_exempt": _phantom_rows(EXEMPT),  # G8 S0b: asserted in main()
        "expired": expired_rows(EXEMPT, lambda m: m not in reached),  # launcher D-90
        "conditional_imports": conditional_import_count(),
        # US1 audit B3: the module gate's STANDING-TODO arm, the method gate's shape. A
        # non-permanent row is open work; seven of them carried a bound ("S0 exit (T039),
        # not movable again") that came due with the gate silent -- the docstring's own
        # contract ("a 'retire'/'wire' entry that outlives its wave is a standing TODO")
        # had no printer. Report-only, never asserted: 7 rows at landing.
        "open_dispositions": sorted(
            (m, EXEMPT[m][0]) for m in EXEMPT if EXEMPT[m][0] != "permanent"
        ),
    }


def main():
    cov = coverage()
    print("=" * 66)
    print("DORMANCY GATE -- Policy 3: no brain module may be silently dormant")
    print("=" * 66)
    print(
        f"brain modules {cov['total']}  reachable {cov['reachable']}  "
        f"exempt {cov['exempt']}  dormant {len(cov['dormant'])}"
    )
    if cov["stale_exempt"]:
        print(
            f"NOTE: {len(cov['stale_exempt'])} EXEMPT entries are now reachable (retire them): "
            f"{cov['stale_exempt']}"
        )
    print(
        f"NOTE: reachability counts {cov['conditional_imports']} in-package imports that sit inside a "
        f"conditional. This gate is PERMISSIVE by construction -- an import under a never-taken guard "
        f"still confers reachability. See conditional_import_count()."
    )
    if cov["dormant"]:
        print("--- DORMANT (unreached AND unexempted) ---")
        for d in cov["dormant"]:
            print("  ", d)
    print("=" * 66)
    assert not cov["dormant"], (
        f"Policy 3: {len(cov['dormant'])} brain module(s) are dormant (not reachable from any live path "
        f"or entrypoint) and not in EXEMPT -- wire them, retire them, or add an EXEMPT reason: "
        f"{cov['dormant']}"
    )
    # ASSERTED 2026-08-15, having been COMPUTED and merely NOTE-printed since this gate was written.
    # An exemption that has stopped being true is not a harmless leftover: several EXEMPT reasons in
    # this table are the ONLY thing recording why a rule is being waived, and `growable_readout` /
    # `developmental_loop_brain` say in so many words that their Adam trainers are permitted "ONLY
    # while no live root reaches" them. Wiring one flips its exemption stale -- and the assert above
    # cannot see it, because becoming reachable makes `dormant` SMALLER, never larger. MEASURED by
    # adding one edge from engine.brain to developmental_loop_brain: reachable 199 -> 207,
    # stale_exempt 0 -> 8, dormant 0 -> 0. The gate was green through all of it.
    # Currently 0, so this is a work list of length zero rather than an allowlist. The reachable red
    # is constructed in tests/test_eprop_train_tier_unreachable.py, which also holds the e-prop half
    # directly (this assert catches the CLASS; that one names the constraint).
    assert not cov["stale_exempt"], (
        f"Policy 3: {len(cov['stale_exempt'])} stale EXEMPT entry/entries -- now REACHABLE, so their "
        f"stated reason no longer holds -- retire the entry, or revert the wire that made it "
        f"reachable. Check the reason before deleting it: an exemption may be the only record of a "
        f"waived invariant. {cov['stale_exempt']}"
    )
    _assert_no_phantom(cov["phantom_exempt"])  # G8 S0b, with its own planted red next
    _phantom_selfcheck()
    _assert_scale_retest(EXEMPT)  # P8 null-scale R-EXEMPT, with its own planted red next
    _scale_retest_selfcheck()
    _assert_no_expired(cov["expired"])  # launcher D-90 tasks-row expiry, its planted red next
    _expiry_selfcheck()
    from snn_data_lake.gates import native_dormancy

    native_dormancy.check("d")  # Rust half (D1 exports, D2 modules); native/ ABSENT today
    _unconsumed_selfcheck(reachable())  # D14: wired-not-charged rows, with their planted red
    print(
        f"WIRED, NOT YET CHARGED -- {len(UNCONSUMED)} reachable module(s) whose live output no "
        "consumer reads yet (P3 honesty guard; report-only):"
    )
    for m, (task, reason) in sorted(UNCONSUMED.items()):
        print(f"    {m} ({task}): {reason}")
    if cov["open_dispositions"]:
        print(
            f"STANDING TODO -- {len(cov['open_dispositions'])} non-permanent exemption(s) still "
            "open (module-gate arm, US1 audit B3; report-only):"
        )
        for m, disp in cov["open_dispositions"]:
            print(f"    {m} ({disp})")
    print("dormancy gate OK: every brain module is reachable from a live path or explicitly exempt")


if __name__ == "__main__":
    main()
