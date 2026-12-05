---
name: raising-ambition
description: Use when the user asks to be more ambitious, think bigger, aim higher, or level up a task or prompt they are about to hand to a model or agent - including "what else could you do here", "is this even the right task", or turning a routine deliverable (deck, report, status email, bug fix, summary, test) into something worth more than the literal ask.
---

# Raising Ambition

Source: Felix Rieseberg, "How to be more ambitious: A tutorial for humans with models" (2026-10-13), https://felixrieseberg.com/how-to-be-more-ambitious-a-tutorial-for-humans-with-models/ (paraphrased; read it for the worked examples).

## Overview

A task given to a model is the human's best guess at a route to an outcome. Ambition is aiming the model at the outcome, at the method of the field's best practitioner, or at methods from other fields. It is not a longer to-do list. Speed (same work, faster) is assumed and skipped.

| Axis | Move | Fits when |
|---|---|---|
| Altitude | Climb from task to outcome: what should happen next, what is the goal behind this goal? | There is an ultimate outcome; meetings will be held about the work. Weak for creative work. |
| Depth | Do it the way the field's best practitioner would, until they could learn something from it | The user wants this task done excellently |
| Range | Borrow methods from fields the task does not obviously need | Always worth one pass |

## Output contract

Reply with these parts, in this order, then stop. The whole reply stays under 600 words; the rewritten prompt is its longest part.

1. **Axis** - one line: which axis (at most two) fits, and why, from the "Fits when" column.
2. **Ladder** - exactly 3 rungs on that axis, each more ambitious than the last, each one sentence the user could paste as an instruction. Rung rules below.
3. **Range pass** - (a) one line restating the task's noun as verbs: what the artifact does, for whom, under what constraint; (b) 3 fields the ideal crew would need, one of them adversarial, one line each naming the method borrowed: what that practitioner *does*, never how they write or sound.
4. **Outside judge** - one to three lines: what, other than the model or the user, shows the result is right (test, benchmark, held-out data, real-world metric), ideally a tool the model can run for instant feedback.
5. **Prerequisites** - one line each, only what the user must supply or approve: access, raw data, machines, tools. Taking the human out of the loop usually needs workflow changes first (a "keep the app crash-free" mandate needs crash-report access, a version-to-commit map, and machines to reproduce fixes on).
6. **Rewritten prompt** - one pasteable prompt for the rung you recommend, ending with its outside judge.
7. **Offer** - one line offering to start. Do not start the expanded work unasked.

## Self-apply mode

When a standing session instruction says to self-apply this skill (the SNDL SessionStart hook does), the task you were given is the ask:

1. Before pre-registering each task, row or arc, run parts 1-5 yourself, under 200 words.
2. Pick the highest rung the project's governing policy allows. Record in the pre-registration: the rung picked, the next rung up and the rule that ruled it out, and the outside judge.
3. Do the work at that rung in place of parts 6-7. No menu, no waiting.
4. A rung that touches files gated behind explicit approval (a safety envelope) is not self-picked: pick the highest rung without them and ask for the approval in one line.

## Rung rules

**Altitude** climbs: do the task -> explain what changed, why, and what to do about it (feed the model all raw data, not just the template) -> find the most urgent decisions and draft options with for/against -> question the artifact itself: design a better mechanism for its purpose, backtest it on the user's own history, run it in parallel with the old one for a cycle.

**Depth** uses, in rising order: the instruments experts use (databases, statistical models, profilers, property tests), not expert vocabulary over an amateur method; a target an order of magnitude past the ask, stated as achievable (asked 10s -> 5s, ask for 200ms; if the model calls it impossible, say it is solvable and to keep going); try to reproduce one belief the user holds from raw data, adversarially; produce new knowledge, e.g. a simulation that reproduces past behaviour, then an unknown early signal shown to predict on data it never saw. Depth is deeper, not bigger: first name what a top practitioner would do that was not asked for, and the rawest material they would start from.

## Common mistakes

| Mistake | Fix |
|---|---|
| 6-8 add-ons mixing every axis | One axis, 3 rungs. Scope is not ambition |
| Persona role-play ("write as an auditor") | Borrow the method: trace each claim back to its source records, the way an auditor does |
| Target 2x better | Order of magnitude, framed as reasonable |
| Starting the bigger job | Menu plus prompt; the user picks |

Why the framing works: specific hard goals beat "do your best" (Locke and Latham's goal-setting research), and believing a thing is possible raises what gets attempted.
