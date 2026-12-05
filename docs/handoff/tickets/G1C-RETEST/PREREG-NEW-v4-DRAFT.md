# G1C-NEW PRE-REGISTRATION v4 (DRAFT for review, NOT frozen; v3 sha12 f07b32d57453 folded per the four builder-queue items, see the v4 fold index at the end; v2 171ee5361743 folds kept): carried vs settled reservoir state on the CI-IN raw-frame stream

Author: g1c-new-prereg (v1-v3), t1110-builder (v4), 2026-11-10. Replaces PREREG-NEW-DRAFT.md (reviewed REWRITE, OPENCODE-REVIEW-1109 section 5.1; left unedited). Built from seed v2
(PREREG-SEED.md, sha12 6e29a32b87bb), D-446, D-453. Code facts read at origin/main f93f94f9 (`recurrent_pool.py` KernelLsmPool: THR 1.0, DELAY 1,
V_RESET 0, REFRAC 0, S_SETTLE 64, WINDOW 256, `percept_drive` = mean of fired masks over T_in ticks; units that fire reset to 0). Facts not read at that sha
are marked UNVERIFIED. Docs-only: nothing run on the brain, no pytest, no repo edit.

## 0. Placement and the disclosed prior
- Placement (D-453 addendum 23:41:58; ROW-ORDER v15 665f02aac111): **D14 -> CI-IN -> G1C-NEW -> CI1 v1.** The pool under test is D14's pool on the CI-IN brain, so
  no recording exists before D14 and CI-IN land. G1C-NEW runs before CI1 v1's first run; it is a cheap read that tells CI1 what the carried reservoir does with
  history.
- **Disclosed prior (2026-10-03, g1c-carried-state.md :471):** primary D = accuracy(Carried) - accuracy(Settled) = **-0.0074**, sd 0.0191, **t = -2.14**, S = 31
  (8 / 22 / 1 seeds up / down / tie): carried was WORSE than settled. The stream-history reading (e1)-(e1-0) was +0.0011, sd 0.0111, NOT met, so the null was
  worded **stream-null**: the live stream had no usable one-step history. D14 nevertheless defaults the reservoir to CARRIED. This test is NEW (different stream),
  not a re-test of that null; that null is not scale-re-testable (D-446 item 1).
- Disclosure: the 10-03 sd (0.0191) is the planning SD below. It comes from a different stream and is UNVERIFIED for CI-IN.
- Data rule: SHD **TEST split is spent**; only dev-split recordings are used. A recording used to measure POOL-IR impulses is not scored.

## 1. Question and claim
Primary endpoint: D = accuracy(Carried) - accuracy(Settled), same recording, same reference readout, mean over scored segments (None = miss), one value per
recording. A PASS licenses only "carried state improves prospective prediction through this fixed decoder on the CI-IN frame stream" and nothing wider. Claimed
effect Delta = **0.0100** accuracy (author-stated smallest effect of interest; the owner may veto; it is near the 10-03 mde 0.0088 at S = 31).

## 2. Order of gates (all fixed before any primary data)
POOL-IR (section 4) and Gate 1 (section 3) are measured first; Gate 2 (section 5) second; the primary (section 7) runs only if every gate is MET or
carries a stated non-run disposition. A gate that fails does not become VOID unless its own positive control fails.

## 3. GATE 1: the CI-IN stream has history (else it is the same null again)
- Reading: per recording, accuracy(e1) - accuracy(e1-0) through the same reference readout (g1c 2.6). Paired one-sided t over the recordings, alpha = .05.
- **Threshold stated here:** MET iff t > t_crit(df) at the Gate 1 evaluation (look 2 of section 8, n = 13: t_crit = 1.7823, rounded up 1.783; UNVERIFIED
  against the repo's T_BAR helper, which the build must tie by assertion as g1c did). Planning SD 0.0111 (g1c :470); mde at n = 13 = 2.487 x 0.0111 / sqrt(13) =
  **0.0077**. Gate 1's contrast (e1 - e1-0, stream history) is NOT the primary's (Carried - Settled), so 0.0077 is not compared to Delta. Gate 1's own smallest
  effect of interest is declared here: **delta_G1 = 0.0100** accuracy (author-set, equal in size to Delta by choice, not derived from it; no mapping from a
  history effect to a primary effect is claimed; the owner may veto). Since mde 0.0077 <= delta_G1, a not-MET Gate 1 is an informative null at that declared
  size (stream-null again), not underpowered. Disclosed: the 10-03 observed history effect was +0.0011, below this mde, so Gate 1 is expected to read not-MET
  if CI-IN behaves like the 10-03 stream.
- **Positive control (R-b6 shape):** a synthetic stream through the same instrument in which the next category is a fixed function of the previous one must read
  MET. If it does not, Gate 1 is VOID (instrument blind).
- **Reachable red:** the same CI-IN recordings with frames shuffled within each recording must read NOT MET. If the shuffled stream reads MET, Gate 1 is
  VOID (the reading detects something that is not history).
- If NOT MET with controls valid: record "CI-IN stream-null"; the primary is NOT-RUN; NULL-RECORD per section 9.

## 4. POOL-IR: the pre-registered impulse-response measurement (the ONLY source of any lag)
No lag in this document comes from arithmetic. Not lag 1, not lag 5, not 0.9^8 = 0.43 (that figure is only the subthreshold leak per frame, a lower bound; the
pool is R_B3, k 32, where recurrent reverberation may carry longer).
- **Object:** D14's KernelLsmPool on the CI-IN brain (T_in = 8 kernel ticks per frame, lambda 0.9 per kernel tick as in D14 PREREG; UNVERIFIED here, the build
  reads the values from the live config and states them). Units, k and seeds are read from the same config.
- **Unit of measurement: kernel ticks**, reported also in frames (1 frame = T_in ticks). Lags are measured out to **64 frames** (512 ticks at T_in = 8; the span
  is 64, not 32, so Gate 2's red in section 5 has headroom beyond L_IR).
- **Start state (fixed here):** both pools start from the ZERO state (every membrane 0, no charge in flight, refractory 0), then BOTH receive the same
  warm-up of W = 16 frames (128 ticks) of the real CI-IN drive taken from the frames of the impulse frame's own recording immediately before it; the state at
  the end of the warm-up is identical in the two pools. The primary POOL-IR reading is this WARMED start (the carried arm is always warmed). A zero-state-start
  impulse is also run and reported beside it, never decisive. W = 16 is DERIVED, not picked: over W x T_in = 128 ticks the subthreshold leak alone retains 0.9^128 = 1.4e-6 of a start-state difference (|ln 0.9| x 128 = 13.5), which is below one fixed-point step of the quantized weights (2^-frac_bits) for any frac_bits <= 16 at unit scale, so the zero-state start difference is gone from the leak path by the end of the warm-up. Recurrent reverberation could outlast that; it is not assumed absent, which is why the zero-state start is reported beside and the two L_IR values must agree to within 1 frame, else the warm-up is recorded as insufficient and the larger L_IR is the reported one. UNVERIFIED: the live lambda and T_in (the build reads them from the D14 config; if lambda is larger, W is recomputed by the same line, with W x T_in >= 14 / |ln lambda| ticks).
- **Impulse frame rule (v4; fixes impulses with fewer than 16 prior frames):** the impulse frame of a recording is the FIRST frame with index >= 16 whose drive is not all-zero (a silent frame cannot be an impulse). Frames 0..15, or the 16 frames immediately before the impulse frame when it is later than index 16, are the warm-up, so every impulse has a full W = 16 frames of its own recording before it and an impulse with fewer than 16 prior frames cannot occur. A recording with no non-zero frame at index >= 16, or fewer than 17 frames, is EXCLUDED and replaced by the next recording in the order of section 8 (exclusions and replacements counted and reported; the replacement draws from the 1,741 unlisted dev recordings, never from the scored 26).
- **Protocol:** two pools from that identical warmed state, one frame-pulse apart: the IMPULSED pool receives one real CI-IN frame drive for T_in ticks at
  frame 0, the BASE pool receives zero drive; both then receive zero drive for 64 frames. Same realization, same seed, no reset between. R = 20 impulses,
  **one per recording, 20 distinct unscored dev recordings** (R UNVERIFIED as sufficient; the build states the measured spread).
- **Quantity:** d(L) = fraction of pool units whose frame output (mean fired mask over that frame's T_in ticks, the value the readout sees) differs between the
  IMPULSED and BASE pool at frame lag L (L = 1 is the frame right after the impulse frame). Also logged per tick: units whose membrane or fired bit differs.
- **"Trace present" threshold, fixed here before data:** trace present at lag L iff d(L) >= **0.02** (at least 6 of 256 units) in at least 80% of the R impulses.
  Rationale: below ~6 units the difference is inside what one boundary spike can produce; UNVERIFIED as a calibrated floor, which is why the controls below must
  fire first.
- **L_IR** = the largest L <= 64 such that trace is present at every lag 1..L (consecutive). L_IR = 0 if trace is absent already at lag 1.
- **Positive control (delay lines; own reads, because a lone delay at lag 5 has trace at lag 5 only and so reads L_IR = 0 under the consecutive definition):**
  two feed-forward harness banks, bank A (receives the impulse drive) to bank B (the read bank, no outgoing edges, no recurrence: a recurrent or self-edge
  delay line would re-fire and show trace at lags 5, 10, 15 ...). (i) **Single delay:** A to B identity edges, one delay of 40 ticks = frame lag **5**. Read:
  the set of lags with trace present (same 0.02 / 80% rule, over bank B's units) must be exactly {5}; lags 1-4 and 6-64 absent. (ii) **Tapped delay:** A to B
  identity edges at delays 8, 16, 24, 32, 40 ticks (frame lags 1-5). Read: the standard L_IR must be **5** and trace absent at every lag 6-64. If (i) or (ii)
  misses, POOL-IR is blind and nothing downstream is read (VOID by instrument). Both are checked before any CI-IN impulse.
- **Code path for a delay longer than KernelLsmPool.DELAY = 1 (read at origin/main f93f94f9, `kernel_tick.py` and `recurrent_pool.py`):** DELAY is a class
  constant (`recurrent_pool.py` :580) and `KernelLsmPool._edges` returns `np.full(units * fan_in, self.DELAY)` (:613), so the real pool cannot carry a delay
  of 40. The delay representation is the `delay` array of `Synapses(pre, post, weight, delay, n_units, p_parts, frac_bits, max_delay)` (`kernel_tick.py` :153):
  bundles keyed (pre, partition, delay), per-partition rings of `max_delay + 1` slots, delays must be >= 1 and <= `max_delay` (`compile_bundles` :91 refuses
  otherwise), delivery at tick + delay (`_route` :237). So the controls run through a **harness-built `Synapses` with delay = 8..40 handed to `KernelTick`
  (:179) directly**, not through KernelLsmPool; subclassing KernelLsmPool to override DELAY is NOT used, because other pool code states "every delay is 1"
  (:846, :1170). **HARNESS PROBE BUILT (v4):** `D:\AI-project\lanes\tickets\G1C-RETEST\pool_ir_delay_probe.py`, run 2026-11-10 against kernel_state.py and kernel_tick.py exported from origin/main f93f94f9 (`.venv-lake` python, -I). Bank A (units 0..255, driven through `tick(ext_q)`) to bank B (units 256..511, read bank) by identity edges with the delays above, T_in = 8, decay 0.9, threshold 1.0, R = 20 random half-active impulse frames, 80% rule. Result: **(i) single delay 40 reads lags exactly [5]; (ii) tapped delays 8-40 read lags [1, 2, 3, 4, 5], L_IR 5, absent at 6-64**; reds that fire: a recurrent self-edge on bank B reads lags 5..64 (re-firing, so the feed-forward restriction is what makes the control valid), and an impulse of nothing reads d(L) = 0 at every lag. So both controls are reachable on the real kernel and cannot pass trivially. **Still UNVERIFIED / owed to the build:** the probe uses synthetic random frames, not CI-IN drive; the production harness (a registered module with a red-first test, not a ticket-folder script) lands with the G1C-NEW row after freeze; its sha is pinned in the freeze record. The impulse measurement on the real pool and the negative control below use
  KernelLsmPool unchanged.
- **Negative control:** the same pool with recurrent weights zeroed (leak only) must read L_IR no greater than 1; if it reads more, the measurement picks up
  something other than recurrence.
- **Rule for memory shorter than one frame (L_IR = 0):** the result is **STRUCTURAL / NOT-RUN**, never VOID. The record carries the POOL-IR measurement (d(L)
  curve in ticks and frames) and the passing controls. Meaning: the carried default has no frame-scale memory on CI-IN, which is a **finding against the carried
  default** reported to D14 A8.2 (owner-wait exception, D-453 item 3), not a blind harness. Per P8 item 4, a structural argument owes its own check: the controls
  above are that check. A frame-lag plant is not reachable in that case, so Gate 2 and the primary are NOT-RUN, and the record states why.

## 5. GATE 2: a reachable known positive inside the measured span
- The plant lag is **L_plant = ceil(L_IR / 2) frames**, from section 4 only (a design choice inside the span so the plant is not at the threshold edge; UNVERIFIED
  that half is detectable, which the run itself answers). If L_IR = 0, Gate 2 is NOT-RUN per section 4.
- Plant: a synthetic CI-IN-shaped stream in which the target category depends on the frame L_plant frames earlier. Carried - Settled must be MET (same t bar as
  the primary), else the harness is blind (VOID).
- **Reachable red (a constructed input that must fail):** the same plant at a lag **well beyond** L_IR: **L_red = L_IR + max(8, L_IR) frames**, accepted only if
  POOL-IR measured the trace GONE there, stated as d(L_red) <= **0.004** (at most 1 of 256 units) in at least 80% of the R impulses, and at every lag from L_red
  to 64. Trace present at 0.02 does not mean the trace is gone, so the margin is a measurement, not a gap in frames. If no such L_red <= 64 exists (L_IR large,
  or a residual perturbation never fades inside the span), the red is the plant with the dependency REMOVED, and the long-lag plant is reported, not decisive.
  The red must read Carried - Settled **NOT MET**. If it reads MET at an L_red that met the trace-gone criterion, or on the dependency-removed plant, the
  harness leaks history some other way (state not reset, window not pinned, readout memory) and every reading is VOID. If it reads MET at a lag where trace was
  not gone, that is a finding about the pool, not a void.
- The red for the Settled arm is in section 6.

## 6. The arms, and the pinned Settled window
- **Carried:** never resets. **Settled:** resets before every percept, runs S_SETTLE = 64 uncounted ticks on the CURRENT percept's drive, then T_in = 8 counted
  ticks (`percept_drive`, form "settled"), so it holds nothing from earlier percepts.
- **Window pinned: window = 0 for both arms.** The code default is WINDOW = 256 and a CI-IN recording has 100 bins, so at the default the Settled arm would run
  as Carried for every percept and never reset, making the arms identical.
- **Red that Settled resets (constructed, must fail):** (i) with window = 256 on a 100-bin recording, Settled features must equal Carried features exactly;
  that planted configuration must be detected and REFUSE (the arms-identical check fires). (ii) with window = 0, Settled row i must equal an independent
  derivation (fresh KernelState, 64 settle ticks, T_in counted ticks on percept i only) and must differ from Carried in at least one row of a recording that has
  history. Failing either is VOID.
- **KP1 on the Settled arm (g5 B2):** Settled rebuilds the KernelTick each percept, so D14's KP1 rule TI == KT - 1 cannot hold over a window. Fixed here: Settled's
  reach is counted **per percept**, KT_i == 64 + 8 = 72 with TI restarting at each rebuild, summed over rebuilds. The Carried arm keeps KP1 as frozen.
- **Control that is not the method:** the Settled arm; the within-block time shuffle D_shuf (g1c 2.6: Carried - Settled on shuffled blocks, expected near 0 and
  below the primary); and the frame-shuffled stream of Gate 1's red. A D that does not exceed D_shuf is not a carried-state effect.
- **Attribution (neuter per part, reported, never decisive):** Carried-NoRec (recurrent weights zeroed, leak only) vs Carried vs Settled separates recurrent
  carry from membrane leak; the 64 uncounted settle ticks are held fixed (they are the Settled arm's definition).

## 7. Primary, decision, reported beside
D per recording through the reference readout; one-sided paired t over recordings against the boundary of section 8; mean, one-sided lower bound and per-seed
up / down / tie reported against Delta. The grower's D is reported, never decisive. **Harm reading:** at the final look t < -t_crit is a measured harm of
carried state (the 10-03 sign), reported to D14 A8.2; the sequential boundaries below are benefit-only and not simulated for harm stops (UNVERIFIED).

## 8. Sample size (P1): sequential
- **Planning SD:** 0.0191 accuracy units, the paired SD of D on the 31 recordings of g1c (:471). **Accuracy units, not seconds** (the withdrawn draft's 1.728 s
  was a timing figure). UNVERIFIED on CI-IN; one pre-registered re-check at look 1 reports the observed SD but never changes the cap.
- **Deviation from seed v2 (PREREG-SEED.md :59, disclosed under P1):** the seed asks for a pilot SD measured on the NEW stream. This draft instead uses the
  10-03 SD (a different stream) with the look-1 re-check above. Reason: the draft is written before D14 and CI-IN land, so no CI-IN recording exists to pilot on;
  the reason weakens once CI-IN lands (POOL-IR runs on it before the primary). Consequence: if the true CI-IN SD is larger than 0.0191, mde at the cap exceeds
  Delta and the run ends INCONCLUSIVE by the rule below, a cost and not a hidden degree of freedom. The owner may instead order the seed's pilot, which costs
  at least 8 further unscored dev recordings (supply below rises to 54) and re-simulation of this section before freeze.
- **Fixed-sample target** at Delta = 0.0100, one-sided .05, power .8: **n = 24** (Monte Carlo on the t statistic, 200,000 paths; exact t-power would be
  confirmed by the build).
- **Looks (seed blocks = recordings):** 6, 13, 19, 26. **Alpha spending:** O'Brien-Fleming-type Lan-DeMets, one-sided total .05, spend(f) = 2[1 - Phi(1.96 /
  sqrt f)] with the one-sided z of **1.96** (2[1 - Phi(1.96)] = .05 at f = 1; the earlier text said 1.645, which spends .0999 total). Boundaries on the t statistic (Monte Carlo calibrated, 200,000 paths; the build recalculates with >= 2,000,000 paths or recursive integration before
  freeze, so these are approximate): look 1 (n 6) 9.12 (no practical stop); look 2 (n 13) 3.00; look 3 (n 19) 2.18; look 4 (n 26) 1.82.
- **Hard cap = 26**, the final look. The ratio 26 / 24 = 1.0833 is just that division, a derived number, not a sourced group-sequential inflation factor.
  Simulated (planned SD, 100,000 paths): power at the cap **0.813**, false-positive rate under the null
  **0.050**. Both must be re-run by the build before data; failing .8 / .05 voids the registration.
- **Futility (non-binding):** a futility stop is taken only at a look whose mde at the planning SD is at or below Delta. Mde by look (n 6, 13, 19, 26) =
  0.0194, 0.0132, 0.0109, **0.0093**: only look 4 qualifies (look 3's 0.0109 > 0.0100), so no early futility stop exists; look 4 stops at t < 0.
- Simulated outcome probabilities at the cap: planted null: cross 0.049, futility 0.499, cap uncrossed 0.452; planted effect Delta: cross 0.812, futility 0.004,
  uncrossed 0.184; 10-03 harm (-0.0074): cross 0.000, futility 0.975, uncrossed 0.025. INCONCLUSIVE is reported with its probability.
- **A futility stop or an uncrossed cap is NOT a null by itself.** It reports its mde (observed SD and planning SD); P8 item 4 decides: a null only if the mde at
  the cap is at or below Delta, else INCONCLUSIVE. It stops only at a look, on a written boundary; seeds added after an unregistered look void the reading.
  rule "one pre-registered run, its null is FINAL" from the withdrawn draft is dropped.
- **Recording supply, NAMED (v4):** the dev pool is the SHD train file `data/SHD/shd_train.h5` speakers **10 and 11** = **1,787 recordings** (789 + 998), the dev split as CI1 PREREG fixes it (dev_ids_sha **a1faaff3475c**, recomputed 2026-11-10 read-only: sha256 of the ascending int64 file indices of speakers 10 and 11, first 12 hex = a1faaff3475c, matching CI1). Order: sort those 1,787 indices by (zlib.crc32(b'g1c-new-v4:<index>'), index) ascending. **POOL-IR = the first 20; scored recordings = the next 26 in that order (scored block k = the k-th); replacements for any excluded recording = the 47th onward.** Resulting lists (file indices): POOL-IR [7942, 4256, 3608, 7317, 5861, 2389, 306, 6292, 3708, 6275, 1072, 6075, 32, 1676, 2737, 6471, 6496, 2189, 106, 4156] (list sha12 **60b7a0f4fc1a**, sha256 of the int64 little-endian bytes, first 12 hex); scored [6092, 3508, 3251, 402, 3408, 6192, 7117, 7513, 3655, 1776, 5269, 5034, 1795, 7517, 3008, 6592, 6728, 2633, 2885, 5534, 36, 6071, 5938, 3355, 1823, 7417] (list sha12 **a43eb1bc2c41**). Disjoint (checked); 46 >= 46 so the supply line is met on the file as counted. Speaker mix: POOL-IR 6 of speaker 10 and 14 of speaker 11; scored 14 and 12. The crc32 order is a fixed hash, not a stratified draw, so class balance is whatever it is (POOL-IR 20 labels span 11 distinct classes; scored 26 span 13), disclosed rather than tuned. Every listed recording has non-zero spikes in 10 ms bin 16 (POOL-IR 8 to 378, scored 3 to 397 spikes), so under the impulse rule the first candidate frame is used; the CI-IN binning itself is UNVERIFIED (CI-IN does not exist yet), so this check is repeated by the build on real CI-IN frames.
- **Consequences for the other dev users, disclosed:** (a) these 46 are spent for G1C-NEW; CI1 v1 (PREREG-DRAFT, dev reported-only) must exclude the 46 file indices or disclose the overlap; this needs the CI1 owner's acknowledgement before freeze. (b) the default ear `models/eprop_shd.pt` saw speakers 10 and 11 (D-358, CI1 PREREG): G1C-NEW uses the CI-IN raw-frame stream and the reference readout, no pretrained ear, so no future-label contamination enters; if the build finds any ear weights in the path the registration is void. (c) which of the 1,787 recordings maps to a CI-IN recording is UNVERIFIED until CI-IN lands (one SHD sample = one CI-IN recording is assumed).

## 8b. The author-chosen numbers, each with its reason (v4)
Five numbers in this document are the author's, not derived from data. Each is stated with its reason and what would overturn it; none is tuned on data.
| Number | Value | Reason | Overturn / owner |
|---|---|---|---|
| Delta (primary smallest effect of interest) | 0.0100 | One accuracy point, deliberately just above the 10-03 mde 0.0088 (S = 31), so a PASS cannot be an effect the 10-03 design could not have detected; the 10-03 observed effect was -0.0074, so the claim is a reversal of sign, not a refinement. Not derivable: no cost model maps accuracy to value here. | Owner veto; a power change re-simulates section 8. |
| delta_G1 (Gate 1) | 0.0100 | Set equal in size to Delta by choice so the two gates read at one resolution; no mapping from history effect to primary effect is claimed. Gate 1 mde 0.0077 <= 0.0100, so a not-MET is informative. | Owner veto. |
| Trace threshold | d(L) >= 0.02 in >= 80% of R | 0.02 x 256 = 5.12, i.e. >= 6 units: below ~6 units one boundary spike inside a frame can change a frame mean, so the cut sits above single-spike noise. The 80% is the repo's usual majority-of-runs bar; neither is derived. The controls fire first, and the no-impulse twin must read exactly 0 (probe red r2), so the floor is a materiality choice, not a noise floor. | If the controls pass at 0.02 but CI-IN shows d(L) hugging it, record the d(L) curve; the cut is never moved after data. |
| Trace-gone cut | d(L_red) <= 0.004 (1 of 256 units) | the smallest non-zero difference the quantity can take; "gone" means at most one unit differs. | same. |
| R (impulses) and W (warm-up) | R = 20; W = 16 | W is derived in section 4. R = 20 is an author choice with no derivation: it is the count the 46-recording supply line was sized on, and 80% of 20 is 16 impulses;  the build states the measured spread, and if the d(L) curve's spread across impulses makes the 80% call unstable (any lag decided by a 1-impulse change) it is reported. | Owner may order R = 40 (supply 66). |

## 9. What a null means: its scale axis, named in advance
- A null here (Gate 1 met, Gate 2 met, primary not crossed at a valid cap) is a **pool-null at the measured scale**, and the NULL-RECORD line is written into the
  evidence file with: units = the pool's (256 from g1c; read from the live config), ticks per recording = 100 frames x 8 = 800 kernel ticks (UNVERIFIED), seeds =
  recordings used (<= 26), mde = 0.0093 at the planning SD, retest state.
- **Scale axis of a null: pool units** (capacity mechanism; a 10x re-test = 10x units, 2,560). Stream length is NOT the axis (D-446: it adds precision and
  live-brain drift, not carry span); lambda and T_in are D14's selected parameters, not scaled here. POOL-IR's L_IR is reported beside every null as the
  measured carry span in ticks.
- The pool is an owner-drawn P4d part: **never deleted on a null.** A null reads retest=CANDIDATE (null-scale-triage.md); D14's default and its A8.2
  owner-wait exception stand. A Gate 1 not-MET result names the STREAM, with no unit axis. An L_IR = 0 result is STRUCTURAL (section 4).

## 10. Dispositions at a glance
| Outcome | Record |
|---|---|
| Gate 1 or POOL-IR positive control fails | VOID by instrument; fix and re-pre-register |
| Gate 1 not MET (controls valid) | CI-IN stream-null; primary NOT-RUN |
| L_IR = 0 (controls valid) | STRUCTURAL / NOT-RUN with the POOL-IR measurement; finding against the carried default |
| Gate 2 plant not MET, or its red MET | VOID by instrument |
| Primary crosses at a look | PASS (claim scoped as section 1) |
| Cap uncrossed, mde <= Delta | pool-null at the named scale (section 9), nothing deleted |
| Cap uncrossed, mde > Delta, or fewer than 26 recordings | INCONCLUSIVE |

## 11. Defects of OPENCODE-REVIEW-1109 section 5.1 and where each is fixed
1 lag measured not assumed: section 4/5. 2 disclosure: section 0. 3 placement: section 0. 4 reachable red: sections 3, 5, 6. 5 scale axis: section 9. 6 memory
shorter than one frame: section 4. 7 window pinned: section 6. 8 thresholds stated here: sections 3, 4, 5. Minor: SD in accuracy units, derived cap, no "FINAL"
single run, per-part attribution, data rule: sections 8, 6, 0.

## Fold index (v3 against v2 sha12 171ee5361743; review REVIEW-v2-171ee5361743.md)
| Item | v2 line | What changed |
|---|---|---|
| title | 1 | v2 to v3, fold pointer |
| a spending formula | 99 | z 1.645 to 1.96 in spend(f); boundaries unchanged (they already matched 1.96) |
| b delay-line control | 53, 55 | control gets its own reads: single delay = lag set exactly {5}; tapped delay (8..40 ticks) = L_IR 5; feed-forward banks A to B so no re-firing; code path named: harness `Synapses` delay array into `KernelTick`, not KernelLsmPool (DELAY = 1, :580/:613); harness UNVERIFIED, must be built |
| b consequence | 44, 46, 53 | span 32 to 64 frames (512 ticks) so Gate 2's red has headroom; L_IR cap 32 to 64 |
| c Gate 2 red | 68 to 70 | L_red = L_IR + max(8, L_IR), accepted only if POOL-IR shows trace gone (d <= 0.004); fallback dependency-removed plant; MET at a not-gone lag is a pool finding, not a VOID |
| d start state | 45 | zero state then identical 16-frame warm-up on the impulse frame's recording; zero-state start reported beside; one impulse per recording, 20 distinct recordings |
| e seed deviation | 96 (seed :59) | disclosed as P1 deviation with reason, consequence, and owner option of the seed's pilot (+8 recordings) |
| f Gate 1 power | 32 | no comparison to Delta; delta_G1 = 0.0100 declared for Gate 1's own contrast; disclosed 10-03 history effect +0.0011 is below mde 0.0077 |
| Also: cap | 102 | "1.083 inflation factor" reworded: 26/24, derived, not sourced |
| Also: supply | 111 | 20 POOL-IR + 26 scored (Gate 1 within them) = at least 46, 20 disjoint; SHD train file 8156 recordings, speakers 10 and 11 = 1787; dev subset and CI-IN unit UNVERIFIED; count command given |

## v4 fold index (against v3 sha12 f07b32d57453; builder-queue items 1-4 of brief-builder.md)
| Item | Where | What changed |
|---|---|---|
| 1 dev list | section 8 | named: SHD train speakers 10 and 11 (1,787; dev_ids_sha a1faaff3475c matches CI1), crc32 order, POOL-IR 20 sha12 60b7a0f4fc1a + scored 26 sha12 a43eb1bc2c41, disjoint, supply 46 met; spent-dev consequence for CI1 and the ear contamination disclosed |
| 2 harness | section 4 | probe built and run on origin/main f93f94f9 kernel: single delay reads {5}, tapped reads L_IR 5, recurrent red fires, no-impulse red reads 0; production harness owed after freeze |
| 3 early impulses | section 4 | impulse = first non-silent frame with index >= 16; a recording with fewer than 17 frames is excluded and replaced |
| 4 numbers | section 4, 8b | W = 16 derived from 0.9^128; Delta, delta_G1, trace cut, trace-gone cut, R each with a stated reason and an overturn rule |
