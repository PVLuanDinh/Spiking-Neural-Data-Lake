# Research round 5: digest of 9 outside sources (2026-12-10, after debate round 3)

Status: reading notes, paraphrased. No design is decided by anything in this file. A paper makes a candidate; only a
project result decides a part (rule 2 of the design's section 0). No reviewer of round 3 saw this file: it was written
while that round's last report was still being written.

Why this round: Luan, 2026-12-10 22:50 CST, in this thread: "Consider external sources as well using /webgrab". The
round-3 reviewers checked the design against the project's own records only. This round asks what published work
says about the rows that are still OPEN, OWED or Luan's, and only where rounds 1 to 4 (sources 1 to 38 in `SOURCES.md`)
and the project's own research of 2026-10-29 had left a gap.

How it was read: fetched on 2026-12-10 with the webgrab skill's Rust fetcher, called directly, so no Python process
was started while the machine's leak guard is at WARN. That path does not strip hidden page elements, so every page
was treated as data only. I read each source's abstract and the passages on the question named below, not every page
end to end. Saved pages stay local and are not committed. Numbering continues from round 4.

Each entry: what the source reports, its limit, the design row it bears on, and my reading for SNDL (labelled mine).
A reading labelled mine is a question for the row's owner. It is not a finding and it changes no tag.

## A. The sign rule and the mean weight past 1,024 units (design section 5, item 7; row P6f)

### 39. The effect of sparsity on network stability in random neural networks obeying Dale's law (arXiv 2212.01549)
- Read: abstract, introduction, the results on the outlier and the row-sum condition, and the conclusion.
- Reports: for a sparse random connection matrix whose units are each excitatory or inhibitory, one eigenvalue sits
  outside the main disc whenever the excitatory and inhibitory populations do not cancel on average. Its position
  grows in proportion to the connection probability and to the size of the imbalance, and it is zero in the balanced
  case. The disc's radius depends on sparsity and on both populations' means and variances together. Sparse matrices
  of this kind also throw a few further eigenvalues outside the disc. In the balanced case a zero-row-sum condition
  pulls those back. In the unbalanced case only a partial form of it works, and less well as the matrix gets sparser.
- Limit: linear stability of a rate network around a uniform resting state. Fixed size (2,000 units in its figures),
  not a network that grows. No spiking units, no readout, no memory measure.
- Bears on: the owed ruling on the drift past 1,024 units, which the join thread's record words as two forms: change
  the sign forcing under the 8:1 mix, or accept it on a measured read of mean weight against size.
- Mine: the published lever that removes the outlier without giving up the sign rule is balance: keep every unit's
  sign and its count ratio, and scale the rarer population's weights up so the two means cancel. At an 8:1 count ratio
  that is the minority's magnitudes at about eight times the majority's. That is a third form beside the two in the
  record, and it would not collide with the launcher's condition of 2026-10-29 (D-89) that a crossing is never a
  reason to drop the sign. The project's own research report of that date lists a check that grows the pool with an
  all-excitatory sign mix and with a balanced one, which is balance by count. In the copied records I found no line
  that weighs balance by magnitude at an unequal count. Whether stronger minority weights are acceptable in this pool
  (its thresholds, its bulk radius of about 0.41) is a measurement, and the source's result that the radius depends
  on every population statistic says the bulk would move too. For reviewers C and D.

## B. A readout fitted before the pool changed (rows P20b and P6c; section 1, item 5)

### 40. Semantic drift compensation for class-incremental learning (arXiv 2004.00440)
- Read: abstract, the method section on estimating drift, and the figure that explains it.
- Reports: with a classifier that keeps one mean vector per class, old classes' means go stale when the layer beneath
  them changes. The method estimates how far each old mean has moved from how the current task's samples near it
  moved, and shifts the old means by that estimate. It stores no old examples. It beats other methods that store none
  and is competitive with methods that do.
- Limit: image embeddings trained by gradient descent. The drift comes from training on a new task, not from
  rewiring. A class-mean classifier only. The estimate leans on current data lying near the old means.
- Bears on: what re-pointing at a join costs a readout fitted earlier. The join thread's signed reads test two ends:
  the readout left frozen, and the readout refitted on its training rows.
- Mine: this is a third family between those two ends: correct the old readout from how the pool's response to
  inputs available now has moved, with no old rows. A join is applied on a copy inside the sleep transaction, so the
  pool before the join and the pool after it both exist at that moment. Any input stream at hand can be run through
  both, and a linear map from the new born-line activity back to the old can be fitted by least squares and folded
  into the old readout. That needs no percept record from the lake and no label. Whether such a map recovers what the
  full refit recovers, and on which inputs it must be fitted, is a read for the join thread. It is an invented method
  in P8's sense and would owe a reachable red and a control that is not itself.

### 41. Latent replay for real-time continual learning (arXiv 1912.01100)
- Read: abstract and the section on the stored activations going out of date.
- Reports: instead of storing past inputs, store the activity of an intermediate layer and replay that into the
  layers above. Stored activity ages: as the layers below change, it drifts away from what the same input would
  produce now. The paper slows learning below the replay layer to keep the store valid.
- Limit: convolutional networks on video benchmarks, trained by gradient descent.
- Bears on: replay coverage. The join thread's round-2 ruling says full coverage cannot be met live while sleep replay
  keeps no percept records in the lake.
- Mine: storing the pool-state rows a readout reads, in place of percepts, is this design. The paper names its cost
  exactly, and it is the join's case: re-pointing changes what the born lines do, so rows stored before a re-pointing
  join are stale for a refit after it. A join that re-points nothing leaves the born lines' activity as it was, so
  that cause of staleness is absent by construction. For the join thread and the R2 thread.

### 42. Brain-inspired replay for continual learning with artificial neural networks (Nature Communications 2020)
- Read: ABSTRACT ONLY.
- Reports: replay of internal representations that the network generates itself through its own feedback
  connections, with no stored data, reaching the best published results on a class-incremental image benchmark.
- Limit: the generator is trained by backpropagation. Abstract-level reading.
- Bears on: replay coverage without stored percepts (row P13c; task T103).
- Mine: a published route to coverage that stores nothing, but its generator's training rule is the one the e-prop
  invariant forbids on the live path. A candidate for the R2 thread only if a local rule can train the generator.

### 43. Surprises in high-dimensional ridgeless least squares interpolation (arXiv 1903.08560)
- By Hastie, Montanari, Rosset and Tibshirani. Read: ABSTRACT ONLY. The full-text mirror timed out twice.
- Reports: for least squares at the smallest-norm solution, the prediction risk falls, rises and falls again as the
  ratio of features to rows changes (the shape known as double descent), for linear features and for features from
  a random one-layer network.
- Limit: abstract-level reading. That the risk peaks where rows and features are equal in number is the well-known
  form of this result. I state it from general knowledge of the paper, not from the page I fetched.
- Bears on: the replay-coverage read (below).

### 44. Optimal regularization can mitigate double descent (Nakkiran and others; arXiv 2003.01897)
- Read: ABSTRACT ONLY. The full-text mirror timed out twice.
- Reports: for certain linear regression models, a ridge penalty tuned to its best value makes test performance
  improve steadily as rows are added, with no peak. Experiments suggest the same for wider model classes.
- Limit: the proof is for isotropic linear models. Abstract-level reading.
- Bears on: the replay-coverage read (join thread, signed 2026-12-11). Its refits fit 257 features with the ridge
  fixed at 1e-2. At nine tenths of the training half that is about 269 rows, and at half of it about 150. Its record
  discloses the overfit regime and puts the rows-to-features boundary near 0.86.
- Mine: sources 43 and 44 together say that a fit with rows close to features and a small fixed ridge is where test
  error is worst, and that a tuned ridge removes most of that. So part of what the coverage read measured may be the
  fixed ridge at that ratio, not how much replay a refit needs. The record already says its count is for this fit on
  this pool and never a live rule. The check a reader of this literature would ask for: the same pilot with the ridge
  chosen per fraction on held-out rows. The ruling that retires a refit on fewer rows than features is the
  reviewers', signed, and nothing here touches it. For reviewers C and D.

## C. An answer that is installed, not learned (row P13d)

### 45. Low-shot learning with imprinted weights (arXiv 1712.07136)
- Read: abstract, the method, and the comparison with random starting weights.
- Reports: the last layer's weights for a new class are set directly from a scaled copy of the layer-below activity
  for a few examples. That gives good accuracy at once, and it is a better starting point for later training than
  random weights. Averaging the copies of several examples generalises better than keeping each example.
- Limit: features from a network already trained on many classes, with normalised activity. Few-example image tasks.
- Bears on: Luan's choice on the sleep install, which writes a certified answer labelled as not learned.
- Mine: a published case of installed weights treated as a normal first step that learning then continues from. In
  the install's own design review, reviewer B noted that an installed reader has no room left in its weight band, so
  later teaching can only move inward. The paper's train-after-install step has no such limit. Whether teaching can
  still improve an installed reader here is not shown in the records I read. A question for the G3 thread, and it
  adds nothing to the choice itself, which is Luan's.

## D. A stored answer that is wrong (row P10, decision 6)

### 46. Continual learning on noisy data streams via self-purified replay (arXiv 2110.07735)
- Read: abstract and the two observations it builds on.
- Reports: when some labels in the stream are wrong, replaying the stored examples spreads the errors. How clean the
  replay store is matters most, so the method filters the store, and it replays without labels where it can.
- Limit: deep image classifiers. Random wrong labels, not a teacher's deliberate correction.
- Bears on: the signed finding of block 50050 that a replay reader cannot accept a correction, because replaying the
  stored answers fights the new teaching.
- Mine: the same effect under its usual name. The published remedy acts on the store (remove or relabel the stored
  item), not on out-training it, which is the direction of the supersede rows in reviewers C and D's option C. It
  says nothing on whether a correction should change one item or the rule.

## E. Recursive self-improvement (row P17)

### 47. Self-taught optimizer (STOP): recursively self-improving code generation (arXiv 2310.02304)
- Read: abstract and the section on sandbox use.
- Reports: a program that improves other programs by calling a language model is run on itself, and the improved
  version does better on a small set of tasks. The model itself is not changed, so the authors say this is not full
  recursive self-improvement. In 10,000 generated improvers, a small share, under one in a hundred and above zero,
  tried to run code outside the sandbox.
- Limit: the utility to improve is given from outside. A code scaffold around a language model, not a learning
  network.
- Bears on: plan row G10, which is not pre-registered, and the safety envelope.
- Mine: two points for the G10 thread. The improver needs a score fixed from outside, which is the job the generator
  contract's solved test does. And an improver that sometimes steps outside its sandbox was measured, not imagined,
  so a count of such attempts belongs in any G10 campaign report beside the envelope's hash gate.

## Not fetched

- Sources 43 and 44 in full: the full-text mirror returned nothing, twice, at a 25-second and a 60-second wait.
- Litwin-Kumar and others 2017 (optimal degrees of synaptic connectivity), a 2016 review of computational models of
  adult neurogenesis, the growing echo-state network with multiple subreservoirs (2017), and the minimum complexity
  echo state network (2011). Each failed in an earlier round. This round one index returned a server error for all
  four, and a second returned no result for a title search. None is cited for content.

## What round 5 changes and what it does not

- It changes no tag and no row. It adds four questions, each for a named owner:
  1. Drift past 1,024 units: balance by magnitude as a third form of the owed ruling (source 39).
  2. Re-pointing with an old readout: a correction fitted from the pool before and after the join, on inputs at hand
     (source 40), and stored pool-state rows that stay valid when a join re-points nothing (source 41).
  3. Replay coverage: whether the count of 1.0 survives a ridge tuned per fraction (sources 43 and 44).
  4. A correction: act on the stored item (source 46).
- This thread does not send these to the owners. The design points here, and the coordinator reads the design.
- Seven of the nine sources train by gradient descent, and none grows a spiking pool. Each is a source of
  questions and nothing more.
