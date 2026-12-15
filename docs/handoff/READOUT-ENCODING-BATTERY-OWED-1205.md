# Battery owed: readout encoding row (claude/project-thread-6ycc2d)

Owner 2026-12-05 08:18Z: "Run as much as possible, leave all testing for later". Draft branch, UNCERTIFIED, not to
merge. Base: landing branch claude/project-thread-1sesx2 at fae307ec (PR 18).

| part | commit | ran at build | owed |
|---|---|---|---|
| design note r0, docs only (docs/handoff/readout-encoding/READOUT-ENCODING-DESIGN-DRAFT-1205.md) | 023515d0 | ASCII check only; no gate was run (no test runtime installed in this cloud session) | doc gates: doc_budget_gate, citation_guard, doc_command_guard --assert, sample_size_gate --assert, null_scale_gate --assert, policy_manifest; then the full battery with the landing branch |
| note r1 (reviewers' joint decision folded, owed row 9.3) and the contest text draft c0, docs only | e0e10e1c, this commit | ASCII check only | same doc gates; full battery |
| contest text draft c1 (second-round rulings folded), docs only | this commit | ASCII check only | same doc gates; full battery |
| contest text c2 and the freeze (seed ranges, row id T131), docs only | 40256785, 91bf5b8b | ASCII check only | same doc gates; full battery |
| build: readout/event_code.py (EventCodeLearner), instruments/readout_contest.py (the contest runner), tests/test_event_code.py, REGIONS + run_selfchecks + dormancy EXEMPT rows, tasks.md T131, move-gate pin 344 -> 346 | this commit | tests/test_event_code.py (5 pass); test_dormancy_expiry, test_dormancy_phantom_exempt, test_g8_move_gate, test_run_selfchecks_tools_stage, test_method_dormancy_keys, test_selfchecks, test_import_direction, test_native_ratchet (all pass); both modules' bare self-checks; dormancy_gate, gradient_claim_gate --assert, p4c_ratchet --assert, method_dormancy_gate, import_manifest, doc_command_guard --assert (all OK); ruff check + format; smoke on fixture seed 7300 (exit 0, 20 s, no number read) | full battery with the landing branch; coverage of the two new modules inside the full suite |
| build review folded: errata file (E1 path, E2 T7 (b) on the drive), T0 gates every arm, ceiling VOID at any width, refused counts, VOID reasons, runner hash in each seed file | this commit | tests/test_event_code.py (5 pass, with planted dead-red, 1,024 ceiling, T7 (b) fail and T0 cases); both self-checks; dormancy, gradient_claim --assert, p4c --assert OK; ruff; smoke on 7300 exit 0 | full battery |
| contest result (seed files, reading, note) and the T4 re-cut text draft r0, docs and data only | aa4640af, this commit | ASCII check; sample_size_gate (only the base's red) | doc gates; full battery |
| T4 re-cut text draft r1 (form X as ruled by C and D), docs only | this commit | ASCII check | doc gates; full battery |
| T4 re-cut freeze (seeds 48689-48712) and the runner's t4 mode (pd_p1_acc, part_d_read, line_rates, t4_seed, t4_reading) | 30861380, this commit | tests/test_event_code.py (6 pass: planted fail, uncounted seed, 2 and 3 VOID seeds, 9 counted cells, changed reader refused, planted loss named); self-check; t4smoke on 7300 exit 0; dormancy, gradient_claim --assert, p4c --assert OK; ruff | full battery |
| T4 fold before any seed: attempt marker + crashed VOID, live-cell floor (E3), runner hash checked against the pin line | this commit | tests/test_event_code.py (7 pass, incl. 11 counted / 2 VOID = 9 live, two crashed seeds, planted crash refuses a rerun); t4smoke exit 0; dormancy, gradient_claim, p4c, ruff OK | full battery |
| T4 re-cut result (24 seed files, reading, note) and two dated errata lines, docs and data only | a30ecfe7, this commit | ASCII check | doc gates; full battery |
| confirmatory pre-registration draft p0, docs only | this commit | ASCII check; sample_size_gate (only the base's red) | doc gates; full battery |
| confirmatory pre-registration draft p1 (round 1 folded), docs only | this commit | ASCII check | doc gates; full battery |
| confirmatory pre-freeze folds, ratio diagnostic rows (t131-ratio/, exposed seeds), freeze (b34a8360), runner conf modes (conf_part_d, conf_seed, conf_reading, conf_main, _t_quantile) | ce4acb82..this commit | tests/test_event_code.py (9 pass: claim pass, planted loss on one problem, shuffled VOID, 16 vs 17 crashes, wrong pin, changed reader, planted crash refuses rerun, cells run); confsmoke exit 0; dormancy, gradient_claim, p4c, ruff OK; native_ratchet unchanged from the build | full battery |
| look on exposed seeds (fixes c5b1a25e, table 759f28e5) and the confirmatory result (320 seed files, reading, note) | c5b1a25e..this commit | ASCII check | doc gates; full battery |
| signed sentence + teeth counts in the confirmatory note; ladder sizing draft d0; ladder dev pilot modes (ladder_data, ladder_cell, ladder_pilot_seed, ladder_pilot_read, ladder_main; exposed seeds only) | 66a19e93..this commit | tests/test_event_code.py (10 pass, new: nested B equals deep copies, pilot refuses a fresh seed); laddersmoke exit 0; dormancy, gradient_claim, ruff OK | full battery |
| ladder draft section 7 (C+D conditions, pre-data); pilot rows carry reader sha, written with mode x; pilot read prints floor/teeth/B-learned inputs | 3cfb406f..this commit | tests/test_event_code.py (10 pass); laddersmoke exit 0; ruff OK | full battery |
| ladder dev pilot rows (3 exposed seeds; floor rule fired, pilot stopped) + note | a68b9b8d..this commit | ASCII check | doc gates; full battery |
| ladder amendment 1 draft (section 8; E.S1-own-drop bar, conflict teeth twin, B learned, R report on first 24); conflict twin in ladder_data/ladder_cell, per-item losses, B accuracy per length; pilot = E.S1 plain + twin | 170da4a9..this commit | tests/test_event_code.py (10 pass, ladder test extended to the twin); smoke seed 7300 full schedule at 256 and 2,048; ruff OK | full battery |
| ladder E.S1-only pilot rows (34 exposed seeds) + read; dated sizing line section 9 (n = 244) | c0c3b583..this commit | ASCII check | doc gates; full battery |
| ladder block runner (ladder_seed, ladder_reading, ladder_one, ladder_drive, ladder_run_main; seeds from errata LADDER-SEEDS), pin 037ea98e, C+D sentences in the reader | eeb5415d..this commit | tests/test_event_code.py (11 pass, new: ladder reading pass / no teeth / B not learned / planted loss / 12 vs 13 crashes / wrong pin, crash + cut-off attempts); real-pool smoke of ladder_seed at 256; ruff OK; driver not exercised end to end | full battery |
| ladder build folds (second cut-off = crash, B<0.90 seed count + bar without them, child home removed), errata dated lines, new pin a30e23fe | 70f42226..this commit | tests/test_event_code.py (11 pass, ladder test extended); ruff OK | full battery |
| ladder block result (244 seed files + markers, reading, piece logs, note) | fca738ff..this commit | ASCII check | doc gates; full battery |
| tail row: freeze, part A criteria + dev script, part B seed line, part B runner (tail_seed, tail_reading, clopper_pearson_upper, tail_run_main; ladder_one/ladder_drive take kind), pin 4de81a48 | b7431cb5..this commit | tests/test_event_code.py (12 pass, new: Clopper-Pearson 12/13 of 400, pass / fail / no teeth / B not learned / VOID, report rung, candidate refusal); ruff OK | full battery |
| tail part A controls, dose read, R dose read (dev, spent seeds; rows + reads), 65,536 timing lines, live-path R owed row, fix design d0 | 4de81a48..this commit | ASCII check; dev script smoke on 7300 | doc gates; full battery |
| tail fix dev (950 rows at 2,048, F2 at 16,384 subset), dated lines d0-1 to d0-5, dev blocks 49968 and 50050 (rows, reads, notes), Fa/Fb/Fk/twin/held-out modes in the dev script | c5268f26..3e92fb03 | dev script smokes on 7300; reads checked against row counts | doc gates; full battery; the dev script is a .txt (P4c: no .py under docs), never imported |
| growth row g0, g1, g1-1 (Grow mixin, stand-ins a/b/s, width + taught asserts, stable-code red grow_red.py.txt), run kit for Luan's machine (t131-run-kit/), block read script (candidate list, d0-5 fields, g1 pairing rule) | 0b4587d8..this commit | grow_red.py.txt passes (stable, mutation found, width and no-taught asserts fire, selected lines meet the margin); kit sha256 checked on the machine; read script smoke-run on incomplete subsets only (no cell read) | doc gates; full battery |

## Reds seen at the build, and whose they are

- native_ratchet: `numpy 88 > 87` and `union 110 > 109` are this build's (the runner's ridge ceiling reader solves with numpy).
  Logged as expected under the Dec 2 ruling that the numpy ratchet is retired (local e16e6fbe, not composed here).
  `readout:numpy`, `readout:torch`, `readout:zlib`, `readout:union` are red on the base without this build.
- sample_size_gate: one red on specs/022-unified-brain-arc/evidence/WAKE-STORE-ROTATION-READERS-1205.md, on the base, not this row's.

## Owed lines that travel with the row

- Carrier behaviour probe (owner: the steps 6-8 thread). The carrier's probe builds its twin at 256 lines on today's reader, so a
  widened or event-code reader needs its own probe twin and its own probe vectors before any carrier is saved under it. Until then
  such a save goes UNBOUND and a restore raises G9_PROBE_RAISED. EventCodeLearner.state_dict / load_state_dict raise
  NotImplementedError, so no carrier can be saved under the event code from this build.
- Text and chat readers' silent-line padding (note 9.3): owner G2's author, expiry 2026-12-31.
- Dormancy expiry, dated 2026-12-31 (row T131): the EXEMPT rows of event_code and readout_contest carry the date in their
  reason text, not in the mechanised field. On that date each is adopted through its own reading, kept as the row's benchmark
  instrument, or deleted.
- Dormancy expiry (reviewer D, 2026-12-05 20:10Z): EventCodeLearner stays off every live path. Its dated dormancy rows
  (event_code, readout_contest) expire 2026-12-31: either the confirmatory read (T131-CONFIRMATORY-PREREG-DRAFT-1205.md)
  runs before then, or the expiry is renewed by a dated line with the reviewers' confirm.
- Owed, report-only (reviewers C and D, 2026-12-05): the cause of PD-P1's shuffled controls reading below chance in
  the look on 34 exposed seeds (E.S1 0.234, R 0.289, chance 0.333); suspects: online order, words shared across class
  texts. Not a hold on anything.
- Owed before any live use: the width ladder (T131-CONFIRMATORY-PREREG-DRAFT-1205.md section 5), with its dated sizing
  line from the confirmatory SDs and its own board block.
- Owed before adoption or any use past fixture sizes: an O(F) deposit (today's goes through RSTDPNeuron.reward, one pass over
  all n lines). Until then "cost follows spikes" is shown for the READ only; it is NOT shown for learning.
- Owed before adoption (reviewer D): the subclass's deposit and read drop five things the base class does: the effect
  boundary check, the posed actor's per-neuron teaching mask, the stack, the neuromodulator, and the chat grown-drive
  term. The reader must refuse by name when any of them is set.
- Low (reviewer C): E's T6 multiply counter is set by the reader itself, not counted independently.

## Build choices the frozen text does not fix (for the reviewers' build review)

1. Runner path. The text names docs/handoff/readout-encoding/contest_runs.py. A .py under docs/ raises the P4c ratchet (docs 17 > 16),
   so the runner is src/snn_data_lake/instruments/readout_contest.py, registered in REGIONS. Outputs still go to the docs folder.
2. Dormancy expiry is in the EXEMPT reason text (2026-12-31, row T131), not in the mechanised third field: tests/test_dormancy_expiry.py
   pins exactly one keyed row (feed_readout / T117a) and a second keyed row breaks eleven of its cases.
3. Bias line (arm Eb) starts at 0.0; its deposit is lr * d * kernel and is never divided by the active count.
4. A zero-spike percept under arm E (refused by the reader) is counted as a wrong read, and its teaching step is skipped.
5. A red that does not fire makes the seed VOID: T3 shuffled-label accuracy above 0.65, T4 shuffled cell solved, T7(b) flipped-sign
   red not firing. T7(b) is judged on the last epoch.
6. The deposit goes through RSTDPNeuron.reward (one pass over all n lines per deposit), so T6's multiply count is taken on the read,
   not on the deposit.
7. Bare `python -m snn_data_lake.instruments.readout_contest` is a self-check on synthetic masks (rng seed 8900, no pool, no contest seed).

## Carried conditions (dated)

- **2026-12-06 (gate 10 finding, PR 23 gate10-certificate-chat-learner-FINDING-1206.md, reviewer D's condition):** the
  carry (re-running the c1d / i.S0C1 eligibility screens under any adopted reader) must read the learner the posed path
  teaches (the actor's Part D learner), never CanonicalGrowthAdapter's diagnose, and no counted seed may rest on an
  adapter diagnosis until gate 10's fix lands. Checked from the code: no T131 reading so far (contest, T4 re-cut,
  confirmatory, ladder pilots) calls capacity_certificate.diagnose or the adapter. instruments/readout_contest.py builds
  its own learners through `make()` and teaches them on g5_part_d_cells episodes or fixture pools.
- **2026-12-06 (reviewers A+B, from G3's gate 10 design):** today's posed Part D reader (rank code, t_post = n,
  tau = 8) weights the most active lines by about e^-32, so its drive comes from late-ranked, mostly silent lines in
  index-tie order. This is the mechanism already in the design note (r0, section on the pool reader): a firing line's
  kernel is about 6e-13, and a silent line with j higher-index silent lines has kernel exp(-(1+j)/8). event.v1 removes
  it: every firing line has the one kernel exp(-1/8), and silent lines give no drive. Design question for the reader
  decision: a gate 10 certificate built on today's Part D code inherits this kernel, so under an adopted reader it must
  be rebuilt (the same rule as the carrier-probe twin).
- **2026-12-06 (C and D, on the ladder's tail flag): sixth pre-adoption item, "E.S1 per-seed loss tail row".** No first
  live use at any width until it is pre-registered and read: a per-seed bound fixed first, a mechanism read on the named
  losing seeds (spent seeds as dev), and the next rung up. Draft: docs/handoff/readout-encoding/T131-TAIL-ROW-PREREG-DRAFT-1206.md.
- **2026-12-06 (C and D, after the R dose read): owed row, "live-path R read".** R and any fixed E reader read side by
  side, lopsided label shares included, in the live readout configuration (t_post 6, chat inputs), run on a snapshot
  copy or a scratch home, never on the live brain or the real lake. Reason: on the fixture R collapses to the majority
  label on lopsided B (20 of 20 seeds at share 0.75; part A result, dated line 2 result), and the fixture cannot say
  whether the live path does the same. Expiry 2026-12-31 (read or renew by a dated line).
- **2026-12-06 (C, on the FkK64 build f6137e68): owed before any pin, not blocking dev.** The dedup set `Fk.seen` grows
  with every item ever taught, which breaks the store's O(labels) bound. Before a pin: key on the journal event id, or a
  fixed-size filter with its false-skip rate stated, or word the bound to exclude it. (D: if FkK64 fails the three-task
  bar, `threew`, task C on widened lines, becomes the key number; it is in the block's cells.)
- **2026-12-06 18:31Z:** Luan approved both dev block runs (50050-50069, d0-4 Fa re-read; 50070-50089, d0-5 FkK64), relayed
  by the coordinator with Luan's message attached.
- **2026-12-06 (C and D, block 50050-50069): owed by any replay reader design or adoption text.** (1) No-loss wording
  says "taught items" with held-out accuracy beside it (Fa: held-out A 1.0 -> 0.502). (2) A rule for how a deliberate
  re-teach of the same item replaces the stored one (Fa's stored answers fought a reversal, about 0.47 both ways).
- (2026-12-10, D) Fk store width: FkK64 `threew` crashed 20/20 (store keeps base-width items; planted widening not
  applied, 2,560 vs 2,816 dims), as Fa `threew` did. Fix (widen stored items with the cell) or refuse by name before any
  growth pairing that carries an Fk store. Does not block g1.
