# F5 feed gain, join_law_ordinal.v2 (design r0, 2026-12-15)

Owner: G3 (PR 102, branch claude/g3-lmn-on-pr89). Asked by the coordinator (22:25Z), put ahead of the co-budget design
because carry between problems is what Luan's goal turns on and G10's cap4d read and the grid select / grow-if-needed /
keep loop need it. Constraint in force (Luan, 21:58Z): "Do not train the brain for the benchmark but rather refine a
solution using the engine to help it solve problems dynamically". So the gain comes from pool parameters, and it is
confirmed only on held-out fixtures, never on a scored problem. PRE-DATA: nothing here is built or run.

**For the owner:** The feed columns we just built are real but too weak: a grown unit's column moves its pool lines by
about a fifth of one synapse, so the reader never notices it, and carry stays at zero. We propose making a grown unit's
column, at full strength, worth one firing threshold. That number is read off the pool's own wiring and threshold,
not tuned on any test. It is then checked once on problems that no scored run uses.

**Disclosure (lens A will ask).** The build (fb7729c1d, F5-NULL-CARRY) saw one fixture, ii.xor -> ii.twin at
BRAIN_SEED: x1 equal, x10 moves the features. The value derived below (x8) sits near that. It was derived from pool
parameters, not chosen from the fixture, but the author knew x10 moved it. That fixture and seed are therefore
excluded from the confirmation (sec 4).

## 1. Why v1 is null (measured, fb7729c1d)

- The brain's reservoir (KernelLsmPool, `make_reservoir`) has k 8, w 0.25, lambda 0.9, g 4, T_in 1, threshold
  THR 1.0, and reset 0. It has form "carried": one tick per turn, with the membrane carried across the turns of an
  episode.
- External drive enters as g * u (recurrent_pool.py `step`). The posed read adds `feed = col . phi` to W_in x
  (`percept_fed`).
- v1 (the B2 law) draws an entry as sign * U(0, w) / g on about 2/(N+1) of the sign-matching pool entries. So g * entry
  is one recurrent synaptic event, 0.125 on average: an eighth of THR, since the fan-in sums k * E|w| = 1.
- With phi about 0.2 for a unit firing on the reader's texts, one hit adds about 0.025 per tick. That is a fortieth of
  a threshold, so no pool spike flips and the features are byte-identical.

## 2. The rule (proposed): join_law_ordinal.v2, "a hit at full PSP is one threshold"

1. **Same draw, rescaled.** v2's column is exactly v1's column times kappa. It uses the same coins, the same hit
   lines and the same signs (the stream keys, `ordinal_unit_key` and `ordinal_sign` are unchanged), with
   **kappa = 2 * THR / w**.
   - Then g * entry = U(0, 2 * THR) * sign, so a mean hit at phi = 1 delivers exactly THR.
   - Equivalently, a hit at full PSP equals the pool's whole fan-in: k events of mean w/2 against THR = 1 is
     k * w / 2 = 1, the same number.
   - For this pool kappa = 8.
   - Every input is a pool constant (`THR`, `config["w"]`); no data enters.
2. **The block names it.** The law block gains `"gain": {"rule": "threshold_per_hit", "kappa": 8.0}` and
   `"name": "join_law_ordinal.v2"`. Bind recomputes kappa from the pool (FEED_LAW_GAIN if it differs) and then every
   entry, as today. v1 stays bindable (its null is a pinned finding); G10 cites v2 only.
3. **Saturation report (not a refusal).** At admission the bound admit records the largest per-line sum over its
   new columns, `max_line_drive`, in THR units at phi = 1. Lines above 1 are counted (`lines_over_thr`). The figures
   are report-only: a cap would be a second free knob.
4. **Live home:** unchanged. FEED_COLUMN_LIVE refuses v2 at bind, at the door and at boot.

## 3. P4b: what moves when feed can reach a reader (A, to confirm)

- Gate 10 judges firing, not columns, so it is unchanged.
- Step 3 (held items + exact held_out.v1) should now BITE at the law's own amplitude: a loud unscoped unit next to a
  solved reader whose feed moves that reader's features is refused (held_out moved).
- Expected and wanted: more `admit_shared_refused_drive_only` refusals on unscoped shared populations. O4 scopes are
  the route for growth beside solved problems. G10 reports the counters.
- `scoped_feed` + G9_SCOPE_LEAK: unchanged; they bite at any amplitude.
- The O4 "xor untouched" and P4b-4 "held_out exact" reds become non-vacuous at v2. They are re-run at v2, and their
  docstrings are dated.

## 4. Confirmation (pre-registered here, run once, before any G10 use; never on a scored problem)

- **Fixtures (held out from the gain):** ordered pairs of registered taught problems that are NOT ii.xor -> ii.twin
  and that no G10/exam scored set uses: i.S0C0 -> i.S1C0, i.S1C0 -> i.S0C0, c1d -> ii.twin, ii.twin -> c1d. The
  first problem grows UNSCOPED on law columns on a scratch port home (pytest-free path). The second is bound and
  unsolved, as in R-F5-CARRY.
- **Seeds:** 8 fresh dev seeds per pair from G3's SEED_BLOCK. The block is claimed on the board by the coordinator
  before any run. BRAIN_SEED is excluded.
- **Arms per seed:** v1, v2 and zero columns, on the same births (columns swapped at read time, as in the pinned
  finding red).
- **Read:** does the second problem's posed feature vector differ from the zero arm on at least one taught episode?
  Also record the mean count of differing lines and `max_line_drive`.
- **PASS (v2 adopted for G10 use):** v2 differs from zero on at least 6 of 8 seeds in every pair; v1 stays equal to
  zero (the null is reproduced, so the instrument is not broken); and the P4b-2 contrast holds at v2's own amplitude
  on the door fixture (step 3 refuses; at zero it admits).
- **FAIL:** v2 is not adopted. No other kappa is tried on these seeds; a new value needs a new dated design (no
  tuning loop).
- What a pass claims: "a grown unit's column reaches an unsolved reader's features at v2". It is NOT a benefit claim:
  carry helping a solve is G10's to measure, with the zero arm beside it.

## 5. Reds (intents before the build)

- V1: v2 = v1 x kappa entrywise (same zeros, same signs); kappa = 2 * THR / w = 8 on the brain pool.
- V2: a block with a wrong kappa or rule is refused (FEED_LAW_GAIN). A v2 table with a v1 block, or the reverse, is
  refused (FEED_LAW_MISMATCH).
- V3: the finding pin, extended: on BRAIN_SEED ii.xor -> ii.twin, v1 is equal to zero and v2 differs. This is a
  report red, not the confirmation.
- V4: P4b-2 at v2's own amplitude: the step-3 mutant refuses (no xfail), and a zero column admits.
- V5: the O4 R-O4-4 / R-O4-6 and P4b-4 reds re-run at v2 (held_out exact after scoped growth beside solved xor).
- V6: `max_line_drive` / `lines_over_thr` are on the admit's report row and are never read by any decision.
- V7: the live fence is unchanged for v2 (bind, door, boot).

## 6. Questions for the lenses

- Q1 kappa from "mean hit at full PSP = THR" (recommended), vs "max hit = THR" (kappa = THR/w = 4), vs phi_ref < 1.
  The last needs a reference latency, which is a fixture property.
- Q2 Saturation is report-only (recommended) vs a per-line cap. A cap is a second knob; a report keeps it visible.
- Q3 The confirmation fixtures, the 6-of-8 bar and 8 seeds per pair. Is "features differ" the right non-vacuity
  read, or should it be a held read (answers or drives) moving?
- Q4 Does v2 change anything G10 must pre-register (the zero arm beside every figure; drive_only counters; the
  label "feed columns by join_law_ordinal.v2, kappa 8 from pool THR and w")?

## 7. r1: HELD (lenses A and B, 2026-12-15; A DO NOT BUILD r0, B BUILD WITH CONDITIONS for the law, DO NOT RUN sec 4)

- **The premise is fixture-scoped (B, probe).** v1 already moves the unsolved reader's features on c1d -> ii.twin and
  ii.twin -> c1d (seeds 9001 and 9002, which the probe used; they must be left out of any block). So sec 1's "v1 is null"
  holds for ii.xor -> ii.twin at BRAIN_SEED only, and sec 4's PASS clause "v1 stays equal to zero" would fail by
  construction. The F5 record carries the dated correction (sec 7.1).
- **kappa is a post-hoc pick from a menu (A).** Pool-derived rules span 0.8, the steady-state membrane
  2THR(1-lambda)/w, up to 8. 2THR/w was chosen knowing x10 moved the seen fixture. Any gain must say so, and its
  claim must rest on held-out confirmation, not on the derivation.
- **The fixtures are not held out (A, B).**
  - The posed path accepts only ii.xor, ii.twin and c1d (growth_loop CANONICAL_PROBLEMS), so the i.* pairs cannot
    be built.
  - i.S0C0, i.S1C0 and ii.twin are in g10_stage0 KEEP; c1d is G10-alpha's Q.
- **Folds owed by any r2 (if a gain is still wanted):**
  - per-seed brains (the factory seed is the brain seed);
  - planting declared;
  - a zero-births seed counted as a refusal;
  - per-arm end-to-end growth, or a narrowed "v2 columns on fixed births" claim;
  - phi reported per seed;
  - overshoot reports (lines changed, changed answers);
  - V8 sequential admits against the original solve record;
  - V9 the grower's own held_out under its own v2 columns;
  - a PURE_LIF spec check (FEED_LAW_GAIN otherwise);
  - per-name law key sets;
  - max_line_drive in a session-only report (the admit row's key set is exact).
- **Next (recommended, not yet asked of the lenses):** a pre-registered v1 REACH read on the legal fixtures before
  any gain. Count lines differing vs the zero arm, held answers moved, and phi per seed, with the zero arm beside
  each figure, on fresh brain seeds the coordinator claims. A gain is designed only if reach at v1 proves rare.

**Dated line 2026-12-21 (reviewer B).** The v1 reach read (f5-v1-reach-read-1215/, UNSIZED: fixed n = 8, no power
before the read) closed this design: its outcome "v1 reach not rare" means no gain is designed. Sec 4 never ran and will
not run under this text; unless revived by 2026-12-31 this file is retired as "withdrawn, never run".

**Dated line 2026-12-23 (reviewers A and B): WITHDRAWN, NEVER RUN.** Nobody revived this design. Section 4 never ran and
no seed was read under it. Its successor is the growth confirmation's own feed design (feed law v3, x 8 at equal strength,
2026-12-23), which stands on its own fresh-seed run. It reuses this file's gain formula and review conditions, and no reading from it.
