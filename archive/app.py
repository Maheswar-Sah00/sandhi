import streamlit as st
from evaluate import *
from geometry import page,visual
from bundle import records
st.set_page_config(page_title='Sandhi | Patram 1.5',layout='wide')
st.markdown("""<style>.stApp, [data-testid=stHeader]{background:#fff9ec;color:#111838}
[data-testid=stMainBlockContainer]{max-width:1240px;padding-top:3rem}
[data-testid=stMetric]{background:#101536;border-radius:15px;padding:12px 25px;color:#fff8e9}
[data-testid=stMetricLabel]{color:#89f5d0}
.stButton button,.stDownloadButton button{background:#393aed;color:white;border-radius:12px}
.hero{background:#101536;color:#fff8e9;padding:22px 32px;border-radius:16px;font-size:32px;font-weight:700}
.hero span{float:right;font:18px monospace;color:#88f6d0;padding-top:12px}
</style><div class="hero"><span>BHARATGEN   /   PATRAM 1.5</span><b style="color:#ff803b">//</b> Sandhi &nbsp; · &nbsp; Document review</div>""",unsafe_allow_html=True)
mode=st.radio('Reader',['Saved Patram reads','Local open weights','Hosted API'],horizontal=True)
policy=st.radio('Evidence',['Images only','Archive OCR + images'],horizontal=True)
if policy.startswith('Archive'):
 st.caption('Requires the original OCR. Matching benchmark packets use saved text scores. New files need one JSON array of page texts and the training shards locally.')
 side=st.file_uploader('Optional OCR text array',type=['json'])
else:side=None
saved='reads'
if mode=='Saved Patram reads' and policy.startswith('Archive'):
 saved=st.selectbox('Patram run',['second','reads']+(['gpu'] if Path('gpu.json').exists() else []),format_func=lambda v:{'second':'Hosted · image and OCR','reads':'Hosted · image only','gpu':'Colab T4 · open weights'}[v])
if mode=='Hosted API':key=st.text_input('API key',type='password')
files=st.file_uploader('Upload one complete stream in page order. Use numbered PNG files.',type=['png'],accept_multiple_files=True)
if not files:st.stop()
images=[Image.open(f).convert('RGB') for f in sorted(files,key=lambda x:x.name)]
if len(images)<2:st.stop()
hs=[digest(im) for im in images]
route=(mode,policy,saved,hashlib.sha256(side.getvalue()).hexdigest() if side else None)
if st.button('Check document boundaries'):
 if mode=='Saved Patram reads':
  if saved=='second':
   cache={**data('second'),**data('extra'),**data('validation_reads')}
   if any(h not in cache for h in hs[1:]):st.error('Use the exact benchmark files or live inference.');st.stop()
   votes=[None]+[{1:'START',0:'CONTINUE',None:'UNKNOWN'}[cache[h]] for h in hs[1:]]
  else:
   cache=data(saved)
   if any(h not in cache for h in hs):st.error('Unknown page. Use live inference.');st.stop()
   votes=[cache[h] for h in hs]
 elif mode=='Local open weights':
  from weights import load
  reader=st.cache_resource(load)()
  votes=[reader(im,Q).strip().upper() for im in images]
 else:
  from hosted import api
  votes=[api(key,im,Q).strip().upper() for im in images]
 if policy.startswith('Archive'):
  from combined import infer
  from expanded import fit,parse,pair
  if side:
   texts=json.loads(side.getvalue())
   if not isinstance(texts,list) or len(texts)!=len(images) or not all(isinstance(t,str) for t in texts):
    st.error('Supply one string per page in scan order.');st.stop()
   if not all(Path(f+'.parquet').exists() for f in ['long','longtrain','longtrain2']):
    st.error('Download training data first with python prepare.py --train');st.stop()
   @st.cache_resource
   def getmodel():return fit('.')[0]
   parsed=list(map(parse,texts))
   probs=getmodel().predict_proba([pair(a,b) for a,b in zip(parsed,parsed[1:])])[:,1].tolist()
  else:
   pos=next((i for i,s in enumerate(data('test')+data('holdout')+data('validation')) if s['h']==hs),None)
   if pos is None:st.error('This packet has no saved OCR. Supply a JSON array.');st.stop()
   probs=data('rich_scores')[pos]
  result=infer(probs,votes[1:])
 else:
  z=[page(im) for im in images]
  result=decide([visual(a,b) for a,b in zip(z,z[1:])],votes,st.cache_resource(model)())
 result['reader']=saved if mode=='Saved Patram reads' else mode
 result['evidence']=policy
 st.session_state.run=(hs,route,result,{})
if 'run' not in st.session_state or st.session_state.run[:2]!=(hs,route):st.stop()
_,_,r,manual=st.session_state.run
edges=[manual.get(i,{'START':1,'CONTINUE':0}.get(a['answer'])) for i,a in enumerate(r['answers'])]
spans=releasable(edges)
a,b,c=st.columns(3)
a.metric('Pages',len(images));b.metric('Open questions',edges.count(None));c.metric('Complete records',len(spans))
st.subheader('Patram 1.5  /  page evidence')
st.dataframe(r['answers'],hide_index=True,width='stretch')
if policy.startswith('Archive'):st.caption('Starts have scores near one. Strong OCR can override Patram. Check the source column before export.')
else:st.caption('A high layout score suggests a new document. Only strong agreement is accepted. You can override any decision.')
if edges.count(None):st.write('Suggested next check: page '+str(prioritize(edges)[0]['before_page']))
j=st.selectbox('Inspect the boundary before page',range(2,len(images)+1))
for col,k in zip(st.columns(2),[j-2,j-1]):col.image(images[k],caption='Page '+str(k+1),width=320)
for col,v,label in zip(st.columns(2),[1,0],['New document','Continue record']):
 if col.button(label,width='stretch'):manual[j-2]=v;st.rerun()
st.subheader('Release queue')
st.write('   •   '.join(f'Pages {a}–{b}' for a,b in spans) or 'No complete records')
if spans:st.download_button('Download records and audit',records(images,spans,r,manual),'sandhi.zip')
