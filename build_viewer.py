from pathlib import Path
import base64,json
from verify import infer
data=[]
for source,path in [('Nutrient','sandhi-evidence.json'),('OpenPSS','external.json')]:
    for s in json.loads(Path(path).read_text()):
        features=[r['features'] for r in s['rows']]
        imgs=['data:image/png;base64,'+base64.b64encode(f.read_bytes()).decode() for f in sorted((Path('examples')/s['group']).glob('*.png'))]
        data.append(dict(name=s['stream'],source='School notes' if imgs else source,group=s['group'].replace('_',' '),images=imgs,gold=[r['truth'] for r in s['rows']],answers=[infer(features,c,b)['answers'] for c,b in [(3,True),(4,False),(5,False)]]))
template=Path('viewer.html').read_text(encoding='utf-8')
Path('Sandhi.html').write_text(template.replace('/*DATA*/',json.dumps(data,ensure_ascii=True,separators=(',',':')).replace('</','<\\/')),encoding='utf-8')
