# RULING (c) GREP at origin/main f93f94f9afc0b0f8b222cfe533a1f15353ecee6b (G1C-NEW v25 AA03D0F705D0, section 9 (c))

Author: t1110-builder, 2026-11-10. Read-only: git grep and git show only, no python, no run. Re-count owed by t1110-reviewer and t1110-reviewer-b (re-verification).

## 1. Command (exact; not a registered pattern)
```
cd D:/AI-project/spiking-neural-data-lake
git grep -n -E "KernelLsmPool|LsmPool|make_pool|_hosted|_float_twin|_FloatTwin|FIT_FORMS|PD_POOL_MODES|carried_form|[\"']carried[\"']" f93f94f9
```
Result: 418 hits. src 166 in 14 files; tests 235; specs 15; research 1 (a doc line); nothing in tools/, gates/ (src/snn_data_lake/gates has none), scripts/.
Per src file: recurrent_pool.py 51, pool_selection.py 25, carried_state_controls.py 22, carried_state_report.py 12, memory_diagnostic.py 11, g5_readout_cells.py 9, carried_state_stages.py 9, feed_readout.py 9, posed_problem.py 5, carried_state_campaign.py 5, g5_part_d_cells.py 3, spiking_curiosity.py 3, g5_part_d_adaptors.py 1, eligible_circuit_census.py 1.
A second grep for construction call sites that pass no form (so the pattern above cannot see them):
```
git grep -n -E "check_r_b5_persistence\(|_float_twin\(|_hosted\(|KernelLsmPool\(|LsmPool\(|make_pool\(" f93f94f9 -- src
```
## 2. Live-path definition (section 9) applied
Live roots (dormancy_gate.py at f93f94f9, :61-:75): engine.brain, engine.live_brain, engine.autonomous_loop, faculties.reentrant_workspace; entrypoints infra.demo, sensorimotor.live_arm, sensorimotor.closed_loop, infra.cockpit, sensorimotor.web_ingest, infra.nengo_bridge, infra.region_wiring; plus _external_roots(); plus D14's pool construction.
Judged per hit: a call path from those roots that builds a pool with form=carried, explicitly or by default.

## 3. THE ONE LIVE PATH FOUND (read this first)
engine/brain.py (a live root) :5582 and :5671 `PosedActor(value["factory"], born)` -> readout/posed_problem.py :466 `OwnedPartDReader(problem, labels, seed, factory["arm"])` -> :65-:80 lazy imports of g5_part_d_cells and g5_readout_cells, `mode = cells.PD_MODES[arm]`, `_Drive(seed, mode, problem)` -> g5_part_d_cells.py `_Drive` -> g5_readout_cells.py :702 `pd_pool` -> :711 `rp.make_pool("lsm", PD_POOL_CONFIG, recording_seed, form, window=0)` with form = PD_POOL_MODES[mode][0] = "carried" for the modes carry and neuter_carry.
The arm is DATA (the factory), and PD_MODES maps these arms to "carry": RSTDP_D, RSTDP_NOTUNE, RSTDP_BRAIN, RSTDP_BRAIN_PRODNEUTER, RSTDP_BYPASS, RSTDP_BRAIN_SHUF, DELTA, DELTA_CTRL, PC, PC_CTRL, SOM, SOM0, SOM_CTRL; "RSTDP_D@neuter_carry" maps to neuter_carry. So an explicit form="carried" pool IS constructed from a live root whenever a posed_problem factory names one of those arms.
Consequence for ruling (c): this path passes the form EXPLICITLY (class (i)). Changing the KernelLsmPool / make_pool DEFAULT does NOT take it off. "The carried form comes off every live path" therefore needs g5_readout_cells.PD_POOL_MODES (and its users) changed, not only the default. The orchestrator's in-policy branch (#10865 (4)) must be read as covering this path; if it cannot be, (c) is the owner's.

## 4. Classification of the 166 src hits (i)/(ii)/(iii)/(iv); L = on a live path per section 2, N = not
(i) explicit carried callers
- instruments/g5_readout_cells.py :685, :686, :688 (PD_POOL_MODES), :702-:714 (pd_pool def :702; :711 make_pool(..., form), :714 KernelLsmPool(...)) -- L (section 3)
- instruments/g5_part_d_cells.py :14 (docstring), :63 (import PD_POOL_MODES), :184 (mode check) -- L (the _Drive of section 3)
- readout/posed_problem.py :65, :66, :75, :88, :89 (OwnedPartDReader) -- L (section 3)
- instruments/pool_selection.py :414, :428 (`"form": "carried"` rows), :1710 (`_spec(c, ..., "carried", ...)`) -- N (instrument; reached only from carried_state_*, paired_contrast, rpe_charge, none a live root; see section 5)
- instruments/memory_diagnostic.py :2298 (`"form": "carried"`) -- N
- instruments/carried_state_controls.py :75, :412, :466, :706, :707, :711 and carried_state_stages.py :179, :297, :373, :374, :380 and carried_state_campaign.py :847, :862, :1271 -- N (carried_state_* files are instrument drivers; see section 5)
- reservoir/recurrent_pool.py :1007, :1319, :1320, :1484, :1491, :1510, :1591 (`"carried"` literal passed to make_pool or a check) -- N unless called from a live root; none found (section 5)
(ii) the carried defaults (form="carried" parameter defaults)
- recurrent_pool.py :500 (LsmPool.__init__), :587 (KernelLsmPool.__init__), :926 (make_pool), :1161 (_FloatTwin.__init__), :1191 (_float_twin), :1427 (check_r_b5_persistence carried_form="carried"), :1734 (_hosted); plus the type/registry lines :78 (FORMS), :491, :554, :916 (POOLS), :1151, :1187 -- a default change reaches only callers that omit the form
(iii) default-takers (omit the form; a default change DOES reach them)
- memory_diagnostic.py :1777 `make_pool("lsm", R_B5_PERSISTENCE_WITNESS, DEV_SEED)` -- N
- pool_selection.py :409 `make_pool("lsm", config, SELECT_SEEDS[0]).host_policy()` -- N
- pool_selection.py :774 and :790 `check_r_b5_persistence(...)` with no carried_form (found by the second grep; the first pattern misses them) -- N
- recurrent_pool.py :1265 `_float_twin(...)` without form, :1797 `check_r_b5_persistence(window=32)`, :1816 `make_pool("lsm", ...)` without form -- N (self-checks)
(iv) variable-form callers, explicit non-carried callers, comment and non-pool hits
- variable form: carried_state_controls.py :121, :190-:195, :232-:247, :432, :460, :477, :529, :602, :615; carried_state_stages.py :211, :258, :268; carried_state_report.py :636 (`form` loop over carried and settled), :651, :655; memory_diagnostic.py :898 (self.form), :999; pool_selection.py :103 (FIT_FORMS def), :639-:688, :1466-:1554, :1704-:1843; recurrent_pool.py :1213, :1223, :1367, :1449, :1555, :1579; carried_state_report.py :608-:613 (rp._hosted with a form), :715-:725 (LsmPool.__init__ patched in a self-check) -- N
- explicit non-carried: recurrent_pool.py :1019 'settled'; :1798 carried_form="reset"; pool_selection.py :775 carried_form="reset" -- N
- comment, docstring or non-pool: faculties/spiking_curiosity.py :225, :296, :360 (`_make_pool` builds a LIF pool for a curiosity count, not KernelLsmPool; spiking_curiosity IS reachable from live roots but builds a different pool: dismissed); growth/feed_readout.py :21, :37, :38, :96, :97, :142, :143, :158, :163 (type check `type(pool) is not KernelLsmPool`, a refusal, and docstrings; feed_readout has no importer in src, named in dormancy_gate.py :131 and __init__.py :484); instruments/carried_state_campaign.py :632, :850 (CARRIERS attribute read); carried_state_report.py :257, :464, :608; carried_state_stages.py :48; carried_state_controls.py :151, :519; eligible_circuit_census.py :635 (a storage string); g5_part_d_adaptors.py :56 (FORBIDDEN_NAMES string tuple); g5_part_d_cells.py :14; memory_diagnostic.py :768, :772-:781 (monkeypatch of rp.make_pool inside a replay), :880, :1165, :2320; recurrent_pool.py :14-:21, :817, :913, :920, :921, :934, :1726 (comments and docstrings) -- N
Tests (235 hits in tests/), specs (15 hits in specs/022-unified-brain-arc/evidence and tasks.md) and research (1): not live paths by definition (tests are not roots; evidence is prose) -- N.

## 5. Why the instrument files are N (stated so the reviewers can re-count it)
Importers of recurrent_pool in src (import grep at f93f94f9): feed_readout, carried_state_campaign, carried_state_controls, carried_state_report, carried_state_stages, g5_readout_cells, memory_diagnostic, pool_selection, posed_problem. Of these, the only one reached from a live root is posed_problem (via engine.brain and growth.growth_loop, lazy imports at brain.py :5478-:5943 and growth_loop.py :706, :958) and g5_readout_cells through it. The carried_state_* modules are reached by inseparable_mapping (imports G2II_* seed constants and distinct_seeds from carried_state_campaign :251-:266, and md.rb6_stream :495-:497, a stream builder) which growth_loop reaches; those lines build no pool. Verified: memory_diagnostic.rb6_stream (:1991-:2060) contains no pool construction; the seed helpers are constants and a distinctness check. Module reachability is necessary, not sufficient (section 9): recurrent_pool is reachable by import through engine.brain -> growth_loop -> inseparable_mapping -> carried_state_campaign -> recurrent_pool, and no call from there builds a pool.

## 6. Counts for the re-count
Live (L) hits: g5_readout_cells.py :685, :686, :688, :704, :705, :710, :711, :714 (8 of its 9 hits; :702 is the def line pd_pool, also L, found by the second grep); g5_part_d_cells.py :63, :184 (+ :14 docstring; the two pd_pool call lines :196, :198 are found by the pd_pool grep only); posed_problem.py :65, :66, :75, :88, :89 (5). Everything else N. Two further greps used: `git grep -n pd_pool f93f94f9 -- src` (pd_pool callers: g5_part_d_cells.py :196/:198, g5_readout_cells.py :649 (mode "reset", not carried), :702) and a read of memory_diagnostic.rb6_stream (:1991-:2060) which contains no pool construction.
