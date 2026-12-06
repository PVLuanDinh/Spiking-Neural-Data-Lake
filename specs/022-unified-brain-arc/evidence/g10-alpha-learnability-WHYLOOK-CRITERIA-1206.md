# G10 alpha learnability: why-look on the spent 50110 runs, CRITERIA + PREDICTION (pre-data, 2026-12-06)

Asked by B (A+B 21:33Z, via coordinator), after the signed NOT SHOWN result (946ba9a5). REPORT ONLY: no verdict,
no claim, nothing new spent. Committed on its own before the replay runs (B, 20:07Z).

## 1. What is replayed

- Seed 50110 only (spent), both starts S-high 0.80 and S-low 0.40, with the driver tests/alpha_learnability.py at
  f1c47fcd unchanged in every value. A separate scratch script imports the driver's run function and wraps Q's
  port `GrownReturnPort.apply` and Q's producer `factor` with read-only loggers. Script and log go to
  /mnt/project-files/g10/whylook-50110/ (no .py under specs).
- The replay runs all 40 epochs (needed for the identity check); the log covers epochs 1-6 (24 Q teach trials per
  start).

## 2. Identity red (S0 style), before any reading

The replayed per-epoch x (all 40 epochs, both starts) and the end reads must equal the spent rows in
g10-alpha-learnability-50110/result.json bit for bit (float repr). Any difference: STOP, report "replay not
identical", read nothing. A logger that writes to any learner, port or pool state counts as a difference.

## 3. Logged per Q teach trial (epochs 1-6)

1. The combination (A, B), the delivered packets (source, offset), the taught label and the readout's answer.
2. Whether Q's unit 40 crossed threshold in this event, and its crossing step (target latency), plus its peak
   drive inside the window computed from the rows (report only).
3. For each of the 4 delivered rows: pre, post, eligibility before the event (carried in, after decay), the
   eligibility added in this event and its source (causal pairing with this event's delivery / causal pairing with
   a STALE pre from an earlier event / anticausal), eligibility after.
4. The third factor: value, sign, and what it is computed from (r = PD_OUTCOME by answer == label, the producer's
   expected value for the cue key, the modulator output). The cue key is the fixed Q cue, so one expectation is
   shared by all four combinations.
5. The weight change of each delivered row, split as lr x reward x (carried-in eligibility) and
   lr x reward x (eligibility added this event).
6. The 14 never-delivered rows: max |change| (expected 0.0).

## 4. Predictions (written now, before the replay)

- P1 (S-low): unit 40 never crosses in epochs 1-6; every delivered row's eligibility is 0.0 at every deposit; every
  weight change is 0.0. ("learning needs a firing start", mechanism level.)
- P2 (S-high): the third factor's sign follows the READ's correctness, not the unit's: the read answers GREET, so
  reward > 0 on GR, RG, RR (right) and < 0 on GG (wrong). Firing on the three wrong-to-fire combinations is
  therefore potentiated and firing on GG depressed (credit assignment fault, A+B 21:33Z).
- P3 (S-high, the gap): the climb from epoch-3 rows near 0.06-0.22, where no combination should reach theta, is
  carried by eligibility built in EARLIER events (carried-in term of item 5 dominant on trials where unit 40 did
  not cross), possibly helped by stale-pre causal pairings (item 3). Alternative named in advance: unit 40 does
  cross inside an epoch at weights the per-epoch snapshot hides. The log decides which; both may hold.
- P4: the 14 never-delivered rows move 0.0 (as in the spent run).

## 5. Reading rule

Each prediction is reported as held / not held with the trial rows that show it. A not-held prediction is a
finding for the design row, not a fault. No threshold, no tuning, no re-run on new seeds from this look.

## 6. Dated addition (B via coordinator, 21:35Z, before the replay started)

- Item 3 adds, for each delivered row, which neuron supplied the row's post spike: Q's grown unit 40 in this event,
  unit 40 in an EARLIER event (stale post), or the readout's selected label neuron (the packet). Also logged: the
  rows whose pre was set by the packet arrival (source == the readout's answer).
- P3 gains a third named alternative: the readout label neuron's post (not unit 40) supplies the post side on the
  delivered rows. Prediction, written now: it does not, because a keyed row's source is `part:label` and the packet's
  source is one of Q's own labels, which carry no row in this fixture; the log shows it either way.
