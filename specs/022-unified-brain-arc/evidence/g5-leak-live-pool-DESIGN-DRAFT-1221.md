# G5 follow-up: leak mix on the brain's live pool, read by vrls r1 on the posed path (DESIGN DRAFT r0, 2026-12-21)

Status: draft for lenses A+B. Nothing is built and no seeds are claimed. Follows the fixture-pool result in
g5-d1-followups-DESIGN-1215.md section 22 (MET; PR 25 e6c4f10a, with doc folds to 4abaf2ff).

## 1. Question
Does the same leak point (a seeded random quarter of units at 0.99; every other unit at the pool's lam) let
T131's vrls r1 reader, on the posed path, read the i.S1C0 cue after 64 filler turns on the brain's own pool?
The pool must be built by make_reservoir and fed through the wake path, with joins. Carry is judged.

## 2. Order (A+B)
1. **vrls r1 lands first, flag off** (T131 thread: ONLINE-RIDGE-READ-R1-DESIGN-1221.md). This row cannot start
   before then.
2. **Per-unit decay build, flag off** (proposed owner: the Phase B kernel thread). Section 3 lists what this row
   needs from it.
3. **The row** (section 4): fresh block, one read.
4. **Switch-on is a separate, later decision**, not part of this row. It needs a fresh brain or a refit from the
   journal for every learner that reads the pool, a retention red, and a switch-off path built first.

## 3. What this row needs from the per-unit decay build
- **N1 kernel input.** KernelTick takes a per-unit decay vector as a real input, not a scalar override.
  - Today the constructor takes one scalar (`float(decay)`, kernel_tick.py:468-475), and `model.integrate(...,
    self.decay, ...)` passes it to every (partition, model) group (:550).
  - The vector is indexed per group (`decay[m]`).
  - It is valid with several partitions and several model groups. The fixture's array override was shape-safe
    only with one partition and one LIF group.
  - The range check (0, 1] applies to every entry.
- **N2 flag-off identity.** A red shows that with the flag off (no mask) every tick is byte-identical to today's
  scalar path, including the pinned pool CRCs, on 1 and more partitions and on several model groups.
- **N3 keyed mask.** The slow mask comes from a keyed rule on (seed, unit id), not from a draw over the whole
  pool. Joined units use the same rule. The mask, its rule id and the slow decay value go into the reservoir
  record (`_reservoir_binding`, brain.py:191-207). A record written with no mask keeps its exact bytes.
- **N4 restart.** A red shows that kill and restart, including after a join, equal a live twin bit for bit
  (v, spikes, decay vector).
- **N5 read access.** The posed path can read the decay vector, so a row can check the realized slow count
  against the keyed rule (the equality check of 21.3).

## 4. The row (to be pre-registered after N1-N5 and vrls r1 land)
- **Pool.** The brain's own pool from make_reservoir, fed through the wake path with joins. The point is
  0.25 / 0.99, with no re-tuning.
- **Reader.** vrls r1 is the only judged reader. It reads float v at the probe, before reset_carriers, online
  in stream order, with lambda 1 (no forgetting).
- **Cells.** i.S1C0 at F=64 is judged; F=16 is the no-harm cell; i.S1C1 is report-only.
- **Modes.** Carry is judged (the live pool carries). neuter_carry is reported.
  - Open: should carry alone be judged, given that carry was the weaker mode on the block (0.949, 2 of 16 below
    0.90)?
- **Rules.** The 21.3 rules and order (VOID, NOT MET, UNINFORMATIVE, MET), with the 21.4 run binding (clean tree
  first, no resume, exit codes, pinned blobs, canary, redump).
  - The guards owed from lens A are added to read.py: every score finite, in [0, 1] and a multiple of 1/n_held;
    a duplicate row is VOID.
- **No-harm covers every reader of the pool.** That includes spike readers: the incumbent posed reader R, the
  E.S1 event reader and the learners that read the pool, at F=16 and on their own cells. A spike reader that
  loses more than its bar is NOT MET, even if vrls gains.
- **Block.** A fresh block, claimed through the coordinator, with size and power restated from the 21.3 sign
  table.
- **Scale line (report).** RLS P is O(N^2). The row states the pool width and the memory and time per update at
  that width.

## 5. Open questions for lenses A+B
1. Is carry alone the judged mode (above)?
2. The no-harm reader list: which learners count as reading the pool on today's main?
3. Should joins during the episode stream be fixed (a set count per seed) or left to the wake path as it is?

## 6. r1: lens B folds (dated 2026-12-21; read against main b4480db3). Where 6 and sections 1-5 differ, 6 wins.
**Mode.** Carry only. On main the posed path runs carry alone (OwnedPartDReader refuses other modes,
posed_problem.py:440), so neuter_carry is dropped from this row. It stays a fixture-only result (section 22 of the
follow-ups doc). The frozen carry bars are kept (slow >= 0.90, gain >= +0.10, sign rule), with no per-seed floor:
with 32 held probes, a seed whose true rate is 0.95 falls below 0.90 with p 0.074, so 2 of 16 below is noise. If
per-seed reliability is wanted, the pre-registration adds held probes per seed instead.
**No-harm reader list.** It is regenerated from the pinned census RESERVOIR_READ_SITES
(growth/feed_readout.py:950-1015) at freeze. On today's main the only live readers are the posed actors' readers
(posed_problem.pool_readers, :787-790), each an OwnedPartDReader in arm RSTDP_D or RSTDP_BRAIN. E.S1 is not on
main. No-harm = R in both arms on its own registered problems, with the base-minus-0.03 / 0.95 rule per arm.
**Joins.** The count is fixed and the same in both arms, and no join happens during the judged stream (main makes
no live joins, and R refuses joined lines, posed_problem.py:484). To cover a grown pool, the pre-registration
names a number of joins per seed made BEFORE the stream, through join_fed_unit with the coin off and the same
rows in both arms. Joined units take their slow bit from the same keyed rule (N3).
**Wake feed (B LOW).** With no joins, the wake feed changes nothing a reader sees: a posed read forks the pool,
resets the carriers and zeroes the count. The row states this. Its arms differ only in the decay vector.
**N6, N7 (with the kernel thread).** N6: the vector survives deepcopy and reset_carriers. N7: fail closed via
params() only when a mask exists.
**N8 (MEDIUM, mine): cells.** The posed registry has i.S1C0 with delay_turns 1 only (taught_problems.py:293-295),
and the reader refuses unregistered problems (posed_problem.py:416). Chosen: register the F=16 and F=64 cells
(delay_turns 16 and 64) in the posed registry as a reviewed build item, flag-free (a registry entry changes no
existing problem's bytes, with a red that existing entries are unchanged). Its owner is the posed-registry owner
(T131), or me if they agree. The alternative, running off the posed path, would not test the path this row is
about.
**ENV (B LOW).** ENV adds neuron_models, p_parts and threads, and read.py pins them. Slow counts are recomputed
from the keyed rule (N3) for the claimed block before the run and pinned in read.py, as in 21.3.
**Waiting:** lens A's read of r0; vrls r1 landing (flag off); N1-N8 built.
**Cells the row runs (exact list, for T131's registry build of N8).** Two cells, both i.S1C0:
- i.S1C0 at delay_turns 64 (judged);
- i.S1C0 at delay_turns 16 (no-harm for vrls).
i.S1C1 is dropped from this row: it was report-only on fixtures and says nothing either way, so it needs no
registry entry. R's no-harm cells are its own already-registered problems (census list at freeze).

## 7. r2: lens A folds merged with B (dated 2026-12-21). Where 7 differs from 1-6, 7 wins. Where A and B differed, the stricter rule is taken and flagged [STRICTER: A] or [STRICTER: B].

**7.1 Mode and dev look.**
- Carry is the only judged mode. neuter_carry is dropped (6).
- The 21.3 bars stay.
- **Dev look (A).** Before the freeze, one dev look runs on exposed seeds through the whole live build (planted
  joins, restart, posed path, every judged reader). It may only make the block bigger. It never lowers a bar.

**7.2 No-harm readers [STRICTER: A; B's census list is contained in it].** On main today nothing reads the pool
live. Every new posed bind on the live home is refused: _g9_trace_marker needs label_margin_v1 plus a reader
band (brain.py:8416-8424), then _g9_door refuses it (READER_RULE_DORMANT, :7697-7716). So the list names who
would read the pool once switched on.
- **JUDGED (part of MET):**
  - label_margin_v1 with reader_band ratchet_v1 and teach_cap. This is incumbent R, and the only form a new live
    bind can carry. It is judged in both arms RSTDP_D and RSTDP_BRAIN, as B's census list has it.
  - E.S1's codes, if reader_code is on main at the freeze sha.
  - vrls r1 at F=16.
  - Each judged reader is read on i.S1C0 F=16 and on its own landing record's cells (path + sha named at
    freeze), in the 21.3 bar form: slow >= min(0.95, base - 0.03).
  - Where a reader's dev base at F=16 is at chance, F=16 is report-only for it. This is stated before data.
  - The pre-registration states the chance of a false no-harm fail across the judged set, from the dev SDs.
- **REPORT-ONLY, with a dated owed line:** every other kind a bind can carry at the freeze sha (label_1a,
  label_1a_margin, cold_v1, pa1_band_v1, answer/port/composite actors, sleep install). Whichever switches on
  second, the mask or that kind, owes a no-harm read.
- **RED at the freeze sha:** the list covers READER_TEACH_GATED, OUT_RULES, READER_CODES, the vrls kind and the
  consolidate ops, and RESERVOIR_READ_SITES names no site that the prereg leaves out.

**7.3 Pool construction per seed [STRICTER: A; replaces 1's "fed through the wake path, with joins" and 6's joins
line].**
1. Build the pool with make_reservoir(seed).
2. Apply J planted joins by a pre-registered schedule through the brain's own join and record route (labelled
   "planted joins: <rule>"). A suggests that joined units make up at least a quarter of the pool, e.g. J = 256
   for N = 512.
3. Flush, kill and restart from the record. This runs N4 on the judged pool itself; a fingerprint mismatch
   after restart is VOID.
4. Bind every reader on the restarted pool.
5. Run the stream with no joins.
- Both arms take identical join rows (red).
- Joins during a stream wait for R2 widening.

**7.4 Reds and guards added.**
- Wake ticks before the fork leave the read byte-equal with the mask on.
- Each seed's posed item stream equals the fixture cell's (lh.py.txt's) byte for byte.
- teach_cap is set so it cannot cut the stream; a cap hit is VOID.

**7.5 Scale line.** The claim holds at width 256 + J only. RLS P costs 8N^2 bytes: 2 MiB at 512, 32 GiB at
65,536, about 8 TB at a million units. It also costs N^2 work per update and per replayed teach at boot. A
reader over a bounded set of lines would be its own row.

**7.6 Switch-on (later, separate).** Before switching on a lake with taught problems, re-read every solved
problem and refuse if any held read drops (P4b). The 2.4 conditions also hold.

**7.7 Kernel-side items** (for the kernel thread, in addition to N1-N7):
- the mask goes inside params() only when masked;
- a platform-stable, counter-based keyed rule, with a bit-table red;
- non-LIF groups take the decay vector.

**Waiting:** both lenses re-read r2. Then vrls r1 lands (flag off), with N8 on its branch. Then N1-N7 and 7.7.
Then the dev look (7.1), the block claim and the freeze.

## 8. r3: lens A's r2 read (dated 2026-12-21; B's r2 read pending). Where 8 differs from 1-7, 8 wins.

**8.1 No joins (A HIGH).** A posed learner is always PD_H = 256 wide (posed_problem.py:452). lines() refuses an
open learner on a pool of a different width (:519-528, G9_POOL_WIDTH_CHANGED; R2 held). vrls r1 (PR 149
ec14b6c4) and E.S1 are built the same way. So J > 0 would make every judged reader refuse. J = 0.

Per seed, all inside one job:
1. make_reservoir(seed) at born 256, with the mask;
2. flush, kill, and restart from the record (the fingerprint with the mask must match, else VOID);
3. bind every reader on the restarted pool;
4. run the stream.

The restart is a step inside each seed's job, so 21.4's no-resume rule (no skipped or re-run jobs within an OUT)
does not forbid it. The joined-unit parts of N3 and N4 stay as kernel-build reds.

A read on a grown pool waits for R2 (a widened learner), as its own row. Struck: "with joins" (section 1), the
joins line (section 6), "planted joins" (7.1 dev look), and 7.3 step 2 with its identical-join-rows red.

**8.2 Decay-reading models only (A MEDIUM, kernel build).** On main only LIF and ALIF read the kernel decay
(kernel_tick.py:358-362, alif_neuron.py:110-117). Izhikevich, AdEx, resonate-and-fire and SRM ignore it. So the
kernel refuses a mask that marks a unit whose model ignores decay, with one red per such model, and the slow
count covers decay-reading units only. This replaces 7.7's "non-LIF groups take the decay vector". This row's
pool is pure LIF.

**8.3 Scale line (A LOW; replaces 7.5).** The claim holds at N = 256 (born, no joins) only. With R2 held, vrls's
P matrix stays 256 x 256 float64 (0.5 MiB) whatever the pool size. The 8N^2 figures (2 MiB at 512, 32 GiB at
65,536, about 8 TB at a million units) move to the R2 row, citing the G11/T142 cannot-scale row.

**8.4 Dev-look sizing (A LOW), written before it runs.**
- Seeds: the next 8 exposed fixture seeds after the spent fixture blocks, claimed through the coordinator as a
  dev block. They are never judged.
- SD for sizing: the larger of the dev paired gain SD on carry and the fixture block's carry gain SD (section 22
  rows).
- Power target: 0.80 for the sign rule at a true positive share of 0.8, and for the carry slow-mean bar at the
  dev slow mean.
- n starts at 16 and only grows. If the dev look shows anything that would need a lower bar, the row goes back
  to the lenses; the bar is not lowered.

**8.5 neuter_carry:** dropped. A withdraws the report-only option; posed_problem.py:440 refuses other modes.

**Waiting:** B's r2 read (it will be folded as r4 if it differs). Then vrls r1 lands, flag off, with N8. Then the
kernel build (N1-N7, 7.7 as amended by 8.2). Then the dev look, the block claim and the freeze.

## 9. r4: lens B's r2 read (dated 2026-12-21; crossed with r3). Where 9 differs from 1-8, 9 wins.

**9.1 Carried to the kernel build and the later R2 grown-pool row (B MEDIUMs; they do not bind this row at J = 0).**
- **M1, join rows vs N7.** Once the vector is inside params(), each join row records the params fingerprint from
  its own dry apply, so "identical join rows" cannot hold across arms. The red is defined over the join keys
  without params (_RECORD_JOIN_KEYS, brain.py:419), and each arm's params is checked by its own dry apply.
  N7 adds: apply_join extends the decay vector on the one apply path, live and replay alike; otherwise record
  replay refuses every masked join.
- **M2, join route and what joins test.** On main the only route is the record route: draw_join with the coin
  off, dry apply, apply_join on the brain's reservoir, replayed by _replay_record_joins (brain.py:368-395). PR
  122's join site counts instead if it is on main at that row's freeze. With the coin off, no existing unit
  points at a joined unit (recurrent_pool.py:1409-1419). An open R refuses a wider pool; only a solved learner
  reads a wider pool, and only over the lines it was solved on (B's correction, r4.1). So joins test N3, N4 and
  vrls's extra lines, not grown dynamics. That row's dev look reports joined units' firing against born units'.

**9.2 Kernel-build reds added (B LOWs 1, 2, 6).**
- **Tie red.** For the same pool, mask and drive, the built vector gives the same v as lh.py.txt's override,
  byte for byte.
- **N6 is behavioural.** A fork plus reset_carriers gives the parent's v.
- **Receipts (in N2).** The build edits recurrent_pool.py, which is in the posed actors' source receipt. Saved
  actors refuse to restore (G9_CODE_CHANGED) unless the boot opts in and their behaviour probe reads equal
  (posed_problem.py:636-660). N2 adds that probe, flag off, on saved actors.
- **Model kinds.** A model kind takes the decay vector only with its own red. A kind without a red refuses a
  mask. This is compatible with 8.2: today that means LIF and ALIF only.

**9.3 Dev look, named before it runs (B LOW 3; replaces 8.4's seed line).**
- Seeds: exposed fixture seeds 261003-261010 (8 seeds, already spent for the fixture line, dev only, never
  judged). No new claim is needed.
- Enlargement rule: the judged block is the smallest n >= 16 that gives power >= 0.80 on the carry rules (sign
  rule at the dev positive share, slow-mean bar at the dev slow mean and SD) AND at most 0.10 chance of a false
  no-harm fail across the judged reader set, both computed from the dev SDs. SD = the larger of the dev SD and
  the fixture block's carry SD. n only grows.
- "At chance" for a reader at F=16 means its dev base mean is <= 0.60 (chance 0.50 + 0.10). Such a reader's F=16
  is report-only.

**9.4 Other LOWs.**
- **Coverage red (B 4).** READER_CODES and reader_code are not on main. The red reports an absent name as ABSENT
  and does not skip it.
- **teach_cap (B 5).** The row uses teach_cap_for (posed_problem.py:1482), the value a live bind must carry
  (brain.py:7709). A cap hit is VOID (7.4).
- **Switch-on (B 7).** A "drop" means any held item answered differently than at its solve stamp. Drops are
  expected wherever R solved something, so a refit from the journal is the realistic switch-on route.
- **N8 (B 8).** check_b11 loops over every registered problem (taught_problems.py:419). The N8 build adds a red
  that it still passes with the two new entries (passed to T131).

**Waiting:** one-line confirms of r4 from A and B. Then vrls r1 lands (flag off) with N8. Then the kernel build
(N1-N7, 7.7 as amended by 8.2 and 9.2). Then the dev look, the block claim and the freeze.

**9.5 r4.1 (lens B confirm folds, dated 2026-12-21).**
- The 9.1 M2 sentence on R is corrected in place.
- Dev seeds 261003-261010: the dated use note is SEEDS.md line 206 (written by the board keeper; block stays used
  up, no claim). Wording asked for: "2026-12-21: 261003-261010 reused
  as exposed dev-only seeds for the live-pool leak row's dev look (design g5-leak-live-pool-DESIGN-DRAFT-1221.md
  9.3); never judged, never cited as evidence."
- The leak point was chosen on these seeds. So the slow-mean power uses the smaller of their dev slow mean and
  the block's 0.949, and the dev look is never cited as evidence of the effect.

**9.6 r4.2: lens A confirm lows (dated 2026-12-21; A and B confirmed the design at 82496376).**
- **Source receipt.** _source_receipt (posed_problem.py:309-325) covers recurrent_pool.py but not kernel_tick.py
  (N1's change) or alif_neuron.py. So the kernel build adds both files to the receipt, and the 9.2 behaviour
  probe then fires for them. If the kernel thread declines, the design states that N2's flag-off red alone
  guards those files (a gap that predates this build).
- **Enlargement cap.** The maximum judged n is 40, named before the dev look. A dev look that needs more sends
  the row back to the lenses. For scale, the exact one-sided sign test at alpha 0.05 with power 0.80 needs
  n = 18 at a true gaining share of 0.80, 23 at 0.75, 37 at 0.70, and 102 at 0.625.
- **No-harm sizing for R and E.S1.** They have no fixture SD, so the plan uses the 80% upper bound of the 8-seed
  dev SD (1.353 x the estimate, 7 df). The 0.10 family target is computed at that bound, not at the estimate.
  For example, at a paired SD of 0.06 and n = 16, one reader's false-fail chance is 0.023 at the estimate and
  0.070 at the bound.
- **Fresh block.** It avoids all of 261003-261050.

**9.7 Kernel build facts (draft PR 150, head 1b11c95b; design docs/handoff/PER-UNIT-DECAY-DESIGN-1221.md; dated
2026-12-21).**
- **Receipt.** The kernel thread declined to add kernel_tick.py and alif_neuron.py to the posed _source_receipt.
  Adding them would make every saved actor on a real home refuse on a default boot, so it needs its own
  decision. Under the 9.6 fallback, N2's flag-off reds alone guard those two files. That gap predates this build.
- **Slow rule.** The live pool's slow set comes from SLOW_RULE: splitmix64 keyed on (recording seed, unit id),
  read via slow_unit_mask(recording_seed, n, frac) or pool.slow_mask. The fixture row's lh.py.txt drew
  default_rng(3000 + seed). These are different rules, so the live-pool row's slow units differ from the fixture
  row's, even at the same frac.
  - This row does not reuse the fixture row's per-seed slow sets or counts.
  - Its read script recomputes the expected slow counts from slow_unit_mask before the run (as in 21.3) and pins
    them.
  - The parity red in PR 150 (the built vector gives the same state as the lh.py override for the same mask)
    ties the mechanism, not the mask.

**9.8 Filler word (dated 2026-12-22).** PR 149 (9921315cb) re-drew the bucket-10 filler: "ash" became "auk"
(bucket 46, not a generator word), so the filler no longer shares bucket 10 with the cq cue "rum". The draws
are unchanged. The fixture row's copy on PR 25 still says "ash". It is spent and pinned, so it is not edited.

The 7.4 stream red changes to match: each seed's posed item stream must equal the fixture cell's stream with
"ash" mapped to "auk", byte for byte. PR 149 states that with 2.21's words put back the streams hash equal.

The fixture result therefore holds for "ash"; the live row reads "auk". This is a disclosed input difference
(one filler word, a different bucket), and the result note states it.

## 10. r5: the runner, written before any seed (dated 2026-12-24; for lenses A+B before the freeze)
Files: g5-d1-cg-1215/leak-live-pool-row/ (llp.py.txt runner, read.py.txt reading and sizing, run.sh.txt,
streams.py.txt, canary/). Written and checked on batch 6's head e294c524c (vrls r1, N8 and per-unit decay
together). Only the pool tests' own seed 3 was used. No dev seed and no block seed has been drawn, and the runner
refuses the block until its claim is written in. The rules of sections 7-9 are unchanged; this section records what
they left open.

**10.1 Path.** Each job is one reader configuration at one seed, both arms. Per arm:
- a child process boots the canonical Brain in a throwaway home, takes 50 wake percepts, flushes the reservoir and
  is SIGKILLed;
- the job boots a Brain on that home, and the restored pool must reproduce the recorded fingerprint;
- the reader binds, is taught through learn_part_d_episode and answers through read_held.

The mask enters through the brain's own make_reservoir and restore_reservoir, wrapped to pass slow_units.
VOID inside a job: a restart mismatch, a mask or decay vector that is not the keyed rule's, or a restarted pool
whose v on the first probe differs from a pool that had no wake ticks.

**10.2 Judged readers (15 configurations).**

| reader | i.S1C0 F=16 | own landing cells | source of the own cells |
|---|---|---|---|
| vrls r1 | 30 epochs | F=64, 30 epochs (the judged cell), plus its shuffled-label control | PR 149 |
| R, arms RSTDP_D and RSTDP_BRAIN | 30 epochs | ii.twin, 200 epochs | posed-reader-rule-DESIGN-1207.md, L1 |
| event.v1/raw | 30 epochs | ii.twin, 60 epochs | POSED-EVENT-READER-PREDATA-1215.md, bar 1 |
| event.v2/ticks2 and ticks4 | 30 epochs | ii.xor and ii.twin, 60 epochs | ORDER-CODE-PREDATA-1215.md, ORDER-CODE-K4-PREDATA-1215.md |

R's L2 (ii.xor) is left out: its prediction was NOT SOLVED. ticks2 was NOT RELEASED; it is kept because it is a
code a bind can carry.

**10.3 For A and B to rule.**
1. **R's two arms give identical rows** on seed 3: with label_margin_v1 the producer is never called (L1's own
   prediction). Both stay in, as 7.2 has it, so the false-fail sum counts R twice, which only makes n larger.
   Alternative: judge one arm and keep the other as an equality check.
2. **Grid readers are new since 7.2.** RESERVOIR_READ_SITES now names Brain.answer_grid_task, _grid_binding and
   rebind_grid_held (held readers fitted on a copy of the pool). Proposed: report-only with the dated owed line of
   7.2 (whichever switches on second, the mask or that reader, owes a no-harm read).
3. **Sizing is stricter than 9.3 in one place.** Joint carry power is a union bound over the slow-mean, gain and
   sign rules; 9.3 names the slow-mean and sign rules only.
4. **A different pool draw from the fixture row.** make_reservoir adds 1,000,003 to the brain seed, so the live
   pool at seed S is not the fixture pool at seed S. The dev look therefore exposes the item streams of
   261003-261010 again, on pools nobody has read.

**10.4 Checks run.**
- All 15 configurations ran on seed 3 (34-129 s each at 4 jobs at a time); their rows are the canary. Two repeats
  were byte-identical.
- streams.py.txt, run in PR 25's tree, gives the runner's stream hash on both filler cells ("ash" mapped to
  "auk", 9.8).
- Two plants VOID by name: a wrong slow decay in the check, and a pool changed after its build.
- read.py.txt --selftest: each verdict, each no-harm reader failing alone, the 7.1 and 21.3 guards, the run
  binding, and the 9.6 sizing example (0.023 and 0.070).
- The canary is mechanics only. One seed says nothing about the row's question.

**10.5 Waiting.** Batch 6 on main. Then the files go on a branch off main, the canary is repeated there, and the dev
look runs (120 jobs, about an hour at 3 jobs at a time). Then REPORT_ONLY, the block, slow counts, stream hashes and
pins are written in, and A+B read the freeze.

## 11. r5.1: lens B's read of section 10 (dated 2026-12-24; A's read pending). Where 11 differs from 10, 11 wins.
B said yes to the four points of 10.3. The dev look may run once batch 6 is on main and the canary repeats.

**11.1 Equality checks, not no-harm passes (B MEDIUM).** R_D.twin, R_B.twin and ev1.twin cannot fail: ii.twin is one
turn, those readers take one tick, and the pool starts reset, so the leak has nothing to act on. B measured equal
one-tick codes with and without the mask on all 2,000 reservoirs it drew outside every brain seed (two-tick codes
differ in 522 of 600, four-tick codes in all 600). So an arm difference in these three is VOID, and they never count
as no-harm. t2 and t4 on ii.xor and ii.twin stay judged.

**11.2 R counts once.** Both arms run. Unequal answers between them are VOID. R is judged, and enters the false-fail
sum, through RSTDP_D.

**11.3 What the claim may say.**
- No-harm for R and for event.v1/raw rests on i.S1C0 F=16 alone.
- A reader whose dev F=16 base is at chance (9.3) reads "no-harm NOT TESTED", and switch-on owes it a multi-turn cell
  that it solves.
- These rows are never paired with the fixture rows by seed. The block's seeds must also be unused as brain seeds.

**11.4 The dev look goes back to the lenses** if the vrls F=64 base is 0.90 or more, if a shuffled mean is above
0.625, or if no n up to 40 works. In the last case a cell may become report-only by its dev BASE score alone, never
by its slow score.

**11.5 Read sites added since 7.2** (RESERVOIR_READ_SITES, 33 at b4480db3, 47 at e294c524c; re-read at the freeze).
- NOT READ, OWED: the grid readers (Brain.answer_grid_task, _grid_binding, rebind_grid_held, _grid_held_pending).
  They are on main first, so the mask is the second to switch on and owes the read.
- NOT READ, OWED: CanonicalGrowthAdapter.four_refits (the growth solved check; it reads reset forks through the
  posed readers, never on the live home).
- Reads no line: Brain.state, Brain._reservoir_structure, Brain._reservoir_left_units,
  CanonicalGrowthAdapter.bind_engine and g10_engine_binder's pose (pool size, params fingerprint and weights for the
  feed law), PosedReader.__init__.
- Scratch or staged instruments, never live: g11_scale_run worker, growth_confirm pose, PosedReader._stage.

## 12. r5.2: lens A's read and the A+B sizing rule (dated 2026-12-24, before the dev look). Where 12 differs, 12 wins.
A said yes to 10.3 and to section 11, with one rule to add before the dev look; B agreed to it with one condition.

**12.1 Second line, replacing the last two sentences of 11.4.** Line 0.60 first. If no n up to 40 works, the line for
the F=16 cells of the four spike readers (R, event.v1/raw, ticks2, ticks4) becomes 0.90, once, on the dev base mean
alone. If that fails too, the row goes back to A and B.
- The 0.90 line never applies to vrls.f16: that is this row's own reader (B).
- read.py's size() applies both lines itself, so nobody picks a cell by hand.
- A reader moved out this way reads "no-harm NOT TESTED", and switch-on owes it a multi-turn cell that it solves. If
  R and event.v1/raw both fall out, the claim says that this row shows nothing on harm for them.
- Why: on made-up data with no true harm and independent arms, A found no n at the first line in 67 to 100 of 100
  for base scores up to 0.90. B found at most 7 of 100 when 5 to 10% of the answers change between arms, as on seed 3.

**12.2 Folded now, due by the freeze (A's lows).**
- ENV records and read.py pins the pool's neuron models, frac_bits, p_parts and threads, plus the blobs of
  tools/determinism_baseline.json and tools/kernel_partition_baseline.json.
- 7.2's coverage red is coverage.py.txt. run.sh runs it before any job and refuses if a reader kind or read site is
  not named; a missing name prints ABSENT. On e294c524c: 13 kinds, 47 sites, 0 left out.

**12.3 Cleared.** A and B both say the dev look may run once batch 6 is on main and the canary repeats byte for byte.
B reads the freeze next, with A.

## 13. The dev look (dated 2026-12-24; seeds 261003-261010, exposed; sizing only, never evidence)
Run on main 19d081118 plus this folder (local commit c7aefe410; src tree 1ecaad01, the same as e294c524c). The canary
repeated byte for byte first (15 of 15). All 120 jobs exited 0, streams match the fixture row, and the three equality
checks and the R-arm check held on every seed. Rows, ENV and SIZE.txt: leak-live-pool-row/dev-1224/.

**13.1 Outcome by the frozen rule: no block size, so the row is back with A and B (12.1).**

| configuration | base | slow | paired SD | place under 12.1 |
|---|---|---|---|---|
| vrls F=64 (judged) | 0.637 | 0.953 | - | power >= 0.999 at n = 16 |
| vrls F=64, shuffled labels | 0.496 | 0.527 | - | control sound |
| vrls F=16 | 0.996 | 1.000 | 0.011 | judged |
| R F=16 | 0.516 | 0.516 | 0.029 | NOT TESTED at the 0.60 line |
| event.v1/raw F=16 | 0.590 | 0.605 | 0.138 | NOT TESTED at the 0.60 line |
| ticks2 F=16 | 0.594 | 0.605 | 0.050 | NOT TESTED at the 0.60 line |
| ticks4 F=16 | 0.570 | 0.586 | 0.078 | NOT TESTED at the 0.60 line |
| ticks2 ii.xor | 0.938 | 1.000 | 0.177 | judged; blocks every n |
| ticks2 ii.twin, ticks4 ii.xor, ticks4 ii.twin | 1.000 | 1.000 | 0 | judged |

The 0.90 line changes nothing: all four spike readers were already out at 0.60. One cell blocks the sizing, ticks2 on
ii.xor. Seven seeds score 16/16 in both arms; at 261010 the base arm answers one label at every read (8/16) and the
slow arm scores 16/16. That puts the false-fail bound at 0.31 at n = 16 and 0.21 at n = 40; it needs n = 105.

**13.2 Proposal: drop ticks2 from the judged readers (all three of its cells report-only).**
- The reason predates this row. ticks2 was NOT RELEASED on 2026-12-15 for this same failure: one constant answer on
  ii.xor in 1 of 8 seeds (order-code-1215/run-50452/RESULT-1215.md). Its released successor is ticks4, which stays
  judged on ii.xor and ii.twin. 10.2 kept ticks2 only because a bind can still carry it.
- With it out, size() gives n = 16, with a false-fail bound below 0.001 and carry power of at least 0.999.
- Disclosed: this is proposed after both arms' dev scores were printed, and 12.1 does not allow it (ii.xor's base is
  0.938). The slow arm did better in that cell, so dropping it hides no harm seen here. The claim would say
  "no-harm NOT TESTED" for ticks2, and switch-on owes it the read.
- Alternatives: raise the cap to n = 105 (about 6.5 times the 16-seed run), or replace the paired-SD bound for cells
  that either learn or do not. The second is a new rule fitted to data already seen, so it is not recommended.

**13.3 What the row could then claim.** The judged question at F=64, and no-harm for vrls at F=16 and for ticks4 on
its own two cells. It would show nothing on harm for R, event.v1/raw or ticks2 (11.3, 12.1). R is the only reader a
new live bind can carry today, so switch-on owes R a multi-turn cell that it solves before any live use.

## 14. r6: joint ruling of A and B on section 13 (dated 2026-12-24). Where 14 differs from 1-13, 14 wins.

**14.1 DEVIATION from 12.1.** ticks2 leaves the judged set and the block is n = 16 (both lenses recomputed: 105 with
it, 16 without). The rule: a reader is judged on its own cells only if it passed its own counted release. It moves
ticks2's ii.xor and ii.twin, nothing else.
- This was decided after both arms of the dev look were seen, and 10.2 had kept ticks2 knowingly. The dev loss was in
  the base arm (261010, 8/16 against 16/16).
- ticks2 still runs, and is printed as "not judged: not released on Dec 15".
- Nothing leaves the judged set after the freeze.

**14.2 The result names, for every reader, each seed where base solves and slow does not.** Solved = a held score of
0.90 or more (read.py SOLVED). R_B, the equality cells and ticks2 are listed too; the shuffled control is not.

**14.3 Disclosed.** ticks4's false-fail bound of 0.000 comes from a paired SD of 0 on 8 seeds. If 3 slow seeds in 100
failed to learn, one cell would read NOT MET 8 times in 100, and either of its two cells up to 16. No bar moves.

**14.4 The claim on harm.**
- Tested only for vrls at F=16 and for ticks4 on two ONE-TURN problems (ii.xor, ii.twin).
- Wording: "mean loss at most 0.05, so at most one seed in 16 lost outright". Never "no loss".
- NOT TESTED for R, event.v1/raw and ticks2. Never "no harm to the brain's readers".

**14.5 Correction to 10.2 (R).** Dec 7's L1 cap was 400 epochs (amendment A1), not 200. In the dev look R solved
nothing: ii.twin read 8/16 on all 8 seeds, in both arms. At 400 epochs on seed 3, A still got 12/16 in both arms, so
a longer run may not fix it. R's ii.twin cell stays at 200 epochs here, as an equality check only.

**14.6 Switch-on.** The mask stays off on every live home until the reader that home binds passes a no-harm read on a
multi-turn cell that it solves. Owner: this thread, by 2027-02-28.
- Checked: Dec 7's L3 composite does not qualify. Its question problem is c1d and its parts are ii.xor and ii.twin
  (tests/alpha_learnability.py), and all three are one-turn problems.
- The registered multi-turn problems are the i.* cells, U and U_S. Which of them R solves is the first step of that
  row.

**14.7 Freeze.** Waiting on the seed claim: 16 consecutive seeds outside 261003-261050, never used as brain seeds and
at most 999,999. The freeze then writes in the block, slow counts, stream hashes, REPORT_ONLY (R_D.f16, ev1.f16,
t4.f16), pins and src tree. No block seed is drawn before A and B both sign it.

## 15. FREEZE (dated 2026-12-24, before any block seed is drawn; for A and B to sign)
- **Block:** 261051-261066, n = 16, single use (SEEDS.md lines 240-241). The keeper searched the board, all branch
  heads, PR 25 and the PC's text files.
- **Derived use, checked here:** no tracked file on main or PR 25 names these seeds, or the recording seeds
  1,261,054-1,261,069 that they give. The derived streams (split offsets of 7,777,777 and more; 4000 + s for the
  shuffle; 5000 + s for the wake percepts) meet no stream that this thread's earlier rows drew.
- **Files and read-script hash:** leak-live-pool-row/, with read.py.txt at git blob e84f4f3d27c47f3cb26416ea82c80d78bd5fe45d
  (sha256 38bd7336ebfa96319f377dbb0fbd273ccac4e07156a1d7db8a78b7ce8f2058b7). read.py pins the blobs of the other four
  files, the two tools/ baselines and the src tree 1ecaad01d36c92d0ebfb9434dbb2dc86ce20e1f5 (main 19d081118).
- **Computed before the run, no pool run:** slow counts (51 to 76 of 256) and the 32 stream hashes from this tree.
- **Judged:** vrls F=64 (slow mean >= 0.90, gain >= +0.10, one-sided sign test p < 0.05); no-harm for vrls F=16,
  ticks4 ii.xor and ticks4 ii.twin (slow >= min(0.95, base - 0.03)).
- **Printed, not judged:** R, event.v1/raw and ticks4 at F=16 (NOT TESTED: at chance on the dev look); ticks2 (not
  released on Dec 15).
- **VOID:** any guard of 7.1, 7.4, 10.1, 11.1, 11.2 or the run binding (21.4), or a shuffled mean above 0.625.
- **Run:** once, in the cloud, from a clean commit holding main 19d081118 plus this folder:
  `bash D/run.sh.txt OUT`. That is 15 canary jobs (they must equal canary/ byte for byte), 240 block jobs and one
  repeat. No resume. A crashed job is VOID. The rows are read once, by `python read.py.txt OUT`.
- **If main moves:** the run stays on 19d081118. Any change to these files needs a dated line and both signatures.

### 15.1 Dated line, 2026-12-24, before any block seed is drawn (A's proposal; in force only with B's yes)
A and B both signed the freeze at bd4797600. One addition to "No resume": if the machine is stopped from outside (container
restart, not a failed job) and no row has been read, one full re-run on the same seeds into a new OUT is allowed. The first
run's finished rows are kept, and each must be byte-equal to the re-run's row, or the block is VOID. A job that exits
non-zero by itself, a second outside stop, or any row read before the stop is still VOID. No pinned file changes.

## 16. RESULT: MET (dated 2026-12-24; one run, one read; for A and B to sign before anything goes to Luan)
**Run.** 20:47Z to about 22:17Z in the cloud, at local commit b713bf886 (main 19d081118 plus the files frozen at PR 25
bd4797600). ENV.txt shows read.py.txt at blob e84f4f3d. Canary 15 of 15 byte-equal; 240 of 240 jobs exit 0; redump
byte-equal; no outside stop, so 15.1 was not used. Block 261051-261066 is SPENT. Rows and the full printout (READ.txt)
are in leak-live-pool-row/block-1224/. The .err files (environment lines) are left out there and kept in the project
folder, g5/llp-block-1224/.

**Judged.** vrls F=64 on the brain's own pool, after a kill and restart: held score 0.613 -> 0.941 (bar 0.90), gain
+0.328 (bar +0.10), 15 seeds up, 0 down, 1 tied, p = 0.00003.
Out of 32 correct, seeds 261051-261066 in order:
- base 21 18 30 16 13 15 31 20 18 19 16 14 15 15 32 21 (3 of 16 seeds solved, 29 or more)
- slow 31 29 32 31 30 32 32 26 32 30 29 30 30 30 32 26 (14 of 16 solved; 261058 and 261066 read 26)

**Shuffled control** (computed from the rows after the read): 0.512 base, 0.484 slow; bar 0.625.

**No-harm, judged:** vrls F=16 0.996 -> 1.000; ticks4 ii.xor and ii.twin 1.000 in both arms.
**NOT TESTED (at chance):** R 0.518 -> 0.504, event.v1/raw 0.596 -> 0.584, ticks4 0.553 -> 0.568, all at F=16.
**Not judged:** ticks2 0.594 -> 0.572 (F=16), 0.984 -> 0.969 (ii.xor), 0.969 -> 0.969 (ii.twin).
**Base solves and slow does not:** one seed in one unjudged cell, ticks2 ii.xor 261061 (16/16 -> 12/16). None elsewhere.

**Proposed wording.** "On 16 fresh seeds, giving a quarter of the units of the brain's own reservoir a slower leak
(0.99) raised the vrls reader's held score on a cue followed by 64 filler words from 0.613 to 0.941, through the posed
path and after a restart. For vrls at 16 fillers and for ticks4 on two one-turn problems, none of the 16 seeds was lost
in these three cells (the bar allows a mean loss of 0.05, about one seed in 16). With 16 seeds, a true loss rate of up
to 17% per cell (95% bound) is still possible. Harm is NOT TESTED for R, event.v1/raw and ticks2, nor for ticks4 at 16 fillers."

**Scope.** One problem family (i.S1C0), one mask (a quarter of the units at 0.99, the rest at 0.9), one 256-unit pool
size, cloud only.

**What it does not show.** Nothing about benefit for R, the reader a live brain binds: R was not run at 64 fillers and
was at chance at 16. vrls is not live. The mask is not adopted and stays off on every live home until 14.6 is met.

**Signatures.** B: SIGNED 2026-12-24 with the edits above (scores recounted from the raw answers, 480 of 480 equal).
A: SIGNED 2026-12-24 at d9ea82d9b (printout and per-seed scores reproduced from the committed rows).

## 17. Practice look for 14.6: which multi-turn problems does R solve? (dated 2026-12-24, before it runs)
- **Question.** On the brain's own pool with NO mask, which registered multi-turn problem does R (label_margin_v1, band,
  cap; arm RSTDP_D) solve through the posed path? Only the base arm runs, so the cell is chosen without seeing the mask.
- **Cells.** i.S0C0, i.S1C0, i.S0C1, i.S1C1 (cue, one filler, probe). U and U_S are left out: U's labels are redrawn
  each pass and U_S's are coin flips, so neither has a rule to solve. i.S1C0.f16 is known at chance.
- **Run.** Exposed seeds 261003-261010, held reads after 30, 60, 120, 200 and 400 epochs (the cap). No fresh seed.
- **Rule for proposing a cell.** At least 7 of 8 seeds read 0.90 or more at the same checkpoint; the earliest such
  checkpoint is used. i.S0C0 needs no memory of the cue, so it is the weaker choice and is named as such.
- If no cell qualifies, A and B get that result, and the mask stays off. This is practice, never evidence.

**17.1 What it showed** (32 of 32 jobs exit 0; base arm only; rows in leak-live-pool-row/r-multiturn-dev/). Seeds of 8
solved (0.90 or more), and mean held score, by epochs taught:

| cell | needs the cue? | 30 | 60 | 120 | 200 | 400 |
|---|---|---|---|---|---|---|
| i.S0C0 | no | 3, 0.859 | 3, 0.844 | 5, 0.922 | 6, 0.953 | **7, 0.984** |
| i.S1C0 | yes | 1, 0.688 | 1, 0.812 | 3, 0.844 | 4, 0.875 | 3, 0.859 |
| i.S0C1 | no | 0, 0.719 | 0, 0.703 | 1, 0.750 | 1, 0.703 | 1, 0.703 |
| i.S1C1 | yes | 0, 0.578 | 0, 0.609 | 0, 0.672 | 0, 0.656 | 1, 0.766 |

Only i.S0C0 at 400 epochs qualifies. Its answer is in the probe itself, so R solves no registered problem that needs
the cue, not even over one filler. Scores move in steps of 4/32 here, because each of the 8 items is read 4 times
with the same answer.

## 18. PLAN r0 for 14.6: does the mask harm R? (draft for A and B; nothing run)
**18.1 Judged cell.** R (label_margin_v1, band, cap; arm RSTDP_D) on i.S0C0 at 400 epochs, base against slow, through
llp.py's path (kill, restart, posed bind). A slower leak keeps more of the earlier turns in the pool, so this cell asks
whether that residue disturbs an answer that does not need it.

**18.2 Reported beside it, not judged.** R on i.S1C0 at 200 epochs, where the cue is needed: both means, the paired
difference with its 95% interval, and each seed solved in one arm only.

**18.3 Rule.** 14.4's bar limits only the means. Here the paired form is used:
- VOID: any guard of section 15, or a shuffled-label control above 0.625 in either arm.
- UNINFORMATIVE: base mean below 0.95, since R then did not solve the cell.
- MET: the one-sided 95% lower bound (t) of mean(slow - base) is above -0.05, and slow mean is at least 0.90.
- NOT MET: anything else.
- Every seed that base solves and slow does not is named, whatever the verdict.

**18.4 Sizing.** A two-arm dev look on the exposed seeds 261003-261010, then n = the smallest giving 0.90 power for a
true difference of 0, with the paired SD set to the larger of 0.10 and the dev look's. SD 0.10 gives n of about 36.
Cap 64; above it, back to A and B. The fresh block is claimed after that and frozen before any draw.

**18.5 Cost.** 2 to 4 minutes per arm at 4 jobs at a time; about 2 hours for 36 seeds with the control and the report cell.
No PC time.

**18.6 What MET would allow.** The sentence "R's score on a multi-turn problem that does not need the cue fell by less than 0.05 on
average", and 14.6's condition for a home that binds R. It would not switch the mask on: that needs its own ask to Luan.

**18.7 For A and B to rule.**
1. Is i.S0C0 enough for 14.6, whose wording is "a multi-turn cell that it solves"? It is one, but it does not need
   memory. Recommended: yes, with 18.6's wording, because no cue-dependent cell qualifies.
2. Is the 0.05 margin right (T131's confirmatory margin for R)?
3. Should i.S1C0 stay report-only? Recommended: yes. R solves it on at most half the seeds, so a paired test there
   needs many more seeds.

## 19. r1: joint ruling of A and B on section 18 (dated 2026-12-24, before the look in 19.2 runs)
Where 19 differs from 18, 19 wins. **No two-arm look and no seed claim yet.**

**19.1 One-filler i.S0C0 does not meet 14.6.** A and B measured, with no reader, how much the mask changes the pool at the
probe: 1 filler, under 1% of unit reads and about 6% of the membrane state; 16 fillers, 3% and 46%; 64 fillers, 4 to 5%
and 185%.

**19.2 One more base-only look.** Section 17's look (no mask, 261003-261010, reads at 30, 60, 120, 200 and 400 epochs, 7
of 8 seeds at one checkpoint) on two cells:
- ids i.S0C0.f16 and i.S0C0.f64: the registered generator, kind "if" with cell S0C0 and 16 or 64 varied fillers. The
  runner builds them as Problem(id, "if", cell="S0C0", delay_turns=F) and adds them to PROBLEMS in its own process.
  No src file changes. Teach cap: teach_cap_for, 400 epochs of 8 items.
- **Dated line to 14.6:** a cell built by the runner this way may count as the multi-turn cell.
- If one qualifies it is the judged cell, 64 before 16, and one-filler i.S0C0 is only reported. If neither does, 14.6
  stays open, and A and B pick the cell and rule from these rows, before any slow arm for R at these lengths.
- Seen before this line (A and B, seed 3, 16 fillers): 31 of 32 at 200 epochs, 22 at 400.

**19.3 Rule changes to 18.3 and 18.4.** Margin 0.05 with the paired bound stays, plus n of at least 48, and MET also needs
at most one seed that base solves and slow reads at 0.625 or less. (The t bound alone passes a true loss of 0.05 in 11
to 13% of tries when the loss is rare and complete.) If base is under 0.95, the interval and the lost seeds are still
printed.

**19.4 i.S1C0** is reported and is never a bar for MET, with a one-way stop: if the one-sided 95% upper bound of slow minus
base is below 0, 14.6 is not met and it comes back to A and B. No stop never means no harm.

**19.5 Wording (18.6, 13.3).** MET covers only a home that binds R with label_margin_v1, band and cap, which a live home
refuses today (READER_RULE_DORMANT). R on the reward path stays NOT TESTED. MET holds only up to the episode length
tested (18 or 66 turns), because each posed read starts from a reset pool.

**19.6 Result of 19.2: neither cell qualifies** (2026-12-24; base arm only; 16 of 16 jobs exit 0, 3,200 teaches each; rows in
r-multiturn-dev/rows/). The cloud machine restarted during the first try at 64 fillers, before any of those jobs had
finished or printed a row; all 8 were run again from the start. Correct of 32, seeds 261003-261010 in order:

| epochs | 16 fillers | solved, mean | 64 fillers | solved, mean |
|---|---|---|---|---|
| 30 | 18 20 32 18 25 16 16 27 | 1, 0.672 | 24 24 28 16 26 16 16 22 | 0, 0.672 |
| 60 | 27 22 20 20 23 16 22 27 | 0, 0.691 | 29 27 26 18 21 16 21 27 | 1, 0.723 |
| 120 | 30 27 31 24 23 29 23 24 | 3, 0.824 | 32 23 31 26 26 22 25 30 | 3, 0.840 |
| 200 | 27 26 32 25 28 29 22 28 | 2, 0.848 | 32 25 25 29 21 19 27 30 | 3, 0.812 |
| 400 | 27 22 32 25 28 29 20 29 | 3, 0.828 | 32 20 22 27 30 21 29 18 | 3, 0.777 |

R is well above chance at both lengths and solves neither, although the answer is in the probe itself. More teaching
does not settle it.

**19.7 14.6 stays open. Options for A and B** (no slow arm for R has run at these lengths, or at any other on these cells):
1. **Park R's read (recommended).** The mask's shown benefit is for vrls. Section 16 covers vrls on i.S1C0 at 16
   fillers, on a 256-unit pool; that clears this condition of 14.6 for vrls only. vrls is not live. Any home with an R bind keeps the mask off, and R's read is owed only if someone
   wants both in one brain. No fresh seeds are spent on a reader that solves no cell of this kind.
2. **Test R without asking it to solve.** Judged on i.S0C0.f16 at 200 epochs: base mean clearly above chance (lower bound
   above 0.70), then the paired bound of 19.3. It needs a two-arm dev look for the paired SD; at SD 0.15 it takes about
   77 seeds, over the cap of 64. 14.6's words "that it solves" would have to change.

## 20. RULING: R's read is PARKED (joint answer of A and B on 19.7, option 1; dated 2026-12-24)
Both recounted all 16 rows of 19.6; they match. This is the ruling as given, so no further signature is needed.

**20.1 Status.** 14.6 stays open for R as **"not tested, parked"**. Never "met", "no harm" or a null result.

**20.2 Dormancy row.** Owner: the G5 thread. Dated 2026-12-24. Expires 2027-02-28. R's no-harm read is owed before any
home has both the mask and an R bind. At the expiry it is decided again, not renewed silently.

**20.3 The off rule covers every reader without its own no-harm pass**, not only R: event.v1/raw, ticks2, ticks4 beyond
its two one-turn problems, and the grid readers. Today that keeps the mask off in every live home.

**20.4 Owed, not built now.** The commit that first lets a live home turn the mask on must also (a) refuse the mask while
such a reader is bound and (b) refuse such a bind while the mask is on. Each refusal needs a failing test first. Nothing
in the engine passes slow_units today, so the mask is off by construction.

**20.5 vrls.** Section 16 clears 14.6's no-harm condition for vrls only, on i.S1C0 at 16 fillers and a 256-unit pool. vrls is
not live, and turning the mask on needs its own ask to Luan.

**20.6 Finding about R, apart from the mask.** On the brain's own unmasked pool, R under label_margin_v1 does not reliably
solve a problem whose answer is in the probe once 16 or 64 fillers come first (best mean 0.85, 8 used seeds, practice
only). That is a limit of R, not of the mask, and it matters for the choice of live reader.

**20.7 Why not option 2.** It needs more seeds than the cap, for a reader and teaching rule a live home refuses today, and it
would drop "that it solves" after R was seen not to solve. It can come back with a fresh plan if someone wants both the
mask and R in one brain.


## 21. Sample size (P1) (written 2026-12-24, after the run, for the landing gate; it restates 9.3, 12, 13, 14 and 15 and changes no rule)
- One-shot fixed count: 16 seeds (261051-261066). Section 9.3's rule set the count before the run, and section 15 allows one run and one read, so there was no interim reading.
- measured SD: the paired gain on vrls F=64 had an SD of 0.179 on the 8 dev seeds (0.110 on the fixture block; size() uses the larger). The no-harm SDs are in 13.1.
- effect: on vrls F=64 a slow mean of at least 0.90 and a gain of at least 0.10, with a one-sided sign test at 0.05.
- target: power of at least 0.80 on those rules (size() gave at least 0.999 at n = 16) and at most 0.10 chance of a false no-harm fail (below 0.001 without ticks2, 13.2).
- margin: 0.03
  The no-harm bar is the smaller of 0.95 and base - 0.03, so at a base of 1.000 it allows a mean loss of 0.05 (16).

## 22. CORRECTION: no live home can bind R today (dated 2026-12-25; found by reviewer A; text only)
Two sentences above are wrong, and 7.2 was right:
- 13.3: "R is the only reader a new live bind can carry today".
- 16: "R, the reader a live brain binds".

At main ff35cfead a live home can make no new posed bind with any reader. READER_RULE_LIVE asks every new live bind for
label_margin_v1, and READER_RULE_DORMANT refuses that rule on a live home. Read both sentences as: "R under label_margin_v1,
with band and cap, is the form a new live bind would have to carry once the door allows one." No rule, score, verdict or
ruling changes: the mask stays off, and R's no-harm read stays parked (20).
