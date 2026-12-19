"""A caller materializes child cases outside the comparator."""
from copy import deepcopy
from test_janus import load
from janus.core import compare, bloom, reopen
import unittest

class Composition(unittest.TestCase):
    def test_child_to_parent(self):
        q=load("no-export")
        request=bloom(q,"A","plan-consumed@1",[],2)
        self.assertEqual(request["stop"],None)
        child=deepcopy(q)
        child["depth"]=request["depth"]
        child["budget"]=request["remaining"]
        child["cut"]="cut-3"
        for o in child["observations"]:
            o["cut"]=child["cut"]
        a=child["worlds"].pop(0)
        child["checks"].append(dict(id="plan",cost=1,allowed=True))
        for name,flag in (("A1",False),("A2",True)):
            branch=deepcopy(a)
            branch["id"]=name
            branch["given"].append("consumed" if flag else "unconsumed")
            branch["predicts"]["plan"]=flag
            child["worlds"].append(branch)
        child["observations"].append(dict(id="r3",case=q["case"],cut="cut-3",
            origin="plan-read",check="plan",given=a["given"],value=True))
        r=reopen(q,child)
        self.assertEqual(r["current"]["live"],["A2","D"])
        self.assertNotIn("r3",r["current"]["worlds"]["D"]["seen"])
        self.assertEqual(r["current"]["common"],["producer","trace"])
        self.assertEqual(r["previous"]["live"],["A","D"])
        self.assertEqual(compare(q),r["previous"])
        later=deepcopy(child)
        later["cut"]="cut-4"
        later["observations"]=[dict(o,cut="cut-4") for o in later["observations"] if o["id"]!="r2"]
        after=reopen(child,later)["current"]
        self.assertEqual(after["live"],["A2","B","C","D"])
        self.assertEqual(after["common"],["trace"])

    def test_collapse_only_proved_pairs(self):
        q=load("intent")
        for w in q["worlds"]:
            w["needs"]=["format"]
        r=compare(q)
        self.assertEqual(len(r["live"]),2)
        self.assertEqual(r["common"],["format"])
        self.assertIsNone(r["probe"])
        self.assertEqual(r["effects"],[])
