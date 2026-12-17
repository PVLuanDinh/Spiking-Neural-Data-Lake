# O4 build design r0: scoped TRAIN births on the port (2026-12-15)

Lenses A (claim integrity, P4b first) and B (code as built), read-only at 431010e21 (g3-lmn-build). Scratch run:
tests/test_unit_source_scoped_admit.py + tests/test_g3_n39_served_port.py, 23 pass.

## 0. The two checks

- Check 1 (cascade): VERIFIED, and sharper. Port attachment sources are str: GrownReturnPort gets
  `reader.labels + composite_keys()` as its source ids (posed_problem ~2400), check_source_namespace (~1884)
  requires str, and unit ids are int. So refuse_scoped_cascade (~2025) can never fire on port wiring. It is a
  dormancy line for future grown-to-grown afferents, not a guard here. Pin both ways (R-O4-8).
- Check 2 (counters): VERIFIED with four corrections. (i) bound_only goes up per admission only when EVERY
  refused actor is bound-only (brain ~7898). So not_silent minus bound_only counts admissions with at least one
  cold-loud solved actor, not units. (ii) All are `_session_only` and reset at each restart; the carried engine
  restarts at every `between`, so G10 reads them before close. (iii) drive_only is in
  `_g9_shared_admit_counts[...][pid]`, created lazily, not in `_g9_port_counts`. (iv) If the pose holds earlier
  solved ids with assert_silent, the grower's cold `_backstop` (via adapter.crosses ~2253) refuses cold-loud
  units BEFORE the door. The door counters then see only warm (bound-only) cases. G10 must also count
  `taught_backstop` ledger rows.

## 1. Findings that shape the build

- F1 (no writer): no src code writes `scope`. COLUMN_BIRTH_FIELDS (grower ~1200) is referenced nowhere. Only
  tests (`_scoped_value`) stamp it through Ledger.record_units(extra=). GrowthLoop's write-ahead
  (growth_loop ~1563) passes no extra.
- F2 (plain scope suffices): readers use only `birth_row["scope"]` (scope_of ~1974; door ~7860). Nothing
  requires feed_column/feed_rule alongside it. The minimum build is a plain `scope` on bound-adapter births. No
  a2 column machinery is needed.
- F3 (door does not validate scope): the door reads raw `r.get("scope")` and tests `held in scope[i]`. A str
  scope does a substring test there, and scope_of then makes it a tuple of characters. It happens to fail safe
  (every reader is zeroed), but it is malformed. The door also does not check that the owner is in the scope or
  that no member is solved.
- F4 (served, issue a): the served actor binds on the exam copy AFTER TRAIN and "binds an id never bound on this
  home". A guard that only accepts bound ids would therefore kill the B3 carry. Served ids must be DECLARED
  before TRAIN births.
- F5 (measurability, not O4's but load-bearing for any carry claim): outside pytest, bind_engine refuses
  non-zero projection feed columns (PROJECTIONS_TEST_ONLY, growth_loop ~2063-2070). witness_column is not
  wired into the bound admit. So on a non-pytest N40 home, every TRAIN unit's feed column is zero and no
  reader (owner, TRAIN, served) can read carry under ANY option. The N39 read-carry red proves the units FIRE,
  not that they are read with non-zero weight.

## 2. What to build (minimum)

1. `scope=` on CanonicalGrowthAdapter.bind_engine (and through for_brain / pose_taught): a declaration
   `{"train": [...], "served": [...]}` of sorted unique str ids. It is frozen into the binding config, so the
   binding sha covers it. Refused by name (O4_SCOPE_REFUSED): if the Brain is not a port Brain, if it is the
   live home, if it is a served (scorer_v1) adapter, if the owner is not in train, if any declared id is solved
   at bind, if the declaration is malformed, or if served is absent. Served may be an empty list, but only
   when that is written explicitly.
2. Stamp at birth: GrowthLoop's write-ahead passes `extra = learner.birth_extra(units)` when the learner
   names one. The adapter returns `{uid: {"scope": S}}` with S = sorted(owner + declared ids not solved now).
   The scope shrinks across births as ids solve, but never widens, and each birth's scope is immutable. The
   rule is not "refuse once any member is solved": that would stop every pose at the first solve.
3. Door (brain, shared admit, each new birth row carrying `scope`): require a non-empty sorted unique list of
   str, the admitting pid in it, and no member solved now. A solved member is refused as
   O4_SCOPE_NAMES_SOLVED, matching SOLVED_SCOPE_FROZEN. A scope is accepted only in port mode. Rows with no
   scope stay byte-identical.
4. Backstop (issue b): make `_backstop` scope-aware, not B7. Skip held id h for unit u only when u's stamped
   scope (the same `birth_scope()` the stamp uses) excludes h, and count each skip in the pose report.
   Why: B7 turns the assertion off by name for every held id, with nothing structural behind it, and is not
   built. The scope-aware skip removes it only where the feed provably cannot reach. It stays live if a
   regression ever puts a solved id in a scope. `_guard_retention` stays binding at commit and should read
   exact.
5. Served pin (issue a): at a served join on a port copy, refuse with O4_SERVED_EXCLUDED when any scoped
   population unit excludes the served id. A sitting then cannot report "carry" over zeroed columns. Add a
   receipt field `scoped_units` (count, plus the declared served list).

Issue (c): a plain `scope` is enough (F2). bind_engine's projection ordinals are untouched.
Issue (d): when an in-scope id X later solves, X's solve-time held read and snapshot already include U. U is
frozen by X's solve row if U fires cold on X's texts (freeze_set ~3281 masks its return rows). U's feed column
is fixed, and `out` is unused by plain reads. So X's exposure to U after the solve is today's exposure to any
pre-existing unit. The open gap is return rows onto a non-frozen U, and it is already disclosed. Later admits
are judged on X by gate 10 unless their stamped scope excludes X, which item 2 guarantees.

## 3. Reds

- R-O4-1 bind refusals: off-port, live home, served adapter, owner missing, solved id declared, malformed, no
  served key.
- R-O4-2 stamp: births carry S = owner + declared unsolved. After X solves, the next birth excludes X and
  earlier rows are byte-unchanged. Restart, replay and exam copy rebuild the same scopes.
- R-O4-3 door: a str scope, a scope missing the owner, or a scope naming a solved id is refused by name. a1
  rows are byte-identical.
- R-O4-4 P4b through the REAL adapter and grower path: a unit loud on solved X's text, scoped away from X, is
  admitted. X's held_out.v1, held items and solve-snapshot read are byte-unchanged. The same unit unscoped is
  refused (backstop or GATE10).
- R-O4-5 backstop: no taught_backstop row for X when X is outside the scope. With a planted scope containing
  X, it still refuses. The skip-all mutant is killed.
- R-O4-6 carry non-vacuous: an unsolved in-scope Y reads a NON-ZERO column and U fires on Y's texts. A reader
  outside the scope reads zero.
- R-O4-7 tripwire: a planted leak is refused on the adapter path (the existing reds, re-aimed).
- R-O4-8 cascade pinned both ways: port sources are str; a planted int-sourced attachment raises
  G9_SCOPED_CASCADE.
- R-O4-9 served: when declared, the B3 reds pass with scopes present
  (test_train_birth_rows_carry_no_scope_that_excludes_the_served_id stops being vacuous). When not declared,
  the join is refused with O4_SERVED_EXCLUDED.
- R-O4-10 a later solve of an in-scope member freezes a cold-firing U. The next admit is judged on X.
- R-O4-11 counters: the backstop rows and door counters are reported per session in the N40 report.

## 4. Labels for G10 rows

- "cap4d TRAIN carry under O4: to ids declared and unsolved at each unit's birth (TRAIN pre-bound, served
  pre-declared); solved ids structurally unexposed; gate 10 unamended".
- The G2 bias-line label until that row runs.
- Every row: "feed columns non-zero by <named route>" (F5), or the row is not a carry row.

## 5. Disclosures

These remain unprotected from gate 10 section 1: paraphrase and near-miss texts, return rows that learn after
the admit onto non-frozen units, and unsolved actors. There is zero carry to ids that solved before a unit's
birth or that bind later undeclared. Later TRAIN ids get progressively narrower scopes. A declared id that
never binds is harmless for P4b, because it is not solved. The counters are session-only. F5.

## 6. Verdicts

- A: BUILD WITH CONDITIONS. P4b holds by structure: the door refuses solved members, the feed is zeroed
  outside the scope, the tripwire stays, and gate 10 is unamended. Conditions: items 3-5 ship with the stamp
  (no stamp without the door validation). F5 is resolved and named before any carry claim. G10 declares the
  served ids before the first TRAIN birth.
- B: BUILD WITH CONDITIONS. This is the smallest build: one bind keyword, one write-ahead hook, the door
  checks, and the backstop skip. No a2 column fields. The cascade rule does not block it (check 1).
  Conditions: the backstop is scope-aware rather than B7, and R-O4-4/6 run through the real
  GrowthLoop/grower path, not `_scoped_value`. Fallbacks are not needed (not BLOCKED). If F5 cannot be lifted,
  O4 is still sound, but no option measures carry: A stays on O1 and B stays on O3b under O3c, as in the
  amendment design.

## 7. As built (2026-12-15; reds c204182bb, build + lens folds fa3133eb6)

Built: items 1-4 and the adapter-side served pin (item 5). A+B as-built lenses: A SOUND (P4b holds by structure;
door check in `_g9_door` reaches live, trial and bracket admits before held_silence and any write; replay never
re-judges; scopes rebuilt from birth rows on reopen), B BUILD MATCHES THE DESIGN WITH GAPS. Folded before push:
R-O4-5 narrowed to the backstop's own row (skip-all mutant now killed), R-O4-2 stamp shrink after a solve,
earlier rows byte-unchanged, scopes + feed equal on reopen (no-solved-filter mutant now killed). Fixture fix after
the intents commit: the test columns are signed by the batch rule (last unit inhibitory), as check_feed requires.

OWED BEFORE G10 USES O4 (lens R3-R6): a behavioural served-pin red (refused when the served id was not declared;
B3 reds non-vacuous when it was), and the door's `_g9_port_join` does not enforce the pin (adapter only);
`backstop_scope_skips` is in memory only (put it on the commit report or ledger) and the receipt field
`scoped_units` (item 5) is NOT built; R-O4-10 (a later solve of an in-scope member freezes a cold-firing unit, next
admit judged on it); R-O4-7 tripwire re-aimed onto the adapter path; R-O4-2 exam-copy rebuild. Low: the door does
not check a birth's scope is within the declared binding scope, `check_engine_binding` accepts any dict scope on
re-check, the door accepts a scope on the live home (only bind refuses it). F5 still gates any carry claim.

### 7.1 Owed items, as built (2026-12-15; reds c98c27bed + 0f3e8a409, build 74a6a9fd8, lens folds next commit)

Closed: behavioural served pin (undeclared served id refused at the sitting before any birth of it; declared id
sits, the TRAIN units are in every served grown read and fire; pin-off mutant fails); `backstop_scope_skips`
persisted ROW-ONLY on `taught_commit` rows (never in the close body; recovery strips it like `max_abs_out`).
Meaning, stated on the code: skips since this pose in this process, refused trials included; LAST ROW WINS, never
sum rows; a pose ending without a commit writes none; a restart starts at zero. Receipt field `scoped_units` =
{count: the served actor's population's scoped units, declared_served: union of the other actors' binding-declared
served lists}; a real scoped pose's declaration is read by a red (not only the stub). R-O4-7: the planted leak on
the real adapter + grower path raises `G9_SCOPE_LEAK: ii.xor`, units born but none admitted, ii.xor unchanged.
R-O4-10: freeze half on the grower path (cold-firing c1d units in ii.twin's freeze set, stamp drops ii.twin); the
"next admit judged on X" half on the door path (after c1d solves, an unscoped loud ii.twin unit is refused
GATE10 naming c1d; scoped ['ii.twin'] is admitted; c1d's held_out.v1 unchanged). R-O4-2: the exam copy rebuilds
the same scopes from birth rows. Lenses: A CONFIRM WITH CHANGES, B MATCHES WITH GAPS; folded: R-O4-10's vacuous
second half replaced by the door red, the refusal red asserts no served birth, the real-declaration red, the
skip-count meaning.

Still owed (not built, disclosed): the door `_g9_port_join` does not enforce the served pin (adapter only), and
the pin is checked at the served bind only (no TRAIN runs on a copy today); the door accepts a scope on the live
home (bind refuses it); the door does not check a birth's scope is within the binding's declared scope (P4b holds:
solved members are refused; a "carry to declared ids" label must not be read wider); `check_engine_binding`
accepts any dict scope on re-check (a scope without "served" would raise KeyError in `scoped_units_field`, fail
closed, unnamed); R-O4-11 counters in the N40 report; F5 still gates every carry claim (columns pytest-only).
