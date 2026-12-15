# G10 stabilizer attribution read: criteria r1 (Dec 5), written before anything runs

r1 folds reviewers A+B's conditions (r0 confirmed for build at 031a17c0; 0.8 and the 10% band accepted).

Ordered by reviewers A+B after the free-line step look (PR 28 c96e05d2, signed). Deterministic, report only,
no fix, the same 24 sittings (fixture seeds 7 / world 0 and 8900 / world 1, stream B under `combined`,
positions 1-12), each beside its fresh twin. Fills no rung. Nothing here changes a learner: every variant runs
on a detached fork; the learner's digest is checked around every fork.

## Question

On the free lines F, the carried learner keeps 0.33-0.62 of the step the rule asks for, the fresh twin
0.83-0.96. Which part of the deposit sandwich takes the difference, and why? Both reviewers guess a norm or
bound computed over the whole row, inflated by the 50 held lines.

## The parts (as built, `PlasticityRuleStack` attached by `tp.canonical_incumbent`; read from code)

- PRE (change the asked step itself): short-term release gain (`_short`), BCM metaplastic gate (`_meta`).
- POST (act after the deposit, on the whole row): homeostatic scaling (`_homeo`, multiplicative, runs only
  when the row's drive is above its ceiling, calibrated once at 3 x the first drive), intrinsic plasticity
  (`_intr`, changes no weight; a control), E/I trim (`_ei`, multiplicative, sized by the row's drive),
  Benna-Fusi consolidation (`_cons`).
- NACA (additive correction between deposit and stabilizers), read as "absent" if the learner has none.
- Put-back (the testbed's `combined`) restores held and idle lines after all of the above.

## Method

The deposits read are fixed now: every deposit in the step look's window (the first `cost` presentations,
or the cap), carried and fresh. At each such deposit the recorder takes, BEFORE the deposit, a detached fork
of the learner (rule and stack state included). On that fork it replays the same deposit (same neuron, same
spike code, same teaching sign), then puts back the same lines the live deposit puts back. It does this once
as built (FULL) and once with each part switched off alone (leave one out). The live run is never touched.

Reads per deposit and variant: the asked step on F (the rule's local deltas after the PRE gain) and the net
change on F after the whole deposit; the net change on put-back lines (must be exactly 0.0 on every variant,
else REFUSED); the whole-row quantities each POST part computes (row drive; the held lines' share of it;
whether homeostatic scaling ran and its factor; the E/I trim factor; the consolidation's change on F).

Per sitting and arm, summed over its deposits (absolute values on F):

- loss = asked(FULL) - net(FULL), the free step the sandwich removes.
- POST share of part X = (net(X off) - net(FULL)) / loss. Shares need not sum to 1 (interactions); the sum
  and the remainder are reported.
- PRE factor of part X = asked(FULL) / asked(X off) (below 1 = the part shrinks the asked step).
- keep factor of part X = net(FULL) / net(X off): what X leaves of the free step.

Scope (both reviewers): this is per-deposit, MARGINAL attribution. Each variant forks from the FULL
trajectory, so it measures what part X removes from this deposit given the state FULL built, not what the
sitting would have done with X off all along (the parts carry state: BCM thresholds, Benna-Fusi hidden
variables, the once-set homeostatic ceiling). A NAMED part is never to be read as "removing it gives back the
step". If the outcome is INTERACTION, a cumulative run with one part off from the sitting's start comes next
as its own read with its own criteria.

Aggregation (A): every per-sitting share, factor and keep factor is a ratio of sums (asked and net summed
over the window's deposits first), never a mean of per-deposit ratios. A red checks it.

Ceiling (A): homeostatic scaling's ceiling is set once per output neuron at its first drive. For a carried
sitting that is the learner's first drive back at problem 1 (the state carries; it is not reset per
sitting); for the fresh twin it is the twin's own first drive. The note reports, per sitting and arm, the
ceiling's value on the deposited neurons beside the row drives, and the held lines' share of the carried
drive, so it can say whether held drive alone pushes the carried learner over a ceiling dating from problem
1 (which would make homeostatic scaling carried-specific by construction).

Firing (B): per deposit and arm, whether each gated part acted: homeostatic scaling (drive above ceiling),
E/I trim (factor below 1), BCM gate (gate below 1), short-term gain (gain below 1); the share of deposits on
which each fired is reported. A red: a part that never fired in an arm shows a keep factor of exactly 1.0
there.

## Reading (written first)

Per sitting, a part is CARRIED-SPECIFIC when its keep factor carried / its keep factor fresh <= 0.8 (it
shrinks the carried free step at least 20% more than the fresh twin's). Per sitting the named part = the
CARRIED-SPECIFIC part with the smallest ratio; two parts within 10% of each other are both named; none =
"none single".

Label over the 24:

- NAMED: the same part (or the same pair) named on at least 21 of 24. Row 2 is drafted on that part.
- INTERACTION: "none single" on at least 21 of 24 (no part alone treats carried differently). Row 2 needs the
  reviewers before it is drafted.
- NOT RESOLVED: anything else; counts per sitting reported.
- CHECK FAILED: a digest changes, a put-back line moves on any variant, or the FULL replay's net change on F
  differs from the live deposit's by more than 1e-12 on any deposit (the replay is not the deposit):
  REFUSED, with why.

"Why", reported beside, deciding nothing: for the named part, its driving quantity carried vs fresh (e.g.
row drive, scaling factor, trim factor), and how much of that quantity comes from held lines. The note says
whether the part is computed over the whole row and whether the held lines' share accounts for the
carried/fresh difference. Also beside: the PRE factors carried vs fresh (the step look's step ratio is
asked ratio x keep ratio; the note splits it).

Put-back's constant share (asked to be explained): per deposit, the asked step on each line class (always-on
filler lines, held word lines, free word lines, idle lines). The note gives the share predicted from the
class counts and per-line eligibility beside the observed 0.8649 / 0.7457, and says whether line counts
alone account for it.

## Reds (before any run)

The FULL replay equals the live deposit on a planted deposit (1e-12); with every POST part off and no NACA,
net equals asked on F to float rounding (per line |net - asked| <= 8 x machine epsilon x max(|w|, |d|); w + d - w is not d bit for bit); switching off intrinsic plasticity changes no weight; put-back lines exactly
0.0 net on every variant; a fork leaves the digest unchanged; the label rule on planted ratios; ratio of sums
(not mean of ratios) on planted deposits; a part that never fired keeps exactly 1.0.

## Order

Criteria to A+B; build with reds; build sha to A+B; run once; result note; nothing to Luan before A+B sign.
Row 2 (the fix) is not drafted until the reading is signed.

## Sample size (P1)

A fixture look, not a measurement. measured SD: none. effect: a per-sitting named part (ratio 0.8 and 10%
tie band, the author's choice, for the reviewers to confirm). target: the 24 screen sittings. looks: one.
spending: none. futility: NOT RESOLVED when no label reaches 21. cap: 2 seeds, 24 sittings.

## Build (PR 44 b771850a), not run

replay_deposit, record_attribution, attribution_summary, named_part, attribution_reading, attribution_row in
instruments/g10_shared_weights.py; CLI `attr5 OUT SEED WORLD` and `readattr5 ROWS`. Each deposit: one bare
fork before it, FULL and the seven leave-one-out variants (short, meta, homeo, intr, ei, cons, naca) on copies
of it, the same put-back, then the live deposit (its net kept for the 1e-12 check). All reds listed above
pass. One sitting takes about 5 s.

Disclosed: the red for attribution_row runs one of the 24 sittings (seed 7, position 1, the sitting already
exposed by the step look). Its named part was printed once while timing the build: "cons+short" (keep ratios
cons 0.70, short 0.74, ei 0.90, the rest 1.0). Nothing was changed after.
