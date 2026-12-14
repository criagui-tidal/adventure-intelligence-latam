import json
import unittest
from pathlib import Path
from adventure_data.osm import transform

TIME = "2025-01-01T00:00:00Z"

def fixture():
    return json.loads((Path(__file__).parents[1]/"fixtures/pilot.json").read_text(encoding="utf8"))

class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.data = fixture()
        self.tags = self.data["elements"][-1]["tags"]

    def run_batch(self):
        return transform(self.data, TIME, True)

    def test_replay(self):
        result = self.run_batch()
        self.assertEqual(result,self.run_batch())
        self.assertEqual(len(result["bronze"]),7)
        self.assertEqual(len(result["edges"]),8)
        self.assertEqual(result["evidence"]["source"],"synthetic")

    def test_bad_snapshot(self):
        for bad in [True, None, float("nan"), -55]:
            self.data["elements"][0]["lat"] = bad
            self.assertRaises(ValueError,self.run_batch)

    def test_missing_node(self):
        self.data["elements"].pop(1)
        self.assertRaises(ValueError,self.run_batch)

    def test_unknown(self):
        self.tags["surface"]="mud"
        self.assertEqual(self.run_batch()["edges"][-1]["surface"],"unknown")

    def test_access(self):
        for value in ["no","private","permissive",""]:
            self.tags["motorcycle"]=value
            self.assertEqual(len(self.run_batch()["edges"]),4)

    def test_direction(self):
        self.tags["oneway"]="-1"
        self.assertEqual([e["start"] for e in self.run_batch()["edges"][4:]],[4,5])

    def test_time(self):
        self.assertRaises(ValueError,transform,self.data,"2025-01-01")

    def test_partial(self):
        self.data["remark"]="timeout"
        self.assertRaises(ValueError,self.run_batch)
