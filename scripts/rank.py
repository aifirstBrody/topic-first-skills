"""Evidence-aware, topic-scoped ranking. Standard library only."""
import json
import math
import sys

WEIGHTS = {"topic_fit": 30, "task_fit": 25, "evidence_quality": 20,
           "compatibility": 15, "adoption_value": 10}
KINDS = {"instruction-skill", "collection", "executable-tool", "extension"}

def evaluate(c):
    for field in ("name", "source", "revision", "reviewed_at", "kind"):
        if not isinstance(c.get(field), str) or not c[field].strip():
            raise ValueError("Missing candidate field: " + field)
    if c["kind"] not in KINDS:
        raise ValueError("Unknown candidate kind")
    if c.get("safety") not in ("pass", "unknown", "fail"):
        raise ValueError("Invalid safety state")
    if c.get("license") not in ("permitted", "unknown", "restricted"):
        raise ValueError("Invalid license state")
    if type(c.get("compatible")) is not bool or type(c.get("task_test_passed")) is not bool:
        raise ValueError("Compatibility and task test flags must be boolean")
    scores = {}
    for key in WEIGHTS:
        d = c.get("dimensions", {}).get(key, {})
        n = d.get("score", 0)
        if type(n) not in (int, float) or not math.isfinite(n) or not 0 <= n <= 5:
            raise ValueError("Invalid score: " + key)
        evidence = d.get("evidence", "")
        scores[key] = n if isinstance(evidence, str) and evidence.strip() else 0
    total = round(sum(scores[k] * w / 5 for k, w in WEIGHTS.items()), 1)
    tested = c["task_test_passed"] and bool(str(c.get("test_evidence", "")).strip())
    if c["safety"] == "fail" or c["license"] == "restricted" or not c["compatible"]:
        status = "reject"
    elif c["safety"] == "unknown" or c["license"] == "unknown":
        status = "hold"
    elif scores["topic_fit"] < 3 or scores["task_fit"] < 3:
        status = "not-relevant"
    elif total >= 80 and tested:
        status = "recommend"
    elif total >= 60:
        status = "shortlist"
    else:
        status = "defer"
    return {"name": c["name"], "score": total, "status": status,
            "source": c["source"], "revision": c["revision"],
            "effective_dimensions": scores, "task_test_verified_by_record": tested,
            "gaps": c.get("gaps", [])}

def rank(review):
    for key in ("topic", "task", "acceptance_checks"):
        if not review.get(key):
            raise ValueError("Missing review context: " + key)
    order = {s: i for i, s in enumerate(("recommend", "shortlist", "defer", "hold", "not-relevant", "reject"))}
    results = [evaluate(c) for c in review["candidates"]]
    return {"topic": review["topic"], "task": review["task"],
            "ratings": sorted(results, key=lambda r: (order[r["status"]], -r["score"], r["name"]))}

if __name__ == "__main__":
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            print(json.dumps(rank(json.load(f)), indent=2, allow_nan=False))
    except (ValueError, KeyError, IndexError, TypeError, OSError) as exc:
        print("Review error: " + str(exc), file=sys.stderr)
        sys.exit(2)
