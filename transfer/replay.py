"""Replay the post-hoc policy without overwriting frozen scores."""
from pathlib import Path
import json
from .counters_eval import check
from .refs import check as references
def run():
 for path,names,score in [('validation',['sample','gst','openpss','bilingual-dev'],check),('references',['gst','official-dev','sample'],references)]:
  expected=json.loads(Path('results/transfer',path+'.json').read_text())
  for name in names:
   m=score(Path('data',name))
   assert m==expected[name],name
   print(path,name,m['correct'],m['accepted'],m['accuracy'],m['coverage'],m['review'])
if __name__=='__main__':run()
