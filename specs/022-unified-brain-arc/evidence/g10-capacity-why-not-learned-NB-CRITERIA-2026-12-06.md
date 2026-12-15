# G10 capacity family, why-not-learned look N-B (fresh fixture look on the merged tree): CRITERIA (r1, 2026-12-06)

Status: r1. r0 (3487c1ef) confirmed for build by B, and by A with four changes (07:26Z), folded and marked [A1]-[A4].
REPORT ONLY. Nothing runs before the seeds are claimed on the board with the build sha. UNCERTIFIED.

**Build: PR 44 c3c461e5** (A's 07:30Z fix; was b60c68e1), `instruments/g10_why_not_learned.py` (blob 7ccadbc0dcc06fbb4a72f02db6526561e54d56aa):
`nb_run` / `nb_all`. Command, on the PR 44 head named here, once per seed:
`python -m snn_data_lake.instruments.g10_why_not_learned nb <seed> <rows.jsonl>`. It refuses an existing rows
file. Rows go to evidence/g10-capacity-why-not-learned-nb/.

**Label: "why-not-learned look N-B, arm path, not positive control B, not engine binding; cell `a`, unprotected;
fixture seeds".**

## Why a fresh look

The 48 lift runs were cut short on dd835f59 by the old stack-ON refusal (UNRESOLVED at the admission that brought
the lift, then idle to A_MAX). On the merged tree the carried certificate reads them, so the loop takes another
path. N-B watches that path on fresh fixture seeds. It does not replay the spent runs.

## Preconditions and carried labels (A's conditions, 07:21Z)

- **band_margin is a precondition for any margin or deficit reading.** Until G3's `log["band_margin"]` (inputs
  and grown outputs bounded by w_max) exists, N-B reads no margin size. It makes no SUPPORTED/refuted margin claim
  and no "learning-rule deficit" claim.
- **Box qualifier carried:** any certificate SEPARABLE with box contact reads "SEPARABLE only with box-sized
  values: deficit not shown until band_margin".
- Certificate on the posed/arm learner as built: the label of gate 10 applies wherever it applies on the merged
  tree.

## Runs

- Tree: PR 44 head named in the build line (carrying PR 23's stack-ON carried certificate). Cell `a`, unprotected.
  TARGETED arm through `arm_run` as built, G3's registered values.
- Seeds (A+B 07:26Z): one per world, with the same seed-to-world mapping as 9920/9921 (even seed -> w0, odd ->
  w1). The pair must be unclaimed on the board and outside every confirmatory, reserve and spent block (G3
  9400-9415, T13 9720-9759, the 9950 smoke, the G2 and G4 lines, 9920/9921, 49502-49505). **9922 (w0) and 9923
  (w1)** if the board shows them free, else the next free pair. **CLAIMED: board SEEDS.md line 109 (9922 w0,
  9923 w1, FIXTURE, build PR 44 c3c461e5; SEEDS.md sha256
  822ff6b9596683f94dcf1201f2a5c2c80391d8fc8616c269b362dae10666beb4), relayed 07:34Z.** They are claimed on the board with the build sha
  before any run, written into this file, and marked EXPOSED/spent after. The seeds sit inside G3's SEED_BLOCK
  (9000-9999), which `arm_run` requires. Ids: every served id of cap4r and cap4 in the seed's world (32 per world, 64 runs). Same ids as the
  baseline, so the counts sit beside its numbers. No paired claim: new seeds, new draws.
- One run per (seed, id). No retry. A crash reads NOT READ.

## Recorded (report only)

**Read points.**
- **Per-admission read:** at the loop's first diagnosis after each admission, on the committed learner (so a
  trial that is rolled back is never read).
- **Per-attempt read:** at the end of each attempt.
- Every read is made on a detached copy.

**Read integrity on every read [A2]:**
- the cascade digest on the copy before and after the read;
- `stack_stale(diagnosis, copy)` must be False. At an admission read the diagnosis is the loop's own, just made.
  At an attempt read it is a fresh certificate read on the copy (the loop's last diagnosis is stale after
  teaching by design).
- If either check fails, that read is REFUSED (recorded with its reason) and nothing of it is read.

**Per admission:**
- the diagnosis kind and `why`, and the label;
- `box_contact`, `w_max` and the margin class, with no margin size read (band_margin precondition);
- the latency lift with the baseline's instruments (g10_latency_look `measure` on the copy): per-unit lift in
  both forms (latency, firing set; k\*=1) and the run-level lift in both forms;
- units admitted so far, and the admission index at which a run-level latency lift first appears.

**Definitions (fixed before data) [A3]:**
- **Lifting unit:** a unit with a per-unit lift in either form (latency or firing set) at the admission read
  where it first appears.
- Units that do not lift at their admission but lift at a later read are listed apart, as "later-lifting".
- **Growth continues after the lift:** at least one admission after the admission index where the run-level
  latency lift first appears.

**Which form first [A4]:** per run, which run-level lift form fires first: latency, firing set, or the same
admission. This keeps N-B comparable with the baseline's 51 runs.

**Per lifting unit, from its admission to run end (read at each attempt's end, on a detached copy):**
- its grown output weights per label (the out-weight trajectory);
- its share of the margin per item. The reader's grown drive is `sum_u out[u][k] * phi[u]`. The unit's share on
  item x is `(out[u][y] - out[u][k*]) * phi[x][u]` divided by the item's total margin `drive[y] - drive[k*]`,
  where k\* is the strongest wrong label on that item. It is reported as a number, and as "n/a" when the total
  margin is <= 0 (item read wrong).
  **[A1]** Beside the share, the raw contribution (the numerator, in drive units) and the total margin are always
  recorded. The share is NOT bounded to [0, 1]: its denominator includes the frozen psp drive, so it can be
  negative, can exceed 1, and blows up near a zero margin. Read the raw numbers first.
- max |grown out| on the learner at each attempt end, against w_max.

**Per run:** state, stop reason, units, solved, and whether growth continued after the first lift (the loop's
path on the merged tree).

## Reading (report only; fixed before data)

- Counts per world and pooled:
  - runs where a lift appears;
  - the admission index at which it first appears;
  - runs that solve after a lift;
  - runs where growth continues after the lift;
  - the stop reasons.
- For lift runs that do not solve: do the lifting units' out weights grow over the attempts, and what share of
  the margin do they carry at run end? Descriptive only; no threshold.
- No margin-size, deficit or "too small" claim (band_margin precondition).
- **Nothing pooled with the baseline.** The baseline sits beside N-B as context.

## Not read

- Why the rule does not use the lifting units (that would be a later look, after band_margin).
- Fragility.
- `combined`, the engine, the chat learner, PC-B, the judged rung.

## Sample size (P1)

A fixture look, not a measurement.
- Measured SD: none. Effect: none tested; report only.
- Target: 64 runs on 2 board-named fixture seeds. Looks: one. Spending: none. Futility: none. Cap: 64 runs.
