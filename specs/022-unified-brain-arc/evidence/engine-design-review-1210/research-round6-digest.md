# Research round 6: the eight sources Luan named on growing reservoirs (2026-12-10, 23:58 CST)

Luan wrote in this thread on 2026-12-10 at 23:50 CST: "Check these sources /webgrab:" and listed five papers or
archives and three code projects. This file says what each one is, what was read, what it measured and on what, and
where it touches the design (`engine-design-2026-12-10.md`, draft d2.4).

Docs only. It decides nothing. By rule 2 of the design's section 0, a paper never moves a row to DECIDED. A source
here can add a candidate or a question for the thread that owns a row, and no more. No reviewer read this file before
it was pushed. The last section says who has read part of it since. The fetched pages are not in the repository (the
`sources/` folder stays untracked). Everything below is this thread's paraphrase. No code from any of these projects
was installed or run.

Numbering continues from round 5 (sources 39 to 47 in `research-round5-digest.md`).

## What was read, in one table

| No. | Source | Read | Spiking? | Does it add neurons? | Measured on |
|---|---|---|---|---|---|
| 48 | Growing echo-state network with multiple subreservoirs (Qiao, Li, Han, Li; IEEE TNNLS 2017) | Abstract only | No, rate units | Yes, group by group | Time-series benchmarks (not named in the abstract) |
| 49 | Emergence of brain-inspired small-world spiking neural network through neuroevolution (Pan and others; iScience 2024) | Full text, by passage | Yes, 8,000 leaky integrate-and-fire units | No, size is fixed; connections are evolved | MNIST, NMNIST, Fashion-MNIST; one decision task |
| 50 | Intelligent reservoir generation for liquid state machines using evolutionary optimization (Reynolds, Plank, Schuman; IJCNN 2019) | Full text, by passage | Yes, on a neuromorphic simulator | It searches over size; nothing grows during use | One small table dataset (ionosphere), 60,000 networks per method |
| 51 | NEAT, neuroevolution of augmenting topologies (Stanley, Miikkulainen): the UT Austin project page and the Wikipedia article | Both pages | Not by itself | Yes, by mutation across a population | Pole balancing and control tasks, as the pages report |
| 52 | Neurogenesis dynamics-inspired spiking neural network training acceleration (Huang and others; arXiv 2304.12214) | Abstract and full text, by passage | Yes, deep convolutional | No. Connections are dropped and regrown | CIFAR-10, CIFAR-100, Tiny-ImageNet |
| 53 | Project-Genesis-LSM (GitHub, one author, MIT licence) | README and the one file that holds its reservoir | No. A leaky tanh rate reservoir | Yes, a resize function | Nothing. The README reports no measurement |
| 54 | A mean-field approach to criticality in spiking neural networks for reservoir computing (Freddi and others; Scientific Reports 2025), with its simulator on GitHub | Full text, by passage; the simulator's README | Yes | No | Spike statistics and a complexity score of spike trains, not a task |
| 55 | ReservoirPy, quick-start page of the documentation | That page | No, rate echo-state networks | No | Not applicable (a library page) |

## Source by source

**48. Growing echo-state network (abstract only).** The network adds hidden units in groups, so the reservoir
becomes several sub-reservoirs. Each new group's weight matrix is built with a chosen spectrum, which keeps the
stability property without rescaling weights afterwards. The output weights are updated step by step as the network
grows, and the authors state a convergence proof and better prediction than fixed-size networks on time-series
tests. Rounds 4 and 5 had listed this paper as not read, because the index withheld the abstract; a different
service returned it this time.
- Where it touches the design: the join rows (P6a to P6f) and the re-pointing reads (row P20b). It is a published
  form of a join that leaves the old weights alone and gives the new block its own bounded dynamics.
- What it does not show: anything for spiking units, for a readout that is kept frozen, or for answers saved before
  the growth. Its readout is updated at every growth step, which is the case the join thread's reads treat
  separately from a frozen readout. The abstract does not say how the groups are coupled to each other.
- Question it adds, for the join-caller thread: is a new block with its own bounded spectrum and no rescale of old
  entries the same thing as the join without re-pointing, which is the only form that thread's code allows on the
  live path today (where joins are still off), or a third form?

**49. Evolved liquid state machine (full text).** A population of 60 liquid networks of fixed size is evolved for
1,000 generations. The fitness is structural, not the task: a small-world score and a criticality score. Only the
weights from the liquid to the readout are trained, by backpropagation on that one layer. Reported accuracy is 98.12%
on MNIST, 97.23% on NMNIST and 88.81% on Fashion-MNIST. In its own ablation on MNIST a random liquid scores 95.89
and the evolved one 98.02, at 8,000 units. In its size table the score does not rise steadily with size: 9,000
units score below 8,000 on both datasets.
- Where it touches the design: the wiring half of T4 and T2 (row P14c, G4 thread, marked unconfirmed, owner idle),
  and the wiring question at a join (row P6f). It is a measured case where wiring chosen by a structural rule beats
  random wiring at equal size, which is the shape of T4's comparison.
- What it does not show: growth. No unit is added to solve a problem. The gain is about two points on an image task
  at one size, found by an expensive search (60 networks for 1,000 generations), and nothing is said about answers
  kept across tasks.
- Question it adds, for the G4 thread: would a small-world or criticality score be a usable third arm beside the
  H01 prior and random attachment, given that the positive control of that campaign was refused as insensitive?
- A note for decision 1 (what a tie with a presized twin means): this paper's own size table is one published case
  where more units did not help.

**50. Reservoir generation by a genetic algorithm (full text).** Two ways to pick a spiking reservoir are compared on
the same budget: a grid search over neuron count and connection density with random networks at each point, and a
genetic algorithm that also evolves the network's structure. On one small dataset the genetic search found better
networks overall and converged more reliably. The authors also say plainly that nobody knows in advance how many
neurons a problem needs, and that too many waste power.
- Where it touches the design: the control arm that the policy requires for the engine, a presized twin at the same
  neuron budget (section 4, K2; section 5, item 1). A grid search over size is one way to presize a twin fairly.
- What it does not show: anything about growing during use, about forgetting, or about scale. The dataset has 34
  inputs and two classes.

**51. NEAT (two pages; the linked video was not watched).** NEAT starts from minimal networks and adds nodes and
connections by mutation. Three ideas carry it: a running number on every new gene so that two networks can be
lined up, species that shelter a new structure until its weights have had time to improve, and growth from simple
to complex. The project page reports an advantage on pole-balancing tests. The Wikipedia article is a summary by
others, so it is the weakest source in this list.
- Where it touches the design: the question of a new unit that hurts before it helps, which the design's counted
  reads show as harm lines beside the growth results (section 1's table; rows P4 and P5a). Sheltering a new
  structure for a time is NEAT's answer to that.
- Where it conflicts with the project's rules: NEAT keeps a population of whole networks and discards the losers.
  The project has one brain in one lake, and a prune never removes a lake record (policy P4, P4b and P4d). So NEAT
  as published fits only an offline search on scratch brains, not the live path.
- Question it adds, for the G3 thread and the G10 thread: is there a place for a short sheltered period for a
  newly admitted unit, judged later, that stays inside the rule that a saved answer is never moved?

**52. Neurogenesis-inspired sparse training (full text).** The name is an analogy. No neuron is added. A mask over
the weights of a deep spiking network is changed during training: some connections are dropped and others regrown,
and the number of live connections falls over time. The networks are trained by backpropagation through time with
a surrogate gradient. At 99% sparsity it reports up to 20.52 points better than other sparse methods on
Tiny-ImageNet, at about 41% of the training cost of the lottery-ticket method on one network.
- Where it touches the design: the pruners and the mask search of sleep (row P13c, G6 thread, unconfirmed, owner
  idle) and the cost row (P16). A schedule with a falling number of live connections is a candidate shape for a
  sleep prune.
- Where it conflicts with the project's rules: its training rule is the one the project's invariant forbids on the
  governed path (e-prop, not backpropagation through time). By policy P7 a schedule may be adopted, and its
  training rule may not.
- Not read: how the regrown connections are chosen. The passages this thread pulled do not say.

**53. Project-Genesis-LSM (code; read, not run).** A hobby project by one author, created in February 2026, with no
stars and no reported measurement. Despite its name the reservoir is not spiking: it is a leaky tanh rate reservoir
(2,000 units by default) with a ridge readout. Its resize function adds units with weak random connections, then
rescales the whole recurrent matrix back to a target spectral radius, and gives the new units zero readout weights.
A second function removes the least active units. The README describes hormones, sleep and self-mutating settings in
informal terms. The Reddit thread about it refused the fetcher and was not read. A second repository under another
account carries the same description.
- Where it touches the design: its growth step is the combination that the join thread's signed reads warn about.
  Rescaling the whole matrix changes every old line's response while the old readout weights are kept. The join
  thread measured a cost for re-pointing old entries under a frozen readout, for joiners drawn by its seed law on
  two synthetic streams, and retired that form (row P20b). This thread measured nothing on this code and makes no
  claim about its behaviour.
- What it offers: nothing that can be cited as evidence. It is one more example of growth by plain random
  attachment.

**54. Mean-field criticality for spiking reservoirs (full text; simulator README).** The paper derives an equation
for the average membrane potential of a leaky integrate-and-fire network and from it an approximate critical value
of the synaptic weight, for networks of finite size and for topologies from sparse to full and from uniform to
small-world. It checks the prediction on spike counts, inter-spike intervals and a compression-based complexity
score, and reports that the result holds down to 100 neurons. A local homeostatic rule is shown to keep a toy
network near that point. The simulator sweeps the mean weight around the predicted value and plots the three
statistics.
- Where it touches the design: the ruling that is owed on the sign rule past 1,024 units (section 5, item 7;
  section 7, item 10). One of that ruling's two forms is to accept the drift on a measured read of mean weight
  against size. A formula for the critical mean weight as a function of size and connectivity could be the
  reference line for such a read. It also sits beside source 39 of round 5, which treats networks with separate
  excitatory and inhibitory units.
- What it does not show: task performance. Its capacity measure is a complexity score of spike trains. This thread
  did not extract the formula and did not establish whether it covers units of fixed sign in an 8 to 1 mix, or the
  project's neuron model.
- Question it adds, for the join-caller thread and reviewers C and D: does this formula apply to the pool's signed
  draw, and if so, where does the measured drift sit against it at 1,024 and 2,048 units?

**55. ReservoirPy (documentation page).** A Python library for rate-based echo-state networks: a reservoir node, a
ridge readout, an operator to chain nodes, optional feedback, and pointers to online rules and larger
architectures on other pages.
- Where it touches the design: nowhere as a candidate. The owner's decision recorded in the policy is that only
  spiking candidates can be selected for the reservoir ("Spiking only can win", policy P4d).
- What it could be: a ready-made rate baseline for an offline control, if an owner wants one. Policy P7 allows the
  dependency, and policy P2 still asks for a benchmark before anything is swapped.

## What this round changes

- No tag moves and no row changes. Draft d2.4 of the design is not edited for this round.
- Four questions for named owners (sources 48, 49, 51 and 54) and one note for decision 1 (source 49). This thread
  does not send them. They travel with this file.
- Two of the eight do not do what their titles suggest. Source 52 grows connections, not neurons, and trains by
  the rule the project forbids. Source 53 is not spiking and reports no measurement.
- None of the eight measures what the design's lead finding is about: whether answers saved before a growth step
  are still right after it. Sources 48 and 53 grow a reservoir, and neither tests an old answer afterwards.

## Not fetched or not read

- PubMed and PubMed Central pages refused the fetcher (a cookie wall). The same three papers were read through
  the NCBI E-utilities service instead: the abstract of source 48 and the full text of sources 49 and 54.
- Source 48 in full text (IEEE, behind a paywall).
- The Reddit thread for source 53 (refused), the YouTube video for source 51 (a video), and the second copy of
  the sparse-training paper on the NSF archive (the arXiv copy was read).
- The other pages of the ReservoirPy documentation.

## Added 2026-12-11, 00:10 CST: what came back when the questions were sent

Luan wrote in this thread on 2026-12-11 at 05:58:47Z: "send them". The four questions went to the coordinator, and
five relayed notes came back within five minutes. They are in `pack/RELAYS-coordinator-1211.md` as N14 to N18, word
for word. Each is the coordinator's relay of another thread's or a reviewer's words. N14, N16 and N17 each say of
themselves that they are readings for which nothing was built or run. The lines below are this thread's short account.
The notes are the record.

- **Question 1 (source 48, the block-wise join).** The join-caller thread (N16): a third form. As it understands the
  paper, there are no edges between the new block and the old one in either direction, where a join with the coin off
  is one-way and the coin form is two-way. It says this matches an arm of its own for which it already has a
  development data point, and that it could not get the paper's text, so the detail is unconfirmed. That corrects
  entry 48 above, which did not say that a block with no edges to the old pool is a different thing from a join.
- **Question 2 (source 49, wiring by a structural score).** Not answered. The coordinator's closing lines in N14 and
  N17 say it is held because G4 has no owner.
- **Question 3 (source 51, a sheltered period).** The G3 growth runners thread (N14): yes, but only for judging
  whether a new unit earns its keep on the new problem. The retention check can never be delayed. It lists four
  conditions and one open risk, and says this is a design reading, not built or measured.
- **Question 4 (source 54, the criticality formula).** Three answers, all against using it as it stands. The
  join-caller thread (N16) read the paper and lists five ways its model differs from the pool. Reviewer C (N17) read
  the simulator's code and says the formula has no variance term and no fixed-sign units, while the pool's born draw
  is zero-mean. Reviewer D first asked for one cheap check (N15) and, after C's answer, wrote that the check is not
  needed (N18). So the suggestion in entry 54 above, that the formula could be the reference line for the owed ruling,
  is answered: the owners say it does not apply.
- **What question 4 led to.** N17 and N18 hold reviewers C and D's lean on the owed ruling itself. This thread records
  it and does not restate its terms. The coordinator's heading of N18 says it "makes the drift ruling past 1,024 joint
  C+D". This thread read no signed record of it on the reviewers' or the join thread's branch.

One reading by this thread, made while the answers came in. Reviewer C wrote that the paper's equations are images.
They are available as TeX in the full-text XML from the NCBI service. In its section on the critical point (equations
6 to 14) the paper prints a function g of the mean weight and says the critical point is at the vertex of g. This
thread worked that vertex out from the printed g: the threshold over the mean degree, minus a term in the input
current and the refractory time over the square of the network size. That is this thread's algebra, not a line copied
from the paper. It matches the formula as N16 writes it and as N17 reads it from the code. The paper defines the mean
degree as a fraction of the network size. A count of five words by section (inhibit, excitat, Dale, sign, negative)
found this. Inhibition and excitation are named four times in the body (introduction once, results twice, discussion
once) and in the reference list. Dale and sign are named nowhere. A negative mean weight is named once in the results,
as the case in which the network does not spike. The three body passages this thread printed speak of a balance
between excitation and inhibition as an idea. This thread did not read the whole paper for units of fixed sign. It
told the coordinator where the TeX is. It ran nothing and makes no claim about the pool.

Reviewer C's note says it read entry 54 of this file. No other reviewer's read of this file is on record here. The
design is not edited for any of this.

Added 2026-12-11, 00:20 CST. The join thread then ran the read that N17 and N18 describe. The coordinator's note N19
relays its result, and the result file is on pull request 31 (head 12079f804, fetched 00:16 CST): the read failed at
1,024, 2,048 and 4,096 units, and the limit on joins stays at 1,024. So where this section says above that this thread
read no signed record of the lean, it has now read the result of the read the lean asked for. It read no signature in
that file. N19 and what this thread read of the file are in `pack/RELAYS-coordinator-1211.md`.

Added 2026-12-11, 00:42 CST. Two sentences above say that the design is not edited for this round. They were true
when written. Design d2.5 (commit 4a44df28a) later added one paragraph under its section 0 table, on the moved head
of pull request 31. No row or tag changed for this round.
