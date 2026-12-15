# Posed event reader (E.S1) as live default: pre-data line r0 (Dec 15)

Status: DRAFT r0, for lenses C+D. Nothing here is run until they sign and the coordinator claims seeds on SEEDS.md.
Build under test: draft PR 93, branch claude/posed-event-reader-1215, head 9f116a8cf (base held batch 0ba4ff2f6).
Design: /mnt/project-files/t131/POSED-READER-INFORMATIVE-DESIGN-R0-1215.md (r0 + r1 joint lens ruling).

## Claim this line can support
"On the posed problems, a posed actor bound with `reader_code = event.v1/raw` (E.S1) answers informatively where the
incumbent rank reader R gives constant answers, loses nothing R had, and forgets no more than R." Only if every bar
below passes may the marker become the default for newly bound actors. Actors already bound keep R (one-way marker).

## Pins
- Code: tree of PR 93 at the head named when the block is claimed (9f116a8cf or a later lens fold); reader file
  src/snn_data_lake/readout/event_code.py blob recorded in each row; R = SpikingInteractionLearner at the same tree.
- Rows carry: tree, event_code blob, reader_code value (or None for R), seed, problem, arm.

## Seeds
- Fixture (dev, exposed): 9901-9903 from the probe. Used only for the release check (bar 1) and smoke; never counted.
- Counted: a fresh block claimed by the coordinator on SEEDS.md. Size: 16 seeds (n=16 gives an exact sign test
  power of about 0.8 for a 0.15 paired difference at the observed SD; C+D to confirm or resize). This line proposes
  no seed numbers.

## Arms (same harness, same pool, same teaching stream in every arm)
- R: incumbent posed reader (no marker).
- E: E.S1 via `reader_code = event.v1/raw`.
- E-SHUF: E taught on shuffled labels (plant: must read at chance).
Disclosed and identical across arms: neuron_mask, grown feed (off), plasticity stack (the default stack; see bar 4),
return-row delay 0 (required by the marker; R arm also run at delay 0 so the arms differ only in the reader).

## Bars (all must pass)
1. Release check, fixture seed 9901, per part over the held read events (n >= 16): (a) >= 2 distinct answers;
   (b) accuracy >= 12/16; (c) E-SHUF <= chance + 0.125; (d) median top-two margin >= 0.05. Failing any part = stop.
2. T131 no-loss vs R on the posed problems, counted seeds: per problem, mean held accuracy E - R >= -0.05 (one-sided
   95% bound, paired by seed). A problem R solves and E does not on any seed is listed by name.
3. 7c door parity: the G9 posed door answers through E with the same refusals and receipts as through R (the reds in
   tests/test_posed_event_reader.py plus the door's own reds, run on the pinned tree).
4. Never-forget, posed: the frozen never-forget driver (cf30e0f4 arms, reader ac21a45c bars) re-run with the reader
   swapped to E, as its own block, read against the R run on seeds 50428-50451 when those rows exist. E must be no
   worse than R on bars i, i', ii, ii', iii. (E keeps the default stack, so the Dec 11 same-label erasure finding
   applies to it as much as to R; this bar checks E adds no forgetting, it does not clear the finding.)
5. Multi-task cell: teach tasks A, B, C in order under E; after C, each earlier task drops <= 0.05; held-out A reported.
   If this fails, E may serve only as G5's flagged part reader and never becomes the live default.
6. P4b: a restart between teach and read leaves every E answer and margin bit-equal (red already in PR 93: marked actor
   survives a real restart); plus no journal entry for a refused percept (pre-append check red).

## Outcomes
- All pass: recommend the default flip for new binds; the live flip proceeds on C+D's recommendation under Luan's
  Dec 11 09:31Z rule and is reported after. Live use also needs the READER_CODE_LIVE refusal lifted by a dated line.
- Bar 1 fails: E.S1 is not released; report to G5 that parts_informative is not met.
- Bar 5 fails only: G5 flagged part reader only.
- Any other fail: no default flip; report which bar and the per-problem rows.

## Not covered
Certificates, reader_d1 / PA-I and composites refuse E by name until re-derived (lens D list); grown feed with E is
untested here.
