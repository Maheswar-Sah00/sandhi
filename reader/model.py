"""Pinned NF4 open-weight runtime for a Colab T4."""
import os
from . import MODEL, REV, MAX_TOKENS


class Patram:
    def __init__(self):
        import torch
        import transformers
        from transformers import AutoProcessor, AutoModelForImageTextToText, BitsAndBytesConfig
        if not torch.cuda.is_available():
            raise RuntimeError("Choose a GPU runtime and enable model access.")
        self.dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        opt = dict(token=os.getenv("HF_TOKEN") or True, revision=REV, trust_remote_code=True)
        self.processor = AutoProcessor.from_pretrained(MODEL, **opt)
        config = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=self.dtype, bnb_4bit_use_double_quant=True,
            llm_int8_skip_modules=["vision_tower", "lm_head", "projector"])
        self.model = AutoModelForImageTextToText.from_pretrained(MODEL, **opt,
            torch_dtype=self.dtype, device_map={"": 0}, quantization_config=config).eval()
        self.runtime = dict(gpu=torch.cuda.get_device_name(), torch=str(torch.__version__),
            transformers=transformers.__version__, precision=str(self.dtype), quantization="nf4")
        print(MODEL, REV, self.runtime, flush=True)

    def __call__(self, image, prompt):
        import torch
        messages = [{"role":"user","content":[{"type":"image"},{"type":"text","text":prompt}]}]
        templated = self.processor.tokenizer.apply_chat_template(messages, tokenize=False,
            add_generation_prompt=True)
        batch = self.processor(text=templated, images=[image], return_tensors="pt").to(self.model.device)
        with torch.inference_mode():
            out = self.model.generate(**batch, max_new_tokens=MAX_TOKENS, do_sample=False,
                use_cache=True, return_dict_in_generate=True, output_scores=True)
            answer = out.sequences[:,batch["input_ids"].shape[1]:]
            decoded = self.processor.post_process_image_text_to_text(answer)[0].strip()
            scores = getattr(out, "scores", None)
            logps = []
            if scores and len(scores) == answer.shape[1]:
                # Collapse each step immediately instead of stacking vocabulary logits.
                chosen = [torch.log_softmax(step[0].float(), dim=-1).gather(0, token.view(1))[0]
                          for step,token in zip(scores,answer[0])]
                logps = torch.stack(chosen).cpu().tolist()
            return decoded, logps
