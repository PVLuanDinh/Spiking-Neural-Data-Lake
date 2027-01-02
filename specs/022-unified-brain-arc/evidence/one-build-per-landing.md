# One build per landing (owner, 2026-12-17): evidence record

The binding rule is in `docs/POLICIES.md`, cross-cutting invariants, "AMENDED 2026-12-17, owner: ONE BUILD PER
LANDING". This file holds the why and how it is checked.

**Dated note, 2027-01-01:** the cap is six related builds since 2026-12-22 (`docs/POLICIES.md`, "UP TO SIX BUILDS PER
BATTERY"). In "What counts" and in the owed check, read six for two and a seventh for a third.
Quotes and history stay as written.
The owed gate below was due 2026-12-31 and no note says it was built. New date: 2027-02-28, same owner (the PC battery
runner thread). It refuses a depth above six, and its planted red is a head with seven stacked builds.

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
Review enforced until the gate exists, and the rule says so (P8; reviewer A, 2026-12-17: CONFIRM WITH CHANGES).

- **Owed gate:** the PC selected-battery runner's enqueue step counts the unlanded builds between `main` and the head
  and refuses a depth above 2 unless the enqueue names an owner order. Owner: the PC battery runner thread ("Track
  battery-owed list"). Due: 2026-12-31.
- **Its planned red:** a planted head with three stacked builds is refused before it is queued, and the same head with
  a named owner order is accepted.
- **Until then:** every landing record states its stack depth, and the landing's reviewer checks it.
- **A combined landing's record** quotes the owner's order word for word with its time, and reports its reds per
  build, not as one total.

## The held batch
The held engine landing batch (PR 89, about 25 builds) was composed before this rule. It lands only when the owner
names its push to `main` in a fresh order (the 2026-12-13 order does not count; the PC pushes PR 89 only on the owner's own freshly typed words), or after it is split into stacks of two or fewer.
