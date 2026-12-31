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

**Dated line, 2026-12-31 (A+B).** The percept placement's date moves to 2027-02-28, a second and last time, past the "renewed once"
above. New reason: the old trigger (a density source) was met on 2026-12-05, and what is left, the site and centre, has no measurement
that could settle it. It is decided with G4 T2's parking row. Text: `PERCEPT-PLACEMENT-DATE-1231.md`.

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
