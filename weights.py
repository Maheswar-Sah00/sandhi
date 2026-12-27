"""Patram 1.5 with the official HF chat template and NF4 for a single free T4."""
import os,sys,json,hashlib
from pathlib import Path
from collect import collect,PROMPT
from evaluate import run,predict
MODEL='bharatgenai/Patram1.5-7B'
REV='02bef1fe7f87ee19288aacca852a7314567e3d96'
SHA='e26fedbe482c3d4c7e21e9a0ce8f7848e5e1d1443722b63a62422e85d9be7010'
URL='https://huggingface.co/datasets/nutrientdocs/doc-split-benchmark/resolve/main/our200/test-00000-of-00001.parquet'
def benchmark():
    import requests
    f=Path('public.parquet')
    if not f.exists():
        with requests.get(URL,stream=True,timeout=120) as r:
            r.raise_for_status()
            with open('public.part','wb') as out:
                for block in r.iter_content(1048576):out.write(block)
        Path('public.part').replace(f)
    with f.open('rb') as b:
        if hashlib.file_digest(b,'sha256').hexdigest()!=SHA:raise ValueError('Benchmark revision changed. Check file and SHA before running.')
    return str(f)
def load():
    import torch,transformers
    from transformers import AutoProcessor,AutoModelForImageTextToText,BitsAndBytesConfig
    if not torch.cuda.is_available():raise RuntimeError('Select GPU runtime first')
    dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    opt=dict(token=os.getenv('HF_TOKEN') or True,revision=REV,trust_remote_code=True)
    processor=AutoProcessor.from_pretrained(MODEL,**opt)
    config=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',bnb_4bit_compute_dtype=dtype,bnb_4bit_use_double_quant=True,llm_int8_skip_modules=['vision_tower','lm_head','projector'])
    model=AutoModelForImageTextToText.from_pretrained(MODEL,**opt,torch_dtype=dtype,device_map={'':0},quantization_config=config).eval()
    print(MODEL,REV,torch.cuda.get_device_name(),dtype)
    def read(image,prompt=PROMPT):
        msg=[dict(role='user',content=[dict(type='image'),dict(type='text',text=prompt)])]
        text=processor.tokenizer.apply_chat_template(msg,tokenize=False,add_generation_prompt=True)
        batch=processor(text=text,images=[image],return_tensors='pt').to(model.device)
        with torch.inference_mode():out=model.generate(**batch,max_new_tokens=160,do_sample=False)
        return processor.post_process_image_text_to_text(out[:,batch['input_ids'].shape[1]:])[0].strip()
    return read
def live(paths,reader):
    from PIL import Image
    images=[]
    for f in paths:
        if str(f).lower().endswith('.pdf'):
            import fitz
            with fitz.open(f) as doc:
                for page in doc:
                    pix=page.get_pixmap(matrix=fitz.Matrix(1.3,1.3),alpha=False,colorspace=fitz.csRGB)
                    images.append(Image.frombytes('RGB',(pix.width,pix.height),pix.samples))
        else: images.append(Image.open(f).convert('RGB'))
    if len(images)<2:raise ValueError('At least two pages required')
    raw=[reader(im,PROMPT) for im in images]
    return dict(readings=raw,**predict(raw))
if __name__=='__main__':
    import torch,transformers
    if len(sys.argv)>1:
        print(json.dumps(live(sys.argv[1:],load()),indent=2))
    else:
        path=benchmark();reader=load()
        folder=Path('weights-run');folder.mkdir(exist_ok=True)
        meta=dict(model=MODEL,revision=REV,format='NF4',gpu=torch.cuda.get_device_name(),torch=str(torch.__version__),transformers=transformers.__version__,prompt=PROMPT)
        if (folder/'run.json').exists() and json.loads((folder/'run.json').read_text())!=meta:raise RuntimeError('Use a fresh output directory for a different configuration.')
        (folder/'run.json').write_text(json.dumps(meta,indent=2))
        collect(path,reader,folder);run(folder)
