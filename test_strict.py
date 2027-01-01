import unittest,tempfile
from strictview import *
class Strict(unittest.TestCase):
    def setUp(self):
        self.v=json.loads(Path(__file__).with_name('sample.json').read_text())['curves']
    def result(self):
        return preview(collect(self.v,128),128,[128,128])
    def test_synthetic(self):
        q=self.result()
        self.assertEqual(q['combined'],[[0,0]])
        self.assertTrue(q['no_match'] and not q['accepted'])
        self.assertEqual(q['two_way'][0]['xyz'],[[128,128,z] for z in range(104,153)])
    def test_translation(self):
        self.v=[[[128,128,95],[128,128,103],[1,9,128],[128,128,153],[128,128,161]]]
        a=self.result()
        self.v[0][2]=[47,23,128]
        self.assertEqual(a,self.result())
        self.assertEqual(len(a['two_way']),1)
    def test_flip(self):
        a=self.result()
        self.v=[v[::-1] for v in self.v[::-1]]
        self.assertEqual(a,self.result())
    def test_ambiguous(self):
        self.v.append(self.v[1])
        self.assertFalse(self.result()['two_way'])
    def test_missing(self):
        self.v=self.v[0:1]
        self.assertFalse(self.result()['two_way'])
    def test_unobserved(self):
        self.v[0][0][2]+=1
        self.assertFalse(self.result()['two_way'])
    def test_shifted(self):
        for x in self.v[1]:x[0]+=24
        self.assertFalse(self.result()['two_way'])
    def test_nan(self):
        self.v[0][0][0]=float('nan')
        with self.assertRaises(ValueError):self.result()
    def test_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'new'
            export(self.result(),p)
            with self.assertRaises(FileExistsError):export(self.result(),p)
            self.assertEqual((p/'preview_0000.obj').read_text().count('\nv '),49)
    def test_invalid_pin(self):
        with self.assertRaises(ValueError):list(afv(Path(__file__),'bad',128))
    def test_plateau(self):
        self.v[0].append([127,128,104])
        self.assertFalse(self.result()['two_way'])
if __name__=='__main__':unittest.main()
