# F32 carried-vs-reset probe: the registered rule and its addenda (moved verbatim from the script header)

> **F32 scope (2026-12-06, A+B):** every F32 claim in this record holds for the POOL only. The return port's afferents carry across taught episodes today (pin d2d80eef); the boundary rule is owed (design row RETURN-EPISODE-BOUNDARY in docs/handoff/BATTERY-OWED-f32.md).

The probe script `research/f32_carried_vs_reset_probe.py` was a one-off measurement in an ungoverned zone
(`tools/p4c_ratchet.py --assert` read research 25 > baseline 24 on it), so it is retired from the tree. Its
header, which is the registered rule, is kept below byte for byte. The script as run is recoverable with
`git show df560b87:research/f32_carried_vs_reset_probe.py`. Logs: `f32-carried-vs-reset-1205.log` (first
run) and `f32-addendum1-dev-seeds-1205.log` (addendum 1), both in this directory.

```text
F32 measure-first probe (owner ruling 2026-12-05 04:56Z, item 3): on a per-episode
copy.deepcopy(brain.reservoir) fork, does the posed reader do better when the fork KEEPS the brain's
live ongoing state (CARRIED) or resets it first (RESET)? Exploratory, one run, nothing frozen.

REGISTERED BEFORE THE FIRST RUN (this header is the rule; it is not edited after data):
- Live pool: make_reservoir(seed), the brain's own factory. Between posed episodes it receives
  K_WAKE wake percepts (uniform [0,1) N_IN vectors from rng(seed)), standing in for the live tick.
- Arms (each episode, teach and held-out alike, walked by the same per-turn pool_features):
    RESET   fork = deepcopy(live); fork.reset_carriers(); walk.   (today's semantics on THE pool)
    CARRIED fork = deepcopy(live); walk (no reset).
- Outcome: RSTDP_D held-out accuracy (g5_part_d_cells._run_label_arm, unchanged), per (seed, cell).
- Decision: CARRIED is preferred only if its paired mean accuracy gain over RESET across all
  (seed, cell) pairs exceeds 2 standard errors of the paired difference. Otherwise RESET is built
  (it also needs no event-time state recorded for replay).
- Controls, each must hold or the run is VOID:
    C1 twin: a second CARRIED run from the same seed reproduces every feature bit for bit.
    C2 live untouched: after all forked episodes, the live pool's fingerprint equals a twin live pool
       that received only the wake percepts.
    C3 red (reachable): driving the live pool itself for one episode changes its fingerprint vs C2's twin.
    C4 ungrown identity: a RESET fork's features equal a fresh make_reservoir(seed) reset copy's.
Run: PYTHONPATH=src python research/f32_carried_vs_reset_probe.py

ADDENDUM 1, 2026-12-05 08:55Z, REGISTERED BEFORE ITS RUN (nothing above is edited; the first run is
reproducible at commit a292a585 and its log is evidence/f32-carried-vs-reset-1205.log):
- DISCLOSURE (reviewer C): the first run's seeds 9100-9105 lie inside G3's CONFIRMATORY_SEEDS
  (9100-9107, instruments/growth_campaign.py), a block that is "read once". Exposed at those seeds:
  the Part D cells' teach and future episodes, and RSTDP_D held-out accuracy on reset and carried
  forks of make_reservoir(seed). No G3 arm ran, no unit was grown and no R(arm, s) was computed.
  The first run's DECISION is not relied on; whether G3 re-claims its block is G3's own amendment.
- The first run recomputed with the SEED as the unit (reviewer B; exposed data, used only to size
  this rerun): d_s = mean over the 5 cells of (carried - reset); n 6, mean -0.1156, SD 0.0694,
  SE 0.0283, 2SE 0.0566.
- RERUN on DEV seeds 9060-9070 (growth_campaign.DEV_SEEDS, "exposed: design measurements"). S = 11
  from that measured SD: one-sided .05, power .8, for HALF the first run's effect (0.058; d 0.83).
- UNIT: the seed. CARRIED only if mean_s(d_s) > 2 SE over seeds; otherwise RESET. The
  (seed, cell)-pair figure is printed for reference and decides nothing.
- THIRD ARM, FACTORY (the P2 A/B owed before the posed-door factory pool retires): pd_pool(seed,
  "carry"), reset_carriers() before each episode, walked by the same _walk. e_s = mean over cells of
  (reset fork - factory). The retirement proceeds unless mean_s(e_s) < -2 SE over seeds (the fork of
  THE reservoir is worse); then nothing retires and the figure goes to the coordinator. Both pools
  are make_pool("lsm", PD_POOL_CONFIG, <recording seed>, "carried", window=0); only the recording
  seed differs, so no systematic difference is expected and equality of means is not claimed.
- C5 (else VOID): FACTORY's features through _walk equal pdc._path(seed, "carry", ...) bit for bit.
- Printed, no rule (reviewer A's scale point): copy.deepcopy(pool) seconds at this pool size.

ADDENDUM 2, 2026-12-05, WRITTEN AFTER ADDENDUM 1's RUN (a result note; nothing above is edited; the log is
evidence/f32-addendum1-dev-seeds-1205.log, commit dc3d7394):
- DECISION RESET. By seed, n 11: mean(carried - reset) -0.1205, SE 0.0210, 2SE 0.0421. No control voided
  (C1-C5). It agrees with the first run (exposed seeds 9100-9105: -0.1156, SE 0.0283).
- SCOPE: an ungrown pool, and ten uniform random percepts between episodes standing in for live state.
  RESET is decided for that case only; a grown pool and the real tick's percepts are not read here.
- RETIREMENT A/B. By seed, n 11: mean(fork - factory) -0.0227, SE 0.0434, 2SE 0.0867. The registered rule
  (stop only below -2 SE) reads PROCEED. That is "no regression shown", a DESCRIPTIVE reading: the interval
  -0.1094 to +0.0640 spans -0.05, so against a 0.05 margin it is INCONCLUSIVE, and "no worse" is not
  claimed (reviewers C and D). dc3d7394's subject line overstated it. The retirement (760d40c8) rests on
  the structural argument and the identical-input mechanism A/B in that commit, not on this figure.
- deepcopy(pool) at N=256: 0.00315 s.
```
