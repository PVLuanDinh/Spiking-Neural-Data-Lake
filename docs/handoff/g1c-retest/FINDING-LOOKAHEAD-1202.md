# FINDING 2026-12-02: v26's red (a) cannot fire through the brain's input map (pin-caused control miss)

Status: found at harness-build time, BEFORE any registered CI-IN datum (no Gate 1 read of scored recordings 1-13, no POOL-IR
impulse, no TAG 222/2222/212/2212 draw, no section-8 position 1..86 read). Section 4's rule applies: a control miss before the
first datum is a bug-versus-pin judgement, proposed by the builder and acked by both reviewers; a pin-caused miss needs a new version.

## The registered check
Section 4 / 5: the production harness owes a planted look-ahead case (SeedSequence([232, i]), i = 1..26) on which the
dependency-removed red (a) reads MET with the leak (the Carried path sees frame t), else the red fails only by chance (P8).

## Reading (harness 0284f12e, clean tree; encoder pinned per 0a item 11, record sha 3c8c00604116; pool seed 0)
- Carried leg, with the leak: t = 0.270, NOT MET (t_crit(25) = 1.7081), mean D 0.0012. File: LOOKAHEAD-232-1202.out.
- Oracle leg, with the leak: t = 106.214, MET.

## Localisation (test-only TAG 9003, synthetic): LOOKAHEAD-READABLE-DRIVE-1202.out
Same arms, shift, readout and t rule, with the encoder output replaced by a fixed 64-wide pattern per category:
leak t = 106.072 (MET), no leak t = 0.187 (NOT MET). So the pool, the arms, the shift, the readout and the t rule are sound;
the miss is 0a item 2, the input map: u = EncoderInput(frame) does not carry the raw-frame category (section 1b's target).

Corroboration (pooled ridge, held out):
- synthetic, test-only TAG 9002, 30 recordings: category from u 0.060, from the pool 0.058 (chance 0.05).
- SHD TEST split (40 recordings, indices 0..1950 step 50; outside G1C-NEW's dev sample; run through the production arms):
  raw frame 0.529, u 0.218, pool 0.176 (majority class 0.158). Per-recording leak accuracy: raw 0.188, u 0.160, pool 0.144.
  Disclosed for the reviewers to judge: this is a look at real frames through the production arms, not a registered datum.

## Every run of the registered TAG 232 so far (all disclosed)
1. untrained test encoder (seed 11), n = 8: leak t 0.728, no-leak t 1.049; oracle leak (n = 26) t 106.214.
2. pinned encoder, n = 8, leak: t 0.120 (uncommitted tree).
3. pinned encoder, n = 26, leak: t 0.270 (uncommitted tree 38bd392c+), reproduced on clean 0284f12e: t 0.270.

## Judgement proposed (builder): PIN, not bug
Cause: 0a item 2 changed the pool's drive to the ENC input map, and 0a re-measured the delay-line controls on the new pin but
never re-derived section 5's synthetic recordings through the encoder. The encoder was trained on two task classes; its
output does not carry the channel-group category that 1b defines as the target, so neither a planted leak nor a real carry
of that target can be read from the pool. v26 is therefore not run as written; a new version, or a different disposition,
is the owner's choice. Not done: no leak redesign (that would tune a control after seeing it fail).

## Disposition (owner, 2026-12-02 23:13Z, verbatim: "Pause step 3 and go to step 4")
Step 3 is PAUSED, blocked by the instrument on the brain as built, with no registered datum read. Not a null and not a
NULL-RECORD (nothing was measured on the claim). Re-open with a new PREREG version after the reservoir / encoder
input-widening row (lanes/tickets/RESERVOIR-INPUT-WIDEN). The harness built for v26 (g1c_real_pool.py, pool_ir.py at
the T_in 1 pin) stays as the governed instrument for that version.
