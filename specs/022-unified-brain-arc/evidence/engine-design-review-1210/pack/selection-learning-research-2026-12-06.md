# Selection learning row: research for the design text (2026-12-06)

Ask (Luan, via the coordinator): run several webgrab research rounds, plus a review and debate round, before the
"selection learning row" design text is written. The problem: the engine grows threshold units with fixed input
weights, and a reward-modulated STDP (R-STDP) readout learns over them. On the testbed, candidate units that could
solve a new problem exist in 51 of 64 runs, but the rule uses them in only 3. It turns usable units into an answer
bias, and protected learners are about 7x slower on reused words. The goal: on a new problem, first pick a SET of
existing neurons that helps, combine knowledge from earlier solved problems, grow only if the existing ones cannot
solve it, and forget nothing.

Untracked research note. It changes no plan or frozen text. The testbed numbers are the coordinator's. I did not find
their evidence file on this machine, so this note does not re-check them.

## 0. The answer in five lines

1. **The "answer bias" symptom has at least five candidate causes, and they need to be told apart before any
   mechanism is chosen** (section 6, from the debate round). The textbook one: Fremaux, Sprekeler & Gerstner (2010)
   show that every rule in the R-STDP class splits into a reward-covariance term (the learning) and an unsupervised
   Hebbian term, "in general, detrimental", suppressed only if the neuromodulator carries reward minus expected reward
   computed "for each task and stimulus separately", by an internal critic. Equally likely, and cheaper to check: the
   candidate units barely fire on the new input, so their eligibility is near zero and R-STDP never sees them
   (R-STDP's successes rely on spontaneous or stochastic firing: Legenstein et al. 2008; Hoerzer et al. 2014); an old
   strong output wins every trial; or the protection mask freezes exactly the synapses that are needed. **First step:
   log per-unit eligibility and the split of each weight change into covariance and mean-reward terms on the
   testbed.** That one measurement tells the causes apart.
2. **"Select first, grow only if needed" is a standard two-stage pattern, and every method tests the second stage
   explicitly.** There are two families of test. **Performance-based:** try reuse, then grow if the loss is still
   above a threshold (DEN's tau; MNTDP picks the path with the lowest validation loss; Mendez & Eaton add a component
   only when it beats reuse). **Match-based:** grow if no existing unit matches the input well enough (GWR's activity
   threshold, ART's vigilance, LMC's outlier z-score). Luan's goal, "grow only if existing ones cannot solve it", is the
   performance-based family.
3. **Zero forgetting comes from structure, not from the rule.** Progressive nets and MNTDP freeze old modules and train
   only new ones ("preventing forgetting of previous tasks by construction"). Context-dependent gating (Masse et al.
   2018) gives each task a sparse, mostly non-overlapping active subset. R-STDP alone forgets nothing only if it never
   touches old weights. **But freezing has a measured cost here:** protected learners are about 7x slower on reused
   words, and protection is a form of freezing. The literature's frozen-module methods add NEW modules for the new
   task and leave the old ones untouched; they do not need the frozen old weights to learn the new problem. If our
   protection mask blocks the synapses from candidate units to the new answer, it would cause both symptoms. No freeze
   recommendation until that overlap is measured (section 6, cause D).
4. **Biology recruits by excitability before learning.** Neurons with higher excitability just before training are the
   ones allocated to the memory (Yiu et al. 2014), engrams compete for neurons (Rashid et al. 2016), and memories
   learned close in time share neurons (Cai et al. 2016). The engine analogue would be biasing the excitability of the
   candidate set before R-STDP runs, so that plasticity lands on the selected units. This is an analogy (section 4).
5. **"Composition versus mere feature reuse" has a ready benchmark design.** CTrL (Veniat et al. 2021) uses five
   streams that separate direct transfer, knowledge update, input shift, output shift and plasticity. A per-unit neuter
   on the selected old units then shows whether they were actually used (P8 item 3).

## 1. Question 1: making a local or three-factor rule recruit useful existing units

| Mechanism | Source | Local? Spiking? | Forgetting | What it means for the row |
|---|---|---|---|---|
| Three-factor rule: an eligibility trace (pre x post) becomes a weight change only while a third factor (reward, surprise, novelty) is present | Fremaux & Gerstner 2016; Gerstner et al. 2018 (experiments support traces lasting seconds) | Local, spiking | Not addressed; plain R-STDP can drift old weights | Our rule's family. The trace decides WHICH synapses can change, the third factor decides WHEN |
| Distal reward: dopamine acting on STDP traces with slow kinetics; random activity during the wait does not corrupt learning | Izhikevich 2007 | Local, spiking | Not addressed | Credit can reach the right units seconds later |
| **Reward must be reward minus expected reward, per stimulus (a critic)**, or the unsupervised term dominates | **Fremaux, Sprekeler & Gerstner 2010** | Local plus one critic signal; spiking | With a critic, several tasks can be learned (their claim) | **Leading hypothesis for "units become an answer bias"** |
| e-prop: eligibility traces plus a learning signal approach BPTT in recurrent spiking networks | Bellec et al. 2020 | Local in time; needs a broadcast learning signal | Not addressed | Already the project's invariant. Gives per-unit credit where R-STDP gives one scalar |
| Burst-dependent plasticity: apical bursts carry a teaching signal down a hierarchy | Payeur et al. 2021 | Local, spiking, dendritic | Not addressed | Unit-specific credit without a global scalar |
| Winner-take-all plus STDP plus adaptive threshold: lateral inhibition makes units specialise | Diehl & Cook 2015 | Local, spiking | Not stated in the abstract | WTA is a selection mechanism: only the winners learn |
| Context-dependent gating: a context signal silences about 80% of hidden units, **chosen at random per task, so it needs the task identity**; combined with synaptic stabilisation | Masse, Grant & Freedman 2018 (full text) | Gating is simple and local; stabilisation (SI/EWC) is not spiking-native | Gating alone does not support continual learning (61.4% over 100 permutations), 95.4% with SI or EWC added | Gating is selection imposed from outside, at random. Luan's goal needs the subset to be CHOSEN |
| Hebbian context gating: a Hebbian step strengthens links from task units to hidden units, so the gated subset is learned, not random | Flesch et al. 2023 (abstract) | The Hebbian step is local, but it sits on top of SGD | Two tasks learned in sequence without forgetting (their claim) | The closest found to a CHOSEN subset. Not spiking, not fully local |
| Reward-modulated Hebbian readout over a generic recurrent or reservoir circuit, which works when stochastic variations correlate with reward | Hoerzer et al. 2014; Legenstein, Pecevski & Maass 2008 (analytic conditions for when R-STDP succeeds) (abstracts) | Local, spiking (Legenstein) | Not addressed | The closest precedent to "a fixed unit pool plus a reward readout". Exploration noise on candidate units may be required |

Gap the literature leaves open: none of these rules alone chooses a SET of existing units for a new problem. They give
credit to units that are already active. The selection has to come from something that sets who is active (WTA,
gating, excitability) or from an outer loop that tries sets (section 3).

## 2. Question 2: grow only when needed, and how "existing capacity is insufficient" is tested

| Method | The test for growing | Local? Spiking? | Forgetting |
|---|---|---|---|
| Progressive nets (Rusu et al. 2016) | None: one new column per task, lateral links to all old ones | No (backprop) | "Immune to forgetting" (old columns frozen); growth super-linear in tasks (MNTDP's critique) |
| DEN (Yoon et al. 2018, full text) | **Selectively retrain existing units first; expand only "if the selective retraining fails to obtain desired loss below set threshold" tau**; prune unneeded new units; split units that drift more than sigma | No (backprop) | Splitting drifted units and timestamping them limits semantic drift |
| GWR, a network that grows when required (Marsland et al. 2002) | **Add a node "whenever the network in its current state does not sufficiently match the input"**: grows fast on new data, stops once matched | Local (competitive learning); not spiking in the paper | Old nodes stay where they are |
| ART (Grossberg 2013 review) | **Vigilance:** if the best category's match is below vigilance, search on, then create a new category | Local; the review claims laminar and spiking versions | "Fast, incremental, and stable" learning |
| Neurogenesis deep learning (Draelos et al. 2017) | Add neurons to deep layers for new information (test details not in the abstract) | No | Preserves old representations (their claim) |
| LMC (Ostapenko et al. 2021, full text) | **Per-module relevance score; a sample is an outlier if its z-score exceeds z', and a module is added** | Local per module; not spiking | Old modules are not overwritten |
| Mendez & Eaton 2021 (full text) | Two stages: **assimilate** a new task by combining frozen components, then **accommodate**; add a component via expansion when it helps | No (backprop) | Separating the stages handles the stability-plasticity trade-off (their evaluation) |

The performance-based test (DEN, Mendez & Eaton, MNTDP) matches "grow only if existing ones cannot solve it", because
it asks the real question: did reuse reach the bar? But every cited performance test uses retraining or validation
loss under backprop, so none is local as published. The match-based test (GWR, ART, LMC) is cheap and local, but it
grows on novel inputs that existing units could still solve in combination. That is the "grows when it should reuse"
failure the row exists to fix. Match-based tests stay useful as a cheap pre-filter.

A local performance test (my proposal, from the debate round): grow only if the critic's expected reward for the new
stimulus, computed over the candidate set, stays below a bar for N trials. It must not mistake slow for impossible:
with the 7x slowdown, a slow-but-solvable problem would otherwise trigger growth. It owes that red (section 5).

## 3. Question 3: compositional reuse, routing over a module library, and measuring composition

- **Mendez & Eaton 2021:** a new task is first solved by learning only "how to best combine existing components", and
  the components are adapted afterwards. This is Luan's sequence: select a set, combine, then change or grow.
- **MNTDP (Veniat et al. 2021):** "learning a task reduces to figuring out which past modules to re-use, and which new
  modules to instantiate". A task-driven prior searches the ways to combine modules. Only new modules train, so old
  tasks are not forgotten by construction. Paths are compared by validation loss.
- **LMC (Ostapenko et al. 2021):** each module carries a local structural component that scores its relevance to the
  input. Composition happens layer by layer from local scores, with no task identity. The most local selector found,
  and the closest to what a spiking engine could do.
- **How composition is measured, versus feature reuse: CTrL (Veniat et al. 2021, full text).** Five streams, each
  ending in a probe task:
  - S- (direct transfer): the last task is the first one again with much less data. Does the learner reuse the
    relevant old solution? **This is our "reused words" case**; the 7x slowdown is a failure on it.
  - S+ (knowledge update): the last task is the first with more data. Little transfer needed.
  - S-in and S-out: the same task with a shifted input or output distribution.
  - S-pl (plasticity): all tasks unrelated. Can the learner still learn, and does it transfer wrongly?
  - S-long: 100 tasks, for scalability.
  - Transfer is scored against a learner meeting the probe task first. Memory and compute are reported for the whole
    stream and should grow sub-linearly in tasks.
  CTrL shows THAT transfer happened. Which units carried it needs a per-unit neuter on the selected old units: if
  removing them costs the new task, they were composed, not just correlated (P8 item 3).

## 4. Question 4: biology of assembly recruitment and reuse

- **Allocation by relative excitability (Yiu et al. 2014):** neurons with raised excitability just before training are
  recruited to the fear memory trace, and activating them alone retrieves the memory.
- **Competition between engrams (Rashid et al. 2016):** excitability-based competition co-allocates overlapping neurons
  to events close in time and separates events far apart.
- **Shared ensembles link memories close in time (Cai et al. 2016):** CA1 ensembles for two contexts overlap more
  within a day than across a week, and the overlap transfers fear between contexts. Older mice, with lower
  excitability, lose it.
- **Engram review (Josselyn & Tonegawa 2020):** intrinsic excitability and synaptic plasticity together decide which
  cells become an engram.

Inferred, not a source's claim: in biology the "which set" decision is made by excitability before the learning rule
runs, and the rule consolidates it. A spiking engine could do the same by raising the excitability of a candidate set
(scored by eligibility or relevance) for the duration of a new problem, so R-STDP lands on it. Biology also shows the
hazard: co-allocation links memories, which helps composition but can transfer the wrong association (Cai's fear
transfer).

## 5. P8: what each idea would owe before it is credited

P8 applies: each idea, if adopted, is a mechanism whose output decides what the brain learns. A literature precedent
is not evidence; each is a hypothesis, credited only at measurement.

0. **Define the counts first.** The testbed figure is runs: usable candidates exist in 51 of 64 runs, and the rule
   uses them in 3 of those runs. "Usable" needs a stated definition. If it is an offline probe with signed weights, refit
   it with non-negative weights too: a readout limited to excitatory weights may be unable to form that combination at
   all, which would be a sixth cause. Report both counts.
1. **Per-stimulus reward baseline (critic) for the R-STDP readout.**
   - Pre-measurement (decides whether this is even the cause): the per-unit eligibility and covariance/mean-reward split
     from section 6.
   - Measure: runs in which usable units are used (today 3 of 51) and answer-bias rate, with and without the baseline,
     same seeds. Per-unit attribution: which units the critic run recruited.
   - Reachable red: replace the per-stimulus baseline with a global one (or none). If Fremaux et al. apply, the bias
     returns. If it does not, the hypothesis is wrong for our engine.
   - Control: shuffle the critic's stimulus labels, so the baseline has the right size but no stimulus information.
   - P1 note: a per-stimulus lookup table is a hard-coded form. Fremaux et al. call for a critic that predicts expected
     reward for arbitrary stimuli, so it should be learned.
2. **Select-then-grow with a local performance test.**
   - Measure: growth events per new problem, accuracy on CTrL-style S- and S-pl probes.
   - Reds: a problem solvable only by combining existing units must not grow; a problem no existing set solves must
     grow; **a slow-but-solvable problem must not grow** (guards against the 7x slowdown reading as "cannot solve").
   - Control: a random grow/no-grow choice at the same rate, which tests the decision itself. Growing on every problem
     would not test it.
3. **Excitability bias on the selected set.**
   - Measure: share of R-STDP weight change landing on the selected set; transfer on S-.
   - Reds: bias a random set of the same size; and add the same amount of activity to a matched set of silent units.
     If transfer does not change, the selection did nothing; if the silent-unit arm matches, it was just extra
     activity.
4. **Zero forgetting.** Re-test old problems after every new one. Red: unfreeze old weights, so forgetting must appear
   and prove the test is sensitive.
5. Each null names its scale (units, ticks, seeds) per the P8 amendment.

Disclosure: 5 sources read in full (DEN, MNTDP/CTrL, Mendez & Eaton, LMC, Masse et al.), 18 as abstracts only. The
Fremaux headline rests on its abstract; the abstract mentions "block-based learning paradigms" without saying what it
concludes. If the testbed presents one problem at a time, a global running average may already act as a per-task
baseline, which would weaken that cause. Resolve it from the full text before the design leans on it. The
engine-side readings (each cause applied to our rule, the excitability analogue) are mine, not the sources'. I have
not read the engine's readout code and could not re-check the 51/64 and 7x numbers.

## 6. Review and debate round

One independent adversarial reviewer (a separate model session, read-only) checked the draft against the sources
and challenged the reasoning. Verdict: CHALLENGE on reasoning; facts confirmed (Fremaux 2010 quotes, DEN's growth
test, CTrL's streams, Masse's 80%). I re-opened the three sources it added and confirmed their abstracts. Folded:

- **Units and runs were mixed up** in section 5. Fixed (item 0).
- **The freeze recommendation contradicted the measured 7x slowdown.** Withdrawn until cause D is measured (section 0
  item 3).
- **The headline was one cause among several, unranked.** Ranked list (the reviewer's ranking; it has not read the
  engine, so B, C and D are conditional), each with the measurement that separates it:

  | Cause | Test on the testbed |
  |---|---|
  | A. Candidate units barely fire on the new input, so eligibility is near zero | Summed eligibility per candidate on new-problem trials, used vs unused units |
  | B. Uncentred reward (Fremaux et al. 2010) | Split each logged weight change into the covariance term Cov(R, e) and the mean-reward term E[R]E[e], per unit. Bias with a dominant mean term supports B |
  | C. An old strong output (or a winner-take-all readout) wins, so the trace pairs candidates with the wrong answer | Share of trials won by the previously dominant output; force the correct output and see whether candidate-to-correct weights grow |
  | D. The protection mask freezes the needed synapses | Overlap between the mask and the candidate-to-correct synapses; release only those and re-measure the 7x |
  | E. Weights pinned at their bounds, or a trace shorter than the reward delay | Fraction of weights at a bound; reward delay against the trace time constant |

- **Performance tests as published are not local.** Added the critic-plateau proposal and its slow-but-solvable red
  (section 2).
- **Missed literature:** Hoerzer et al. 2014, Legenstein et al. 2008, Flesch et al. 2023. Added (section 1).
- **Weak controls:** forced growth replaced by a matched-rate random decision; silent-unit arm added to the
  excitability red (section 5).
- **Masse overstated:** random gating needs task identity, and gating alone fails over 100 tasks. Fixed. CTrL's
  S-long added.

Not covered by either round: mixture-of-experts gating, options, and continual learning in reservoir readouts. Nothing
was opened on those, so nothing is claimed.

## 7. Sources (opened via webgrab)

Full text:
- Yoon, Yang, Lee & Hwang (2018). Lifelong learning with dynamically expandable networks. ICLR.
  https://arxiv.org/abs/1708.01547
- Veniat, Denoyer & Ranzato (2021). Efficient continual learning with modular networks and task-driven priors (CTrL).
  ICLR. https://arxiv.org/abs/2012.12631
- Mendez & Eaton (2021). Lifelong learning of compositional structures. ICLR. https://arxiv.org/abs/2007.07732
- Ostapenko, Rodriguez, Caccia & Charlin (2021). Continual learning via local module composition. NeurIPS.
  https://arxiv.org/abs/2111.07736
- Masse, Grant & Freedman (2018). Alleviating catastrophic forgetting using context-dependent gating and synaptic
  stabilization. PNAS. https://arxiv.org/abs/1802.01569 (PubMed https://pubmed.ncbi.nlm.nih.gov/30315147/)

Abstracts only:
- Fremaux, Sprekeler & Gerstner (2010). Functional requirements for reward-modulated STDP. J Neurosci.
  https://pubmed.ncbi.nlm.nih.gov/20926659/
- Fremaux & Gerstner (2016). Neuromodulated STDP, and theory of three-factor learning rules. Front Neural Circuits.
  https://pubmed.ncbi.nlm.nih.gov/26834568/
- Gerstner, Lehmann, Liakoni, Corneil & Brea (2018). Eligibility traces and plasticity on behavioral time scales.
  Front Neural Circuits. https://pubmed.ncbi.nlm.nih.gov/30108488/
- Izhikevich (2007). Solving the distal reward problem through linkage of STDP and dopamine signaling. Cereb Cortex.
  https://pubmed.ncbi.nlm.nih.gov/17220510/
- Bellec et al. (2020). A solution to the learning dilemma for recurrent networks of spiking neurons. Nat Commun.
  https://pubmed.ncbi.nlm.nih.gov/32681001/
- Payeur, Guerguiev, Zenke, Richards & Naud (2021). Burst-dependent synaptic plasticity can coordinate learning in
  hierarchical circuits. Nat Neurosci. https://pubmed.ncbi.nlm.nih.gov/33986551/
- Diehl & Cook (2015). Unsupervised learning of digit recognition using STDP. Front Comput Neurosci.
  https://pubmed.ncbi.nlm.nih.gov/26941637/
- Rusu et al. (2016). Progressive neural networks. https://arxiv.org/abs/1606.04671
- Marsland, Shapiro & Nehmzow (2002). A self-organising network that grows when required. Neural Netw.
  https://pubmed.ncbi.nlm.nih.gov/12416693/
- Grossberg (2013). Adaptive resonance theory. Neural Netw. https://pubmed.ncbi.nlm.nih.gov/23149242/
- Draelos et al. (2017). Neurogenesis deep learning. https://arxiv.org/abs/1612.03770
- Yiu et al. (2014). Neurons are recruited to a memory trace based on relative neuronal excitability immediately before
  training. Neuron. https://pubmed.ncbi.nlm.nih.gov/25102562/
- Rashid et al. (2016). Competition between engrams influences fear memory formation and recall. Science.
  https://pubmed.ncbi.nlm.nih.gov/27463673/
- Cai et al. (2016). A shared neural ensemble links distinct contextual memories encoded close in time. Nature.
  https://pubmed.ncbi.nlm.nih.gov/27251287/
- Legenstein, Pecevski & Maass (2008). A learning theory for reward-modulated STDP with application to biofeedback.
  PLoS Comput Biol. https://pubmed.ncbi.nlm.nih.gov/18846203/
- Hoerzer, Legenstein & Maass (2014). Emergence of complex computational structures from chaotic neural networks
  through reward-modulated Hebbian learning. Cereb Cortex. https://pubmed.ncbi.nlm.nih.gov/23146969/
- Flesch et al. (2023). Modelling continual learning in humans with Hebbian context gating and exponentially decaying
  task signals. PLoS Comput Biol. https://pubmed.ncbi.nlm.nih.gov/36656823/
- Josselyn & Tonegawa (2020). Memory engrams: recalling the past and imagining the future. Science.
  https://pubmed.ncbi.nlm.nih.gov/31896692/
