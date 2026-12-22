import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from claim_support import evaluate


class ClaimTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1]/"assets/evaluation/claim-support.json"
        self.data = json.loads(path.read_text(encoding="utf8"))
        self.counts, self.change, self.description, self.gap, self.root = self.data["claims"]

    def test_weakest_link_and_shared_evidence(self):
        result = evaluate(self.data)
        self.assertEqual(result["claims"]["D"]["depth"], 1)
        self.assertEqual(result["shared_families"], {"route audit": ["M","R"]})
        self.assertEqual(result["claims"]["C"]["routes"][0]["blocked_by"], ["U"])
        self.assertIsNone(result["depth"])
        self.assertEqual(result["required_depth"], 2)
        self.root["status"] = "supported"
        self.assertEqual(evaluate(self.data)["status"], "unresolved")

    def test_assumptions_and_parallel_paths(self):
        self.root["status"] = "supported"
        self.gap.update(status="conditional", assumption="The boarding rate stays constant.")
        result = evaluate(self.data)
        self.assertEqual((result["depth"], result["status"]), (2, "conditional"))
        direct = dict(id="A", text="Unique riders counted independently", reason="Matched identifiers",
                      evidence=[dict(family="cards", locator="sheet 2")], status="supported")
        self.data["claims"].append(direct)
        self.root["requires"].append(["A"])
        result = evaluate(self.data)
        self.assertEqual((result["depth"],result["status"]), (1,"supported"))
        self.assertIn("U", result["review"])
        self.root.update(status="contradicted", evidence=[dict(family="records", locator="table 4")])
        self.assertEqual(evaluate(self.data)["status"], "contradicted")

    def test_broken_premise_is_not_disproof(self):
        self.root["status"] = "supported"
        self.change["status"] = "contradicted"
        self.assertEqual(evaluate(self.data)["claims"]["D"]["status"], "unresolved")

    def test_bad_links_and_unsupported_leaves(self):
        for route in [[], ["D","X"], ["U","C"], ["D","D"]]:
            self.root["requires"] = [route]
            with self.assertRaises(ValueError):
                evaluate(self.data)
        self.root["requires"] = [["U","D"]]
        del self.change["evidence"]
        with self.assertRaises(ValueError):
            evaluate(self.data)
        self.change["status"] = "conditional"
        with self.assertRaises(ValueError):
            evaluate(self.data)


if __name__ == "__main__":
    unittest.main()
