# OG1-CENSUS-R5 -- lane og1-census5 (integrator og1-int)

Branch `claude/og1-census5-1023`, off `claude/og1-arc1-1023` at `1a8883f2`. Worktree
`D:\AI-project\lanes\sndl-og1-census5-1023`. Owned files: `src/snn_data_lake/instruments/og1_succession.py`,
`tests/test_og1_succession.py` (plus this report). Nothing else was edited: the evidence file, every registry,
`CHANGELOG.md`, `brainstem/`, `organoid_ingest.py` and the other lane's files are untouched.
Route: `route: multi-item spec-bound implementation (frozen A4, tests with shown reds) -> implement (context: SNDL)`.

**Perception tier.** No Brain was constructed anywhere in this lane and no brain-outcome number is reported, so no
perception tier applies. Every number below measures the instrument on SYNTHETIC streams. No Stage 1 function ran
on real organoid data.

## 0. What the integrator needs first

A4 is implemented as written (items 1-12, section 1). Three things need the integrator's eye before the campaign
launches. None is tuned away; the measured ones are pinned by tests and written into the module docstring.

**0.1 On a manifest of the real shape the harness is BLIND by construction.** The wall-time script (appendix A)
builds 24 synthetic npz files with the real names, unit counts (14 distinct recordings: 131 / 173 90 74 90 /
117 80 49 116 / 123 / 308 50 30 35 units), durations (180 s dev, 600 s held-out) and bursty firing, and runs the
real `campaign()` entry at `N_NULL = 200`:

| control | result on the real-shape synthetic manifest |
|---|---|
| PC1 | PASS (E 1.56, 400 runs) |
| PC2 | PASS (E 0.72, 13,072 runs, B 10) |
| R1 | vacuous (unreadable), as A2.2 |
| **R2** (one set-aside block-null draw) | **PASSES on 4 of 4 held-out subjects**: readable, E +0.067 / +0.047 / +0.035 / +0.033 at R 28,877 / 7,588 / 5,420 / 6,105 |
| **R3** (per-unit Poisson, real positions) | **PASSES on 4 of 4**: readable, E +0.093 / +0.386 / +0.396 / +0.415 at R 86,475 / 24,456 / 15,499 / 17,612 |

So `controls_green` is False, every held-out subject is VOID and the verdict is `VOID_BLIND` before any held-out
reading. R3 is a pure Poisson process at each unit's own mean rate: no burst, no sequence, and it reads E > 0. The
dev grid on the same no-succession bursty data reads a dev-median E of +0.358 at (W 5 ms, G 4); with R2/R3 stubbed
to "failed" the held-out census returns PASS with E 0.36 / 0.85 / 0.41 / 0.63. The controls are what catch it.

**0.2 Why (measured, synthetic, in the module docstring "KNOWN LIMITS", each pinned by a test).** The null redraws
run states from the pool it estimates on the stream under test, excluding only the previous state. A stream whose
BINS are independent draws from a skewed state distribution (no succession at all) has a different run-to-run
dependence than that null, the gap is systematic, and it dominates once R is large:

| bin-state distribution (iid, 4 codes) | R | E (bits) |
|---|---|---|
| 0.25 / 0.25 / 0.25 / 0.25 | ~3,000 | -0.002 (8 of 8 fail) |
| 0.4 / 0.3 / 0.2 / 0.1 | ~2,800 | +0.02 to +0.03 (8 of 8 pass) |
| 0.6 / 0.2 / 0.1 / 0.1 | ~2,300 | +0.09 to +0.10 |
| 0.8 / 0.1 / 0.05 / 0.05 | ~1,350 | +0.20 to +0.24 |
| 0.9 / 0.05 / 0.03 / 0.02 | ~750 | +0.25 to +0.33 |

R2's own draw shows the same bias (the draw is generated from a pool, then re-estimated): on one 4-state fixture it
passes 4 of 20 at R = 259, 10 of 20 at 394, 14 of 20 at 498, 19 of 20 at 756, 30 of 30 at 1,265. Three more limits:
silence alternating with bursts of RANDOM content reads +0.57 bit, 10 of 10 passing at R = 800 (the null does not
keep "a burst is always followed by silence"); a drift change point INSIDE a block leaks about 0.1 bit at R = 330
while the same change on a block edge does not; strong slow drift (weights 1.9 : 0.1) still passes (19 of 20 at
R = 800) and mild drift (1.3 : 0.7) does not.

Consequence: at real unit rates the code distribution is skewed toward silence, so a non-vacuous R3 that FAILS is
reachable only for near-uniform code occupancy, and I could not build one at the real shape. A dated amendment is
likely needed before a campaign can reach a held-out reading. That is the integrator's call; the lane did not
change the instrument to avoid it, because A4 specifies the null.

**0.3 Feasibility number (item 10).** Full `campaign()` (preflight, dev grid 8 cells x 10 sessions, controls,
held-out census) at `N_NULL = 200`, Windows venv 3.14t, one process. Measured on the fixed code (the controls no longer pay the bin shuffle):

| run | wall_time_s | per stage |
|---|---|---|
| `python -m snn_data_lake.instruments.og1_succession --campaign <dir> <record>` (the real CLI entry; ends BLIND, no held-out census) | **182.9** | |
| `campaign()` unstubbed, same data | 191.3 | dev grid 132.0, R3 41.3, R2 14.0, PC2 3.4, PC1 0.1, R1 0.2 |
| R2 / R3 stubbed to "failed" so the held-out census runs (PASS, E 0.37 / 0.85 / 0.48 / 0.59) | 179.7 | dev grid 125.6, held-out census ~50 |
| **full green run, estimated** (stubbed run + unstubbed R2 + R3) | **~235 s, about 4 min** | |

The dev grid ranged over 95-132 s across four runs on a shared machine (`resource:timing` held for these runs), so
read the figure as 3.5-4.5 min. The first draft of this section quoted 181 s unstubbed: that run still paid the
W2 shuffle on every control (a review finding, fixed). The cost is dominated by `run_null` and `mi_bits` at
W 5 ms (R up to 29,000 runs x 200 surrogates). It is comfortably feasible; there is no reason to reduce `N_NULL`.
The number is for the synthetic real-shape manifest; real bursty data will have different R.

**0.4 Open decisions (unattended defaults taken; all reversible).**

| # | question | default taken | why it is the integrator's |
|---|---|---|---|
| a | The Stage 0 writer in THIS tree has no `x_pos` / `y_pos` (A4.8 lives on `claude/og1-ingest4-1023` / arc1); `load_session` refuses a file without them | module docstring says the A4.8 change "must land with this reader"; no code change | other lane's file; merge order |
| b | `_provenance` hashes the four modules byte-for-byte; the sibling `h01_partb_tangential.provenance` LF-normalises and `.gitattributes` normalises, so a CRLF checkout hashes differently from the pushed blob | raw bytes kept (the existing test pins them) | which form the record should carry |
| c | PC2 is the dev session with the most runs AMONG THE READABLE ones (arc-head behaviour, pinned by a test); A4.5 literally says "the dev session (with the most runs)" | arc-head behaviour kept | spec-literal reading would let an unreadable session blind the control |
| d | `safe_output` / `write_exclusive` are imported from `h01_distance_kernel` (frozen by the T3 campaign pin), widening this module's import closure to `h01_distance_kernel` + `paired_contrast`; three more instruments hand-roll the same O_EXCL write | reused, named in the docstring ledger as P2 debt | moving the pair to `infra/` touches the pinned file |
| e | `git rev-parse HEAD` is wrapped inline in nine places | `git_head` kept with a `distinct-from` note | shared helper = cross-module change |
| f | the wall-time script cannot live in the tree: `tools/p4c_ratchet.py` counts every `.py` outside the governed tree (a new `rows/` zone has baseline 0, and `tools/` would rise from 30) | script kept OUT of the commits, its text is appendix A | a governed home needs a REGIONS row |

## 1. Per item

Each commit message quotes its red. "Red" = the new tests run on the PREVIOUS commit (or the arc-head module
`1a8883f2` where the behaviour changed) and failing as stated. Test counts are those at each commit head.

| # | commit | change | red shown | tests |
|---|---|---|---|---|
| 1-3 | `7ea6ca05` | A4.1 spatial-group encoding (`spatial_groups`, `encode_states`, positions in `load_session`, REFUSED without them); `_dpmeans`, `lam_at`, `LAM_SAMPLE`, `_unit_rows`, `_marginal_dev` removed with the reason in the docstring; A4.2 W x G grid, ties to the larger W then the smaller G, empty readable set -> `chosen=None`; A4.3 E on RUN transitions, run null on states only, PC1 at run level | 17 failed on arc-head (`AttributeError` no `spatial_groups`; `KeyError: 'x_pos'`; lens A's burst cycle between silences: `AssertionError: [False, False, ...]`, passes 10/10 at run level, 0/10 on arc-head) | 69 |
| 4 | `1b12066d` | A4.4 `block_bounds`, block-local `run_null(states, rng, bounds)`, `B` recorded, `B = 1` -> `drift_uncontrolled` | 14 failed; lens A drift halves `AssertionError: [True, True, True, ...]` (global null passes it); with 10 blocks <= 2 of 10 | 82 |
| 5 | `d4566138` | A4.5 `pc2_stream` (silent runs kept at length, non-silent codes cycled); BLIND without a non-vacuous R3 | 3 failed (`no attribute 'pc2_stream'`; four vacuous R3 reds gave `PASS`, expected `VOID_BLIND`) | 87 |
| 6 | `cb3c084b` | A4.5 SPIKE-level tests (i)-(vi), all with positions | on arc-head: (i) passed 0/4 (E 0.0), (iii) passed 6/6 (E 0.27-0.72); mutant `block_bounds := 1 block` turns (iii) red (passed 6/6, E 1.24) | 93 |
| 7 | `005011d0` | A4.6.10 `read_only`: a VOID subject is read for readability only, `E` is `None`; A4.6 choices pinned | 2 failed (`unexpected keyword 'read_only'`; `assert (0.0294... is None)`) | 98 |
| 8 | `91f910d1` | A4.7 `campaign` / `campaign_preflight` / `git_head` / `main(argv)`, `/mnt/` and existing-record refusals, refusal-as-record, provenance, `PACK_SHA256` via `ast` | 16 failed, 1 passed (`TypeError: main() takes 0 positional arguments`; no `campaign`, `pin_assets`, `git_head`); ast pin red under a zeroed `shd` digest | 115 |
| 9 | `551cf687` | the self-check: persistence-only FAILS the run null, PC1 passes, readability refusal, transfer guard, one VOID and one union case | previous self-check under the whole-sequence-shuffle mutant returns rc 0 (not caught); 3 new mutant tests failed (`DID NOT RAISE`); the mutant makes persistence-only read E +0.388 | 122 |
| 10 | `1e5dfca9` | states cached per (session, W, G); W2 shuffle only on final readings | 4 failed (`assert 16 == 8` encodes; grid rows carried `shuffle_E`) | 127 |
| 11 | `f666f0c4` | docstring: "permanent measurement instrument", `a3a15806 (= ccf6a45b by patch-id ...)`, declared choices -> A4.6, no `rows/`, retired mechanisms said gone, KNOWN LIMITS | docstring phrases absent / `rows/` present on the previous docstring | 132 |
| - | `530f5fb0` | `distinct-from` comments for `git_head`, `_provenance` | comments only | 132 |
| 12 | `40d69943` | review round 1+2 fixes (section 2): controls skip the W2 shuffle, written refusals, run-once at the entry, 22 new tests | 17 failed on `530f5fb0`; two mutants red on the head | 154 |
| - | `f4e6172e` | `/simplify-docs` pass: comments and docstrings only | none (no behaviour change) | 154 |
| - | `3d0fb344` | this report | none | 154 |
| 12 | `b1b963f0` | review round 3 fix: every data-contract refusal is a written record; `drift_uncontrolled` is None when nothing was read | 3 failed on `f4e6172e` (absent npz / missing `duplicate_of`, wrong-rank positions, drift None) | 158 |

Items 1 and 3 were committed together on purpose: each alone leaves the controls unsound (bin-level E reads
-0.37..-0.65 bit on the new codes; the run-level statistic on the old DP-means codes let R3 pass 4 of 4). That is
a departure from "one change per commit" and is named here. PC1 / R2 / R3 (item 5) landed with commits 1-4;
commit 5 finished PC2 and the non-vacuous-R3 rule. Item 6 (vi) is the long-silence PC2 test; (ii) uses constant
burst content because varying content passes by silence alternation (0.2).

### Fixtures

- 4-assembly cycle (contiguous 100 ms epochs on every W's grid), `rate=25`: ordered / random census tests.
- `three_phase_session` (A x-low, B x-high, C both), G = 2, 10 s, 7 Hz, seeds 60+i: the campaign tests. At that rate
  a Poisson surrogate fills the four codes about evenly, so R3 is readable and FAILS; at 10 s R is about 260, where
  R2's own draw fails about 80 % of the time. `controls_green` on it is deterministic for these seeds and is a
  fixture property, not an instrument claim.
- spike-level generators for (i)-(vi): `propagation_session`, `group_session`, `back_to_back_epochs`.

### Tests adapted (none weakened)

`t3` (<= 10 of 100) and `t4` (<= 2 of 10) calibration bars unchanged and green at run level. Removed with a retired
quantity: `test_marginal_deviation_is_reported_and_small_for_balanced_runs` (A4.3). Adapted only in signature:
lambdas standing in for `succession` take `**kw`; mocked census rows carry `session / B / n_runs / sessions`; the
campaign fixture manifest carries `split`; `t4` asks for `disclose_shuffle=True` explicitly.

## 2. The /finalize chain (polish-code, two rounds)

`/review-code` ran as six internal reviewers + a Codex peer review (`/peer-review`) in rounds 1 and 2, and as internal reviewers only in round 3 (the Codex launch of round 3 was denied by the auto-mode classifier and not retried). Round 1 (seven
reports): security clean; correctness no P0/P1. Round-1 findings applied (commits `40d69943`, `f4e6172e`, `b1b963f0`): the W2 shuffle
default (controls paid 200 bin-level shuffles each, which also inflated the wall time quoted in the first draft of
0.3); preflight `OSError` / `KeyError` and, in round 2, loading-time `REFUSED` errors are written refusal records;
`load_session` checks one finite position per unit and closes the npz; the run-once guard is `safe_output` +
`write_exclusive` inside `campaign()`; PC2 pick reads `n_runs` from the census rows; `CONTROL_FAIL_MIN`; B = 1
sessions listed in `verdict()['drift_uncontrolled']` (A4.4); the missing reds (select_params all-readable / E-before-W /
median, PC2 most-runs, first kept session, `git_head` ok and refusal paths, `main` dispatch, cache units check,
`passed` needs `readable`, run-null weights incl. overlapping blocks, record header and `B_R`, written refusals, an
independent `mi_bits` oracle). Round 2 (four reports): one P0 (peer) that a new `.py` under `rows/` trips the P4c
ratchet - verified in `tools/p4c_ratchet.py` (zones are derived, a new zone has baseline 0) and fixed by removing
the script from the commits (0.4 f); the rest applied or listed in 0.4. Skipped with reasons: tests that pin
docstring prose (deliberate pre-registration pins), the `_counts`-style predicate helper, preflight + run double
hashing (spec-mandated, ~0.1 s), `verdict` `.get` vs subscripts (would force a change to the shared `cell()` test
helper), npz writer duplication and test-name prefixes (other lane's file / cosmetic).

Round 3 (scoped to the round-2 edits; correctness, coverage, simplicity, consistency, security, API): one P2 (a manifest
listing an absent npz, or an entry without `duplicate_of`, still crashed without a record) fixed in `b1b963f0` with the
refusal try now around the manifest load; coverage and consistency items applied; left: the broad preflight
`except` tuple (it can record a KeyError/TypeError bug inside the preflight as a refusal; the type name is kept in
`why`). Polish iteration 3 changed code, so the skill's hard cap applies: stopped there, the unattended default.

Steps of the chain that could not apply as written, named: `TaskCreate` / `TaskList` absent (steps tracked in notes);
`/update-changelog` (CHANGELOG.md is integrator-owned: content in section 4); `/ship` and `git push` (a lane never
pushes; commits are on the branch); `/preview` (no user-facing surface); `/smoke-test` (see section 3).

## 3. Final verify (item 12)

Run after `BATTERY DONE` (#4649, battery 2 green) on code head `b1b963f0` (this report is the one commit after it):

| command | rc | result |
|---|---|---|
| `pytest tests/test_og1_succession.py` | 0 | **158 passed** |
| `python -m snn_data_lake.instruments.og1_succession` | 0 | self-check: persistence-only FAIL (E -0.0131), PC1 pass, readability refuse, transfer guard, VOID refuse, union refuse |
| `ruff check .` | 0 | All checks passed |
| `ruff format --check .` | 0 | 665 files already formatted |
| `tools/red_reachability.py --assert` | 0 | gate OK |
| `tools/citation_guard.py` | 0 | STRICT 0 unexempted |
| `tools/p4c_ratchet.py --assert` | 0 | 126 ungoverned builds = baseline |
| CLI smoke on `f4e6172e` (code since then changed only the refusal paths): `python -m ... --campaign <24-file synthetic dir> <record>` | 0 | record written: `VOID_BLIND`, `git_head` = the HEAD sha, `frozen` = the freeze string, wall 182.9 s |

Mutants run on this head: `disclose_shuffle` default True turns `test_item10_no_control_row_*` red; PC2 taking the
first readable session turns `test_a45_pc2_takes_..._most_runs` red. `/smoke-test` (polish step 6) was done as that
CLI run rather than by a sub-agent: the instrument has no interactive surface.

## 4. graph-exists dispositions (`--root` = this worktree, executed before each new def)

| capability queried | hits | disposition |
|---|---|---|
| median split into spatial groups | none (UNKNOWN, not absence; source inspected) | new: `spatial_groups` |
| bit code of groups holding a spike | polychronization, percept_surprise, affective_appraisal, tempotron | distinct-from (latency/rate encoders of feature vectors or brain spike trains); comment on `encode_states` |
| contiguous near-equal blocks | none | new: `block_bounds` |
| refuse campaign argv / existing record | none; later the repo's `h01_distance_kernel.safe_output` / `write_exclusive` | REUSED (0.4 d) |
| git rev-parse HEAD via git.exe | policy_manifest._git_heads; inline `git rev-parse HEAD` in agency_monitor, recursive_tom, learn_daemon, prior_drift_harness._git_head, h01_partb_tangential.provenance, docs_only_battery._git, move_gate._git | distinct-from (none is a shared helper; none returns the 40-hex-or-"REFUSED" contract on `git.exe`); comment on `git_head`; P2 debt (0.4 e) |
| pinned assets / manifest | organoid_ingest | REUSED: `artifact_name`, `pin_assets`, `stream_sha256` |
| ast literal of another module's dict | gradient_claim_gate.read_declaration | distinct (reads `GRADIENT_CLAIM` only); the test uses `ast.literal_eval` directly |
| refuse a `/mnt/` path | none | inline check in `campaign` |
| sha256 of module files for a record | envelope_hash_gate, h01_partb_tangential.provenance, unit_label_gate, derivation | distinct (the H01 one hashes LF-normalised harness files for another ledger); comment on `_provenance` |
| cache states per (session, W, G) | none | new in `session_states` |
| positive control = non-silent codes cycled | none | new: `pc2_stream` |
| self-check main | 21 siblings | each module's own self-check; not a shared mechanism |

## 5. Registry rows for the integrator (not edited here)

- `run_selfchecks.py:519` entry `instruments.og1_succession` stays valid: no argument runs `_selfcheck` (rc 0, six
  assertions). `growth_coverage_gate._HARNESS_FNS` already lists `_selfcheck`.
- `gates/dormancy_gate.py` row `og1_succession` ("permanent") still says "DP-means states ... run-length-preserving
  null surrogates". Suggested: "...the succession census -- spatial-group bit-code states (A4.1), run-transition
  mi_bits against the q95 of 200 block-local run-null surrogates (A4.3/A4.4), transition-counted readability, the
  W x G dev grid, the held-out 3-of-4 verdict with the union guard, PC1/PC2 and reds R1-R3 (A2.2, A3, A4.5)...".
- row `organoid_ingest` says the census "imports only its stream_sha256 digest helper"; it now also imports
  `artifact_name` and `pin_assets`.
- row `h01_distance_kernel` ("consumers are records, not imports") is now false: `og1_succession` imports
  `OutputRefused`, `safe_output`, `write_exclusive` from it (0.4 d).
- CHANGELOG paragraph (not written): items 1-12; and the sentence "persistence alone cannot pass" is untrue for the
  run-level null as well (0.2): a skewed iid stream passes.
- The A4.8 Stage 0 writer (`x_pos` / `y_pos`) must land before this reader meets real files (0.4 a).

## 6. Not verified

- The dormancy gate, the P4c ratchet and the full suite were not run (a lane runs only its own tests; battery rule).
  The P4c finding was verified by reading the gate's code.
- No Stage 1 function ran on a real organoid byte; every reading is synthetic.
- A synthetic NWB -> `organoid_ingest` -> census loader test was not written: the Stage 0 writer in this tree does not
  emit positions (0.4 a).

## Appendix A -- wall-time script (not committed; see 0.4 f)

Save as `og1_census5_wall.py` anywhere on a Windows-visible path (needs `snn_data_lake` on `PYTHONPATH`); run
`python og1_census5_wall.py <EMPTY_dir> <record.json> 200`. It refuses a non-empty dir, a `/mnt/` path and an existing
record path before writing anything.

```python
"""Wall time of a full OG1 Stage 1 `campaign` on a SYNTHETIC manifest of the real shape.

NO organoid byte is read. The 24 files of `tools/og1_dandi_pin.json` are replaced by synthetic npz
files of the same names, unit counts, durations and (approximately) spike rates:

  * 14 distinct recordings: HO1 131 units / 180 s, HO2 4 (173, 90, 74, 90),
    HO3 4 (117, 80, 49, 116), HO4 123, HO5 308 / 600 s, HO6 50, HO7 30, HO8 35
    (HO6-HO8 durations are assumed to equal HO5's);
  * the other 10 manifest entries repeat a recording's spike arrays and positions under their own
    session id (A1.2 duplicates) and are not run;
  * bursty firing: 80 % of each unit's spikes inside 100 ms bursts every 5 s, the rest uniform;
    per-unit weights lognormal; mean rate 1.35 Hz per unit (dev, from HO1's 31,756 spikes) and
    0.46 Hz (held-out, from HO5's 85,100); positions uniform on the array.

Usage (Windows-form paths, the Windows interpreter):
    python og1_census5_wall.py <empty_data_dir> <record_path> [n_null]
The per-stage seconds go to stdout (nested: `select_params` includes its `subject_census` calls);
the full record is written to <record_path>.
"""

import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

from snn_data_lake.instruments import og1_succession as og1
from snn_data_lake.sensorimotor import organoid_ingest as oi

DISTINCT = {  # subject -> (units per distinct recording, duration_s)
    "HO1": ([131], 180.0),
    "HO2": ([173, 90, 74, 90], 180.0),
    "HO3": ([117, 80, 49, 116], 180.0),
    "HO4": ([123], 180.0),
    "HO5": ([308], 600.0),
    "HO6": ([50], 600.0),
    "HO7": ([30], 600.0),
    "HO8": ([35], 600.0),
}
RATE_HZ = {"dev": 1.35, "held-out": 0.46}


def bursty_units(rng, n_units, duration, rate):
    weights = rng.lognormal(0, 1, n_units)
    counts = rng.multinomial(int(rate * n_units * duration), weights / weights.sum())
    starts = np.arange(1.0, duration - 1.0, 5.0)
    units = []
    for c in counts:
        n_burst = int(0.8 * c)
        t = np.concatenate(
            [
                rng.choice(starts, n_burst) + rng.uniform(0, 0.1, n_burst),
                rng.uniform(0, duration, c - n_burst),
            ]
        )
        units.append(np.sort(np.minimum(t, np.nextafter(duration, 0))))
    return units


def write_npz(path, subject, session, units, xy, duration):
    np.savez(
        path,
        spike_times=np.concatenate(units).astype(np.float64),
        spike_times_index=np.cumsum([len(u) for u in units]).astype(np.int64),
        x_pos=xy[0],
        y_pos=xy[1],
        duration_s=np.float64(duration),
        subject=np.array(subject),
        session=np.array(session),
        source_sha256=np.array("0" * 64),
    )


def build(data_dir):
    """Write the 24 synthetic npz files and og1_sessions.json into an EMPTY dir; returns it."""
    if data_dir.exists() and any(data_dir.iterdir()):
        raise SystemExit(f"REFUSED: {data_dir} is not empty (this script writes synthetic assets)")
    data_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(20261023)
    by_subject = {}
    for a in oi.pin_assets():
        by_subject.setdefault(a["subject"], []).append(a)
    manifest = []
    for subject, assets in sorted(by_subject.items()):
        sizes, duration = DISTINCT[subject]
        assets = sorted(assets, key=lambda a: oi.session_id(a["path"]))
        kept = []
        for i, a in enumerate(assets):
            session, name = oi.session_id(a["path"]), oi.artifact_name(a)
            if i < len(sizes):
                units = bursty_units(rng, sizes[i], duration, RATE_HZ[a["split"]])
                xy = (rng.uniform(0, 3800, len(units)), rng.uniform(0, 2100, len(units)))
                kept.append((session, units, xy))
                dup = None
            else:
                dup, units, xy = kept[(i - len(sizes)) % len(sizes)]
            write_npz(data_dir / name, subject, session, units, xy, duration)
            manifest.append(
                {
                    "npz": name,
                    "subject": subject,
                    "session": session,
                    "split": a["split"],
                    "source_sha256": hashlib.sha256(
                        name.encode()
                    ).hexdigest(),  # fills the schema only
                    "units": len(units),
                    "duration_s": duration,
                    "duplicate_of": dup,
                }
            )
    (data_dir / "og1_sessions.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    return manifest


def timed(name, fn, stages):
    def inner(*a, **k):
        t0 = time.monotonic()
        try:
            return fn(*a, **k)
        finally:
            stages[name] = stages.get(name, 0.0) + time.monotonic() - t0

    return inner


def main(data_dir, record_path, n_null=og1.N_NULL):
    data_dir, record_path = Path(data_dir), Path(record_path)
    if any(str(p).replace("\\", "/").startswith("/mnt/") for p in (data_dir, record_path)):
        raise SystemExit("REFUSED: pass Windows-form paths")
    og1.safe_output(record_path)  # before any synthetic file is written
    t0 = time.monotonic()
    manifest = build(data_dir)
    print(f"built {len(manifest)} synthetic files in {time.monotonic() - t0:.1f} s", flush=True)
    stages = {}
    for name in ("select_params", "pc1", "pc2", "r1", "r2", "r3", "subject_census"):
        setattr(og1, name, timed(name, getattr(og1, name), stages))
    rc = og1.campaign(data_dir, record_path, n_null=n_null)
    if rc:
        return rc  # a refusal: no timing record was produced by this run
    rec = json.loads(record_path.read_text(encoding="utf-8"))
    print(f"campaign rc={rc} wall_time_s={rec.get('wall_time_s')}", flush=True)
    print("verdict:", json.dumps(rec.get("verdict")), flush=True)
    print("chosen:", rec.get("chosen"), "controls_green:", rec.get("controls_green"), flush=True)
    for k, v in stages.items():
        print(f"  {k:15s} {v:9.1f} s", flush=True)
    return rc


if __name__ == "__main__":
    args = sys.argv[1:]
    sys.exit(main(args[0], args[1], *map(int, args[2:3])))
```
