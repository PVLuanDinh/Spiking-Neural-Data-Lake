# Forcing rule: two conditional amendments and the stage 2 line (Dec 11)

**SIGNED by C+D 06:49Z at 6217c54f** (both re-derived A1/A2 by hand), with folds below marked 06:49Z.
**Section B SIGNED by G3's owner 06:49Z** (read at 6217c54f against PR 23 f9492207b), with its changes
folded (marked G3). Since G3's owner signed before the stage 2 read, PRES is eligible under the
both-pass rule.

Dated 2026-12-11. Basis: FORCING-RULE-PREDATA-1211.md r1 (frozen 06:35Z) and its stage 1 result
(forcing-stage1/RESULT-1211.md, 575bf500; C+D signed 06:44Z). Settled on the two-arm line that C and D
both signed on substance (D 06:44:25Z, C 06:44:36Z; coordinator's final 06:44:51Z).

**Both amendments are conditional.** C+D sign both before any stage 2 seed is run. Only the one that
stage 2 chooses takes effect, by a dated line here that names the result; it is reported to Luan. The
other stays unsigned-in-effect and is kept as a record. Nothing here changes live code before then:
joins stay off the live brain, the coin stays held, JOIN_GROWTH_LIMIT stays 1,024 until a stage 2
pass and C+D's sign, and each live join is Luan's yes.

## A. MAG_RMS (amends Amendment 1's weight law and the join weight bound; 2 laws)

**A1. Weight law.** Today: joiner j's row draws k pairs (pre = randrange(j + 1), u = uniform(-w, w));
an entry whose pre is unsigned (born) keeps u; an entry whose pre is signed (a joiner, self included)
takes s_pre * |u|. Amended (rule id `MAG_RMS`): the same draws; a signed-pre entry takes
**s_pre * c_s * |u|**, with p_E, p_I = the shares of E and I among the signed units 256..j (self
included) at the join, c_E = sqrt(p_I / p_E), c_I = sqrt(p_E / p_I). Mean zero (p_E c_E = p_I c_I)
and second moment kept (p_E c_E^2 + p_I c_I^2 = 1), as for born rows (unsigned, uniform(-w, w)).
Unsigned-pre entries unchanged; Dale kept. Before the first I joiner (p_I = 0; joins 256-263 under
COL) the join keeps today's law, counted by name (`mag_unbalanced`).

**A2 enforced in code (C, 06:49Z).** A MAG_RMS join whose entry would exceed 4w (I pre) or w (any
other pre) is refused by name before it is journaled ("REFUSED: MAG_RMS bound"), so a change to COL's
mix fails loudly. Red: a mix with no I joiner after the first, to mark 400, is refused.

**A2. Bound (derived).** Under COL's batching (dose_sign: unit j is I iff (j - 256) mod 9 = 8), the
first n signed units hold m = floor(n / 9) I units. With m >= 1, p_E / p_I = (n - m) / m is largest at
n = 9m + 8, giving 8 + 8/m, largest at m = 1: **16, so max c_I = 4**. p_I / p_E is largest at n = 9m:
1/8, so **max c_E = 1/sqrt(8) = 0.354**. So at any N: **|w| <= 4w (1.0 at w = 0.25) for an I-pre entry,
|w| <= w for every other entry.** Checked by enumeration to n = 10^6 against dose_sign. Covers the
measured stage 1 maximum 0.79 (3.16 w). Holds only under COL's 8:1 batching; another sign rule needs
its own bound.

## B. PRES (amends draw_join's row law, the pre draw; 1 law; G3's owner signed)

**B1. Pre law.** Today: pre = randrange(j + 1). Amended (rule id `PRES`): the same k (pre, u) draws
first; then, for each entry whose drawn pre is signed, two more draws from the same join stream: a
fair coin for the class (E or I), then a uniform unit of that class among the signed units 256..j
(self included). The entry takes the new pre and s_new * |u|. Born pres and all u unchanged; Dale
kept. A class with no unit yet (no I before join 264) keeps the drawn pre, counted (`pres_unbalanced`):
**joins before the first I joiner keep today's law under PRES too** (C, 06:49Z). PRES redraws
self-entries too (self is a signed pre), so it removes most joiner autapses; the joiner autapse count
per arm is reported (report-only).

**B2. Bound.** Weights are s_pre * |u| with |u| <= w: **|w| <= w at any N** (no bound change).

**B3. Law and owner (G3's correction).** G3 amendment (d) (g3-growth-loop.md:1393) is the posed-path
projection law, not the joiner pre draw. PRES amends **draw_join's row law**, "pre = randrange(j + 1)"
with s_pre * |u| (recurrent_pool.py draw_join, the join contrast B1 law with AMENDMENT 1). The law
count is unchanged: PRES = 1. G3's owner signed B for stage 2 eligibility, with two conditions:

- **G3 consumer condition:** before any G3 feed seed runs on a PRES pool, the printed
  expected-kept-entries figure is recomputed on that pool (the ~8 per sign at 256 was measured on
  BASE).
- **Replay:** the rule id is in the join row; apply_join stays non-drawing; a row with no rule id reads
  as BASE. Red (with the live build): a PRES row replays byte-equal through apply_join, and a
  BASE-era journal boots unchanged.

## C. Stage 2 (as frozen in r1, both candidates)

- Fresh seeds: 8 gated + 1 plant. Arms on every seed: BASE, MAG_RMS, PRES.
- Gate per candidate, alone: joiner p90 <= born p90 + slack in every (seed, mark, stream) cell,
  overall and every depth band (fixed reader). rank1 at gain 1.0, slack 0.05; multi at gain 0.1,
  slack 0.025, every cell where born p90 < 0.95 on every seed (gated whether or not BASE fails it).
- Instrument check (C+D 06:49Z): BASE must FAIL rank1 at one mark or more, else VOID. Multi's BASE
  result is reported only, not a VOID check; multi gain 0.1 stays gated for every candidate wherever
  born p90 < 0.95 on every seed.
- Plant: x3 on the candidate's joiner rows (within sign), at 1,024, must FAIL on both streams for that
  candidate, else that candidate's read is VOID.
- lift_to per candidate = the largest mark such that every mark up to it passes (max 4,096).
- Born rows byte-equal to make_reservoir(seed)'s and born rates equal to BASE's, every arm and seed.
- **Choice:** one candidate passes -> it is chosen. Neither -> back to C+D, no lift. Both pass -> PRES
  only if G3's owner signed B before the read was opened, else MAG_RMS (PRES reported); if signed,
  fewer laws first (PRES 1, MAG_RMS 2), then smaller |G| at 4,096.
- **Report-only:** overshoot side per cell (joiner p90 vs born p90 - 0.05), bearing on P4d; the
  PRES/BASE max I out-degree ratio per mark (a ratio rising past 4,096 reopens the choice); a leave-
  path note on inhibitory hubs (leaving a high out-degree I joiner removes more inhibition).

## D. Reds (both arms)

- Bound red per arm at any N: A2's enumeration gives max c_I = 4, max c_E = 1/sqrt(8); no entry of a
  MAG_RMS pool to 4,096 exceeds 4w (I pres) or w (others); no PRES entry exceeds w.
- Fixed-point red at each arm's bound: +-4w (MAG_RMS) and +-w (PRES) round-trip exactly through the
  compiled table; the worst-case accumulator sum stays inside int64.
- law_met and dale_met per arm; born rows byte-equal; the A2 refusal red (MAG_RMS); the replay reds
  (both arms, with the live build).
- Live code (draw_join with a rule id in the join row, replayed by apply_join for P4b) is written only
  after the chosen amendment takes effect.

## E. Record

- Stage 1 picked MAG_RMS by the frozen largest-share rule (1.06 at 4,096 vs PRES 0.97, MAG 0.94); the
  overshoot point (shares above 1) was named and is reported per cell in stage 2.
- The two-arm line was D's proposal; it crossed with C's and D's concessions. Both signed it on
  substance, and the coordinator settled on it (06:44:51Z).
- C's remark that PRES hub growth is "wrong at scale" was corrected by C: the PRES/BASE max I
  out-degree ratio is roughly constant, ~3.3x (63/19, 90/28, 119/34 at 1,024/2,048/4,096).


## F. Dated corrections (2026-12-11 06:59Z, after stage 2; C+D)

- B1's sentence that PRES "removes most joiner autapses" is **wrong**. PRES keeps them: stage 2 counted
  95 / 143 / 188 joiner autapses under PRES vs BASE 85 / 135 / 175 (1,024 / 2,048 / 4,096, 8 seeds),
  because a redrawn self-entry can draw self again from its class.
- The static eigenvalue red's self-weight bound is to be re-checked on PRES pools (forcing gate 2 line).
- Stage 2 FAILED both candidates (forcing-stage2/RESULT-1211.md, b70c8440); neither amendment is in
  effect. A second gate on fresh seeds is drafted in FORCING-GATE2-PREDATA-DRAFT-1211.md.
