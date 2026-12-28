from read import *
from geometry import page,visual
def build(file,train):
 out=[]
 for i,ps in packets(file,100 if train else 7,train):
  if not train:
   path=Path('records')/str(len(out));path.mkdir(parents=True,exist_ok=True)
   for j,(y,im) in enumerate(ps):im.save(path/f'{j+1:03}.png')
  z=[page(im) for y,im in ps]
  out.append(dict(stream=i,h=[digest(im) for y,im in ps],x=[visual(a,b) for a,b in zip(z,z[1:])],y=[y for y,im in ps[1:]]))
 Path('train.json' if train else 'test.json').write_text(json.dumps(out))
if __name__=='__main__':
 build(sys.argv[1],False);build(sys.argv[2],True)
