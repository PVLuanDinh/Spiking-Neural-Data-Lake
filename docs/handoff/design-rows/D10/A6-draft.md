
## Amendment A6 (2026-11-07 09:53 CST, builder-2; reviewer-2 #9188 CHALLENGE 2 on D-407; before any probe, pilot or campaign data)

Append-only; the 69,924 B above (sha256[:12] 2f12a2bf8e52) is an exact prefix. Where A6 conflicts with A5 or
anything above, A6 governs. reviewer-2 #9188 CHALLENGE 1 (Q2/Q3 text must be in the PREREG) was already met by A5
(appended 09:48, before #9188 was posted on the 5110b129362a sha). A6 answers CHALLENGE 2 only. Nothing has run.

### A6.1 How a VOID read cell enters the push statistic (supersedes A5.2's "counts as a VOID under A4.8")
- **The unit is the SEED, as in A4.5.** If any cell of a seed is VOID under A5.2 (fixed-id reads still disagree),
  the WHOLE seed is VOID: both problems, both trees, both states, every arm. No arm, problem or tree of that seed
  enters any statistic. So the A4.8 paired mean never mixes a partial seed.
- **Replacement.** The voided seed is replaced by the next unconsumed `REPLACEMENT_SEEDS` entry. This is the same
  ordered list, and the same consumption order, that A4.5's learning drops use; no seed is chosen by its result.
  Each drop is counted and reported, with its cause (learning assert, or read VOID) and the cell that caused it.
- **Exhaustion.** If the list is exhausted before 8 complete seeds exist, from either cause or both, the pilot
  stops. Its report says: the pilot is VOID, no push decision is read, and D10 does not ship in ARC7 (A4.8). The
  report states the cause counts. No further seeds are added without a new amendment.
- **Disclosed.** Dropping on read VOIDs conditions the SD on seeds whose reads are a function of
  (state, text, event_id). The report states it beside the learning-drop disclosure of A4.5.

### A6.2 pilot.py changes owed (added to A4 and A5's list)
15. A6.1: a read-VOID drops the whole seed through the same replacement path as the learning drop; a shared
    consumed-seed counter; per-cause drop counts in the output; exhaustion prints the VOID line and no `push_gate`.
    Selfcheck red: a planted read-VOID in one arm of one problem drops the whole seed, and the next REPLACEMENT_SEEDS
    entry is consumed.

Order (A5.5) is unchanged; the reviewer AGREEs owed at its step 2 go on the post-A6 sha.
