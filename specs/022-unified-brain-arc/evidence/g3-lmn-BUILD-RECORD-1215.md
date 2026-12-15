# G3 amendments (n) and (l) as built (branch g3-lmn-build on PR 89 head 248df83f4), 2026-12-15

Text: g3-growth-loop.md amendments (l) and (n); draft g3-generated-growth-AMENDMENTS-DRAFT-1215.md (r1, r2).
Nothing here is a measurement. C16g is built, NOT run: `C16G_PASSED = {}` and `CAP_IN_SET = False` are untouched,
so every generated id is still refused on every path.

## Commits (reds' intents before each build)
- (n): intents 126d329d6, build aa5d66666. (l): intents 2377cd915, build c5e50ce74. C16g: intents 6aeb14ed7,
  build 1662969bd (the same commit changed the C16g test's `unit.w` to `unit.w_in`, a field name, assertion unchanged).
- As-built lens round (A and B, Opus subagents, both CONFIRM WITH CHANGES): intents ecfa0642a, folds 3b6e8588d,
  adapter raise line kept in place (no SITE_ADAPTER re-pin) a later commit.
- Dated re-pin PENDING A+B sign: tests/test_taught_problems_home.py SITE_CUSTOM / SITE_REGISTERED (78bd4ca45):
  the two posed membership sites read the one resolver; messages unchanged.

## Folds
- A1/B1: `record_event` refuses kind `budget_rule`; `flat_first()` reads the marker's position (one marker, rule
  flat_first_gen_v1, before every non-standing problem and pose row) and refuses anything else as FLAT_FIRST_LATE.
  Static red: `mark_flat_first` is called in src only from `CarriedLakeEngine._boot`. Tests call it directly
  (they are outside the wall); `_append_raw` is private and a late raw row is refused on read.
- A3: behaviour reds for accept_values and readiness (readiness agrees with budget_for after a solve).
- A4: behaviour reds per site family: bind (teach_cap_for), held read, consolidate, retire, admit. FORK stays a
  static red (a fork needs a whole engine generation): disclosed.
- A7: C16g NONE refuses without a checked witness; Fold 4 = after `_install` the WITNESS/MASKED segment equals the
  checked units on (unit_id, w_in, threshold, window, sign), else FOLD4 refusal (raised, not an assert statement);
  `c16g_campaign` has no default red horizon (owed from G10's N36.2) and returns red_epochs and stack OFF.
- B2: `capacity_table_digest` cached and CRLF-normalised (LF bytes: same digest as before).
- B3: AMNESIC + budget_rule refused at construction.
- B4: the marked ledger's scope calls `growth_refusal` ((l)-admitted only). The (n) reds now run with admission
  monkeypatched (never set); a red takes it away again.
- teach_cap message keeps "teach_cap: a registered problem" (", or an (l)-admitted one"): no re-pin of
  test_posed_reader_rule.

## Names and scope notes
- A8: the text's `admitted_problem` is built as `taught_problems.growth_problem` (resolve or KeyError),
  `growth_refusal` (None or the reason) and `is_growth_problem` (object check). Same rule.
- B5: brain.py composite-only sites (composite probe and composite held parts, 3 `PROBLEMS[` reads) stay on
  the registered table: generated ids never become composites, and composites refuse on a marked ledger.

## Owed (not built here; A5)
- The "flat budget (n), not beta" label is on the ledger's open row only; engine receipts and sitting rows do
  not carry it yet. N4 per-home/per-sitting unit report, N9 refusal of a sitting on an id already run on the home,
  and L9's `port_control: "C16g, stack OFF"` on sitting rows: all sitting-row fields, built with (m).

## Pre-existing reds (fail at 248df83f4 too)
- tests/test_engine_generation.py: 5 taught-binding tests (G9_PROJECTION_TABLE_SHORT fixture).
- tests/test_one_grower_t6b.py::test_no_taught_loop_is_constructed_in_src_outside_the_grower.
- tests/test_one_grower_t6b.py::test_the_batch_is_read_from_the_unit_arm_at_one_site: from the PR 23 merge
  (g10_shared_weights.py `batch_size(` reader), not from (n)/(l).
