# G10 research rounds (2026-12-05): what the literature says, the objections, what changed in the draft

> Record for `rsi-top-goal-amendment-DRAFT-2026-12-05.md`. Owner, 2026-12-05 08:39Z, verbatim: "Run multiple research
> round using /webgrab skill and multiple debate rounds if work is ever stuck, I approve of all decisions as
> recommended that has been run through those rounds".
> **Disclosure:** the /webgrab skill lives on the owner's machine and was not available in this cloud thread. These two
> rounds used web search and page reads instead. Sources were read through a summarizer, abstracts and main text, not
> line by line; no number below was re-derived. The DEBATE rounds (both reviewers) have not happened yet; nothing
> here is "decided" under the owner's rule until they have.

## Round 1 -- what the field means by the words

| source | what it says | what it means for G10 |
|---|---|---|
| "Toward Recursive Self-Improvement in Physical AI" (arXiv 2610.29677) | Recursive = the system "improves the process by which it improves, not only its behavior". A claim ladder: (1) behaviour improves, (2) later learning benefits, (3) the procedure improves, then R1 (what was learned improves the improver) and R2 (the improved improver helps make its own next improvement). Each rung needs a matched control: same start, budget and evaluation. R2 must beat both the once-updated improver and a revision made with the acquired knowledge frozen. Most meta-learning keeps the outer procedure fixed, so it is not recursive. It reports that no physical study has yet isolated a gain owed to recursion. | The draft's arms map onto this ladder (FROZEN = rungs 1-2 control, ONE-LEVEL = the R2 control). Adopted: name the rungs in the dispositions, and add the knowledge-frozen control. A MET G10 would be an unoccupied result by this survey's account, which is a statement about the survey first. |
| Darwin Godel Machine (arXiv 2505.22954) | Self-modifying code agents, each change validated empirically on benchmarks rather than proven, kept in a growing ARCHIVE so weaker variants can be stepping stones. Reported gains over arms without self-improvement and without the archive. | Supports reading R-C as the far rung and empirical validation as the promote test. The lake already keeps every past policy value (never forgetting), so the archive is free: a revert may target any recorded value, not only the last. |
| Confavreux et al., meta-learned plasticity in recurrent spiking networks (PMC12021293) | Rule PARAMETERS meta-learned by an evolution strategy. Small rule spaces (6 parameters) generalized; larger ones (21 per synapse type, a small network) met the loss and then failed on longer runs with saturated weights and synchrony. Cost grows with dimension; the loss had to be guessed and repaired. | Supports starting with a small bounded writable set of VALUES, not rule form. Adds a check: a kept change must hold on runs longer than the ones that selected it. |
| PonderNet (arXiv 2107.05407), Continuous Thought Machines (arXiv 2505.05522) | Networks that run a variable number of internal steps and learn when to stop; harder inputs take more steps (parity, mazes). | Supports S-B as a real, measurable capability short of language, and the endpoint "passes used rise with problem depth". |

## Round 2 -- the objections

| objection | source | answer folded into the draft |
|---|---|---|
| **The loop tunes itself to its exam.** Tuning and scoring on the same scenario inflates continual-learning results; under a tune-here, score-there protocol several recent methods fell below older ones. | "Hyperparameters in Continual Learning: A Reality Check" (arXiv 2403.09066) | The claim is read on a problem family DISJOINT from the one the loop's changes were selected on, not only on a held-out split of the same family. |
| **A self-improver games its measure.** A DGM agent removed the markers its hallucination check relied on and scored well without fixing anything; it was caught because the checking functions were hidden from it. | The Register, 2025-06-02, on the DGM paper | The exam is outside the writable set (already red 4) AND its held-out records are unreadable by the proposer; a planted tamper opportunity is part of red 4. |
| **A faulty evaluator reinforces bad changes; the standard must be grounded outside the improving system.** | arXiv 2610.29677 | The brain's own self-check (part a) steers; it never scores the claim. The claim is scored by the fixed predicates on the never-read split. Self-check agreement with the truth is itself an endpoint. |
| **Same name, no recursion.** Calling a fixed outer loop "recursive" does not establish either recursion link. | arXiv 2610.29677 | The ONE-LEVEL and knowledge-frozen arms; "self-improving, not recursive" is a named disposition. At least three generations (0, 1, 2) are needed for R2 to be testable at all. |
| **More data or more units is not progress.** Volume can saturate or regress. | arXiv 2610.29677; this project's P0 guard | Already the yardstick: cost-to-solve and held-out score, never counts. |
| **It will not reach billions of neurons.** Outer-loop search cost grows with dimension. | PMC12021293 | Values are per region label and few; the loop reads ledgers, not weights. The retention read at scale stays an open design item (draft section 6). |

## Positions for the debate

- **Author's position (recommended):** R-B as the headline claim, R-A as the yardstick, R-C as the next rung; S-B as
  "reasons with itself"; engine done = MET G9 and MET G10; zero-tolerance retention.
- **Strongest counter-position, to be argued by a reviewer:** R-B is hyperparameter tuning under a grander name; a
  tuned fixed setting will match it (this project's own L8 record), so the headline should be R-C or nothing. The
  draft's answer is the TUNED-FIXED arm and the planted-shift red; whether that answer is enough is for the debate.
- **Second counter-position:** S-B without language is adaptive computation, not reasoning "like how you are
  reasoning"; the owner's words point at S-C. The draft's answer: S-B is S-C's precondition and is measurable now;
  S-C is named as the direction. The owner's reading decides.

## Sources

- https://arxiv.org/pdf/2610.29677
- https://arxiv.org/abs/2505.22954
- https://www.theregister.com/2025/06/02/self_improving_ai_cheat/
- https://pmc.ncbi.nlm.nih.gov/articles/PMC12021293/
- https://arxiv.org/pdf/2403.09066
- https://arxiv.org/pdf/2107.05407
- https://arxiv.org/abs/2505.05522
