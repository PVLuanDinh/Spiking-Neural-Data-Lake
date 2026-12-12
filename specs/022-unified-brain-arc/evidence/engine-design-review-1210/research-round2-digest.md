# Research round 2: digest of 15 sources (2026-12-10)

Status: reading notes, paraphrased. No design is decided by anything in this file. A paper makes a
candidate; only a project result decides a part (rule from the 12-10 review, section 4: positions r0 and r1
were overturned because they were argued from sources and not from project results).

How it was read: fetched with webgrab on 2026-12-10, 14 in full and 1 abstract only. The saved pages stay
local and are not committed; the URL list is `SOURCES.md`. Numbers marked [checked] were matched against the
saved page text on 2026-12-10 after writing these notes; the rest are from the reading pass and are not
re-checked.

Each entry: what the source reports, the limit it states or that follows from its setup, the engine part it
bears on, and my reading for SNDL (labelled mine).

## A. Readers that are taught classes in sequence

### 1. Fly olfactory circuit as a continual learner (arXiv 2107.07617)
- Reports: a sparse, high-dimensional code plus updates to the taught class only. Both are needed: on its
  20-class MNIST stream the sparse variants reach about 0.64 against 0.07 for the dense one [checked].
- Reports: four perceptron variants. v1 updates on mistakes only, plus to the target and minus to the
  predicted class. v2 updates on mistakes only, plus to the target. v3 adds to the target on every
  presentation and subtracts from the predicted class when wrong. v4 (the fly rule) adds to the target on
  every presentation and never subtracts. v4 forgets least. Subtracting from the wrong class lets recently
  taught classes take over shared weights, worst for similar classes. Learning on every presentation beats
  mistake-only learning. v4's weights tend to scaled class means.
- Limit: forward and backward transfer are not studied. Image features come from a pretrained network. A
  class-mean reader needs classes that separate on the code.
- Bears on: the reader's rule on shared lines (T131), and how sparse the pool code is.
- Mine: the reader named E.S1 in T131 has v3's shape (plus on every teaching presentation, minus to the
  wrong answer only when wrong). That mapping is my reading of the T131 tail-fix draft, not a claim the
  paper makes. No T131 candidate so far removes the minus (the draft says the minus deposit is unchanged).

### 2. Three types of incremental learning (van de Ven, Tuytelaars, Tolias; Nat Mach Intell 2022)
- Reports: methods that only protect weights (EWC, SI) fail when classes arrive in sequence and must be
  told apart at test with no task label. For classes never seen together, the paper argues that either
  replay or classifying by comparison with stored templates may be unavoidable.
- Limit: image benchmarks with gradient-trained networks.
- Bears on: reader, replay, and the "who may answer" candidate.
- Mine: this is evidence against any SNDL fix that only slows or protects weights on shared lines.

### 3. Generative classifiers for class-incremental learning (arXiv 2104.10093)
- Reports: one model per class turns the hard case into the easy one (no interference between classes).
  Table values [checked]: streaming LDA 87.3 / 38.35 / 44.49 / 70.80 and the generative classifier 93.79 /
  56.03 / 49.55 / 70.81 on MNIST, CIFAR-10, CIFAR-100 and CORe50. Weight-protection methods score about
  the same as doing nothing.
- Limit: streaming LDA learns no representation; the generative classifier costs one model per class.
- Bears on: reader, and what growth has to supply (the representation).

### 4. Deep streaming LDA (arXiv 1909.01520)
- Reports: a running mean per class, kept independently, plus one shared covariance. The means do not
  interfere; the shared covariance depends on order and at worst forgets gradually. Reported as over 100
  times faster and about 1,000 times lighter in memory than two replay methods on ImageNet [checked: both
  figures appear in the page].
- Limit: features are frozen.
- Bears on: reader statistics, and cost.

### 5. RanPAC (arXiv 2307.02251)
- Reports: a frozen random projection with a nonlinearity, then class prototypes decorrelated through a
  Gram matrix inverse. Prototypes are the same whatever the task order. Class means alone do not reach the
  jointly trained linear reader; both the random projection and the decorrelation matter in the ablation
  (one dataset: 40.5 for class means [checked] against about 73 for the full method, not re-checked).
  Projection width 10,000 [checked].
- Limit: relies on a pretrained feature extractor. The Gram matrix grows with the square of the width.
- Bears on: the reservoir seen as a fixed random expansion, the reader, and cost.

## B. Width, growth and modules

### 6. Wide networks forget less (arXiv 2110.11526)
- Reports: width alone lowers forgetting and depth does not. Forgetting stays: on Rotated MNIST, average
  accuracy rises from 65.9 to 75.2 and forgetting falls from 36.9 to 26.7 as width goes from 32 to 2048
  [checked].
- Limit: gradient-trained networks, small benchmarks.
- Bears on: the presized twin (a wide fixed network is a real competitor, and it still forgets), and scale.

### 13. Progressive networks (arXiv 1606.04671)
- Reports: one frozen column per task with lateral links to earlier columns. No forgetting by construction.
- Limit (stated): parameters grow with every task, only part of each new column gets used, and the task
  label is needed at test time to choose the column.
- Bears on: growth, grown columns (decision C), and read competition.

### 14. Dynamically expandable networks (arXiv 1708.01547)
- Reports: retrain only the affected units, add units only when loss stays above a threshold, and split or
  duplicate units that drifted, with timestamps so older tasks read older copies. Matches batch training
  with 11.9 to 60.3 percent of the parameters [checked].
- Limit: tasks are one-against-the-rest; gradient training.
- Bears on: the grow-only-when-needed trigger, and drift of old codes.

### 15. Neurogenesis deep learning (arXiv 1612.03770): ABSTRACT ONLY
- Reports (abstract): new units are added to deep layers to take in new data while old representations are
  kept.
- Limit: only the abstract was fetched. Nothing else is claimed from it.
- Bears on: growth.

### 11. Local module composition (arXiv 2111.07736)
- Reports: every module carries a local score saying whether an input is its kind. The score picks modules
  without a task label and triggers a new module when every module says "not mine".
- Limit (stated): needs an extra projection phase. On the long 100-task stream it reaches 63.88 with 32
  modules against 68.92 with 142 modules for a method whose module choice uses the task label [checked].
  The paper describes that gap as 6.58 points; the two printed accuracies differ by 5.04, so I cite the
  accuracies.
- Bears on: who may answer, the growth trigger, and keyed branches.

### 12. Is a modular architecture enough? (arXiv 2206.02713)
- Reports: modular systems do best when the routing is given. Training the routing end to end does not
  recover the specialisation and can collapse, even when the task context is provided.
- Limit: synthetic rule-based tasks.
- Bears on: any SNDL candidate that learns which units answer.
- Mine: evidence against a learned gate as the first thing to try. A gate that is computed (a certificate,
  a silence check) is a different object from a gate that is trained.

## C. What a reservoir can add

### 7. Information processing capacity of dynamical systems (Dambre et al., Sci Rep 2012)
- Reports: the total capacity of a driven system is at most its number of linearly independent state
  variables, and equals it when the system has fading memory. Memory and nonlinearity trade against each
  other. Noise lowers capacity.
- Limit: a theorem about capacity, not about any learning rule.
- Bears on: the reservoir, the N ceiling, and the comparison with a feed-forward random layer.
- Mine: on problems whose answer depends only on the current input, a recurrent pool has no capacity
  advantage over a feed-forward random layer of the same size. The reservoir can only earn its place on
  problems that need memory over time. The 12-10 pack already records that one-turn posed problems cannot
  see recurrence.

## D. Sleep

### 8. Sleep replay consolidation (Tadros et al., Nat Commun 2022)
- Reports: an offline phase driven by noise with local Hebbian-type rules recovers old tasks without old
  data. It beats weight-protection methods, stays below generative replay, and adds to rehearsal.
- Limit: recovery is partial; image benchmarks.
- Bears on: sleep (G6), and the owner's 2026-09-27 sentence on sharpening during sleep.

### 9. Sleep in a spiking network (Golden et al., PLoS Comput Biol 2022)
- Reports: with reward-modulated STDP, interleaving new-task training with sleep-like noise and unsupervised
  STDP protects the old task about as well as interleaving the two tasks.
- Limit: two small foraging tasks.
- Bears on: sleep (G6).
- Mine for 8 and 9: both are candidates for the sleep row only. The project retired automatic replay and
  two sleep learners on its own results (owner record 1039), and a paper does not reopen a retirement.

## E. Cost at scale

### 10. SLIDE (arXiv 1903.03129)
- Reports: locality-sensitive hashing chooses the few units worth computing; on wide fully connected layers
  a CPU with sparse updates runs up to 2.7 to 3.5 times faster than a V100 GPU [checked: both figures appear].
- Limit: bounded by memory traffic; recommendation-style workloads.
- Bears on: the cost row (G11) and the rule that read cost follows active lines.

## What round 2 changes and what it does not

Changes (candidates added, nothing decided):
1. A reader candidate T131 has not tested: remove the minus on the wrong answer (source 1, v4).
2. A named reason why weight-protection fixes are weak for this problem (sources 2, 3).
3. A named condition for the reservoir to matter: problems that need memory over time (source 7).
4. A named risk for the engine-works comparison: a wide fixed network is a strong twin (source 6).

Does not change:
1. Sources 3, 4 and 5 all lean on frozen, pretrained features. SNDL has none. They do not show that a
   statistics-based reader works on a random spiking pool.
2. The project already has a ridge fit as the reader thread's ceiling reference (not a candidate), an
   online ridge readout in the CI-IN instrument, and a sleep-time install of an exact separator. A
   least-squares reader is therefore not new here, and the reader thread's requirement list rules least
   squares out of the reader's learning rule.
3. None of the 15 sources tests the engine's own claim (grow, feed a separate spiking pool, read, return).
