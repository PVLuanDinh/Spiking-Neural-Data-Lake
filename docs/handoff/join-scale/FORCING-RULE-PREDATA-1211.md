# Forcing-rule line: pre-data r1 (Dec 11)

r0 shape confirmed by C+D 06:34Z; their joint changes are folded here (marked C, D or C+D). r1
replaces r0. FREEZE ACK by C+D 06:35Z at d5d7cdce (C confirms the tie-break as worded), with D's
two stricter items folded after (multi gating, law count; C's ack covers them).

Named by the signed attribution result (drift-attribution/RESULT-1211.md, 7f87ba0a; C+D signed
06:32Z): the coin-off drift is forcing, at every mark. This line drafts the candidate rules, how they
are read, and the gate a chosen one must pass. **Nothing is built or changed before C+D sign this
text.** JOIN_GROWTH_LIMIT stays 1,024, joins stay off the live brain, the coin stays held, and every
live join is Luan's yes.

## 0. Fixed constraints (C+D 06:32Z)

- **Dale stays.** Every unit keeps its one write-once sign; every entry from a signed pre carries that
  pre's sign. UNSIGNED was a diagnostic and is never a candidate.
- The 8 E : 1 I joiner mix (COL, dose_sign) is G3's rule and out of scope. A higher I share among
  joiners is listed in section 6 as needing a G3 amendment; it is not an arm here unless C and D agree
  otherwise on this draft.
- A chosen rule lands as a **dated amendment signed by C+D and reported to Luan**, not as a PR 31 code
  change alone (section 5).

## 1. The born law's inhibition balance, from the code

- Born rows: `_lsm_draw` (reservoir/recurrent_pool.py:326-334) draws, per unit, k = 8 pairs
  (randrange(n), uniform(-w, w)), w = 0.25 (TUNED). Born units are unsigned
  (`self._signs = None`, recurrent_pool.py:786).
- So the born law balances by **entry sign, not unit sign**: every entry is + or - with probability
  1/2, E[w] = 0, E|w| = w/2. Measured (attribution 3a): born net signed w per row median 0.016,
  positive share 0.50, sum |w| 1.006.
- Joiner rows today (Amendment 1, draw_join): pre ~ randrange(N + 1), u ~ uniform(-w, w); an entry
  from a born (unsigned) pre keeps u; an entry from a signed pre takes s_pre * |u|. With joiner pres
  8 of 9 E, a signed-pre entry has E[w] = (p_E - p_I) w/2 = (7/9) w/2 > 0. Measured: joiner net w
  0.43-0.67, rising with N as more pres are joiners.

**Target of both candidates:** the expected signed input from a joiner row's signed-pre entries is
zero, as it is for born rows, while each entry keeps its pre's sign.

## 2. Candidates (arms), each against BASE

Both are drawn from the same join stream as BASE wherever the law leaves a draw unchanged.

**MAG (magnitude balance; D's (b)).** Pres drawn as today. An entry from a
signed pre takes s_pre * c_s * |u|, with c_s fixed from the pool's signed units at the time of the
join (p_E, p_I = shares of E and I among the signed units 256..N, self included):

- c_E = 1 / (2 p_E), c_I = 1 / (2 p_I). Then E[w | signed pre] = 0 and E|w| over signed-pre entries
  stays w/2 (the row scale is kept; ROW-MATCHED showed scale explains nothing, so this keeps it out).
- At the 8:1 mix: c_E = 0.5625, c_I = 4.5. I-pre entries then reach 4.5 w = 1.125 > the weight bound
  w. **MAG needs the bound amended** for I-pre entries (|w| <= c_I w), and the kernel's fixed-point
  range checked for it (a red).
- Before the first I joiner exists (joins 256-263), p_I = 0 and no balance is possible: those joins
  keep today's law, are counted by name (`mag_unbalanced`), and reported.
- MAG keeps E|w| but raises the second moment: E[c_s^2] = p_E c_E^2 + p_I c_I^2 = 2.53 at 8:1, so
  E[w^2] over signed-pre entries rises about 2.5x, which could raise p90 on its own (C+D).
- MAG-E (E entries unchanged, c_I = p_E / p_I) is dropped from r1: it raises scale and second moment
  both.

**MAG-RMS (C).** As MAG, with c_E = sqrt(p_I / p_E), c_I = sqrt(p_E / p_I) (0.354 and 2.83 at 8:1).
Mean zero (p_E c_E = p_I c_I) and E[c_s^2] = 1, so E[w^2] over signed-pre entries is kept; E|w|
falls to about 0.63x. I-pre entries reach 2.83 w = 0.71 > w: the same bound amendment as MAG. Joins
before the first I joiner are counted (`mag_unbalanced`) as for MAG.

**PRES (balanced pre draw; D's (a)).** |u| and the forcing as today. The pre draw changes: draw
p = randrange(N + 1) as today; if p is a signed unit, replace it by a fresh draw from a coin-chosen
sign class: E or I with probability 1/2 each, then a uniform unit of that class (self allowed only as
today's p would allow it). So among signed-pre entries E and I are equally likely and E[w | signed
pre] = 0, matching the born rows' 1/2 entry-sign balance, with every |w| inside the bound.

- Cost to report: an I joiner is drawn as a pre about 8x as often as an E joiner, so I out-degree
  rises about 8x (reported: out-degree quantiles by sign).
- Before the first I joiner exists, the coin's I side has no unit: those draws keep today's pre,
  counted by name (`pres_unbalanced`).
- PRES changes how pres are drawn, so it touches **G3 amendment (d)** (PR 23 c393a312) as well as
  Amendment 1.

## 3. Stage 1: attribution read of the candidates (dev seeds, report-only)

The same design and driver as the signed attribution diagnostic (DRIFT-ATTRIBUTION-PREDATA-1211.md
r1, attr_*), with arms **BASE, MAG, MAG-RMS, PRES**:

- Per mark (1,024 / 2,048 / 4,096): G(arm) = seed-median overall gap, gain 1.0 rank1; share removed
  = 1 - G(arm) / G(BASE); depth table; multi at gains where born p90 < 0.95 on every seed; row
  description (net signed w, sum |w|, positive share, signed-pre entries) plus, **for every arm**, the
  per-entry second moment E[w^2] and the row variance, born vs joiner (C+D); law_met and dale_met per
  arm; for MAG and MAG-RMS, entries past w and the largest |w|.
- **PRES cost (D):** out-degree quantiles by sign and the max I out-degree; the I joiners' rate
  quantiles (gain 1.0 rank1); the share of all joiner input entries that come from the top 1% of I
  joiners by out-degree.
- **Fixed-point red before any MAG or MAG-RMS value is read (D):** weights above w (up to c_I w)
  round-trip exactly through the compiled kernel table (decode(encode(w)) == the quantized w the
  kernel uses at the lineage's frac_bits) and never saturate the accumulator range on the largest
  stage-1 pool; a fail VOIDs both MAG arms.
- **Choice rule (fixed now):** a candidate is eligible if it removes >= 2/3 of G(BASE) at every mark
  and keeps dale_met and law_met true on every seed and mark. Among eligible arms, take the one with
  the largest share removed at 4,096. **Tie-break (C+D merged proposal; FLAGGED for C+D to confirm):**
  if several eligible arms are within 0.05 of that largest share, prefer the one that keeps E[w^2]
  (joiner signed-pre E[w^2] within 10% of born), then the one that changes fewer laws, then MAG-RMS.
  **Law count per arm (D, fixed now):** PRES = 1 (G3 amendment (d)); MAG = 2 and MAG-RMS = 2
  (Amendment 1's weight law + the weight bound). If none is
  eligible, nothing goes to stage 2; the result goes back to C+D.
- **If PRES is chosen (C):** G3's owner signs the amendment (d) change before stage 2 runs.
- Anchor: BASE on 48487 reproduces the signed gaps within 1e-9, else VOID (as before).
- 8 fresh dev seeds; about 1 minute per arm per seed.

## 4. Stage 2: the gate, on fresh seeds, for the chosen rule only

The drift read as signed (DRIFT-READ-LINE-1211.md r1), unchanged except for the named law and
the multi stream:

- Gate: joiner p90 <= born p90 + 0.05 in every (seed, mark, stream) cell, overall and in every depth
  band (fixed reader: bands under 20 joiners merge, deepest thin band first).
- Streams gated: rank1 at gain 1.0 (as signed, slack 0.05) and **multi at gain 0.1** (born p90 median
  0.40 on the attribution seeds; fixed now). **Multi slack: 0.025 absolute (15 of 600 ticks)**, chosen
  over the relative form (1.35 x born p90, about +0.14 here, which BASE's +0.045-0.06 would pass, so
  the cell could not fail).
- **Every multi gain-0.1 cell where born p90 < 0.95 on every seed is gated, whether or not BASE fails
  it (D, 06:35Z)**, so a candidate cannot bring a new harm where BASE passed (MAG's spread, for one).
  The candidate must pass every gated cell, including cells BASE passes. If born p90 >= 0.95 on any
  seed at a mark, that mark's multi cells are reported as unreadable, not gated.
- **Instrument check (C; applied to both streams, D):** BASE runs on the stage-2 seeds too and must
  FAIL at one mark or more on rank1, and at one mark or more on the multi gain-0.1 stream; if either
  stream's BASE fails at no mark, the read is VOID (those seeds could not show the drift there).
- Plant: the x3 plant (joiner rows x3 within sign, applied on top of the chosen law) must read FAIL at
  1,024 on **both** gated streams, else the read is VOID.
- lift_to = the largest mark such that every mark up to it passes (max 4,096); "no lift (stays
  1,024)" if 1,024 fails.
- **Born rows and born rates unchanged:** born pre/w byte-equal to make_reservoir(seed)'s, and born
  rates equal to the BASE run's on the same seed and stream (coin off, joiners feed no born unit), a
  red per seed; any difference VOIDs the seed.
- 8 fresh gated seeds + 1 plant seed. A pass is a precondition only.

## 5. Laws amended and reds (if a rule passes)

- **Amendment 1's weight law** (draw_join: "an entry whose pre is a signed unit (self included)
  weighted s_pre * |u|"): MAG adds the c_s factor and the bound change; PRES leaves it.
- **G3 amendment (d)** (pres drawing): PRES only.
- The coin law (JOIN-COIN-RESCALE-AMENDMENT-1211.md) is untouched: the coin is held, and any coin use
  later re-checks its matched-entry count under the new weights.
- Written as a dated amendment, signed by C+D, reported to Luan. Code only after the sign:
  the law in draw_join behind a named rule id in the join row (replayed by apply_join, so a restart
  rebuilds the same pool, P4b); reds: law_met, dale_met, the replay red, the bound/fixed-point red
  (MAG), the out-degree report (PRES), and the expected-zero balance red on a large fixture.
- JOIN_GROWTH_LIMIT moves only after the stage 2 pass and C+D's sign, and only for coin-off joins.

## 6. Out of scope here (listed only)

- A higher I share among joiners (D's suggestion): COL/G3's rule; needs a G3 amendment, not an arm,
  unless C and D agree otherwise on this draft.
- Making born units signed: changes the born law and every pool on the real lake; not considered.
