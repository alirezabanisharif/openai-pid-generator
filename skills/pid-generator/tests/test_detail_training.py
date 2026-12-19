"""Run in the packaged skill with python tests/test_detail_training.py."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest

here=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(here/"scripts"),str(here/"examples")]
from detail_gate import check
import build_p02_training as demo

class TestScope(unittest.TestCase):
    def test_schedule_is_not_a_detail_issue(self):
        rows=[dict(ref=k,line_id="HOLD",size="HOLD 07",class_code="TBD") for k in "12345678ABCDEFG"]
        out=check(dict(training=False,connections=rows,physical_changes=[]))
        self.assertEqual((out["status"],out["open_cells"]),("REVIEW ONLY",45))

    def test_missing_class_and_unknown_basis(self):
        d=dict(training=False,connections=[dict(ref="F",line_id="TEST",size="2",class_code="X")],
              physical_changes=[dict(kind="bypass",ref="F",item="Test",basis="Drawing example")],
              control_source="Loop example")
        self.assertEqual(check(d)["status"],"PARTIAL DETAIL")
        d["class_sources"]={"X":"Example document"}
        self.assertEqual(check(d)["status"],"DETAILED DRAFT FOR REVIEW")
        d["physical_changes"][0]["basis"]="HOLD 02"
        self.assertEqual(check(d)["status"],"REVIEW ONLY")

class TestSet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with TemporaryDirectory() as out:
            c=demo.run("conceptual",Path(out)/"c",quick=True)
            cls.concept=[s.model() for s in c]
            d=demo.run("detailed",Path(out)/"d",quick=True)
            cls.drawings=[s.model() for s in d]
            cls.results=demo.verify(cls.drawings)

    def test_no_substitute(self):
        self.assertEqual(self.results["stations_with_bypass"],6)
        with self.assertRaises(ValueError):
            demo.verify(self.concept)

    def test_missing_signal(self):
        broken=deepcopy(self.drawings)
        broken[1]["signals"].pop()
        with self.assertRaises(ValueError):
            demo.verify(broken)

    def test_wrong_product_connection(self):
        broken=deepcopy(self.drawings)
        next(n for n in broken[1]["nodes"] if n.get("owner")=="V-101" and n.get("label")=="N3")["owner"]="P-102"
        with self.assertRaises(ValueError):
            demo.verify(broken)

    def test_wrong_sheet(self):
        broken=deepcopy(self.drawings)
        next(n for n in broken[0]["nodes"] if n.get('dwg')=='TR-500-02')["dwg"]="TR-500-99"
        with self.assertRaises(ValueError):
            demo.verify(broken)

    def test_disconnected_bypass(self):
        broken=deepcopy(self.drawings)
        b=next(n["id"] for n in broken[1]["nodes"] if n.get('role')=='bypass')
        broken[1]["edges"]=[e for e in broken[1]["edges"] if e["a"]!=b]
        with self.assertRaises(ValueError):
            demo.verify(broken)

    def test_missing_drain(self):
        broken=deepcopy(self.drawings)
        b=next(n["id"] for n in broken[1]["nodes"] if n.get('role')=='drain' and n["kind"]=="branch")
        broken[1]["edges"]=[e for e in broken[1]["edges"] if not (e["a"]==b and e["minor"])]
        with self.assertRaises(ValueError):
            demo.verify(broken)

if __name__=="__main__":
    unittest.main()
