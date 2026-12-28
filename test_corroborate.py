import unittest,json
from pathlib import Path
from corroborate import resolve,cutoff
class Checks(unittest.TestCase):
    def test_totals(self):
        for m in json.loads(Path('reports/v2.json').read_text()):
            packets=json.loads(Path('reports/v2-'+m['dataset']+'.json').read_text())
            rows=[r for s in packets for r in s['answers']]
            accepted=[a for a in rows if a['status']=='accept']
            self.assertEqual(len(rows),m['decisions'])
            self.assertEqual(len(accepted),m['accepted'])
            self.assertEqual(sum(r['expected']==r['answer'] for r in accepted),m['correct'])
    def test_tiny(self):
        f=json.loads(Path('external.json').read_text())[0]['rows'][0]['features']
        r=resolve([f]*3,[.01,.49,.9],True,cutoff(True))
        self.assertEqual([a['answer'] for a in r['answers']],['continue',None,'new'])
    def test_unreadable(self):
        f=json.loads(Path('external.json').read_text())[0]['rows'][0]['features']
        f.update(left=None,top=None,seq=0,ref=0)
        self.assertEqual(resolve([f],[.01],True,cutoff(True))['answers'][0]['status'],'abstain')
