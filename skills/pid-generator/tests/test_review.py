from pathlib import Path
import sys
import unittest
from copy import deepcopy
here=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(here/"scripts"),str(here/"reader")]
from pid_sheet import PIDSheet,ReviewID,ScheduleRef
from pid_read import instrument_code
from route_check import reconcile

class Review(unittest.TestCase):
    def test_instrument_functions(self):
        for f in ("PI","LG","LT","LSLL"):
            self.assertEqual(instrument_code(None,f),(f,""))
            self.assertEqual(instrument_code(f),(f,""))
        for x in ("TBD","HOLD","LEVEL","TBC","PI?","unknown"):
            self.assertEqual(instrument_code(None,x),("",""))
        self.assertEqual(instrument_code("LIC-0201","PI"),("LIC","0201"))

    def test_review_id(self):
        d=PIDSheet("Test","A")
        d.balloon(340,350,"PI",ReviewID("R1"))
        d.balloon(620,350,"PI","101")
        a,b=d.model()["nodes"]
        self.assertEqual((a["status"],a["tag"],a["loop"],a["review_id"]),("HOLD",None,None,"R1"))
        self.assertEqual(b["tag"],"PI-101")
        self.assertEqual(sum(f.rule=="IN-01" for f in d.review(False)),1)
        with self.assertRaises(ValueError):ReviewID("101")

    def test_references(self):
        d=PIDSheet("Test","X")
        d.pipe((200,200),(820,200),tag=ScheduleRef("A"))
        p=d.model()["pieces"][0]
        self.assertEqual((p["tags"],p["schedule_refs"]),([],["A"]))
        rules=[f.rule for f in d.review(False)]
        self.assertIn("LN-01",rules)
        self.assertNotIn("LN-03",rules)
        d=PIDSheet("Test","X")
        d.pipe((200,200),(820,200),tag="REF A")
        self.assertIn("LN-03",[f.rule for f in d.review(False)])
        with self.assertRaises(ValueError):ScheduleRef(" ")

    def pair(self):
        def half(sheet,other,first):
            a=dict(id=1,kind="nozzle",owner="A",nkind="discharge") if first else dict(
                id=1,kind="offpage",text="A / 1",dwg=other,incoming=True)
            b=dict(id=2,kind="offpage",text="B / 1",dwg=other,incoming=False) if first else dict(
                id=2,kind="nozzle",owner="B",nkind="inlet")
            return dict(drawing=dict(number=sheet),equipment={"A" if first else "B":{}},
                nodes=[a,b],pieces=[dict(nodes=[1,2],schedule_refs=["1"])],
                edges=[dict(a=1,b=2,minor=False,signal=False,schedule_ref="1")])
        r=dict(connections=[dict(ref="1",source="A",destination="B",valves=[])])
        return r,[half("X","Y",True),half("Y","X",False)]

    def test_paired(self):
        r,m=self.pair()
        self.assertEqual(reconcile(r,m[::-1])["checked"][0]["sheets"],["X","Y"])

    def test_bad_routes(self):
        for defect in ("reverse","broken","wrong","unpaired","extra","missing","printed","source","valves"):
            with self.subTest(defect=defect):
                r,m=self.pair()
                if defect=="reverse":m[0]["edges"][0].update(a=2,b=1)
                if defect=="broken":m[0]["edges"].clear()
                if defect=="wrong":m[0]["nodes"][1]["incoming"]=True
                if defect=="unpaired":m[0]["nodes"][1]["dwg"]="Z"
                if defect=="extra":m[0]["pieces"]*=2
                if defect=="missing":m.pop()
                if defect=="printed":m[0]["nodes"][1]["text"]="B / 6"
                if defect=="source":r["connections"][0]["source"]="C"
                if defect=="valves":r["connections"][0]["valves"]=["HV-5"]
                with self.assertRaises(ValueError):reconcile(r,m)
if __name__=="__main__":
    unittest.main()
