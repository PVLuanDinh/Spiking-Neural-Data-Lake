# One build per landing (owner, 2026-12-17): evidence record

The binding rule is in `docs/POLICIES.md`, cross-cutting invariants, "AMENDED 2026-12-17, owner: ONE BUILD PER
LANDING". This file holds the why and how it is checked.

## Owner text
- 2026-12-17 02:13Z: "Close all the gaps", answering the workflow research note (AI-DEV-WORKFLOWS-1217.md in the
  project files), whose gap 2 is "land smaller batches: one build per landing; never stack more than about two builds
  before a battery".

## Why
- Every source in that note agrees on small batches: DORA 2025 (small batches are a core capability, AI adoption still
  goes with more delivery instability), Anthropic's long-running agent harness (one feature per session), OpenAI's
  harness engineering (short-lived pull requests), Matt Pocock's vertical slices.
- The project's own incident: the held engine landing batch (about 25 stacked draft pull requests under PR 18 and
  PR 23, composed onto main as PR 89 on 2026-12-14) came back red with about 75 failures, Windows byte pins and real
  reds mixed, and the oracle unit loss took several days and three cloud bisects to attribute to its causes.

## What counts
- A build: one pull request's own commits. A docs-only or record-only commit is not a build.
- Stack depth: the number of unlanded builds under the head sent to a battery, the head's own build included. Two is
  the most; a third waits.
- A combined landing (more than two builds) runs only when the owner orders it by name, as on 2026-12-13
  ("Push every finished work so far in to main").

## How it is checked
Review enforced for now: the reviewer of a landing names the stack depth in the review. A mechanical check (count the
pull requests between `main` and the head before the battery is queued) belongs in the PC runner's enqueue step and is
owed to its owner; until it exists this rule has no gate and says so.
