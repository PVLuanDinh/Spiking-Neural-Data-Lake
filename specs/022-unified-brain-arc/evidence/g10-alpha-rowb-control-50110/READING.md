# Row (b) dev control: spent seed 50110 (REPORT ONLY; 2026-12-06)

Asked by A (22:29Z). Build PR 23 5786bdc9. Driver tests/alpha_learnability.py `one_run` unchanged, except Q's unit
gets the planted output map out[GOAL] = +1 (others 0). Seed 50110 is SPENT (learnability r2). This control is not
part of any verdict and does not change the re-run intents. Script (scratch, not tracked):
/mnt/project-files/g10/rowb-control-50110/control.py. Rows: result.json here.

Label: "output map planted", "guard OFF" (label_band(Q learner) = None: no stack on Q's reader), "parts presented
in this process". Q's factory carried "credit": "unit_error_v1" and "trace": "per_event" (checked at bind).

| start | x end (GA, GB, RA, RB) | inside 4D | reads (GG, GR, RG, RR) | verdict as r2 table |
|---|---|---|---|---|
| S-high 0.80 | 0.588, 0.588, 0.482, 0.482 | no | GREET x4 | FAIL |
| S-low 0.40 | 0.612, 0.612, 0.400, 0.400 | no | GREET x4 | FAIL |

What it shows (facts):
1. Row (b) moves the rows the right way from both starts. S-high: GREET rows depress (0.80 -> 0.482), GOAL rows
   come down to the firing edge. S-low: GOAL rows potentiate (0.40 -> 0.612), GREET rows never move (unit never
   fires on them). The 14 other rows stayed 0 (no fault). Both runs stop moving by epoch 4.
2. Both end points satisfy EVERY inequality at the pinned shift (2, 2): GG fires with margin, GR/RG/RR and single
   arrivals silent. Both fail only the GG-fires inequality at the six shifts with a != b. Reason: teaching
   presents only (2, 2), and the margin rule stops potentiating once the peak reaches theta + m at (2, 2)
   (w_G about 0.584-0.61), while the shift-robust region needs w_G >= 0.657 (r1 slice). So under the r2 polytope
   (all nine shifts) row (b) is expected to FAIL by construction on every seed.
3. All four reads answer GREET even where the unit fires (GG). In the posed read, the unit reaches Q's answer
   only through the pool feed (w_feed 0.5) into Q's reader learner (`_turn_features`); `u.out` is not read on
   the posed path (it is read only by the chat path, `chat_grown_drives`). So the planted out[GOAL] sets the
   credit's should-fire only; it does not make the read answer GOAL. Read correctness rests on Q's reader learning
   GG -> GOAL from the feed.

Open for A+B (G3 does not change the intents on this control): whether the re-run keeps r2's nine-shift polytope
(predicted FAIL by item 2) or a dated amendment trains on shifts / sets the margin at the shift-robust edge; and
whether item 3 needs Q's reader planted or its own reading before a read can count.
