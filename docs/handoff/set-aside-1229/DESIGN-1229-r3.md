# Setting a lost problem aside, on the owner's words: text for A and B, r3

2026-12-29, thread "Connect all built engine parts". Answers A's seven terms (01:50Z). Nothing is built. r3 = r1 (2764fce02459) with B's
five changes and answers (01:52Z; B1 to B5, Q1, Q2) and A's four (01:53Z; C1 to C4). It comes after PR 293, as its own PR.

**Today.** A solved problem whose reader is refused at a restart blocks every new problem, gift and group in that home. If it can't be learned
again, the home reports it each night and practises nothing else, for good.

**What is built.** `Brain.set_aside(problem_id, said)`: one row `aside` in the journal, `{op, problem_id, said, last, population, counts_for_a_claim: false}`,
then a checkpoint. Refused on the live home by name (`ASIDE_LIVE`), and like the rest of this gone by 2027-02-28 if unused. No night, picker or
other program calls it. The one caller is the owner's line, of the same kind as the one now being built for `lift_void`.

**When it is refused, by name (A1, A2, A6)**
- `ASIDE_WORDS`: no words of the owner, or they don't name this problem. One problem a call.
- `ASIDE_NOT_TRIED`: the last answer for it on today's units and code is not a failed check or a refusal by name before any lesson. The method asks
  itself: the newest `relearn_failed` row with today's `population` and `code` digests, or the check of names that `relearn_posed` does before its
  first lesson. `RELEARN_MOVED` and `RELEARN_CHAT_HELD` never count, and `RELEARN_PARTS`
  only when every missing part has passed this same test on its own: before that the part may come back first (B1, C1). (Not "is itself set
  aside", as B wrote it: the group goes first, so its part can't be set aside yet.)
- `ASIDE_GROUP`: a solved group still hears it. The group is lost with it, and needs its own call first, with its own name. A group whose
  part is refused may be set aside although its own reader loaded; it then stands among the refused ones with the reason `PART_LOST`, and only if
  every lost part passes `ASIDE_NOT_TRIED` (B1, C1).
- `ASIDE_OPEN`: it was never solved. Its return connections aren't frozen, so a new problem's lessons would change them, and
  half-learned ones are not frozen by hand (Q1, B). PR 293 learns such problems again. A would include them, frozen for good; so "an unsolved
  problem that fails every try still blocks its home" goes on the list owed before live use (C4).
- `ASIDE_POPULATION`: the shared units themselves are missing. Then no answer in this home can be checked.

**What changes (A5).** The places that ask "is any problem refused?" fall in two halves. A set-aside problem no longer counts in the first:
- opens again: `bind`, `admit`, a gift (`GRANT_ACTOR_REFUSED`), the training core's two doors, a new group of two OTHER problems, `SOLVED_REFUSED`
  in the pose, and night practice's readiness check;
- stays shut: every `retire`; `lift_void`; `teach`, trial and chat for the problem itself; its units are no set in `offer_sets` and it is no part of
  a group. An open group that hears it is not taught on (B5). Its connections stay frozen as its solve left them.

**What stays (A3).** Carrier, texts, units and unit ids, untouched, in every checkpoint. No night asks for it again, and a list or picker that names it
skips it without a fault (B5). For the offer of sets for each problem (OFFER-PER-PROBLEM r2) a giver that is set aside counts as gone, not as
"refused, wait" (C3); that line is added where the two PRs meet. `relearn_posed`, called by name, may
bring it back with its whole check on the units of that day. If its return weights change as it comes back, `_relearn_heard` (PR 293) must ask every
solved problem, also those solved after the `aside` row, and one changed answer keeps it away (Q2). So the more is learned meanwhile, the
likelier it stays lost; the owner's line says that before it takes the words (A).

**How it counts (A4).** `state()` and `posed_port_report` list it under `set_aside`, with the words, also after it came back. Every never-forget
figure counts it as lost. The home counts for no measured claim: `report_only` readers refuse it as they refuse a lifted home.

**Restart (A7).** The row is replayed in its place, and it wins at every start: if the problem is live at that point (a start from no save, or repaired
code), it goes among the refused ones there, and the later rows run as they were written (B2). `population` is the digest of the shared units and
their return weights when the row was written; the replay must find the same, else the start refuses by name, `ASIDE_POPULATION_MOVED` (B3, C2). If it agrees,
the row also ends PR 293's limit 7.3 for this problem (C2). Boot stops today at a bind row that follows a recorded refusal, because the engine never wrote
one there. That stop stays, except for refused problems that have an `aside` row BEFORE that bind. The same exception holds for an admission of
another problem, where PR 293 asks the same question (B4). An older build meets an unknown op and refuses to start,
as with every new row.

**Tests, small homes:** each refusal; after the row a second problem is bound, taught and solved, and the home restarts from the save before the row, after it,
and from none; skipped
lessons, then the row, then a new problem, then a start from no save (B3); a repaired reader that is live when the row is met (B2); it comes back beside
a problem solved after the row, once unharmed and once with a changed answer (Q2); a list and a picker that name it (B5); the lost problem's units, carrier and connections are the same bytes throughout; a retire and `lift_void` still refuse; it comes back by name
and is still listed; a group with a lost part, and one whose part
can still be learned again (refused); a start from none where the lost problem loads well; without the row everything is as today; the live home refuses.
