# Unit-source row: re-cut growth driver INTENTS r0 (2026-12-07, PRE-DATA, TEXT ONLY)

**Status.** Draft r0 for A+B through the coordinator. Nothing is built for this driver yet. No seed is
claimed. It follows A+B's GO at 12:10Z: pick i.S1C0 accepted (8d578a1e), conditions measured (484f33f2),
pick stands. Parents:
- part 1 design (g3-unit-source-row-DESIGN-1207.md r1 sec 13): the source;
- part 2 design (g3-unit-output-path-DESIGN-1207.md r1 sec 11): a2 owner-scoped feed and THE src column
  producer;
- exact certificate design (g3-exact-posed-certificate-DESIGN-1207.md secs 7-10).

## 1. The question

On a problem the existing reader cannot solve within the band (i.S1C0: licensed CAPACITY_IN_BAND, 14/14
re-tests), does growing selective units through the certified source make it **SOLVED-HELD at the D1 floor
under the band**, without moving any solved problem's held answers? Does it do this more often than a SHAM
source and than no growth at all?

## 2. Fixture (fixed by the pick; nothing chosen after data)

- **P = i.S1C0.** Brain seed 0 for the dev smoke. Each judged seed is the problem seed and also seeds the
  draws.
- **Reader marked.** reader_teach label_margin_v1, m_r = D1, teach_cap = teach_cap_for(P) (400 epochs),
  reader_band ratchet_v1 at canonical w_max (4.0). This is the same bind that 484f33f2 measured as NOT SOLVED.
- **Arm RSTDP_D,** the pick's check 3 arm.
- **Solved set (held):** the forced driver's solved actors (ii.xor planted as in 6.4 with the indicator
  drives; ii.twin real; c1d). Their held_out.v1 records are read before and after, compared exactly under one
  platform key.
- **Feed:** a2 owner-scoped (part 2 sec 11). A grown unit's column comes from THE src producer (witness
  sensitivity, L 8, f0 0.5, "chosen, not derived"). The silent seed bind unit stays in place and is named.

## 3. Arms (same seeds, same caps, same schedule)

| arm | source | what it isolates |
|---|---|---|
| **GROWTH** | the certified source: witness target, one-item detectors (part 1 r1, Q6 one-item first), licence = c1-style exact certificate | the row's claim |
| **SHAM** | today's random-feedback form on the residual (part 1 13.7), same caps, same negatives, same column producer | targeting vs any added unit |
| **BARE** (B 3) | no growth: same reader, same teach schedule, same cap | whether teaching alone gets there |

- **Caps (part 1 13.x):** at most |S| admissions and 4|S| draws per problem. A refused draw spends its id and
  ordinal.
- **Licence:** no draw without the licence. An UNRESOLVED or UNRESOLVED-SENSITIVE certificate means "no draw
  licensed", recorded with the reason.
- **Over budget:** the certificate's 600 s budget is unchanged. An over-budget read is counted apart.

## 4. Schedule (pre-written)

1. Bind the solved set, then P. Read the held_out records (before).
2. Loop until P is SOLVED-HELD, or until the teach cap (400 epochs) or the draw cap stops it:
   - teach one epoch;
   - every **checkpoint** (proposed: every 25 epochs; Q2) with P not solved, read P's certificate;
   - if it is licensed CAPACITY, draw under the arm (GROWTH or SHAM) and offer through the shared-admit door;
   - BARE never draws.
3. **Judge** at the stop: P's tier is SOLVED-HELD / SOLVED-THIN / NOT SOLVED, by PR 23's tier rule (every
   lead >= D1 at the judge read and all right after 40 held epochs, when the cap allows them).
4. Read the solved set's held_out records (after) and compare exactly.

## 5. Readings (pre-written; no relabel after data)

- **Primary, per arm:** the number of seeds where P ends SOLVED-HELD **and** the solved set's held_out
  records are unchanged. Growth success is SOLVED-HELD at D1 under the band (A 2 + B 2). A full read alone
  never counts. Transient all-right epochs are reported beside, not counted.
- **GROWTH claim:** GROWTH SOLVED-HELD on at least 6 of 8 seeds, AND above both SHAM and BARE on the same
  seeds. "6 of 8" is proposed and "chosen, not derived" (Q3).
- **Beside, every arm:**
  - units admitted and refused, with the refusal kind (silence / retention items / retention held_out /
    licence / budget);
  - firing-set vs latency-only lift on each admitted unit;
  - jitter cases (enumerated if |S| <= 6);
  - the certificate kind at each checkpoint;
  - min lead per epoch and max |w| per epoch (must stay <= 4.0);
  - band clips;
  - for BARE, the epoch-200 reading.
- **Faults (any one voids that run, recorded):**
  - any solved actor's held_out record moves;
  - max |w| > w_max on P's reader;
  - a draw without a licence;
  - a unit admitted with a non-zero column outside its owner's scope.
- **Labels:** "selective growth on one fixture (i.S1C0), fixture width, dev brain seed 0 binds". Not
  "combines and remembers"; that is still owed by retention (a) on the port.

## 6. Seeds

8 judged seeds per arm, paired (the same 8 for GROWTH, SHAM and BARE): 24 runs. **The held block 50174-50181
stays held** (A+B 11:12Z). It is reserved for the unchanged d9c99be1 re-run, and this is a different driver.
**Proposed:** fresh block 50190-50197, claimed only after A+B confirm these intents and the build shas.
Before claiming, check the board line (Luan's SEEDS.md is reached through the coordinator) and scan the repo
for any use of those numbers.

## 7. Build that must land first (shas to A+B before any run)

1. Part 1 source (reds f33ad00a): source_licensed, witness_target, selective_w0, trace_train(target=),
   judged_lift, jitter, caps, SelectiveDraw, source_arm_spec, SHAM.
2. Part 2 output path (reds 052ce399): scope_of / scoped_feed / replay_scopes / grant refusals, the scope
   tripwire, COLUMN_RULE + column_from_sensitivity, y_source, birth-row column fields, sham_column.
3. This driver: new file tests/unit_source_recut.py. It reuses alpha_retention_port helpers, crash-safe
   jsonl per run, a dev smoke on brain seed 0, and its own reds (bare never draws; caps; licence gate; fault
   list).

## 8. Questions for A+B

- **Q1 (arms):** GROWTH / SHAM / BARE as in 3, paired on the same seeds. Is a fourth arm wanted (GROWTH with
  the column zeroed, which isolates the output path)? Recommended: no, as part 2's sham_column red covers it.
- **Q2 (checkpoint):** a certificate every 25 epochs. Each one costs about 65 s at this size, so 16
  checkpoints cost about 17 min per run, and 24 runs come to about 7 h on 4 cores. Alternatives: every 50
  (about 3.5 h), or only after the reader plateaus (min lead not up in 25 epochs).
- **Q3 (bar):** 6 of 8 SOLVED-HELD and above both controls. Or report counts only and make no claim at n = 8?
- **Q4 (seeds):** fresh 50190-50197 (recommended), or a dated amendment to reassign the held block.
