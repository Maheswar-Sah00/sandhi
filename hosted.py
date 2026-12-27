import getpass,requests,io,base64
from PIL import Image,ImageDraw,ImageFont
def api(key,im,prompt):
 b=io.BytesIO();im.save(b,'PNG')
 content=[{'type':'image_url','image_url':{'url':'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()}},{'type':'text','text':prompt}]
 r=requests.post('https://api-fnvaqy8u.bharatgen.com/v1/chat/completions',headers={'Authorization':'Bearer '+key},json={'model':'patram1.5-7B','messages':[{'role':'user','content':content}],'max_tokens':100,'temperature':0},allow_redirects=False,timeout=90)
 if r.status_code!=200: raise RuntimeError((r.status_code, str(r.json().get('error','Request failed'))[:140].replace(key,'[redacted]') if 'json' in r.headers.get('Content-Type','') else 'Request failed'))
 return r.json()['choices'][0]['message']['content']
if __name__=='__main__':
 key=getpass.getpass('BharatGen API key: ')
 im=Image.new('RGB',(640,240),'white');ImageDraw.Draw(im).text((15,40),'Order 73651   Page 2 of 3',fill='black',font=ImageFont.load_default(size=36))
 print(api(key,im,'Return the order number and the page number.'))
