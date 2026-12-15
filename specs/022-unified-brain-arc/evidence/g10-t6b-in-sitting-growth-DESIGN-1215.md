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
