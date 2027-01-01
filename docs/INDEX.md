# docs/ index: where to look first

A map of this folder, one line per file (added 2026-12-17). An agent reading only the repository starts here, after
`../AGENTS.md`. Engine progress lives in `docs/ENGINE_STATUS.json` (machine-readable, one row per plan row G0-G11). When
you add, rename or retire a file in `docs/`, update this index in the same commit: `tests/test_docs_index.py` fails
otherwise.

## Start here

- `AGENT_COLD_START.md`: the protocol for a session that has only this repository.
- `PLAN_CURRENT.md`: what is left of the engine plan, in one page, and which parts of PLAN-FINAL are out of date.
- `OVERVIEW.md`: architectural overview of the brain.
- `ENGINE_STATUS.json`: where each engine plan row (G0-G11) stands, with its task, evidence and blocker.
- `ROUTES.md`: canonical skill routing for this repository.

## Rules

- `POLICIES.md`: the development policies P0-P8 and their dated amendments (binding).
- `POLICIES_EVIDENCE.md`: incident forensics relocated out of `POLICIES.md`.
- `INVENTION_REGISTER.md`: the P8 invention register.

## Install, run, build

- `INSTALL.md`: install and run, two ways.
- `RUNNING.md`: running locally, the how-to page.
- `RUNNING_LOCAL.md`: an older local-run page.
- `BUILD_EXE.md`: building the Windows desktop app.
- `PERFORMANCE.md`: performance and acceleration.
- `TRAINING.md`: training and acceleration.
- `STORAGE_FORMATS.md`: spike storage formats.
- `BATTERY_OWED.md`: battery owed for bounded boot (draft PR 20).

## Engine design and programs

- `INVENTION.md`: the merged design.
- `GAP_CLOSURE.md`: the sequenced program for the nine gaps.
- `BOUNDED_BOOT_DESIGN.md`: bounded boot working set, design r2.
- `JOURNAL_OUT_OF_MEMORY_DESIGN.md`: keep the journal out of memory (bounded boot piece 2), design r2.
- `JEPA.md`: a latent-space world model for the live brain.
- `P6_INTERCONNECT.md`: measured topology and the program that follows from it.
- `SPIKING_CONVERSION.md`: the program to turn the whole neural atlas spiking.
- `SELF_IMPROVEMENT_RESEARCH.md`: self-improvement, from one primitive to a bounded whole.
- `DEPTH_CEILINGS.md`: the two hard depth ceilings, measured.
- `WHY_GROWTH_CARRIES_NO_INFORMATION.md`: why growth carries no information in this brain.
- `THE_FUNDAMENTAL_WALL.md`: the fundamental wall and the realizable frontier.
- `PHENOMENAL_CONSCIOUSNESS_ALGORITHM.md`: ACS-LOOP, one algorithm from six theories.
- `CONSCIOUSNESS_METHODS.md`: what is testable about consciousness here.

## Codebase reviews and audits

- `CODEBASE_DIGEST.md`: every region read in full.
- `BRAIN_REVIEW.md`: cohesion audit of the unified Brain.
- `ANATOMY.md`: brain-anatomy completeness.
- `SPIKING_AUDIT.md`: did the project stray from spikes and SNNs.
- `AUDIT_BACKLOG.md`: P0-P5 audit backlog (2026-07-28).
- `P4C_BACKLOG.md`: the ungoverned build list.
- `IMPROVEMENTS.md`: improvement report.
- `COVERAGE_RUBRIC.md`, `COVERAGE_BASELINE.md`, `COVERAGE_TO_100.md`: brain-faculty coverage rubric, baseline and
  program.

## Research and comparisons

- `RESEARCH_ASSESSMENT.md`: current-state research assessment.
- `RESEARCH_SCAN.md`: research scan, cycle 3.
- `ACADEMIC_RESEARCH_PLAN.md`: from SNDL to a paper on continual learning.
- `GF_PERCEPTION_INDUCTION_RESEARCH.md`: perception-driven primitive induction roadmap.
- `BRAINCOG_COMPARISON.md`: BrainCog compared with this brain.
- `AIRLLM_ANALYSIS.md`: AirLLM infrastructure analysis.
- `PITCH.md`: the project as a reproducible artifact.

## Hardware (robot arm)

- `HARDWARE_SCOPE.md`: robot-arm hardware specification and scope.
- `HARDWARE_SETUP.md`: live robot arm setup (phase 2).
- `arduino_contract.md`: Arduino to signal-loop wire contract.
- `arduino_requirements.md`: phase 2 builder brief.

## Retired

- `SPIKING_LM.md`: spiking language model (retired).
