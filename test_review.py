import json,tempfile,unittest
from pathlib import Path
import numpy as np
from strictview import preview,collect,export
from caution import shortlist
from review import render
from pairguard import inspect
class Review(unittest.TestCase):
    def setup_case(self):
        v=json.loads(Path(__file__).with_name('bend.json').read_text())['curves']
        return preview(collect(v,128),128,[128,128])
    def test_order(self):
        q=self.setup_case()
        self.assertEqual(len(q['two_way']),2)
        self.assertEqual(len(q['combined']),1)
        self.assertTrue(all(a['shortlist'] for a in q['two_way']))
        self.assertEqual(render(q).count('<svg'),4)
    def test_no_match(self):
        q=preview([[],[]],128,[128,128])
        self.assertIn('unresolved',render(q))
        self.assertEqual(shortlist([],[]),[])
    def test_refuse_accepted(self):
        with tempfile.TemporaryDirectory() as d:
            q=self.setup_case();q['accepted']=[[0,1]]
            with self.assertRaises(ValueError):export(q,Path(d)/'a')
    def test_subset(self):
        rng=np.random.default_rng(1876)
        for _ in range(90):
            a,b=rng.normal(0,1,(3,9,2)),rng.normal(0,1,(5,9,2))
            r=inspect(a,b,[0,0]);s=set(shortlist(a,b))
            self.assertTrue(set(map(tuple,r['combined']))<=s<=set(map(tuple,r['original'])))
            self.assertEqual(s,{(j,i) for i,j in shortlist(b,a)})
    def test_hidden_xy_invariance(self):
        v=np.array([[122,145,91],[124,148,102],[115,145,108],[100,121,128],[128,154,149],[124,148,154],[122,145,165]],float)
        def test(x):return preview(collect([x],128),128,[128,128])
        q=test(v)
        self.assertEqual(len(q['two_way']),1)
        v[2:5,:2]+=[300,-42]
        self.assertEqual(q,test(v))
