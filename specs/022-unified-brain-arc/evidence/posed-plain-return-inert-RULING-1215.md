# Plain posed actors' return rows: structurally inert under eligibility r1 (ruling, 2026-12-15)

Owner: posed-path / return-port timing (T131 thread, by the coordinator's assignment 00:42Z). Trigger: G3's dated
finding on PR 23 08c5c4918 (g3-growth-loop.md, last dated line). G3 and its reviewers ruled the cause is not
G3's. Settled on two reviewer lenses' joint recommendation under Luan's 2026-12-11 standing rule ("I approve of any
decision as recommended"), and reported after.

## 1. Fact (confirmed in code at the held batch 30725d8af)

- **Packet timing.** A plain actor's only pre on a return row is its own readout packet. It is emitted at
  `clock + t_post` with t_post = 256 (posed_problem.py:2986-2988), after the units' first crossings at start + 1..window.
- **Pairing rule.** Under `per_event` (forced on every live bind, brain.py:8234-8235), causal pairing needs
  pre >= start (grown_code.py:635-640). So only the anticausal term forms: 0.06 x exp(-252/8) = 1.25e-15, which is
  the measured max |dw|.
- **The carried arrival never lands.** `end` = clock + max(t_post + delay, window) + 1 (posed_problem.py:2990-2994),
  and the next start equals that end (:3018). So the carried arrival sits at next_start - 1. It feeds the next
  event's context but can never pair. r1 Q1's clause "a pending arrival from an earlier event that lands in this
  one" is therefore vacuous for posed actors.
- **No other route.** `delivered` is refused on non-composite actors (posed_problem.py:2552-2553). `answer: out_v1`
  is allowed only on composite credit factories (:893-908), and `_out_deposit` moves `out`, not return rows.
  Composite actors are unaffected: their delivered part answers set pre before the posts.

## 2. Options weighed (lens C: design consistency; lens D: code as built; both read-only)

| option | verdict |
|---|---|
| (1) emit the readout pre before the units' window | Rejected by both. It is causally backwards, because the answer is read after the units cross. It breaks the packet contract (grown_code.py:564), shifts every port clock, and moves all three platform keys of test_multi_problem_port GOLDEN (the Windows keys can only be re-pinned on the PC). |
| (2) `delivered` route for plain actors | Rejected by both. It credits the previous event's answer, often from another episode or a shuffled epoch, to this event's crossings. It double-counts the arrival that context() already feeds, gets around R-TRACE-NO-CROSS by relabelling, and needs a new journal field and a one-way door. |
| (3) amend r1 Q1 (let the carried arrival pair) | Rejected for a build. It reverses the ruled R-TRACE-NO-CROSS and needs a new marker version, a door and a census. Held reads call reset_context, which silently removes the pairing. It is the only causally meaningful pairing for a plain actor, which is why it is recorded in section 4 as an open design question and not built. |
| (4) out_v1 for plain actors | Rejected by both. It moves `out`, not return rows, so it does not address (d2). |
| **(5) plain return rows are structurally inert; (d2) reads NOT APPLICABLE on plain actors** | **Recommended by both. Adopted.** No port code changes; reds, goldens, P4b replay, marker doors and live journals stay byte-equal. It also prevents a false G5 D2 reading (neutering a zero row changes nothing). |

## 3. Ruling (adopted 2026-12-15)

1. **Plain posed actors' return rows are structurally inert under r1.** They still carry context at their weights,
   but cannot learn. Units born with out = 0 on plain actors stays by design.
2. **(d2) on a plain actor reads NOT APPLICABLE ("no in-event causal pre").** It never reads NOT MET or PASS. The
   (d2) precondition gains a second clause: a causal in-event pre exists (delivered rows). G3 owns the dated (d2)
   text; it is sent to G3 for its line.
3. **G5 D2 PD-R4** binds composite actors only, or reads plain actors with the return rows excluded. G5 chooses
   which, by its own dated amendment, before PD-R4 is read.
4. **Reds (built, tests/test_posed_plain_return_inert.py):**
   - **R-PLAIN-INERT.** On a real plain per_event actor, 10 rewarded teaches with crossing targets move no return
     weight beyond the anticausal-only ceiling lr x a_minus x exp(-(t_post + delay - window) / tau_minus), which is
     below 1e-12. The precondition (targets cross) is asserted.
   - **Control.** The same per_event port with an in-event delivered pre moves a weight by more than 1e-3.
   - **R-PENDING-NEVER-LANDS.** After every teach, every carried arrival is earlier than the next start. This pins
     the +1 in `end`: removing it would land the arrival at start and pair across events, against R-TRACE-NO-CROSS.

## 4. Open, not built

- **For Luan or the design owners:** whether plain actors' return rows are meant to learn at all. If yes, it is a Q1
  amendment (option 3) with a new marker version, a door and a census, and it reopens R-TRACE-NO-CROSS.
- **Hazard (lens D), its own ticket:** `pending` is never pruned on long-lived actors. It is cleared only by
  reset_context (grown_code.py:911-916), so context() and state_dict grow by about one entry per row per event.
- **Note:** test_g9_posed_actor's "real learning positive" (~:1006) reaches max(weights) > 0 only through a
  constructed 1e-17 threshold, on the same anticausal term. This is consistent with the ruling and changes nothing.

## Dated line 2026-12-15 (T131 reader_code, lens C fold on PR 93)
This ruling's premise "the packet lands at start + t_post (256), after the units' first crossings" and its
ceiling formula hold for the incumbent rank reader only. A posed actor bound with `reader_code`
event.v1/raw (readout.event_code, t_post 1) emits its packet at start + 1 + delay. In-event the packet's pre
is still set after the event's posts, so causal pairing stays impossible; anticausal LTD needs a crossing
before the arrival, i.e. t < 1 + delay. The marker is therefore refused unless every return row has delay 0,
and on such an actor rewarded teaches move no return weight at all (red
tests/test_posed_event_reader.py::test_r_plain_inert_holds_exactly_on_a_marked_actor). (d2) NOT APPLICABLE
carries to marked plain actors on that red; it lapses if the delay-0 refusal is lifted.
