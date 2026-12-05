## 0b. v6 RE-CUT: the brain as built after CI-IN (2026-12-02; DRAFT, unfrozen, owes the four reviews of s12)
v5.15 (sha12 3bed53c1529d, kept) predates the CI-IN build (branch claude/project-thread-gseyoc, PR #14, not on origin/main). Every item
below SUPERSEDES the v5.15 text it names; nothing else changes. The freezing A-section re-cites every sha at the freeze head (s10).
1. **Front end (supersedes s3.5 "FRONT END = RAW FRAMES, no learned ear" and "D14's P (64 x 700)"; s2's "NO PRETRAINED EAR AT ALL" and
   "An ear fit on base-task classes is REJECTED" STAND).** Owner, 2026-12-03, verbatim: "Train a class-agnostic encoder for C1". The
   front end is decided by CI-IN AGN r1 (frozen 0b24d0d0, A-section acked 417024e1): AGN (EpropAudioNet 700 -> 64, trained label-free
   by per-step e-prop to predict the next frame's channel-group category, on task 1's recordings only, INSIDE the stream during task 1,
   then FROZEN) if it beats PROJ and its untrained twin on validation speakers {6, 9}; otherwise PROJ (r5's label-free fixed projection,
   rebuilt for the CI1 brain only). ENC (task-1 LABELS) is never CI1's front end. Whichever wins, its record is in the lake
   (ci_in_input_map.json) and every arm of a seed shares it. **RESULT (CI-IN AGN r1 look 1, n 10, RESULT-CI-IN-AGN-LOOK1-1203.md): AGN NOT adopted (AGN - UNT decided null by futility, mean
   -0.001); CI1's front end is PROJ**: r5's fixed label-free projection (700 -> 64, seeded, non-negative, map g with its own c, N and c fit
   in-stream on task 1), rebuilt for the CI1 brain only (the brain's own input_projection.py stays retired; P2 is about the brain's one
   map, and CI1's brain is a dedicated test brain). PROJ's r5 RS deficit to RAW is disclosed beside every CI1 number.
   **P2 RULED (both reviewers):** ONE input-map class with a schema field and a schema-dispatched from_record, and ONE restore path
   (Brain._restore_input_map dispatches on the record's schema). input_projection.py is NOT restored; its formula is ported as the
   second schema ("ci_in.projection.v1"). Reds, registered: (i) a PROJ brain reopened restores a byte-identical map; (ii) a mismatched
   PROJ record is refused; (iii) an unknown schema is refused; (iv) the default brain (no input map) is byte-identical to the parent.
   Dormancy disposition of the projection schema on the default brain: reached only from the CI1 driver; if the dormancy gate reds on
   it, an EXEMPT row whose expiry is CI1's terminal record.
   **N and c of PROJ are fit IN-STREAM on task 1** (K-2): ONE fit pass over task 1's recordings BEFORE task 1's first wake tick (not a
   running estimate), then frozen for task 1 and tasks 2..10; v6's earlier "PROJ sees no data before the stream" is withdrawn (fitting on all-class learner data would make them
   pre-stream statistics).
   **Scope (E-3):** in v1 the front end and the pool reach NO scored learner (the grower reads percept only), so every CI1 claim is
   scoped to the grower and replay; no CI1 sentence credits the front end or the pool.
   **A later AGN result** (e.g. its 10x re-test charging) changes CI1's front end only through a NEW version before data, never in a
   frozen run.
   **Grower width (supersedes A1.3's 956; verified on a7b52b6e):** the grower observes res["percept"] ONLY, 700 wide
   (Brain._wake_tick -> learner.observe(percept)); the pool's phi is NOT consumed (brain.py comment beside make_reservoir: "its output is
   NOT consumed yet"; D14 A24.2's percept + phi feed exists only on branch claude/d14-build). The front end reaches the pool only, so in
   v1 the front end does not change what the grower learns from.
2. **Pool timing (supersedes s3.4 K1 "about 0.9^8 = 0.43 per percept at T_in 8").** Live pin (T_in, lambda) = (1, 0.9)
   (carried_state_campaign.TUNED, read at origin/main cefb75a6): one kernel tick per frame, so the carried membrane retains 0.9 of a
   difference per percept, not 0.43. The within-task wrong-recording ACTIVITY leak K1 discloses is therefore LARGER than v5.15 says
   (about 0.9^100 = 2.7e-5 across a whole 100-frame recording by leak alone, so it reaches mainly the first frames of the next
   recording; recurrence is not assumed absent). Still disclosed, not removed; it still does not cross TASK boundaries (new process).
2b. **Pool across TASKS (supersedes s3.4 K1 and item 2's "does not cross TASK boundaries (new process)"; verified):** a persisted
   brain RESTORES the pool at construction (Brain._restore_reservoir, reservoir_pool.json): four fields come back, the membrane state,
   acc (in flight), the tick index and the delay rings. **RULED (both reviewers): DISCLOSE, do not reset.** Store-audit row added:
   "reservoir pool state (state, acc, tick index, rings) | brain.py _restore_reservoir / _flush_reservoir | CANNOT CARRY a past sample
   to a scored learner in v1 (phi is not consumed) | red: CI0's R-9'". Measured, not read (B's condition): a one-seed invariance
   record on the calibration block, every arm's per-task accuracies BYTE-EQUAL with the pool restored versus reset at each task start,
   with a planted phi -> grower stub that must break the equality. The pool reset happens ONLY in that one-seed invariance record, never in a
   counted run. Binding tripwire: if anything starts consuming the pool's output,
   CI1 re-opens (a new version) before data.
2c. **Journal width (new; verified):** KIND_SPECS["percept"]["encoders"] holds only "arm.percept gained width=64", and
   Brain._record_percept refuses any other width, so a persisted CI1 brain (learner_dim 700) journals NO percepts and per-task reopen
   hydration cannot work for any arm. The CI1 driver's FIRST commit registers the width-700 percept tag, which must pass all THREE
   width checks, each with its own red: the journal write (_record_percept), hydration (the reopen read), and the codec
   (pack/unpack at 700); the refusal red for an unregistered width is kept. CI0 depends on it and does not own it.
3. **Carried pool state is not assumed to help (new).** CI-IN measured the pool adding +0.008 over its own input (R4 red, N 256,
   N_IN 64) and step 3 (G1C-NEW, T129) is PAUSED with nothing measured (its leak red cannot fire through the encoder; FINDING-
   LOOKAHEAD-1202.md). No CI1 sentence may rely on phi carrying history; phi is a 256-wide feature of the current input.
4. **Class order (pins s3 "a seeded permutation, the SAME for every arm of a seed").** order(seed) = random.Random(zlib.crc32(
   b"s_class_order:<seed>")).sample(range(20), 20); task t = classes order[2(t-1)], order[2(t-1)+1] (FREEZE-CI-IN-PROJ-r5.1.md
   clarification; the encoder of item 1 uses the same order).
5. **Lake records (supersedes s3.5 DISCLOSURE "the lake carries only the projection record").** The lake carries the input-map
   record (item 1) and the v1 percept codec ("v1:" + base64(zlib(little-endian float64)); 56.8x measured, CODEC-MEASURE-1201.md);
   s9's memory cap paragraph cites that ratio as measured, not as a bound.
6. **Route words (supersedes "frames must pass P" in s3.5 and the fold rows citing it).** Frames pass the input map; the CI1 brain is
   make_brain(seed, percept_source=<stretch frames>, learner_dim=700, attention=False, input_map=EncoderInput(...)).
   Brain.set_class_target(label) is the label route and Brain.break_chain() is K1's chain break (both built, branch above).
7. **Line cites (s3 store census rows 7b, 14, 16, 17 and every "brain.py :NNNN").** Re-cited BY SYMBOL at the freeze head; a line
   number in v5.15 is a pointer into the November tree, never a pin.
8. **M2, named (for CI-IN r5.1's R1, which cites "M2 = as defined in the frozen CI1 text").** M2 := ACC_final(R) - ACC_final(P_NAIVE)
   per seed, R := P_NAIVE + replay(M) (s5); its VOID floor is s5's (one-sided upper 80% bound < 3 pp). No other change to s5.
8b. **Seeds (supersedes s7 line 73; BLOCKING finding from the steps 6-8 thread, verified on a7b52b6e):** v5.15's blocks
   (4_100_001-4_100_004, 4_200_000 + r, 4_300_000 + r) are REFUSED by the brain since D14 (engine/brain.py RESERVOIR_SEED_MAX =
   999_999; reservoir_recording_seed raises outside [0, 999_999]). New blocks, same roles: calibration 741_001-741_004 (never counted),
   counted 742_000 + r, reserve 743_000 + r (r < 1,000). Disjointness, checked by a word-boundary scan of src/ and tests/ for any
   six-digit literal in 741_000-743_999 (none found; nearest 733753, 757954) and against the CI-IN / AGN / RIW blocks (9000-9604) and CI0's block (750_000-750_999).
   The driver re-runs that scan and refuses a collision.
8c. **Claim arm (CLAIM-ARM-DELTA-1203.md items 2-5, folded):** (i) "same body" includes the front end and the pool: every arm of a seed
   (E_SCOPED, E_REFIT, P_NAIVE, R, P_SCOPED) uses the seed's ONE input-map record (item 1: PROJ) and the same pool configuration;
   (ii) R's replay(M) STORE holds the RAW 700-wide stretch frames (v1 codec), not post-map or post-pool features, and the store
   IS persisted; replayed recordings drive the same wake path with journaling OFF for every replay event (CI0 item 14: replay is never
   persisted), so nothing replayed comes back at reopen as "hydrated". Their grower transitions enter the task-scoped buffer tagged
   origin "replay" in R's in-process R-L2 ledger, rebuilt at each reopen from the persisted store and the task schedule; K1's chain
   break applies at each replayed recording boundary. **No stitching across a replay segment (kernel r2):** every replay event that
   is not journaled still CONSUMES a journal sequence number (pseq) through the same write-ahead sink, so the skipped events leave
   the visible gap hydration already breaks the chain at; no live pair can be formed across a replay segment. The journaling-off switch
   is NEW code: an explicit Brain.set_percept_origin("replay") token (CI0's design; today a refused journal write makes observe raise),
   unset by default, with the default brain byte-identical; under it the sink consumes the pseq and writes nothing.
   The skip is its own outcome "skipped", distinct from refused or failed: it never sets _r2_fault or the all-kind latch and never
   raises in observe. Red: after a replay segment, live journal events == live ticks, with a planted variant where the skip takes the
   refusal path (which latches and must fail the red). Reds: replay counts
   are equal across a reopen; no replay event is in the journal (a planted journaled replay event is detected); no hydrated pair spans
   a replay segment, and a planted no-gap variant (the skip consumes no pseq) must produce such a pair. CI0's text carries the same design; (iii) replay bytes disclosed: 18 classes x 20 recordings x 100 x 700 x 8 B =
   201.6 MB as float64, about 3.5 MB in the lake at the measured 56.8x, measured on the calibration block beside E's lake bytes;
   (iv) the CI0 keys per arm (E_SCOPED / E_REFIT / P_NAIVE / R / P_SCOPED as listed in CLAIM-ARM-DELTA-1203.md item 5), handed to
   step 5 so CI0 names the "replay" origin.
9. **Test split (s2, D-340 stands):** CI-IN r5.1 scored on the SHD test split, which s2 calls spent; that use is disclosed here and
   nothing in CI1 or AGN r1 reads it (AGN r1 scores validation speakers {6, 9}).
10. **Freeze point (s10, unchanged rule, states named):** D14 landed (origin/main); CI-IN BUILT on the branch above, NOT landed
   (PR #14; P4c amendment: claimable for main only after it lands); CI0 state to be named in the freezing A-section; and a THIRD
   dependency, the reservoir input-widening row (RIW): if it changes N or N_IN, item 1's front end and item 1's grower note are
   re-read before freeze. CI-IN's +0.008 pool gain is disclosed: no CI1 sentence credits the reservoir for retention.
