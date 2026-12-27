import unittest,json
from pathlib import Path
from verify import infer,verify
from score import signal
from replay import test as measure
class Cases(unittest.TestCase):
    def test_unreadable(self):
        f=signal('','invalid','unsure','unreadable')
        self.assertEqual(infer([dict(f,aspect_change=0)])['answers'][0]['status'],'abstain')
    def test_distractor(self):
        f=signal('{"ref":"ID17","p":1}','{"ref":"ID17","p":2}','DIFFERENT','NEXT')
        self.assertEqual(verify(dict(f,aspect_change=0))[:2],(0,5))
    def test_benchmark(self):
        d=json.loads(Path('sandhi-evidence.json').read_text())
        self.assertEqual((len(d),sum(len(s['rows']) for s in d)),(208,732))
        self.assertFalse({h for s in d[:24] for h in s['hashes']}&{h for s in d[24:200] for h in s['hashes']})
        result,rows=measure(d[:200],'public','verified')
        self.assertEqual((result['accepted'],result['correct'],result['missed_split']),(340,317,4))
    def test_ground_truth_not_input(self):
        d=json.loads(Path('sandhi-evidence.json').read_text())[:5]
        rows=measure(d,'test','verified')[1]
        for s in d:
            for r in s['rows']:r['truth']=1-r['truth']
        flipped=measure(d,'test','verified')[1]
        for s in rows+flipped:
            for r in s['answers']:del r['expected']
        self.assertEqual(rows,flipped)
