"""Launch with streamlit run app/review.py"""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import sys
import streamlit as st

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from app.build import grouped, render, package
st.set_page_config(page_title="Sandhi • Document desk",layout="wide",initial_sidebar_state="collapsed")
st.markdown("<style>.stApp,[data-testid=stHeader]{background:#fff8ed} [data-testid=stMainBlockContainer]{padding:3rem 1rem}</style>",unsafe_allow_html=True)
mode=st.sidebar.radio("Source",["Saved Patram readings","Upload pages"])
source=mode
if mode=="Saved Patram readings":
    folder=ROOT/"data/dev"
    if not (folder/"readings.jsonl").exists():
        st.info("Waiting for data/dev/readings.jsonl. Open the sidebar to upload pages.")
        st.stop()
    from itertools import islice
    bundles=list(islice(grouped(folder/"manifest.jsonl",folder/"readings.jsonl"),3))
else:
    st.caption("Upload only permitted sample or public pages. Files are sorted by name. Use zero-padded page numbers.")
    pages=st.file_uploader("PNG or JPEG scans",type=["png","jpg","jpeg"],accept_multiple_files=True)
    cached=st.file_uploader("Matching Patram readings (JSONL) or leave empty to use a local GPU",type=["jsonl"])
    if not pages:st.stop()
    raw=[f.getvalue() for f in sorted(pages,key=lambda x:x.name)]
    hashes=[hashlib.sha256(b).hexdigest() for b in raw]
    if cached:
        source="Uploaded Patram readings"
        reads={r["sha256"]:r for r in map(json.loads,filter(None,cached.getvalue().decode("utf-8-sig").splitlines()))}
        if any(h not in reads for h in hashes):
            st.error("Each scan must have a matching SHA-256 in the reading file.")
            st.stop()
        rows=[reads[h] for h in hashes]
    else:
        source="Local Patram 1.5"
        if not st.button("Read on local GPU"):st.stop()
        from reader.__main__ import run
        from app.build import parse
        with TemporaryDirectory() as folder,st.spinner("Patram is reading the scans"):
            path=Path(folder)
            manifest=[]
            for i,(h,scan) in enumerate(zip(hashes,raw),1):
                file=path/f"{i}.img"
                file.write_bytes(scan)
                manifest.append(json.dumps(dict(image=file.name,sha256=h,position=i,page_id=str(i),bundle_id="upload")))
            (path/"pages.jsonl").write_text("\n".join(manifest))
            run(path/"pages.jsonl",path/"readings.jsonl",second=True)
            rows=parse(path/"readings.jsonl")
    bundles=[package("upload",raw,rows)]
if not bundles:
    st.error("The selected reading file has no complete packets.")
    st.stop()
from streamlit.components.v1 import html
html(render(bundles,source),height=1150,scrolling=True)
