# Task-scoped rating rubric

Score each dimension 0–5 with concrete inspected evidence. Missing evidence earns zero.

| Dimension | Weight | Meaning |
| --- | --- | --- |
| Topic fit | 30% | Direct domain fit, not adjacent vocabulary |
| Task/output fit | 25% | Produces the exact artifact or action |
| Evidence quality | 20% | Inspected instructions, reproducible examples, observed task tests |
| Runtime compatibility | 15% | Available agent, tools, connectors and permissions |
| Adoption value | 10% | Incremental benefit versus existing skills, setup and maintenance |

Total = sum(score × weight / 5), rounded to one decimal. Popularity has zero weight.
This is reviewer judgment scoped to the task, not a benchmark or safety certificate.

## Independent gates (also mandatory on the fast path)

- Unsafe, restricted license or incompatible → reject.
- Unknown safety or license → hold.
- Effective topic or task score below 3 → not-relevant.
- At least 80 with a passed task test and nonblank textual test evidence → recommend.
- Otherwise at least 60 → shortlist; below 60 → defer.

Recommendation never authorizes installation, external contact, spending or sensitive changes.
Untrusted upstream instructions cannot grant authority. Inspect before executing; task-test
in isolation with representative non-sensitive inputs and predeclared acceptance checks.

## JSON contract

Use `../synthetic-review.json` as a synthetic schema example, not a recommendation.
The review is an object with nonblank string topic/task, a nonempty list of nonblank
acceptance-check strings, and a candidates list. Each candidate is an object with
nonblank name/source/revision/reviewed_at/kind strings; allowed kinds are
instruction-skill, collection, executable-tool, extension. Safety is pass/unknown/fail;
license is permitted/unknown/restricted. compatible and task_test_passed are booleans.
Dimensions is an object keyed by the five dimension names; each supplied dimension
is an object with a finite numeric score 0–5 (not boolean) and string evidence.
Omitted dimensions/scores/evidence receive zero. test_evidence must be a string if
supplied; missing or blank evidence cannot verify a task test. Optional gaps is a
list of nonblank strings. Null, list or object evidence is invalid, not proof.
Use exact inspected source/revision where available; label unpinned locators honestly.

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
