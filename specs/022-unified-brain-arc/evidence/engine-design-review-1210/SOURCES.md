# Web sources read for the engine design review (2026-12-10)

Fetched with webgrab; abstract level unless noted. Saved pages are kept local, not committed.

- Fly olfactory continual learning (sparse coding, partial freezing): https://arxiv.org/abs/2107.07617
- RanPAC, random projections with pre-trained models: https://arxiv.org/abs/2307.02251
- Analytic online class-incremental learning (F-OAL family): https://arxiv.org/abs/2403.15751
- Darwin Godel Machine: https://arxiv.org/abs/2505.22954
- DSD-SNN, dynamic structure development for continual learning: https://arxiv.org/abs/2308.04749
- Intrinsically motivated goal exploration processes: https://arxiv.org/abs/1708.02190
- Knight and Nowotny 2021, procedural connectivity in GeNN (abstract only, paywalled): https://www.nature.com/articles/s43588-020-00022-7
- PS-SNN 2026: https://www.nature.com/articles/s41598-026-42970-6
- Aimone 2016 neurogenesis review: fetch failed (cookie wall); not cited.

## Round 2 (2026-12-10, later the same day)

Fetched with webgrab and read in full unless noted. Notes are in `research-round2-digest.md`, numbered as below.

1. Fly olfactory continual learning, full text: https://ar5iv.labs.arxiv.org/html/2107.07617
2. Three types of incremental learning (van de Ven, Tuytelaars, Tolias 2022): https://www.nature.com/articles/s42256-022-00568-3
3. Generative classifiers for class-incremental learning: https://ar5iv.labs.arxiv.org/html/2104.10093
4. Deep streaming LDA: https://ar5iv.labs.arxiv.org/html/1909.01520
5. RanPAC, full text: https://ar5iv.labs.arxiv.org/html/2307.02251
6. Wide networks forget less: https://ar5iv.labs.arxiv.org/html/2110.11526
7. Dambre et al. 2012, information processing capacity of dynamical systems: https://www.nature.com/articles/srep00514
8. Tadros et al. 2022, sleep replay consolidation: https://www.nature.com/articles/s41467-022-34938-7
9. Golden et al. 2022, sleep in a spiking network: https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1010628
10. SLIDE: https://ar5iv.labs.arxiv.org/html/1903.03129
11. Local module composition: https://ar5iv.labs.arxiv.org/html/2111.07736
12. Is a modular architecture enough?: https://ar5iv.labs.arxiv.org/html/2206.02713
13. Progressive networks: https://ar5iv.labs.arxiv.org/html/1606.04671
14. Dynamically expandable networks: https://ar5iv.labs.arxiv.org/html/1708.01547
15. Neurogenesis deep learning (ABSTRACT ONLY; the full-text mirror returned the abstract page): https://ar5iv.labs.arxiv.org/html/1612.03770

## Round 3 (2026-12-10, after the design draft)

Full text fetched with the webgrab skill's Rust fetcher, called directly (no Python process, no hidden-element
stripping). Read by passage, not end to end. Notes are in `research-round3-digest.md`, numbered as below.

16. Weight aligning (Zhao et al. 2020): https://ar5iv.labs.arxiv.org/html/1911.07053
17. Separated softmax, SS-IL (Ahn et al. 2021): https://ar5iv.labs.arxiv.org/html/2003.13947
18. Bias correction, BiC (Wu et al. 2019): https://ar5iv.labs.arxiv.org/html/1905.13260
19. iCaRL (Rebuffi et al. 2017): https://ar5iv.labs.arxiv.org/html/1611.07725
20. Orthogonal weights modification (Zeng et al. 2019): https://ar5iv.labs.arxiv.org/html/1810.01256
21. Gradient projection memory (Saha et al. 2021): https://ar5iv.labs.arxiv.org/html/2103.09762
22. Sparse distributed memory is a continual learner (Bricken et al. 2023): https://ar5iv.labs.arxiv.org/html/2303.11934
23. GradMax (Evci et al. 2022): https://ar5iv.labs.arxiv.org/html/2201.05125
24. Firefly neural architecture descent (Wu et al. 2020): https://ar5iv.labs.arxiv.org/html/2102.08574
25. A theoretical study on solving continual learning (Kim et al. 2022): https://ar5iv.labs.arxiv.org/html/2211.02633
26. Context-dependent gating (Masse et al. 2018): https://ar5iv.labs.arxiv.org/html/1802.01569
27. Supermasks in superposition (Wortsman et al. 2020): https://ar5iv.labs.arxiv.org/html/2006.14769
28. Continual learning with echo state networks (Cossu et al. 2021): https://ar5iv.labs.arxiv.org/html/2105.07674
29. Editing a classifier by rewriting its prediction rules (Santurkar et al. 2021): https://ar5iv.labs.arxiv.org/html/2112.01008

- Litwin-Kumar et al. 2017 (optimal degrees of synaptic connectivity): two fetch attempts failed (a browser
  check, then a server error); not cited.

## Round 4 (2026-12-10, connection-picking at a join)

Fetched with the webgrab skill's Rust fetcher, called directly. Only the gaps the project's own 2026-10-29 research
left open were fetched. Notes are in `join-connection-picking-research-1210.md` section 7, numbered as below.

30. Recurrent stochastic configuration networks with incremental blocks (Dang, Wang 2024), full text, read by
    passage: https://ar5iv.labs.arxiv.org/html/2411.11303
31. Hippocampal neurogenesis and forgetting (Frankland, Kohler, Josselyn 2013), ABSTRACT ONLY: https://pubmed.ncbi.nlm.nih.gov/23768770/
32. Neurogenesis interferes with the retrieval of remote memories (Weisz, Argibay 2012), ABSTRACT ONLY: https://pubmed.ncbi.nlm.nih.gov/22841299/
33. A functional hypothesis for adult hippocampal neurogenesis: avoidance of catastrophic interference in the dentate
    gyrus (Wiskott, Rasch, Kempermann 2006), ABSTRACT ONLY: https://pubmed.ncbi.nlm.nih.gov/16435309/
34. Hippocampal neurogenesis regulates forgetting during adulthood and infancy (Akers et al. 2014), ABSTRACT ONLY: https://pubmed.ncbi.nlm.nih.gov/24812394/
35. Adult-born neurons modify excitatory synaptic transmission to existing neurons (Adlaf et al. 2017), ABSTRACT
    AND PLAIN-LANGUAGE SUMMARY ONLY: https://pubmed.ncbi.nlm.nih.gov/28135190/
36. Efficient generation of large random networks (Batagelj, Brandes 2005), ABSTRACT ONLY: https://doi.org/10.1103/PhysRevE.71.036113
37. Reservoir computing quality: connectivity and topology (Dale et al. 2021), open access, abstract, topology
    section and conclusion read: https://link.springer.com/article/10.1007/s11047-020-09823-1
38. Simulating structural plasticity of the brain more scalable than expected (Czappa, Geiss, Wolf 2022), ABSTRACT
    ONLY: https://arxiv.org/abs/2210.05267

- Progressive networks is item 13 above (full text); its abstract page was fetched again this round.
- Growing echo-state network with multiple subreservoirs (Qiao et al. 2017) and Minimum complexity echo state
  network (Rodan, Tino 2011): the index records came back with the abstract withheld; not read, not cited for content.
- A first fetch for Akers et al. 2014 used a wrong record number and returned an unrelated paper; the entry above is
  the corrected record, found by title search.

## Round 5 (2026-12-10, outside sources on the rows still open)

Luan, 2026-12-10 22:50 CST: "Consider external sources as well using /webgrab". Fetched with the webgrab skill's
Rust fetcher, called directly. Notes are in `research-round5-digest.md`, numbered as below. Written during debate
round 3; no reviewer saw them.

39. The effect of sparsity on network stability in random neural networks obeying Dale's law (arXiv 2212.01549), full
    text, read by passage: https://ar5iv.labs.arxiv.org/html/2212.01549
40. Semantic drift compensation for class-incremental learning (arXiv 2004.00440), full text, read by passage:
    https://ar5iv.labs.arxiv.org/html/2004.00440
41. Latent replay for real-time continual learning (arXiv 1912.01100), full text, read by passage:
    https://ar5iv.labs.arxiv.org/html/1912.01100
42. Brain-inspired replay for continual learning with artificial neural networks (Nature Communications 2020),
    ABSTRACT ONLY: https://www.nature.com/articles/s41467-020-17866-2
43. Surprises in high-dimensional ridgeless least squares interpolation (arXiv 1903.08560), ABSTRACT ONLY:
    https://arxiv.org/abs/1903.08560
44. Optimal regularization can mitigate double descent (arXiv 2003.01897), ABSTRACT ONLY:
    https://arxiv.org/abs/2003.01897
45. Low-shot learning with imprinted weights (arXiv 1712.07136), full text, read by passage:
    https://ar5iv.labs.arxiv.org/html/1712.07136
46. Continual learning on noisy data streams via self-purified replay (arXiv 2110.07735), full text, read by
    passage: https://ar5iv.labs.arxiv.org/html/2110.07735
47. Self-taught optimizer (STOP): recursively self-improving code generation (arXiv 2310.02304), full text, read by
    passage: https://ar5iv.labs.arxiv.org/html/2310.02304

- Sources 43 and 44 in full text: the mirror returned nothing, twice.
- Litwin-Kumar et al. 2017, the 2016 review of computational models of adult neurogenesis, Qiao et al. 2017 and
  Rodan, Tino 2011 failed again: one index returned a server error and a title search on a second returned no
  result. Not read, not cited for content.

## Round 6 (2026-12-10, the eight sources Luan named)

Luan, 2026-12-10 23:50 CST: "Check these sources /webgrab:". Fetched with the webgrab skill's Rust fetcher, called
directly. Notes are in `research-round6-digest.md`, numbered as below. No reviewer saw them.

48. Growing echo-state network with multiple subreservoirs (Qiao, Li, Han, Li 2017), ABSTRACT ONLY, through the
    NCBI E-utilities service (the PubMed page refused the fetcher): https://pubmed.ncbi.nlm.nih.gov/26800553/
49. Emergence of brain-inspired small-world spiking neural network through neuroevolution (Pan et al., iScience
    2024), full text through the same service, read by passage: https://pmc.ncbi.nlm.nih.gov/articles/PMC10847652/
50. Intelligent reservoir generation for liquid state machines using evolutionary optimization (Reynolds, Plank,
    Schuman, IJCNN 2019), full text, read by passage: https://www.osti.gov/servlets/purl/1606950
51. NEAT: the UT Austin project page, https://nn.cs.utexas.edu/?neat , and the Wikipedia article,
    https://en.wikipedia.org/wiki/Neuroevolution_of_augmenting_topologies
52. Neurogenesis dynamics-inspired spiking neural network training acceleration (arXiv 2304.12214), abstract and
    full text, read by passage: https://arxiv.org/abs/2304.12214
53. Project-Genesis-LSM, README and one source file, read and not run:
    https://github.com/JeevanJoshi2061/Project-Genesis-LSM
54. A mean-field approach to criticality in spiking neural networks for reservoir computing (Freddi et al.,
    Scientific Reports 2025), full text through the NCBI service, read by passage:
    https://pmc.ncbi.nlm.nih.gov/articles/PMC12501264/ ; its simulator's README:
    https://github.com/LIFCriticality/Simulator
55. ReservoirPy, the quick-start page: https://reservoirpy.readthedocs.io/en/latest/user_guide/quickstart.html

- Not read: source 48 in full text (paywall); the Reddit thread for source 53 (refused); the video linked for
  source 51; the second copy of source 52 on the NSF archive.

## Round 7 (2026-12-11, the advice Luan brought from Gemini)

Luan, 2026-12-11 01:22 CST, in the project chat: "This is what Gemini told me, review using /webgrab". Fetched with
the webgrab skill's Rust fetcher, called directly. Notes are in `research-round7-digest.md`, numbered as below. No
reviewer saw them. Nothing was installed or run.

56. Bee, a liquid state machine simulator, the project page: https://github.com/ricardodeazambuja/Bee
57. Short-term plasticity in a liquid state machine biomimetic robot arm controller (IJCNN 2017), the project page:
    https://github.com/ricardodeazambuja/IJCNN2017
58. Neurorobotic simulations on the degradation of multiple column liquid state machines (IJCNN 2017), the project
    page: https://github.com/ricardodeazambuja/IJCNN2017-2
59. NALSM, the project page, https://github.com/combra-lab/NALSM , and its paper (Ivanov and Michmizos, NeurIPS
    2021), read by passage: https://ar5iv.labs.arxiv.org/html/2111.01760
60. SNN_Arduino, the project page: https://github.com/RishabhMalviya/SNN_Arduino
61. Evolving connectivity for recurrent spiking neural networks (Wang and others, NeurIPS 2023), the project page,
    https://github.com/imoneoi/EvolvingConnectivity , and the paper, read by passage:
    https://ar5iv.labs.arxiv.org/html/2305.17650
62. Spiking control, the project page, https://github.com/jhuebotter/spiking_control , and its paper (Huebotter and
    others, arXiv 2509.05356), read by passage: https://arxiv.org/html/2509.05356
63. SNN_FORCE-training, the project page and the script `LIF_FORCE_sinewave.py`, read in full and not run,
    https://github.com/takyamamoto/SNN_FORCE-training , and the paper it ports (Nicola and Clopath, Nature
    Communications 2017), read by passage: https://www.nature.com/articles/s41467-017-01827-3
64. Neural heterogeneity promotes robust learning (Perez-Nieves and others, Nature Communications 2021), abstract
    and opening only: https://www.nature.com/articles/s41467-021-26022-3

- Not read: the two IJCNN papers themselves; source 61's code (one file asked for under a guessed branch name was
  not found there); source 59's astrocyte source file (fetched, not read); the topic page Gemini's message links.

## Round 8 (2026-12-11, whether an offline search loop fits the engine)

Fetched 2026-12-11 with the web fetcher. Notes are in `research-round8-search-loop.md`.

65. Najarro, Risi. Meta-learning through Hebbian plasticity in random networks. arXiv 2007.02686. Abstract page and
    the ar5iv full text, read by passage.
66. Jordan, Schmidt, Senn, Petrovici. Evolving to learn: discovering interpretable plasticity rules for spiking
    networks. arXiv 2005.14149. Abstract page and the ar5iv full text, read by passage. The eLife page
    (article 66273) refused the fetcher.
67. Jaderberg and others. Population based training of neural networks. arXiv 1711.09846. Abstract page and the
    ar5iv full text, read by passage.
68. Kumar, Fu, Pathak, Malik. RMA: rapid motor adaptation for legged robots. arXiv 2107.04034. Abstract page and
    the ar5iv full text, read by passage.
69. Tobin and others. Domain randomization for transferring deep neural networks from simulation to the real
    world. arXiv 1703.06907. Abstract only.
70. Mouret, Clune. Illuminating search spaces by mapping elites. arXiv 1504.04909. Abstract only.
71. Cawley, Talbot. On over-fitting in model selection and subsequent selection bias in performance evaluation.
    Journal of Machine Learning Research 11 (2010), pages 2079 to 2107. Abstract page only.
