"""Export only reviewed or automatically settled ranges. Source images remain unchanged."""
from io import BytesIO
from zipfile import ZipFile,ZIP_DEFLATED
import json
def records(images,spans,automatic,manual):
    buf=BytesIO()
    with ZipFile(buf,'w',ZIP_DEFLATED) as z:
        for a,b in spans:
            if not 1<=a<=b<=len(images):raise ValueError('Invalid page interval')
            for j in range(a,b+1):
                f=BytesIO();images[j-1].save(f,'PNG')
                z.writestr(f'record-{a:03d}-{b:03d}/page-{j:03d}.png',f.getvalue())
        z.writestr('audit.json',json.dumps(dict(automatic=automatic,manual_before_page={i+2:v for i,v in manual.items()},settled=spans),indent=2))
    return buf.getvalue()
