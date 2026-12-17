# A2 / T106: the annealing search space, enumerated (2026-12-06, pre-data)

> **Status: enumeration only. No trace, no lake copy, no seed, no search was run.** Answers the T105 prereg's r3.1
> blocker ("the row freezes only after T106 wires the other knobs and the FEASIBLE space ... is at least 100 x E").
> Code read on `origin/main` f37dd1bf (the prereg's anchor). Probes: `a2-t106-probes/` (deterministic inputs, no RNG,
> counts only; each asserts its own claim). Written by the cloud thread "Build lake-access annealing (T105, T106)".

## Result in one line

**No wiring T106 can do reaches 100 x E = 40,000 feasible configurations that move J.** The live recall path has ONE
knob that moves a counter (the LAESA pivot count, about 5 distinct values). Wiring every knob in r2.2, on every path,
gives at most 11,520 nominal configurations, most of them J-identical. The knobs fall in three groups on separate
structures, so J is additive ACROSS groups (not across knobs: inside the standalone index `n_medoids`, `cache_cap` and
`disk_threshold` interact in disk mode), and a group-at-a-time search already finds the best. Under r3.1 annealing is **not testable at
this size**.

## 1. Where the derived structures sit (map vs territory)

| Path | What it reads | Knobs that reach it |
|---|---|---|
| Live window tier: `Brain.recall_episode_durable` -> `LakeRecall(episodes=self._episode_window)` (`engine/brain.py:3757-3762`) | `ProximityIndex` over the episode window; window = `load_episodes(limit=capacity)` (`:3706`), capacity 64 at the declared retention (`:1366-1375`) | `n_medoids` only. 64 <= `disk_threshold` 4096, so the index is in RAM mode and `cache_cap`, `disk_threshold` never act (probe 1) |
| Live deep tier (`brain.py:3779-3792`) | whole-lake `load_episodes()` scan, exact sub-cue, newest first | none: there is no derived structure on it |
| Standalone whole-lake `LakeRecall(path=...)` | one `ProximityIndex` over every episode | `n_medoids`, `cache_cap`, `disk_threshold` (disk mode above 4096). Not the live path and not T107's promotion target (the Oct 29 draft on PR 18, `a1-lake-annealing-prereg-DRAFT.md` 2.0, found the same) |
| `episode_index` + `LakeIndex` (sqlite) | T102's candidate deep tier, DORMANT until T102's deciding run (`episode_index.py:5-6`) | `_BATCH`; sqlite `cache_size`, `mmap_size`, `page_size`, checkpoint cadence (none wired today) |

## 2. What each knob moves (measured, deterministic)

**Probe 1** (`pivot_cache_probe.py`, 64 episodes, 40 cues, k = 3): answers identical at every setting.

| n_medoids | build VP calls | query VP calls |
|---|---|---|
| default (sqrt n = 8) | 1,024 | 1,895 |
| 4 | 512 | 2,078 |
| 8 | 1,024 | 1,895 |
| 16 | 2,048 | 1,725 |
| 32 | 4,096 | 1,934 |
| 64 | 8,192 | 2,900 |

`cache_cap` in {32, 256} and `disk_threshold` 4096 give identical counts at every pivot count (RAM mode). Forcing disk
mode (`disk_threshold` 0) only adds disk reads at equal answers, so a threshold below the window size is dominated.
At 6,000 episodes (standalone mode, disk mode) `cache_cap` 256 vs 32 moves disk reads by 35 in about 102,600 at
`n_medoids` 4 (0.03%) and by 0 at the default; the pivot count moves query calls by 7x. The answer-equality claim
holds because `nearest_exact` is exact LAESA with ties to the lower index, the same order as `brute_force`.

**Probe 2** (`sqlite_settings_probe.py`, 60,000 rows in `episode_index`'s key shape, 143 token range reads):
`cache_size` x `mmap_size` x `page_size` x `wal_autocheckpoint` (24 settings) give identical VDBE steps (1,200,072
write, 45,182 read), identical rows (8,606) and identical answers. Python's `sqlite3` exposes no page-read or cache-hit
status, so VDBE steps are the only deterministic work counter stdlib can see. Only on-disk bytes move (6.56 to 21.3 MB,
from `page_size` and checkpoint cadence), and those are not byte-deterministic: the same `page_size` 16384, cadence
1000 gave 21,309,488 and 21,276,672 bytes under two `cache_size` values. So `cache_size` and `mmap_size` move no
countable term, and `page_size` x cadence move only a footprint that would break R-RNG unless counted another way.

## 3. The space, counted

| Scope | Nominal configurations | Configurations that move J |
|---|---|---|
| Live path (what T107 could promote) | 6 (`n_medoids` grid incl. default) | 5 |
| + standalone whole-lake mode | 6 x 6 (`cache_cap`) x 5 (`disk_threshold`) = 180 | about 5 x (a few disk-mode classes); `cache_cap` near-inert |
| + `episode_index` if T102 adopts it, all sqlite knobs wired | 180 x 4 (`_BATCH`) x 4 x 4 x 4 x 4 = 184,320 | 180 x 4 x (`page_size` x cadence footprint classes, at most 16) = 11,520 at most |
| r3.1 bar | 100 x E = 40,000 feasible | |

The 184,320 nominal figure clears the bar only by counting `cache_size` and `mmap_size` grid points that probe 2
shows are J-identical. Counting raw grid points would let a plateau pass r3.1, and every arm would then tie on it:
the design-fixed null r3.1 exists to prevent. Separately, the three groups act on different structures (window
index, standalone index, sqlite file), so J is a sum of per-group terms (within a group, knobs interact). A search over
the small groups one at a time reaches the optimum; SA cannot beat that on such a space even if it were large.

**Co-recall grouping of postings** (r2.2's fourth row) is not a knob: `episode_index` keys are
`<token>:<offset>:<check>` and "newest first" is a reverse range read (`episode_index.py:8-11`). Regrouping postings
changes the key schema (a new posting format, `FMT`), not a setting.

## 4. What this means for T105 (SETTLED by reviewers A and B: option P, prereg r3.7.3 and r3.7.4)

See the prereg's r3.7. In short: r3.1's re-scope rule applies; no SA is built; no null on annealing is written (P8
names scale, and this scale cannot speak to annealing); the reopen trigger is a derived structure whose J-moving
feasible space is at least 100 x E.

## 5. T107's prerequisites (asked by the coordinator)

T073 (evaluator cascade) and T074 (archive + MAP-Elites) are both `[ ]` in `tasks.md` on main and on the landing
branch (PR 18, `tasks.md:171-172`); no module under `src/` names either and no branch carries them. T107's
autonomous promotion needs both; non-autonomous promotion needs only SC-018, which section 3 shows cannot be earned by
annealing at this size. T107 is not started.
