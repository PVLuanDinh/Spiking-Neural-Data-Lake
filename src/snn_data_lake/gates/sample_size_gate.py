"""P1 sample-size gate -- every pre-registration carries a "Sample size (P1)" section with its fields.

Rule enforced: docs/POLICIES.md, "P1 amendment -- sample size is measured, and a campaign runs
sequentially" (landed in fb7b6581, 2026-10-24). Its Gate specification, verbatim:

    "a check that every pre-registration carries the section's fields, read from the file as it stands
    at HEAD (measured SD, effect, target, looks or the one-shot reason, spending function, futility,
    cap), with a planted-missing red; the pre-registrations frozen before this amendment landed are a
    CLOSED list, grandfathered by name when the gate is built (ancestry is not the trigger: a branch
    merged after the landing would slip past it). Count it before this marker retires."

# distinct-from: p5b_gate.py -- that one checks that a native Rust module's header cites a pre-registration
# recording the six P5b criteria; this one reads the evidence markdown itself for the P1 section. Same word
# "pre-registration", different corpus and job. null_scale_gate.py is the shape precedent AND the reuse
# source: its fence-aware heading/section reader and `Red` are imported, not copied (P2).

A pre-registration is a markdown file the repo marks as one by either of two reproducible rules (those of
specs/022-unified-brain-arc/evidence/p1-sample-size-grandfather.md, whose lists this gate's are built from):

    R1  a heading, anywhere in the repo (`*.md`, outside code fences), that names a pre-registration
    R2  an evidence file (`specs/**/evidence/*.md`) that says `pre-?regist` or `prereg` anywhere in its text

The gate checks R1 UNION R2. R2 reaches evidence files whose body, not heading, declares the pre-registration; R1
reaches files outside the evidence directories (a session record whose heading restates a design). Neither contains
the other. Vendored and generated trees (dot-directories, node_modules, target, graphify-out) are not scanned.
Each pre-registration owes a heading named "Sample size (P1)" (any level, outside a code fence); the text of all such
sections of the file is read together and must carry each field by its word:

    measured SD  `SD` | `standard deviation`      effect    `effect` | `mde`        target  `target`
    looks        `look(s)`                          spending  `spending` | O'Brien | Pocock
    futility     `futility`                         cap       `cap`

A section with a one-shot line is a fixed count (the amendment's item 3): it owes the measured SD, the effect and the
target. The line must state a reason (six words or more) and must not be negated ("not a one-shot design"); a bare or
negated one-shot claim waives nothing and the sequential fields are owed.

What "frozen" means (the freeze marker rule): a file is frozen only when its OWN TEXT says so, with a line that
carries a freeze marker (`Freeze commit <sha>`, `Status: FROZEN`, `frozen at/in <sha>`). Never a commit subject: an
author controls a subject exactly as they control the word DRAFT, so this gate never reads one and a commit
subject saying "freeze" with no marker in the text grandfathers nothing and ends no deferral. Only a file frozen
before the landing, shown by execution (a dated read in its own text), is grandfathered, and only by name: a file
executed before the landing qualifies; a commit reference alone is not evidence of a freeze, and a commit that
froze it is history, not a freeze.

Three closed lists, all by file name (never by ancestry):
  GRANDFATHERED          frozen before the landing, shown by execution (a dated read in its own text); exempt whole, so a later edit to a grandfathered file is
                         not read by this gate (the list file says a section added later is not grandfathered;
                         that stays review-enforced). Evidence files only: every entry is a file the scan reads.
  OWES_AT_FREEZE         drafts that have not frozen (or not run) by the landing: name -> ISO expiry date. Deferred and printed on
                         every run until the expiry (R-DEFERRAL-EXPIRED) or until a line of the file says it froze
                         (R-FROZEN-DEFERRED); the author-maintained word DRAFT neither buys nor ends a deferral.
                         An expiry is a forcing date, renewable only by a dated integrator commit giving the reason
                         (each renewal an enforcer-reviewed build, D-74).
  NOT_PREREGISTRATIONS   files R1 or R2 matches that say of themselves they are not a pre-registration (references,
                         policy text, retroactive records); each carries its reason in a comment.
A name in any list whose file is gone (or, for GRANDFATHERED, is no longer an R1/R2 match) is R-STALE-GRANDFATHER,
so the lists only shrink.

The list file's section 4 names the files it keeps owing the section (integrator ruling 2026-10-24, #5196); the gate
reads it and reds R-LIST-CONFLICT when GRANDFATHERED names one, or names a file that sections 3 and 4b do not list,
so a lane adding a name to GRANDFATHERED fails unless the same commit edits the integrator-ruled list file, which
review sees (a missing list file is not red: a temporary test tree has none).
Files are the ones git tracks (`git ls-files`), so the verdict does not depend on untracked working-tree litter; a
tree that is not a git checkout (a temporary test tree) is walked instead. Every run prints the scan mode
("scan: git ls-files", "scan: walk", or "scan: walk, git failed: <err>"), so a fallback is never silent.

Two NO-CLAIM STATUSES (defined 2026-12-10, A+B compose ruling at 45a73a1f3 -> bb36e2be0). A row that is not
sized and makes no counted claim may declare one IN ITS OWN TEXT instead of carrying the section, with the line
`Sample-size status (dated YYYY-MM-DD): <STATUS>` and an optional scope `, section N` (default: the whole file):
  UNSIZED_CLOSED   the row was closed by its own failed power simulation and no seed was spent. Its text cites the
                   sim (a `*power-sim*.py` path) and says "no seed spent". Red R-UNSIZED-FIELD when either is
                   missing; R-UNSIZED-CITED when a line of another file names the row (and its section, when
                   scoped) with a claim word (evidence for/that, shows, confirms, supports, proves, PASS).
  DEV_MEASUREMENT  the row measured a mechanism on dev seeds and makes no counted claim. Its text carries a dated
                   line saying "dev seeds, no counted claim" (R-DEV-FIELD); every line of another file naming it
                   (and its section, when scoped; `*.md` and `*.py` both) says "dev seeds" and no claim word (R-DEV-CITED): a sized row is
                   owed before any confirmatory claim.
Neither status may be applied to a row with a counted run (R-STATUS-COUNTED): a grandfathered (executed) file, a
file that carries a complete Sample size (P1) section (a sized row), or a line in the status's scope saying seeds
ran or were spent, or naming a counted read/result/seeds or a confirmatory read, un-negated.
PER DOCUMENT: the gate reads whole files, so a status exempts the WHOLE file from R-NO-SECTION/R-FIELD. A scoped
status (`, section N`) narrows only the counted-run scan and the citation match to that section ("section N",
"sec N" or "§N" beside the file's name); a file whose other sections hold a sized row must carry the section
instead, which R-STATUS-COUNTED forces.

THE MARGIN FIELD (2026-12-21, Dec 21 research item 1; g3-tost-retention-matrix-DESIGN-1221.md D3-D4, r1 folds
F1-F7). A complete Sample size (P1) section whose text names an equivalence, TOST, non-inferiority or no-loss reading
(TOST, equivalence, non-inferior, no loss, loses nothing, no worse; "unchanged" and "dormant" are vocabulary, not a
reading) owes, in that text, a line starting `margin:` whose value is a number, bare or named (`margin: 0.03`,
`margin: delta_NI = 0.03`; OWED, TBD or "see 2.3" is not a number): the margin declared before data. Else R-MARGIN.
It is read only after R-NO-SECTION/R-FIELD pass and never for a grandfathered or statused file (a status's `sized`
is unchanged); a deferred file defers it. MARGIN_EXEMPT names, closed and by name, the files it would red when it
was built, each `executed` (exempt for good) or `draft` (exempt only until a line of the file matches FREEZE_RE: a
draft owes its `margin:` line at freeze); a test pins that each entry still needs it (no stale check here: a
temporary test tree holds none of them).

What it reds: R-NO-SECTION, R-FIELD, R-MARGIN, R-STALE-GRANDFATHER, R-DEFERRAL-EXPIRED, R-FROZEN-DEFERRED,
R-LIST-CONFLICT, R-UNSIZED-FIELD, R-UNSIZED-CITED, R-DEV-FIELD, R-DEV-CITED, R-STATUS-COUNTED.
What it cannot do, and says so on every run: judge whether a number is right, a simulation was run, or a
boundary is sound (the policy-enforcer and the panel do). It cannot see who moved a date in OWES_AT_FREEZE:
review enforces that. It checks that each field is WRITTEN. render()'s LIMIT line states all of
these.

  python -m snn_data_lake.gates.sample_size_gate [--assert | --self-check | --census]

Bare invocation is --assert (the run_selfchecks.py convention).
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import tempfile
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from snn_data_lake.gates.docs_only_battery import _git
from snn_data_lake.gates.null_scale_gate import Red, _lines, _section, _structure

REPO = Path(__file__).resolve().parents[3]

# the landing commit is fb7b6581 (it added "### P1 amendment" to docs/POLICIES.md); GRANDFATHERED is by name, not ancestry
LIST_FILE = "specs/022-unified-brain-arc/evidence/p1-sample-size-grandfather.md"
SKIP_DIRS = frozenset({"node_modules", "target", "graphify-out", "__pycache__"})
PREREG_RE = re.compile(r"pre-?regist|prereg", re.I)
HEADING_RE = re.compile(
    r"pre-?registration|prereg", re.I
)  # R1's exact heading rule (the list file)
SECTION_RE = re.compile(r"sample size \(p1\)", re.I)
ONE_SHOT_RE = re.compile(r"one-shot", re.I)
NEGATED_RE = re.compile(
    r"\b(?:not|never|isn't|non|no)\b[\s\w,'-]{0,25}?one-shot"
    r"|one-shot\b[\s\w,'-]{0,15}?\b(?:not|never)\s+(?:a|one)\b",
    re.I,
)
ONE_SHOT_MIN_WORDS = 6
# a line that says a deferred file froze: its freeze commit, a FROZEN status, "frozen at/in <sha>"
FREEZE_RE = re.compile(
    r"freeze commit|status:?\W*frozen|\bfrozen\s+(?:at|in|by commit)\W{0,3}[0-9a-f]{7,}", re.I
)
FIELDS = {
    "measured SD": r"\bSD\b|standard deviation",
    "effect": r"\beffect\b|\bmde\b",
    "target": r"\btarget\b",
    "looks": r"\blooks?\b",
    "spending": r"spending|O'Brien|Pocock",
    "futility": r"futility",
    "cap": r"\bcap\b",
}
ONE_SHOT_FIELDS = ("measured SD", "effect", "target")
# the two no-claim statuses (defined 2026-12-10; the module docstring carries each definition and its reds)
STATUSES = {
    "UNSIZED_CLOSED": "2026-12-10: closed by its own failed power sim; no seed spent; never cited as evidence",
    "DEV_MEASUREMENT": "2026-12-10: dev seeds, no counted claim; cited only as dev seeds; sized row owed first",
}
STATUS_RE = re.compile(
    r"sample-size status \(dated (\d{4}-\d{2}-\d{2})\):\W*(UNSIZED_CLOSED|DEV_MEASUREMENT)"
    r"(?:,\s*section\s+(\d+))?",
    re.I,
)
POWER_SIM_RE = re.compile(r"[\w.-]*power-sim[\w.-]*\.py")
NO_SEED_RE = re.compile(r"no seed (?:was )?spent", re.I)
DEV_LINE_RE = re.compile(r"dev seeds, no counted claim", re.I)
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
CLAIM_RE = re.compile(
    r"\bevidence (?:for|that)\b|\bshows?\b|\bconfirm(?:s|ed|atory)?\b|\bsupports?\b|\bproves?\b"
    r"|\bPASS(?:ED)?\b",
    re.I,
)
COUNTED_RE = re.compile(
    r"\bseeds? (?:were |was )?(?:ran|run|spent)\b|\bcounted (?:read|result|seeds?|runs?)\b|\bconfirmatory read\b",
    re.I,
)
#: the STRUCTURED field a row with a counted run carries (A+B 2026-12-10): `counted_seeds: <list or range>`
COUNTED_FIELD_RE = re.compile(r"^\W*counted_seeds\s*:", re.I)
#: rows whose "counted run" words name ANOTHER row's run, exempt by name AND the file's sha256 over LF line ends (any edit voids
#: the exemption, so the words are re-read): survival-draw cites the unit-source re-cut's counted run throughout
COUNTED_WORDS_EXEMPT = {
    "specs/022-unified-brain-arc/evidence/g3-survival-draw-DESIGN-1208.md": "6758e458aeb25ad0dbf77c7a7c3ab114e7d9309746dfb6c6f446744ab2c6ff89",
}
NEG_RE = re.compile(r"\b(?:no|not|never|none|nothing)\b", re.I)
#: the margin field (2026-12-21; r1 F2, F6): a section naming one of these readings owes a line starting `margin:`
#: whose value is a number, bare or named (`margin: 0.03`, `margin: delta_NI = 0.03`); OWED, TBD, "see 2.3" are not.
#: r3 (lens B B6): the number is above zero and not a date ("2026-12-31", "0", "-0.03" are not)
EQUIVALENCE_RE = re.compile(
    r"\bTOST\b|\bequivalence\b|\bnon[- ]?inferior|\bno loss|\bloses nothing\b|\bno worse\b", re.I
)
MARGIN_RE = re.compile(r"^\W*margin\s*:[\s*_`]*(?:[^\W\d]\w*\s*=\s*)?([-+]?[\d.][\d.\-/]*)", re.I)
_MARGIN_VALUE = re.compile(r"\+?(?:\d+(?:\.\d*)?|\.\d+)")
#: r3 (lenses A+B): what may not follow the value: an exponent, or a month word (a date in words)
_MARGIN_TAIL = re.compile(
    r"[eE]|\s*(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b", re.I
)


def _margin_line(text) -> bool:
    """A line starting `margin:` whose value (the token after it, a sentence's last '.' dropped) is a
    positive number and not a date."""
    m = MARGIN_RE.match(text)
    token = m.group(1).rstrip(".") if m else ""
    if m and _MARGIN_TAIL.match(text, m.end()):
        return False
    return bool(_MARGIN_VALUE.fullmatch(token)) and float(token) > 0


_EV = "specs/022-unified-brain-arc/evidence/"

# The pre-registrations frozen before the landing, shown by execution (a dated read in its own text), by name
# (71 evidence files): a commit reference alone is not evidence of a freeze. The 76 of
# p1-sample-size-grandfather.md at c9d0c097 less its three R1 reference files outside the evidence directories
# (NOT_PREREGISTRATIONS) and less g3 and g5 (OWES_AT_FREEZE: never run, or a post-landing Part E). g2 is here: the
# list calls it DRAFT, but it was executed before the landing (its section 5.1 is a confirmatory read dated
# 2026-10-07; 6bc97430, 2026-10-03, is history, not a freeze); list section 4 no longer keeps it owing.
# May shrink only by deleting an entry in the same commit as its file (R-STALE-GRANDFATHER). Regenerate the
# candidates with `--census`.
GRANDFATHERED: frozenset[str] = frozenset(
    {
        *(
            _EV + name + ".md"
            for name in (
                "c0-everyday-battery",
                "docs-only-battery",
                "encoder-path-root",
                "engine-structure-2026-09-25",
                "g0a-chat-correction",
                "g0b-reply-consumes-route",
                "g0c-learner-persists",
                "g1a-causal-contract",
                "g1b-pool-selection",
                "g1c-carried-state",
                "g2-taught-problems",
                "g3-t0-baseline",
                "g4-wiring-prior",
                "g5-handoff-repair-2026-10-11",
                "g6-sleep-durable-memory",
                "g7-organizing-unit",
                "g7-unit-label-gate",
                "g8-reorganization",
                "gates-for-the-ratified-rows",
                "insula-level-arms-production",
                "insula-p8-engine-reach",
                "jepa-collapse",
                "jepa-live-floor",
                "l-exit",
                "l-parallel-arms",
                "l1b-synaptic-online",
                "l1c-online-readout",
                "l2-grow-on-plateau",
                "l4-resume-and-the-append-ceiling",
                "l4b-append-ceiling-nonstationary",
                "l4c-ignition-is-coalition-size",
                "l6-immortal-vs-consolidation",
                "learning-rules-1019",
                "null-scale-triage",
                "og1-organoid-stream",
                "p8-null-scale-gate",
                "q2-surprise-context",
                "r1-bounded-recall",
                "r2-typed-replay-hydration",
                "r3-replay-growth-composition",
                "s1-genome-fanin-ab",
                "s1-placement-null",
                "s1-unit-blocks",
                "s2-exit",
                "s2-real-percept-stream",
                "s2b-growing-learner-lake-record",
                "s2c-rotating-stream-refused",
                "s3-neuron-pager",
                "s4-lake-compactor",
                "s5-paging-null",
                "s6-kernel-wire",
                "sc-012a-width",
                "scoring-path-abstention",
                "t062-h01-ingest",
                "t063-prior-drift-harness",
                "t069-cerebellar-rule",
                "t070-integration-kernel",
                "t077-metacognition",
                "t078-attention-schema",
                "t079-agency",
                "t080-temporal-binding",
                "t081-report-order",
                "t082-social-cognition",
                "t090-conclusion-plate",
                "t101-brian2-contract",
                "trainer-retirement",
                "trajectory-audit-2026-09-01",
                "w-exit",
                "w1-goal-curriculum",
                "w2-context-latents",
                "w3-world-baselines",
            )
        ),
    }
)
# Drafts that have not frozen, name -> ISO date the deferral lapses (lane-set, integrator to ratify in the promotion
# commit: past it the file reds R-DEFERRAL-EXPIRED until it carries the section). A forcing date,
# renewable only by a dated integrator commit giving the reason (each renewal an enforcer-reviewed build, D-74);
# the gate cannot see who moved a date, review does. g3-growth-loop never ran (every
# amendment is "PRE-DATA", its A4 says the campaign instrument is ABSENT) and the list file's section 4 keeps it
# owing (integrator ruling, D-73): a commit subject saying "freeze" is not a freeze. g5-readout-variants was
# frozen before the landing, shown by execution (a dated read in its own text); Parts A-D ran
# 2026-10-07, but its Part E (drift-surviving relational readout) was added as a DRAFT on 2026-10-27, so the file as a whole is not grandfathered and Part E owes the section when it freezes.
# RENEWAL 2026-11-30 (ARC7 close, owner word "renew"): all four lapsed (g3/g5 on 2026-11-05, aii/p4b on 2026-11-15) and
# were red unseen because per-part unit 1 never ran S1; the ARC7 closing battery (runner a1057002cd6e) found them. Reason:
# none of the four rows has frozen or run since, and each section needs measured numbers from a run that has not
# happened, so writing it now would invent them. Renewed to 2026-12-31; previous dates kept in the comments.
# RENEWAL 2026-12-23 (reviewers A and B, landing batch 6; previous date 2026-12-31 for every row): five rows re-dated
# one by one, each with its reason below. Closed the same day: g9-item4 (already in NOT_PREREGISTRATIONS), p4b (its
# `target` line is written), the posed-reader band (a retroactive section, NOT compliant), and the five files under
# "closed 2026-12-23" in NOT_PREREGISTRATIONS.
OWES_AT_FREEZE: Mapping[str, str] = {
    # C16g is sized already, in the AMENDMENTS file; this file's own section, which cites that one, is owed
    _EV + "g3-growth-loop.md": "2027-02-28",  # was 2026-11-05, 2026-12-31
    # Part E is a draft and D1's confirmation has not run; after the live-pool look, which waits on batch 6
    _EV + "g5-readout-variants.md": "2027-02-28",  # was 2026-11-05, 2026-12-31
    # "PREREG TEXT ONLY, no data" (lines 3-4): its owner freezes it with a section or withdraws it
    "docs/handoff/phase-b/D4-A22-DRAFT.md": "2027-02-15",
    # "DRAFT (NOT FROZEN)" (line 1); "Pre-data: no Part D or T2 number exists" (line 5): T2's own row decides its use
    _EV + "g4-part-d-amendment-DRAFT-1205.md": "2027-02-15",
    # "Nothing built"; "Power: simulate before any seed claim" (lines 4, 103). G3 proposes closing it, once Luan, whose
    # ask it came from, has heard why
    _EV + "g3-newborn-window-DESIGN-1208.md": "2027-01-31",
}
# R-MARGIN's closed list (2026-12-21; r1 lens A F1, F3), by name -> how long: the files whose complete section named
# such a reading with no `margin:` line when the field was built. Each comment says where its margin is, quoting the
# file; none is this lane's to edit. `executed`: exempt for good (the file ran and is not edited again). `draft`:
# exempt only until a line of the file matches FREEZE_RE (a draft owes its `margin:` line at freeze: R-MARGIN then).
MARGIN_EXEMPT: Mapping[str, str] = {
    # Executed: "Added 2026-12-17, AFTER blocks 2 and 3 ran" (line 229). Its margin 0.03 is in prose, in
    # "**FIXED = outcome A or B**: one-sided 95% lower bound of mean(landing - main)" (lines 31-32,
    # "> -0.03"; "non-inferior at 0.03 on fresh seeds") and in "Effect: the non-inferiority margin 0.03"
    # (line 244, "(FIXED = one-sided 95% lower bound of mean d > -0.03)")
    _EV + "ORACLE-FRESH-BLOCK-PREDATA-1214.md": "executed",
    # A draft: "Status: DRAFT, NOT FROZEN, NOTHING RUN." (line 3). Its section reads
    # "every non-inferiority bound of 4.3 item 2 holds" (line 374); m_L, m_M, m_A are
    # "the A/A noise-floor margins of section 4.3 item 2 (OWED, item 5)" (line 146)
    _EV + "a1-lake-annealing-prereg-DRAFT.md": "draft",
    # A draft: "Status: DRAFT. Nothing in this file is frozen, and nothing has been run." (line 3).
    # Its R1.11 (pre-data) fixed "**delta = 0.05** on the normalized held-out score" (line 680)
    # "for EVERY leg: superiority, equivalence, non-inferiority and the damage check" (lines 680-681);
    # only its P1 table row says "Claimed effect (delta) | **OWED before the pilot**" (line 245), and
    # its section has no `margin:` line
    _EV + "g9-campaign-prereg-DRAFT.md": "draft",
}
# Matched by R1 or R2, but say of themselves they are not a pre-registration. Reasons:
NOT_PREREGISTRATIONS: frozenset[str] = frozenset(
    {
        # the P1 list and two retroactive records
        _EV + "p1-sample-size-grandfather.md",
        _EV + "p5b-pfc-rng-record.md",
        _EV + "p5b-retroactive-record.md",
        # R1 headings that cite or define pre-registration, not register one (the old list's R1 reference files)
        "docs/AGENT_COLD_START.md",  # 8.8: what an invented method owes (policy text)
        "specs/011-h01-neurogenesis-prior/decisions.md",  # RE-DECISION citing T063's pre-registration 2.12
        "specs/022-unified-brain-arc/quickstart.md",  # S2 note citing a panel's pre-registration-honesty lens
        "research/cloud-replies/REPLY-2-FROM-CLOUD-SESSION-2026-10-28.md",  # item 4 names a branch "...-prereg-..."
        # a session record restating d1's design; the registration is d1-readout-staleness.md, which carries the section
        "research/representational-drift/SESSION-RECORD-2026-10-27.md",
        # a code design note (encoder swap journal + replay); it says "pre-registration" only to cite G9/PR 37 rows
        _EV + "encoder-swap-joined-rows-DESIGN-DRAFT.md",
        # the D0 Part A DEV reading (descriptive, 4 mice); the registration is d0-partA-heldout-prereg.md, which
        # carries the section (final project, 2026-11-15)
        "research/representational-drift/PARTA-DEV-2026-11-02.md",
        # G9 design input: its own status line says "Nothing in this file is a pre-registration" (the G9 pre-registration
        # is g9-campaign-prereg-DRAFT.md); ARC 6 integrator, 2026-11-01
        _EV + "g9-campaign-design-input-DRAFT.md",
        # D9 STRUCTURAL null record (ARC7): names its out-of-tree PREREG but registers no run, 0 ticks; its own text says it
        # is not a pre-registration. Found R-NO-SECTION by the ARC7 closing battery (S1, 2026-11-30), unseen by unit 1.
        _EV + "d9-copy-init-structural-null.md",
        # Lane E2/E2b/E5 phase reports and E2b's build design, brought to main by the int3 compose (landing 2026-12-03).
        # R2 matches them only because they QUOTE other pre-registrations (G3's 2.5; the Rust phase-0 report's "Phase 1a"
        # criteria) or say "pre-registered batch"; each records design + tests or a measured result and registers no run.
        # Unlike the rows above they do not say so of themselves in those words (disclosed): their titles name them reports.
        _EV + "DESIGN-E2b.md",
        _EV + "LANE-REPORT-E2.md",
        _EV + "LANE-REPORT-E2b.md",
        _EV + "LANE-REPORT-E5.md",
        # G3 ONTO MAIN 2026-12-10, carried by the G3 tip (red there too, 3426012c3). Two say so of themselves:
        # "a report-only look at the EXPOSED counted run ... no seed was claimed" (lines 3-4); its counted rows are registered
        # in g3-filtered-births-DESIGN-1208.md, which carries the section
        _EV + "g3-learnability-look-1208.md",
        # "Measuring plan (report only; after the build; its own prereg ...)" (line 176): the measurement is registered elsewhere
        _EV + "grown-output-band-DESIGN-1206.md",
        # The other four only CITE a pre-registration, like the E2/E5 rows above (disclosed: not in those words of themselves):
        # a reviewer's sign of the POOL-births counted read, quoting its "pre-registered comeback rule" (line 15)
        _EV + "A-sign-pool-births-counted-1209.md",
        # PR 23's battery-owed log ("Each line: part | commit(s) | checks owed", line 4); it names prereg files
        _EV + "BATTERY-OWED-PR23.md",
        # a reader-disposition record ("It adds no rule", line 4); its table names prereg files by path
        _EV + "WAKE-STORE-ROTATION-READERS-1205.md",
        # "a measured finding plus a proposed fix" (line 3); line 132 quotes "pre-registration wording" of a FAILED CONTROL
        _EV + "topk-tie-order-DESIGN-1206.md",
        # A+B compose ruling 2026-12-10: the row's DESIGN, not its registration. Its dated correction (line 6) says so
        # of itself and names g3-unit-source-recut-INTENTS-1207.md as the counted run's pre-registration (seeds chosen,
        # not derived; the INCONCLUSIVE read stands, labelled not sized)
        _EV + "g3-unit-source-row-DESIGN-1207.md",
        # A+B 2026-12-10 (round 3): an AMENDMENT to CI0 v3 / CI1 v6 that changes no sample size (its correction 1
        # says so); the sizes stay the amended registrations'
        _EV + "ci1-prereg/AMENDMENT-CI0v3-CI1v6-control-no-prune-1210.md",
        # PR 102 (reviewer C, 2026-12-21): four Dec 15 G3 records that CITE G10's or G3's pre-registration and
        # register no measurement (each quotes its own "nothing measured" line). g3-generated-growth-AMENDMENTS-DRAFT
        # is NOT here: it registers C16g and carries its own section (reviewer B's objection). Not listed anywhere, so noted here: the F5 v1 reach read
        # (f5-v1-reach-read-PREREG-DRAFT-1215.md) carries a P1 section written AFTER its read (sec 9, 2026-12-21),
        # not a pre-data sizing; it is UNSIZED (fixed n = 8, no power before the read).
        # a design answering G10 N36 r2: "Nothing here is built; nothing is measured" (line 7)
        _EV + "g10-t6b-in-sitting-growth-DESIGN-1215.md",
        # a build design: "Nothing here is a measurement" (line 8)
        _EV + "g3-n37-reader-rate-path-DESIGN-1215.md",
        # a build design: "Nothing in this note is built yet" (line 4); it registers no read
        _EV + "g3-n39-b3-served-port-DESIGN-1215.md",
        # an A+B disposition record on the port flag: it decides a flag and registers no read (no seed, no rule)
        _EV + "multi-problem-port-P3-RECOMMENDATION-1215.md",
        # PR 65's engine design review pack: byte-exact excerpt files ("Byte-exact excerpts/copies ... Nothing here is
        # new text"), copied from pre-registrations on other branches so reviewers can read them; they register no run.
        # Found R-NO-SECTION by the combined full battery on ce7fa6da5 (2026-12-13).
        _EV + "engine-design-review-1210/pack/EXCERPTS-after-d21-1210.md",
        _EV + "engine-design-review-1210/pack/EXCERPTS-join-picking-1210.md",
        _EV + "engine-design-review-1210/pack/EXCERPTS-other-branches-1210.md",
        _EV + "engine-design-review-1210/pack/EXCERPTS-owner-answers-1211.md",
        _EV + "engine-design-review-1210/pack/EXCERPTS-sweep-1210.md",
        # G10 pointer file: its own text says "Pointer file only: it decides nothing"; it names g10-prereg-DRAFT.md
        # (which carries the section) and registers no run. Found R-NO-SECTION on draft PR 28 merged over main
        # (2026-12-14, G10 freeze-ready build).
        _EV + "g10-INDEX-after-r22-2026-12-10.md",
        # Four G10 designs that cite a pre-registration. Each says of itself (line 3, added 2026-12-23): "Not a
        # pre-registration ... this file is a design; it registers no run, seed or counted read", and names the file that does.
        _EV + "g10-composite-answer-label-DESIGN-1215.md",
        _EV + "g10-pilot-runner-DESIGN-1215.md",
        _EV + "g10-red7-multipass-DESIGN-1221.md",
        _EV + "g10-routing-record-E5-10-DESIGN-1221.md",
        # G9 lifting amendment: names the conditions that lift the re-cut's holds; it registers no run and points at
        # g9-campaign-prereg-DRAFT.md (R1.23), which carries the section. Found R-NO-SECTION on the cloud finish
        # thread's merged head (2026-12-14).
        _EV + "LIFTING-AMENDMENT-1214.md",
        # G9 item-4 values draft: the values the campaign pre-registration's section 6 item 4 will register; it
        # registers no run and points at g9-campaign-prereg-DRAFT.md section 4, which carries the section. Found
        # R-NO-SECTION by the selected battery 1217c (2026-12-21).
        _EV + "g9-item4-values-DRAFT-1217.md",
        # its companion, the sign-off text for reviewers C and D: says of itself (line 3) that it is not a
        # pre-registration; the sizes it proposes register only by a dated line in g9-campaign-prereg-DRAFT.md
        _EV + "g9-first-counted-run-SIGNOFF-DRAFT-1223.md",
        # G9 path arms (2026-12-28): what seven arms are as built, and what they still wait for. They register no run
        # and no size; g9-campaign-prereg-DRAFT.md section 4 carries the section
        _EV + "g9-path-arms-AMENDMENT-DRAFT-1228.md",
        _EV + "g9-path-arms-OWED-TEXTS-DRAFT-1228.md",
        # PR 81's grown cascade design note ("DESIGN ONLY, for the reviewer debate", line 1); it says
        # "pre-registration" only to say plasticity or recurrence would need their own. Registers no run. Found
        # R-NO-SECTION by the selected battery on PR 89 (landing-batch-r3-1216b/c, 2026-12-16).
        _EV + "GROWN-CASCADE-DESIGN-1205.md",
        # Route R3's build record (PR 89): it registers no run; block 3 is "pre-registered in
        # ORACLE-FRESH-BLOCK-PREDATA-1214.md" (its section 5), which carries the section. Same battery finding.
        _EV + "ORACLE-ROUTE-R3-1216.md",
        # PR 108's grid designs. Each is a design and registers no run, and says so of itself in a line added
        # 2026-12-21 (the first line number in each comment below): "Not a pre-registration: this file is a design; it
        # registers no run, seed or counted read. The A-level reads are pre-registered by the exam thread's prereg on
        # PR 106." R2 matches them only because they cite that pre-registration or a frozen one. Found R-NO-SECTION
        # by reviewer D on 3be1d7fc (2026-12-21).
        # the engine route (line 14): "The ladder (PR 106) owns runs, seeds and pre-registration" (line 87)
        _EV + "grid-engine-route-DESIGN-1215.md",
        # the held readers' rebind (line 15): "no frozen prereg" (line 205), the A0/A1 prereg's pins (lines 451, 560)
        _EV + "grid-held-rebind-DESIGN-1221.md",
        # the held readers' vote (line 3): "the A0/A1 prereg's section 17 pin is the exam" thread's (line 384)
        _EV + "grid-vote-DESIGN-1221.md",
        # grid in/out (line 12): "NOT in scope: ... any frozen pre-registration" (lines 7-9), the scorer's --prereg (156)
        _EV + "grid-io-DESIGN-1215.md",
        # the reader's reading (line 13): its N-2 statement cites the A0/A1 prereg's sections 18 and 12 (lines 124, 145)
        _EV + "grid-reading-DESIGN-1221.md",
        # G3 challengers design note (CLONE / CLONE_PERM built dormant, unregistered); its status line says it
        # "is not a pre-registration: it registers no run", and it says "pre-registration" only to name what a
        # future one must do (D2.8). Found R-NO-SECTION by the r0 lenses (2026-12-21), the GROWN-CASCADE precedent.
        _EV + "g3-growth-challengers-DESIGN-1221.md",
        # closed 2026-12-23 (reviewers A and B): each says so in a dated line of its own; none may be run as it stands
        _EV + "f5-feed-gain-v2-DESIGN-1215.md",  # withdrawn, never run
        # stopped at its dev gate on 50193; its counted run never ran
        _EV + "g3-context-witness-DESIGN-1208.md",
        # withdrawn, never run; its question stays open (G3)
        _EV + "g3-retention-fresh-block-PLAN-DRAFT-1205.md",
        _EV + "one-grower-d1-standing-renewal-1205.md",  # its owed reads are on GAP4's list
        # frozen in a separate file; the pilot ran and was refused; the deciding read never ran (C+D acknowledged)
        "docs/handoff/JOIN-CONTRAST-PREREG-DRAFT-1205.md",
    }
)


@dataclass
class Report:
    reds: list[Red] = field(default_factory=list)
    counts: dict[str, int] = field(default_factory=dict)
    deferred: list[str] = field(default_factory=list)
    scan: str = ""

    def codes(self) -> set[str]:
        return {r.code for r in self.reds}


def _markdown(root: Path) -> tuple[list[str], str]:
    """(repo-relative `*.md` paths under root outside dot-directories and SKIP_DIRS, the scan mode): the files git
    tracks when root is a git checkout (untracked litter must not change the verdict), else a directory walk."""
    mode = "walk"
    if (root / ".git").exists():
        try:
            out = _git("ls-files", "-z", "--", "*.md", root=root)
        except (subprocess.CalledProcessError, OSError) as err:
            detail = (getattr(err, "stderr", None) or str(err)).strip().splitlines()
            mode = f"walk, git failed: {detail[-1] if detail else type(err).__name__}"
        else:
            kept = []
            for rel in sorted(out.split("\0")):
                parts = rel.split("/")
                skip = any(p.startswith(".") or p in SKIP_DIRS for p in parts[:-1])
                if rel and not skip and (root / rel).is_file():
                    kept.append(rel)
            return kept, "git ls-files"
    walked = []
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in SKIP_DIRS)
        for name in sorted(files):
            if name.endswith(".md"):
                walked.append((Path(dirpath) / name).relative_to(root).as_posix())
    return walked, mode


def _rows_under(text: str, heads: tuple[str, ...], rows_only: bool) -> frozenset[str]:
    """The `*.md` paths of the list file between a heading that starts with one of heads and the next heading
    (`rows_only`: only table rows, so prose naming a file lists nothing)."""
    names, inside = set(), False
    for line in text.splitlines():
        if line.startswith(("# ", "## ", "### ")):
            inside = line.startswith(heads)
        elif inside and (not rows_only or line.startswith("|")):
            names.update(re.findall(r"`([^`]+\.md)`", line))
    return frozenset(names)


def _owed_by_list(text: str) -> frozenset[str]:
    """The files section 4 of the list file keeps owing the section (4b and later are not section 4's owing rows)."""
    return _rows_under(text, ("## 4.",), rows_only=False)


def _listed_by_list(text: str) -> frozenset[str]:
    """The files the list file grandfathers: the table rows of its section 3 and of section 4b."""
    return _rows_under(text, ("## 3.", "### 3", "### 4b."), rows_only=True)


def _preregistrations(root: Path, paths: list[str]) -> dict[str, list]:
    """rel -> its lines, for every file R1 or R2 marks as a pre-registration (before any list is applied)."""
    found = {}
    for rel in paths:
        lines = _lines(root, rel)
        if rel.startswith("specs/") and rel.split("/")[-2] == "evidence":  # R2: the word anywhere
            hit = any(PREREG_RE.search(ln.text) for ln in lines)
        else:  # R1: a heading that names one
            hit = any(HEADING_RE.search(lines[j].text) for j, _ in _structure(lines)[0])
        if hit:
            found[rel] = lines
    return found


def _one_shot(body: str) -> str:
    """'ok' when a line claims one-shot with a stated, un-negated reason; 'bad' when one-shot is named but no
    line does; 'none' when it is not named."""
    named = [ln for ln in body.splitlines() if ONE_SHOT_RE.search(ln)]
    if not named:
        return "none"
    ok = any(not NEGATED_RE.search(ln) and len(ln.split()) >= ONE_SHOT_MIN_WORDS for ln in named)
    return "ok" if ok else "bad"


def _body(lines) -> str:
    """The text of all of the file's Sample size (P1) sections, read together."""
    heads = _structure(lines)[0]
    return "\n".join(
        ln.text for j, _ in heads if SECTION_RE.search(lines[j].text) for ln in _section(lines, j)
    )


def _problem(lines) -> Red | None:
    """None when the file carries a complete section; else the Red (without its path, set by the caller)."""
    body = _body(lines)
    if not body:
        return Red("R-NO-SECTION", "", 'no heading "Sample size (P1)" outside a code fence')
    shot = _one_shot(body)
    owed = ONE_SHOT_FIELDS if shot == "ok" else tuple(FIELDS)
    missing = [f for f in owed if not re.search(FIELDS[f], body, re.I)]
    if missing:
        note = (
            " (the one-shot claim has no un-negated one-shot reason, so it waives nothing)"
            if shot == "bad"
            else ""
        )
        return Red(
            "R-FIELD",
            "",
            f"the Sample size (P1) section does not write: {', '.join(missing)}{note}",
        )
    return None


def _margin(lines, froze=False) -> Red | None:
    """R-MARGIN, or None: a section naming an equivalence, TOST, non-inferiority or no-loss reading owes a line
    starting `margin:` whose value is a number (`froze`: a draft's MARGIN_EXEMPT entry ended at its freeze)."""
    body = _body(lines)
    if EQUIVALENCE_RE.search(body) and not any(_margin_line(t) for t in body.splitlines()):
        msg = (
            "the Sample size (P1) section names an equivalence, TOST, non-inferiority or no-loss reading and has "
            "no `margin:` line whose value is a number above zero, not a date (accepted: a line starting `margin: 0.03` or "
            "`margin: delta_NI = 0.03`)"
        )
        if froze:
            msg += "; its MARGIN_EXEMPT entry (a draft) ended when a line said the file froze"
        return Red("R-MARGIN", "", msg)
    return None


def _status(lines):
    """(status, section number or None) from the file's own status line, or None."""
    for ln in lines:
        if not ln.fenced and (m := STATUS_RE.search(ln.text)):
            return m.group(2).upper(), m.group(3)
    return None


def _scoped(lines, section):
    """The lines a status covers: the whole file, or the section whose heading starts `## N.`/`## N `."""
    if section is None:
        return lines
    for j, _ in _structure(lines)[0]:
        if re.match(rf"#+\s+{section}[.\s]", lines[j].text):
            return _section(lines, j)
    return []


def _sim_exists(root, rel, name) -> bool:
    """A cited power-sim file exists in the tree: beside the row, or by its repo path."""
    return (root / rel).parent.joinpath(name).is_file() or (root / name).is_file()


def _status_reds(rel, lines, status, section, cites, sized, root=REPO) -> list[Red]:
    """The reds a declared status owes (its own text, its counted-run guard, the text citing it)."""
    reds = []
    body = [ln.text for ln in lines if not ln.fenced]
    sims = [m.group(0) for t in body for m in POWER_SIM_RE.finditer(t)]
    if status == "UNSIZED_CLOSED" and not (
        any(_sim_exists(root, rel, n) for n in sims) and any(NO_SEED_RE.search(t) for t in body)
    ):
        msg = 'UNSIZED_CLOSED owes a cited power sim that EXISTS in the tree and the words "no seed spent"'
        reds.append(Red("R-UNSIZED-FIELD", rel, msg))
    if status == "DEV_MEASUREMENT" and not any(
        DEV_LINE_RE.search(t) and DATE_RE.search(t) for t in body
    ):
        reds.append(
            Red(
                "R-DEV-FIELD",
                rel,
                'DEV_MEASUREMENT owes a dated line "dev seeds, no counted claim"',
            )
        )
    import hashlib

    words_exempt = (
        COUNTED_WORDS_EXEMPT.get(rel)
        == hashlib.sha256((root / rel).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    )
    counted = [
        ln.text
        for ln in _scoped(lines, section)
        if not ln.fenced
        and (
            COUNTED_FIELD_RE.match(ln.text)
            or (
                not words_exempt
                and (m := COUNTED_RE.search(ln.text))
                and not NEG_RE.search(ln.text[: m.start()])
            )
        )
    ]
    counted += [ln.text for ln in lines if not ln.fenced and COUNTED_FIELD_RE.match(ln.text)]
    if sized or counted:
        why = (
            "it is grandfathered or carries a sized section"
            if sized
            else f"its text says: {counted[0].strip()[:80]!r}"
        )
        reds.append(
            Red("R-STATUS-COUNTED", rel, f"{status} applied to a row with a counted run ({why})")
        )
    for where, text in cites:
        if status == "UNSIZED_CLOSED" and CLAIM_RE.search(text):
            reds.append(
                Red(
                    "R-UNSIZED-CITED",
                    rel,
                    f"{where} cites this closed, unsized row with a claim word",
                )
            )
        if status == "DEV_MEASUREMENT" and (
            not re.search(r"dev seeds?", text, re.I) or CLAIM_RE.search(text)
        ):
            msg = f'{where} cites this dev measurement without "dev seeds", or as a claim'
            reds.append(Red("R-DEV-CITED", rel, msg))
    return reds


def _sources(root: Path) -> list[str]:
    """Repo-relative `*.py` paths (git's tracked view, else a walk): code comments cite rows too."""
    if (root / ".git").exists():
        try:
            out = _git("ls-files", "-z", "--", "*.py", root=root)
            return sorted(r for r in out.split("\0") if r and (root / r).is_file())
        except (subprocess.CalledProcessError, OSError):
            pass
    return sorted(
        p.relative_to(root).as_posix()
        for p in root.rglob("*.py")
        if not any(part.startswith(".") or part in SKIP_DIRS for part in p.relative_to(root).parts)
    )


def _citations(root, paths, rel, section) -> list[tuple[str, str]]:
    """(path:line, text) of every line of another tracked file naming rel (and its section, when scoped)."""
    name = rel.rsplit("/", 1)[-1]
    sec = None if section is None else re.compile(rf"(?:section|sec\.?|§)\s*{section}\b", re.I)
    out = []
    for other in paths:
        if other == rel:
            continue
        for ln in _lines(root, other):
            if name in ln.text and (sec is None or sec.search(ln.text)):
                out.append((f"{other}:{ln.no}", ln.text))
    return out


def check(
    root: Path = REPO,
    grandfathered: frozenset[str] | None = None,
    owes_at_freeze: Mapping[str, str] | None = None,
    not_prereg: frozenset[str] | None = None,
    today: date | None = None,
    margin_exempt: Mapping[str, str] | None = None,
) -> Report:
    grandfathered = GRANDFATHERED if grandfathered is None else grandfathered
    owes_at_freeze = OWES_AT_FREEZE if owes_at_freeze is None else owes_at_freeze
    not_prereg = NOT_PREREGISTRATIONS if not_prereg is None else not_prereg
    today = date.today() if today is None else today
    margin_exempt = MARGIN_EXEMPT if margin_exempt is None else margin_exempt
    report = Report()
    paths, report.scan = _markdown(root)
    marked = _preregistrations(root, paths)
    found = [rel for rel in marked if rel not in not_prereg]
    owing, carry = set(), 0
    list_file = root / LIST_FILE
    if list_file.is_file():
        text = list_file.read_text(encoding="utf-8")
        owed = _owed_by_list(text) & grandfathered
        for rel in sorted(owed):
            msg = f"{LIST_FILE} section 4 keeps this file owing the section; it cannot also be grandfathered"
            report.reds.append(Red("R-LIST-CONFLICT", rel, msg))
        for rel in sorted(grandfathered - owed - _listed_by_list(text)):
            msg = f"{LIST_FILE} sections 3 and 4b do not list this file; a lane cannot grandfather it by editing the gate"
            report.reds.append(Red("R-LIST-CONFLICT", rel, msg))
    statused = 0
    for rel in found:
        lines = marked[rel]
        if st := _status(lines):
            statused += 1
            sized = rel in grandfathered or _problem(lines) is None
            cites = _citations(root, paths + _sources(root), rel, st[1])
            report.reds += _status_reds(rel, lines, st[0], st[1], cites, sized, root)
            continue
        if rel in grandfathered:
            continue
        problem = _problem(lines)
        # a draft's exemption ends at its freeze (r1, lens A F1); an executed file's holds for good
        exempt = margin_exempt.get(rel)
        froze = exempt not in (None, "executed") and any(FREEZE_RE.search(ln.text) for ln in lines)
        if problem is None and (exempt is None or froze):
            problem = _margin(lines, froze)
        carry += problem is None
        if rel in owes_at_freeze:
            expiry = date.fromisoformat(owes_at_freeze[rel])
            if any(FREEZE_RE.search(ln.text) for ln in lines):
                msg = "a line says this file froze: delete its OWES_AT_FREEZE entry and write the section"
                code = "R-FROZEN-DEFERRED"
            elif expiry < today:
                todo = "delete the OWES_AT_FREEZE entry"
                if problem:  # r1 (lens B F7): the todo names the problem's code
                    what = "its `margin:` line" if problem.code == "R-MARGIN" else "the section"
                    todo = f"write {what} ({problem.code})"
                msg = f"the deferral lapsed on {expiry}: {todo}, or the integrator re-dates it"
                code = "R-DEFERRAL-EXPIRED"
            else:
                if problem:
                    report.deferred.append(rel)
                continue
            owing.add(rel)
            report.reds.append(Red(code, rel, msg))
        elif problem:
            owing.add(rel)
            report.reds.append(Red(problem.code, rel, problem.message))
    gone = 0
    for names, in_scan in ((grandfathered, True), (owes_at_freeze, False), (not_prereg, False)):
        for rel in sorted(names):
            if (rel not in marked) if in_scan else not (root / rel).is_file():
                gone += in_scan
                msg = f"list entry {rel!r} matches no current pre-registration file"
                report.reds.append(Red("R-STALE-GRANDFATHER", rel, msg))
    report.counts = {
        "pre-registrations found": len(found),
        "grandfathered": len(grandfathered) - gone,
        "deferred (owes at freeze)": len(report.deferred),
        "declared not a pre-registration": len(not_prereg),
        "owing the section now": len(owing),
        "carry the section": carry,
        "declare a no-claim status (UNSIZED_CLOSED / DEV_MEASUREMENT)": statused,
    }
    return report


def census(root: Path = REPO) -> list[tuple[str, str]]:
    """(path, code) of every pre-registration that would red with none of the section's three lists: the
    candidates for GRANDFATHERED, OWES_AT_FREEZE and NOT_PREREGISTRATIONS. A human sorts them by their frozen
    date. MARGIN_EXEMPT still applies (r1, lens B F7): the census sorts the section's candidates, not
    R-MARGIN's, whose closed list a test pins."""
    report = check(root, frozenset(), {}, frozenset())
    return [(r.where, r.code) for r in report.reds]


def render(report: Report) -> str:
    out = [
        "P1 SAMPLE-SIZE GATE -- every pre-registration derives its seed count (docs/POLICIES.md P1 amendment)"
    ]
    out.append(f"  scan: {report.scan}")
    out += [f"  {name}: {n}" for name, n in report.counts.items()]
    out += [f"  DEFERRED (owes the section at freeze): {rel}" for rel in report.deferred]
    out.append(
        "  LIMIT: the gate checks that each field is WRITTEN (by its word, over all of a file's Sample size (P1) "
        "sections together); it cannot judge that a number is right, that a simulation ran, or that a boundary "
        "is sound, it cannot see who moved an OWES_AT_FREEZE date, and a grandfathered file is exempt whole. "
        "A no-claim status's counted-run and citation checks read WORDS (a run named in other words, or a "
        "citation by another name than the file's, is not seen). R-MARGIN reads words too: a negated mention "
        "('we run no TOST') still owes a margin, a reading named only outside the Sample size (P1) section is "
        "not seen, and only a line starting `margin:` whose value is a number above zero and not a date counts ('Margin (delta_NI): 0.03', "
        "'**Margin**: 0.03' and a table row such as '| Margin | 0.03 |' do not). Those stay review-enforced."
    )
    out += [f"  RED {r.code} {r.where}: {r.message}" for r in report.reds]
    return "\n".join(out)


_EVT = "specs/s/evidence/"
_SECTION = "## Sample size (P1)\n" + "\n".join(
    [
        "Measured SD 0.3, claimed effect 0.1, fixed-sample target 50 seeds.",
        "Looks: 3 blocks. Alpha spending: O'Brien-Fleming. Futility: non-binding. Hard cap: 60.",
    ]
)


_UNSIZED = (
    "Sample-size status (dated 2026-12-10): UNSIZED_CLOSED\n"
    "Closed by `x-power-sim-1.py` (no power at n = 20); no seed spent, no claim.\n"
)
_DEV = (
    "## 2. Dev row\n\nSample-size status (dated 2026-12-10): DEV_MEASUREMENT, section 2\n"
    "2026-12-10: dev seeds, no counted claim.\n"
)


def _planted() -> dict[str, tuple[dict[str, str], dict]]:
    """code -> (tree, check kwargs) for one input that must red with that code, in a temporary tree."""
    head = "# t -- pre-registration\n\n"
    return {
        "R-NO-SECTION": ({f"{_EVT}a.md": head + "seeds 8.\n"}, {}),
        "R-FIELD": ({f"{_EVT}a.md": head + _SECTION.replace("Futility", "Fut")}, {}),
        "R-STALE-GRANDFATHER": ({}, {"grandfathered": frozenset({f"{_EVT}a.md"})}),
        "R-DEFERRAL-EXPIRED": (
            {f"{_EVT}a.md": head + "seeds 8.\n"},
            {"owes_at_freeze": {f"{_EVT}a.md": "2000-01-01"}},
        ),
        "R-FROZEN-DEFERRED": (
            {f"{_EVT}a.md": head + "DRAFT; the freeze commit 6bc97430.\n"},
            {"owes_at_freeze": {f"{_EVT}a.md": "2999-01-01"}},
        ),
        "R-LIST-CONFLICT section-4": (
            {
                LIST_FILE: f"## 3. Listed\n| 1 | `{_EVT}a.md` |\n## 4. Owes\n| 2 | `{_EVT}a.md` |\n",
                f"{_EVT}a.md": head + "seeds 8.\n",
            },
            {"grandfathered": frozenset({f"{_EVT}a.md"})},
        ),
        "R-UNSIZED-FIELD": ({f"{_EVT}a.md": head + _UNSIZED.replace("no seed spent", "")}, {}),
        "R-UNSIZED-CITED": (
            {
                f"{_EVT}a.md": head + _UNSIZED,
                f"{_EVT}x-power-sim-1.py": "#\n",
                f"{_EVT}b.md": "# b\n\na.md shows the draw works.\n",
            },
            {},
        ),
        "R-DEV-FIELD": ({f"{_EVT}a.md": head + _DEV.replace("no counted claim", "")}, {}),
        "R-DEV-CITED": (
            {f"{_EVT}a.md": head + _DEV, "src/b.py": "# see a.md section 2.\n"},
            {},
        ),
        "R-STATUS-COUNTED": (
            {f"{_EVT}a.md": head + _DEV + "\nEight counted seeds ran, read below.\n"},
            {},
        ),
        "R-STATUS-COUNTED field": (
            {
                f"{_EVT}a.md": head + _UNSIZED + "\ncounted_seeds: 50190-50197\n",
                "x-power-sim-1.py": "#\n",
            },
            {},
        ),
        "R-STATUS-COUNTED words": (
            {
                f"{_EVT}a.md": head + _UNSIZED + "\nThe counted run read 6 of 8.\n",
                "x-power-sim-1.py": "#\n",
            },
            {},
        ),
        # the name-and-hash exemption: the exempt row's PATH with any other content is not exempt
        "R-STATUS-COUNTED exempt-edited": (
            {
                next(iter(COUNTED_WORDS_EXEMPT)): head
                + _UNSIZED
                + "\nThe counted run read 6 of 8.\n",
                "specs/022-unified-brain-arc/evidence/x-power-sim-1.py": "#\n",
            },
            {},
        ),
        "R-UNSIZED-FIELD missing-sim": ({f"{_EVT}a.md": head + _UNSIZED}, {}),
        "R-STATUS-COUNTED sized": ({f"{_EVT}a.md": head + _UNSIZED + "\n" + _SECTION}, {}),
        "R-MARGIN": ({f"{_EVT}a.md": head + _SECTION + "\nRead as non-inferiority.\n"}, {}),
        "R-MARGIN no-number": (
            {f"{_EVT}a.md": head + _SECTION + "\nEquivalence by TOST.\nmargin: owed\n"},
            {},
        ),
        # r1 (lenses A+B F2, F1, F6): an owed value with a date or a pointer is not a number; a draft's exemption
        # ends at its freeze; "no worse" names a reading
        "R-MARGIN owed-dated": (
            {
                f"{_EVT}a.md": head
                + _SECTION
                + "\nTOST.\nmargin: OWED before the pilot (2026-12-31)\n"
            },
            {},
        ),
        "R-MARGIN see": (
            {f"{_EVT}a.md": head + _SECTION + "\nNon-inferior.\nmargin: see 2.3\n"},
            {},
        ),
        "R-MARGIN frozen-draft": (
            {f"{_EVT}a.md": head + _SECTION + "\nRead as non-inferiority.\nStatus: FROZEN\n"},
            {"margin_exempt": {f"{_EVT}a.md": "draft"}},
        ),
        "R-MARGIN no-worse": (
            {f"{_EVT}a.md": head + _SECTION + "\nThe grown arm is no worse than the incumbent.\n"},
            {},
        ),
        "R-LIST-CONFLICT unlisted": (
            {
                LIST_FILE: f"## 3. Listed\n| 1 | `{_EVT}other.md` |\n",
                f"{_EVT}a.md": head + "seeds 8.\n",
            },
            {"grandfathered": frozenset({f"{_EVT}a.md"})},
        ),
    }


def self_check() -> int:
    """Plant each red in a temporary tree; fail unless the gate reds with exactly that code, and stays green
    on the clean tree and on a grandfathered file. A gate seen only green cannot be told from one that is blind."""
    clean = {
        f"{_EVT}a.md": "# t -- pre-registration\n\n" + _SECTION + "\n",
        f"{_EVT}u.md": "# u -- pre-registration\n\n" + _UNSIZED,
        f"{_EVT}x-power-sim-1.py": "#\n",
        f"{_EVT}d.md": "# d -- pre-registration\n\n" + _DEV,
        f"{_EVT}c.md": "# c\n\nu.md is closed; d.md section 2 is dev seeds only.\n",
        f"{_EVT}m.md": "# m -- pre-registration\n\n"
        + _SECTION
        + "\nEquivalence by TOST.\nmargin: 0.03 accuracy, declared before data\n",
    }
    old = {f"{_EVT}a.md": "# t -- pre-registration\n\nseeds 8.\n"}
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        cases = [
            ("clean", clean, {}),
            ("grandfathered", old, {"grandfathered": frozenset({f"{_EVT}a.md"})}),
            *((name, tree, kw) for name, (tree, kw) in _planted().items()),
        ]
        for name, tree, kwargs in cases:
            root = Path(tmp) / name
            for rel, text in tree.items():
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                (root / rel).write_text(text, encoding="utf-8")
            kw = {
                "grandfathered": frozenset(),
                "owes_at_freeze": {},
                "not_prereg": frozenset(),
                "margin_exempt": {},
            }
            codes = check(root, **{**kw, **kwargs}).codes()
            if name in ("clean", "grandfathered") and codes:
                failures.append(f"{name} tree reds: {sorted(codes)}")
            elif name not in ("clean", "grandfathered") and name.split()[0] not in codes:
                failures.append(f"planted {name} did not red (got {sorted(codes)})")
    for failure in failures:
        print(f"sample_size_gate self-check FAILED: {failure}")
    if not failures:
        print(
            "sample_size_gate self-check OK: every planted red fired, the clean tree stayed green"
        )
    return 1 if failures else 0


def main(argv: list[str] | None = None, root: Path = REPO) -> int:
    ap = argparse.ArgumentParser(description="P1 sample-size gate")
    ap.add_argument("--assert", dest="assert_", action="store_true")
    ap.add_argument("--self-check", dest="self_check", action="store_true")
    ap.add_argument(
        "--census", action="store_true", help="print the files that would red with no list at all"
    )
    args = ap.parse_args(argv)
    if args.self_check:
        return self_check()
    if args.census:
        for path, code in census(root):
            print(f'    "{path}",  # {code}')
        return 0
    report = check(root)
    print(render(report))
    if report.reds:
        print(f"sample_size_gate ASSERT FAILED: {len(report.reds)} red(s)")
        return 1
    print("sample_size_gate assert OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
