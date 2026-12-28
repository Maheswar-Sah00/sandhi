import unittest
from evaluate import *
class RealArchive(unittest.TestCase):
 def test_archive(self):
  scores=data('reads-scores')[4]
  audit=data('reads-audit')
  rows=[(r,y) for s,t in zip(audit,data('test'),strict=True) for r,y in zip(s['answers'],t['y'],strict=True)]
  self.assertEqual(len(rows),270)
  self.assertEqual(sum(a['answer'] is not None for a,y in rows),scores['accepted'])
  self.assertEqual(sum(a['answer']==('START' if y else 'CONTINUE') for a,y in rows),scores['correct'])
  self.assertEqual(sum(a['answer']=='START' and y for a,y in rows),1)
 def test_review(self):
  s=data('test')[0]
  self.assertEqual(s['stream'],'stream_43')
  self.assertEqual(releasable(s['y']),[(1,1),(2,4),(5,7)])
  self.assertEqual(data('reads-audit')[0]['answers'][3]['answer'],'CONTINUE')
 def test_replay(self):
  m=model();cache=data('reads')
  for s,r in zip(data('test'),data('reads-audit'),strict=True):
   self.assertEqual(json.loads(json.dumps(decide(s['x'],[cache[h] for h in s['h']],m))),r)
