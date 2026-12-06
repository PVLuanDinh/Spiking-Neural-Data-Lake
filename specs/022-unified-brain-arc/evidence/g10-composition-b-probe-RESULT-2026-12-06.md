# G10 rung C: the (b) probe (context-general units), RESULT (2026-12-06; author's reading, AWAITING A+B)

Report only. Construction on the proof incumbent (PR 44 c3c461e5, `capacity_family.incumbent()`, PROOF_SEED 11,
untaught, stack-ON); no teaching, no seed read, no lake. Asked by A+B 19:31Z. Scripts are kept out of the repo
(P4c): /mnt/project-files/g10/composition-b-probe.py (sha256 557964c4...) and composition-b-proofs.py
(sha256 baa27c8b...). Outputs in g10-composition-b-probe/ (three JSON files). Parts: served ids gen.cap4.v1.w0.i0 and
i10; window 12, tau 8.0.

## 1. As asked: one unit per part ANSWER, at every position: EXCLUDED, but not because of position

- For each part and each answer (GREET, GOAL), "fires on every text where the part's answer is that label, with
  the part first (ranks 2-3) or last (ranks 0-1), silent on the rest, on the contexts alone and on filler":
  exact Farkas witness on the lift in all 8 runs (4 partner texts, and all 40 other served texts). No unit of any
  weights or kernel can do it.
- **Control: the same question with NO context (the part's own 2-word texts only) is EXCLUDED too** (4 of 4).
  The part's answer is XOR-placed over its items, and one threshold unit cannot pick out XOR targets (the
  pc_units docstring says so). So the answer-unit form is impossible at any position; position is not what
  excludes it.

## 2. The form the witness actually uses: one unit per part ITEM, at every position: EXISTS

- For each of the parts' 8 items: "fires on that item's text with the part first and with the part last, in
  every context, silent on the part's other 3 items in every context, on the contexts alone and on filler".
  - Lift: not excluded on all 8, and not excluded at each position on its own.
  - Concrete LP (the pc_units LP generalised to many targets): FEASIBLE on all 8, margin 0.223 each.
  - **Exact read of the LP unit: fires on 80/80 and silent on 281/281 (40 contexts; 8/8 and 29/29 with the
    partner's 4 texts).**
- So position-general item units exist on the frozen code. The positional silence in the first probe
  (49602fde) came from the witness CONSTRUCTION (units fitted on 2-word texts only), not from the encoder.

## 3. Proofs 1-3 and 6 with those units (box read; band not available)

Q = the 16 texts "i0-text i10-text", NEW labels INTEROCEPT/MEMORY, out_eligible on the new labels only.

| read | C1: Q = AND of the parts' answers | C2: Q = XOR of the parts' answers |
|---|---|---|
| fresh (proof 1) | CAPACITY | CAPACITY |
| union i0 + i10 (proof 2) | **SEPARABLE, box contact** | CAPACITY (as C2 predicts: needs a depth-2 unit) |
| i0 only / i10 only (proof 3) | CAPACITY / CAPACITY | CAPACITY / CAPACITY |
| i0 + sham i20 (i10 dropped) | CAPACITY | CAPACITY |
| sham i20 only (proof 6) | CAPACITY | CAPACITY |

- C1 behaves exactly as r2 declares on this one pair, except that proof 2's SEPARABLE has box contact. **Proof 2
  needs band_margin before it can pass**: box-only SEPARABLE does not count (r2, proof 2).
- C2's union is CAPACITY, as r2 declares for C2 (proof 2 replaced by union + one linked unit). That witness was
  not tried.

## Author's reading (proposed)

**(b) FEASIBLE in the item form, INFEASIBLE in the answer form for a reason unrelated to position.** By A+B's
rule, (b) becomes the generator's witness, in the item form: parts taught over a pre-written context set with the
part first and last, one unit per item, silent across contexts. (d) stays open as the C2 route.

The finding that was routed to PR 46 should be corrected before it travels: on this encoder, grown units fitted
on bare 2-word texts go silent when the words move. Units fitted across positions do not; they exist with a 0.22
margin. It is a property of how units are fitted, not a limit of the input code.

## Not shown

- One pair of parts, one world, the proof incumbent only. The generator re-runs proofs 1-6 on every id.
- In-band SEPARABLE (proof 2, band_margin owed).
- Whether a LEARNER grows such units (the loop's admissions are fitted per problem as taught). This probe shows
  only that they exist. The selection row and the context set decide whether teaching produces them.
