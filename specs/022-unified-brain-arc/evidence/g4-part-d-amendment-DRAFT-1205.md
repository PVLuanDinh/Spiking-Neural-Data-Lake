# DRAFT (NOT FROZEN) -- G4 Part D and T2: the dated pre-data amendment owed by g4-wiring-prior.md 3.3

**CLOSED 2027-01-01 (reviewers A and B): withdrawn. It never froze, was never appended to 3.3, and may not be run as it
stands.** Its positive control read REFUSED (the two records of 2026-12-05 below). Its replacement is
`g4-t2-cascade/o2-c1dw-1228/DESIGN-r7.md`, which ran. T2 is parked by the dated line of 2026-12-28 in
`g4-wiring-prior.md` 3.3. No seed of T2 (10400-10407) or of Part D (10430-10445) was read. Part D's four
downstream readings (section 4) stay open: a run needs a new amendment with its own Sample size (P1) section. Everything
below stays as the record; `instruments/g4_part_d.py` and its tests stay.

Status: DRAFT, 2026-12-05, written by the cloud thread "Build the G4 downstream arm" for reviewers A and B. It is
appended to `g4-wiring-prior.md` (additive, the parent an exact byte prefix) only after both reviewers confirm it.
Pre-data: no Part D or T2 number exists; seeds 10400-10499 are unspent (grep of src/ and tests/ on 4a5af214: only
`tests/test_delayed_cue.py` uses 10418 and 10419 as `decoy_units` determinism fixtures -- decoy WEIGHTS, never an
outcome; disclosed, and those two seeds are therefore NOT used for any registered decoy draw below).

Pointers (no frozen passage is edited): 3.3 says "Exact numbers are frozen in the Part D amendment"; this is that
amendment. Run gates stay 2.14 A13. Owner context: the arm was re-pointed by owner decision C (tasks.md T112, DATED
2026-09-25): "the downstream arm is the attachment of T111's grown neurons on the anatomical map".

## 0. What blocks a RUN (none of it blocks the build on fixtures)

| block | owner | state 2026-12-05 |
|---|---|---|
| Part B's tangential record `tools/g4_partb_campaign.json` (A13: every kernel arm) | G4 | instrument + writer built (`instruments/h01_partb_tangential.py`); NEVER run; "the first Part B RUN waits for the lead's written go"; needs `data/h01/h01_c3_graph.npz` (gitignored) |
| G3's C16 (the grown-segment port reads `witness_units` and solves B) = T2's precondition | G3 | registered (g3-growth-loop.md C16), NOT built (`growth_campaign.py` docstring) |
| a wiring hook in G3's runner (`run_arm` takes no attachment argument today) | G3 | D-G4-1 agreed "the prior as an arm argument"; not built; G4 never edits `growth_campaign.py` |
| G3's grown populations on registered seeds | G3 | arms built on PR 23; no registered run |

Part B is ALSO the piece that "records a density" for the one-grower build (PR 23's `KNOWN_PROVISIONAL` row
`grower.py::label_percept`, dated 2026-12-31) and for `placement.DENSITY_FIXTURE_PER_MM2`. Part D only CONSUMES it.

## 1. D-W: the wiring site (the design gap; question 1 for the reviewers)

G3's grown units read the frozen 52-rank code and write to label neurons; no grown unit reads another unit, so the
attachment rule has no caller in G3 (3.3's own D5 concession). Part D needs one. Options:

- **W1 (recommended): afferent draw at admission.** A grown unit u, once admitted with its label record, draws k
  afferents WITHOUT replacement from the existing units of its map cell (planted units and earlier grown units),
  with probability proportional to `wiring_prior.attach_probabilities(existing, [u], record)[:, 0]` --
  existing PRESYNAPTIC, u postsynaptic, so the layer term is `CONN_PROB[pop(u)][pop(v)]` (the directed table read
  the right way round; the module's own docstring names u -> v as pre -> post). Edges are written once, at
  admission, and never redrawn (P4b: an admitted unit's wiring is history, not a resample). Why: it is the
  smallest mechanism that lets the kernel matter, it is exactly 3.3's positive-control shape ("a feature that needs
  specific earlier grown units that are spatially clustered to combine"), and it costs O(units in the cell) per
  birth, so at millions of units the cost is bounded by cell occupancy, not by brain size.
- W2: exact-M undirected graph over the finished population (`unit_organization.sample_exact_m`, G7's T4
  sampler). Reuses code, but it is post-hoc (not attachment at admission) and undirected, so the directed layer
  table is symmetrised away. It is Part E's construction, not T2's.
- W3: efferent draw (new unit presynaptic, `attach_probabilities([u], existing)`, the module's literal
  orientation). The learner's port would gain nothing from it: the new unit's INPUTS stay the frozen code. Refused
  for T2.

Under W1 a grown unit is a RELAY of its afferents for the learner's port (it fires iff one of its planted or grown
afferents fires; the port reads every grown unit). k = 4 (session choice, disclosed: the median G3 COL column has
8 E units; k = 4 keeps a single unit from reaching the whole cluster in one draw at the cluster's size).

## 2. T2's positive control (3.3 D5), exact numbers

- Problem B = G2's (ii) XOR (`inseparable_mapping` / `delayed_cue.witness_units("ii")`, pinned to `check_a5`).
  The two witnesses are placed as excitatory cortex units (`place_labeled(..., roles=("E", "E"))`) in a disc at
  the growth site at Part B's tangential density; decoys (`delayed_cue.decoy_units`, excitatory) fill a disc
  sheet around the same centre at the same density.
- Sheet size: total planted units N = the smallest of {1000, 2000, 4000} whose disc DIAMETER at Part B's density
  is at least 6 x the record's tangential sigma (Part E's rule, 3.4, applied here so both parts share one
  substrate rule).
- Arms (paired by seed): CORRECT = the record's kernel on the placed positions; POS-SHUFFLED = the same units with
  witness and decoy positions permuted together (layers and signs stay with the unit; the grown units' site and
  positions are unchanged).
- Endpoint (confirmatory): G3's U (admitted grown units until G2's solved predicate holds on validation then on
  future presentations, learning OFF), censored at budget + batch, through G3's runner with the W1 hook.
  Budget 64 grown units, batch 1 (session choice: at k = 4, 64 units draw 256 afferents, a quarter of the
  smallest sheet).
- Mechanical endpoint (reported beside, never deciding): U_reach = grown units until the union of the grown
  units' planted afferents holds both witnesses (the learner-free part of the chain; it is what the instrument
  built on fixtures measures, and the dev power pilot reads it).
- Bar: `infra.paired_statistic.contrast` on d_s = U(POS-SHUFFLED) - U(CORRECT), S = 8, T_BAR 1.895; its
  degenerate rule (a zero-variance sample is MET iff its common value is > 0, disclosed: this is NOT
  `unit_organization.judge`'s ruling-9 rule). SEPARATES iff MET.
- Reading: SEPARATES -> T2 may run. Otherwise T2 reads **REFUSED (insensitive instrument)**: nothing deleted, owner told.
- Seeds: world + growth 10410-10417 (one per pair, shared by both arms; the shuffle permutation from the stream
  `crc32("g4d/shuffle") ^ seed`); decoy weights 10420-10427 (one per pair; 10418-10419 skipped, see the status line);
  dilution decoys 10428-10429 + reserve.
- Dilution series, reported only: decoys placed INSIDE the cluster disc at 1:1, 1:4, 1:16 witness:decoy, same
  arms, same seeds; it locates the detection floor.

## 3. T2 (3.3), exact numbers

Arms, paired on 10400-10407: H01 (the record's kernel, positions as placed), POS-SHUFFLED H01 (as in 2), GENERIC
(`CONN_PROB` without distance: kernel identically 1 within the cell). Endpoint U as in 2, on G3's taught-learner
problems through G3's runner with the W1 hook. Red (only after the positive control SEPARATED): H01 vs
POS-SHUFFLED not MET -> the H01 prior is reverted and the map part of C deleted, owner told (g7 section 6, P4d).
H01 vs GENERIC reported. T063 cited, its pin not reused (H-R1).

## 4. Part D's downstream readings (silence, saturation, temporal discrimination, cost): question 5

3.3 names three wirings (fitted prior; a degree- and pathway-preserving distance shuffle; the layer x sign prior vs
its degree-, distance- and source-sign-matched twin with layer and target-sign preferences removed) and four
measures. Under W1 the grown units are relays with no dynamics of their own, so silence / saturation / temporal
discrimination have no honest reading on G3's present segment. **Recommended:** build the three wiring
generators now (on W1's afferent edges: the distance shuffle keeps each unit's in-degree and the multiset of
pathway cells of its afferents and redraws partners ignoring distance; the twin keeps degree, the distance
kernel and the source sign and flattens the layer target and target sign), and read the four measures on G3's
COL batch once T1-struct's E<->I column wiring exists (G3 2.7), seeds 10430-10437 (reserve 10438-10445).
Their exact measure definitions are a later dated amendment, before any Part D run.

## 5. What a PASS licenses, and does not

The positive control SEPARATING licenses only "on a constructed problem whose solution needs spatially clustered
units, this instrument can see the kernel". T2 MET licenses "growth with the H01 prior reaches G3's solved
predicate with fewer admitted units than the same prior with positions shuffled", on G3's problems, at G3's
budget. Never a biological law, never a claim about the live brain's percept units (those stay provisional
until Part B's record, PR 23).

## 6. Checks owed, each with a constructed red (fixture build)

(a) direction: the afferent draw reads `CONN_PROB[post][pre]` with the new unit as post (a swapped call reds);
(b) cross-cell: no afferent from another map cell; (c) the shuffle permutes witness and decoy positions together
and moves no layer, sign or unit id; (d) a flat-kernel record (sigma -> infinity) makes the positive control NOT
separate (the reading prints REFUSED, never RED); a narrow correct kernel makes it separate; (e) censoring at
budget + batch; (f) determinism per seed; (g) fewer positive-probability candidates than k is REFUSED, never
padded.

## 7. Questions for reviewers A and B

1. D-W: W1 (afferent draw at admission, relay units) as the wiring site?
2. Problem (ii) XOR rather than S0C1 for the positive control?
3. k = 4, budget 64, batch 1?
4. U_reach reported beside, never deciding?
5. Part D's dynamic readings deferred to G3's COL batch (later amendment), generators built now?
6. The W1 hook belongs in G3's runner (G3's file): G4 asks the G3 thread (PR 23) for `run_arm(..., wiring=)`.

## r2 FOLDS (2026-12-05, reviewers A and B round 1; W1 CONFIRMED by both with these changes). Where r2 and the text above disagree, r2 governs.

**F1 (A, high) -- section 3's red.** Replace "the H01 prior is reverted and the map part of C deleted" with: H01 vs
POS-SHUFFLED not MET (after the positive control SEPARATED and F2's check passed) writes a NULL-RECORD for the map part
of C; the map part goes OFF THE LIVE PATH (never deleted: the P8 null-scale amendment, item 4, protects owner-drawn
parts); ONE re-test at 10x on the units axis (budget 640) under its own dated prereg; the owner (Luan) is told. This
is a dated change to the T2 deletion wording frozen in g7-unit-label-gate.md section 6 and g4-wiring-prior.md 3.3; this
amendment is its dated record.

**F2 (A + B, high) -- why position should matter on T2's problems.** On G3's taught problems the existing population a
grown unit can draw from is: the planted units (none on G3's problems), the frozen 52-rank code (not map-placed, so no
kernel applies), and earlier grown units, all placed by `place_labeled` in ONE disc at ONE site. A solution needs the
grown units whose label weights are non-zero in the solved segment. If those units are not spatially clustered within
the site disc, H01 vs POS-SHUFFLED is null BY CONSTRUCTION. Pre-data check C-SP, run on dev seeds before any T2 seed:
on TARGETED's solved segments (G3's runner, dev seeds), the needed units' mean pairwise tangential distance divided by
that of an equal number of units drawn uniformly from the same segment. If that ratio is not below the detection floor
the positive control's dilution series located (the largest witness:decoy dilution that still SEPARATES), T2 reads
**REFUSED (positions carry no information on these problems)**, never RED. The positive control's dilution series
therefore becomes a precondition, not a report.

**F3 (A + B) -- power and the endpoint.** (a) The relay: a grown unit exposes its k afferents' fire bits to the
learner's port as k separate features (NOT their OR: an OR relay may hide XOR's two witnesses in one feature). (b) S is
sized on U, not U_reach: before 10410-10417, U is measured through G3's runner with the W1 hook on dev seeds 10508-10531
(S_pilot = 24) and S is the smallest even S >= 8 giving power 0.8 at T_BAR on the pilot's mean and SD (the bar
re-read for that S). (c) A REFUSED positive-control reading is FINAL for 10410-10417; a re-run takes the reserve under
its own dated line. (d) Dev finding, U_reach on the synthetic record (sigma 30 um, 2.7e4/mm^2, budget 64), dev seeds:
k = 2 REFUSED (t 1.00), k = 4 SEPARATES on 10500-10507 (t 2.29) but REFUSED on 10508-10515 (t 1.00), k = 8 SEPARATES
(t 4.84). Cause read: CORRECT is often censored because the witnesses' and grown units' layers are drawn from H01's
P(layer | E) and many CONN_PROB[post][pre] cells are small, so a witness in a weakly targeted layer is rarely drawn.
**k = 4 at budget 64 is underpowered.** Proposal for the reviewers: k and budget are chosen on the U pilot (b), from
{4, 8} x {64, 128}, the smallest pair with power >= 0.8, disclosed as a dev-seed choice; never tuned on 10400-10499.

**F4 (A + B) -- W1's place (P2).** W1 is an INSTRUMENT ARM in G3's runner, not the engine's live join rule. On any path
with a sleep review (PR 31's rule), the draw happens at the first review that KEEPS the unit, and candidates exclude
pending units. The afferent pool = planted units + grown units already kept. An afferent whose source is later retired
stays as history: never redrawn, and counted in every report (P4b).

**Section 7 answers recorded.** Q1 W1 yes with F1-F4. Q2 XOR yes, subject to F3. Q3 k, budget, batch are disclosed
dev choices (F3 d), k = 2 and 8 reported. Q4 yes. Q5 yes; when the three generators are built they carry a dated
no-consumer expiry in the dormancy table. Q6 yes; G3's hook `run_arm(..., wiring=None)` defaults to none, with a red
that wiring=None leaves every existing arm byte-identical.

**Lows folded.** Dev seeds named: 10500-10507 the fixture tests and self-check (exposed), 10508-10531 the U pilot,
10532-10599 unallocated. Before any run the whole tree is grepped for 10400-10599 (positive control: the grep must
find tests/test_delayed_cue.py's 10418) and the block is claimed on the seed board through the coordinator. W1 as
built passes NO partner sets, so the shared-partner term is OFF (beta inert) until Part B2's record; a red pins that
the beta term, when partners are passed, reads (1 + beta m) on the existing -> new orientation. Per-birth cost is
bounded only if map-cell occupancy is; at millions of units a kernel cutoff (the distance where the record's shape
falls below a stated mass) is owed, under its own dated line, before any brain-scale use.

## r3 FOLDS (2026-12-05, reviewers A and B confirmed r2 at 02f30f4a; these are folded BEFORE the U pilot). Where r3 and the text above disagree, r3 governs.

**G1 -- the k and budget selection rule, written before the U pilot.** Cells {4, 8} x {64, 128}. On the pilot, per cell,
power at the chosen S is computed on a LOWER BOUND of the pilot effect (the one-sided 80 % lower confidence bound of
the mean paired difference, the pilot SD kept), never on the point estimate: choosing among four cells on one pilot
overstates power. Pick the smallest k, then the smallest budget, whose power clears 0.8; ties go to the smaller value;
if no cell clears it, the positive control reads REFUSED (insensitive instrument) without spending 10410-10417. Pilot
seeds are never reused. The dilution floor is recomputed at the chosen k and budget; T2 runs at the same k and budget.

**G2 -- C-SP's threshold is the same statistic.** C-SP's ratio R = (mean pairwise tangential distance among the needed
units) / (the same among an equal number drawn uniformly from the same population). Its threshold is R computed on the
positive control's world at the floor dilution (witnesses + in-cluster decoys at the largest witness:decoy ratio that
still SEPARATES, R taken over the witnesses against the whole sheet), at the chosen k and budget. T2's C-SP passes iff
its R is at or below that threshold; otherwise T2 reads REFUSED (positions carry no information on these problems).

**G3 -- the witnesses' layer, a design change stated before the pilot (A's suggestion, adopted).** CORRECT's censoring
was read as a layer lottery: witnesses drawn into weakly targeted layers. The two witnesses are now placed by
construction in `witness_layer()`: the first LAYER_NAMES layer maximising sum_L P(L | E) x CONN_PROB[pop(L,E)][pop(w,E)]
over the grown E units' layer draw (H01's P(layer | E)). It reads Layer 2 (L2/3 E, 0.0706 against L4 0.0445, L5
0.0365, L6 0.0218). Depth = the band's midpoint. Layers stay with the unit under POS-SHUFFLED, so both arms carry the
choice; it is a rule off the tables, not tuned. Decoys keep H01's layer draw.

**Dev diagnostic after G3 (U_reach, synthetic record sigma 30 um, budget 64; NOT the U pilot):** k = 2: REFUSED on
10500-10507 (t 1.19), SEPARATES on 10508-10515 (t 2.06); k = 4: SEPARATES on both (t 3.67, 2.68); k = 8: SEPARATES
on both (t 4.31, 4.57).

**G4 -- dev seed exposure corrected.** 10508-10515 were spent on the U_reach diagnostics above and in r2 F3(d), so they
are EXPOSED and leave the U pilot. Dev seeds now: 10500-10515 fixture tests, self-check and U_reach diagnostics
(exposed); **10532-10555 the U pilot (S_pilot = 24)**; 10516-10531 and 10556-10599 unallocated.

## Dated note 2026-12-05 (after r3) -- seeds and the Part D generators

**Decoy range reconciled.** g4-wiring-prior.md 3.3 gives decoy seeds 10418-10429. 10418 and 10419 were spent as
`decoy_units` determinism fixtures in tests/test_delayed_cue.py (EXPOSED on the board), so the registered decoys start
at 10420 (10420-10427 one per pair, 10428-10429 dilution). Nothing else in 3.3 moves.

**Board claim vs r3.** The board line (SEEDS.md line 55, 09:17Z) recorded the U pilot as 10508-10531 and 10500-10507
as exposed. r3 G4 supersedes it: 10508-10515 are also EXPOSED (U_reach diagnostics), and the U pilot is 10532-10555.
A correcting board line is owed before the pilot.

**Part D generators built (r2 Q5), no consumer yet.** `distance_shuffle` (each post unit keeps its in-degree and the
multiset of its afferents' pathway cells; partners redrawn uniformly within the map cell, distance ignored) and
`twin_weights` (kernel x c(source sign), c(s) the mean of CONN_PROB over every target and every source population of
sign s; layer target and target sign removed; drawn with the same k so degree is matched). Their consumer is the Part D
readings' later amendment on G3's COL batch; until then they are dormant with a dated expiry of 2027-03-31 (if no
consumer by then, they are re-read or removed under P3).

## r4 (2026-12-05, before the U pilot) -- problem B moves from (ii) XOR to c1d; what the port can and cannot do

**Problem B = c1d** (G3's primary problem). G3's C16 port control (PR 23, ca8377e6; record g3-c16-port-control-1205.md)
PASSES on c1d and on i.S0C1 on all 8 fixture seeds and reads REFUSED on (ii) XOR (its witness cannot be written as a
first-crossing grown unit), so a growth result on XOR would be unreadable. Witnesses = `delayed_cue.witness_units("c1d")`,
embedded as grown units by C16's `c16_embed`. Section 2's and r2's XOR wording reads c1d. S0C1 is the named fallback.

**The positive control needs no port change.** Under F3(a) a W1 relay exposes its reached planted afferents as separate
features; that is exactly the port reading the reached planted units (C16's WITNESS cell with a growing set). The
instrument installs, after each admission that grows the reached set, the reached planted units (embedded by
`c16_embed`) through `ArmLearner._install` and teaches one attempt; U = relays admitted until G2's solved predicate holds
on validation and future, censored at budget + batch. Built in `instruments/g4_part_d.py`, importing G3's adapter
(never editing `growth_campaign.py`).

**T2 on G3's own problems needs a real port change, NOT built.** On G3's problems the only map-placed population is
earlier grown units, all read by the port already; a relay over them adds no feature, so W1 cannot move U there. T2
needs grown units whose drive includes EARLIER grown units' spikes (a causal cascade in `grown_code.latency` /
`segment_psp`: afferent arrivals = earlier units' latencies, weights from W1). The port's `afferents` field today is a
static (time, weight) queue for G5's return path, not unit-to-unit propagation. That port is on the engine's live chat
path, so the change is an owner-level design with its own pre-registration. Until it exists T2 reads NOT RUN
(no port to wire), never RED and never REFUSED-by-data.

## r5 (2026-12-05, reviewers A and B on r3's open point; pre-data) -- what the port reads, and its control

**(a) The witnesses go THROUGH C16's embedding.** The planted witnesses and decoys are G2's static threshold units
embedded as first-crossing grown units by `c16_embed`; a W1 relay adds no unit kind of its own to the port: the port
reads the reached planted units themselves (r4). Therefore problem B is c1d (r4), where C16 PASSES; XOR is out.

**(b) The port control for what the relay hands the learner (B's fix, adopted beside the move).** C16 tested the two
witnesses ALONE (and decoys alone, reported). A W1 run hands the learner the witnesses TOGETHER with whatever decoys were
reached. Precondition PC-R, on G3's C16 fixture seeds 9900-9907 (G3's block, G3's learner, read-only use), problem c1d,
one attempt of E = 400 like C16: WITNESS+D (the two witnesses + D reached decoys, decoys from `decoy_units` at
the arm's seed) must solve validation and future on EVERY seed; reds that must stay unsolved on every
seed: MASKED+D (witnesses silenced, decoys live) and INCAPABLE+D (C16's incapable pair + the same decoys). Decoys-only is
reported (random threshold units can make a problem learnable; it is a comparator, never a red). PC-R fails -> the
positive control reads REFUSED (insensitive instrument) before any U pilot seed is spent. D is the median reached-decoy
count at the witnesses' reach on the dev U_reach diagnostic, rounded up to a multiple of k; it is recomputed at the
chosen k (r3 G1) before the pilot. Measured on dev 10500-10515 at k = 4, budget 64 (synthetic record): the 11 seeds
that reached both witnesses had reached 37-150 decoys, median 101, so D = 104 at k = 4. Disclosed: that is about 100
random features beside the two witnesses, a much harder read than C16's two-unit cell; PC-R is exactly the check that
the learner still finds the witnesses among them.

## r6 (2026-12-05, pre-data, found while building PC-R; no learner taught) -- decoys must be expressible

Building PC-R's units (no teaching, units only) on G3's fixture seeds 9900 and 9901: of 300 `decoy_units` drawn at the
arm's seed, only 86 and 98 have a first-crossing form under `c16_embed` on c1d's taught texts (no threshold separates
the texts a static random unit fires on from those it does not, once read as a first spike in the window). A rule that
refuses the cell on the first inexpressible decoy refuses every cell. **Rule:** the decoy stream is read in order and an
inexpressible decoy is SKIPPED until d are kept, reading at most 8 x d draws (refused below that). Expressibility reads
only which taught texts a unit fires on, never a label, so the skip is label-free. The same rule fills the W1 world's
decoys whenever the real learner reads them (the positive control's U). Disclosed: the kept decoys are a selected
subset of random units (those with a clean first-crossing form), not G2's raw draw.

## r7 (2026-12-05, reviewers A and B on r4 + r5; pre-data, no learner taught) -- PC-R's reds and two pre-checks

**1. The decoys-only cell IS a red.** MASKED+D (witnesses silenced, decoys live) is the decoys-only cell, and it must
stay unsolved on every seed. r5's "decoys-only reported, never a red" is withdrawn; the separate DECOYS cell is dropped
(it carried the same information). PC-R's cells: WITNESS+D (must solve), MASKED+D and INCAPABLE+D (must stay unsolved).

**2. Two pre-checks before any seed is spent on PC-R; the rule is written first.**
 (i) Expressible share on c1d, no learner: measured (r6) on G3's fixture seeds 9900 / 9901, units only, no teaching:
     86 / 300 and 98 / 300 expressible (29-33 %). With r6's skip rule and 8 x D draws, D = 104 needs >= 13 %: met.
 (ii) Decoys-only solve rate at D: the MASKED+D cell taught on 8 EXPOSED dev seeds (seeds named on the board before the
     run; the G4 block's 10516-10523 once G3's ArmLearner accepts G4's block, otherwise a G3-block dev range G3 names);
     it reads no contrast. **Pinned share: decoys-only may solve on at most 1 of 8.**
 Rule: if (i) fails, or (ii) solves on 2 or more of 8, the design changes by a dated line BEFORE PC-R. **The change is
 A's: certified-incapable filler** -- every decoy kept only if C16's lift certificate (the exact certificate C16 reads
 for its INCAPABLE pair) shows the problem stays inseparable with that filler alone, applied cumulatively as the filler
 grows; label-free in the sense C16 uses it (it certifies capacity, it reads no outcome of a taught run). Why A's and
 not a smaller reach (B's): a smaller reach changes the W1 world and k / budget together, which r3 G1's selection rule
 already owns, and a smaller reach does not stop a random filler from solving; certified filler fixes exactly the red
 that failed. If certified filler is itself infeasible (too few certifiable decoys in 8 x D draws), the positive control
 reads REFUSED (insensitive instrument) and Luan is told.

**3. No registered seed while T2 cannot run.** 10410-10417 are not spent until a grown-reads-grown port exists and the
instrument is re-read against it (the port may change the instrument); PC-R and the U pilot run on fixture / dev seeds
only.

**4. Fixture seeds 9900-9907 (G3's C16 block) are used read-only for PC-R**, with a board note claiming them for that use.

**5. Generators corrected.** `distance_shuffle` draws only from units that existed at the post unit's admission (red:
a later-born unit is never wired). `twin_weights` reads the pathway cell's own kernel, as the fitted prior does, so a
pooled record's per-pathway widths are kept and only the layer target and target sign are flattened; a test pins
CONN_PROB's even indices as the excitatory populations. Their dormancy expiry moves from 2027-03-31 to **2026-12-31 or
the Part D readings amendment, whichever is first.**

## r8 (2026-12-05, reviewers A and B confirmed r6 + r7 at 6f58b3a6; pre-data)

- **Pre-check (ii) pinned at 0 of 8** (A): PC-R needs MASKED+D unsolved on every seed, so a pre-check allowing 1 of 8
  would let PC-R through only about a third of the time at a true rate of one in eight. Any decoys-only solve on the 8
  dev seeds switches the design to certified-incapable filler before PC-R runs. r7's "at most 1 of 8" is withdrawn.
- **Order disclosed** (B): the 86 / 300 and 98 / 300 expressible counts were measured in r6, BEFORE r7 wrote the 13 %
  threshold (units only, no learner, no fresh seeds asked for).
- **Selection disclosed** (B): skipping inexpressible decoys makes the decoy set a selected subset of G2's random draw;
  the same subset, by the same rule, fills every cell and both arms.

**Carried from G3 (PR 23 ef7c6dce), 2026-12-05:** the C16 verdict PC-R leans on is bound to the canonical incumbent with
its plasticity stack OFF, and `c16_embed` sets thresholds from taught texts only; PC-R and pre-check (ii) run under
exactly that condition. G3's `ArmLearner(..., allowed_block=(10400, 10600))` admits G4's claimed block; pre-check (ii)
runs MASKED+D on 10516-10523 (exposed dev, board-claimed) and nothing else on those seeds.

## RECORD 2026-12-05 09:44Z -- pre-check (ii): CLEAR

Decoys-only (MASKED+D, D = 104 expressible decoys, witnesses silenced) on c1d, canonical incumbent with the stack off,
one attempt of E = 400, on the board-assigned exposed dev seeds 10516-10523, head ffcaa22d: UNSOLVED on 8 of 8 (every
run used all 400 epochs). Reading by r8: CLEAR, so the decoys stay random (r6 selection) and PC-R runs next on G3's
fixture seeds 9900-9907 (read-only, board line 60). Rows: evidence/g4-part-d/check-ii-1205.jsonl. Seeds 10516-10523
are now EXPOSED.

## RECORD 2026-12-05 10:00Z -- PC-R: FAIL, so the positive control reads REFUSED (insensitive instrument) at D = 104

c1d, canonical incumbent with the stack off, one attempt of E = 400, G3's fixture seeds 9900-9907 (read-only), head
a406a722. WITNESS+D (the two witnesses beside 104 expressible random decoys): SOLVED on 2 of 8 (9900 in 130 epochs,
future solved; 9902 in 25 epochs, future NOT solved); UNSOLVED on 6 of 8 at 400 epochs. MASKED+D and INCAPABLE+D:
UNSOLVED on 8 of 8 (the reds hold). Reading by r5 / r8: PC-R FAIL -> the positive control is **REFUSED (insensitive
instrument)** at this design; no U pilot seed (10532-10555) and no registered seed is spent. Nothing is deleted.
Rows: evidence/g4-part-d/pc-r-1205.jsonl.

What it says (a reading, not a claim): with the two solving units present, G3's taught learner finds them on 8 of 8
seeds when they are alone (C16) and on 2 of 8 when about a hundred random units sit beside them. The bottleneck at this
design is the learner's dilution tolerance, not the wiring kernel: W1 at k = 4, budget 64 reaches the witnesses only
alongside about 100 decoys. Any redesign is a dated line for reviewers A and B before another run.

## DATED LINE 2026-12-05 (after PC-R FAIL; decided by reviewers A and B over two rounds, both signed). Before any run.

1. **Standing status:** the positive control is REFUSED (insensitive instrument) at this design: T2 cannot be read with
   G3's present learner at the dilution the W1 world produces. It stays so until the steps below change it. T2 stays
   NOT RUN.
2. **Dilution sweep now, dev seeds only:** WITNESS+D at D in {0, 8, 26, 52}, 8 seeds each, c1d, canonical incumbent with
   the stack off, 400 epochs, items-right on the validation split logged at every epoch end and the epoch of the first
   stable solve recorded. Its record informs G3's null reading and the scale row (item 8); it decides nothing for T2.
   Seeds: 32 in total, requested 10524-10531 (D = 0) and 10556-10579 (D = 8, 26, 52, 8 each, in that order); nothing
   runs before the board line.
3. **Precondition:** D = 0 must solve on at least 7 of 8 at 400 epochs. Otherwise it is an instrument fault: the sweep
   stops, no floor is read, and it returns to the reviewers.
4. **Horizon rule, pinned:** "still rising" = on an unsolved seed, the mean items-right over the last 50 epochs exceeds
   the previous 50 by at least one item. A longer cell at 9,200 epochs runs, by its own dated line, at every D whose
   400-epoch cell missed 7 of 8 with a rising curve, and the MASKED+D and INCAPABLE+D reds are re-run at that horizon.
   (Reviewer A's read of PC-R: the two solves came at 25 and 130 epochs, which looks like start-state dependence, not
   slow convergence.)
5. **Floor rule, written before the sweep:** floor = the largest D with at least 7 of 8 solved, read at T2's registered
   epoch count (a longer-horizon reading goes in the scale row only, unless T2's horizon is changed by its own dated
   amendment first). The W1 world is chosen among k in {1, 2, 4} by r3 G1's rule so that the median reached-decoy count
   at witness reach sits at or below the floor; ONE redesign only; if no k qualifies, or D = 8 already fails, the result
   is the standing status (item 1) with no further retuning.
6. **When the floor rule applies:** only once T2's learner configuration is final (the grown-reads-grown port built, G2's
   repair landed), after re-measuring the floor on that configuration. PC-R then re-runs on fresh seeds; 9900-9907 are
   marked EXPOSED for this use.
7. **Coverage:** any T2 result says "at dilution up to the measured floor"; a T2 null above the covered dilutions reads
   REFUSED.
8. **Own row against the scale goal:** solve rate and time to solve against the number of irrelevant units, per learner
   configuration, with its caveats (bare learner, stack off, random decoys; the real loop selects and prunes; growth
   itself adds candidate units), re-read after G2's repair. A sparser or selective readout is a design question with its
   own rounds.

## RECORD 2026-12-05 10:10Z -- learner dilution sweep (dated line 23c2c912; informs G3's null reading and the scale row; decides nothing for T2)

c1d, canonical incumbent with the stack off, 400 epochs, WITNESS+D, board line 62 seeds, head 89e61ca3. 32 validation
items per read.

| D (irrelevant units beside the 2 witnesses) | solved (of 8) | median epochs to stable solve | unsolved seeds' mean items-right, last 50 epochs |
|---|---|---|---|
| 0 | 8 | 24 | -- |
| 8 | 6 | 23.5 | 24, 24 (of 32) |
| 26 | 5 | 36 | 24, 16, 28 |
| 52 | 0 | -- | 28, 28, 20, 24, 24, 20, 20, 24 |
| 104 (PC-R, 9900-9907) | 2 | 25 / 130 | -- |

Readings by the dated line: precondition MET (D = 0 solved 8 of 8). Floor (largest D with >= 7 of 8) = **0**. No unsolved
seed is still rising (item 4), so no 9,200-epoch cell runs. **D = 8 already fails, so by item 5 the result is the
standing status, with no further retuning:** the positive control stays REFUSED (insensitive instrument); T2 cannot be
read with G3's present learner at any dilution the W1 world produces. Unsolved seeds plateau at 16-28 of 32 items; the
solves come early (17-56 epochs) or not at all, which fits reviewer A's start-state reading.

For the scale row (item 8; caveats: bare learner, stack off, random expressible decoys, the real loop selects and
prunes): eight irrelevant units beside two useful ones already cost the learner a quarter of its seeds, and fifty-two
cost all of them. Item 6 still applies: the floor is re-measured once T2's learner configuration is final.
Rows: evidence/g4-part-d/dilution-sweep-1205.jsonl.
