"""Local Streamlit interface. No secret storage. Public replay is the default."""
import json,io
from pathlib import Path
import streamlit as st
from evaluate import predict
from review import releasable,prioritize
from PIL import Image
from collect import PROMPT
st.set_page_config(page_title='Seam | Patram 1.5',layout='wide')
st.title('Which pages belong together?')
st.caption('SEAM    /    PATRAM 1.5    /    ZERO SILENT ERRORS')
mode=st.sidebar.radio('Reader',['Recorded API pilot','Local open weights','BharatGen API'])
cut=st.sidebar.slider('Minimum evidence grade',1,4,3)
st.sidebar.caption('Grades are ordinal. A 4 is not a guarantee. Unresolved records stay on hold.')
if mode=='Recorded API pilot':
    data=json.loads(Path('evidence/observations.json').read_text())
    item=st.selectbox('Recorded packet',range(len(data)),index=24,format_func=lambda i:data[i]['group']+' / '+data[i]['key'])
    raw=[p['raw'] for p in data[item]['pages']]
    st.info('Recorded Patram signals. Identifiers are anonymized within this packet. No API call.')
    key=str(item)
else:
    st.warning('Only public or synthetic pages with permission. Use numerical filenames in page order. The API option sends each page to BharatGen and consumes credits.')
    files=st.file_uploader('Upload one PDF or a set of page images',type=['png','jpg','jpeg','pdf'],accept_multiple_files=True)
    if mode=='BharatGen API':secret=st.text_input('API key for this session',type='password')
    if not files:st.stop()
    import hashlib
    files=sorted(files,key=lambda f:f.name)
    key=mode+''.join(hashlib.sha256(f.getvalue()).hexdigest() for f in files)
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
            reader=lambda im:api(secret,im,PROMPT)
        else:
            from weights import load
            reader=st.cache_resource(load)()
        bar=st.progress(0);answers=[]
        for i,im in enumerate(images):
            answers.append(reader(im));bar.progress((i+1)/len(images))
        st.session_state['last']=(key,answers,images)
    if st.session_state.get('last',[None])[0]!=key:st.stop()
    _,raw,images=st.session_state['last']
    with st.expander('Inspect pages in reading order'):
        for i,im in enumerate(images): st.image(im,caption=f'Page {i+1}',width=460)
r=predict(raw,cut)
ed=[int(x['answer']=='new') if x['status']=='accept' else None for x in r['answers']]
if st.session_state.get('packet')!=(key,cut):st.session_state.update(packet=(key,cut),review={})
for i,v in st.session_state.review.items():ed[i]=v
spans=releasable(ed);q=prioritize(ed)
a,b,c=st.columns(3)
a.metric('Scanned pages',len(raw));b.metric('Settled records',len(spans));c.metric('Unresolved decisions',len(q))
st.subheader('Ready for release')
st.write('  ·  '.join(f'Pages {l}–{h}' if l!=h else f'Page {l}' for l,h in spans) or 'No complete records yet')
st.caption('A wrong accepted boundary can still cause an incorrect release.')
if q:
    head=q[0];i=head['before_page']-2
    st.subheader(f'Does page {i+2} begin a new document?')
    st.write(f"Resolving this gap settles at least {head['minimum']} additional pages.")
    for col,v,t in zip(st.columns(2),[1,0],['New document','Continuation']):
        if col.button(t):st.session_state.review[i]=v;st.rerun()
if st.button('Reset manual answers'):st.session_state.review={};st.rerun()
st.subheader('Original automatic decisions')
st.dataframe(r['answers'],hide_index=True,width='stretch')
st.download_button('Download audit JSON',json.dumps(dict(automatic=r,manual_before_page={i+2:v for i,v in st.session_state.review.items()},settled=spans),indent=2),'seam.json')
