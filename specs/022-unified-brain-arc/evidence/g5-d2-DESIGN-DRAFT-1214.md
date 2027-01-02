# G5 Part D2: the return path (PD-R4). Design DRAFT r2, 2026-12-14 (pre-data; PD-P2's part frozen by the D2-PD-P2 amendment)

UNCERTIFIED draft on branch `claude/g5-d2-1214` (off draft PR 89, `claude/project-thread-h3yg19` 8a117428, the
compose tree that carries G3's port). Not to merge. No D2 seed (11430-11455) and no PD-P2 seed (11464-11471) has
been run. The only runs so far are on fixture seeds 261100-261107.

Authority: Luan, 2026-12-14 20:26Z, "Fasttrack development and gets all of SNDL Engine built by 9PM tonight, use as
many cloud sessions as possible". The coordinator asked this thread at 23:10Z to build G5 D2 on PR 89. Reviews:
two reviewer subagents (fleet rule). This text becomes a dated pre-data amendment of
`g5-readout-variants.md` only after the review, and the counted D2 read needs that amendment frozen first.

## 1. What D.6 asks, and what PR 89 has (read at 8a117428)

| D.6 item | on PR 89 | used here |
|---|---|---|
| PD-R4, the return path (connection 6) | `growth/grown_code.py:332` GrownReturnPort; `context(..., neutered=)`; actor `readout/posed_problem.py` `return_neutered`; Brain `learn_part_d_episode` / `read_part_d_episode` (`engine/brain.py:8345/8377`); `_g9_publish_context` republishes the chat context | yes |
| P6's red: neutering leaves the next answer unchanged vs the time-shuffled return | NEUTER exists; NO time-shuffle op in the effect schema (only `shifted_label`, a LABEL shift) | NOT built: LATE (section 2) is a neuter by timing; the real shuffle is owed (section 5, item 1) |
| feed-neuter control | the feed enters at `_turn_features` (`posed_problem.py:2581-2609`); the only neuter is `w_feed = 0` at bind | NOT BUILT as a switch; counted design uses a bind-time twin (section 4) |
| segment-tagged ablation | `return_mask` (one bool per port row = one synapse to one unit id) and `neuron_mask` | counted design (section 4) |
| per-synapse G7 unit ids | port rows target int unit ids with birth rows (`grown_code.py:367-399`) | yes |
| strict problem target | `require_labeled_targets` and `labels_by` exist but nothing in src calls them as note (f) item 3 asks | `strict_targets` (KeyError = REFUSAL) at projection build |
| lineage-inclusive secondary | ABSENT (no reuse record) | NOT MEASURABLE until G3 records which batches served P |

## 2. Step 1, built: the arms on one trained actor and PD-P2 (instruments/g5_part_d2.py)

The arms all use ONE trained actor and are read on the brain's own chat answer (`brain.brain._ixn.route_text(query)`):
- **INTACT.** The learned return, as published.
- **NEUTER.** `actor.return_neutered = True`, then republished.
- **ZERO.** The published context with every arrival at zero weight.
- **LATE.** The published context with every arrival delivered after its unit's window closes (t' = window + 1 +
  (t - min t)). `grown_code.latency` scans t = 1..window and `_psp` is 0 for dt <= 0, so a late arrival adds exactly
  0. LATE is therefore a neuter by timing. It is counted ONCE with NEUTER (note (f)'s PRODNEUTER = NOTUNE
  precedent) and it is NOT D.6's time-shuffled return (review r0, plan lens H1).

The instrument republishes INTACT afterwards and refuses if it does not come back. The posed re-attempt (D.6's "next
attempt", `read_part_d_episode` over P's future split, learning off) is read INTACT vs NEUTER and REPORTED. It has
no positive control yet, because the constructed population plants the chat channel only.

**PD-P2, the planted positive control (chat channel).**
- **Population.** A constructed population per seed on a private throwaway Brain. It is the construction of
  `tests/test_g9_posed_actor.py::test_learned_return_changes_brains_own_next_answer_untrained_and_random_do_not`.
- **Teaching.** Episode by episode from the seed's first epoch until a genuine wrong-answer scalar moves a return
  weight. No reward is assigned.
- **MET on a seed** iff all of these hold:
  - the answer before teaching is the baseline;
  - the return learned;
  - INTACT gives the target;
  - NEUTER, ZERO and LATE give the baseline.
- **A seed the construction cannot plant** is NOT MET with its reason. It is never dropped and never fatal.
- **PD-P2 MET** iff every seed is MET. A deterministic planted 0/1 has degenerate paired differences, so the
  all-seeds rule replaces PD-P1's `paired_contrast` here. This is registered as a departure.
- **Admission and output.**
  - Only the WHOLE block 11464-11471 is admitted, with the lead's go.
  - `--out` is mandatory. Records are written, re-read and sha256'd before the read.
  - The code sha256 and a live-lake stamp (before and after) are in the record.
- **Deviation from D.5 (to be amended, not only disclosed).** D.5 registers PD-P2 as "brain-free". This build runs
  it on a throwaway `make_brain` per seed, because the return path lives in the Brain's posed door.

**Measured on fixture seeds 261100-261107 (cloud, Linux):** 8 of 8 MET, about 4 s per seed.
- Arrival counts were 6 on seed 261100 (3 episodes taught) and 2 on the rest.
- The posed re-attempt was INTACT = NEUTER on every seed (0.0 or 0.5), as expected for a chat-only plant.

## 3. Reader limit

The posed reader is the incumbent rank-coded learner R. AMD-5 (PR 25, 1bab93e7) and AMD-6 (PR 25, 387e43d5 /
4d74280d; neither is an ancestor of this branch) leave the live posed reader on R: `readout/posed_problem.py:92` calls
`_learner` with no mode. AMD-5.1 also says a positive control passing through this reader "does not show the reader is
adequate"; that holds for PD-P2. AMD-5's limit therefore applies to every D2 record.
Every PD-R4 contrast compares R with R, so no contrast is tilted by the reader. Absolute numbers are this instrument's.

## 4. Counted D2: the design that waits (owed before any 11430-11455 seed)

- **Population.** A labelled population GROWN by G3's loop for problem P. It comes from the growth loop's bind
  (`growth/growth_loop.py:1615` bind_engine), not a constructed one. A seed on which G3 grows no labelled unit for P
  is NOT READ (a REFUSAL with its reason), never replaced silently.
- **Projection build.** `strict_targets(birth_rows, P, port targets)`. Any target not labelled for P refuses.
- **P and the cell.** P is the G2 problem of D.4's primary cell (S0C1 -> `i.S0C1`). G3's loop grows for that problem id.
- **Arms per (seed, P).** INTACT, NEUTER, ZERO and a real TSHUF (section 5, item 1), read on BOTH channels: the next chat answer on
  a fixed query set drawn from P's future split texts, and the posed re-attempt accuracy on P's held episodes.
- **Arm SEG_ABLATE.** `return_mask` is False on every row whose target is in P's grown segment, and True elsewhere.
- **Arm FEED0.** A twin actor bound with `w_feed = 0` and taught on the same stream (bind-time feed neuter, disclosed
  as such).
- **PD-R4 (connection 6).** On the primary cell (S0C1 as D.4's tuning cell), contrast(INTACT - NEUTER) is MET AND
  contrast(INTACT - TSHUF) is MET, on the posed re-attempt's held-out accuracy.
  - The test is `paired_contrast`, T_BAR 1.895, 8 paired seeds, with the 2.4 statistic.
  - There is a per-difference seed-key assert, and at least 5 non-tied differences are required (A2, unchanged).
  - A degenerate contrast is NOT MET.
  - Fewer than 8 seeds with a grown population means PD-R4 is NOT READ. It is not refilled from the reserve, because
    a seed with no growth is a scientific outcome, not an instrument failure.
  - D.6's red names "next answer AND next attempt". Deciding on the attempt and reporting the answer NARROWS that red,
    and the dated amendment must say so in those words.
  - The chat-answer channel is reported beside, as the count of seeds whose next answer changes under NEUTER and under
    TSHUF.
  - ZERO, SEG_ABLATE and FEED0 are reported, never bars.
  - Any NOT MET: connection 6 is not credited. The return port stays (P4d: owner-drawn structure stays
    whatever a NOT MET says).
- **Lineage-inclusive secondary.** NOT MEASURABLE until G3's reuse record exists. It is reported as such and never
  imputed.
- **Seeds.** D.5's 11430-11437 dev, 11440-11447 confirmatory, 11448-11455 reserve. Each needs a board check before
  use; D.5's grep is dated 2026-10-08.

## 5. Owed before a counted D2 read (each named; none is built here)

1. **A real time-shuffled return.** The return packets of each INTACT event are recorded and circularly shifted across
   events by floor(n/2), then delivered to a twin taught the same way (A2's D1 rule). This needs:
   - a materiality floor (f_material >= 0.20, TIE_TOL 1e-6) and delivered-equals-expected receipts;
   - a planted case where TSHUF differs from NEUTER, so it is shown not to be a disguised neuter.
   It also needs either a schema op inside the posed effect (G9 / posed owner) or the reviewers' ruling that an
   instrument-side replay stands.
2. A positive control on the posed re-attempt channel: a construction whose return flips a held-out posed answer.
3. A feed-neuter runtime switch, or the reviewers' ruling that the bind-time FEED0 twin is the control.
4. G3's reuse record (lineage secondary), or NOT MEASURABLE written into the frozen text.
5. A D2 driver over G3's growth loop for `i.S0C1` (population growth per seed), with its cost measured on dev seeds.
6. The dated pre-data amendment of `g5-readout-variants.md` that freezes sections 2-4. It must also amend D.5's
   "brain-free" for PD-P2 and cite AMD-5/6 by commit. It needs both reviewers' reads.

## 5b. Status of the owed items (2026-12-15, after the PD-P2 amendment; nothing here is a D2 claim)

**PD-P2's code stays pinned.** PD-P2 runs from a clean worktree at 6b722b36, where `g5_part_d2.py` hashes to
3187814c...3814 as amendment D2-PD-P2 pins it. The commits after 6b722b36 change that file, so its hash changes too,
and the PD-P2 record gains a `tshuf_reported` field. They are therefore NOT PD-P2's code, and no later head may be
used for 11464-11471.

1. **Time shuffle: a CHAT-CHANNEL stand-in, reported only** (`time_shuffle`, commits 4abbfa38 and r3 folds).
   - It rearranges the published chat context at read time. It is not the twin replay that item 1 of section 5 asks
     for: no twin is taught. Two things are still OWED:
     - the reviewers' ruling on whether an instrument-side rearrangement stands;
     - a posed-channel shuffle.
   - It cannot serve as PD-R4's time-shuffle contrast, because PD-R4 decides on the posed re-attempt (section 4), and
     that channel cannot take a shuffled return today (item 2).
   - How it works:
     - An event slot is one distinct arrival time. That holds only if every return row has the same delay, so it
       refuses when the port rows carry more than one delay.
     - Each slot's packet moves to the slot floor(n/2) further on.
     - Materiality counts only weight differences on units present in both slots, at TIE_TOL 1e-6 absolute. A unit
       present in one slot only is which units were born by then, not learned content. Below 0.20 it refuses.
     - The receipt re-reads the output: each slot equals its source packet, and the times and count are unchanged.
   - Constructed red: INTACT fires unit 0, TSHUF fires unit 1, NEUTER fires neither (`grown_code.latency`). A shuffle
     can put an arrival at a time before its target unit was born. This is disclosed, not corrected.
   - On the PD-P2 construction it refuses as immaterial, because the three packets are identical. 11488-11495 (board
     line 157) needs a construction whose events leave packets of different weight.
   - Open question for the reviewers: should materiality be judged by EFFECT (the shifted packet's contribution
     against the unit's threshold within its window), or should it require a planted case where TSHUF differs from
     both INTACT and NEUTER? A purely relative tolerance would count packets that differ at about 1e-15 as material
     without showing they change anything. The absolute 1e-6 fails safe: it refuses rather than passing.
2. **Posed-channel positive control: NOT BUILT.** The posed effect refuses `delivered` on a non-composite actor
   (`posed_problem.py:2553`). A read is learning-off, so it neither moves the clock nor leaves arrivals. A posed
   re-attempt that reads a shuffled or neutered return therefore needs a schema op inside the posed effect, which is
   the G9 / posed owner's to build. Block 11526-11533 (board line 158) waits on it.
3. **Feed-neuter switch: NOT BUILT, for the same reason.** The only lever is bind-time `w_feed`. A FEED0 twin (bound
   with zero feed and taught the same way) is the instrument-side option, if the reviewers rule that it stands.
4. **G3's reuse record:** still absent, so the secondary is NOT MEASURABLE.
5. **Growth-loop driver: a DEV SCAFFOLD on a stand-in problem** (`grow_dev`, `counted_d2_blockers`). The owed driver for
   i.S0C1 does NOT exist, because G3's path refuses it (finding below).
   - The scaffold grows through G3's taught path (`Grower.pose_taught` -> GrowthLoop -> CanonicalGrowthAdapter, BATCH9,
     k 8, diagnosis off) on a throwaway Brain. It then reads `strict_targets` on the birth rows, the arms, TSHUF and the
     posed re-attempt.
   - On seed 9900 (exposed, G3 namespace), ii.xor, 1 epoch:
     - 45 units, 45 birth rows, 45 strict targets, state UNSOLVED;
     - 540 arrivals in 20 slots;
     - every return weight still 0.2 (the return did not learn), so TSHUF refuses as immaterial;
     - every arm gives the same chat answer on QUERY;
     - posed re-attempt 0.0 for both INTACT and NEUTER.

     **This is a floor, not a dev reading.** The return showed no effect on a grown population at this setting.
     12-18 s per seed, which says nothing about i.S0C1's cost.
   - **FINDING (blocks counted D2):** G3's taught path refuses counted D2 as registered.
     - `CANONICAL_PROBLEMS` is ii.xor, ii.twin and c1d, so i.S0C1 is refused.
     - The adapter's default block is `SEED_BLOCK` [9000, 10000); the join contrast's block is accepted only from its
       own caller. So 11430-11455 is refused.

     The honest options:
     - (a) G3's dated amendment adds i.S0C1 (after its own C16-style pass) and names a D2 block, as the join block
       was named.
     - (b) A D2 amendment moves P to c1d or ii.twin and the seeds into a G3-registered block. That gives up D.4's S0C1
       cell, and the amendment must say so as a narrowing.

     `counted_d2_blockers` reports both conditions.
6. The dated amendment for counted D2 is still owed.

## 5c. G3's ruling on counted D2 (2026-12-15 00:24Z, relayed from the G3 thread; both reviewer lenses jointly, read at 0bcc31e5)

**Ruling: option (b), on c1d.** i.S0C1 stays refused, and G3's code is unchanged. Option (a) fails for three reasons:
- the adapter is probe-only (`growth_loop.py:1586`);
- i.S0C1's 8 episodes read as 4 texts, so they fail the pinned item-set check (`growth_loop.py:1594-1600`,
  `test_canonical_adapter_problems.py:46-54`);
- a probe-only S0C1 is c1d without distractors, and its held-out split re-reads taught items.

ii.twin has no held-out split either.

Conditions, carried into the counted D2 amendment (section 5 item 6):
1. The amendment says, verbatim: "PD-R4 is read on c1d, which is not one of D.4's cells; this replaces D.4's primary
   S0C1 cell and narrows connection 6. A MET credits the return path on c1d only and says nothing about S0C1 or D1's
   tuning cell." The answer/attempt narrowing is kept.
2. 11430-11455 are RELEASED as never run and are not reused silently. D2 takes a sub-block inside G3's SEED_BLOCK:
   9520-9543 is PROPOSED (dev 9520-9527, confirmatory 9528-9535, reserve 9536-9543; `D2_DEV/D2_CONF/D2_RESERVE`).
   A digit-bounded `git grep` found only hash fragments. The coordinator claims it on the board, and G3 then writes
   the dated naming line.
3. Reds, with no test edited:
   - `counted_d2_blockers("c1d", block) == []`;
   - the block is disjoint from every `growth_campaign` *SEEDS family, `candidate_lifecycle.DEV_SEEDS` and
     `feed_readout.SCREEN_SEEDS`;
   - i.S0C1 is still refused.

   All are in `tests/test_g5_part_d2.py`.
4. Disclosed:
   - the stack-on c1d positive control is owed;
   - growth is not guaranteed on a seed;
   - the cost per seed is about 59 s grow-dev on c1d (G3's measure).

**A blocker the ruling does not remove (G3's measure: grow_dev, seed 9900, c1d, 1 epoch).**
- 45 units and 4,320 arrivals.
- INTACT == NEUTER on both channels (0.583 / 0.583).
- TSHUF immaterial (0 of 160 slots).
- Feed columns are zero under `PROJECTIONS_TEST_ONLY`.

PD-R4 therefore looks UNREADABLE on any problem until two things are fixed: the feed (a non-zero src feed producer, or
the witness column on this path) and TSHUF materiality (section 5b item 1's open question). Section 5 items 1-4 stand.
No counted D2 seed runs before the amendment that settles both.

## 5d. Feed producer and TSHUF materiality: r4 reads (2026-12-15, two reviewer subagents at 5b24f22c)

**Q2, TSHUF materiality: SETTLED.** Both readers chose an effect-based rule together with a Brain-level planted case.
Built in `time_shuffle(..., tau=ixn.tau)` / `_max_drive_change`.
- **The rule.** The shuffle is material iff some active unit's drive changes by at least
  max(TSHUF_M x theta, 1e-6) at some step t in 1..window. The drive is the afferent PSP sum and tau is the learner's.
- **m = 0.10.** Reader A proposed 0.10 and reader B proposed 0.031 (COMPOSITE_MARGIN). The stricter value is taken.
  The 1e-6 absolute floor (reader B) stops a 1e-15 difference on a 5e-18-threshold planted unit counting as material.
- **Slot share.** It is reported and no longer gated. Reader B showed that with slots about 257 steps apart and
  tau 8 only the newest slot can carry an effect, so a 0.20 share both misses real effects and passes empty ones.
- **Birth staging.** Units whose arrival times the shuffle changes only because they were born later are skipped
  (r3 fold).
- **A failing seed.** Its TSHUF refuses, and its INTACT - TSHUF difference is NOT READ, never a tie and never imputed.
  If fewer than 8 seeds have a material TSHUF, PD-R4 is NOT READ (not NOT MET), and connection 6 is not credited. The
  refused seed and slot counts are reported.
- **The planted case on 11488-11495 is still required.** The effect rule shows that drive moves, not that the answer
  differs from NEUTER.
- **Freezing.** m and the floor are frozen in the counted D2 amendment before data.

**Q1, the feed producer: NOT SETTLED. The readers disagree.**
- **Reader A: F1**, the unit-source shared-admit door with witness-column feeds. Its reason is that this is src's
  own producer.
- **Reader B: F3**, a gated instrument-side witness-column twin. Its reason is that F1 is not doable today: the door
  runs only in port mode with a shared population (`brain.py:7594, 7637`), grow_dev's Brain has port_mode False, and
  the driver lives in tests/. F2 is G3 code, since bind_engine hashes the projections before birth.

**FINDING (reader B, measured on 9900 and 9901, c1d): zero feed is not the only cause, so feed alone does not unblock
PD-R4.**
- Every grown unit has out = 0. Chat drive is the sum of out x psp, so the chat channel is blind to the return
  whatever the feed is. The posed teach never deposits on out.
- The return weights never learn: all 405 rows end at 0.2 +/- 1.4e-14 after 160 events. The cause is not established.
- Grown units do fire without any return (640-864 of 1,440 unit x text pairs). The return shifts 39-78 latencies but
  never switches firing on or off.

**Recommendation sent to the coordinator:** build no feed producer until the G3 / posed owner explains the unlearned
return and the out = 0 chat path. With either cause open, PD-R4 stays unreadable on both channels, whichever producer
is adopted.

## 5e. G3's diagnosis of 5d's finding (2026-12-15 00:42Z, relayed from the G3 thread; both lenses; spy on GrownReturnPort.apply, seed 9900, c1d, at 2bef4de6)

**PD-R4 is NOT READABLE on a plain posed actor as the path is built.** This is not a G3 growth-loop defect, and the
scaffold cannot fix it.
1. **out = 0 is by design.** Units are born with out 0. The only writers of out are the posed `_out_deposit` and the
   chat `chat_grown_deposit`. `_out_deposit` runs only when factory answer == out_v1 (`posed_problem.py:2966-2972`),
   and `answer` is allowed only on composite factories (`:898-920`). A plain actor therefore never deposits on out,
   and with out at 0 the unit-credit route is off as well.
2. **The return cannot learn on a plain actor.** This is structural.
   - The reader's t_post = n_in = 256, so the packet lands at start + 256, while units cross at steps 1-4.
   - The live bind forces per_event (`brain.py:8235`, validator `:982`). Under per_event no pre can come before a
     post inside one event.
   - Every pairing is therefore anticausal at dt of about -252. 0.06 x exp(-252/8) = 1.25e-15, which equals the
     measured max |dw|.
   - The arrival also lands just before the next event's reset, so it never reaches a unit's window.

   Changing the delay, the trace, the answer or the feed does not help.
3. **The minimal fixes belong to the posed/port owners.** Any one of these would do: emit the reader's pre before the
   target window; route the pre through the existing `delivered` path; or amend eligibility r1 Q1. For out, either
   extend out_v1 to plain actors or read D2 on a composite actor. G3 dated this as a (d2) finding on PR 23
   (08c5c4918): the (d2) return-row red is met only on composite actors.

**Consequences for D2:**
- The feed-producer build is HELD (5d Q1 stays open and is moot until this is ruled).
- The coordinator is routing the question to the posed-reader owner.
- PD-P2's MET stands as an instrument positive control on a CONSTRUCTED population whose return was planted to cross
  inside the window. It says nothing about a taught return on a plain actor.
- No counted D2 seed (9520-9543) runs before the owners rule and a dated D2 amendment carries their fix.

## 5f. Posed-path ruling: plain actors' return rows are inert (2026-12-15, `posed-plain-return-inert-RULING-1215.md` on PR 89 c65fd31e)

**The ruling.** Both of the posed thread's lenses recommended option 5, and it was adopted under the Dec 11 rule.
- On a plain actor the return rows cannot learn under eligibility r1, so (d2) reads NOT APPLICABLE ("no in-event
  causal pre"), never NOT MET.
- Reds: R-PLAIN-INERT, with a delivered-pre control that moves the weight by more than 1e-3, and
  R-PENDING-NEVER-LANDS.
- Whether plain return rows should learn at all is open with Luan and the design owners; it would need a Q1 amendment
  with a new marker.

**The D2 choice this forces, for the counted D2 amendment.** Recommended: **composite actors only.**
- Reading plain actors with the return rows excluded measures no return at all, so PD-R4 would trip on structure, not
  on a measured effect.
- On a composite actor the `delivered` route gives an in-event causal pre, and `out_v1` writes out. That is the only
  place a taught return exists today.
- What this costs:
  - G3's taught path (`pose_taught`) grows plain canonical problems only, so a composite D2 population needs a
    construction or driver that does not exist yet;
  - the S0C1 / c1d cell narrows again, to "the return path on a composite c1d actor whose parts are ii.xor and ii.twin,
    grown by G3" (see section 7; ii.twin has no held-out split, which is harmless for a part and disclosed);
  - the 9520-9543 block stays unspent until that design is reviewed.
- The alternative, plain actors with the return rows excluded, is recorded but not recommended. Under it PD-R4 can only
  read NOT APPLICABLE.
- The reviewers' read decides, in the counted D2 amendment.

**PD-P2 is unaffected.** Its planted construction (a plain actor) crossed because its unit threshold is 5e-18, below
the 1e-15 anticausal step. That fact is now DISCLOSED: PD-P2 shows that the instrument's chat channel sees a return
weight that is present. It does not show that a taught return learns on a plain actor, which the ruling says it
cannot do.

## 7. Composite D2 population driver: design r0 (2026-12-15, pre-data; for the readers)

**The composite that exists.** G10's alpha route (`tests/test_g10_alpha_route.py`; `posed_problem.composite_sources`,
the factory keys `composite`, `credit` unit_error_v1, `answer` out_v1) binds:
- **Q = c1d** as a composite actor over the parts **ii.xor and ii.twin**;
- Q's return rows come from the KEYED sources `part:label`. These are the parts' readout answers, delivered at pinned
  offsets inside Q's event through `delivered`. That is the in-event causal pre the plain-actor ruling (5f) found
  missing;
- Q's own labels carry no return row.

c1d is also the problem G3's ruling put counted D2 on, so the composite fits that ruling without moving P again.

**What changes in meaning (must be stated in the amendment).** On a composite, the return is CROSS-ACTOR: the parts'
label neurons feed Q's grown units. D.6's return was the actor's own readout neurons feeding its own grown units.
PD-R4 on a composite therefore asks whether neutering the parts' delivered answers on Q's return rows changes Q's
next answer and next attempt, compared with a time-shuffled delivery. A MET credits the return path only in that
cross-actor form, on c1d.

**Driver r0, option D-a (buildable now, recommended for the dev gate).**
1. Throwaway Brain; parts ii.xor and ii.twin grown by G3's `pose_taught` (plain actors, BATCH9, k 8), on the seed's
   own G3 block seed.
2. Q = c1d bound as a composite (`credit` unit_error_v1, `answer` out_v1 with `m_out` and `out_rule` from the alpha
   row's pinned values). Q's units: Q has no G3 growth path. In r0 they are G10's CONSTRUCTED unit form (born by the
   admission door with a birth row), so `strict_targets` passes on Q's labelled units.
3. Teach Q on its own c1d schedule, through `learn_part_d_episode` with `part_events`.
4. Arms on Q:
   - INTACT, NEUTER (`return_neutered`), ZERO, LATE;
   - TSHUF: the delivered packets are circularly shifted across Q's events by floor(n/2), at the pinned offsets.
     This is the twin replay, because `delivered` is a real route on a composite (5b item 1's posed-channel gap
     closes here).

   Both channels are read: Q's next chat answer and Q's posed re-attempt on c1d's held items.
5. Dev gate on 9520 only, before anything else. All of these must hold:
   - Q's return weights move past 1e-6;
   - out is above 0 on some unit;
   - TSHUF is material by the effect rule;
   - INTACT is not equal to NEUTER on at least one channel.

   If any fails, STOP and amend; no counted seed runs.

**Option D-b (owed, not buildable today).** Q's units GROWN for c1d by a composite growth path. That needs G3/G10 code
(pose_taught grows plain canonical problems only). r0 does not wait for it. A MET under D-a is labelled
"constructed Q units, grown parts".

**Still owed after r0:** the posed-channel positive control (11526-11533) on the composite, which `delivered` now makes
buildable; the counted D2 amendment, which freezes m, the floor, the population clause, the cross-actor narrowing
and the D.4 cell change; and the cost per seed, measured on the dev seed.

## 7a. Composite driver r1: the readers' rulings (2026-12-15, two reviewer subagents at c12776f9)

**Q1 is SETTLED: composite actors only.** Both readers recommend it, and it is adopted under the Dec 11 rule. On plain
actors (d2) is recorded as NOT APPLICABLE ("no in-event causal pre"), which is not a NOT MET. Reading plain actors with
the return rows excluded would guarantee no answer.

**Section 7 r0: CONFIRM WITH CHANGES from both readers.** r1 below supersedes r0 wherever they differ.

Reader B's probes (throwaway homes, seeds 9901-9903, non-port Brain) found:
- D-a builds. pose_taught grew ii.xor and ii.twin (45 units each, UNSOLVED at 1 epoch), and then a composite out_v1 c1d
  bound on the same Brain with no fault and taught through `part_turns`.
- The door fills `delivered` from the parts' answers; a caller cannot supply it.
- Q learns only from a NONZERO start. With keyed weights at 0 nothing moves (no out means no role means no credit).
  At 0.3 over 40 teaches, |dw| = 0.053 and out = 0.12. With `return_neutered` set on a teach, |dw| = 0.

**r1 arms on Q. The posed re-attempt is the ONLY channel.**
- A composite is never published to chat (PUBLISH_COMPOSITE_REFUSED), so D.6's "next answer" leg is NOT APPLICABLE on
  Q.
- **INTACT.** Q as taught.
- **NEUTER.** Q's keyed return weights are zeroed on a rolled-back copy for the read. This is instrument-side, with no
  schema change. `return_neutered` cannot neuter delivered packets on a read (`grown_code.py:514-533`).
- **RESET.** Q's keyed weights are restored to their pinned bind values w0. This separates the TAUGHT return from the
  constructed wiring: a MET needs INTACT to differ from RESET as well as from NEUTER.
- **TSHUF, named "answer-shuffled delivery".** The parts' `part_turns` episodes are circularly shifted across Q's
  events by floor(n/2). It permutes WHICH answer is delivered, at the fixed pinned offsets (2, 2). It is not a timing
  shift, because a composite refuses other offsets. The amendment must say that D.6's time-shuffle has no timing form
  on a composite.
- **LATE is dropped.** The pinned offsets refuse it.

**Pinned before 9520 runs (frozen in the counted D2 amendment):**
- w0;
- m_out (the tests' 0.05 is a fixture value);
- the parts' teach epochs;
- the effect-materiality m 0.10, and the 1e-6 floors of materiality and of the gate.

**Q's unit form.** Q's units are BORN through the admission door with a birth row (origin "born", as the test's `_bind`
path does), with unit ids that do not collide with the parts' ids. `strict_targets` therefore passes on c1d's labelled
units. G10's constructed form, which has no birth row, is not used.

**Narrowing, verbatim in the amendment.** "A MET credits connection 6 only in CROSS-ACTOR form: the parts' (ii.xor,
ii.twin, grown by G3) delivered answers on a composite c1d actor's born-constructed units, read on the posed re-attempt.
It credits nothing for an actor's own readout feeding back to its own grown units, nothing for S0C1 and nothing for
D1's tuning cell."

The section 4 population clause ("GROWN by G3's loop, not a constructed one") is REPLACED for Q's units by this form. A
counted MET differs from PD-P2 in two ways: it needs INTACT to differ from RESET (a TAUGHT return, measured against
its own bind values), and the parts are grown.

**Seeds.**
- The dev gate runs on exactly 9520, for the parts and for Q.
- It runs only after the board claim (SEEDS.md line 159, per the coordinator) and G3's dated naming line.
- 9520 is SPENT by the gate and never counts. A failed gate is reported and never re-rolled. A re-gate after an
  amendment uses 9521 onward.
- The confirmatory seeds 9528-9535 stay clean.

**Gate (r1).** All of these must hold:
- Q's keyed weights move past 1e-6 from w0;
- out is above 0 on some unit;
- TSHUF is material by the effect rule;
- INTACT is not equal to NEUTER, and INTACT is not equal to RESET, on the posed re-attempt.

If any fails, STOP and amend.

**Still owed:**
- the planted TSHUF case (11488-11495);
- the posed-channel control (11526-11533), now buildable on a composite;
- D-b (Q's units grown by a composite growth path).


## 7b. Composite driver built; dev finding: the gate cannot pass today (2026-12-15, fixture seeds 9901-9903)

*(2027-01-01, G5, A + B: `composite_dev`, `teach_q`, `_part_answers`, `q_gate` and `_label_free` are deleted. Its gate let a part pass with 12 of 16 right. The counted D2, `compose_dev`, has the same release bar but also needs every item of both parts right, before the lessons and at the read (`parts_exact`), else the seed is NOT READ. Main before the first batch after 33 has the code.)*

**Built** in `g5_part_d2.py`, DEV ONLY: `composite_dev(seed)`.
- The parts ii.xor and ii.twin are grown through G3's taught path (`_pose_part`, the code grow_dev used).
- Q (c1d) is bound with units BORN through the admission door. The birth rows are in the grower's ledger, and the
  ids sit above every id ever born.
- Every keyed source `part:label` is attached at w0 = 0.3.
- Q is taught Q_TEACHES = 40 episodes through `part_turns`.
- The arms are read on the posed re-attempt by cold held reads (`read_held`, no event, rolled back):
  - INTACT;
  - NEUTER (keyed weights 0) and RESET (keyed weights w0), each on a rolled-back copy;
  - TSHUF, answer-shuffled delivery (`shuffled_delivery`).
- `delivery_effect` applies the r4 effect rule to the delivered drive.
- `q_gate` is 7a's gate.
- The reds are in `tests/test_g5_part_d2.py`: shuffle, effect, gate clauses, a refused seed, and one pool run that
  checks born Q units and the restored weights.

**Measured** on fixture seeds 9901, 9902 and 9903 (G3's namespace, exposed). Each seed took about 37 s at one part
epoch; 9901 also ran at 4 epochs and took 55 s.
1. **Both parts are UNSOLVED and answer ONE constant label on every episode.** On every seed, all 48 of c1d's future
   episodes get one delivered pair: (GOAL, GOAL), (SAFETY, EXPLORE) or (GOAL, GOAL). 9901 at 4 epochs is the same.
   The grown units' feed is zero (G3's test-only projections), so a part's answer is its reader's single default.
2. **Q's taught return only depresses the one delivered pair.** Those two keyed weights went from 0.3 to 0.0, 0.026
   and 0.001; the other 16 stay at w0. The out tables grew (max out 0.37, 0.21 and 0.30).
3. **On every seed, all four arms give the same answer at every probe.** Accuracy is 0.5, 0.5 and 0.0. TSHUF is
   immaterial: slot share 0 and drive change 0, because the parts never vary.
4. **The CONSTRUCTED wiring reaches Q's drives but not its answers; the TAUGHT return reaches neither.** (Corrected in
   7c.) On 9901, keyed weights at 0 versus at w0 = 0.3 (NEUTER versus RESET, i.e. the bind-time wiring) move the label
   drives by about 0.03 to 0.09. The reader's own top-two margin is 0.13 to 0.22, so the argmax does not move. Teaching
   drove the delivered pair's weights to 0.0, so INTACT and NEUTER are bit-identical even at the drive level (code
   lens). Weights of 1.0 and 5.0 read the same as 0.3, because the unit spikes once.

**Consequence.** On every fixture seed the 9520 gate would FAIL on `tshuf_material`, `intact_ne_neuter` and
`intact_ne_reset`. A failed gate is never re-rolled. So **9520 stays unspent** until both of these are addressed:
- **(A) Informative parts. This is a precondition.** With constant part answers, any shuffle of WHICH answer is
  delivered is a no-op by construction. The parts need a nonzero feed (the open feed-producer row with the G3/posed
  owner) or solved parts. More part epochs did not help on 9901.
- **(B) The read level of the arm clauses.** Answer-level clauses cannot see a return whose drive change is under the
  reader's margin. Proposed (this thread's view, for the readers): the gate's INTACT-vs-NEUTER/RESET clauses read Q's
  grown drive term (`grown_drives`, the one expression the read already adds), with the same effect floor. The answer
  level is reported. A raised out band is the other lever, but it changes Q's construction.

Nothing here is a D2 claim. Seeds 9901-9903 are exposed fixture seeds in G3's namespace, and none of 9520-9543 ran.


## 7c. Reads of 7b (2026-12-15, two fresh reviewer subagents at 5c47efd9): both CONFIRM WITH CHANGES

**Code lens.** The arms, the rollback, the door pairing (`read_held` == `compose_held_read`) and the born units are
right. The 7b numbers reproduce exactly. The finding is real and is not an instrument bug: the read does include the
grown drive term. No HIGH findings. Folded:
- **M1.** `delivery_effect` now follows `_max_drive_change`: the peak over t in 1..window of the PSP-scaled keyed
  change at the pinned offsets, each ACTIVE unit against its own bar max(0.10 theta_u, 1e-6).
- **M2.** Item 4 is reworded above. INTACT == NEUTER is exact on 9901.
- **M3.** Three mutations escaped the reds; each now has a red:
  - swapped NEUTER/RESET: `rec["arm_weights"]` is derived from the one arm table and pinned in the pool red;
  - an ignored override: a stub-actor red on `q_reattempt` (override read on a copy, restored after);
  - pairing off by one: a stub-brain red on `_part_answers`.
  I re-ran the last two mutations and each red now fails.
- **Lows.** `evals=3` is commented as a fixture value. The door-parity check must be re-run once the parts vary.

**Plan lens rulings.**
1. **Hold 9520. (A) is a precondition and is now CHECKED on the seed.** `q_gate` has a `parts_informative` clause
   (each part gives at least 2 distinct answers over Q's read events), with a red.
2. **(B) is NOT adopted.** 7b's (B) is superseded. D.6 and Part D word PD-R4 as the "next answer and next attempt".
   A drive change under the argmax changes no attempt, and at drive level INTACT-vs-RESET would certify
   `weights_moved` arithmetic. **The counted PD-R4 contrast stays at answer level.** A drive-level read may appear only
   as a SENSITIVITY clause (the return can move Q's pre-argmax drive). It needs a named floor, and it is credited
   under that name, never as "next attempt".
   - **The construction levers, pinned pre-data in the counted amendment:** m_out (fixture 0.05) and Q_UNITS (1).
     Any value chosen on fixture seeds is disclosed as tuned on exposed fixtures.
   - **Not levers:** larger w0 (the unit spikes once at 0.3, 1.0 and 5.0) and more teaches (the delivered pair is
     already at about 0).
3. **The label for today's state.** A counted D2 read today is **NOT READABLE** (5d's TSHUF rule: constant parts
   make the shuffle a no-op), **not NOT MET**, and it carries no red on connection 6.
   - The "solved parts" route of (A) may not be reachable: G3 c16 has c1d and i.S0C1 UNSOLVED at 9200 epochs on
     9901/9902 (g3-c16 rows-horizon.jsonl). It would also change the population, and that would be disclosed.
   - The fixture seeds 9901-9903 are G3's c16 counted seeds, already run; here they are exposed dev seeds only.
4. **Wording.** The design draft is clear of the null-gate phrase. The frozen plan's own lines are left as they are,
   and the counted amendment paraphrases them rather than quoting them.

**What D2 waits on.** Parts whose answers vary across Q's events. That is the feed-producer row with the G3/posed
owner (the grown parts' feed is zero today). After that come the m_out/Q_UNITS choice on fixtures, then the counted
amendment, then 9520.


## 7d. Which parts? Settled: hold counted D2 (2026-12-15, two fresh reviewer subagents at e0d5f5c2)

**Evidence.**
- The fed-unit join thread's probe (/mnt/project-files/fed-unit-join/PARTS-FEED-PROBE-1215.md, seed 9901): a
  non-zero B2 join-law feed left composite_dev unchanged. Each part still gave one answer, and its reader was unsolved.
- This thread's probe (seed 9901, exposed dev seed): CONSTRUCTED parts (`_bind`, origin constructed), taught directly
  for 6 epochs, each answered ONE label on all 16 future episodes after every epoch. The label drifted from epoch to
  epoch. ii.twin split 8/8 once.
- The code lens (seed 0) found that the features DO vary (4 distinct codes per part, one per text), so the probe is
  not an artefact. The reader barely sees the difference, for two reasons:
  - **The PSP kernel.** With t_post 256 and tau 8, only about 36 of 256 synapses have PSP above 0.01: the latest ranks.
    For ii.xor, the label-relevant word pair sits at latency 165 or less, where PSP is about 1e-5.
  - **Per-neuron offsets.** Each label neuron's offset (weight sum about 76, drive about 2.2) spreads the labels by
    0.18, while one label's drive moves by at most 0.006 across inputs. The top-two margins after teaching are 0.0001
    to 0.018.
- This is consistent with AMD-5's mechanism; it does not prove it. The parts' grown units add nothing, because
  PROJECTIONS_TEST_ONLY keeps the feed at 0 outside pytest.

**Ruling (plan lens; code lens concurs on the facts): option (c).**
- **Counted D2 is held.** PD-R4 stays **NOT READABLE**, not NOT MET, with no red on connection 6. **9520-9543 all stay
  unspent.** The `parts_informative` clause is unchanged, and a failed gate is never re-rolled.
- **(a) G3 growth that solves the parts** stays allowed as a release route, but nothing waits on it. c16 left the
  parts unsolved at 9200 epochs, and feed does not help.
- **(b) planted or oracle part answers are NOT counted D2.** With the parts planted and Q's units constructed, nothing
  grown would remain. That construction is the registered **posed-channel positive control** (block 11526-11533,
  design 5.2). It is built in composite_dev by delivering planted answers through `read_held(parts=...)` in place of
  `_part_answers`, about 10 lines, with no engine edit. It may claim only what P2.4 allows PD-P2: the instrument sees
  a cross-actor posed-channel return on a constructed population. Its record says it measures Q reading the delivered
  answers, not the parts answering.
- **Release condition (named in the counted amendment).** `parts_informative` must pass on a fixture seed under the
  posed reader that is live at the time. The landing of any particular reader row does not count. If the posed reader
  changes:
  - every arm uses the same reader;
  - the change is disclosed;
  - 7c's door-parity check is re-run.
- **Housekeeping.** Design :66's `posed_problem.py:92` cite is stale on e0d5f5c2; refresh it in the amendment.

**Owner of the release.** The posed reader's encoding (the PSP window over rank latencies, and the per-neuron offsets)
belongs to the posed reader / readout-encoding row, not to G5. This thread does not edit engine code.


## 7e. Posed-channel positive control: built (2026-12-15, pre-data for block 11526-11533)

**Construction (`posed_control_seed`, `g5_part_d2.py`).** Each seed runs on a private throwaway Brain.
- **The parts.** The parts ii.xor and ii.twin are bound as plain CONSTRUCTED actors with one silent unit. They exist
  only so Q can bind; their own answers are never read. G3 grows nothing here, so the block seeds need not sit in
  G3's SEED_BLOCK.
- **Q (c1d).** Q has one CONSTRUCTED unit per label:
  - each unit's out is one-hot at PC_OUT = 4.0 on its own label;
  - every keyed source `part:label` is attached to its label's unit at PC_W = 1.0;
  - there is no teaching.
- **The planted (oracle) answers.** On Q's read event j, both parts' answers are delivered as event j's own probe
  label.
- **The arms**, on Q's posed re-attempt by cold held reads:
  - INTACT;
  - NEUTER, with the keyed weights at 0 on a rolled-back copy;
  - TSHUF, with the delivered labels circularly shifted by n//2.

**MET rule (per seed).** All four clauses must hold:
- INTACT's answers equal the delivered labels at every event;
- TSHUF's answers equal the SHIFTED delivered labels at every event;
- TSHUF's answers differ from INTACT's;
- NEUTER's answers differ from INTACT's.

The block is MET iff all 8 seeds are MET. There is no majority rule, as for PD-P2. A failed seed is recorded with its
failed clauses and is never re-rolled.

**What a MET claims.** Only that this instrument sees a cross-actor return on Q's posed re-attempt on a constructed
population with planted part answers (P2.4's reach for PD-P2, on the posed channel). It credits nothing to D.6,
PD-R4 or connection 6. Its record carries AMD-5's instrument limit.

**Tuned on fixtures (disclosed).** At PC_OUT = 1.0, 7 of the 8 fixture seeds (261100-261107) were MET. 261102 failed:
INTACT 0.83, because the reader's own drive margin beat the planted unit on some events. At 4.0, which is the
canonical out band (out_w_max), all 8 are MET:
- INTACT 1.0 on every seed;
- NEUTER 0.0 to 0.58;
- TSHUF 0.25 to 0.67.

A seed takes about 12 s.

**Run (after the dated amendment freezes the rule above, and the lead's go):**
`python -m snn_data_lake.instruments.g5_part_d2 --posed-control 11526 11533 --out F --lead-go --go-ref R --board-ref
SEEDS.md:158`. The mode is refused unless it gets the whole block, a clean tree at a known HEAD, and the go and board
references. The records are fsynced per seed, and the read is refused if the live lake changed.


## 7f. Reads of 7e (2026-12-15, two fresh reviewer subagents at c1d34ffe): both CONFIRM WITH CHANGES

**Code lens.** The control's answers come from the keyed return. NEUTER really silences the units, and `--planted`
behaves as before. Mutations were caught except for three, which are now covered by reds at 3e0408c4:
- `--posed-control` mapped to the PD-P2 block;
- `read_pc` with `any` in place of `all`;
- main's printed read swapped.

Further folds: the mode is recorded in the header and payload, a mode flag must be the FIRST argument, an empty range
is refused, and a close fault never replaces a built record. The refusal text names "PD-P2 planted" again.

**Plan lens.** The control is adequate for design 5.2. Clause 2 (TSHUF follows the shifted labels) is the one that
separates a return from a correct answer. PC_OUT 4.0 is acceptable as disclosed pre-data tuning. Folds:
- NOT MET halts counted posed-channel D2;
- the omitted RESET arm is registered, not silent;
- the neuter-flip count and the shift share are reported;
- a reader change voids the reach.

The plan lens's amendment text is appended to the frozen plan as D2-PC (code sha pinned at 3e0408c4). The docstrings
now cite 7e. The board line (SEEDS.md 158) is not in this worktree; its run's board ref must be verified on the
board.


## 7g. The stricter release check in q_gate (2026-12-15; T131 posed-reader ruling r1, both lenses)

Source: /mnt/project-files/t131/POSED-READER-INFORMATIVE-DESIGN-R0-1215.md, section r1. Its joint ruling replaces
`parts_informative` alone as the release bar. `part_release` applies it per part, over that part's own held events
(cold held reads of its future split's probes, n >= RELEASE_N = 16). All four clauses must hold:
- **(a)** at least 2 distinct answers;
- **(b)** accuracy >= chance + 0.25, i.e. 12/16 at chance 0.5 (exact binomial p 0.038). Chance is 1 / the number of
  distinct true labels;
- **(c)** the same part grown from the SHUFFLED-label schedule (`shuffle_schedule_labels`: every label permuted across
  the whole schedule by a seeded draw; texts, roles and order unchanged), on its own throwaway Brain and read on the
  true labels, scores <= chance + 0.125;
- **(d)** the median top-two drive margin is >= 0.05. Margins come from the learner's capture seam, set per read.

A missing measure fails its clause (fails closed). `q_gate` gains `parts_release` beside `parts_informative`.

**Fixture 9901 under R (today's posed reader).** Both parts fail (a) and (b): accuracy 0.5 = chance. They pass (c)
(shuffled 0.5 and 0.0) and (d) (median margins 0.076 and 0.068). So the margin clause alone does not show
information; the other clauses carry that. A seed takes about 56 s with both twins.

**Pin hazard.** This changes `g5_part_d2.py`, so the file no longer hashes to D2-PC's pin (89735ee0...). **The
posed-channel control block 11526-11533 runs ONLY from b41d7088**, as PD-P2 runs only from 6b722b36. A run from a
later head records a different `code_sha256`, and its read is void under D2-PC.

**7g reads (two fresh reviewer subagents at 1d733957): sound as built, faithful to r1 (a)-(d). Folded:**
- **The pin is now in code.** `main` refuses `--posed-control` for non-fixture seeds unless this file hashes to
  D2_PC_PIN (89735ee0...). That pin is b41d7088's file, so every later head refuses the block. The pinned file itself
  is untouched.
- **Margins fail closed.** A held read with no drive capture now refuses the seed, and so does a capture whose argmax
  is not the answer. This replaces a quietly shorter median.
- `q_gate` fails `parts_release` if the per-part set is not exactly Q_PARTS.
- **Reported, not gated:** the twin's share of answers outside the task's labels. A twin under R answered ATTENTION
  on all 16 reads of ii.twin on 9901, scoring 0.0, so (c) is one-sided.
- **New reds:** chance comes from the true labels; the twin is grown with `shuffle_labels=True`; the block is refused
  at a non-pinned head; `parts_release` is missing or empty.
- **Reading of "Q's held read events".** Each part's own 16 future probes are read. Q's 48 read events repeat these
  same 16 reads three times (`f[j % 16]`), so (a) and (b) give the same result, and n = 16 is the honest count.


## 7h. The release check with E.S1 parts: NOT released (2026-12-15, dev, fixture seeds 9901-9903)

**Setup.**
- Branch `claude/g5-d2-es1-1215`, stacked on PR 93 (head 9f116a8c, T131's posed event reader) with PR 91 merged in.
- `composite_dev`, `_pose_part` and `shuffled_twin_accuracy` gain `reader_code`. It marks the PARTS' posed reader and
  their shuffled twins' reader as `event.v1/raw`. Q keeps the incumbent, since a composite refuses the marker.
- Rows and scripts are in `g5-d2-es1-dev-1215/`. All seeds are exposed G3-namespace fixture seeds; no counted seed ran.

**Results.**
- **Parts grown by G3, read by E.S1** (`composite_dev(9901)` at part epochs 1, 4 and 8):
  - the release fails at every epoch count;
  - ii.xor answers one label at every epoch count;
  - ii.twin gives 3 distinct answers at 1 epoch, at chance, and one answer at 4 and 8 epochs.

  The gate fails on parts_informative and parts_release, and on the NEUTER/RESET clauses. TSHUF is material only at
  1 epoch.
- **Constructed parts with E.S1, taught directly** for 60 epochs through `learn_part_d_episode`:
  - **ii.xor** answers ONE label (GREET, acc 0.5) from epoch 15 on, on all three seeds.
  - **ii.twin** learns on 9902 and 9903 (8/8 split, acc 1.0 from epoch 15). On 9901 it stays at GREET x16.
- **Comparison with T131's probe.** The probe (reader-probe-1215: Part D cell walk, no Brain) found E.S1 informative in
  6/6 cells at 60 epochs. Through PR 93's posed path, ii.xor is informative in 0/3 and ii.twin in 2/3.

**Reading.** As built in PR 93, E.S1 does not release D2 on these fixtures: ii.xor fails (a) and (b) on every seed.
There are two candidate causes, both for the reader owner and not decided here:
- the posed path's teaching or features differ from the probe's cell walk (the reservoir's every-tick pool versus the
  cell's pool, or the arm's own teach rule);
- ii.xor needs more than the probe's setting.

Counted D2 stays held. No bar is loosened.

## 7j. Counted D2 on the released order code: draft r0 for the readers (2026-12-15, pre-data; PR 95)

**What changed since 7h/7i (7i is on PR 91 f2fc1c70).**
- **Reader.** T131 RELEASED the order code `event.v2/ticks4` (K=4) on its second attempt. Its counted check ran on
  50460-50467 (SEEDS.md line 163): 16/16 cells at 1.0, pooled shuffled 0.469 (PR 93 86ce00f5e, `order-code-k4-1215/
  run-50460/RESULT-1215.md`). Citation form: "second attempt; K=2 NOT RELEASED on 50452-50459 (line 162)". The src pin
  is 1b654637b. PR 93 bf304383 is merged here, and its src is byte-equal to the pin. This branch also carries G3 (PR 23)
  and G5 code, so the run head is this branch, not the pin, and that is disclosed.
- **Teaching.** The parts are taught by `label_margin_v1` plus band: m_r = D1 per active line, the registered teach
  cap, and the canonical band (`_pose_part` sets these for any `ORDER_CODES` reader). Such parts are not
  RSTDP_BRAIN-tuned and earn no connection-5 credit.
- **Budget.** G3's composite budget (PR 23 1c769d9bc; rule 53e49181b, folds 469062d36 and 5964ac1ef). `composite_dev`
  calls `_open_composite`, which runs `ledger.open_composite("c1d", [(ii.xor, n), (ii.twin, n), (c1d, n)])` with n
  taken from `n_teach_codes(seed)`, before the first part is posed. The composite row is copied into the record. G3's
  seven conditions are carried into the amendment verbatim:
  - cite 53e49181b and 5964ac1ef;
  - call open_composite before the first part;
  - copy the composite row;
  - VOID a run whose bound parts differ from the row;
  - every budget is `first`, not beta, with no claim about sequence budgeting or beta;
  - a member that never solves leaves every later open on that ledger refused for its life;
  - a composite ledger is never an (h) seed.

  The earlier `v2pre` pre-open stays dev-only.
- **Release clause (c), pooled.** `part_release` now REPORTS the per-seed shuffled clause instead of barring on it. The
  block reader `pooled_shuffled` passes iff 16 cells (8 seeds x 2 parts) are present and their mean is < 0.625,
  matching T131's bar. (a), (b) and (d) stay per seed and per part.
  - **OPEN (Q-c).** The shuffled TEACHING differs. Mine permutes the labels across the whole schedule
    (`shuffle_schedule_labels`); T131's draws a fresh random label per teach episode. T131 sized the 0.038 null
    false-fail rate for its own form. Should D2 adopt T131's form, or keep mine and disclose it?

**Dev rows (exposed 9901-9903, parts at 8 epochs, i.e. a 64-epoch schedule; `g5-d2-es1-dev-1215/rows.txt`).**

| seed | parts (units) | part release | Q gate | INTACT / NEUTER / RESET / TSHUF | TSHUF effect |
|---|---|---|---|---|---|
| 9901 | SOLVED 18 / 18 | both pass (acc 1.0, margins 11.9 / 13.6, shuffled 0.5) | pass | 0.083 / 0.167 / 0.0 / 0.104 | 0.10, material |
| 9902 | SOLVED 18 / 9 | both pass (margins 10.8 / 9.5) | FAIL (tshuf_material, intact_ne_neuter, intact_ne_reset) | 0.5 / 0.5 / 0.5 / 0.5 | 0.0 |
| 9903 | SOLVED 18 / 9 | both pass (margins 7.6 / 10.7) | pass | 0.542 / 0.583 / 0.5 / 0.521 | 0.19, material |

- About 2 min per seed in the cloud (3 seeds in parallel).
- The parts are now informative on every dev seed. The remaining risk is Q.
- Q keeps the incumbent reader R, because a composite refuses `reader_code`. This is disclosed: the order code is the
  PARTS' reader only.
- 9901's INTACT accuracy is BELOW chance. c1d's label is independent of its parts (7i), so a MET means "changes, not
  helps", exactly as 7i requires.

**Questions for the readers (r0).**
1. **Gate yield.** Q passes 2 of 3 dev seeds. Under 5d, "fewer than 8 material seeds = PD-R4 NOT READ", so the chance
   that 8/8 confirmatory seeds are material is about (2/3)^8, roughly 4%. Options:
   - (i) run as frozen and expect NOT READ;
   - (ii) a pre-data change to Q's levers (Q_UNITS, m_out), checked on 9901-9903 only, then pinned;
   - (iii) a pre-data reserve rule (a seed with immaterial TSHUF is replaced from 9536-9543, at most N times, and
     counted as reported).

   Recommendation: (iii) with N = 4, plus (ii) only if a lever change is measured first.
2. **The counted PD-R4 MET rule, which has never been frozen (proposed).**
   - Per confirmatory seed: TSHUF material, INTACT's answers differ from NEUTER's on at least one held event, and
     INTACT's answers differ from RESET's on at least one held event. Answers are compared event by event, not as
     accuracies.
   - Block: MET iff every counted seed (8) meets that, the pooled (c) passes, and every part on every seed passes
     (a), (b) and (d).
   - Any part failing release makes that seed NOT READ (replaced under Q1's rule), never NOT MET.
   - The headline is "changes, not helps".
3. **Pins to freeze.** Q_W0 0.3, Q_M_OUT 0.05, Q_TEACHES 40, Q_UNITS 1, parts epochs 8 (schedule 8 x 8), units 135,
   TSHUF_M 0.10, floors 1e-6, the reader code `event.v2/ticks4`, and the code sha at the amendment commit.
4. **Seeds.** Unchanged from 7a: the dev gate on 9520 only (spent, never counted), confirmatory 9528-9535, reserve
   9536-9543 (SEEDS.md line 159). The run is short (about 2 min per seed), so it is a cloud run.
5. **Fresh D2-PC.** The reader change voids D2-PC's reach. I recommended DROPPING the b41d7088 run, which keeps
   11526-11533 unspent, and re-pinning the control to the new code sha by a dated amendment (PC.3). If that run has
   already gone, a fresh block is owed instead.

## 7k. Reads of 7j (2026-12-15, two fresh reviewer subagents at 8abff90e): both CONFIRM WITH CHANGES

**Code folds, built (this commit).**
- The shuffled twin of an order-code part is taught in T131's form, `shuffle_schedule_labels_t131`: a fresh
  `Random(seed+7001)` choice of GREET/GOAL on each teach episode's last turn, in schedule order. It refuses other label
  pairs. Residual differences, disclosed: T131 shared one rng across both parts on one Brain, while D2 grows one twin per
  part on its own Brain; D2's twin goes through G3's loop, which stops early on a validation solve (that fails closed).
- `pooled_shuffled` now needs exactly 16 cells, each with n == RELEASE_N. A cell with any answer outside the task's
  labels fails the pool. The caller names the 8 read records; no src caller exists yet.
- `composite_dev` writes `void` on a LedgerError (COMPOSITE_BUDGET_MISMATCH or a refused open) instead of crashing.
- The record carries each member's open budget, n_codes, state and spend, at open and at the end, plus `first`.
- `_open_composite` adds pose_taught's two guards: `_refuse_live_home`, and a refusal on foreign ledger values.
- `_bind_q` opens with `n_teach_codes(seed)`.
- An identity shift (slot_share 0) is never material.
- Reds: T131 shuffle form; pooled bars; identity shift; open-before-first-pose plus VOID on mismatch.

**MET rule, r1 (plan lens HIGH 1-2; supersedes 7j Q2).**
- **Preconditions per seed.** Parts (a), (b), (d); weights_moved; out_positive; TSHUF material; no refusal or raise. A
  seed failing any precondition is NOT READ and is reported.
- **Block preconditions.** 8 read seeds, and pooled (c) over exactly those 8. Otherwise PD-R4 is NOT READ.
- **MET.** Given the preconditions, MET iff on all 8 seeds INTACT's answers differ, event by event on the posed
  re-attempt, from (i) NEUTER's, (ii) RESET's and (iii) TSHUF's, on at least one held event each. (iii) is the frozen
  red's "against the time-shuffled return", here in answer-shuffled form. Otherwise NOT MET: a red on connection 6 in
  cross-actor form only. Report per-arm accuracy, the count of differing events per contrast, and Q's margins there.

**FINDING that blocks the counted read (code lens HIGH 1, reproduced on 9902).**
- Q's one unit is active and the shift is not the identity (slot share 0.75).
- All four DELIVERED keyed sources ended at exactly 0.141151, a uniform move of 0.1588 from w0 0.3. The 14 undelivered
  sources stayed at 0.3.
- Every answer swap therefore changes drive by 0, and Q answers GREET in every arm.
- Reading (not measured): Q's update does not depend on WHICH answer arrived. That is expected: c1d's label does not
  depend on its parts (7i), so no answer-specific return exists to learn. Materiality on 9901 and 9903 then comes from
  imbalance in the delivery counts.

**What the finding means for 7j Q1 (gate yield): the readers differ.**
- **Plan lens.** Option (iii) with N = 8, in ascending order (P of 8 read seeds is about 0.95 at p = 2/3), with the
  selection disclosed. Reject (ii) as tuning on exposed seeds.
- **Code lens.** (iii) selects seeds on noise, a selection effect. (ii) helps only if a lever breaks the symmetry.

This thread's recommendation: **HOLD counted D2 on c1d.** A MET selected from count noise would say "the delivery count
changed Q's drive", not that a taught return exists. A fair PD-R4 needs a composite whose label DEPENDS on its parts'
answers, so that an answer-specific return can be learned. That is a G10 / composite-design question, routed through
the coordinator. 9520-9543 stay unspent.

**D2-PC (plan lens MED 5; supersedes 7j Q5).** PC.3 requires a FRESHLY REGISTERED block, so 11526-11533 cannot be
re-pinned. When counted D2 is ready:
- claim a fresh block;
- freeze a D2-PC' amendment pinned to the run file's sha256;
- run it before any confirmatory seed.

11526-11533 are either run from b41d7088 under their own reach or released as never run by a dated line. 11488-11495
(the planted TSHUF case) gets the same treatment.

**Carried into the eventual amendment (plan lens MED 6-8, LOW 9):**
- the pins listed by the plan lens, including the file sha256 and the reader-src equality with 1b654637b;
- 5c condition 1's sentence and 7a's cross-actor narrowing, verbatim;
- "next answer" is NOT APPLICABLE on a composite;
- the door-parity re-run (test_posed_order_code_door_k4.py) at the run head;
- "Q reads under R; the order code is the parts' reader only";
- the label "born-constructed Q units, G3-grown parts";
- the 60-vs-8 epoch, population (constructed vs G3-born) and path (direct vs loop) differences from the reader's
  certified form;
- the exact citation "second attempt; K=2 NOT RELEASED on 50452-50459 (SEEDS.md line 162)";
- G3's seven conditions and its disclosures (the author knew 9901's spends; the (h) point 10 refusal is not built).
## 7i. Amend Q's parts, or wait? Settled: hold D2 and start an order-carrying-code row (2026-12-15, two fresh lenses)

**Input.** The reader owner's gap note (PR 93 bce281c30, docs/handoff/readout-encoding/event-reader-gap-1215/GAP-1215.md)
gives two causes:
- posed binds teach by scalar reward, which locks E.S1 onto one answer. With label teaching (label_margin_v1),
  ii.twin reaches 1.0 on 9901-9903;
- ii.xor is a word-order problem, and E.S1 drops order.

The 7g release needs both parts to pass.

**Ruling (plan lens; the code lens's facts agree): (B).** Counted D2 is held: PD-R4 is NOT READABLE (not NOT MET), and
9520-9543 stay unspent. An order-carrying-code row is opened, owned by the reader/T131 thread.
- **(A) cannot be a PD-R4 read under the frozen plan.** No second G3-grown part exists: CANONICAL_PROBLEMS is ii.xor,
  ii.twin and c1d (growth_loop.py:1491), and c1d is Q itself. G3 already ruled against adapting i.S0C1 (5c). With one
  plain part, a born-constructed Q and a label-taught ii.twin, almost nothing grown remains. 7d(b) places that next to
  D2-PC, so it needs its own row, not PD-R4.
- **Code-lens facts that bind any later D2 amendment:**
  - **c1d's label does not depend on its parts.** It is p^q over c1d's own P/Q words (taught_problems.py:88-94), and
    the parts are paired with Q's events only by index. On 9901-9903, all 8 (xor label, twin label, c1d label)
    combinations occur. So a MET can show only that the return CHANGES Q's answer, never that it HELPS. Every D2
    amendment must say this. A composite whose label is built from its parts' answers would need new problem code
    and a G3 ruling; that is noted for the plan owner, not built here.
  - **ii.twin is order-only too.** Every item has the same 4 words. Its 1.0 under label teaching comes from small
    differences in the reservoir's recurrent activity, not from which words appear. It is also a read of taught items:
    ii.twin has no held-out split, so this is disclosed. The order-carrying row therefore matters for both parts.
- **What the new row must carry:**
  - the cause (order-only problems; E.S1 drops order);
  - the proposed code, with labels never reaching it;
  - pre-data reds:
    - the four ii.xor orders give distinct held percepts on 9901-9903;
    - release (a)-(d) passes for BOTH parts under the posed path's teaching form (label_margin_v1 named);
    - the shuffled twin is grown with `shuffle_labels=True`;
  - its own seed block;
  - 7d's reader-change duties: the same reader in every arm, disclosure, and a re-run of 7c's door-parity check;
  - a fresh D2-PC block (PC.3: a reader change voids D2-PC's reach).
- **What the later D2 amendment must carry:**
  - the reader, its hash and its teaching form;
  - "label-taught parts earn no connection-5 credit";
  - the narrowing reworded to "(ii.xor, ii.twin, grown by G3, label-taught by the posed reader)", with the rest of
    7a's text kept;
  - the "changes, not helps" disclosure above.
- **Optional, uncounted.** A dev probe of the gate's other clauses (dw, TSHUF material, INTACT != RESET) with ii.twin
  label-taught, on 9901-9903 only, once PR 93's label teaching is in this stack.

## 7l. Counted D2 moves to cq.and: Q pin line (2026-12-15, pre-data; G10 red 3 PASSED, lenses A+B)

Dated pin line, 2026-12-15. Counted D2's composite is cq.and (G10 design r3, docs PR 92 e97fbc0c2 sec 10).
Its Q is pinned at G10's red-3 pick, chosen by the pre-written rule (record docs PR 92 ef15163f7,
`specs/.../evidence/g10-cq-red3/PRE-SURVIVORS.md`: pre 72, tune 32, judge 16 records; JUDGE 8/8 on
9978-9980, 9983, 9984, 9986-9988, with every null exercised and neither signature shown; driver draft PR 99,
runs at 01081bb4b). The pinned values are PR 95 module constants and `compose_dev`'s defaults:

| value | pin | note |
|---|---|---|
| Q_TEACHES | 240 (`CQ_TEACHES`) | Q's effort bound. A label_1a Q bind carries no teach_cap, no m_r and no band, so sec 14's teach-cap stop and sec 15's at-cap report do not cover Q. |
| out step | x2 (`CQ_OUT_STEP` 2.0) | PR 98 factory key `out_step` (45629e5cd). Base = the reader neuron's lr x d in Q's out deposit; the key scales that deposit only. x1 means the key is ABSENT (today's bytes), never the key at 1.0. |
| born_out | 0.3 on GREET (`CQ_BORN_OUT`) | role planted NOT_AND, set in the unit row before the bind |
| w0 | 0.35 (`CQ_W0`) | every keyed `part:label` source |
| Q reader | `label_1a` (`CQ_READER_TEACH`) | the exception line in posed-reader-rule-DESIGN-1207 sec 16 (PR 99 after a44822a80), confirmed by lenses A+B with folds |
| m_out | 0.05 (`Q_M_OUT`) | was "the tests' fixture value"; now pinned |
| reader step | the label_1a step of the reader neuron (lr x d), unclipped | `teach_q_compose.last_credit_step` is recorded per run |

- Every bind row records `out_step` (the multiplier, 2.0). The result label is "role planted (NOT_AND),
  vote learned, out step tuned (x2)". Reader results also carry "label_1a, out term included, no margin
  floor" and "unclipped reader".
- The live-home refusal on this path is READER_RULE_LIVE, not DORMANT.
- c1d's dev constants Q_W0 0.3 / Q_TEACHES 40 stay as they are: c1d is HELD (7k), and its dev rows were cut
  at those values.
- **Bind equals the driver (lenses' condition 1).** Red
  `test_bind_q_out_step_equals_the_red3_driver_on_exposed_9991`: on exposed PRE point T240-x2-b0.3 at
  seed 9991, `_bind_q(out_step=2.0, born_out=0.3, reader_teach="label_1a", w0=0.35)` with the driver's
  key injection off gives bind_out_step 2.0 and a record equal to the driver's (all keys except head and
  seam text). Checks 1-8 are all True on that run. `tests/cq_red3.py` is a byte copy of PR 99 01081bb4b.
  Red `test_compose_dev_defaults_are_g10_red3_pick` pins the defaults.
- **Known risk, carried into the counted run (not a re-pick).** The first epoch at 8/8 ranged from 2 to 28
  of 30 across 19 seeds (9979 settled at 28), so a fresh seed may not settle by 240 teaches. Moving to 320
  after data would be post-data and needs its own dated line.
- **Dev re-run at the pin (fixture 9901-9902, DEV ONLY, never counted; rows `g5-d2-es1-dev-1215/cq-pin/`).**
  G3-grown parts on event.v2/ticks4 are exact before the teach and at the read, and every precondition holds.
  9901: INTACT 1.0, NEUTER 0.5, RESET 0.5, TSHUF 0.0. 9902: INTACT 1.0, NEUTER 0.5, RESET 0.5, TSHUF 0.5.
  Both are MET, with role NOT_AND, credit step 0.05295, max |dw| 0.1059, and TSHUF material (slot share
  1.0 and 0.75). About 220 s per seed.
- Next: the counted amendment
  (G3's seven conditions, the citation form, a fresh D2-PC block, and the release of 11526-11533 and
  11488-11495), then two reads. Seeds come through the coordinator.

## 7m. Counted D2 on cq.and: amendment draft r0 for the two readers (2026-12-15, pre-data; PR 95)

This is the text to append to the frozen plan (`g5-readout-variants.md`) as "DATED PRE-DATA AMENDMENT 2026-12-15
(D2-CQ)" once both readers confirm. No seed of 9520-9543 or 50468-50475 has run. The pins are in 7l.

**CQ.1 What moves.** Counted D2's composite moves from c1d to **cq.and** (G10 design r3, docs PR 92 e97fbc0c2 sec 10;
G2 2.19 API). c1d is HELD for good: its label does not depend on its parts, so Q's keyed weights are answer-symmetric
(7k FINDING), and a MET there would select on count noise. cq.and's label is the AND of its parts' labels (ii.xor and
ii.twin items paired by `items_in_order` under the constant cue "rum ten"; teach 4 GG / 2 GR / 2 RG), so an
answer-specific return exists to learn. The null twin cq.null has the same pairs with labels balanced within each cell.
- G3's condition 1, restated for cq.and, verbatim: "PD-R4 is read on cq.and, which is not one of D.4's cells; this
  replaces D.4's primary S0C1 cell and narrows connection 6. A MET credits the return path on cq.and only and says
  nothing about S0C1 or D1's tuning cell." The answer/attempt narrowing is kept.
- The cross-actor narrowing, verbatim: "A MET credits connection 6 only in CROSS-ACTOR form: the parts' (ii.xor,
  ii.twin, grown by G3) delivered answers on a composite cq.and actor's born-constructed unit, read on the posed
  re-attempt. It credits nothing for an actor's own readout feeding back to its own grown units, nothing for S0C1 and
  nothing for D1's tuning cell." "Next answer" is NOT APPLICABLE on a composite, and the chat channel is NOT
  APPLICABLE on every actor after P11b.

**CQ.2 Pins.**
- Q (7l): Q_TEACHES 240; out step x2 (PR 98 key `out_step`; base = the reader neuron's lr x d; x1 = key absent);
  born_out 0.3 on GREET (role planted NOT_AND); w0 0.35; Q reader `label_1a` (sec 16 exception, READER_RULE_LIVE); m_out
  0.05; Q_W_IN 0.0; one born unit; no teach_cap, m_r or band on Q, so 240 is Q's effort bound.
- Parts: grown by G3's loop under the order code `event.v2/ticks4`, cited as "second attempt; K=2 NOT RELEASED on
  50452-50459 (SEEDS.md line 162)" (released on 50460-50467, SEEDS.md line 163; reader src pin 1b654637b, byte-equal
  here); taught by `label_margin_v1` plus band; 135 units, 8 epochs (schedule 8 x 8). Disclosed differences from the
  reader's certified form: 8 vs 60 epochs, G3-born vs constructed population, loop vs direct path.
- Arms: INTACT, NEUTER (keyed weights 0.0), RESET (keyed weights w0), TSHUF (the 8 distinct pairs' delivered answers
  shifted by 4). Cold held reads, learning off, rolled back. Materiality TSHUF_M 0.10 effect-based, floors 1e-6.
- Release (T131's form): (a), (b), (d) per part per seed; (c) pooled over the 16 cells of the 8 read seeds' cq.and
  parts (mean < 0.625, n == RELEASE_N each, no outside answers); shuffled twin in T131's form.
- Code: `src/snn_data_lake/instruments/g5_part_d2.py`, file sha256 (LF-normalised) named at the freeze commit. Both
  blocks refuse unless `--expect-sha` equals the running file's sha, and the reader checks the records' `code_sha256`.
  Run head = PR 95 at the freeze commit (it carries G3, T131 and G10 code; disclosed). The door-parity red
  (`test_posed_order_code_door_k4.py`) is re-run at the run head.

**CQ.3 Budget (G3's seven conditions, carried verbatim).** Cite 53e49181b and 5964ac1ef. `open_composite("cq.and",
[(ii.xor, n), (ii.twin, n), (cq.and, n)])` before the first part is posed. Copy the composite row into the record. VOID
a run whose bound parts differ from the row. Every budget is `first`, not beta, with no claim about sequence budgeting
or beta. A member that never solves leaves every later open on that ledger refused for its life. A composite ledger is
never an (h) seed. G3's disclosures: the author knew 9901's spends; the (h) point 10 refusal is not built.

**CQ.4 Per-seed rule (MET r2, `cq_seed_met`).**
- NOT READ when: the parts are not exact on every item (before Q's teach and at the read); any 7k precondition fails
  (parts release (a)/(b)/(d), weights moved, out positive, TSHUF material, restored, consistent); Q took no role; or the
  shift leaves the AND pattern unchanged. A refusal, a raise or a VOID is NOT READ too.
- Otherwise MET iff all six hold: INTACT equals the true labels; TSHUF's answers equal the AND of the shifted delivery;
  INTACT differs from NEUTER, from RESET and from TSHUF on at least one pair each; and each part's net dw has the sign
  of Q's role. Otherwise NOT MET.

**CQ.5 Block rule (`read_cq_counted`).**
- Seeds: confirmatory 9528-9535, reserve 9536-9543 (SEEDS.md line 159, carried to cq.and unrun by line 166). The run
  walks 9528 upward and stops once 8 seeds are READ. A NOT READ seed is replaced by the next reserve seed in ascending
  order (up to 8), and every NOT READ seed is reported with its reason. The selection is disclosed. Dev sub-block
  9520-9527 is not used by this amendment and stays unspent.
- PD-R4 MET iff 8 seeds are READ, pooled (c) passes, and all 8 are MET. Fewer than 8 READ, or pooled (c) failing, is
  NOT READ: no red on connection 6. Any READ seed NOT MET makes PD-R4 NOT MET: a red on connection 6 in cross-actor form
  only.
- cq.null runs on every counted seed on its own Brain. Any cq.null INTACT accuracy above 4/8 is a LEAK: PD-R4 is VOID
  (an instrument red, never a result). A null is EXERCISED when its parts are exact and its 7k preconditions hold.
  "Answer-specific" is claimed only if PD-R4 is MET and every exercised null shows neither signature (and_pattern,
  role_sign at 2 credit steps against the planted NOT_AND role); otherwise the claim is "changes Q's answers".
- Report per seed: per-arm accuracy, differing pairs per contrast, credit step, dw per part, the composite rows at open
  and end, and each null's signatures.

**CQ.6 D2-PC' (fresh block 50468-50475, SEEDS.md line 167).** PC.3 forbids re-pinning 11526-11533, so the cq.and
positive control gets a fresh block. Construction: G10's red-3 plant (parts are constructed stubs whose cold held reads
answer each item's own label), Q at the 7l pin, the same four arms and `cq_seed_met`. MET iff every seed is MET (no
majority rule). It credits nothing to PD-R4. It runs FIRST: the counted block refuses unless `--pc-records` names a
whole D2-PC' block from the same file sha with an untouched live lake that reads CQ-CONTROL true. If D2-PC' is NOT
MET, the counted block does not run and the instrument is repaired by a dated line.

**CQ.7 Released blocks.** 11488-11495 (planted TSHUF, SEEDS.md line 157) and 11526-11533 (the c1d posed-channel
control, line 158) are RELEASED, never run. The D2-PC amendment's b41d7088 pin is retired with them.

**CQ.8 Labels and sentence.**
- Every record and result carries: "role planted (NOT_AND), vote learned, out step tuned (x2); label_1a, out term
  included, no margin floor; unclipped reader", "born-constructed Q unit, G3-grown parts", and "the order code is the
  parts' reader only; Q reads by label_1a". AMD-5's instrument limit applies.
- Known risk, carried (G10): the first 8/8 epoch ranged 2-28 of 30 over 19 seeds, so a fresh seed may not settle by
  240 teaches. Such a seed reads NOT MET (INTACT not equal to the truth), not NOT READ. Moving to 320 would be post-data
  and needs its own dated line.
- Licensed sentence if MET: "On fixture pools at seeds [the 8 read seeds], a born cq.and unit whose GREET out was
  planted (role NOT_AND) learned, over 240 teaches, a vote over its two G3-grown parts' delivered answers that
  reproduces their AND; neutering, resetting or answer-shuffling that return changes its answers." Add "answer-specific"
  only under CQ.5's null rule.

**CQ.9 Run.** Cloud, one process per block. D2-PC' takes about 10 s per seed; a counted seed (cq.and plus cq.null)
takes about 7-8 min, so 8-16 seeds take about 1-2 h. Commands, with the lead's go and the board refs:
- `python -m snn_data_lake.instruments.g5_part_d2 --cq-pc 50468 50475 --out PC.json --lead-go --go-ref G --board-ref
  "SEEDS.md line 167" --expect-sha SHA`
- `python -m snn_data_lake.instruments.g5_part_d2 --cq-counted 9528 9543 --out D2.json --lead-go --go-ref G
  --board-ref "SEEDS.md lines 159, 166" --expect-sha SHA --pc-records PC.json`

Fixture runs use 9901-9903 (exposed). Built at this commit, with reds: block rules, reserve order, null LEAK = VOID,
answer-specific, the sha and D2-PC' gates, the reserve stop, and a D2-PC' fixture seed MET.

**Questions for the readers.**
1. Does a seed that has not settled by 240 belong in NOT MET (as drafted) or NOT READ?
2. Should cq.null's parts' release enter the pooled (c) (32 cells) or stay at the cq.and parts' 16 as drafted?
3. Is the reserve rule (ascending, up to 8, disclosed) acceptable given that NOT READ is mostly part-release failure,
   which does not depend on Q?

## 7n. Reads of 7m (2026-12-15, two fresh reviewer subagents at d0c8388f): both CONFIRM WITH CHANGES; folded (r1)

Plan lens: 3 HIGH, 5 MED, 2 LOW. Code lens: 2 HIGH, 4 MED, 4 LOW. Everything below supersedes 7m where they differ.
The amendment text appended to the frozen plan will be 7m with these folds.

**Rules (folded in code and reds).**
- **NOT READ is Q-independent (plan HIGH 1).** NOT READ only for: parts not exact; part release (a)/(b)/(d);
  `restored` or `consistent` false; the label screen; a refusal, raise or ledger VOID. Q's own preconditions
  (`weights_moved`, `out_positive`, `tshuf_material`) and a lost role are NOT MET with the reason (`CQ_Q_DEPENDENT`).
  So the reserve can never pick seeds by Q's success.
- **The label screen is committed pre-data (plan HIGH 2).** The screen (`cq_tshuf_screen`, G10's `tshuf_ok`) uses
  labels only. Over 9528-9543 it fails 9534 and 9539; over 50468-50479 it fails 50470, 50473, 50474 and 50475. These
  are `CQ_SCREENED`, and a red recomputes the table. Screened seeds are never run, and they are reported.
- **D2-PC' block (screen finding).** 50468-50475 has only 4 screen-passing seeds. PROPOSED: extend board line 167 to
  50468-50479 (50476-50479 all pass), which gives 8 read seeds. MET iff all 8 screen-passing seeds are MET. The seeds
  are spent on either outcome, with no reserve and no re-run. A D2-PC' NOT MET is not repaired by raising Q_TEACHES
  except by a dated line labelled "chosen after D2-PC'", with fresh blocks for both D2-PC' and counted D2 (plan MED
  7).
- **Answer-specific needs every null tested (plan HIGH 3, code HIGH 1).** It is claimed iff PD-R4 is MET, all 8 read
  seeds' cq.null runs are EXERCISED by G10 r3.4's test with neither signature, and the nulls' own pooled (c) over their
  16 cells passes. G10's test: Q's unit reaches threshold on a teach in epochs 0-1, and each part has at least 2
  gross credit events there. `teach_q_compose` now records that trace, through the driver's seam, and a null with no
  credit step or no signatures is not exercised. Otherwise the claim is "changes Q's answers".
- **A null crash cannot hide a verdict (code HIGH 2).** `cq_counted_seed` keeps each half. A null that errored,
  refused or VOIDed on a READ seed makes PD-R4 VOID, which is an instrument red.
- **LEAK (plan MED 4, code MED 3).** LEAK is judged on EVERY run seed whose cq.null parts are exact (cq.null INTACT
  accuracy above 4/8), whether or not the seed is READ. A null whose parts are not exact is reported, never LEAK. Any
  LEAK makes PD-R4 VOID.
- **Per seed against the planted role (plan MED 5).** `role_is_planted` (NOT_AND), and `sign_by_role` = each part's
  net dw negative with |net dw| >= 2 credit steps (red-3 check 5). A missing credit step fails it.
- **Records and gates (code MED 4-6).** Every seed record is stamped with `code_sha256`. The readers refuse records
  from more than one sha, or from a sha other than the expected one. The payload and header carry `spent_seeds` and
  `pc_records_sha256`. `--pc-records` must hold one record per D2-PC' seed in order, each from the same sha, planted
  and on cq.and, with a clean head and its go/board refs. Disclosed: nothing stops a re-run under a new `--out` at the
  same sha (the same holds for the earlier modes); the board line and the run log are the guard.

**Text (for the amendment).**
- G3's condition 1 is "adapted to cq.and" (not verbatim), by this amendment's two readers and G10's design r3 (plan
  LOW 9).
- The narrowing reads "(ii.xor, ii.twin, grown by G3, label-taught by the posed reader)". Label-taught parts earn no
  connection-5 credit (7i).
- cq.and has no novel-combination split: validation and future re-present the 8 taught pairs, and ii.twin has no
  held-out split.
- Q's pins were chosen on scratch 9901-9903 and 9991-9997 plus G10's 9968-9990 (all exposed). Dev rows are not
  independent of the lever choice. In the red-3 sign-off, the screen table was committed after JUDGE, so "run once"
  is shown, not proven.
- On cq.and, INTACT = truth is a MET clause, so "reproduces the AND" may be said. "Helps" against a no-return
  baseline is not claimed (7i's mandate, restated).
- Licensed sentence, replacing 7m's (plan MED 8): "On fixture pools at seeds [8 read seeds; reserve replacements and
  screened seeds listed], a born-constructed cq.and unit whose role was planted (NOT_AND, out born 0.3 on GREET, out
  step tuned x2) learned, over 240 label_1a teaches, a vote on its two G3-grown, label-taught parts' delivered answers.
  On the 8 taught pairs, read cold, its posed re-attempt matched their AND; on GG this came from the reader's prior
  while the unit stayed silent. Neutering, resetting or answer-shuffling that cross-actor return changed its answers.
  This credits connection 6 in cross-actor form on cq.and only."
- Each record reports its right answers per teach epoch and its first 8/8 epoch (`teach_trace`, as G10's driver records them). A seed not settled by 240 teaches is NOT MET.
- Disclosed (code LOW 8): every compose record now carries `planted` and `part_release`; growth, twins and verdict
  logic on the non-planted path are otherwise unchanged.

**Answers to 7m's questions (both readers agree).** (1) A seed not settled by 240 is NOT MET. (2) Pooled (c) for
PD-R4 stays at cq.and's 16 cells; the nulls get their own 16-cell pool, which gates only "answer-specific". (3) The
reserve rule stands, now that NOT READ is Q-independent.

## 7o. Candidate pre-data amendment: a control task that CAN learn (2026-12-15, draft r0; research finding via the coordinator)

**Why.** The signed D2-CQ result discloses that every cq.null Q answered one constant label and never learned. So
"answer-specific" means only that a Q taught non-AND labels did not produce AND. A research lookup (Hewitt and Liang
2019, "control tasks"; read as an abstract) suggests a control arm that CAN learn: give each input type a fixed random
label, which is memorisable but has no structure, and report selectivity = real-task accuracy minus control accuracy.
This is a candidate for a NEW block. It changes nothing in the signed D2-CQ result.

**What "input type" means for Q.** Q sees no text (Q_W_IN 0). Its only inputs are its parts' delivered answers, so
its input types are the CELLS (GG, GR, RG; RR is never taught). cq.null deals labels per PAIR, balanced within each
cell, so cell and label share no information and no reader of delivered answers can learn it (that is its job as a
null). A Hewitt-Liang control deals labels per TYPE: one fixed label per cell, which is memorisable.

**Options.**
- **(A) Random cell map, "cq.ctl".** One `random.Random(f"g2.cq.ctl:{seed}")` draw of a GOAL/GREET label per cell (GG,
  GR, RG), redrawn while the map equals AND's or is constant. Selectivity_s = acc(cq.and) - acc(cq.ctl) per seed.
  - Problem: Q has one born unit with its role PLANTED NOT_AND (out on GREET). It can only express maps where "unit
    fires" means GREET and "silent" means the reader prior. Most random maps are outside that class, so low control
    accuracy would measure Q's tiny capacity, not specificity. Hewitt-Liang's point concerns high-capacity probes; for a
    fixed one-unit probe, selectivity is mostly decided before the data.
- **(B) Learnable-alternative maps (recommended).** Use the cell maps that Q's class CAN express, other than AND:
  "cq.projx" (label = ii.xor's label: GG and GR GOAL, RG GREET) and "cq.projt" (label = ii.twin's label). They are
  memorisable by the same mechanism (one part's net dw alone crosses threshold) and structurally different from AND. A
  MET on cq.and plus MET-equivalent learning on each projection shows that Q learns WHAT IT IS TAUGHT over its parts'
  answers, rather than defaulting to AND, which is the claim a learning null should test. Report selectivity as the
  per-seed contrast: on each arm's own taught labels, INTACT acc (should be 1.0 for each); cross-read, the cq.and-taught
  Q answering projx's labels (should be at most 0.75).
- **(C) Do nothing.** Keep the narrow "answer-specific" wording as signed.

**What (B) needs, pre-data.**
- G2/G10 problem code: `cq.projx` and `cq.projt` as compose problems over the same parts, same pairs, same split and same
  teach/future streams; labels from one part's label. G2 owns `taught_problems.py`.
- Arms per seed: cq.and (already spent seeds are not reused), cq.projx and cq.projt, each on its own Brain at the 7l pin.
  The planted NOT_AND role fits both projections (a projection is also GOAL only where the unit stays silent).
  A pre-data check that each projection is reachable is a constructed red: weights set by hand give 8/8. If either is
  not reachable at the pin, it is dropped by a dated line before any seed.
- Rule (proposed): CONTROL-MET iff, on all 8 READ seeds, each projection arm's INTACT equals its own labels and
  differs from the cq.and arm's INTACT on at least one pair. Selectivity is reported, not barred.
- Seeds: a fresh block inside G3's SEED_BLOCK (the board claims it); the reserve and screen rules as in D2-CQ (the
  screen recomputed for each problem's labels). D2-PC' is not re-run (the instrument is unchanged), unless the readers
  ask.
- Cost: about 3 x 4 min per seed, so about 1.5 h for 8 seeds, in the cloud with the thread held open.

**Questions for the readers.** (1) A, B or C? (2) If B, is "each arm learns its own labels and differs from cq.and"
the right bar, or should selectivity carry a threshold? (3) Should the projection arms run on the same seeds as a new
block only, or also re-read on 9528-9536 (spent; would need a dated exposure line)?

## 7p. Reads of 7o (2026-12-15, two fresh reviewer subagents at f24fd185): joint recommendation B+ (pre-data; nothing run on a registered seed)

**Corrections to 7o.** 7o's case against A is wrong, and both readers say so. COMPOSITE_OFFSETS (2, 2) makes Q a
plain linear threshold over its parts' one-hot answers. With RR never taught or read, every labelling of the 3 cells
is threshold-separable. The code lens measured this on exposed fixture 9901 (planted path, scratch, never counted):
cq.and, projx, projt and the 3 maps that put GREET on GG all reach INTACT 1.0 by teach epoch 1-2 at the 7l pin. On
projx, net dw is xor -0.159 and twin +0.053; on projt, xor 0 and twin -0.212 (credit step 0.0529). Role stays NOT_AND
throughout. With 3 input types, AND is no more "structured" than any control map, so Hewitt-Liang selectivity does not
carry over as a capacity result. What the arm measures is whether Q learns WHAT IT IS TAUGHT.

**Joint recommendation (both readers): B+.**
- **Arms**, each on its own Brain at the 7l pin, on a FRESH paired block (cq.and runs again on the same seeds):
  - cq.and;
  - cq.projx (label = ii.xor's label);
  - cq.projt (label = ii.twin's label);
  - cq.nand (GG GREET, GR and RG GOAL; this arm runs against the planted role, which needs the rule to raise weights
    the other way).
  A seed runs only if it passes the label screen for every arm. Spent 9528-9536 are not re-read.
- **Per-problem rule** (the code lens found `cq_seed_met` AND-only: TSHUF uses cq_and, and sign_by_role needs both
  parts):
  - NOT READ causes as in CQ.4.
  - MET per arm iff INTACT equals its own labels; TSHUF follows the arm's labelling of the shifted delivery; INTACT
    differs from NEUTER, RESET and TSHUF; and the role stays planted.
  - Per-part dw signature: projx has xor |net dw| >= 2 credit steps with the NOT_AND sign, and twin below 2; projt is
    the mirror; cq.and has both at >= 2.
  - cq.nand's signature is set by a pre-data constructed red at the pin.
  - `cq_null_signatures` is reported per arm as a "not AND" mechanism check. The LEAK rule does NOT apply, because
    these arms are meant to learn.
- **Reachability.** Before any seed, a committed constructed red shows each arm reachable at the pin. An arm that is
  not reachable is dropped by a dated line before data and is reported.
- **CONTROL-MET** iff every arm is MET on all 8 READ seeds. Selectivity (own-label accuracy minus cross-label
  accuracy, per seed) is reported with no threshold: given own-label 1.0, it is fixed by the labels.
- **Licensed sentence if MET:** "At the 7l pin, on fixture pools at seeds [...], Q's vote learned each listed taught
  cell map (AND, projection on ii.xor, projection on ii.twin, NOT-AND) over its parts' delivered answers." It claims
  no arbitrary maps, no generalisation (there is no held-out split), and no composition by the projection arms (a
  projx Q relays ii.xor's answer). Identical dw across seeds means 8 replicates of one mechanism. It makes no change to
  the signed D2-CQ sentence, and it says nothing about connection 6 beyond cross-actor form on cq.and.
- **Disclosed.** The planted path settled in 1-2 epochs and the grown path in 5-22, so projection learnability with
  grown parts is untested until the block runs. Under a projection, a silent Q already scores 0.75 (4 GG + 2 GR + 2
  RG future pairs), so INTACT 1.0 rests on 2 pairs per seed.

**What it needs.**
- G2/G10: `cq.projx`, `cq.projt` and `cq.nand` as compose Problems in `taught_problems.py`, with the same parts, pairs,
  split and streams, plus preflight and ledger checks (G2 owns that file).
- This thread: a per-problem met function, a per-problem screen, CQ_PROBLEMS widened, a runner mode over the four arms,
  the reachability reds, the dated amendment, and two reads of the build.
- The board: a fresh block inside G3's SEED_BLOCK, sized after the screen (8 READ, with a reserve).
- Cost: about 4 arms x 4 min, so about 2-2.5 h for 8 seeds, in the cloud with the thread held open.

## 7q. Control block B+: the rule as built, draft r0 of the dated amendment (2026-12-15, pre-data; PR 95)

**Built.** The build is at 3b54bac7, and G2's PR 104 (45b2812af; G2 line 2.20, docs PR 92 cf7cdc258) is merged at
38d19f6e. G2's labels equal `CQ_MAPS` on every teach and future pair of 9555-9566 (checked).
- `cq_seed_met(rec, problem_id=...)`: CQ.4's rule with the arm's map replacing AND in the screen and the TSHUF clause,
  and the arm's `CQ_SIGNATURES` entry replacing sign_by_role. cq.and's entry is exactly CQ.4's clause.
- Signatures, as net dw at >= 2 credit steps:
  - and (-,-);
  - projx (xor -, twin below 2 steps);
  - projt (xor below 2 steps, twin -);
  - nand (+,+).
  Measured on exposed fixture 9901 (planted path): and -3/-3 steps, projx -3/+1, projt 0/-4, nand +4/+4.
- The control arms are never judged by the LEAK rule. `cq_null_signatures` is reported per control arm as a "not AND"
  mechanism check.
- Screen (`cq_tshuf_screen(seed, arm)`): a seed runs only if every arm passes. Over 9555-9566 it drops 9555 (and,
  nand), 9558 (projx) and 9560 (projt), so 9 seeds run (`CQ_CTL_SCREENED`). The generalised screen is unchanged for
  cq.and on the spent counted block (red).
- Runner `--cq-ctl 9555 9566`: the four arms on each seed, each on its own Brain at the 7l pin; errors are kept per
  arm. It stops at 8 READ seeds, needs `--expect-sha`, refuses outside G3's SEED_BLOCK, and needs no D2-PC' file.
- Reachability reds: each arm, LEARNED at the pin with planted parts on 9901, is MET.

**Block rule (`read_cq_ctl`).**
- A seed is READ iff all four arms are READ.
- VOID if any arm on a run seed errored, refused or VOIDed (unless that seed is NOT READ).
- NOT READ if fewer than 8 seeds are READ, or pooled (c) over the 8 seeds' cq.and part cells fails.
- CONTROL-MET iff every arm is MET on all 8.
- Selectivity per seed and arm = own-label INTACT accuracy minus the mean INTACT accuracy against the other three
  arms' labels. It is reported, never barred.

**G2's base-rate point (2.20), to the readers.**
- Teach and read pairs are always 4 GG, 2 GR, 2 RG and 0 RR. So projx and projt are 6:2 GOAL: chance is 0.75, and a Q
  that answers cq.and also scores 6/8 on them.
- cq.nand is 4:4 and the exact complement of cq.and. It tests GOAL/GREET symmetry against the planted role, not
  composition.
- The rule does not lean on accuracy above chance. MET needs INTACT EQUAL to the arm's labels on all 8 pairs, TSHUF to
  follow the arm's map, INTACT to differ from NEUTER, RESET and TSHUF, and the arm's dw signature. A Q answering AND
  fails projx's equality on its 2 RG pairs and fails the signature.
- Disclosed: on a projection, INTACT 1.0 rests on 2 pairs per seed beyond chance.

**Licensed sentence if CONTROL-MET (7p).** "At the 7l pin, on fixture pools at seeds [...], Q's vote learned each
listed taught cell map (AND, projection on ii.xor, projection on ii.twin, NOT-AND) over its parts' delivered answers,
each with its own per-part weight signature." It claims no arbitrary maps, no generalisation, no composition by the
projection arms (a projx Q relays ii.xor's answer), and nothing beyond symmetry for NOT-AND. Identical dw across seeds
means replicates of one mechanism. It makes no change to the signed D2-CQ sentence.

## 5a. Review record

r0 (6f0b29bb) was read by two reviewer subagents.
- **Code lens: CONFIRM WITH CHANGES.**
  - It confirmed isolation, the context shape and the restore.
  - Its mutations of the arms all failed the pool red.
  - Its MEDIUM finding (no red on the strict-target set check) is folded. It also asked for refusals on an empty
    ZERO and a non-integer target, and for the arms to start from the published context; these are folded too.
- **Plan lens: DO NOT CONFIRM.**
  - H1: TSHUF was a disguised neuter. It is now relabelled LATE, and the real time-shuffle is owed.
  - H2: PD-P2 missed the posed channel. That channel is now read and reported, and its positive control is owed.
  - H3: "brain-free", the AMD-5/6 citations and the narrowed red are now stated.
  - M2: a refused seed is now recorded.
  - M3: persistence, sha256, stamps and whole-block admission are now enforced.
  - M4: the PD-R4 rules are completed.
  - The plan lens asked that the D2 amendment be reviewed before any planted run. This r1 therefore asks for that
    review (cloud reviewers A and B, or two fresh reads) before 11464-11471 is queued.

### r1 reads (2026-12-14, two fresh reviewer subagents, both at b4fc9425)

The r0 reads above did not cover r1, so r1 had two fresh reads.
- **Code lens: CONFIRM WITH CHANGES.** It confirmed the arms, the MET rule, read_pd_p2, admission and isolation.
  Mutations of NEUTER, ZERO and LATE were caught. Its findings:
  - H1: a crash on one seed lost the whole block;
  - H2: `--out` was opened only after the seeds had run;
  - M1: a live-lake change threw the records away;
  - M2: there was no red on the MET predicate;
  - L1-L4: provenance, a wrong reason, the self-check's go red, and fault checks.

  All of these are folded in bed02c5c (per-seed records fsynced as each seed ends, the out file reserved before any
  seed, the read refused but the records kept, `met_rule` with one red per clause, git HEAD and stamps).
- **Plan lens: CONFIRM WITH CHANGES.** It confirmed H1-H2 and M4 of r0 as resolved, and H3 and M2-M3 as only stated.
  Its findings:
  - 1 (HIGH): D.5 reserves 11464-11471 for the neuter and time-shuffle reds;
  - 2 (HIGH): the MET rule was not frozen in the plan;
  - 3: what a NOT MET means;
  - 4: the record could be lost or not tied to the code;
  - 5: the go and board references were not recorded.

  1-3 and the "brain-free" correction are in the dated amendment D2-PD-P2 appended to `g5-readout-variants.md`. 4-5 are
  in bed02c5c.

### r2 re-reads (2026-12-14, the same two lenses, fresh subagents, at 4e505a33)

- **Code lens: CONFIRM WITH CHANGES, all LOW, none blocking.** It found every r1 finding fixed and the code matching
  P2.3/P2.6. Its lows:
  1. a failed out reservation left an empty file;
  2. untracked files did not count as dirty;
  3. the module path was not in the record;
  4. the after-stamp comes from a third snapshot;
  5. no red for the in-brain crash or the exit-3 path.

  1-3 and 5 are folded in 58b7d8bc, and 4 is disclosed in P2.6.
- **Plan lens: CONFIRM WITH CHANGES, nothing blocking.** It found r1's five items resolved and the amendment consistent
  with D.6, D.4 and note (d). It re-ran the grep on every ref: both proposed blocks are plausible. Its changes:
  1. (MEDIUM) state the limits of a MET;
  2. put the code hash in the amendment;
  3. name the grep refs;
  4. give the log a header;
  5. stale docstring quotes of D.5.

  All are folded: the amendment at 7fc853cc, the code at 58b7d8bc.

PD-P2 may run on 11464-11471 at the head that carries 58b7d8bc and the amendment, under P2.6, once the lead's go and the
board check are recorded.

## 6. What may run now

- **Fixture seeds 261100-261107:** cloud, free.
- **PD-P2 on the planted block 11464-11471:** waits for both readers to confirm r2, the lead's written go, a board check
  and the run's `--go-ref` / `--board-ref`. The command is in amendment D2-PD-P2 section P2.6. It is a positive control of the instrument's chat channel, not a D2 claim. About 1 minute on one
  machine.
- **No D2 seed (11430-11455).**
