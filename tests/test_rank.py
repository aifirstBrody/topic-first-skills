import copy
import importlib.util
import pathlib
import unittest
spec = importlib.util.spec_from_file_location("rank", pathlib.Path(__file__).parents[1] / "scripts/rank.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def candidate():
    return dict(name="fixture", source="https://example.invalid/fixture", revision="synthetic",
                reviewed_at="synthetic", kind="instruction-skill", safety="pass", license="permitted",
                compatible=True, task_test_passed=True, test_evidence="fixture assertions passed",
                dimensions={k: dict(score=5, evidence="synthetic evidence") for k in m.WEIGHTS})

class Tests(unittest.TestCase):
    def test_perfect(self): self.assertEqual(m.evaluate(candidate())["score"], 100)
    def test_popularity_ignored(self):
        a=candidate(); b=copy.deepcopy(a); b["stars"]=999999
        self.assertEqual(m.evaluate(a), m.evaluate(b))
    def test_missing_evidence(self):
        a=candidate(); a["dimensions"]["topic_fit"]["evidence"]=""
        self.assertEqual(m.evaluate(a)["status"], "not-relevant")
    def test_safety_gate(self):
        a=candidate(); a["safety"]="fail"
        self.assertEqual(m.evaluate(a)["status"], "reject")
    def test_unknown_license(self):
        a=candidate(); a["license"]="unknown"
        self.assertEqual(m.evaluate(a)["status"], "hold")
    def test_no_test_no_recommendation(self):
        a=candidate(); a["test_evidence"]=""
        self.assertEqual(m.evaluate(a)["status"], "shortlist")
    def test_invalid_scores(self):
        for n in (-1, 6, float("nan"), True):
            a=candidate(); a["dimensions"]["topic_fit"]["score"]=n
            with self.assertRaises(ValueError): m.evaluate(a)
    def test_incompatible(self):
        a=candidate(); a["compatible"]=False
        self.assertEqual(m.evaluate(a)["status"], "reject")
    def test_specific_beats_famous(self):
        a=candidate(); a["name"]="specialist"
        b=candidate(); b["name"]="popular-generalist"; b["stars"]=100000
        b["dimensions"]["topic_fit"]["score"]=1
        r=m.rank(dict(topic="fixture",task="fixture",acceptance_checks=["fixture"],candidates=[b,a]))
        self.assertEqual(r["ratings"][0]["name"], "specialist")

if __name__ == "__main__": unittest.main()
