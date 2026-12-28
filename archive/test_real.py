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

 def test_disjoint_scans(self):
  sets=[{h for s in data(f) for h in s['h']} for f in ('test','holdout','validation')]
  self.assertFalse(sets[0]&sets[1] or sets[0]&sets[2] or sets[1]&sets[2])
 def test_combined(self):
  from combined import score
  p=data('rich_scores')
  for name,scores,reader in [('test',p[:7],'second'),('holdout',p[7:10],'extra'),('validation',p[10:],'validation_reads')]:
   records=data(name)
   result,cases=score(records,scores,data(reader),'careful')
   self.assertEqual(result['n'],result['accepted']+result['abstain']+result['review'])
   self.assertEqual(result['accepted'],result['correct']+result['missed']+result['false_splits'])
   self.assertEqual(len(cases),len(records))
   for a,b in zip(records,cases):
    self.assertEqual(len(a['h'])-1,len(b['answers']))
 def test_corrected_example(self):
  from combined import score
  a,b=score(data('test')[:1],data('rich_scores')[:1],data('second'),'careful')
  self.assertEqual(b[0]['answers'][3]['answer'],'START')
  self.assertEqual(b[0]['released'],[(1,1)])
  edges=[int(r['answer']=='START') if r['answer'] else None for r in b[0]['answers']]
  self.assertEqual([i+2 for i,v in enumerate(edges) if v is None],[4,7])
  for i in (2,5):edges[i]=data('test')[0]['y'][i]
  self.assertEqual(releasable(edges),[(1,1),(2,4),(5,7)])
