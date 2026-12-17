# T6b on the engine path: growth inside a G10 sitting, carried by the home (DESIGN r0, 2026-12-15)

Asked by the coordinator 08:33Z for G10 amendment N36 r2 (prereg section 25, docs PR 92 fafd937fe): the cap4d
shift check, pilot N31 and claim stream N32 are BLOCKED ON T6b. G10's contract: every KEEP and EXAM sitting row
carries `units_admitted` (non-negative int), with a red; guard `g10_pilot.step_positive` (PR 86 817804670).
Owner: G3 (this thread built one-grower T6b, `Grower.pose_taught`, Dec 5). Code read at held head H'
248df83f4 (PR 89) and PR 86 817804670. Nothing here is built; nothing is measured. UNCERTIFIED.

## 1. What exists (code facts)

- F1. KEEP/EXAM sittings run in a SEALED examinee (`engine_generation.examinee_session`): it boots the copy,
  wraps the BARE learner in `tp.Reader(brain.brain._ixn)` and lets the scorer drive `take(...)`: route answers,
  teach with the label, B charged per taught turn. No grower, no posed actor, no growth. The binder's row
  (`g10_engine_binder._sit`) is the scorer's closed row + `examinee_*` receipt fields + driver ticks/CPU. No
  `units_admitted` key is written anywhere today, so step_positive reads NOT RECORDED.
- F2. TRAIN problems can already grow driver-side: `TaughtPose` -> `Grower.pose_taught` -> `_run_taught`, which
  records `admitted` (segment delta). Not a sitting row, and not sealed.
- F3. `pose_taught` binds through `CanonicalGrowthAdapter.for_brain`, which refuses every problem but
  ii.xor / ii.twin / c1d ("registered ii.xor/ii.twin/c1d problem required") and the complete-item-set check
  (pinned "must stay"). Every `gen.cap4d.*` id is refused.
- F4. The adapter's seed must lie in `growth_loop.seed_block` (G3 9000-9999 or JOIN_CONTRAST_BLOCK). N36.2
  already says so.
- F5. BETA is None (amendment (h) point 9): once a ledger holds a positive-spend SOLVED problem, every later
  plain growing problem is refused BETA_UNSET. A carried home that solved one problem grows no other, and every
  sitting copy inherits that ledger.
- F6. One port holds one problem's units unless the multi-problem port flag (2d-i, shared population) is on;
  N36.2 requires growth CARRIED across problems (a later cap4d id may use units grown for an earlier one).
- F7. Cost: one TARGETED arm-path sitting admitted 27 units and ran 397 s cloud (N36.2); a cap4d walk is
  ~100 CPU-h per seed on that path.

## 2. Two pieces

**P (producer, buildable now).** The driver counts units admitted in a sitting OUTSIDE the examinee, from the
copy's own lake, after `administer` returns and before the copy is discarded: new GoalStore `unit` rows minus new
`unit_retire` rows since the copy was taken (a `taught_refusal` with rolled_back false voids the seed, as in
`_run_taught`). `_sit` writes `units_admitted` (int >= 0) on every sitting row (KEEP, EXAM, A/A, redraw). A row
whose count cannot be read is refused (never written as 0). Reds: missing/bool/negative never written; a planted
unit row on the copy reads 1; the examinee cannot set the field (receipt keys are not trusted for it).
Today every count is an honest 0, so step_positive reads NOT READABLE ("no unit admitted on arm ..."), which is
what N36.3 asks for until G lands. P alone does NOT show T6b.

**G (growth in the sitting).** The examinee must grow while the scorer drives. Open design choices, each needing
a ruling:
- G-a teach path: the scorer's taught turns feed the posed learner; at a fixed count of taught turns (an
  "attempt epoch" defined on the scorer's stream, not the adapter's pre-frozen schedule) the grower judges and may
  admit a batch. Alternative: the examinee runs the posed loop on its own schedule and the scorer only exams —
  but then presentations are not the scorer's count, which breaks P2/P3/cost.
- G-b adapter: a GENERATED-problem growth adapter (cap4d ids through `pg.resolve`), with its own complete-item-set
  check, beside the canonical one (CANONICAL_PROBLEMS stays as pinned). Needs a dated G3 amendment.
- G-c budget: per-problem budgets on one home need BETA (F5). Routes: (i) wait for (h)'s pre-registered read;
  (ii) a sitting-scoped budget on the discarded copy only (FIRST_BUDGET per sitting, never written to the carried
  home), stated as not G3's beta; (iii) the composite budget (built 1c769d9bc) does not fit (one composite per
  ledger, members fixed at open).
- G-d carry: shared population (2d-i flag) so units admitted for one id are read by the next; growth in TRAIN on
  the carried home is what carries (sittings are discarded copies).
- G-e seeds: a fresh G3 sub-range claimed on the board (N36.2).

## 3. Questions for the lenses

Q1. Is P correct as specified (count source, refusal, which rows), and may P land first with honest zeros?
Q2. Is G buildable without changing G10's goal or a pre-registered value, and which of G-a..G-e is the minimum?
Q3. Is G-c (ii) admissible, or must G wait on (h)?
Q4. Where does the build live: `engine_generation.py` and `g10_engine_binder.py` are not on PR 23.

## 4. r1: lens round 1 (A and B, Opus subagents, 2026-12-15): both CONFIRM WITH CHANGES for P; G is blocked

Folded; this section rules where sections 1-3 differ.

**Facts corrected (B12, A7).** F2 holds for `run_stream` only: on the binder path `begin` passes `ledger=None`
(g10_engine_binder.py:237), so `_run_taught` refuses TaughtPose (engine_generation.py:669), and the KEEP fork
`fork_generation` reads `tp.PROBLEMS[pid]` (engine_generation.py:854), so a cap4d TRAIN id raises KeyError. F3
misses a second site: `bind_engine` builds RetentionSets with `tp.PROBLEMS[pid]` for every actor on the owner
(growth_loop.py:1844). F5: a problem opened BEFORE a solve is not refused (the loophole (h).9 forbids using). F6:
`multi_problem_port` is a Brain constructor argument no G10 boot passes, and a home bound flag-off is refused
flag-on (brain.py:6750-6756), so it must be on from generation 0 on a fresh home. TaughtPose's docstring
("later problems run growth-free") is wrong: pose_taught raises BETA_UNSET; owed fix on the G10 lane.

**P as ruled.**
- P1 (B1, A5a). The count is GROSS by unit_id: unit rows born on this sitting's copy since the baseline whose
  problem_id is the sitting's problem (never PERCEPT_PROBLEM), each carrying TAUGHT_BIRTH_FIELDS and a matching
  spend row; retirements since the baseline are recorded beside it as `units_retired`, never subtracted. The
  difference from the examinee-side segment delta, if any, is named.
- P2 (B2, A5b). The driver reads `copy/"brain_lake.bin"` by explicit path (never `knowledge_path()`/NORD_HOME),
  baseline inside `_sit` BEFORE `administer` (the KEEP copy already holds the fork's growth), count after
  `administer` returns (the examinee has exited) and before the copy is discarded.
- P3 (B3, A5c). Forgery: refuse the sitting if the copy lake's pre-sitting byte prefix (sha) changed; a red shows
  a planted unit row with no spend row is NOT counted and a rewritten prefix refuses. A count that cannot be read
  refuses; never written as 0.
- P4 (B4). Every `binder.sittings` row passes through `_sit` at H (exam, keep-*, aa-*, redraw-*): all get the
  field; the guard reads exam + keep. Build on H's binder; PR 86's `_sit`/`_compare` differ (no `raw`; `e.keep`
  unpacks (rc, stdout, stderr)) and must take the same change before P is used there.
- P5 (A1, HIGH). P ships with `T6B_SHOWN = False` beside E5_SHOWN: any cap4d shift-check, N31 or N32 sitting run
  refuses while it is False (red). Otherwise run 2 reads NOT READABLE by construction and N36.2's terminal rule
  blocks the stream. Every report labels the zeros "units_admitted = 0 BY CONSTRUCTION (no grower in the
  examinee); T6b NOT SHOWN; not a growth measurement". P sets neither E5_SHOWN nor E8_BUILT.

**G as ruled: not buildable as asked today.**
- G-b changes a frozen G3 rule (the CANONICAL_PROBLEMS pin forbids "any Problem ... no generated problem",
  growth_loop.py:1588-1594): dated G3 amendment + a C16-style port control for cap4d (A2).
- G-a changes the adapter's pre-frozen schedule contract (growth_loop.py:1784-1789): G3 amendment; every
  presentation the grower trains on is charged against the scorer's cap (A4).
- G-c (ii) is REFUSED by (h) point 9 (no part-, run- or dated-scoped value; pre-opening is forbidden as a route).
  Carry needs growth on the carried home for a second problem, which raises BETA_UNSET. So G waits on (h)'s read
  (itself blocked on its points 4, 5, 8) or on a new reviewed G3 budget amendment (A3, B8).
- G-d: flag on from generation 0, pinned equally for every arm by a dated G10 line; T6b's shown line needs a
  carry red (a later id's sitting reads units admitted for an earlier id) (A6, B9).
- G-e: a board claim under N36.2; no amendment.
- Also owed before any cap4d KEEP: the binder-path fixes in "Facts corrected" (~20 lines).
- Size (B11): generated adapter 300-500 lines, scorer-fed attempt ~150, fixes ~20, flag ~30, plus a budget
  route; several days plus review rounds.

**Where (A Q4).** G3 code (adapter, ledger, budget) on G3's lane under G3's amendments; binder and producer (P,
T6B_SHOWN, binder-path fixes) on the G10 lane (engine_generation.py and g10_engine_binder.py are not on PR 23).
