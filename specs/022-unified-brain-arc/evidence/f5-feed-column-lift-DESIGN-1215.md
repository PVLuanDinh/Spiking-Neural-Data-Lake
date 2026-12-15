# F5 lift design r0: non-zero feed columns on scratch, instrument and exam-copy homes (2026-12-15)

Lenses A (claim integrity, P4b first) and B (code as built), joint. Read-only at 67d0a56f2 (g3-lmn-build). No build.

**For the owner:** Today a grown unit on a real (non-test) home always has a zero feed column, so no reader can take weight from it and G10 cannot measure carry at all. We recommend letting scratch, instrument and exam-copy homes use non-zero columns drawn by one fixed, named src law before any data is seen, while the live home keeps refusing them. Every protection for solved problems stays in force, and two of them start doing real work for the first time.

## 1. What the code does today (B)

- `bind_engine` (growth_loop ~2063-2071) refuses any non-zero `projections[*]["feed"]` unless `PYTEST_CURRENT_TEST` is set. The only red is `test_r_projections_test_only`, which asserts the constant is `True`. Nothing runs the refusal itself.
- The bound admit (~2636-2650) appends `config["projections"][str(ordinal)]["feed"]` as the new unit's column. The ordinal is the unit's index among this problem's births. `config` is deep-copied into the binding, so the binding sha256 covers it, and replay refuses drift (`G9_ENGINE_CONFIG_DRIFT`).
- The posed read (`_effect`, posed_problem ~2862-2867) computes `feed = rows . phi`, after `scoped_feed` when scopes exist. With zero columns this term is 0 for every grown unit.
- `witness_column` (~1218) has **no src caller**. Only tests/instruments call it (unit_source_recut.py ~439, which goes around bind_engine straight to `_g9_apply_source`).
- Collateral: `feed_readout`'s FEED pilot (~1349-1365) is a src caller of `for_brain` with non-zero join-law columns on a `throwaway_home`. Outside pytest, 11.7 refuses it. That instrument is dead on a real run today.
- Upstream fence already exists: `pose_taught` calls `_refuse_live_home()`.

## 2. Decision: route (c), a pre-data named-law table. Not (a), and not bare (b).

**(a) Wire witness_column: DO NOT BUILD now.** It needs the licensing read's multipliers (`licence_multipliers`: `farkas_band`/`band_c` or `farkas`/`cone_c`). On a counted bound pose, diagnosis is OFF (GATE10_REFUSED unless uncounted), so the loop's kind is the bare `"CAPACITY"`, and `y_source("CAPACITY")` raises. The cone kinds are also withheld (`_cone_kind_to_loop` returns UNRESOLVED). Wiring it needs a new admission-time licence read (~14 s/unit at i.S1C0) and its own gate 10 design. It stays the planned data-chosen producer and gets its own row.

**(b) Bare caller columns: DO NOT BUILD.** A caller-supplied table can be chosen after looking at data. The sha pins it, but nothing stops it from being tuned.

**(c) BUILD WITH CONDITIONS:**
1. Replace the env clause with `_need(not any(entry["feed"]) or not owner._g9_on_live_home(), "FEED_COLUMN_LIVE: non-zero feed columns are for scratch, instrument and exam-copy homes only; live is Luan's own yes")`. `_g9_on_live_home` is fail-closed: a raising check counts as live. Rename the constant to `FEED_COLUMNS_LIVE_REFUSED = True` and retire `PROJECTIONS_TEST_ONLY` with a dated note in 11.7.
2. Non-zero tables carry a law block in the binding config: `{"feed_law": {"name": "join_law_ordinal.v1", "seed", "problem_id", "batch", "pool_fingerprint"}}`. The block is hashed with the rest. Bind **recomputes every non-zero entry** from the law and refuses on any difference (`FEED_LAW_MISMATCH`). A non-zero table with no law block is refused. This closes off picking columns from data. The column is a function of (seed, problem_id, ordinal, sign, pool structure) only, fixed before the first teach.
3. The law is `join_law_feed_column` (B2 law, already in src, with `feed_column_record` and digest), keyed by ordinal and not by unit id. Lake-unique ids depend on other problems' births, and ordinals do not. The unit_id argument becomes `crc32("feed:<pid>:<ordinal>")`. It is labelled "chosen, not derived".
4. Dale is fixed before data. The sign at an ordinal is `pilot_unit_sign`'s rule generalised to the problem's lifetime batch: −1 iff `o % batch == batch-1`. pose_taught already pins one batch per lifetime and births come in whole batches. Check it at pose_taught next to `G9_PROJECTION_TABLE_SHORT`, so a wrong-sign column is refused at bind and never after durable births.
5. A boot refusal mirrors MULTI_PROBLEM_PORT_LIVE. A lake whose bind rows hold a non-zero feed table, booted as the live home, is refused by name. Replay does not pass through bind_engine today.
6. Revive the FEED pilot or relabel it. It must use the ordinal law or be marked "pytest only, before <commit>".

## 3. P4b: what depends on zero columns, and does it weaken? (A)

| Protection | At zero columns | At non-zero (scratch) | Weakens? |
|---|---|---|---|
| Gate 10 held silence (door ~7848) | judges firing, so its result does not depend on the column | same: a silent unit has phi = 0, so it adds no feed whatever the column | No |
| Step 3 staged read (held items + held_out.v1 exact, `_g9_shared_admit_judge`) | **vacuous** for feed: no column can move a solved read | real: any feed reaching a solved reader shows as lost items or held_out moved | No; it starts to bite |
| `scoped_feed` + `G9_SCOPE_LEAK` tripwire | zeroes zeros | **load-bearing** for out-of-scope readers once O4 scopes exist | No, but a mutant red is now required |
| Frozen units / freeze_set | the column is fixed at admit; nothing learns w_feed | same | No |
| Replay | binding sha | binding sha + law recompute | No |
| Shared admit by a solved owner | refused (SHARED_ADMIT) | same | No |
| Exam copy (served) | judge limited to served id (`judge_skipped`) | other actors on the copy can now be moved, unjudged | Not for P4b (the copy is discarded), but reads of the other actors on the copy after a served admit are **not retention evidence**. Label it. |

Unscoped units (O4 not yet built: F1) feed **every** actor on a shared population. This is safe because silence and step 3 judge every solved actor and every composite. Expect more `admit_shared_refused_drive_only` refusals. That is the protection working, and G10 reports the counter. If O4 lands, its scope validation (O4 item 3; F3's str-scope malformation) is a prerequisite before scoped units carry non-zero columns.

## 4. Reds (written before src)

- **R-F5-L1** live refusal: a subprocess with no PYTEST env, on a decoy-declared live home with the launcher opt-in (test_g9_live_home_boot pattern), binds a non-zero table → `FEED_COLUMN_LIVE`. A zero table there gives a byte-identical binding sha to today's.
- **R-F5-L2** fail-closed: `home()` monkeypatched to raise → refused.
- **R-F5-L3** boot: a non-zero-column lake booted as live → refused by name. Census: a grep lists every src caller passing a non-zero table (engine_generation scratch boots, feed_readout pilot), and nothing else.
- **R-F5-NP** not pytest-only: the same subprocess with no PYTEST env on a `home_port` scratch home binds, admits one unit, and `actor.feed` holds that unit's non-zero law column. A static red: `PYTEST_CURRENT_TEST` no longer appears in bind_engine.
- **R-F5-LAW** a hand-edited entry, a missing law block, a wrong sign at ordinal o, or a different pool fingerprint → each refused by name at bind. Restart rebuilds identical columns.
- **R-F5-CARRY** non-vacuous carry on the non-pytest path: two problems on one port scratch home. P1 admits U, unscoped and firing on P2 texts. P2's posed features differ from the same read with U's column zeroed, on at least one P2 text. The paired zero-column arm reads identical features (the F5 null).
- **R-F5-P4b-1** a non-zero column whose unit fires on a solved actor's texts → GATE10_HELD_SILENCE.
- **R-F5-P4b-2** mutant: silence stubbed to empty → step 3 refuses (lost items or held_out moved). At zero columns the same mutant must **not** refuse. This shows step 3 was vacuous before and now bites.
- **R-F5-P4b-3** mutant `scoped_feed` (keep all columns) with non-zero scoped columns → G9_SCOPE_LEAK.
- **R-F5-P4b-4** end-to-end: 3 problems, non-zero columns. Every solved actor's held_out.v1 is exact before and after each later admit, and after restart.
- **R-F5-EXAM** on an exam copy, after a served admit, the receipt marks the other actors' reads `not_retention`.

## 5. Labels for G10 rows

- "feed columns non-zero by join_law_ordinal.v1 (pre-data, fixed at bind, binding sha <sha>; scratch/instrument/exam-copy home; not data-chosen)"
- "feed columns zero (F5 null arm)", reported beside every carry figure
- Earlier N39/N40 rows: "units fire; read with zero feed weight (PROJECTIONS_TEST_ONLY, before <commit>)". No carry claim.
- No row may say "witness column" until (a) is designed and built.

## 6. Verdicts

- **A: BUILD WITH CONDITIONS.** Conditions: route (c) only, with law recompute at bind; the live bind refusal plus the boot refusal; the P4b-2 zero/non-zero contrast; the exam-copy label; the zero-column arm beside every carry figure.
- **B: BUILD WITH CONDITIONS.** Conditions: the sign-by-ordinal check at pose_taught (not at admit); the ordinal-keyed law (no unit-id key); the FEED pilot revived or relabelled; the test_r_projections_test_only red re-dated, not deleted.
- **Joint recommendation: BUILD route (c) WITH CONDITIONS. Route (a) waits for its own licence design.** Under Luan's Dec 11 rule this proceeds on scratch homes and is reported after. The live home stays out of scope.
