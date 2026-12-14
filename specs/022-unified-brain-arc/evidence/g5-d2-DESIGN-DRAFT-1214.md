# G5 Part D2: the return path (PD-R4). Design DRAFT r0, 2026-12-14 (pre-data; not appended to the frozen plan)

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
| P6's red: neutering leaves the next answer unchanged vs the time-shuffled return | NEUTER exists; NO time-shuffle op in the effect schema (only `shifted_label`, a LABEL shift) | TSHUF built instrument-side (section 2) |
| feed-neuter control | the feed enters at `_turn_features` (`posed_problem.py:2581-2609`); the only neuter is `w_feed = 0` at bind | NOT BUILT as a switch; counted design uses a bind-time twin (section 4) |
| segment-tagged ablation | `return_mask` (one bool per port row = one synapse to one unit id) and `neuron_mask` | counted design (section 4) |
| per-synapse G7 unit ids | port rows target int unit ids with birth rows (`grown_code.py:367-399`) | yes |
| strict problem target | `require_labeled_targets` and `labels_by` exist but nothing in src calls them as note (f) item 3 asks | `strict_targets` (KeyError = REFUSAL) at projection build |
| lineage-inclusive secondary | ABSENT (no reuse record) | NOT MEASURABLE until G3 records which batches served P |

## 2. Step 1, built: the arms on one trained actor and PD-P2 (instruments/g5_part_d2.py)

Two reads per arm (D.6's "next answer and next attempt"):
1. The brain's own chat answer, `brain.brain._ixn.route_text(query)`.
2. The posed re-attempt, `read_part_d_episode`. This read is built in the counted design (section 4) but is not used by PD-P2.

The arms all use ONE trained actor:
- **INTACT.** The learned return, as published.
- **NEUTER.** `actor.return_neutered = True`, then republished.
- **ZERO.** The same arrivals at zero weight.
- **TSHUF.** The same arrivals with the same weights and count, each delivered after its unit's integration window
  closes: t' = window + 1 + (t - min t), spacing kept. `grown_code._psp` is 0 for dt <= 0, so they cannot drive the
  unit inside its window.

The instrument republishes INTACT afterwards and refuses if it does not come back.

**TSHUF is a constructed time-shuffle, not a replay of the scalar stream.** That inherits the A1 note
(g5-readout-variants.md:1589-1591) that BRAIN_SHUF went through the label. A schema op that time-shuffles the return
inside the actor is owed to the G9/posed owner before a counted D2 read cites "time-shuffled".

**PD-P2, the planted positive control.**
- **Population.** A constructed population on a private throwaway Brain per seed. It reproduces the construction of
  `tests/test_g9_posed_actor.py::test_learned_return_changes_brains_own_next_answer_untrained_and_random_do_not`: one
  rank coordinate whose learned return flips the chat answer to a planted target.
- **Teaching.** Episode by episode from the seed's first epoch, until a genuine wrong-answer scalar moves a return
  weight. No reward is assigned.
- **MET on a seed** iff all of these hold:
  - the answer before teaching is the baseline;
  - the return learned;
  - INTACT gives the target;
  - NEUTER, ZERO and TSHUF all give the baseline.
- **PD-P2 MET** iff every seed is MET. A positive control has no majority rule.
- **What it shows.** It shows the instrument can see a return. It says nothing about the brain's own population.

**Measured on fixture seeds 261100-261107 (cloud, Linux):** 8 of 8 MET.
- Each seed took about 4 s, Brain boot included.
- Seed 261100 needed 3 episodes before its return moved; the other seven needed 1.
- Every TSHUF answer equals NEUTER's. The baseline differs by seed, since the brain seed differs.

## 3. Reader limit

The posed reader is the incumbent rank-coded learner R. AMD-6 deliberately left the live posed reader on R, and
`readout/posed_problem.py:92` calls `_learner` with no mode. AMD-5's limit therefore applies to every D2 record.
Every PD-R4 contrast compares R with R, so no contrast is tilted by the reader. Absolute numbers are this instrument's.

## 4. Counted D2: the design that waits (owed before any 11430-11455 seed)

- **Population.** A labelled population GROWN by G3's loop for problem P. It comes from the growth loop's bind
  (`growth/growth_loop.py:1615` bind_engine), not a constructed one. A seed on which G3 grows no labelled unit for P
  is NOT READ (a REFUSAL with its reason), never replaced silently.
- **Projection build.** `strict_targets(birth_rows, P, port targets)`. Any target not labelled for P refuses.
- **Arms per (seed, P).** INTACT, NEUTER, ZERO and TSHUF as in section 2, read on BOTH channels: the next chat answer on
  a fixed query set drawn from P's future split texts, and the posed re-attempt accuracy on P's held episodes.
- **Arm SEG_ABLATE.** `return_mask` is False on every row whose target is in P's grown segment, and True elsewhere.
- **Arm FEED0.** A twin actor bound with `w_feed = 0` and taught on the same stream (bind-time feed neuter, disclosed
  as such).
- **PD-R4 (connection 6).** On the primary cell (S0C1 as D.4's tuning cell), contrast(INTACT - NEUTER) is MET AND
  contrast(INTACT - TSHUF) is MET, on the posed re-attempt's held-out accuracy.
  - The test is `paired_contrast`, T_BAR 1.895, 8 paired seeds, with the 2.4 statistic.
  - A degenerate contrast is NOT MET.
  - The chat-answer channel is reported beside, as the count of seeds whose next answer changes under NEUTER and under
    TSHUF.
  - ZERO, SEG_ABLATE and FEED0 are reported, never bars.
  - Any NOT MET: connection 6 is not credited. The return port stays (P4d: owner-drawn structure is never deleted on a
    null).
- **Lineage-inclusive secondary.** NOT MEASURABLE until G3's reuse record exists. It is reported as such and never
  imputed.
- **Seeds.** D.5's 11430-11437 dev, 11440-11447 confirmatory, 11448-11455 reserve. Each needs a board check before
  use; D.5's grep is dated 2026-10-08.

## 5. Owed before a counted D2 read (each named; none is built here)

1. A return time-shuffle op inside the posed effect schema (G9 / posed owner), or the reviewers' ruling that the
   instrument-side TSHUF stands.
2. A feed-neuter runtime switch, or the ruling that the bind-time FEED0 twin is the control.
3. G3's reuse record (lineage secondary), or NOT MEASURABLE written into the frozen text.
4. A D2 driver over G3's growth loop for P (population growth per seed), with cost measured on dev seeds.
5. The dated pre-data amendment of `g5-readout-variants.md` that freezes sections 2-4, with both reviewers' reads.

## 6. What may run now

- **Fixture seeds 261100-261107:** cloud, free.
- **PD-P2 on the planted block 11464-11471:** needs the lead's written go and a board check. It is a positive control
  of the instrument, not a D2 claim. About 1 minute on one machine.
- **No D2 seed (11430-11455).**
