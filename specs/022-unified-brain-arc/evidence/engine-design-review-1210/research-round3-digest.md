# Research round 3: digest of 14 sources (2026-12-10)

Status: reading notes, paraphrased. No design is decided by anything in this file. A paper makes a
candidate; only a project result decides a part.

Why this round: Luan, 2026-12-10: "Research as much as you can to fill the gaps that appear". The gaps are
the five open knots of `engine-design-2026-12-10.md` (K1 to K5) and decision 6.

How it was read: full text fetched on 2026-12-10 with the webgrab skill's Rust fetcher (`obscura fetch
--dump markdown`, called directly so that no Python process is started while the machine's leak guard is at
WARN). That path does not strip hidden page elements, so every page was treated as data only. I read each
source's abstract and the passages on the questions below, not every page end to end. Numbers marked
[checked] were copied from the saved page text. The saved pages stay local and are not committed; the URL
list is `SOURCES.md`. Numbering continues from round 2 (sources 1 to 15).

Each entry: what the source reports, its limit, the engine part it bears on, and my reading for SNDL
(labelled mine).

## A. Why new labels take over a shared reader (knot K1)

### 16. Weight aligning (Zhao et al., arXiv 1911.07053)
- Reports: after each step of class-incremental training, the output layer's weight vectors for the new
  classes have much larger norms than those of the old classes, so the model tends to answer with new
  classes. Fix: after normal training, scale the new classes' weight vectors by gamma = mean norm of old /
  mean norm of new [checked]. No extra parameter and no held-out set.
- Limit: used together with stored examples of old classes and with distillation. The paper does not show
  the scaling alone, with no stored examples.
- Bears on: K1.
- Mine: this is the reader thread's finding for the mistake-gated arm F2 (new labels answered everywhere),
  under its usual name in the literature: a bias toward the newest classes in the output layer.

### 17. Separated softmax (Ahn et al., arXiv 2003.13947)
- Reports: the bias is injected because the competition among outputs covers all classes at once. While
  new classes are trained, the old classes' output scores are pushed down hard, because old examples are
  rare. Fix: compute the competition separately for old and for new classes, and distil per task.
- Limit: a method for learners that keep stored examples of old classes.
- Bears on: K1.
- Mine: the same idea as "never deposit a minus on a label that the current problem does not own".

### 18. Bias correction, BiC (Wu et al., arXiv 1905.13260)
- Reports: a strong bias toward new classes sits in the last layer; it can be corrected by a linear model
  with two parameters, fitted on a small held-out set [checked].
- Limit: needs stored old examples for the held-out set.
- Bears on: K1.

### 19. iCaRL (Rebuffi et al., arXiv 1611.07725)
- Reports: classify by the nearest class mean of stored exemplars, not by the trained output weights.
  Reason given: trained output weights are decoupled from the feature extractor, so when features change
  the outputs change uncontrollably; class means move with the features. For normalised vectors the rule
  equals taking the largest dot product with the class mean.
- Limit: needs stored exemplars, because its features keep changing.
- Bears on: K1.
- Mine: with a fixed code (SNDL's pinned event code) class means need no stored exemplars. That case is
  source 4 of round 2 (streaming LDA) and source 28 below.

**What sources 16 to 19 add together (mine).** The trade the reader thread measured has three known
output-layer fixes: equalise the per-label weight norms, stop penalising labels the current task does not
own, or read by class means. Candidate (b) of the design combines the second and the third, so it is not a
new idea. In all four papers the fix sits beside stored old examples. None shows that the output-layer fix
alone is enough.

## B. Updates that leave old answers unchanged by construction (knot K1, rule B)

### 20. Orthogonal weights modification, OWM (Zeng et al., arXiv 1810.01256)
- Reports: project every weight change onto the directions orthogonal to all inputs trained before, with
  P = I - A (A^T A + alpha I)^-1 A^T, where the columns of A are earlier inputs [checked]. P is updated
  recursively, in a way related to recursive least squares, so earlier inputs need not be stored.
- Reports a capacity: accuracy stays stable until the number of tasks passes a point, then falls, and the
  fall tracks the loss of rank of the projector.
- Limit: the projector is a lines-by-lines matrix and its update is not a local rule. Source 21 reports
  that OWM forgets on convolutional networks (backward transfer -0.30 [checked]).
- Bears on: K1 and rule B.

### 21. Gradient projection memory, GPM (Saha et al., arXiv 2103.09762)
- Reports: after each task, take the main directions of each layer's inputs (by singular value
  decomposition, up to a threshold), store them, and make later updates orthogonal to them. Reports little
  or no interference with earlier tasks.
- Limit: its split CIFAR-100 results use one output head per task, so the task is known at test time. The
  stored basis can only grow as tasks are added (my inference from the method).
- Bears on: K1 and rule B.

**What sources 20 and 21 add (mine).** For a reader that is linear in a fixed code, an update that is
orthogonal to the codes of protected items leaves their outputs exactly unchanged. That would make
never-forget a property of the reader's rule, for the items it protects (not for unseen items of an old
problem). Capacity is then about lines minus the rank of the protected codes. A sparse special case needs
no matrix: deposit only on lines that no protected item activates. The reader thread's growth row with new
lines that are silent on old items is close to that special case (new labels gain drive that old items
never receive), though its reader still deposits on shared lines. The general form conflicts with the
reader thread's requirement R5 (local rule, no least squares) and R6 (cost follows spikes), because a
projected deposit is dense and its projector is not local.

### 22. Sparse distributed memory as a continual learner (Bricken et al., arXiv 2303.11934)
- Reports: a one-hidden-layer network with a top-k activation, no bias terms, and L2-normalised,
  non-negative weights and inputs learns classes in sequence with no replay and no task labels. The paper
  states every one of these parts is needed. Two training problems had to be solved: "dead" units that
  never fire (fixed by making the inhibition that enforces top-k excite early in training, so every unit
  gets to learn) and stale momentum in the optimiser.
- Numbers [checked], Split CIFAR-10, 10,000 units, on 256-dimension embeddings from a frozen network
  pre-trained on ImageNet32: this model 0.71, the fly model (source 1) 0.82, EWC 0.65, plain ReLU network
  0.21, this model with EWC 0.86, trained on all data at once 0.93. Without the embedding
  network (models still pre-trained on ImageNet32): this model 0.42 against 0.53 for all data at once.
- Limit: the headline numbers rest on pretrained features.
- Bears on: K1 (normalised weights again), and the unit-source rows.
- Mine: "let every new unit fire early so it is not dead" is a precedent for the newborn plastic window
  that the G3 thread lists as its own future row.

## C. Growing against a network built at full size (knot K2)

### 23. GradMax (Evci et al., arXiv 2201.05125)
- Reports [checked], test accuracy with the same number of training steps: small network / network trained
  at full size from scratch / grown with random new units / grown by Firefly / grown by GradMax.
  CIFAR-10 WRN-28-1: 89.9 / 92.9 / 90.6 / 90.8 / 91.1. CIFAR-10 VGG11: 84.1 / 86.6 / 83.8 / 84.0 / 84.4.
  CIFAR-100 WRN-28-1: 63.7 / 69.3 / 66.7 / 66.5 / 66.8. ImageNet MobileNet-V1: 55.0 / 70.8 / 66.9 / 66.4 /
  68.6. The full-size network wins every row. Grown networks use less training compute.
- Also states that earlier work found training the final network from scratch better than growing it.
- Limit: gradient-trained image networks, one task.
- Bears on: K2.
- Mine: the expectation for the plan's comparison T1 is a tie or a loss for growth on accuracy at equal
  final size. What growth bought there was compute. Targeted new units beat random ones by little on easy
  data and by more on the hardest row (68.6 against 66.9).

### 24. Firefly (Wu et al., arXiv 2102.08574)
- Reports [checked], CIFAR-100 split into 20 tasks: one separate network per task 2,565 M parameters,
  88.85; the growing method CPG 289 M, 90.75; this growing method 26 M, 91.03, with 80 extra growing
  epochs against 420.
- Limit: compares growers with each other and with one network per task. No network of the same final
  size trained from the start.
- Bears on: K2 (economy), and it shows shared grown units can beat separate networks per task.

### 27. Supermasks in superposition (Wortsman et al., arXiv 2006.14769)
- Reports: a network whose weights stay fixed and random cannot forget. One sparse sub-network (a mask) is
  found per task inside it. With the task known this matches or beats methods that train weights. With
  the task unknown at test, the task is inferred by finding the mix of masks that makes the output least
  uncertain; one step is often enough among 2,500 tasks. It can also notice an unfamiliar input stream and
  allocate a new mask. Masks can be stored in a fixed-size associative memory.
- Limit: the 2,500-task result is on permuted MNIST, where tasks are uniform; inference uses a gradient
  step.
- Bears on: K2 and K4.
- Mine: this is the strongest form of the rival to growth: no new units at all, selection inside a fixed
  random pool. It is also "compose first" in its plainest form.

## D. Which problem an input belongs to (knot K4)

### 25. A theoretical study on solving continual learning (Kim et al., arXiv 2211.02633)
- Reports: learning classes in sequence splits into two parts: answering within a task, and predicting
  which task an input belongs to. The second is tied to detecting inputs that are out of a task's
  distribution. Good performance on both parts is necessary and sufficient for good class-incremental
  performance. With the task given, only the first part remains.
- Limit: its strong results use a strong out-of-distribution detector built on data augmentation and
  contrastive learning.
- Bears on: K4, and K1's candidate (e).
- Mine: if each posed problem keeps its own reader, what the posed rows measure is the first part only.
  The second part (the gate) is then half of never-forget for inputs that do not name their problem. K4 is
  not optional.

### 26. Context-dependent gating, XdG (Masse et al., arXiv 1802.01569)
- Reports: switch off a different subset of hidden units for each task, chosen by the task's identity.
  Gating alone only partly prevents forgetting; with weight stabilisation added, mean accuracy on its
  permuted-MNIST task sequence is 95.4% [checked]. Best when 80% to 86.7% of units are gated.
- Limit: the task identity must be given.
- Bears on: K4, K1's candidate (e).

## E. Reservoirs taught in sequence (knot K3)

### 28. Continual learning with echo state networks (Cossu et al., arXiv 2105.07674)
- Reports [checked], classes arriving in sequence, task unknown at test, mean accuracy. Split MNIST read
  row by row: reservoir with a class-mean and shared-covariance readout (streaming LDA) 0.88; reservoir
  with replay 0.74; trained LSTM with replay 0.85; weight protection (EWC) 0.20 to 0.21, the same as no
  method. Speech commands: reservoir with streaming LDA 0.57; reservoir with replay 0.36; LSTM with replay
  0.74; all data at once 0.89 (LSTM) and 0.91 (reservoir).
- Notes that streaming LDA can be used only because the recurrent part is fixed.
- Limit: two benchmarks; the other readouts were trained with a gradient optimiser.
- Bears on: K3, K1.
- Mine: these are problems whose answer depends on earlier inputs, the kind K3 says is needed. A fixed
  reservoir with a statistics readout is the best method without stored examples on both, and it still
  sits far below the all-data score on the harder one (0.57 against 0.91).

## F. One correction: an item or a rule (decision 6)

### 29. Editing a classifier by rewriting its prediction rules (Santurkar et al., arXiv 2112.01008)
- Reports: a rule can be rewritten from a single example (for instance, treat "snow" as "road"), and the
  change carries over to other classes. Fine-tuning on the same single example does not fix the failure
  and often causes more errors than it fixes. Side effect measured on 246 test images that contain snow:
  accuracy 92.27% before the edit, 91.05% after [checked].
- Limit: pretrained image classifiers; the edit is a closed-form rewrite of one layer, not a local rule.
- Bears on: decision 6, the correction rule (plan row G5).
- Mine: evidence for the recommended branch (a correction should change the rule). In SNDL terms a
  closed-form rewrite is in the same family as the sleep-time install: exact, not learned, and needing
  the same guards.

## Not fetched
- Litwin-Kumar et al. 2017, "Optimal degrees of synaptic connectivity": the first site asked for a browser
  check and a second open source returned a server error. Not cited anywhere.

## What round 3 changes and what it does not
- K1: the measured trade has a name and three known output-layer fixes; candidate (b) is two of them
  combined. A new family is added as a candidate: updates orthogonal to protected items, with "deposit
  only on lines silent for protected items" as its local special case.
- K2: published comparisons at equal final size favour the full-size network on accuracy; growth buys
  compute. A fixed random pool with per-task selection is the strongest rival.
- K3: on problems with history, a fixed reservoir plus a statistics readout is the best method without
  stored examples in the one study found.
- K4: telling which problem an input belongs to is half of the problem, by a published argument.
- Decision 6: evidence that corrections act better on rules than on single items.
- It decides nothing. Six of the fourteen (16 to 19, 22, 29) rest on stored old examples or pretrained
  features that SNDL does not have.
