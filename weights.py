import os
MODEL='bharatgenai/Patram1.5-7B'
REV='02bef1fe7f87ee19288aacca852a7314567e3d96'
PROMPT=""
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
