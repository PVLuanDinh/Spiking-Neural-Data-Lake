# Evidence excerpts for the connection-picking note (2026-12-10)

Byte-exact excerpts of the records the note `join-connection-picking-research-1210.md` cites. Reviewers cannot read
other branches, and the 2026-10-29 files live outside git, so they are copied here with their source and a hash.
Each block names its source, its line range and its commit (or, for a file outside git, its sha256).

Who decided what, so no excerpt is read above its authority:

- Part A (2026-10-29): a research report, two advocates, and a ruling by the lane integrator `claude-engine-1024`,
  accepted with conditions by the launcher (D-86, D-89). It is NOT a ruling by the owner. The owner's words it quotes
  are quoted inside it.
- Part B (code and tests on main): what the join does today.
- Part C (2026-12-04 and 12-05): the feed options ("Nothing here is ruled"), the owner's reservoir ruling, the join
  design decided at reviewer level by reviewers C and D (reported to the owner after), and the contrast draft
  ("Nothing is frozen and nothing has run").
- Part D: the wiring-rule records (G7, G4) and the grown-cascade decision (plan reviewers A and B).
- Part E: the births records.

---

# Part A: 2026-10-29 (files outside git)

## A1. Integrator ruling, whole file

Source: `lanes/engine-1024/g3-grow-research/RULING.md` (a local file outside git; sha256 662efb673a6f8ee7), lines 1,86.

````text
# Integrator ruling: how a fed unit becomes reservoir unit N (N > 256), 2026-10-29

`claude-engine-1024` (duo A integrator), after the owner-ordered research (REPORT.md) and debate (DEBATE-advocate1.md,
DEBATE-advocate2.md). For the launcher's overrule. Owner words: "Grow steadily to build new neurons to eventually gain cognition and
consciousness" (steady, uncapped; P4d budgets pace, never cap).

## Ruling: build A4 with SIGN-MATCHED replacement first; A1-swap's promotion criterion is a later, separately pre-registered method

1. **Outgoing edges (A).** At each join, unit N's outgoing edges come from a criterion-free coin over EXISTING entries whose weight sign
   equals the joined unit's write-once Dale sign s_j (grown_code.py:61): each such entry is retargeted to pre = N with probability
   2/(N+1) from a declared join seed stream, keeping its weight. Consequences:
   - Fan-in stays exactly k in every row (rp:475-477, :577-582).
   - Every old row keeps its weight multiset, so there is no mean drift by construction (advocate 1, section 4), and every outgoing
     edge of unit N has sign s_j (C17, g3-growth-loop.md:422).
   - Expected out-degree of N is about N*k/(N+1) ~ k, matching `_lsm_draw`'s law (advocate 2, section 1).
   - A row with no slot of sign s_j (probability 2^-k) takes no edge from N; counted and disclosed, never forced.
2. **Incoming row (B1).** Row N: k entries with pre = randrange(N+1) (self included; advocate 2's correction), weights uniform(-w, w),
   from the declared join seed stream, never by re-running `_lsm_draw` at N+1 (which changes old rows; advocate 1, section 1).
3. **Encoder row (C).** Row N drawn by w_in's law (N(0,1)/8), prefix-stable (old rows unchanged); `_encoder_shaped` and every pool-level
   256 in recurrent_pool.py follow pool.n.
4. **Normalisation (D1).** None: fixed k keeps the per-unit input scale; sign-matched retargeting keeps every row's weight multiset.
   TUNED pool facts for the reds: k = 8, w = 0.25, g = 4 (carried_state_campaign.py:110; g5_readout_cells.py:693-699); predicted bulk
   about 0.41 (both advocates; the research's 0.82 used SOURCE_W = 0.5).
5. **Feed handover.** At join, the unit's feed column w_feed[:, j] is RETIRED from the live network and journaled; its admit/birth rows
   stay in the lake. One identity, one path (no A2). Other feed columns grow a zero row for N; old feed columns are never resampled.
6. **Persistence (E).** One journal row per join through the ONE grower's ledger (`Ledger.record_event`, growth_loop.py:345-352): N, s_j,
   the join seed, the retargeted (row, slot) list, row N, encoder row N. Restart rebuilds the grown pool from those rows (P4b).
   `frozen()` (rp:382-387) gets a journaled re-boundary per join.
7. **Trigger and home.** The join follows only from GrowthLoop's admission (growth_loop.py:496-545), sized through growable.py's
   primitives (one grower, owner #3403). No cap anywhere.

## Why (steel-manned, not split down the middle)
- P8 requires a control that is not the method. A1-swap's criterion needs A4 as its control (advocate 1, section 3), so A4 is built
  first on either path. A4 claims only that the drawing law is kept; its debt is small (advocate 2, section 3).
- Sign-matched replacement removes A4's one real defect (mixed-sign outgoing edges breaking C17; advocate 1, section 5) and the drift
  both advocates computed, without adding an activity criterion. It is advocate 1's own named fallback.
- Zero-init (A3/B2) is rejected: nothing writes the compiled table (rp:649-652, :668-675; kernel_tick.py:85), so a zero edge stays zero
  (P3 dormancy; both advocates).
- A1-swap's promotion (a retarget step in StructuralRewiring, scored by r_stdp eligibility) is RESERVED as a later pre-registration with
  advocate 1's reds (planted causal pair promoted; time-shuffled raster not), its controls (seeded random promotion at matched m_j; A4),
  and its null rule (delete after the one 10x re-test).

## Pre-registered abandonment tests
- **A4-first is wrong if** `retention_ok` (growth_loop.py:101-103), measured per join on already-solved problems, breaches f_bound under
  A4 while a feed-kept twin at the same N stays inside it. Then function preservation is load-bearing and the criterion is built first
  (advocate 2).
- **The criterion is deleted if**, at N = 512 with seeds sized per P1, it fails to beat both seeded random promotion and A4 on 2.10's
  paired-U fed contrast, then fails the one 10x re-test (advocate 1).

## What stays OWED (other lanes' files; two writers never touch one file, D-80)
Hard 256s outside recurrent_pool.py: G9_POOL256_WIDTH (growth_loop.py:746-748), posed_problem.py:324-331, PD_H (g5_part_d_cells.py:77),
replay_hydration.py:1090 (r2-instr-fix's file). g3-grow round 2 claims each before editing; a held file is listed, not edited.

## ACCEPTED by the launcher (D-86, 2026-10-29 ~19:55), with one condition
The launcher re-derived the bulk radius (var U(-.25,.25) = .0208; sqrt(8 x .0208) = .41). CONDITION: zero-init was rejected on a
STATIC read only, and it is the only function-preserving option. So the zero-edge-trainability red (REPORT.md section 3, test 5:
does a zero-born edge become nonzero after T ticks of the live plasticity path on the compiled host?) RUNS after the campaign and
BEFORE g3-grow round 2 lands. If zero-init proves trainable, the choice REOPENS with a retention comparison (zero-init vs A4, same
f_bound twin). Building A4 now is allowed.

## AMENDMENT 1 (2026-10-29 ~20:24, integrator; enforcer #7260 on ruling #7203)
1. **C17 holds on edges drawn at LATER joins too (#7260 MAJOR-1).** Item 2 (B1) drew row N's entries with unsigned U(-w,w) weights, so an
   entry whose pre is a Dale-signed unit (N itself, or any earlier-joined unit M) gave that unit a random-sign OUTPUT synapse; by N = 512
   a unit joined at 257 gains ~k ln(512/257) ~ 5.5 such edges, ~2.8 wrong-signed. RULED: in B1, an entry whose pre is a signed unit (self
   included) takes weight s_pre * |U(-w,w)| (advocate 2's 'signed' rule, DEBATE-advocate2.md section 4, applied to B1 as well). Entries
   whose pre is an unsigned original pool unit keep U(-w,w). Red: test_signed_join_weights_obey_unit_dale_sign, extended to edges drawn
   at LATER joins (every output edge of every joined unit carries its sign at N = 257 and N = 512). The ruling's sentence 'all of N's
   outputs carry s_j' now holds by construction for every join, not only N's own.
2. **The abandonment and reopen comparisons are not yet decisions (#7260 MINOR-1, P1).** retention_ok per join is a DETERMINISTIC per-join
   guard on one fixture (it can stop a join; it decides nothing about A4 vs A1-swap). The two comparisons that would decide (A4 vs a
   feed-kept twin: 'A4-first is wrong'; zero-init vs A4 under D-86) each owe a Sample size (P1) section (seeds from a measured variance,
   looks, boundary, cap) before either can decide; until then one twin pair is descriptive only.

## AMENDMENT 1 ACCEPTED (launcher D-89, 2026-10-29 ~20:28), with one condition
Sign-forcing moves the mean weight off zero by about (w/2)(frac_exc - frac_inh); the research's stability result assumed |<J>| near 0
(outlier once above ~0.10, TUNED threshold ~0.051 per advocate 2). So the spectral red (with its planted-outlier positive control) must
also MEASURE and record the realized |<J>| and the top eigenvalue at N = 257 and N = 512 under the REAL E/I mix of the grown units, and
assert that row N's entries from UNSIGNED original pool units follow exactly the law _lsm_draw uses for existing rows (U(-w,w)),
while entries from signed units follow s_pre*|U(-w,w)|. If |<J>| crosses the threshold, that is a FINDING for the growth arc (reported,
with the outlier), never a reason to drop Dale's sign. D-89 also accepts the P1 sizing owed by both comparisons (Amendment 1 item 2).

## RULED 2026-10-29 ~20:50 (integrator; enforcer #7298 NIT on AMENDMENT 1): the outlier criterion for D-89's spectral red
'The outlier' in D-89's measurement is a top eigenvalue above OUTLIER_FACTOR = 1.5 x the predicted bulk radius sqrt(k * w^2 / 3)
(TUNED: k = 8, w = 0.25 -> bulk ~0.41, so an outlier is > ~0.61). Source: the build's choice at tests/test_recurrent_pool.py:1560
(claude/g3-grow-1029@bccb8d1c), adopted here as the ruled criterion so the measured top eigenvalue is read against this ruling, not a
lane constant. It is a detector threshold for a reported FINDING (D-89), never a stopping rule or a cap.
````

## A2. Research report, whole file

Source: `lanes/engine-1024/g3-grow-research/REPORT.md` (a local file outside git; sha256 b0149a59b146e12f), lines 1,135.

````text
# g3-grow research: how a fed unit becomes pool unit N (N > 256), 2026-10-29

Saved by the integrator verbatim from the read-only research subagent's final message (the harness refused the subagent's own
file write). Owner standing order 2026-10-29: research + debate before any build on a novel problem. Tools: webgrab tier 1 / PubMed
API, ~17 fetches, no browser tiers. Options A-E are the builder's (`lanes/engine-1024/g3-grow-row/REPORT.md`, "OWED: STOPPED on the
design clause").

Evidence tiers:
- **(a)** a cited sentence or equation.
- **(b)** a derivation from a cited result.
- **(c)** a static code read, cited by symbol; each one still needs a runtime check.

No fetched page addressed the agent.

## 1. Answer

The literature supports **B1 + C (drawn row) + D1**, but only if option A keeps the fixed fan-in k. **A1 as written does not.**
- A1 appends the feed column as edges outside the per-post k-table (the builder says so). Under uncapped growth, every old unit's
  fan-in then grows with each join.
- That removes the premise D1 rests on. Fixed k is what makes the input scale and the spectrum independent of N (b).
- `clip_feed` makes each grown column one-signed (c). The Metz-Neri-Rogers (MNR) review puts an outlier eigenvalue at c<J> in a
  homogeneous sparse ensemble with nonzero mean (a, eq. 168-172). Applying that to a few Dale columns is a low-rank-perturbation
  argument (b).

The supported variant is **A1-swap**:
- The feed synapses enter their posts' rows as silent candidates.
- A candidate becomes real only by replacing an existing entry, so the row stays at exactly k and the synapse identity is kept.
- The pool is unchanged while the candidates are silent.
- Sources: Roy & Basu's LSM rewiring rule; silent synapses in adult-born neurons (Chancey 2013); new neurons' first contacts land on
  boutons already in use (Toni 2007).

The promotion criterion is new-method work under P8 and owes its own red test and control. Because it depends on activity, the table
becomes path-dependent. So the criterion's state must be journaled (E) and fed into the R-b3 determinism comparator. The
criterion-free fallback is **A4-resample** (b, below).

**Strongest counter-case:** zero-init growth (A3/B2: Net2Net, GradMax, `growable.py`), which leaves the pool byte-identical at birth.
It loses here for two reasons:
- `KernelLsmPool` compiles its recurrent table once (c), so a zero edge that nothing writes stays zero. That is P3 dormancy.
- Symmetric e-prop sets B_jk = W^out_kj, so a unit with a zero readout weight gets no learning signal (b, from Bellec 2020).

## 2. Per option

| Option | Verdict | Source(s) | Why |
|---|---|---|---|
| A1, appended | **Refuted as written; supported as A1-swap** | builder REPORT; MNR eq. 168; Rajan & Abbott 2006; Roy & Basu 2016 | Appending breaks the fixed in-degree c behind MNR's N-free boundary (b). One-signed columns add mean; MNR puts the outlier at c<J>, outside the bulk when c<J>^2 > <J^2> (a; applied here, b). Rajan & Abbott: classic random-matrix results fail under E/I column constraints (a). Roy & Basu keep fan-in by swap; their candidate synapses "do not alter the liquid output" (a). |
| A2 | Refuted | P2; derivation | Two paths for one unit's influence. Under `_lsm_draw` the old rows choose their pre-units, so "k drawn out-edges" has no in-law form without editing old rows (b). |
| A3 | Preserves function, but **dormant on this host** | Net2Net; GradMax; Bellec 2020; `KernelLsmPool` docstring (c) | Net2Net is the standard for a function-preserving birth. GradMax "sets incoming weights to zero" so the output does not change (a). GradMax's run with both sides zero trained only with bias=1 and did worse (a). Nothing writes the compiled table (c). |
| A4-resample (not on the builder's list) | Supported (b) | `_lsm_draw` (c) + derivation | `_lsm_draw` draws pre-units iid with replacement on [0, N). Replace each existing entry with index N with probability 1/(N+1), from a declared seed stream. Each entry is then uniform on [0, N+1), the same law as a fresh draw. A replaced entry can keep its weight, which is already an independent U(-w, w) draw. Cost: about k old edges change per join, so it does not preserve function. |
| B1 | **Supported** | Lukosevicius 2012; MNR; Marin-Burgin 2012 | The guide endorses fixed fan-in "irrespective of the reservoir size" (a, motivated by cost). The N-independence comes from MNR, not from the guide. Per-unit recurrent input variance is k*E[w^2], which does not depend on N (b). Immature cells show "low input specificity" (a), which fits broad random input at birth. |
| B2 | Weak | Ge 2006; host (c) | Newborns are "tonically activated by ambient GABA" before synapses form (a). B2's grown-latency drive is the rough analogue. On this host the zero entries never grow (c). |
| B3 | Refuted as "becomes a reservoir unit" | Toni 2007 | New neurons receive the same synapse types as mature ones (a). B3 leaves the unit outside the recurrent input graph. |
| C, zero row | Weak | as for B2 | Preserves function; same dormancy risk. |
| C, drawn by the extended `w_in` rule | **Supported** | Lukosevicius 2012 | W_in is usually drawn from the same kind of distribution as W (a), and a drawn row N keeps the input scale (b). Open P2 question: the fed unit's own 52-code `w_in` is a second input path. The sources cannot settle it. |
| C, transported copy | Not addressed | none found | |
| D1 | **Supported, if k stays fixed and the mean stays near zero** | MNR; GESN abstract; Ge 2007 | MNR's bulk boundary is \|z\| = sqrt(c<\|J\|^2>), with no n in it (a). GESN gets the echo-state property "without posterior scaling of the weights" (a). Biology keeps the plasticity in the newborn "while maintaining stability of the mature circuitry" (a). |
| D2 | Refuted for steady growth | GESN; Ge 2007; Lukosevicius | It changes every old weight at every join, which fixed k makes unnecessary (b). The guide's normalise-then-scale step is a one-off at construction (b). |
| D3 | Redundant under B1 | derivation | The same law gives the same expected row norm (b). It matters only for a row that is not a fresh draw (for example, one derived from w_feed). |
| E | Literature silent | derivation + P4b | Every A option that edits OLD rows (A1, A1-swap, A4) must journal those edits and the swap criterion's state, not just unit N's row (b). |

**Item 4: fixed-k spectrum.**
- MNR, weighted oriented Erdos-Renyi graphs with mean degree c: the bulk boundary is \|z\| = sqrt(c<\|J\|^2>) and the outlier is at
  c<J> (eq. 168-170, a).
- MNR, regular oriented graphs with unit weights: boundary sqrt(c), outlier at c (a).
- This pool: k = 8 (`spiking_ssm.FANIN`) and w ~ U(-0.5, 0.5) (`SOURCE_W`) give <J^2> = 1/12. The predicted bulk is sqrt(8/12) = 0.82
  at every N, with no outlier because <J> = 0 (b).

This still needs a measured check, for four reasons:
- `_lsm_draw` gives fixed in-degree and Poisson out-degree with duplicates allowed; MNR proves only the Erdos-Renyi and regular cases.
- N = 256-512 is finite.
- The pool is a thresholded, quantized spiking host, so the linear spectral radius is only a proxy.
- The same law does not mean the same dynamics. Two rows share on average k^2/N pre-units (0.25 at N = 256, 0.125 at N = 512), so
  shared-input correlation falls as N grows (b).

**Mean-drift threshold (b).** If grown units are mostly one sign, the outlier leaves the bulk once \|<J>\| > sqrt(<J^2>/8), about
0.10. This applies to A1-swap too, so the grower's E/I sign mix is a stability parameter.

**Biology (a; abstracts retrieved via PubMed).**
- Inputs come first: tonic GABA, then GABA synapses, then glutamate (Ge 2006).
- The first glutamate synapses are silent, NMDA-only (Chancey 2013).
- Outputs form onto CA3, hilar interneurons and mossy cells (Toni 2008).
- Connectivity keeps changing for at least 2 months (Toni 2007).
- There is a window of enhanced LTP at 1-1.5 months (Ge 2007).
- Survival is "competitively regulated by their own NMDA-type glutamate receptor" (Tashiro 2006).

This maps onto a silent candidate promoted by competition (A1-swap) with a transient plasticity window. It does not map onto an instant
full-strength A1 or onto permanent zeros.

## 3. Open questions as red-first tests

Each test needs a red case built first and a positive control before any negative counts. The builder's "determinism red as the test
of each join" tests reproducibility, not stability or preservation; those are separate reds.

1. **Fan-in invariant.** Every row has exactly k entries after each join. Red: naive A1 append. Should pass: A1-swap and A4.
2. **Spectrum at N = 257 and 512**, for B1 with each A option. Prediction: bulk about 0.82 at both N. First plant m one-signed columns
   and show the detector reports the predicted outlier; only then trust "no outlier".
3. **Mean drift.** Grow from 256 to 512 with an all-excitatory sign mix and with a balanced one. Red: all-excitatory crosses
   \|<J>\| of about 0.10 and an outlier appears.
4. **Law preservation for A4.** A chi-square or KS test of pre indices against a fresh `_lsm_draw` at N+1. Red: naive append, where
   the new index has out-degree 0.
5. **Zero-edge trainability on the compiled host.** Does a zero-born edge become nonzero after T ticks of the live plasticity path?
   Expected red today (c), which would make A3 and B2 dormant by construction.
6. **Join detection.** With A1-swap candidates still silent, pool spikes stay byte-identical to an unjoined twin for T ticks. Red: a
   B1 join must break that, which proves the comparator sees joins.
7. **Stability over long growth.** Firing rate and branching ratio (the existing `criticality_regulator` measure) stay inside the
   N = 256 baseline band from 256 to 512. Red: A1 append.
8. **Encoder row scale.** The external-drive variance of row N equals the old rows'. Red: a zero row.
9. **Restart (P4b).** A new process rebuilds the N > 256 pool from the lake, old-row edits and swap state included. Red: a journal
   that holds only unit N's row.

## 4. Sources

Gaps:
- GESN is abstract-only (the infona record returned 404; BJUT returned 504). Whether its new sub-reservoirs couple to the old ones is
  unknown.
- No source found that adds units to an ESN or LSM while it runs. Roy & Basu rewire at fixed N.
- Draelos is feedforward and was read at abstract level only.

| URL | Title | Year |
|---|---|---|
| https://pubmed.ncbi.nlm.nih.gov/26800553/ (doi 10.1109/TNNLS.2016.2514275) | Qiao et al., Growing Echo-State Network With Multiple Subreservoirs | 2017 |
| https://www.ai.rug.nl/minds/uploads/PracticalESN.pdf | Lukosevicius, A Practical Guide to Applying Echo State Networks | 2012 |
| https://arxiv.org/abs/1811.10416 | Metz, Neri, Rogers, Spectral Theory of Sparse Non-Hermitian Random Matrices | 2019 (v3 2024) |
| https://doi.org/10.1103/PhysRevLett.97.188104 | Rajan & Abbott, Eigenvalue spectra of random matrices for neural networks | 2006 |
| https://arxiv.org/abs/1511.05641 | Chen, Goodfellow, Shlens, Net2Net: Accelerating Learning via Knowledge Transfer | 2016 |
| https://arxiv.org/abs/2201.05125 | Evci et al., GradMax: Growing Neural Networks using Gradient Information | 2022 |
| https://www.nature.com/articles/s41467-020-17236-y | Bellec et al., A solution to the learning dilemma for recurrent networks of spiking neurons | 2020 |
| https://arxiv.org/abs/1604.05459 | Roy & Basu, An Online Structural Plasticity Rule for Generating Better Reservoirs | 2016 |
| https://arxiv.org/abs/1612.03770 | Draelos et al., Neurogenesis Deep Learning | 2017 |
| https://doi.org/10.1038/nature04404 | Ge et al., GABA regulates synaptic integration of newly generated neurons in the adult brain | 2006 |
| https://doi.org/10.1016/j.neuron.2007.05.002 | Ge et al., A critical period for enhanced synaptic plasticity in newly generated neurons of the adult brain | 2007 |
| https://doi.org/10.1038/nn1908 | Toni et al., Synapse formation on neurons born in the adult hippocampus | 2007 |
| https://doi.org/10.1038/nn.2156 | Toni et al., Neurons born in the adult dentate gyrus form functional synapses with target cells | 2008 |
| https://doi.org/10.1038/nature05028 | Tashiro et al., NMDA-receptor-mediated, cell-specific integration of new neurons in adult dentate gyrus | 2006 |
| https://doi.org/10.1523/JNEUROSCI.0781-13.2013 | Chancey et al., GABA depolarization is required for experience-dependent synapse unsilencing in adult-born neurons | 2013 |
| https://doi.org/10.1126/science.1214956 | Marin-Burgin et al., Unique processing during a period of high excitation/inhibition balance in adult-born neurons | 2012 |
````

## A3. Debate, advocate 1, whole file

Source: `lanes/engine-1024/g3-grow-research/DEBATE-advocate1.md` (a local file outside git; sha256 493052d7946c9a4a), lines 1,70.

````text
# Debate advocate 1 (A1-swap + B1 + C + D1), 2026-10-29

Read-only Opus subagent, saved verbatim (lightly re-wrapped) by the integrator. Code read at sndl-g3-grow-1029 HEAD 19bc62b2, nothing
run, every code claim a static read (tier c). `rp` = src/snn_data_lake/reservoir/recurrent_pool.py.

**One grower.** The join only follows from GrowthLoop's admission (growth_loop.py:496-545; the birth row is written first, :319-343).
Promotion is slow-clock structural plasticity on existing edges, not growth. Owner rule #3403 holds.

**1. Fixed k is a per-post table: yes.** `pre` is an (n, k) int64 array, n = pre.shape[0] (rp:475-477). `_edges` reads
`units, fan_in = self.pre.shape` and sets post = repeat(arange(units), fan_in) (rp:577-582). An appended edge has no slot: it would need
a second edge list that `params()` (rp:489-490) and `params_fingerprint` (rp:677-678) never see. `w_feed` holds one entry per pool
unit (feed_readout.py:95), so naive A1 adds up to one edge to every row at each join; at N = 512 fan-in is about 8 + 256.
Corrections to the research report: the tuned pool is k = 8, w = 0.25 (instruments/carried_state_campaign.py:110), not SOURCE_W = 0.5,
so the predicted bulk is sqrt(k*w^2/3) = 0.41, not 0.82. `_lsm_draw` consumes n uniforms first, then draws randrange(n) (rp:298-306),
so B1's row N needs its own declared join seed stream.

**2. Promotion criterion: nothing in the tree serves as-is; the minimum new method is one step added to the existing rewirer.**
`sleep/structural_rewiring.py::StructuralRewiring` is the tree's one slow-clock structural writer (single-writer :169, journalable
state_dict :182/:205, fixed-length rows). On the pool it does nothing: it prunes only on a sign crossing (:315-335), regrows only into
zero vacancies (:337-339); nothing writes the pool's `w` except construction and the all-zero lesion (rp:476, :487, :668-675); it never
chooses a pre index. Its docstring says target steering was deleted and "re-opens only with a substrate that carries capacity slack"
(:63-67); silent candidates are that slack. New method (merged into that class): candidates = the support of joined unit j's feed
column with Dale sign s_j, scored with `r_stdp.accumulate_causal` / `decay_eligibility` (r_stdp.py:141, :173) over delay-1 pairs from
the pool observer (rp:446-450). In row i, e* = the live slot of sign s_j with the lowest eligibility; if e(j->i) > e(pre[i,e*]->i), set
pre[i,e*] = N_j, keep w[i,e*], recompile as the lesion does (rp:673). Each joined unit gets m_j ~ Poisson(k) promotions from the join
stream (keeps `_lsm_draw`'s out-degree law). Unpromoted candidates expire after W sleep cycles, W measured. Disclosure: a
kernel-table-writer form of R-STDP was deleted 2026-09-09 (r_stdp.py:191-196); this writer moves structure, not weight deltas, but it
is a P2 event.

**Feed handover.** At join the whole feed column leaves `w_feed` and the grown unit leaves the active segment; its birth row stays in
the lake. One identity live in one network, at most one path per synapse. What stays byte-identical at join is every old recurrent row,
not the drive: the right twin is the same pool with `w_feed[:, j]` zeroed.

**3. What P8 owes for the criterion.** Red: a planted pair where j fires one tick before i must be promoted within one cycle; with j's
raster time-shuffled (rate kept) it must not be. Controls (not the method): seeded random promotion at matched m_j; A4-resample.
Attribution: no promotion (A3) vs random vs criterion on 2.10's paired-U fed contrast (g3-growth-loop.md:513-517). Null: delete the
criterion after the one 10x re-test on joined units, fall back to A4.

**4. Costs conceded.** Path dependence: each promotion edits an old row, so it gets a journal row via `Ledger.record_event`
(growth_loop.py:345-352); restart and R-b3 must replay them. Frozen check: every join and promotion changes params, so `frozen()`
(rp:382-387) needs a journaled re-boundary each time (more events than A4). Rebuild at each join: KernelState at n+1 (rp:592-603);
carriers extend via `growable.grow_vector` (growable.py:80-86), captured/restored as in `__deepcopy__` (rp:730-757); unit N joins
partition N mod P (kernel_tick.py:198). E/I drift: grown units lean excitatory, b = 2pE-1 ~ 0.3-0.75 (placement.py:28-30); a naive swap
writing s_j*|w| into the weakest slot puts an outlier outside the bulk once f*b > 2/sqrt(3k) (f = fraction of entries owned by joined
units): 0.41 at k = 8. The report's "0.10" is w/sqrt(3k), equal to 0.10 only at two grid points. **A sign-matched swap removes the
drift by construction: every old row keeps the same multiset of weights.** Remaining risk: a row with no slot of sign s_j
(probability 2^-k) cannot take that candidate.

**5. Why it beats the alternatives on this host.** Zero-init (A3/B2): the table compiles once (rp:649-652) and nothing writes it; a
zero edge stays zero (P3 dormancy; the P8-amendment structural-null shape). The report's e-prop argument is dropped (nothing trains
this table by e-prop). A4-resample keeps U(-w, w) weights, so the joined unit gets mixed-sign outgoing edges, breaking C17 "Dale's sign
holds on every grown/reservoir output synapse" (g3-growth-loop.md:422); it throws away the declared synapses 2.10 says each unit keeps
(:513-514), which G6 C14 treats as needed to re-solve the problem (g6-sleep-durable-memory.md:364); imposing the sign brings back the
drift without the targeting. Conceded: A4 needs no criterion, journals one seed per join, no path dependence.

**Build order (each test commit before its fix):**
1. `test_encoder_extension_is_prefix_stable` (red: a reseeded extension changes row 0), `test_encoder_shape_follows_pool_n`. Fix:
   generalize `w_in` and `_encoder_shaped` (rp:140-142, :185-189).
2. `test_join_row_uses_declared_join_stream` (red: `_lsm_draw` at 257 changes old rows), `test_every_row_keeps_k_after_join` (red: naive
   append), `test_old_rows_match_feed_zeroed_twin_while_candidates_silent` (red: one promotion breaks it). Fix: `KernelLsmPool.join` on
   the growable primitives, called from the admission.
3. `test_restart_rebuilds_grown_pool_from_lake` (red: a journal holding only row N).
4. `test_planted_causal_candidate_is_promoted`, `test_shuffled_raster_does_not_promote`, `test_sign_matched_swap_keeps_row_weight_multisets`
   (red: naive weakest-slot swap), `test_feed_column_and_promoted_edge_never_both_live`. Fix: the re-target step in StructuralRewiring.
5. `test_bulk_radius_independent_of_n[256|257|512]` with a planted one-signed outlier as positive control; `test_branching_ratio_in_baseline_band`
   (instruments/neuronal_avalanches.py:128).

**The one measurement that would make me abandon this position:** at N = 512, with seeds sized per P1 and m_j matched, criterion
promotion fails to beat both seeded random promotion and A4 on 2.10's paired-U fed contrast, then fails the one 10x re-test on joined
units. Then: delete the criterion and adopt A4 with sign-matched replacement, the simpler mechanism.
````

## A4. Debate, advocate 2, whole file

Source: `lanes/engine-1024/g3-grow-research/DEBATE-advocate2.md` (a local file outside git; sha256 18231849d6d8a546), lines 1,91.

````text
# Debate advocate 2 (strongest alternative to A1-swap), 2026-10-29

Read-only Opus subagent, saved verbatim by the integrator. Code read at worktree HEAD 19bc62b2 (recurrent_pool.py, growth_loop.py,
posed_problem.py, grown_code.py and grown_feed.py are identical to origin/main).

**Position: build A4-resample + B1 + C (drawn) + D1 first. Defer A1-swap's promotion criterion to a later pre-registration, and use A4
at matched N as its control.**

**1. Does A4 reproduce a fresh draw at N+1? In law yes, in bytes no.**
- `_lsm_draw` (recurrent_pool.py:298-306) draws k independent pairs per post: `(randrange(n), uniform(-w,w))`. So entries are iid with
  replacement, self-loops and duplicates are allowed, and in-degree is fixed at k. `_edges` keeps duplicates (:577-582).
- Under A4, each old entry is replaced by index N with probability 1/(N+1). Then P(pre=m) = 1/(N+1) for every m <= N, and the coins
  and weights stay independent. That is the joint law of `_lsm_draw(., N+1, k, w)`, and by induction it holds at every N.
- **Correction to B1 as written:** row N must use `randrange(N+1)`, self included. "Uniform pre in [0,N)" breaks the law.
- The result is not bitwise `make_pool` at N+1 (:779). Reproducibility (R-b3, :955-981) comes from the declared coin stream.
- **What happens to w_feed[:, j]:** it is retired at the join and journaled, not deleted. Keeping it gives A2's two paths.
- **Those feed weights are not learned.** The column is copied from `config["projections"]` at admit (growth_loop.py:986-989) and
  frozen at bind (:741-748, :757-772, sha256 at :793). posed_problem.py writes `self.feed` only at construction and restore (:516,
  :571) and refuses resampling (:771-773). The lake keeps the column in the admit row (growth_loop.py:994-1003).
- **A1-swap's "same synapse" is only nominal.** Feed enters as g*w_feed*psp (:429, then :656, with g=4 in the tuned config). A
  recurrent weight enters unscaled, per delay-1 spike (:581-586).

**2. Does any plasticity path write the compiled table? None.**
- `_syn` is assigned only in `reset_carriers` when it is None (:649-651) and in `lesion`, which zeroes everything (:668-675).
- The only other write is the test fault `_write_live_after_boundary` (:941-949).
- kernel_tick.py:85 says the compile "never moves a weight".
- `KernelPlasticity` is absent on HEAD and on origin/main; prior_drift_harness.py:960-964 records that it was deleted.
- The G9 pool is built with window=0 (g5_readout_cells.py:711), so any runtime write to the table breaks `frozen()` (:382-387).
- So zero-init (A3/B2) is P3-dormant by construction. Rescuing it would mean inventing a plasticity rule that writes the table, a
  larger P8 debt than either swap.

**3. What P8 asks of each.**
- A4 claims only that the law is unchanged, not that anything improves. Its reachable reds: a naive append (index N gets out-degree 0,
  and fan-in exceeds k) and a biased coin. Its control, which is not the method: a fresh `_lsm_draw` at N+1. The detector must first
  pass two fresh draws and fail a planted bias. Its state is one seed per join.
- A1-swap's criterion owes all of that, plus a load-bearing "better reservoir" claim and path-dependent criterion state, journaled and
  fed into R-b3 (research REPORT.md:32-34). POLICIES P8: the debt is "proportional to how load-bearing its output is."
- **P2:** TUNED (carried_state_campaign.py:110) was selected over a grid (recurrent_pool.py:84-93) under `_lsm_draw`'s law. A4 keeps
  grown pools inside the ensemble that selection evidence covers. A1-swap's activity-chosen targets leave it with no benchmark behind
  them.
- **P3:** A1-swap's silent phase is a per-method dormancy window (POLICIES.md:357-375) for any unit whose criterion never fires.

**Correction to the research's numbers.** The survey used SOURCE_W=0.5 (:99). The pool that would grow is TUNED: k=8
(= spiking_ssm.FANIN, :32), w=0.25, g=4 (g5_readout_cells.py:693-699).

| Quantity | Research (w=0.5) | TUNED (w=0.25) |
|---|---|---|
| <J^2> = w^2/3 | 0.083 | 0.021 |
| Bulk edge | 0.82 | about 0.41 |
| Mean-drift threshold | 0.10 | about 0.051 |

**4. Costs conceded.**
- **Old edges change.** About N*k/(N+1) ~ k old edges retarget per join, about 0.4% of all edges at N=256, so A4 does not preserve
  function. But any option that keeps the in-degree law must end with about half of the original entries pointing at grown units by
  N=512. A1-swap's swaps also edit old rows.
- **Dale sign.** Every grown unit's sign is write-once (grown_code.py:61), its outputs are checked against it (:183-185), and P4d
  decision C binds it. The pool itself draws no sign (:303). So the sign rule is one declared parameter:
  - `signed` (default, honours C): retargeted weight = sign_j*|w_kept|. The pre-index law, the |J| law and <J^2> stay exact; only the
    mean moves.
  - `law` (neuter arm for P8 item 3 attribution): weights kept as drawn, so <J> = 0.
  - Drift under `signed`: COL batches are k E units to exactly 1 I unit (grown_code.py:90, :99-101), so `signed` drifts positive,
    <J> ~ phi*r*0.125 (phi = grown fraction of the pool; r = net excitatory fraction). That crosses 0.051 when phi*r ~ 0.41: about
    N=434 if r ~ 1, about N=800 if r=0.6.
  - A1-swap has the same risk through clip_feed's one-signed columns (grown_feed.py:56-62); its magnitudes come from the projection
    source, so the crossing cannot be computed in advance.
  - If `signed` crosses, the owner decides between Dale on recurrent edges and zero mean. It never becomes a cap.
- **The unit's 52-code drive stops** (feed_readout.py:85) once B1 and drawn C replace its input. Both proposals lose it.

**Costs every option pays (the A choice is small beside these):**
- Hard 256s at recurrent_pool.py:73, :140-142, :185-189, :215 and :779.
- G9_POOL256_WIDTH at growth_loop.py:746-748 and posed_problem.py:324-331.
- PD_H=256 at g5_part_d_cells.py:77, and replay_hydration.py:1090.
- A join must build `KernelState(n+1)` copying v, s and acc rather than calling `_start` (:592-603, which wipes them), then recompile
  the table and re-anchor the boundary fingerprint.

**Build order (red-first commits)**
1. Tests only: `test_join_keeps_fan_in_k_every_row` (red: an append fixture); `test_join_pre_law_matches_fresh_draw_at_n_plus_1`
   (chi-square; red: naive append and a biased coin; positive control: two fresh draws pass).
2. Lift the pool-level 256s and draw encoder row N by w_in's N(0,1)/8 law: `test_encoder_row_n_matches_w_in_variance` (red: a zero
   row).
3. `KernelLsmPool.join`: `test_join_r_b3_agrees_at_257_and_512` (red: an unseeded coin); `test_undeclared_write_still_reds_freeze_after_join`;
   `test_join_carries_carriers_bytewise`; `test_join_breaks_identity_with_unjoined_twin`; `test_signed_join_weights_obey_unit_dale_sign`.
4. Seams through growable.py (:89-117): column j retired and journaled; the other feed columns grow a zero row; width gates read
   `pool.n`; the readout grows a zero column. `test_old_feed_columns_never_resampled_at_join`; `test_joined_unit_leaves_external_feed`.
5. P4b restart: `test_restart_rebuilds_grown_pool_from_join_rows` (red: a journal that holds only unit N's row).
6. Pre-registered measurements at TUNED: spectrum at 257 and 512 (plant an outlier first so the detector is proven), mean drift
   `signed` vs `law`, and the criticality band.

**The measurement that would make me abandon A4-first:** `retention_ok` (growth_loop.py:101-103), measured per join on problems already
solved. If A4's ~k retargets at N=257 breach f_bound while a silent-candidate twin at the same N stays inside it, function
preservation carries weight, and A1-swap's criterion should be built first.
````

## A5. Build report: owed clauses and the pre-registered measurements (NOT run at the time)

Source: `lanes/engine-1024/g3-grow-row/REPORT.md` (a local file outside git; sha256 895314d565cde9cf), lines 136,164.

````text
## OWED (STOPPED on a design clause the ruling does not make; claims taken, files NOT edited, claims released)

- **G9's pool-256 width.** `growth_loop.py:746-748` (`len(entry["feed"]) == 256`, G9_POOL256_WIDTH) and
  `readout/posed_problem.py:324-331` (`len(f["w_feed"]) == PD_H`) validate a bound factory that carries no pool size. Options:
  (a) add a `pool_n` field to the factory / projection and check against it; (b) derive it as 256 + the lake's join-row count;
  (c) keep 256 until G9 binds a grown pool and refuse a join while a G9 binding is live. Ruling picks none.
- **PD_H = 256** (`instruments/g5_part_d_cells.py:77`): G5 Part D's expansion control "set to the reservoir's unit count" is a
  campaign design constant; following a grown N changes a pre-registered control. Owner/integrator decision.
- **replay_hydration.py:1090**: a 256-row `w_feed` factory fixture for the G9 bind above; follows whichever option G9 takes.
- **GrowthLoop call site.** Nothing in `GrowthLoop._grow` calls `join_fed_unit` yet (no live pool or recording seed reaches the loop;
  the learner adapter itself is absent in src). The seam is the function; wiring it into the loop needs the pool + encoder seed owner.
- **COL batch size in the tests.** The E/I mix uses COL batches of 8 E + 1 I (grown_code.column_latencies: k E then one I) with
  k = 8 taken from TUNED's k; the live batch size is the admission's. Re-run D-89's measurement at the live batch size when it is fixed.
- **graphify update .** after the src edits: skipped (walks /mnt/d during the campaign; rule 6). Owed after the campaign.

## Pre-registered measurements (NOT run; descriptive until a P1 section sizes them, AMENDMENT 1 item 2)

1. **Spectrum (D-89), in-test** (`test_the_spectrum_at_each_join_point_is_measured[257|512]`): TUNED k 8, w 0.25; predicted bulk
   sqrt(k w^2/3) = 0.408. Detector: top |eigenvalue| > 1.5 x bulk = outlier; drift threshold |<J>| (mean over all n*k entries) > 0.051.
   Positive control: the born pool made one-signed (|w|, mean w/2 = 0.125, predicted outlier ~ k*0.125 = 1.0) must fire; the born pool
   must not. At 257 and 512 under COL's mix it records `D-89 N=.. |<J>|=.. top=.. finding=..` (record_property + stdout; run with -s).
   A crossing is a FINDING for the growth arc, never a failure and never a reason to drop Dale (advocate 2 predicts crossing near N ~ 434 at r ~ 1).
2. **retention_ok per join** (`growth_loop.retention_ok(before, after, f_bound)`): a deterministic per-join guard on one fixture
   (items correct on already-solved problems, learning OFF, before vs after each join). It can stop a join; it decides nothing.
   The A4 vs feed-kept-twin comparison ("A4-first is wrong") and D-86's zero-init vs A4 comparison are each OWED a Sample size (P1)
   section (variance measured, looks, alpha-spending boundary, futility bound, cap = fixed target x inflation, simulated) before either decides.
3. **Branching ratio band.** sigma by `reservoir/criticality_regulator`'s measure at N = 256 (baseline), 257, 512; the band is the N = 256
   baseline's own measured range over the dev seeds (the regulator's default target band (0.95, 1.02) noted, not adopted). Descriptive
   only until sized per P1.
````

---

# Part B: the join as built (main)

## B1. The born pool's draw and the join's seed stream

Source: `origin/main:src/snn_data_lake/reservoir/recurrent_pool.py`, lines 437,460 (commit 6380fd807).

````text
def _lsm_draw(seed, n, k, w):
    """spiking_ssm.build_reservoir's call order at size n: n uniform(-1, 1) input draws consumed
    first, then per unit k pairs (randrange(n), uniform(-w, w))."""
    rng = random.Random(seed)
    consumed = [rng.uniform(-1, 1) for _ in range(n)]
    rows = [[(rng.randrange(n), rng.uniform(-w, w)) for _ in range(k)] for _ in range(n)]
    pre = np.array([[j for j, _ in row] for row in rows], dtype=np.int64)
    weights = np.array([[x for _, x in row] for row in rows], dtype=np.float64)
    return consumed, pre, weights


# distinct-from: instruments/everyday_battery.py -- sites read (a NamedTuple, prior_drift_harness's host recorder, episodic_recall's unbind); none limits BLAS threads
# distinct-from: instruments/memory_diagnostic.py -- its L102 reports the loaded pools (threadpool_info), never limits them; pool_selection.py L684 CALLS this limiter
# ---- a fed unit joins the pool as unit N (G3 grow round 2, RULING.md items 1-6, AMENDMENT 1) ------

JOIN_TAG = "g3-join"


def join_stream(join_seed, n):
    """The declared join seed stream of the join that makes unit n: random.Random over the string
    "g3-join|<join_seed>|<n>" (a str seed is hashed by sha512, the same on every run and platform),
    so no join shares a stream with _lsm_draw's integer seeds or w_in's numpy stream."""
    return random.Random(f"{JOIN_TAG}|{int(join_seed)}|{int(n)}")

````

## B2. The join: the coin, the draw, and the apply path

Source: `origin/main:src/snn_data_lake/reservoir/recurrent_pool.py`, lines 856,918 (commit 6380fd807).

````text
        """Each unit's write-once Dale sign: 0 for a born (unsigned) unit, s_j for a joined one."""
        return np.zeros(self.n, dtype=np.int8) if self._signs is None else self._signs

    def _join_stream(self, join_seed):
        return join_stream(join_seed, self.n)

    def _retarget_p(self):
        """A4's coin: 2/(N+1), so with half the entries sign-matched each ends at N w.p. 1/(N+1)."""
        return 2 / (self.n + 1)

    def join(self, sign, join_seed, encoder_row=None):
        """Draw the join that makes unit N = self.n and apply it; returns the applied journal row."""
        return self.apply_join(self.draw_join(sign, join_seed, encoder_row))

    def draw_join(self, sign, join_seed, encoder_row=None):
        """The join row that makes unit N = self.n, drawn from the declared join stream and never
        applied (apply_join's input; a caller journals it first). Row N first (B1): k pairs
        (randrange(N+1), uniform(-w, w)), an entry whose pre is a signed unit (self included)
        weighted s_pre * |u| (AMENDMENT 1). Then A4's coin, sign-matched: every existing entry whose weight sign is
        `sign`, rows then slots in order, moves to pre = N with probability _retarget_p(), keeping
        its weight. A row with no entry of that sign takes no edge from N: counted, never forced.
        No cap: N is any size; the pace is the caller's (GrowthLoop's admission, P4d budget)."""
        sign = _dale(sign)
        bound = self.config.get("w")
        if bound is None:
            raise ValueError("REFUSED: a join draws by the pool's weight bound w; none is set")
        n, k = self.n, self.pre.shape[1]
        rng = self._join_stream(join_seed)
        signs = np.append(self.signs, np.int8(sign))
        pre_row, w_row = [], []
        for _ in range(k):
            p, u = rng.randrange(n + 1), rng.uniform(-float(bound), float(bound))
            pre_row.append(p)
            w_row.append(u if signs[p] == 0 else int(signs[p]) * abs(u))
        matched = np.sign(self.w) == sign
        chance = self._retarget_p()
        retargeted = [[int(i), int(c)] for i, c in zip(*np.nonzero(matched), strict=True)]
        retargeted = [cell for cell in retargeted if rng.random() < chance]
        record = {
            "n": n,
            "sign": sign,
            "seed": int(join_seed),
            "retargeted": retargeted,
            "pre_row": pre_row,
            "w_row": w_row,
            "encoder_row": None if encoder_row is None else [float(x) for x in encoder_row],
            "rows_without_sign": int(np.count_nonzero(~matched.any(axis=1))),
        }
        return record

    def apply_join(self, record, *, dry=False):
        """Apply one join row: the live join and a restart's rebuild (P4b) are this one path, and
        neither draws. Unit N takes row N, its sign and its encoder row; each listed (row, slot)
        entry points at N with its weight kept; the carriers, the accumulators and the tick index
        are carried bytewise (unit N starts at rest); the table is recompiled and the boundary
        fingerprint re-anchored (a journaled re-boundary per join). Returns the record with the
        new boundary and `params`, the params fingerprint the join makes, staged before the write.
        REFUSED, before any write: a record for another N, a lesioned pool, a bundle in flight, a
        malformed row, a signed pre whose weight breaks its sign, a retargeted entry whose weight is
        not the unit's sign (C17), an encoder row that is not 64 finite values, or a record whose
        journaled `params` is not the staged one (a rebuild that diverges from the live pool,
        enforcer #7299 MINOR-1). `dry` runs every refusal, writes nothing and returns the staged
        params (a write-ahead journal checks, and records the value, before it writes)."""
````

## B3. Test: zero-born edges stay zero on this host (the D-86 landing gate)

Source: `origin/main:tests/test_recurrent_pool.py`, lines 1321,1343 (commit 6380fd807).

````text
@pytest.mark.parametrize("form", ("carried", "reset", "settled"))
def test_zero_born_edge_trainability_on_the_compiled_host(form):
    """D-86 landing gate: runs after the campaign, before claude/g3-grow-1029 lands.

    Every live path that can write this pool is exercised: the wake percept loop (percept ->
    percept_drive -> step) under each form that keeps its table (front_end lesions it at birth),
    resets included. No sleep or plasticity module binds KernelLsmPool at base c4c10b28 (git grep
    over src/snn_data_lake/sleep and src/snn_data_lake/plasticity: no hit).
    PASS = 'dormant': zero-born edges stay zero; RULING.md's A3/B2 dormancy premise holds.
    FAIL = 'trainable': zero-init is trainable on this host and the A-choice reopens (D-86).
    """
    seq = rp.cycled_fixture(rp.W0_PERCEPTS)
    planted, planted_coactive = _zero_born_outcome(_zero_born(_PlantedTrainer, form), seq)
    assert planted_coactive and planted == "trainable"  # the detector sees a trained zero edge
    outcome, coactive = _zero_born_outcome(_zero_born(rp.KernelLsmPool, form), seq)
    assert coactive, "no zero-born slot saw pre and post fire together: the run proves nothing"
    assert outcome == "dormant"


# ---- G3 grow round 2: the encoder follows pool.n (RULING.md item 3) ------------------------------

# Measurement points, never caps: 257 is the smallest N above the born 256, 512 its first doubling.
JOIN_N = (257, 512)
````

## B4. Test helpers: the grown units' sign mix and the dense matrix

Source: `origin/main:tests/test_recurrent_pool.py`, lines 1376,1405 (commit 6380fd807).

````text
# ---- G3 grow round 2: a fed unit joins the pool as unit N (RULING items 1-4, AMENDMENT 1, D-89) --

JOIN_SEED = 4100  # the tests' declared join seeds are JOIN_SEED + N, one per join
COL_E = 8  # COL's batch: k E units to exactly one I unit (grown_code.column_latencies), k = 8 here


def _col_sign(j):
    """The grown units' real E/I mix: in each COL batch of COL_E + 1 joins, the last is I."""
    return -1 if j % (COL_E + 1) == COL_E else 1


def _born(cls=None, form="carried", window=0, **host):
    _, pre, w = rp._lsm_draw(rp.realization_seed("lsm", rp.DEV_SEED), rp.N, TUNED["k"], TUNED["w"])
    cls = cls or rp.KernelLsmPool
    return cls(pre, w, TUNED, form, rp.w_in(rp.DEV_SEED), window=window, **host)


def _join_to(pool, n, seed=JOIN_SEED):
    """Join units pool.n..n-1, each with its COL sign, seed + N and w_in's row N."""
    encoder = rp.w_in(rp.DEV_SEED, n)
    records = [pool.join(_col_sign(j - rp.N), seed + j, encoder[j]) for j in range(pool.n, n)]
    return pool, records


def _dense(pool):
    j = np.zeros((pool.n, pool.n))
    np.add.at(
        j, (np.repeat(np.arange(pool.n), pool.pre.shape[1]), pool.pre.ravel()), pool.w.ravel()
    )
    return j
````

## B5. Test: the spectrum measurement at 257 and 512 (D-89)

Source: `origin/main:tests/test_recurrent_pool.py`, lines 1567,1597 (commit 6380fd807).

````text

# D-89's pre-registered detector: an outlier is a top eigenvalue above 1.5 x the predicted bulk
# sqrt(k w**2 / 3) (0.41 at TUNED); the mean-drift threshold is 0.051 (advocate 2, TUNED).
# OUTLIER_FACTOR = 1.5 is RULED (lanes/engine-1024/g3-grow-research/RULING.md, 'RULED 2026-10-29
# ~20:50', enforcer #7298 NIT): a detector threshold for a reported FINDING, never a stop or a cap.
BULK = float(np.sqrt(TUNED["k"] * TUNED["w"] ** 2 / 3))
OUTLIER_FACTOR = 1.5
DRIFT_THRESHOLD = 0.051


def _spectrum(pool):
    return float(np.max(np.abs(np.linalg.eigvals(_dense(pool))))), float(abs(np.mean(pool.w)))


@pytest.mark.parametrize("n", JOIN_N)
def test_the_spectrum_at_each_join_point_is_measured(n, record_property):
    """D-89: measure and record |<J>| and the top eigenvalue at N under COL's E/I mix. Crossing a
    threshold is a FINDING for the growth arc, never a failure and never a reason to drop Dale."""
    born = _born()
    top, mean = _spectrum(born)
    assert top < OUTLIER_FACTOR * BULK  # the born pool has no outlier
    planted = _born()
    planted.w = np.abs(planted.w)  # the positive control: a one-signed matrix, mean w/2
    planted_top, planted_mean = _spectrum(planted)
    assert planted_top > OUTLIER_FACTOR * BULK and planted_mean > DRIFT_THRESHOLD  # detector fires
    pool, _ = _join_to(born, n)
    top, mean = _spectrum(pool)
    finding = top > OUTLIER_FACTOR * BULK or mean > DRIFT_THRESHOLD
    line = f"D-89 N={n} |<J>|={mean:.5f} top={top:.5f} bulk={BULK:.5f} finding={finding}"
    record_property("d89", line)
    print(line)
````

## B6. Test: the drawing law is checked for one join from the born pool

Source: `origin/main:tests/test_recurrent_pool.py`, lines 1417,1448 (commit 6380fd807).

````text
class _BiasedCoin(rp.KernelLsmPool):
    """The red, not a method: a retarget coin at twice the ruled 2/(N+1)."""

    def _retarget_p(self):
        return 4 / (self.n + 1)


def _new_unit_out_degree(cls, seeds):
    """Entries of the old rows that point at unit 256 after one join, per join seed."""
    born = _born(cls)
    counts = []
    for seed in seeds:
        pool = copy.deepcopy(born)
        pool.join(1, seed, rp.w_in(rp.DEV_SEED, rp.N + 1)[rp.N])
        counts.append(int(np.count_nonzero(pool.pre[: rp.N] == rp.N)))
    return statistics.fmean(counts)


def test_join_pre_law_matches_fresh_draw_at_n_plus_1():
    """One join from the born pool: every entry ends at pre = N with probability 1/(N+1), as in a
    fresh _lsm_draw at N+1 (half the entries match the sign, each moves at 2/(N+1)). Pre-registered
    tolerance: 4 standard errors of a 64-seed mean of a Binomial(N*k, 1/(N+1)) count."""
    k, seeds = TUNED["k"], range(JOIN_SEED, JOIN_SEED + 64)
    expected = rp.N * k / (rp.N + 1)
    tolerance = 4 * np.sqrt(expected / len(seeds))
    # positive control: fresh draws at N+1, the law itself, pass the same tolerance
    fresh = [
        np.count_nonzero(rp._lsm_draw(s, rp.N + 1, k, TUNED["w"])[1][: rp.N] == rp.N) for s in seeds
    ]
    assert abs(statistics.fmean(fresh) - expected) < tolerance
    assert abs(_new_unit_out_degree(rp.KernelLsmPool, seeds) - expected) < tolerance
    assert abs(_new_unit_out_degree(_BiasedCoin, seeds) - expected) > tolerance  # the red
````

---

# Part C: 2026-12-04 and 2026-12-05

## C1. Feed design options A to E, whole file

Source: `origin/claude/project-thread-o9kem7:docs/handoff/G3-FEED-DESIGN-OPTIONS-1204.md`, lines 1,44 (commit 580bcc4a4).

````text
# G3 feed design: how a fed unit joins the reservoir (options A to E), copied for cloud readers

Verbatim copy, 2026-12-04, of two sections of lanes\engine-1024\g3-grow-row\REPORT.md (local, outside the repo):
lines 34-51 (round 1 OWED: options A-E and the lane's recommendation) and lines 136-150 (round 2 OWED: open clauses
the ruling did not make). Nothing here is ruled. Status at 2026-12-04: the join is NOT BUILT on main or on the landing
branch; recurrent_pool.py still holds N = 256 and _encoder_shaped. The two-pool ruling (which pool is THE reservoir)
comes first; see docs/handoff/G356-STATUS-1204.md. Line cites below are as of the lane's base and may have moved.

Draft branch, uncertified, not for main.

## OWED: STOPPED on the design clause (brief: "STOP on that clause and write the options")

The arm "a fed unit BECOMES a reservoir unit" is NOT built. What exists now: the fed arm reads a hosted pool of any N. What does not: turning an admitted fed unit into pool unit N. The evidence (g3-growth-loop.md 2.10 :513-520, the 2026-10-29 addendum, PLAN-FINAL :1861) fixes no rule for it. The choices:

A. **Its outgoing synapses (into the recurrent matrix).**
   - A1: its feed column `w_feed[:, j]` becomes its recurrent output edges (pre = new index, post = i, delay 1), Dale-clipped by `clip_feed`'s rule; it leaves the external feed. Keeps "declared input synapses" as the same synapses. Needs `KernelLsmPool._edges` to carry edges outside the fixed-k `pre` table (the table is per-POST, k entries per row).
   - A2: it keeps feeding by the external port and also gets k drawn output edges under `_lsm_draw`'s rule. Two paths for one unit's influence (P2 risk).
   - A3: zero output edges at birth (growable.py's function-preserving rule), grown later by plasticity. The pool is byte-identical at birth; nothing tests the join.
B. **Its incoming row (fixed fan-in k).**
   - B1: k entries drawn by `_lsm_draw`'s rule at the new N (uniform pre in [0, N), weight uniform(-w, w)), from a declared seed stream.
   - B2: k zero-weight entries (function-preserving); its drive is its grown latency only.
   - B3: no recurrent input; it stays driven by its own 52-code `w_in` (then it is a reservoir unit by output only).
C. **Its encoder row (W_in is N x 64).** `_encoder_shaped` (`recurrent_pool.py:185-189`) and `replace_encoder` refuse any shape but 256 x 64, and `w_in()` / `make_pool` draw N = 256 rows: a second hard N at the pool level. Options: zero row; a row drawn from `w_in`'s rule extended; or `transported_encoder`'s copy form. The cap itself (C) must also go, which needs recurrent_pool.py, a file this brief does not name.
D. **Normalisation as N grows.** `_lsm_draw` has no spectral normalisation: weights uniform(-w, w), fan-in fixed at k, so mean input per unit is N-independent. Options: D1 none (fixed-k keeps the per-unit input scale); D2 rescale to a target spectral radius at every growth (changes every old weight, not function-preserving); D3 per-row norm match (`rescale_rows` / `mean_row_norm`) for the new row only.
E. **Persistence.** The grown pool's edges must be journaled (P4b, unit rows of growth_loop's journal carry weights) so a restart rebuilds N > 256; not built.

Recommendation for the integrator/owner (not acted on): A1 + B1 + C (encoder row drawn by the extended rule) + D1, sized through `growable.py` and triggered by GrowthLoop's admission. It keeps one grower, one synapse identity, and the determinism red as the test of each join.


## OWED (STOPPED on a design clause the ruling does not make; claims taken, files NOT edited, claims released)

- **G9's pool-256 width.** `growth_loop.py:746-748` (`len(entry["feed"]) == 256`, G9_POOL256_WIDTH) and
  `readout/posed_problem.py:324-331` (`len(f["w_feed"]) == PD_H`) validate a bound factory that carries no pool size. Options:
  (a) add a `pool_n` field to the factory / projection and check against it; (b) derive it as 256 + the lake's join-row count;
  (c) keep 256 until G9 binds a grown pool and refuse a join while a G9 binding is live. Ruling picks none.
- **PD_H = 256** (`instruments/g5_part_d_cells.py:77`): G5 Part D's expansion control "set to the reservoir's unit count" is a
  campaign design constant; following a grown N changes a pre-registered control. Owner/integrator decision.
- **replay_hydration.py:1090**: a 256-row `w_feed` factory fixture for the G9 bind above; follows whichever option G9 takes.
- **GrowthLoop call site.** Nothing in `GrowthLoop._grow` calls `join_fed_unit` yet (no live pool or recording seed reaches the loop;
  the learner adapter itself is absent in src). The seam is the function; wiring it into the loop needs the pool + encoder seed owner.
- **COL batch size in the tests.** The E/I mix uses COL batches of 8 E + 1 I (grown_code.column_latencies: k E then one I) with
  k = 8 taken from TUNED's k; the live batch size is the admission's. Re-run D-89's measurement at the live batch size when it is fixed.
- **graphify update .** after the src edits: skipped (walks /mnt/d during the campaign; rule 6). Owed after the campaign.

````

## C2. Owner ruling: THE reservoir, whole file

Source: `origin/claude/project-thread-o9kem7:docs/handoff/RULING-THE-RESERVOIR-1205.md`, lines 1,23 (commit 580bcc4a4).

````text
# Owner ruling, 2026-12-05: the every-tick reservoir is THE reservoir

Luan, 2026-12-05 01:19Z, project chat, answering item 5 of the coordinator's list ("is the every-tick reservoir
'the' reservoir ... Recommended yes"): "I approve all as recommended".

## What it settles (F25, the two-pool issue)

- THE reservoir is `Brain.reservoir`, the pool `make_reservoir(seed)` builds and the default tick drives (since D14).
- The posed-problem paths read from that pool. Their separately built pools (`OwnedPartDReader` and any other door that
  constructs its own reservoir) RETIRE (P2 adopt: one mechanism survives; port any unique capability first).

## Who reads it

- **G3 (T111/T111a):** the feed (`growth/feed_readout.py::join_fed_unit`) grows THIS pool; the arm runners act on it.
- **G5 Part D (D1):** the readout reads THIS pool. PD_H ("set to the reservoir's unit count") follows its N; that is a
  change to a pre-registered control and goes through G5's own amendment, not this note.
- **G9 (T117):** arms B/D act on THIS pool; the pool-256 width check (growth_loop G9_POOL256_WIDTH,
  posed_problem PD_H) is re-derived against it.

## What it does not do

- It builds nothing and retires nothing by itself. Retiring the posed-door pools is build work with its own gate.
- No frozen pre-registration text is edited; rows that name "the reservoir" add a dated amendment citing this note.
````

## C3. Join design: facts F4 to F6, clause C1 (when a unit joins)

Source: `claude/project-thread-20muvq:docs/handoff/JOIN-CALLER-DESIGN-1205.md`, lines 44,73 (commit 59a8d09aa).

````text
  reversible overlay). A join has no inverse: N grows, the row is immortal.
- **F5. Fixed-N readers of the pool.** `PD_H = 256` (instruments/g5_part_d_cells.py:77, a pre-registered G5 control),
  `G9_POOL256_WIDTH` (growth_loop.py:868), posed_problem.py:336, `grown_feed.declare_ports` (shape from `N`),
  `restore_reservoir`'s `len(fired) == pool.n` against a fresh pool, and PR 17's `riw-brain-shape` switch (pool size as
  a parameter).
- **F6. Cost at scale.** Per join: `draw_join` scans every N x k entry for the retarget coin and `apply_join`
  recompiles the whole table (O(N k)). Growing to N joins costs O(N^2 k); so does a rebuild at boot (one recompile per
  replayed row). `Ledger.known_unit` scans every birth row per call (its own "ponytail" note). At 10^6 units this is
  out of reach.

## 2. Open clauses, options, recommendation

### C1. When does a fed unit join?

- (a) At admission, inside the same call that admits (tasks.md:258 as written).
- (b) At the unit's first survival: the first sleep after admission whose G6 judgment keeps the unit (the join is
  the step that makes it permanent).
- (c) At admission, and G6 masks a joined unit by a reversible overlay on its pool row and its outgoing entries
  (the unit stays in N).

Research: adult-born neurons integrate in stages and many die before functional integration; survival is decided by
activity in a critical window, and only survivors wire into the existing circuit (Jahn and Bergami 2018; PMC3637756,
PMC6672251). Growing ESNs add whole sub-reservoirs only after the candidate is accepted on an error criterion and leave
earlier weights untouched (Qiao et al., growing ESN with multiple subreservoirs, IEEE TNNLS 2017; arXiv 2411.11303).

Recommendation: **(b)**. Permanent structure should follow survival, not birth, because the join can never be undone
(F4, P4b). (a) leaves masked units inside THE reservoir forever. (c) keeps them in N as dead weight, which grows with
every pruned unit and works against the millions-of-units goal. Cost of (b): one sleep of delay before a fed unit
recurs; until then it drives the pool through its feed column, which is the fed arm as G3 already measures it.
This changes tasks.md:258's "on admission"; it needs a dated amendment line on T117a.
````

## C4. Join design: clause C5 (scale)

Source: `claude/project-thread-20muvq:docs/handoff/JOIN-CALLER-DESIGN-1205.md`, lines 106,114 (commit 59a8d09aa).

````text
### C5. Scale (F6)

Recommendation, owed before a live caller runs beyond fixture sizes, not before the first build:

- batch rebuild: replay every join row's structure, compile the table once (one recompile per boot, not per row);
- retarget coin per join over the sign-matched entries kept as an index, not a full N x k scan;
- `Ledger.known_unit` over a cached id set.

Each keeps the per-row result bit-identical, so the existing determinism reds still decide.
````

## C5. Join design: r2 (R0 to R6, owner level)

Source: `claude/project-thread-20muvq:docs/handoff/JOIN-CALLER-DESIGN-1205.md`, lines 141,235 (commit 59a8d09aa).

````text
## r2, 2026-12-05: answers to debate round 1 (reviewers C and D, read at 102d098a)

Round 1 outcome as relayed: both reviewers support C1 (b) (join at first survival, at sleep); losing position kept
on record: (a) join at admission (simplest, matches tasks.md:258's wording, the unit passes through the live
reservoir before its judgment). C confirmed C2 (a), C3 (a), C5, C6; both challenged C4. Nothing is built.

### R0. What does a joined unit inherit? (shared core question)

Checked at PR 23's head: as built, **the id and the Dale sign only**. `draw_join` draws row N fresh from
`join_stream(unit_id, N)`; about k existing entries of matching sign are re-pointed at N and their old sources are
not kept; the unit's feed column is retired (journaled, then dropped). And on the live tick the feed never reaches
`Brain.reservoir`: `Brain._drive_reservoir` (brain.py:2867) calls `percept`, never `percept_fed`; the only
`percept_fed` callers are `feed_readout.pool_first_spikes` and `instruments/g5_readout_cells.py:736`. So under C1 (b)
the unit is judged on the posed feed path and what joins is a new random pool unit with its id. The judged object is
not the saved object. That is not the engine the 2026-12-05 admission ruling describes ("grown = entered the active
network"), so r2 does not defend it.

Options:

- **J1, as built.** The join grows N by one fresh unit per surviving grown unit. Honest name: survival-paced pool
  growth. It carries nothing the unit learned.
- **J2, inheriting join.** Unit N keeps what was judged: its input is the grown unit's own learned drive (its 52-code
  latency drive, B3 / C4 (c)), its output is its feed column turned into recurrent out-edges (A1 in
  G3-FEED-DESIGN-OPTIONS-1204.md), and the join row stores the old source of every entry it re-points, so a leave
  can give them back. Cost: `KernelLsmPool` must carry out-edges beyond the fixed-k per-post table (A1's stated
  need; a recurrent_pool.py change, size M).
- **J3, no join.** Surviving fed units stay feed-only for good; the seam is deleted under its own EXEMPT retire
  clause ("otherwise the seam is DELETED"). This is what G3's fed arm measures today.

**Recommendation: no live join before a deciding A/B, J2 vs J3** (feed-only kept) at matched unit count, on build
or dev seeds only, under its own short pre-registration (answers C's point 5). J1 is not a candidate, because it
judges one object and saves another. If J2 does not beat J3, the seam is deleted (P8: no reachable red, no
criterion; P2: one mechanism survives). Either way the feed has to reach THE reservoir first: today no grown
unit drives `Brain.reservoir` at all. That wiring belongs to the posed-door retirement (steps 6-8 thread, F32).

### R1. Leaving after a join (C point 1, D point 1)

Accepted: (b) does not remove leaving, because P4d keeps every plastic circuit eligible at every sleep. Under J2,
a **leave** is one append-only row whose apply is a reversible overlay (the shape of Luan's G6 ruling of
2026-12-05 08:30Z): row N and N's out-edges are zeroed in the compiled table, and the re-pointed entries get their
stored old sources back. No lake row is deleted. Compacting N (dropping left units from the arrays) is a later scale
row. D's damage point holds for J1 as built (old sources not kept); J2 fixes it by storing them, about k ints per
join.

### R2. Transaction (C point 2)

Accepted. The join runs inside the sleep transaction, applied first on a copy of the pool, and commits only if the
problem's solved predicate and the retention bound on earlier problems (`retention_ok`, the rule T5's
`commit_percept` uses) still hold on that copy. Otherwise no join row is written and the unit stays feed-only.

### R3. Encoder row (C points 3, D point 4)

Accepted that C4 is not independent of C1. Under J2 the unit's input is its own learned drive, so its encoder row
is zero, and the default C4 (a) is withdrawn. D's blocker stands: PR 14's encoder swap and the `transported_encoder`
copy form replace `w_in` wholesale and would overwrite rows at and above 256. Before any build, `replace_encoder`
must either keep the joined rows or refuse a joined pool. That is PR 14's code; the build waits on its owner's
answer.

### R4. Crash order (C point 4)

Accepted: judgment row, then the join row written ahead, then the apply. At boot, a unit with a "kept" judgment and
no join row joins deterministically (the same draw, same seed). Feed columns of units still pending must be durable
across a restart; they live in the posed admission's journaled `w_feed` today, and the posed-door retirement must
keep them.

### R5. Deciding test and same-process re-read (C point 5)

R0's J2-vs-J3 A/B is the join's deciding test. Without it, G9's fresh-process re-solve would be the only red, and r2
does not accept that. Added: after every join, a same-process re-read of the solved problem on the joined pool
(inside R2's transaction copy).

### R6. Restart and scale (C point 6, D points 2-3)

The restart side is owned by the "Build the D3 to D2 part" thread (coordinator split, 08:51Z). Forwarded for it:

- Order: either replay join rows in lake order between replayed posed events, or have each posed event record the
  pool size it read and refuse a mismatch. This note recommends the stamp: it is simpler and fails closed.
- Ledger: the Brain's taught-problem store (`Brain._g9_store`, read by `_g9_birth_records`, brain.py:5773), not the
  percept ledger built at brain.py:813.
- The restore lands together with a live writer, or it is dormant.
- Replay is O(joins) per boot. Owed: a structure checkpoint as a derived cache with a ledger watermark; the ledger
  stays the source.

On this thread's side (D point 3):

- Store a digest of the retired feed column (crc32), not the column. Otherwise the immortal ledger grows with N
  squared. `rebuild_joined_pool`'s check compares the digest instead.
- Joining at sleep allows one table compile per sleep for the whole batch.
- `_drive_reservoir` computes a full-pool fingerprint every wake tick (brain.py:2887). That is an O(N) per-tick cost
  for brain.py's owner, flagged here and not changed.

### Owner level

None new. The change from "on admission" in tasks.md:258 goes through this debate record. The first restart of the
live brain on a join build stays Luan's.
````

## C6. Join design: r3 DECIDED, r4, r5, r6

Source: `claude/project-thread-20muvq:docs/handoff/JOIN-CALLER-DESIGN-1205.md`, lines 237,323 (commit 59a8d09aa).

````text
## r3, 2026-12-05: DECIDED (reviewers C and D, two rounds, each argued the other's side)

Reviewer-level decision under Luan's standing debate rule of 2026-12-05 08:39Z (reported to Luan after). Joint text as
relayed by the coordinator at 08:57Z; it supersedes the recommendations above where they differ.

1. **Join point.** A fed unit joins at the first sleep review that keeps it. tasks.md:258 T117a's "on admission"
   gets a dated amendment citing this record.
2. **Leaving exists.** An append-only "leave" row applies a reversible mask. The join row journals the prior source
   of every re-pointed entry (about k values); a leave restores them, following the chain when later joins re-pointed
   the same entry. A red shows that join then leave restores the earlier pool fingerprint. N never shrinks until a
   separate compaction design. No ledger row is ever deleted. No join runs on a real brain before this exists.
3. **Transaction.** The join is applied first on a copy inside the sleep transaction and commits only if the solved
   predicate and the retention bound on earlier problems hold. Inside that transaction only, the readout is read with
   a zero weight for the new unit, by name; elsewhere the G9 re-cut's "refused until rebuilt" stands. At scale the copy
   shares weights and stages structure. The transaction copy is never flushed.
4. **Crash order.** Judgment row, then the join row written ahead, then the apply. Boot replays joins and leaves in
   lake order between posed events (F32 boot order: build, replay joins, restore, then fork).
5. **Encoder row.** The target is the unit's own trained input row (option c), on condition that the 52-to-64 map is
   a declared deterministic law and the row is journaled. If no such law exists at build time, the seed-law row is
   used and this note says plainly that a joined unit inherits only its id and sign.
6. **Build order.** First the missing wire: a persisted feed for `Brain.reservoir`, the live tick using it, with its
   restore. The join is staged behind a named, pre-registered dev-seed contrast (joined vs kept feed-only, plus a
   same-process re-read). If the join shows nothing, it is not built into the live path (P8).
7. **Scale.** A structure checkpoint as a derived cache with a ledger watermark; the join row stores a digest of the
   retired feed column; the per-tick full fingerprint is cached and recomputed only on a join or leave.
8. **Landing.** The live writer and the restart restore land together, so neither is dormant. The D3 thread
   (claude/project-thread-uuvpcs) owns the restore; sequencing goes through the coordinator.

Blockers named: the encoder question with PR 14; copy-form transport (`transported_encoder`) overwriting a joined row.

Losing positions, recorded: (a) join at admission; "a join can never be undone" (D, round 1); encoder option (c)
without the declared-law condition (C, round 1).

First run on the live brain stays Luan's own yes.

## r4, 2026-12-05 09:02Z: confirmations (reviewers C and D, relayed by the coordinator)

- Item 6's clause reads "posed reads using it": the actor-carried feed through `percept_fed` on F32's reset fork of
  THE reservoir. No wake-tick feed is invented. What is still missing is F32 landing and the posed-door pools
  retiring.
- Option (c) via the zero-pad law (`g5_readout_cells.pool_features` pads the 52-code to 64, "fixed, not tuned") is
  available, with three disclosures: the row's scale is matched to the pool's encoder rows by a fixed registered rule,
  never tuned; the unit computed latencies from ranks, and a padded weight row gives a linear drive, so the join carries
  an approximation of what it learned (the joined-vs-feed-only contrast decides whether that is enough); on the wake
  tick the row weights percept dimensions unrelated to the text code.
- Join-row format for PR 34's reader (C and D): a pool tag on every join and leave row; a digest covering the joined
  unit's sign and encoder row (`unit_crc`); leave rows refused by name by any reader that does not apply them; the
  optional "model" key stays reserved for Phase B (PR 33).

## r5, 2026-12-05 09:10Z: reviewer fixes on the leave infrastructure (C and D at 8df6b749, both CONFIRM the design)

Fixed, each with a red that fails on 8df6b749 and passes after:

1. The leave walk raised KeyError on a reachable history (C's and D's cases, a left unit that holds the entry
   through a later unit's DRAWN row, not its own join). The walk now stops at a left unit whose join map has no
   entry for the cell; the entry goes back to that silent unit.
2. A left unit could fire again through `percept_fed`'s external feed (the posed path). `KernelLsmPool.step` now masks
   the external drive of every left unit.
3. `rebuild_joined_pool` skipped untagged rows; an untagged join or leave row is now REFUSED by name.
4. "Restores the earlier pool" is defined by behaviour (N stays larger, so fingerprints cannot match): the born units'
   spike trains equal a never-joined twin's on the same input, and a left unit never fires.

Also folded (Phase B thread, PR 33): `unit_crc(sign, encoder_row, model=None)`. Absent and "lif" hash alike and as
before; another model name enters the digest. PR 31 writes no "model" key; it stays reserved.

Disclosed, not conditions:
- Each leave scans the whole ledger for its join row (a scale cost, like `known_unit`).
- A leave rests the membrane, the in-flight charge and the fired bit, not other kernel state fields (matters for
  Phase B's slow fields).
- A new joiner can still draw a left unit as a source; that entry delivers nothing, because the left unit never fires.
- "Reversible" means recoverable from the ledger: the join row keeps the unit's row and encoder row. No path reverses
  a leave yet.

Restack (coordinator, 09:08Z): the D3 thread moves its restore commits onto this branch's head and adds leave replay
in lake order, pool-tag filtering and reads by schema. The reservoir record field is `structure_watermark` (count of
this pool's join, leave and reservoir_encoder_swap rows applied at flush, in lake order).

## r6, 2026-12-05 09:12Z: option (c) row built; a named gap with P4d's wiring rules

- `feed_readout.inherited_encoder_row(unit, pool)` builds option (c): the unit's 52 input weights zero-padded to 64
  and scaled to the born encoder rows' mean L2 norm (`rescale_rows` to `mean_row_norm` over rows of units that did not
  join; fixed, never tuned). A unit with no input is REFUSED. Fixture red in tests/test_join_leave.py. It is a
  candidate value for the contrast's V-R, not wired into any live path.
- **Named gap (reviewer C, read of the G5 Part C draft, relayed 09:11Z): P4d says wiring follows rules (layer target,
  distance, shared partners), but `KernelLsmPool.draw_join` draws a uniform random row with a sign and no layer.** The
  join design as built and decided does not meet that owner decision. The draw is not changed here: changing it needs
  its own debated design. The coordinator reports the gap to Luan.
````

## C7. Joined versus kept feed-only: pre-registration draft r1, whole file

Source: `claude/project-thread-20muvq:docs/handoff/JOIN-CONTRAST-PREREG-DRAFT-1205.md`, lines 1,89 (commit 59a8d09aa).

````text
# Joined vs kept feed-only: pre-registration DRAFT r1 (T117a r3 point 6)

DRAFT, 2026-12-05, cloud thread "Build the join-fed unit live caller". Nothing is frozen and nothing has run. No
seed has been claimed. It goes to the reviewer debate (C and D) under Luan's standing rule of 2026-12-05 08:39Z.
It decides one thing: does a fed unit that JOINS THE reservoir (decided design, JOIN-CALLER-DESIGN-1205.md r3/r4)
do better than the same unit KEPT feed-only? If not, the join is not built into the live path (P8) and the seam is
deleted under dormancy_gate EXEMPT["feed_readout"]'s retire clause.

## 1. Why a join could matter (the hypothesis)

A fed unit drives the pool only through its feed column, and only on turns of the problem it was grown for (its
52-code drive). A joined unit is a pool unit: it receives every percept through its encoder row (option (c): its
own 52 input weights zero-padded to 64, scale matched by a fixed rule) and recurrent input, and sends k re-pointed
recurrent edges. So the join's claimed gain is **reuse**: a later problem learns faster or better on a pool that
holds joined units than on a pool where the same units stay feed-only. The cost to rule out is **retention** on
the problem the units were grown for.

## 2. Arms (paired: same seed, same grown population, same teaching stream)

- **FEED** (control, the engine without the join): the solved population keeps its m fed units as feed columns.
- **JOIN**: the same m units joined in unit_id order (`join_fed_unit`, pool tag `contrast`), each with the
  option (c) encoder row; the readout reads the new pool units with zero weight by name (r3 point 3).
- **JOIN-RAND** (the control that is not the method): m joins with seed-law encoder rows
  (`w_in(recording_seed, N + 1)[N]`) and random signs at the same E/I count. It separates "the pool got m more units"
  from "the pool got THESE units".

## 3. Population and problems

- Problem A (grown for): a G3 posed problem that a dev seed solves with grown fed units on F32's fork of the
  reservoir. Candidate: `ii.twin` (the canonical learner without its plasticity stack learns it in 97 epochs on dev
  seed 9000, PR 23 memory). OPEN VALUE V-A.
- Problem B (reuse): a second posed problem, taught after the join on the same pool, with no new growth. Candidate:
  `ii.xor` (same input family, different labelling). OPEN VALUE V-B.
- m: the units A's solve admitted (recorded, not chosen).

## 4. Measures

- **Primary (reuse)**: held-out accuracy on B after a fixed teaching budget E_B, JOIN minus FEED, paired by seed.
- **Guard (retention)**: held-out accuracy on A after B's teaching, JOIN minus FEED; non-inferiority margin
  OPEN VALUE V-M (recommended 0.02, the T4 margin line Luan set for one-grower).
- **Same-process re-read** (r3 point 6): right after the joins and before any B teaching, A's held-out accuracy is
  re-read in the same process; a drop beyond V-M is reported and stops that seed's JOIN arm (recorded as a miss).
- **Secondary**: JOIN minus JOIN-RAND on the primary (is it these units, or just more units?).

## 5. Decision rule

- Build the join into the live path only if the primary is superior (paired t over S seeds, bar from
  `infra/paired_statistic.T_BAR`, degenerate reads NOT MET, the G3 rule 9a) AND the retention guard is
  non-inferior AND JOIN beats JOIN-RAND on the primary.
- Otherwise: NOT MET; the join is not wired live; the seam's deletion is proposed (P8). Leave infrastructure stays
  only if another consumer needs it (none known).
- S = 8 seeds (G3's family size), OPEN VALUE V-S; a power check from the dev pilot sets it before freezing.

## 6. Reds (each must be reachable before the freeze)

- R1: a planted reuse effect is detected. Fixture: B's labels made a function of the joined units' input slots;
  JOIN must beat FEED.
- R2: a planted harm is caught. Fixture: joins whose re-pointed entries carry flipped weights; the retention guard
  must fail.
- R3: an identical-arms run (JOIN = FEED by construction, m = 0) reads NOT MET.
- R4: the same-process re-read fires on a planted corrupt join row (unit_crc broken -> REFUSED before the write).

## 7. Seeds, home, scale

- Dev seeds only, from the 9900-9999 build/dev block that `feed_readout._build_seed` accepts; the exact block is
  claimed on the coordinator's board before any run. No registered family is touched.
- One fresh home per (seed, arm) (G3 2.12a isolation); never the live lake; the transaction copy is never flushed.
- Runs in the cloud are fixture-sized; anything that needs Luan's machine (fingerprint pins) is listed, not run.

## 8. Open values (each needs a recommendation and the debate)

| id | value | recommendation |
|---|---|---|
| V-A | problem A | `ii.twin` |
| V-B | problem B | `ii.xor` |
| V-E | B's teaching budget E_B | the registered attempt (E = 400, stable-10 early end), actual epochs recorded |
| V-M | retention margin | 0.02 |
| V-S | seeds | 8, revised by the dev pilot's power check |
| V-R | the encoder-row scale rule | divide the padded 52-row by its norm and multiply by `mean_row_norm` of the born encoder (`recurrent_pool.rescale_rows`), fixed |
| V-W | readout width after a join | the Part D learner gains one input per joined unit at weight 0 (`growable.grow_rows`), by name |

## 9. Dependencies

- F32 landed (posed reads on THE reservoir's fork).
- A posed population that solves A with grown fed units on a dev seed (the G3 posed-path runner; ArmLearner works on
  the chat path, so this may need its own adapter: to be checked before the freeze).
- PR 14 thread's encoder-swap rule (4840fd05): joined rows kept across any swap; until its journal exists, any swap on
  Brain.reservoir is refused, so the contrast never swaps.
- Readout width growth (V-W) touches the Part D learner (readout code owned outside this thread): a one-function ask.
````

---

# Part D: the wiring rule and the grown cascade

## D1. G7: the attachment rule and what decision C means for the engine's other connections

Source: `origin/main:specs/022-unified-brain-arc/evidence/g7-organizing-unit.md`, lines 58,90 (commit 6380fd807).

````text
## 3. The attachment rule

A grown neuron is placed where error builds up, in a column-sized batch, and gets a position (x, y, depth), a layer
and a Dale sign; its region label is read off the map from its position, never assigned by a code package. The
connection probability to a candidate partner is layer target x distance kernel x shared-partner bonus. The starting
kernel is a Gaussian of about 85-114 µm locally, falling off about 4.6 per mm through grey matter (the brief's
literature values), refitted on H01 by T3 before any arm uses a distance kernel (the plan's order puts T3 before
G3's attachment arms; a hand-picked width is refused).

The label vocabulary is all sixteen `cortex/growth_program.py::REGION_COORDS` names, a session call under the owner's
2026-09-05 authorization (dated 2026-09-25, the panel fold; open for the owner together with re-ratifying the
2026-08-19 pin of the ten growable names): only the ten `GROWABLE` names are admitted, and the five `SCAFFOLD` names
(brainstem, insula, medulla, olfactory, pons), neuromodulation and any position the map cannot tell apart from their
territory are refused. The ten names alone could not make the scaffold refusal fire: a label drawn only from
`GROWABLE` is never in `SCAFFOLD`. At today's grain only the neuromere is load-bearing
(`cortex/placement.py::region_prior`), so the 'sp' neuromere (six growable names with insula and olfactory) and 'r1'
(cerebellum with neuromodulation) cannot yet be told apart from refused territory; until the map resolves positions
finer, `cortex/placement.py::place_grown`'s name-based SCAFFOLD refusal stays the working guard.

Whether a width fitted once from H01 may then stay fixed is a P1 question the owner has not ruled on
(`engine-structure-2026-09-25.md` section 5). Until then G4 keeps the fitted width running-baseline-relative (a refit
per campaign on the pinned H01 data would return the fitted-once value).

## 4. What C means for the engine's other connections

- **The feed (connection 2).** A grown neuron keeps its identity, position, label and problem lineage when it projects
  into the liquid reservoir through declared input synapses (G3's feed arm). The reservoir needs no position; the
  label travels with the neuron, so a fed population is attributable per column batch and per label.
- **The return path (connection 6).** Readout neurons project back into the brain by LABEL: into the labeled
  grown-neuron population that posed the problem, never into the action gate (P6). G5's "anatomical" relational
  reading becomes which layers and labels the projection reaches, ablated separately from the categorical reading.
- **Recall and sleep.** A saved problem's neurons are saved with their labels (G6(d)); recall across a restart reads
  them from the lake like any other record (P4b).
````

## D2. The attachment rule as code: module docstring

Source: `origin/main:src/snn_data_lake/growth/wiring_prior.py`, lines 1,13 (commit 6380fd807).

````text
"""The anatomical attachment rule (G4 / T112, g4-wiring-prior.md 3.2): the interface G3 and G7 consume.

p(attach u -> v) = layer_target(u, v) x kernel(tangential distance) x (1 + beta x shared partners), u
presynaptic, v postsynaptic. layer_target reads `cortical_microcircuit.CONN_PROB[target][source]` (its
first reader, P3); the kernel is a PART B record's (tangential frame) mixture shape, normalised to 1 at
d = 0 so the layer target carries the amplitude; beta comes from the record (Part B2) and defaults to 0.

No per-unit field is stored: units are `placement.place_labeled` label dicts, partners a caller-owned
{unit_id: set of ids}. Distance is within ONE map cell (equal (ap, dv)); across cells p = 0. Depth never
enters the kernel (D1). Refused, never defaulted: T3's 3-D soma-distance record (wrong frame), a record
not from Part B, and layers CONN_PROB has no population for (L1, white matter), whose disposition is
owed to Part C's amendment. No hand width exists here: a record is required.
"""
````

## D3. G4 T3 record, head

Source: `origin/main:specs/022-unified-brain-arc/evidence/g4-wiring-prior.md`, lines 663,667 (commit 6380fd807).

````text
## RECORD 2026-10-07 -- T3 campaign (P2): planted stage holds, H01 reads RED-exp, K = mixture

Head at run: `447aad42` (worktree `claude/g4`, clean); record commit `tools/g4_t3_campaign.json` = `cbd8ce14`. Artifact sha256
`a1d0491a...0549` verified before both runs. Both runs build no Brain; `brain_lake.bin` 3318607701 bytes, mtime 2026-09-27 01:19:19,
unchanged before and after each. Written after the run; no frozen passage is edited.
````

## D4. G4 Part B closing record (REFUSED), whole file

Source: `claude/project-thread-20muvq:specs/022-unified-brain-arc/evidence/g4-partb/RECORD-partb-closing-1205.md`, lines 1,48 (commit 59a8d09aa).

````text
# CLOSING RECORD -- G4 Part B ends REFUSED (2026-12-05 22:28Z; A+B confirmed, PR 36 a87b8160)

**Reading: REFUSED. This is a blind instrument, not a null (P8 item 4). Nothing is said about H01's wiring.**
This record gives no density, width or pathway figure for H01. Seeds 10350-10357 stay unread and unspent.

Instrument facts (the only claims this record makes):
1. The single-centre tangential frame failed its frame check (soma violation fraction 0.197 against the 5 % bar;
   RECORD-partb-first-look-1205.md).
2. F2 (local laminar-depth frame) failed its frame check (cross-fitted 0.364; f2-validity-1205.json). The
   smooth-frame model's own noise floor on H01's band labels is 0.094, above the 5 % bar. So the bar is out of reach
   for the whole smooth-frame family on these labels: a finding about the bar, not a pass for any frame.
3. Under F3 (3-D Euclidean distance), pathway widths are structurally invisible on H01's geometry. The planted
   pathway cells join bands about 790 um apart, and no Euclidean pair between them is under 250 um.
4. F3 recovers a global kernel width on PLANTED worlds. That is a planted-world recovery, not an H01 figure.
5. F3's region block 0 failures (2 of 8 seeds per failing row) are unexplained. Any fix is a new design on fresh
   seeds; 10900-10947 are exposed.

Consequence, decided by A+B under the owner's standing delegation (reported after, not asked): the provisional
percept placement's dated line is renewed once to 2027-01-31, with this record as the reason. Its trigger is "a
density source is adopted (a cited constant or a new design)". Positions keep their provisional mark and have no
reader. After the date, placing new percept units is refused, never silent: AdmissionRefused means new percept units
are not grown at all on this build (a growth stop, fail closed), not merely left unplaced (A+B, 22:34Z). Existing
units are untouched. Next
**Update 22:38Z: the trigger FIRED.** A+B adopted a density source (C1, 1.1e5 per mm^2, assumed, not measured;
docs/handoff/g4-density-source-research-DRAFT-1205.md section "ADOPTION"). The growth stop described above therefore
never applies; what stays provisional is the site and centre and the no-reader lock. The paragraph is kept as the
decision as it stood at 22:34Z.

Next (as decided at 22:28Z) came a research round for a published human cortex neuron density with sources, for A+B's debate; any adopted
value is tagged "assumed, not measured". A new measurement design is not pursued. Design-constant spacing is the
fallback. Still the owner's own yes: anything that makes the live brain read the density, and any first live
admission that writes positions into the real lake.

**Dated line, 2026-12-05 23:20Z (A+B, merge of PR 36 1c1a0ef5 into PR 23; plan (a)).** The one code reader of grown
units' x/y by distance is `grown_cascade.link_distance_um` (its one caller `check_wiring`, delay =
floor(distance / um_per_step)). That file lives on PR 45 (claude/grown-cascade-design-1205) ONLY: grown_cascade.py
is NOT in PR 23's tree; PR 45 stacks on PR 23 and has not been merged into it (an earlier relay that said "merged"
was wrong). The reader fails closed: `check_wiring` refuses any link unless both ends' placement_source is in
`MEASURED_PLACEMENT_SOURCES`, which is empty, and neither DENSITY_ASSUMED_SOURCE nor PLACEMENT_SOURCE is in it.
- Adding ANY source to MEASURED_PLACEMENT_SOURCES is a change reviewed by both reviewers, and for a live home also
  Luan's own yes. The source must state its density AND its um_per_step from the same measurement, because delays
  depend on both.
- An ASSUMED density (such as the adopted 1.1e5 per mm^2) may never enter that set. Links on assumed positions would
  be a new design row under its own named set, and that row must state that distances scale by 0.495 and delays
  roughly halve at 1.1e5 against 2.7e4.
- The two reds live on PR 45, built by its owner: (1) DENSITY_ASSUMED_SOURCE and PLACEMENT_SOURCE are not in
  MEASURED_PLACEMENT_SOURCES; (2) check_wiring refuses a link between two units placed under the adopted source and
  writes nothing. Owed in BATTERY-OWED-PR23; PR 45 may not merge into anything headed for main until both are green.
````

## D5. G4 Part D: the wiring site W1

Source: `claude/project-thread-20muvq:specs/022-unified-brain-arc/evidence/g4-part-d-amendment-DRAFT-1205.md`, lines 25,38 (commit 59a8d09aa).

````text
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
````

## D6. G4 Part D r2: W1 is an instrument arm; the scale note

Source: `claude/project-thread-20muvq:specs/022-unified-brain-arc/evidence/g4-part-d-amendment-DRAFT-1205.md`, lines 157,173 (commit 59a8d09aa).

````text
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
````

## D7. G4 Part D: PC-R FAIL, the dated line, the dilution sweep

Source: `claude/project-thread-20muvq:specs/022-unified-brain-arc/evidence/g4-part-d-amendment-DRAFT-1205.md`, lines 331,399 (commit 59a8d09aa).

````text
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
````

## D8. Grown cascade: decision record (option A), rules, cost, build folds

Source: `origin/claude/grown-cascade-design-1205:specs/022-unified-brain-arc/evidence/GROWN-CASCADE-DESIGN-1205.md`, lines 104,183 (commit 05536455c).

````text
## 7. DECISION RECORD (plan reviewers A + B, two rounds, relayed 2026-12-05 09:36Z): option A, with conditions

*Corrected 2026-12-05 10:10Z: this heading first said "reviewers C + D" (a relay mix-up). The design was argued by
A and B; C and D reviewed the BUILD (PR 45) and their folds are recorded at the end of this section.*

Decided under Luan's standing rule of 08:39Z / 08:47Z (research + two-reviewer debate, approved as recommended).
Built on draft branch `claude/grown-cascade-design-1205` (stacked on PR 23), fixtures and dev seeds only.

1. **Columns are nodes.** A column is ONE node in the order and is evaluated step by step inside (`column_latencies`,
   unchanged). Links run between nodes and are acyclic. A column's members share one depth.
2. **Kept sources only.** A link may name only a unit that its sleep review has KEPT and that is active. A candidate
   still awaiting its sleep verdict can never be a source.
3. **Admission order.** Links are drawn first. Their weights are FITTED at admission under the sign rule (a link's
   sign is its source's sign), on taught data only, the same way in every arm of a wiring contrast, then frozen.
   The threshold crossing is fitted with afferent input included. The verdict and admission guards run on the linked
   unit.
4. **Where links live.** In the one-grower birth rows (PR 23), inside their digest. The evaluator reads a unit's links
   through one accessor. Field names are shared with the return port: `source, sign, weight, delay`.
5. **Evaluate only what is asked.** Only the requested units and their ancestors are evaluated, level by level, from
   a depth stored at admission. A red checks stored depth == recomputed depth. Cost is restated below and measured
   on that path (red 8).
6. **Window, delay and placement.** A link whose delay or depth cannot land inside the target's window is refused at
   admission. Delay is an integer >= 0 from a stated rule on the wiring record, never hand-set. No linked unit is
   admitted on map positions still marked provisional.
7. **Silencing (ABSOLUTE).** Silencing a unit that any active unit links to is refused (red), with a per-unit reader
   count. A subtree can be retired leaf first. The percept commit and the signed prune must apply the same rule
   (owners named to the coordinator). From the first run, report the share of active units with at least one reader
   and the count of silencings refused. The named relaxation (silencing allowed after a journaled retention read
   covering every saved problem with a descendant of the unit among its solved units, at the save-time margin,
   refused if it cannot be computed) enters only by its own dated amendment, and its first live use is Luan's.
8. **Not in this build.** No link learning. No planted sources. Journal fetch by unit id is owed on PRs 20/22.

**Stated rules (builder's, under the conditions above).**
- Delay rule: `delay = floor(distance_um / um_per_step)`. Each link carries its receipt (`distance_um`, `um_per_step`),
  and the check recomputes the delay and refuses a mismatch. The growth loop checks `distance_um` against the two
  units' birth-row positions (`math.dist`). `um_per_step` is a value on the wiring record, with no default here: no
  measured conduction value exists in the repo yet.
- Depth and window limit. A root spikes at step >= 1. A spike at t acts from t + delay + 1 (psp(0) = 0). So the
  earliest step at which the deepest chain into a unit can act is `chain(u) = max over links (chain(src) + delay + 1)`,
  with roots at 1. A link is refused when `chain(src) + delay + 1 > window(target)`. With delay 0 the depth limit is
  therefore `depth <= window - 1` (11 for the registered window of 12).
- Cost. Evaluating a set R of requested units touches R and its ancestors only. With at most k links per unit, the
  reach is bounded by `|R| x (k^(D+1) - 1) / (k - 1)` (at most `|R| x (D + 1) x k^D`), D = the deepest stored depth
  in R, independent of the population size N. Per touched unit the cost is O(W x (52 + k)). The full-segment calls
  (`latencies`, `segment_psp`) touch all N once (level by level, every unit at most once), so they stay
  O(N x W x (52 + k)). Red 8 measures both paths.
- Kept. Today no row kind in the lake says "kept by its sleep review" for a grown unit, so the growth loop takes a
  `kept` reader from its caller and refuses a linked batch without one. Binding it to the sleep verdict is owed with
  the join-at-first-survival wiring (PR 31) and T6. Restore does not re-check "kept" (it is a fact at admission).
- Threshold. Today's sources use the registered constant threshold 1.0 and train `w_in`. "Fitted with afferent input
  included" is read as: the fit's crossing step (t_ref) is computed on the drive WITH the links' arrivals; the
  threshold value itself is not newly fitted. Disclosed; a fitted threshold would be a new rule.

**Losing positions (kept for the record).**
- B, a journaled link table with cycles: unbounded cost, and no pre-registered need for recurrence.
- C, return-port sources: the port is per context, on a path being retired.
- A retention-read exception to the silencing rule in the first build (A's round 2 position): enters only by its
  own dated amendment.
- Links with unfitted (drawn) weights.

**Still Luan's, in one later ask.** The first live admission of a linked unit; the first live restart on this build;
the one-way door (older builds refuse rows carrying `pre`). Recurrence or learned links is a new plan.

**Red 8 measured (cloud box, fixture population, best of 3; `grown-cascade-cost-1205.json`).** Full-segment cascade
per stimulus: N = 1,000: 0.079 s (k = 0), 0.084 s (k = 4, ratio 1.06, bound 1.15), 0.078 s (k = 8, 1.00, bound 1.31).
N = 10,000: 0.79 s, 0.84 s (1.06), 0.80 s (1.00). No regression. Time scales with N (10x), as stated. The requested
path for the deepest unit (depth 11) touched 37 / 95 units at N = 1,000 and 56 / 156 at N = 10,000 (k = 4 / 8), far
under the k^depth bound because sources are shared. Disclosed: in the fixture, links stop at depth 11 (the window
limit) and k = 8's flat ratio means the frozen 52-synapse drive dominates; the cost of links is not yet the ceiling.

**Build review folds (reviewers C and D, first read of PR 45 at 81e29047, 2026-12-05).**
- Chain stored. `GrownUnit.chain` is written at admission beside `depth` (0 without links) and checked equal to the
  value recomputed from the sources' STORED chains, so admission and replay cost O(k) per unit, never a walk over
  paths (k^depth = 8^11 at the registered limits). Red: admission at depth 11, k = 8 reads at most 4k sources.
- Placement fails closed. A linked unit and each of its sources must carry a `placement_source` registered in
  `MEASURED_PLACEMENT_SOURCES`; the set is EMPTY until G4 Part B records a density (added by dated amendment). So no
  linked unit can be admitted through the growth loop today.
- One `um_per_step`. The growth loop takes the wiring record's single value (`GrowthLoop(um_per_step=)`); a link with
  any other value is refused, so no delay can be hand-set through the receipt.
- Declared distance law. `hypot(dx_um, dy_um)` over the position's x_um / y_um, same region only; a cross-region link
````

---

# Part E: births

## E1. Reviewer A's signed read of the pool-births row, whole file

Source: `claude/project-thread-20muvq:specs/022-unified-brain-arc/evidence/A-sign-pool-births-counted-1209.md`, lines 1,19 (commit 59a8d09aa).

````text
# Reviewer A sign: G3 learnability POOL-births counted read (2026-12-09)

Read from: the coordinator's relay of 04:36Z Dec 9 (commit 9cb369c7f, driver 98be0f543, amendment e9dfbef66).
The branch is on Luan's machine and was not reachable from this reviewer's container, so the per-seed files were
NOT recomputed. Arithmetic checked: 23 discordant pairs all POOL-only, exact one-sided McNemar p = 0.5^23 = 1.19e-7.

VERDICT: PASS (rule B, p <= 0.025, one look, 72/72 jobs, 0 VOID/INVALID/faults), scoped as below.

Signed sentence: On 24 fresh seeds of one fixture (i.S1C0, cold-key teaching, no nights in the teach phase, dev
brain seed 0), growing new neurons from random-feedback births with a random pick let the brain's own reader learn
and hold the problem on 23 of 24 seeds, against 0 of 24 for today's per-text witness target (exact one-sided
McNemar p = 1.2e-7). Not shown: that these births beat a single random birth (SHAM, report-only, also 23/24);
any other fixture or scale; live use.

Harm: an admitted POOL birth lowered another pair's separation on 9 of 24 seeds (>= 3), so by the pre-registered
comeback rule the adopted form carries the pair filter. The filtered form's own solve rate was not counted here.

Consequences: TEXT (the per-text witness target) loses the P2 comparison and retires as the default draw; the
counted run's platform key must be stated in the record.
````

## E2. Filtered births design: amendment r2 (cut B, rule B, n = 24)

Source: `claude/project-thread-20muvq:specs/022-unified-brain-arc/evidence/g3-filtered-births-DESIGN-1208.md`, lines 81,119 (commit 59a8d09aa).

````text
## Amendment r2, 2026-12-08 19:41Z (pre-data; A and B CONFIRMED 19:41Z): cut B, rule B, n = 24

Dated, before any counted seed. Reason: the dev gate (look doc, "Filtered births dev gate") showed the gain
comes from the k = 4 births, not the filter: FILTERED 3/3 and POOL 3/3 solved against cold TEXT 0/3, with 0
discordant FILTERED-POOL pairs. FILTERED vs POOL is unsizable from dev (n = 3, 0 discordant): a scale
statement, not a null.

- **Primary (adoption):** POOL vs TEXT on SOLVED-LEARNED under cold teach, cap 400, no nights in teach. If POOL
  wins, the record reads "random-feedback births beat today's per-text witness target".
- **FILTERED is no longer an arm.** The filter's clause 1, clause 2 and spill are logged report-only beside each
  POOL admit (the staged read already runs per birth). Single-draw SHAM stays report-only beside POOL (cold
  2/3); if it equals POOL, the simpler single draw is adopted by a later amendment.
- **Harm endpoint (A), report-only, not sized:** per seed, whether any POOL admit drops a pair below its no-unit
  |dphi|. **Filter comeback rule (A, chosen):** if that happens on >= 3 of 24 seeds, the adopted form carries the
  filter (the dormant code, about 0.07 s per candidate). It is a pre-stated safety trigger, not a measured gain;
  if carried, it keeps that label until a later row measures it (B).
- **Decision rule (B), one look:** exact one-sided binomial (McNemar) on discordant pairs, POOL wins iff
  P(X >= fav | d, 1/2) <= 0.025. This leaves INTENTS-1207's ">= 6 of 8" bar, because that bar's "none against"
  form loses most of its power at any nonzero TEXT rate (g3-filtered-births-power-sim-1208.py: 0.53 at
  p_text 0.05, p_arm 0.45, n = 20).
- **n = 24 fresh seeds per arm, which is both the size and the cap (B)**, sized at p_text = 0.05 (cold TEXT 0/11 bounds its rate only below about 0.24)
  and p_arm = 0.45: power 0.87. Fallback, decided and written before any claim, only if 24 fresh seeds can't be
  had: rule A (p <= 0.05 plus >= 6 favouring) at n = 20, power 0.83 at the same anchor.
- **Power table** (g3-pool-births-power-sim-rules-1208.py, 20k runs, INDEPENDENT SEEDS, OPTIMISTIC):

| n | rule B, p_text .05 (p_arm .45 / .6) | rule B, p_text .125 | rule A, p_text .05 |
|---|---|---|---|
| 20 | 0.76 / 0.96 | 0.47 / 0.82 | 0.83 / 0.98 |
| 24 | 0.87 / 0.99 | 0.58 / 0.91 | 0.92 / 1.00 |

  **Stated risk (B):** at p_text 0.125, n = 24, rule B's power is 0.58 (p_arm 0.45) / 0.91 (p_arm 0.6),
  independent seeds, optimistic.
  Null false-win at n = 20 (p = 0.1 / 0.3 / 0.5): rule B 0.2% / 0.9% / 1.1%; rule A 0.2% / 1.8% / 2.1%.
- **Held silence:** the scoped door read is the guard; the unscoped bound must not gate (it refused every birth,
  silent ones included; 184f75957). **Owed before any live use, not before this run:** the breadth-vs-held-
  silence scale signal is unmeasured; it needs a report-only fixture where several solved actors' held texts
  overlap P's.
- The episode-level row stays parked (its trigger did not fire: 1 of 4 FILTERED draws grew nothing).
- Seeds: 24 fresh, claimed through the coordinator. First live use is Luan's.
````
