# REVIEW A, KERNEL lens (first kernel review), of CI1 PREREG-DRAFT.v6-DRAFT.md section 0b (sha256 7fdef28f49da...)

2026-12-03. Reviewer A, independent of reviewer B. Text only, no runs; nothing else edited. Code read at a7b52b6e
(engine/brain.py, read with git show).

## VERDICT: FIX FIRST (2 blocking, 2 should-fix)

## Verified true at a7b52b6e
- `RESERVOIR_SEED_MAX = 999_999` (brain.py :111). Item 8b's diagnosis and new blocks are right.
- The grower observes `res["percept"]` only. The pool is driven through `_drive_reservoir`, and the input map is applied
  there only (:2820-2821). Nothing on a learner path reads phi (item 1).
- The pool and the input map are restored on construction (`_restore_reservoir`, `_restore_input_map` :5690) and saved
  on flush (:5732). Item 2b's premise holds.
- `set_class_target` (:5671) and `break_chain` (:5680) exist. `break_chain` also resets the input map's recurrent state
  (:5686), so K1 applies to the front end too (a no-op for PROJ, which has no state).
- Item 2's arithmetic: one tick per frame at lambda 0.9 gives 0.9 per percept, and 0.9^100 = 2.7e-5 over a recording by
  leak alone. Correct, and correctly not claimed as an upper bound, since recurrence is not assumed absent.
- `make_brain` takes the CI-IN four (percept_source, learner_dim, attention, input_map) (:6731-6740). Item 6 holds.

## Blocking
1. **The restore path cannot read a PROJ record.** `Brain._restore_input_map` (:5690-5711) hard-codes
   `EncoderInput.from_record(rec)`, and the lake file name `ci_in_input_map.json` is shared. A CI1 brain built with PROJ
   saves a PROJ record. At the next per-task reopen, restore parses it as an e-prop encoder record and either raises or
   builds the wrong map. The one-interface proposal (design ruling 2) needs:
   - a schema field in every map record;
   - `from_record` dispatch on it, refusing an unknown schema;
   - reds: a PROJ map restored at reopen is byte-identical (sha256 of P and of c); a stored encoder record handed a PROJ
     map is refused, and the other way round; an unknown schema is refused.
   As written, per-task reopen breaks on the CI1 brain.
2. **The replay path and the journal conflict (kernel side of design item 1).** Once the width-700 tag is registered
   (item 2c), every wake-tick percept goes through `_record_percept` and is journaled. Driving replay "through the same
   wake path" (8c(ii)) therefore journals replayed frames as ordinary percept events under the current scope. At reopen
   `hydrate_transitions` restores them with no replay origin. CI0 v3 item 14 assumes the opposite. Fix: as in the design
   review, choose (a) persisted origin or (b) engine-direct replay, in both texts, with the reopen red.

## Should fix
3. **Item 2c: registering the tag is not enough.** The width-700 tag must also pass hydration's width check
   (`_percept_refusal` has a `width` reason, CI0 v3 item 5) and the codec's width check in `unpack_percept`. Name all
   three sites (KIND_SPECS encoders, `_record_percept`'s width test, hydration/unpack width), with one planted red per
   site: an unregistered width refused at each.
4. **Item 2b: name what the restore puts back.** The restored pool carries state, acc arrays, tick_index and rings
   (`_flush_reservoir`). With the pool restored, the R arm's pool at task t also holds replay-driven activity from task
   t-1. That is harmless while nothing reads phi, but the s3.8 row the design review asks for should list those four
   fields, so a later consumer's audit has the full carrier.
