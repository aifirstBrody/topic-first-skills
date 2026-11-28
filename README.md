# Topic-First Skills

Discover and evaluate agent skills against a specific job—not popularity.

## Start
1. Read `skills/topic-first-discovery/SKILL.md`.
2. Define the topic, concrete task, expected output, constraints, and acceptance checks.
3. Search existing local skills first, then original upstream repositories.
4. Inspect candidates without executing their code. Record evidence and unresolved gaps.
5. Score each candidate **for that particular task** with `python3 scripts/rank.py your-review.json`.
6. Task-test a shortlist in isolation before adoption. Do not auto-install.

No dependencies beyond Python 3. Run tests: `python3 -m unittest discover -s tests -v`.
Demo: `python3 scripts/rank.py examples/synthetic-review.json`.
The demo is synthetic test data, not a real skill recommendation.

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
