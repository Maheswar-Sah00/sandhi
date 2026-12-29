from transfer.mount import pages
"""Batched open-weight replication of the original JSON prompts. No labels."""
import time,json,io,zipfile,math
from pathlib import Path
import torch
from PIL import Image
from reader import MODEL,REV,PROMPT,SECOND_PROMPT,MAX_TOKENS,digest,parse,doubtful
from reader.model import Patram
def run_original(folder,output,sets):
 reader=Patram();proc=reader.processor;tok=proc.tokenizer
 tok.padding_side='left'
 @torch.inference_mode()
 def generate(images,prompt):
  messages=[dict(role='user',content=[dict(type='image'),dict(type='text',text=prompt)])]
  text=tok.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
  batch=proc(text=[text]*len(images),images=images,padding=True,return_tensors='pt').to(reader.model.device)
  start=time.monotonic()
  out=reader.model.generate(**batch,max_new_tokens=MAX_TOKENS,do_sample=False,use_cache=True,return_dict_in_generate=True,output_scores=True)
  seq=out.sequences[:,batch['input_ids'].shape[1]:]
  vals=torch.stack([torch.log_softmax(step.float(),dim=-1).gather(1,seq[:,j:j+1]).squeeze(-1) for j,step in enumerate(out.scores)],dim=1).cpu().tolist()
  texts=proc.post_process_image_text_to_text(seq)
  rows=[]
  eos=reader.model.generation_config.eos_token_id
  ends=set(eos if isinstance(eos,list) else [eos])
  for raw,tokens,scores in zip(texts,seq.tolist(),vals,strict=True):
   end=next((i+1 for i,t in enumerate(tokens) if t in ends),len(scores))
   scores=scores[:end]
   assert all(math.isfinite(x) for x in scores)
   rows.append(dict(raw=raw.strip(),seconds=round((time.monotonic()-start)/len(images),4),prompt_hash=digest(prompt),token_logprobs=scores,confidence=math.exp(sum(scores)/len(scores)),runtime=reader.runtime,batch_size=len(images),view='full' if prompt==PROMPT else 'header40-1.5x'))
  return rows
 def safe(images,prompt):
  if not images:return []
  try:return generate(images,prompt)
  except Exception as exc:
   if len(images)==1:raise
   print('reducing batch',type(exc).__name__,flush=True)
  torch.cuda.empty_cache();h=len(images)//2
  return safe(images[:h],prompt)+safe(images[h:],prompt)
 with pages(folder) as z:
  for name in sets:
   manifest=list(map(json.loads,z.read(name+'/manifest.jsonl').splitlines()))
   bs=6 if name=='openpss' else 3
   with (output/(name+'.jsonl')).open('w') as f:
    for start in range(0,len(manifest),bs):
     group=manifest[start:start+bs];images=[]
     for m in group:
      b=z.read(name+'/'+m['image']);assert digest(b)==m['sha256']
      images.append(Image.open(io.BytesIO(b)).convert('RGB'))
     reads=[];crops=[];ids=[]
     for j,(m,d,im) in enumerate(zip(group,safe(images,PROMPT),images,strict=True)):
      row=dict(page_id=m['page_id'],sha256=m['sha256'],model=MODEL,revision=REV,**d,**parse(d['raw']),second=None,second_start=None,second_text='')
      reads.append(row)
      if doubtful(row):
       h=im.crop((0,0,im.width,max(1,round(im.height*.4))))
       crops.append(h.resize(tuple(round(a*1.5) for a in h.size),Image.Resampling.LANCZOS));ids.append(j)
     for j,d in zip(ids,safe(crops,SECOND_PROMPT),strict=True):
      r=parse(d['raw']);row=reads[j]
      row.update(second=r['fields'],second_start=r['start'],second_text=r['text'],second_reading=d,seconds=round(row['seconds']+d['seconds'],4))
     for r in reads:f.write(json.dumps(r)+'\n')
     f.flush();print(name,start+len(group),flush=True)
