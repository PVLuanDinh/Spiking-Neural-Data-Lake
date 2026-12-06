# Post-freeze notes (dated; the hashed pre-registration is untouched)
- 2026-12-05 17:4xZ (reviewer B, freeze confirm): at (700, 2048) the zero-leak floor reads 0.056, above the leak red's
  fire line of 0.02, so a leak red that "fires" there says little by itself. That cell's leak red is also read against
  a floor (amp 1e-6) run on the pilot seeds 9600-9604, REPORT-ONLY, run after the arms (pilot/run_floor_pilot.sh).
- 2026-12-05 17:4xZ (reviewer A, freeze confirm): a null at (700, 2048) must state that its leak sensitivity is the
  weakest of the four (floor above the bar; amps 0.01-0.05 not run there). At (700, 256) the pick clears its floor rule
  by 0.02 (gain 0.060 vs floor + DELTA_POOL 0.040), inside dev-check noise; the result carries this line.
- 2026-12-05 (reviewer B): FREEZE-RIW.md's time corrected to 17:37Z (its push).
- 2026-12-05: frozen seed claim 9599-9699 (9599 dev; 9600-9604 pilot; 9605 the simulation's numpy seed only;
  9610-9699 confirmatory; 9606-9609 unused). SEEDS.md board line 79: "widening (RIW, PR 17) CLAIMED 9599-9699", citing
  FREEZE-RIW eaacd2a4 and prereg sha f0f4cb21; board (80 lines) sha256 f4d8cd34c127f222fe8d5977a586ceebba94a1ece65d46f94aa5aa6be8da6535.
- 2026-12-06 08:1xZ (reviewer B, via coordinator): TRANSFER GAP. The 64-wide cells feed the pool through the retired
  random projection (instrument arm only). If the outcome rule picks (64, 2048) and the brain is then widened behind its
  trained 64-wide encoder, what RIW measured (random 64-wide input) is not what is built (trained 64-wide input); that
  build owes its own check of the encoder-fed pool before any claim, and the result states the gap.
