# Gate 10 on the posed admission path: amendment options for the cap4d TRAIN stream (DESIGN, 2026-12-15)

Lenses A (claim integrity, P4b first) and B (code as built), joint, read-only at f2f973f50 (g3-lmn-build).
Nothing built, nothing run. For Luan's choice. Live home: no option runs there without Luan's own yes (the
live home also refuses the port, MULTI_PROBLEM_PORT_LIVE).

## 1. What gate 10 protects today

Code: brain.py ~7844-7900 (door), posed_problem.held_silence :129, afferent_bound :108, may_fire_on_taught
~3302, then step 3 `_g9_shared_admit_judge` ~7525 on shared admits.

- Structural claim: no admitted unit can cross threshold on any taught text of a SOLVED (or composite) actor in
  its population, cold (frozen code only) or warm (plus the most every positive return row onto it could add,
  at admission weights). So the solved actor's feed on its own texts is unchanged by construction, whatever its
  reader weights on the new column.
- What that gives that a behavioural read (step 3) does not:
  1. Warm reads. Held reads reset the return context (freeze_set docstring), so step 3 only tests cold
     conditions. Gate 10 also covers a solved text read with carried arrivals (mid-episode, served or chat).
  2. Margins and drift. Step 3 checks items and held_out.v1 at one moment. Gate 10 means nothing new reaches the
     solved drive, so there is no slow erosion across many admits.
  3. Order independence. No admit is judged against a baseline already moved by an earlier admit.
- What gate 10 does NOT protect (disclose under every option): inputs that are not taught texts (paraphrase,
  near-miss); return rows that learn after the admit (the bound uses weights at admission; only rows onto
  frozen units are masked, posed_problem ~3248); unsolved actors (fires counted only).
- Finding (B, as built): step 3's held_out.v1 compare is EXACT on drive bits for the same key
  (compare_held_out :1814). An unscoped unit that fires cold on a solved held text and has a non-zero feed weight
  for that reader moves the drive and is refused by step 3 ("moved", `drive_only` counter). So swapping gate 10
  for step 3 unchanged does not let through the units N40 needs. That changes what O2 means (below).
- G2 bias-line row (BATTERY-OWED-f32 ~37-38, open, expiry 2026-12-31): units read the same 52-rank code with no
  filler-line admission rule, so no carry result separates transfer from the filler/tie route. Every option's
  result carries that label until the row is run.

## 2. Options

### O1: keep gate 10 as is
- P4b kept: all of section 1. Lost: nothing.
- Unblocks: nothing. Carry between TRAIN ids on the port is not measurable; the served sitting is unaffected (B3).
- Reds: none new. One report red: N40 records the refusal counts (admit_refused_not_silent, bound_only,
  drive_only) so the block is in evidence, not asserted.
- Label: "cap4d TRAIN carry: not measurable under gate 10 (by construction)".

### O2: step 3 in place of the bound for solved sharing actors (port TRAIN admits, non-live homes)
- As specified (held items plus held_out.v1 exact): by the finding above, it still refuses every cold-firing
  unit a solved reader reads. What it lets through: units refused by the warm bound only (silent cold), and units
  a solved reader weighs at exactly zero.
- P4b lost: the warm-read guarantee (1.1). Kept: cold held reads exact.
- Unblocks: at most the `bound_only` share of N40's refusals. In effect this is O3a with a stricter tail.
- Reds: a TRAIN admit with a cold-silent, warm-loud unit passes gate 10 and step 3; a cold-loud unit read by a
  solved actor is still refused by step 3 by name ("moved"); mode refused on the live home, off port TRAIN, on
  served ids.
- Label: "gate 10 warm bound off for solved TRAIN ids (behavioural cold read only)".

### O3: narrower variants
- O3a, cold silence instead of the worst-case bound (step 3 kept). Same protection and gain as O2; cheaper and
  easier to state. Gain is measurable today from the bound_only counter, before any build.
- O3b, behavioural read with a margin floor (the only variant that unblocks real carry when solved readers
  read the column): held answers exact item by item; drives may move, but each held item's margin (winner minus
  runner-up) stays at or above a floor fixed in advance against the SOLVE-TIME snapshot (not the previous
  admit, so drift cannot ratchet), plus a whole-set drift cap; warm bound kept as a reported counter.
  P4b lost: the structural guarantee, and exact held_out; erosion up to the floor is allowed by design.
  Reds: floor measured against the solve snapshot across restart; a sequence of admits each inside a
  per-admit tolerance but past the floor in total is refused; answers exact; live home refused; expiry refuses.
  Label: "behavioural retention only, margin floor F vs solve snapshot; warm reads and untested inputs
  unprotected".
- O3c, scope-limited and dated: any of the above only on instrument/scratch homes, cap4d TRAIN ids only,
  expiry 2026-12-31 or first live use of the port, whichever is first; renewal by a dated line with a reason.
  This is a wrapper, not a protection, and should go with O2/O3a/O3b.

### O4: no amendment; scope the TRAIN units away from solved readers (a2 B form as built)
- Mechanism (as built): a birth row `scope` that leaves out the solved actors escapes the silence judgment for
  them (brain ~7858-7867), and scoped_feed (:1984) zeroes the column for every reader outside the scope; the
  scope tripwire checks this on the staged copy. Solved readers cannot see the unit at all; step 3 passes exact.
- P4b kept in full, structurally. Lost: nothing on solved ids.
- Unblocks: carry to TRAIN ids bound before the admit and still unsolved (bind the generation's ids up front;
  each admit scoped to the owner plus the unsolved bound ids). Not to ids bound later (grants refused until S2).
- Unconfirmed, must be pinned first: refuse_scoped_cascade (:2012) refuses any attachment whose source is a grown
  unit once a scoped unit exists; if the port's wiring has unit-sourced rows, O4 is refused on the port. The G3
  grower must write `scope` on births (COLUMN_BIRTH_FIELDS has it; the TRAIN path's use is unconfirmed), and
  `_backstop` must be off for that pose (B7 retention_read_v1) or it refuses first.
- Reds: scoped TRAIN admit passes with a unit loud on a solved text; solved reader's held_out exact; tripwire
  refuses a planted leak; an unsolved in-scope id reads non-zero; cascade refusal pinned either way.
- Label: "carry to pre-bound unsolved TRAIN ids only; solved ids structurally unexposed".

## 3. A+B recommendation

Joint: O4 first. It measures carry without moving the never-forget line, and its only cost is scope (pre-bound
ids). Before any build, two cheap reads: (i) the cascade red on a port TRAIN population; (ii) N40's existing
counters split into bound_only vs cold-loud vs step-3 drive_only.

Joint: reject O2 as written. It looks like a swap for a behavioural guard but, as built, gains only what O3a
gains. If the owner wants that gain, choose O3a under O3c by name.

Split on the fallback if O4 is refused by the cascade rule. A: O1, then design a cascade-safe scope, because
O3b trades a structural guarantee for a tuned floor, and that is the trade P4b forbids. B: O3b under O3c
(instrument homes, cap4d only, dated expiry), because without it the TRAIN carry question stays open
indefinitely, and the floor against the solve snapshot plus exact answers bounds the loss. A accepts O3b only if
Luan says so in his own words, with the floor value fixed before any run.

## 4. Plain-language summaries for the owner

- O1 (keep): Nothing changes. Anything the system has already learned stays untouched, so it can never forget
  it. The cost is that we cannot test whether learning one practice problem helps with the next.
- O2 (swap the safety rule for a before-and-after test): Instead of forbidding new parts from reacting to old
  lessons, we would check that old answers come out exactly the same. As the code stands, that test is so strict
  it blocks almost the same things, so we would give up some protection and get little back.
- O3a (only check the quiet case): New parts may not react to old lessons when the system is fresh, but we stop
  guarding the case where earlier activity is still echoing. Small loss of protection, small gain, and we can
  measure the gain before building anything.
- O3b (allow small changes with a safety margin): Old answers must stay right and keep a set confidence margin,
  but they may shift a little. This finally allows learning to carry over between problems, at the price of a
  guarantee we would replace with a measured limit. Test machines only, with an end date.
- O3c (fence): Any loosening runs only on test machines, for this one problem family, and lapses on a fixed date
  unless renewed in writing.
- O4 (hide new parts from finished problems): New parts are made invisible to every problem already learned, so
  those cannot be affected at all, and only unfinished problems can use them. Full protection kept; it only shows
  carry-over to problems set up in advance, and one technical rule may block it, which we check first.
