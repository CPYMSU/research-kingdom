import copy
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
import synthesis as s
import blind


class Synthesis(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.src = self.root/"examples"
        shutil.copytree(ROOT/"examples", self.src)
        self.path = self.src/"portfolio.json"
        self.book = s.read(self.path)
        self.plan = self.src/"plan.json"
        self.run = self.root/"blind"
        self.answers = self.root/"answers"
        self.holdout = self.src/"holdout.json"

    def test_graph(self):
        r = s.discover(self.path)
        self.assertIn(["F1","F2","F3"], [p["edges"] for p in r["feedback_candidates"]])
        self.assertEqual(r["witness_loss"]["alpha"], ["F1","F2"])
        self.assertEqual(r["tensions"][0]["edges"], ["F2","F4"])
        self.assertEqual(r["removal"]["P5"], [])
        self.assertEqual(r["excluded_premises"][0]["kind"], "FAILED")
        self.assertTrue(r["chains"][0]["common_source"])
        s.export(self.path,self.root/"out")
        self.assertTrue(s.read(self.root/"out"/"theory-draft.json")["whole_only"] is None)

    def test_algebra(self):
        r = s.discover(self.path)
        first, second = r["models"]
        self.assertAlmostEqual(first["slope"],.4)
        self.assertAlmostEqual(first["intercept"],25)
        self.assertAlmostEqual(first["fixed_point"],25/.6)
        self.assertEqual(first["lag"],3)
        self.assertAlmostEqual(first["sensitivity"][0],.2048)
        self.assertEqual(second["status"],"blocked")
        _,v,_,findings=s.load(self.path)
        chain=list(findings.values())[:3]
        for a in chain:
            a["lag"]=0
        with self.assertRaises(ValueError):
            s.compose(chain,v)
        chain[0]["lag"]=1
        chain[1]["model"]["role"]="association"
        with self.assertRaises(ValueError):
            s.compose(chain,v)

    def test_reject_input(self):
        for field, bad in (("input_unit","percent"), ("slope",-1), ("upper",.001)):
            d=copy.deepcopy(self.book)
            d["findings"][0]["model"][field]=bad
            self.path.write_text(json.dumps(d))
            with self.assertRaises(ValueError):
                s.discover(self.path)
        self.path.write_text(json.dumps(self.book))
        (self.src/"P1.txt").write_text("changed")
        with self.assertRaises(ValueError):
            s.discover(self.path)

    def prepare(self):
        blind.freeze(self.plan,self.run)
        self.lock=s.sha(self.run/"private.json")
        self.answers.mkdir()
        record=s.read(self.run/"private.json")
        for task,meta in record["mapping"].items():
            packet=s.read(self.run/(task+".json"))
            self.assertEqual(set(packet),{"cards","synthetic","task"})
            if task=="missing":
                self.assertNotIn("F3",meta["aliases"].values())
            for seat in (1,2):
                key=task+"-"+str(seat)
                packet_ids=sorted(meta["aliases"], key=meta["aliases"].get)
                s.write(self.answers/(key+".json"),dict(session=key,digest=meta["digest"],
                    reasoning="fixture "+key,alternative="rival",prediction="test",limits="synthetic",
                    isolated=True,leakage=False,evidence=packet_ids,order=packet_ids))

    def judge(self, name="result"):
        return blind.judge(self.run,self.lock,self.answers,self.holdout,self.root/name)

    def test_exercise(self):
        self.prepare()
        self.assertEqual(self.judge(),1)
        result=s.read(self.root/"result")
        self.assertEqual(result["mae"], {"theory":1,"rival":3.5})
        self.assertIn(["synthetic","exercise only"],result["issues"])
        self.assertIn(["evidence","prior review unresolved"],result["issues"])
        self.holdout.write_text("{}")
        with self.assertRaises(ValueError):
            self.judge("again")

    def test_contamination(self):
        self.prepare()
        path=self.answers/"order-1.json"
        d=s.read(path)
        d["order"].reverse()
        d["leakage"]=True
        path.write_text(json.dumps(d))
        self.judge()
        self.assertGreaterEqual(len(s.read(self.root/"result")["issues"]),4)
        d["session"]="theory-1"
        path.write_text(json.dumps(d))
        with self.assertRaises(ValueError):
            self.judge("again")

    def test_bad_packet(self):
        self.prepare()
        (self.run/"rival.json").write_text("{}")
        with self.assertRaises(ValueError):
            self.judge()

    def test_no_verbatim_answer(self):
        d=s.read(self.plan)
        d["cards"][0]["text"]=d["claim"]
        self.plan.write_text(json.dumps(d))
        with self.assertRaises(ValueError):
            blind.freeze(self.plan,self.run)

    def test_no_circular_proof(self):
        d=s.read(self.plan)
        d["dependencies"].append(["F3","F1"])
        self.plan.write_text(json.dumps(d))
        with self.assertRaises(ValueError):
            blind.freeze(self.plan,self.run)

    def test_theory(self):
        import theory
        path=self.src/"theory.json"
        self.assertEqual(theory.check(self.path,path,self.root/"check"),1)
        d=s.read(path)
        d["tests"][0]["retained_conditions"]=[]
        path.write_text(json.dumps(d))
        with self.assertRaises(ValueError):
            theory.check(self.path,path,self.root/"changed")

    def test_bound_sources(self):
        (self.src/"theory.json").write_text("{}")
        with self.assertRaises(ValueError):
            blind.freeze(self.plan,self.run)

    def test_rival_wins(self):
        plan=s.read(self.plan)
        for f in plan["forecasts"]:
            f["theory"], f["rival"] = f["rival"], f["theory"]
        self.plan.write_text(json.dumps(plan))
        self.prepare()
        self.judge()
        report=s.read(self.root/"result")
        self.assertTrue(any(i[0]=="prediction" for i in report["issues"]))
        self.assertLess(report["mae"]["rival"], report["mae"]["theory"])

    def test_dependent_witness_and_blocked_link(self):
        import theory
        result=theory.review(self.path,self.src/"theory.json")
        self.assertEqual(result["status"],"hold")
        self.assertTrue(any(i[1]=="dependent evidence" for i in result["issues"]))
        self.assertTrue(any(i[0]=="tensions" for i in result["issues"]))

    def test_compute_adapter(self):
        states=self.root/"states.csv"
        states.write_text("exporter,importer,hs6,year,direction\nA,B,010101,2021,-1\n")
        s.write(self.root/"manifest.json",dict(status="ok",required_missing=[],states_sha256=s.sha(states),
            counts={"-1":1,"0":0,"1":0},rows=1,eligible=1,excluded={},demo=True,skipped=[]))
        contract=self.root/"contract.json"
        s.panel(self.root,contract)
        self.assertEqual(s.read(contract)["direction"],"lower")
        states.write_text("")
        with self.assertRaises(ValueError):
            s.panel(self.root,self.root/"other.json")
