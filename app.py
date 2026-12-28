"""Local Streamlit interface. No secret storage. Public replay is the default."""
import json,io
from pathlib import Path
import streamlit as st
from verify import infer,live_scan
from review import releasable,prioritize
from PIL import Image
from bundle import records
st.set_page_config(page_title='Sandhi | Patram 1.5',layout='wide')
st.markdown('**SANDHI  /  सन्धि**  ·  Document review')
st.title('Which pages belong together?')
images=[]
st.caption('Patram 1.5 reads each page and compares its neighbours. Only settled records are included in the export.')
mode=st.sidebar.radio('Reader',['Recorded API run','Local open weights','BharatGen API'])
policy=st.sidebar.radio('Verification',['V2','V2 strict','Original'])
cut=st.sidebar.slider('Minimum evidence grade',2,5,4) if policy=='Original' else policy
school=False
st.sidebar.caption('V2 combines Patram with layout checks. On thumbnails opposite votes leave decisions to layout alone. Scores are uncalibrated.')
if mode=='Recorded API run':
    dataset=st.sidebar.radio('Evaluation',['Nutrient and synthetic','OpenPSS SHORT','OpenPSS fresh'])
    data=json.loads(Path('sandhi-evidence.json' if dataset.startswith('Nutrient') else 'fresh.json' if dataset.endswith('fresh') else 'external.json').read_text())
    if dataset.startswith('Open'):st.warning('These 224 px thumbnails produced unreliable decisions. Inspect every page before relying on them.')
    item=st.selectbox('Recorded packet',range(len(data)),index=204 if len(data)>200 else 0,format_func=lambda i:data[i]['group']+' / '+data[i]['stream'])
    rows=data[item]['rows'];r=infer([z['features'] for z in rows],cut) if isinstance(cut,int) else None;pagecount=len(rows)+1
    if policy!='Original':
        tag=('public' if item<200 else 'school') if dataset.startswith('Nutrient') else ('fresh' if dataset.endswith('fresh') else 'external')
        if policy=='V2 strict' and tag!='school':tag='strict' if tag=='public' else tag+'-strict'
        r=json.loads(Path('reports/v2-'+tag+'.json').read_text())[item-200 if tag=='school' else item]
        for a in r['answers']:a.pop('expected',None)
        if tag=='school':st.caption('Delivery note mode uses the same heading checks at both settings.')
    st.info('Recorded Patram signals. Identifiers are anonymized within this packet. No API call.')
    key=dataset+str(item)
    images=[Image.open(p).convert('RGB') for p in sorted((Path('examples')/data[item]['group']).glob('*.png'))]
    if not images:st.caption('The public replay retains comparison signals only. Fresh runs display original images.')
else:
    st.warning('Only public or synthetic pages with permission. Use numerical filenames in page order. The API option sends each page and both pair views to BharatGen and consumes credits.')
    files=st.file_uploader('Upload one PDF or a set of page images',type=['png','jpg','jpeg','pdf'],accept_multiple_files=True)
    if mode=='BharatGen API':secret=st.text_input('API key for this session',type='password')
    if not files:st.stop()
    import hashlib
    files=sorted(files,key=lambda f:f.name)
    if policy!='Original':school=st.checkbox('School delivery notes only (extra heading reads, same checks at both levels)')
    key=mode+str(school)+''.join(hashlib.sha256(f.getvalue()).hexdigest() for f in files)
    if st.button('Read packet with Patram'):
        images=[]
        for f in files:
            if f.name.lower().endswith('.pdf'):
                import fitz
                with fitz.open(stream=f.getvalue(),filetype='pdf') as doc:
                    for p in doc:
                        pix=p.get_pixmap(matrix=fitz.Matrix(1.3,1.3),colorspace=fitz.csRGB,alpha=False)
                        images.append(Image.frombytes('RGB',(pix.width,pix.height),pix.samples))
            else:images.append(Image.open(io.BytesIO(f.getvalue())).convert('RGB'))
        if len(images)<2: st.error('Provide at least two pages.');st.stop()
        if mode=='BharatGen API':
            if not secret:st.error('An API key is required.');st.stop()
            from hosted import api
            reader=lambda im,prompt:api(secret,im,prompt)
        else:
            from weights import load
            reader=st.cache_resource(load)()
        if any(min(im.size)<300 for im in images):
            st.warning('Low-resolution page detected. Request a clearer scan. Patram pair votes disagreed on every tested thumbnail.')
        with st.spinner("Reading pages and comparing both views..."):
            if policy=='Original':outcome=live_scan(images,reader,cut)
            else:
                from corroborate import live
                outcome=live(images,reader,school,policy=='V2 strict')
        st.session_state['last']=(key,cut,outcome,images)
    if st.session_state.get('last',(None,None))[:2]!=(key,cut):st.stop()
    _,_,r,images=st.session_state['last'];pagecount=len(images)
    with st.expander('Inspect pages in reading order'):
        for i,im in enumerate(images): st.image(im,caption=f'Page {i+1}',width=460)
ed=[int(x['answer']=='new') if x['status']=='accept' else None for x in r['answers']]
if st.session_state.get('packet')!=(key,cut):st.session_state.update(packet=(key,cut),review={})
for i,v in st.session_state.review.items():ed[i]=v
spans=releasable(ed);q=prioritize(ed)
a,b,c=st.columns(3)
a.metric('Scanned pages',pagecount);b.metric('Settled records',len(spans));c.metric('Unresolved decisions',len(q))
st.subheader('Ready for release')
st.write('  -  '.join(f'Pages {l}–{h}' if l!=h else f'Page {l}' for l,h in spans) or 'No complete records yet')
st.caption('A wrong accepted boundary can still cause an incorrect release.')
if q:
    head=q[0];i=head['before_page']-2
    st.subheader(f'Does page {i+2} begin a new document?')
    st.write(f"Resolving this gap settles at least {head['minimum']} additional pages.")
    if images:
        for col,j in zip(st.columns(2),[i,i+1]):col.image(images[j],caption=f'Page {j+1}',width='stretch')
    for col,v,t in zip(st.columns(2),[1,0],['New document','Continuation']):
        if col.button(t):st.session_state.review[i]=v;st.rerun()
if st.button('Reset manual answers'):st.session_state.review={};st.rerun()
if images and spans:
    st.download_button('Export settled records and audit',records(images,spans,r,st.session_state.review),'sandhi-records.zip')
st.subheader('Original automatic decisions')
st.dataframe(r['answers'],hide_index=True,width='stretch')
st.download_button('Download audit JSON',json.dumps(dict(automatic=r,manual_before_page={i+2:v for i,v in st.session_state.review.items()},settled=spans),indent=2),'sandhi.json')

if mode=='Recorded API run':
    with st.expander('Gold labels and evaluation errors'):
        for j,(a,z) in enumerate(zip(r['answers'],rows),2):
            gold='new' if z['truth'] else 'continue'
            st.write(f"Before page {j} - expected {gold} - {a['status']} - {a['answer']}")
