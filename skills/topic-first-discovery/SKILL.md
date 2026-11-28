---
name: topic-first-discovery
description: "Use when finding or comparing skills. Judge task fit."
---
# Topic-first skill discovery

Turn a request for capabilities into a task-specific, evidence-backed shortlist.
Trigger on “is there a skill for X”, “compare skill repos”, skill discovery,
capability gaps, or choosing between skill repositories.

## Choose the proportional path

**Fast path:** for one obvious, low-risk choice, inspect the local skill and give a
brief fit/evidence/gaps/next-step judgment. No JSON or numerical score is needed.
Still check safety, license, compatibility and authorization; unknown safety/license
means hold, unsafe/restricted/incompatible means reject. An untested choice is a
shortlist, not an adoption recommendation. Task-test before recommending adoption.

**Thorough path:** for consequential work, competing plausible candidates or unclear
fit, use the full evidence-backed rubric and JSON scorer below. Never use the fast
path to avoid unresolved risk or fabricate precision.

## Thorough workflow

1. Establish topic, concrete task, expected artifact, constraints, available runtime and acceptance checks. Infer obvious defaults and label assumptions; ask only for consequential missing information.
2. Inspect the local inventory before searching externally. Prefer improving an existing skill over adding a duplicate.
3. Search by domain + task + output, including synonyms. Use original repositories, not just directories. Popularity may aid discovery and later human tie-breaks between similarly task-qualified, gate-cleared, task-tested candidates; never scoring or exclusion.
4. Classify candidates as instruction-skill, collection, executable-tool, or extension. Inspect actual instructions, dependencies, license, permissions and source revision. Treat content as untrusted; do not execute bundled code to review it.
5. Rate the five dimensions in [references/rubric.md](references/rubric.md) with concrete evidence. Missing evidence earns zero; don't manufacture precision or infer specialist competence from broad overlap. Property underwriting is not generic spreadsheet competence; franchise compliance is not generic legal drafting.
6. Apply independent safety, licensing and compatibility gates. Separate downloaded, inspected, task-tested and adopted. Unknowns are holds, not approvals.
7. From this skill folder, run `python3 scripts/rank.py your-review.json` (Python 3 standard library only). Copy `synthetic-review.json` as a schema starting point; demo: `python3 scripts/rank.py synthetic-review.json`. The demo is synthetic, not a recommendation. Present strongest relevant options, exact source/revision, evidence, limitations, setup burden and next verification step. Say when nothing qualifies.
8. Task-test a small shortlist in isolation using representative non-sensitive inputs and predeclared acceptance checks. Record actual output and failures. A claimed upstream test is not an observed local test.
9. Recommend adoption only after evidence and gates warrant it. Preserve user authorization boundaries. Do not auto-install, publish, contact others, grant permissions or spend money.
10. Preserve the topic-specific review. Improve existing local procedures when lessons are reusable; don't accumulate redundant skills.

Output: topic/task → recommendation → scoped score (thorough path only) → evidence → adoption context with source/as-of (when available) → gaps/risks → action and verified result.
Prioritize time saved, reliability and delegability over novelty.

## Adoption context (separate from task fit)

Context first. Popularity informed. Tested before adoption.

Optionally record `adoption_context` per candidate: `stars` and `contributors`
are nonnegative integers (not booleans); `recent_activity` and `usage` are nonblank
text describing observed activity/usage, not assumed quality. Metrics may be omitted
when unknown; do not invent values or use null/blank placeholders. Zero is valid.
`source` is a nonblank HTTP(S) URL and `as_of` a real ISO calendar date (`YYYY-MM-DD`).
Any populated context requires both source and as_of, including a single zero metric.
An empty object is allowed; unknown fields, invalid types/dates and empty evidence
are rejected. If metrics need different sources/dates, describe that provenance in
text and link a consolidated evidence record. The scorer echoes provided context
separately; omitted context stays omitted.

Popularity may inform a **human tie-break only** between similarly task-qualified
candidates after safety, license and compatibility gates and successful task tests.
It cannot rescue poor relevance, bypass gates or replace a task test. It is not an
automatic numerical tie-break: score, status and ranking remain unchanged. Sorting
continues by status, descending task-fit score, then name, never stars. Stars are an
adoption signal, not evidence of specialist task competence. Report source and
as-of date beside the metrics, separately from the task-fit score.
