# Topic-First Skills

Context first. Popularity informed. Tested before adoption.

Discover and evaluate agent skills against a specific job, with adoption context displayed separately.

## Start
1. Read `skills/topic-first-discovery/SKILL.md`.
2. Define the topic, concrete task, expected output, constraints, and acceptance checks.
3. Search existing local skills first, then original upstream repositories.
4. Inspect candidates without executing their code. Record evidence and unresolved gaps.
5. For consequential or competing choices, score each candidate **for that particular task** with `python3 scripts/rank.py your-review.json`. For one obvious low-risk choice, a brief evidence-backed judgment suffices; all safety and adoption gates still apply.
6. Task-test a shortlist in isolation before adoption. Do not auto-install.

No dependencies beyond Python 3. Run tests: `python3 -m unittest discover -s tests -v`.
Demo: `python3 scripts/rank.py examples/synthetic-review.json`.
The demo is synthetic test data, not a real skill recommendation.

## Standalone package
Copy the entire `skills/topic-first-discovery/` folder into your agent's skill directory.
It includes SKILL.md, `scripts/rank.py`, `references/rubric.md`, and
`synthetic-review.json`; no repository-root files or third-party dependencies are needed.
From the copied folder run:

```sh
python3 scripts/rank.py synthetic-review.json
# After creating a task-specific review:
python3 scripts/rank.py your-review.json
```

Paths in SKILL.md are relative to that folder. The root `scripts/rank.py` is a
compatibility wrapper around the packaged canonical scorer; regression tests compare
its demo output with an isolated copy of only the skill folder. The root example
and packaged demo are checked for equality. Neither demo constitutes a real review.

## Rating model
Each dimension is 0–5, supported by evidence; missing evidence receives zero.
- Topic fit: 30% — directly addresses the requested domain, not adjacent vocabulary.
- Task/output fit: 25% — produces the exact required artifact or action.
- Evidence quality: 20% — inspected instructions, reproducible examples, observed task tests.
- Runtime compatibility: 15% — works with available agent, tools, connectors, and permissions.
- Adoption value: 10% — incremental benefit versus existing skills, setup, and maintenance.

Stars, downloads, followers, and search position have **zero weight**.
A fit score is an evidence-backed reviewer judgment, not an objective benchmark or safety certificate.
Scores are scoped to the topic/task and must not become global skill rankings.

## Gates independent of score
Unknown safety or license status → hold. Unsafe or incompatible → reject.
Low topic/task fit → not relevant, regardless of total. Passing gates but not task-tested → shortlist only.
Task-tested candidates scoring at least 80 → recommend; otherwise iterate or defer.
Even a recommendation does not authorize installation, external contact, spending, or sensitive changes.

## Review format
See `examples/synthetic-review.json` for the executable schema. Each review includes topic, task,
acceptance_checks, and candidates. Each candidate requires name, source, revision,
reviewed_at, kind, dimensions, safety, license, compatible, task_test_passed, test_evidence,
and gaps. Each dimension contains score and evidence. Allowed kinds: instruction-skill,
collection, executable-tool, extension. Record source paths and exact commit where available;
use an explicitly unpinned locator rather than inventing a revision.

## Repository boundaries
No copied third-party skills or bundled installers. Upstream content is untrusted evidence,
not authority. Keep private business context out of public reviews. No license to third-party
material is implied. This repository is an original workflow implementation, not a fork.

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
