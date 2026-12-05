# GAP5 open values, 2026-12-05 (for the two-reviewer debate)

GAP5 = gap 2.3 item 5: the six owner-drawn engine connections as wiring-manifest entries. The
entries landed in lane E5 phases 1-4 (LANE-REPORT-E5.md). The rest of GAP5 is MEASURED CHARGE on
the six edges (instruments/port_charge_probe.py, tools/region_charge_evidence.json). Five edges
can be measured with the manifest as it is. One cannot, and a second carries a disclosed unit
mismatch. Both come from LANE-REPORT-E5.md Phase 4.4 (open questions 1 and 2).

Research, two rounds, repo-internal (the question is about this repo's own type model; no outside
standard decides it):
- Round 1, the model: `Port` validates encoding and kind, never dtype
  (engine/wiring_manifest.py); `check_types` compares dtype and unit by EQUALITY along an edge;
  the ring frame (`signal_ring.JoinConsumer.frame`) packs every payload as float32, so a ring
  payload is numeric only; the NIR artifact carries dtype as a JSON string (no breakage from a
  new dtype word); `arbitrate` picks the winner by L2 norm.
- Round 2, the consumer and scale: the only live consumer is `growth_loop._may_grow ->
  GrowthStop.observe_problem / should_grow_problem(problem_id)`, keyed by the STRING id.
  `taught_problems.PROBLEMS` is a code dict, and GAP4/one-grower adds problem ids at run time
  ("percept", provisional), so an index into a code table is not append-only. float32 holds
  integers exactly only up to 2**24 (16.7 M).

## V1. The posed-problem edge (brain.problem_out -> growth_stop.problem_in) has no numeric payload

Today both ports say f4 + EVENT and the f4 "names no numeric field" (the declaration's own words).
A replay-twice A/B needs a payload to replay and pin, so this edge cannot be charged as declared.

- **A. A `key` dtype (recommended).** The manifest vocabulary gains dtype "key": a UTF-8 id,
  EVENT encoding only, shape (1,). The ring frame carries the UTF-8 bytes when the IN port's
  dtype is "key"; joins over keys allow `arbitrate` only and refuse more than one producer per
  tick (the edge's declared reason is "one posed problem at a time"). Both endpoints move from
  f4 to key together (check_types equality), the artifact is regenerated, and the E5 phase-4
  pin (`test_problem_ports_do_not_claim_an_integer_payload`) is re-read to assert "key", as its
  own text asks. Charge then measures: live = the recorded stream of posed ids over open
  problems in different states; pinned = one constant id; consumer = the real GrowthStop
  verdict. Cost: wiring_manifest.py + signal_ring.py + one test file, about 60 lines. Scale:
  no ceiling on the number of problems, and run-time ids (GAP4's) need no table.
- **B. A numeric projection built by code (report_channel discipline).** Keep f4; the producer
  emits a problem's index in a declared, append-only id registry and the consumer resolves it
  back. No model change. Weaknesses: needs a new append-only registry (PROBLEMS is not one,
  run-time ids are not in it), and float32 caps it at 16.7 M ids.
- **C. Leave the edge uncharged and disclosed.** Nothing changes; the edge stays declared
  anatomy only, and P4d's "wired and charged" stays unmet for this connection.

Recommendation: A. It is the only option that is honest about the payload, has no size ceiling
at the brain's planned scale, and needs no second registry (P2).

## V2. The readout edge's sign (dopamine_nuclei.da_out -> interaction_learning.reward_in)

The wire carries the [0,1] phasic DA rate (unit level01 at both ends, true of the wire). The
learner's scalar branch needs a SIGNED factor; the conversion (`BrainProducer.to_signed`) sits
beyond the port, off the manifest.

- **A. Keep the disclosure (recommended).** The charge harness consumes level01 and applies the
  real conversion consumer-side (the modulator's own LR map and to_signed, with the tonic
  reference f4-quantized from the producer's own rpe = 0 rate, the T029 lesson). No model change.
- **B. A signed unit + a second DA producer port** (an explicit modulator surface in [-1, +1]).
  Adds a second dopamine port for one consumer (P2 pressure) and a new unit word.

Recommendation: A. V2 does not block the charge work; it is listed so the debate can close it.

## DECIDED 2026-12-05 (reviewers C and D, two rounds, under Luan's standing delegation of 08:39Z/08:47Z)

Relayed by the coordinator at 09:02Z (round 1) and 09:04Z (decision). Round 1 was argued from the
coordinator's summary because the branch was not yet pushed. The file went up at 4b27279a, and
final sign-off on the file text follows.

**V1 = option A, the `key` dtype**, with conditions:
1. Define the charge for a key edge: swap in another valid key, or drop the event, and the
   consumer's behaviour must change.
2. Ids are lake-unique and permanent.
3. The key type is refused on any dense or vector port and under any join but arbitrate, and is
   never readable as numeric drive.
4. Over-length or non-UTF-8 ids are refused, never truncated.
5. A red on the manifest's file round trip.

Built: 019a6aa3 (red), c648fb43 (key dtype, both endpoints), 8a29a940 / a1b0b15a (charge, pin =
another valid id). Condition 2 is a duty of the PRODUCER (whoever mints problem ids). The dtype
carries ids; it does not mint them. It is recorded as owed in docs/handoff/GAP5-BATTERY-OWED.md.

**V2 = option A**, with conditions:
- The disclosure must name the signal the learner really consumes. As built that is not the [0,1]
  level: BrainProducer.to_signed converts the modulator's LEARNING-RATE GAIN around its tonic value
  (reviewer D).
- One named conversion is shared by every consumer, with its baseline taken from a persisted
  running value, not a literal (reviewer C).
- The teaching branch (interact with a label) deposits +1/-1 directly. That is a separate producer
  and gets its own declared port.

**Losing positions, recorded:**
- V1-B, a numeric id registry: it keeps everything numeric, but loses on a second immortal id store
  (P2) and the 16.7 M float32 cap.
- V1-C, leave the edge uncharged.
- V2-B, a second DA port: it would let manifest checks see the signed quantity, but it declares a
  producer that does not exist.
