"""Evidence-aware, topic-scoped ranking. Standard library only."""
import json
import math
import sys
from datetime import date
from urllib.parse import urlsplit


def validate_adoption_context(context):
    """Validate display-only provenance and metrics; never feed task scoring."""
    require_object(context, "adoption_context")
    allowed = {"stars", "contributors", "recent_activity", "usage", "source", "as_of"}
    if set(context) - allowed:
        raise ValueError("Unknown adoption_context field")
    for key in ("stars", "contributors"):
        if key in context and (type(context[key]) is not int or context[key] < 0):
            raise ValueError("adoption_context " + key + " must be a nonnegative integer")
    for key in ("recent_activity", "usage", "source", "as_of"):
        if key in context and (not isinstance(context[key], str) or not context[key].strip()):
            raise ValueError("adoption_context " + key + " must be a nonblank string")
    if context:
        if "source" not in context or "as_of" not in context:
            raise ValueError("Populated adoption_context requires source and as_of")
        url = urlsplit(context["source"])
        if url.scheme not in ("http", "https") or not url.hostname or any(ch.isspace() for ch in context["source"]):
            raise ValueError("adoption_context source must be an HTTP(S) URL")
        stamp = context["as_of"]
        if date.fromisoformat(stamp).isoformat() != stamp:
            raise ValueError("adoption_context as_of must be an ISO date YYYY-MM-DD")

WEIGHTS = {"topic_fit": 30, "task_fit": 25, "evidence_quality": 20,
           "compatibility": 15, "adoption_value": 10}
KINDS = {"instruction-skill", "collection", "executable-tool", "extension"}

def require_object(value, label):
    if not isinstance(value, dict):
        raise ValueError(label + " must be an object")


def require_strings(value, label, nonempty=False):
    if not isinstance(value, list) or (nonempty and not value):
        raise ValueError(label + " must be a list of strings")
    if any(not isinstance(item, str) or not item.strip() for item in value):
        raise ValueError(label + " must contain nonblank strings")


def evaluate(c):
    require_object(c, "candidate")
    require_object(c.get("dimensions", {}), "dimensions")
    require_strings(c.get("gaps", []), "gaps")
    if not isinstance(c.get("test_evidence", ""), str):
        raise ValueError("test_evidence must be a string")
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
        require_object(d, "dimension " + key)
        n = d.get("score", 0)
        if type(n) not in (int, float) or not math.isfinite(n) or not 0 <= n <= 5:
            raise ValueError("Invalid score: " + key)
        evidence = d.get("evidence", "")
        if not isinstance(evidence, str):
            raise ValueError("Dimension evidence must be a string: " + key)
        scores[key] = n if evidence.strip() else 0
    total = round(sum(scores[k] * w / 5 for k, w in WEIGHTS.items()), 1)
    tested = c["task_test_passed"] and bool(c.get("test_evidence", "").strip())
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
    result = {"name": c["name"], "score": total, "status": status,
              "source": c["source"], "revision": c["revision"],
              "effective_dimensions": scores, "task_test_verified_by_record": tested,
              "gaps": c.get("gaps", [])}
    if "adoption_context" in c:
        validate_adoption_context(c["adoption_context"])
        result["adoption_context"] = dict(c["adoption_context"])
    return result

def rank(review):
    require_object(review, "review")
    require_strings(review.get("acceptance_checks"), "acceptance_checks", nonempty=True)
    if not isinstance(review.get("candidates"), list):
        raise ValueError("candidates must be a list")
    for key in ("topic", "task"):
        if not isinstance(review.get(key), str) or not review[key].strip():
            raise ValueError("Missing review context: " + key)
    order = {s: i for i, s in enumerate(("recommend", "shortlist", "defer", "hold", "not-relevant", "reject"))}
    results = [evaluate(c) for c in review["candidates"]]
    return {"topic": review["topic"], "task": review["task"],
            "ratings": sorted(results, key=lambda r: (order[r["status"]], -r["score"], r["name"]))}

def main():
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            print(json.dumps(rank(json.load(f)), indent=2, allow_nan=False))
    except (ValueError, KeyError, IndexError, TypeError, OSError) as exc:
        print("Review error: " + str(exc), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
