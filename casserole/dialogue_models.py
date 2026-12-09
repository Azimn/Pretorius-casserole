"""Optional local conversational-specialist backends.

These are not general instruction models. Use sequence likelihood to rank
already valid candidate expressions; do not demand JSON/tool instructions.
Only known architectures, no remote code, CPU, locally installed weights.
"""
from pathlib import Path
from time import perf_counter
from .render import valid_question

class DialogueRenderer:
    def __init__(self,path,architecture):
        if architecture not in {"blenderbot","dialogpt"}:
            raise ValueError("architecture must be blenderbot or dialogpt")
        path=Path(path)
        if not path.is_dir():
            raise ValueError("provide a local model directory")
        import torch
        from transformers import AutoTokenizer,AutoModelForSeq2SeqLM,AutoModelForCausalLM
        self.torch=torch
        self.architecture=architecture
        self.tokenizer=AutoTokenizer.from_pretrained(str(path),local_files_only=True,trust_remote_code=False)
        cls=AutoModelForSeq2SeqLM if architecture=="blenderbot" else AutoModelForCausalLM
        self.model=cls.from_pretrained(str(path),local_files_only=True,trust_remote_code=False).to("cpu").eval()
        self.model_path=str(path)
        self.calls=0
        self.last_metrics={}
        torch.set_num_threads(min(4,torch.get_num_threads()))
    def choose(self,act,text,variants):
        if not 1<=len(variants)<=8: raise ValueError("bounded candidates required")
        self.calls+=1
        start=perf_counter()
        scores=[]
        inputs=self.tokenizer(text,return_tensors="pt",truncation=True,max_length=96)
        with self.torch.inference_mode():
            for line in variants:
                labels=self.tokenizer(line,return_tensors="pt",truncation=True,max_length=64)["input_ids"]
                if self.architecture=="blenderbot":
                    loss=self.model(**inputs,labels=labels).loss.item()
                else:
                    prefix=self.tokenizer.encode(text,add_special_tokens=False)[-96:]+[self.tokenizer.eos_token_id]
                    continuation=self.tokenizer.encode(line,add_special_tokens=False)[:64]+[self.tokenizer.eos_token_id]
                    ids=self.torch.tensor([prefix+continuation])
                    masked=self.torch.tensor([[-100]*len(prefix)+continuation])
                    loss=self.model(input_ids=ids,labels=masked).loss.item()
                scores.append(loss)
        self.last_metrics={"scored_candidates":len(scores),"scoring_seconds":perf_counter()-start,"eval_count":0}
        return min(range(len(scores)),key=lambda i:scores[i])
    def original(self,text,topic,history):
        self.calls+=1
        start=perf_counter()
        if self.architecture=="blenderbot":
            context=" </s> ".join([r["reply"] for r in history if r.get("reply")]+[text])
            inputs=self.tokenizer(context,return_tensors="pt",truncation=True,max_length=96)
            with self.torch.inference_mode():
                out=self.model.generate(**inputs,max_new_tokens=40,do_sample=False)
            generated=out[0]
        else:
            context=[v for r in history for v in (r.get("input"),r.get("reply")) if v]+[text]
            ids=[]
            for line in context:
                ids.extend(self.tokenizer.encode(line,add_special_tokens=False)+[self.tokenizer.eos_token_id])
            inp=self.torch.tensor([ids[-192:]])
            with self.torch.inference_mode():
                out=self.model.generate(input_ids=inp,attention_mask=self.torch.ones_like(inp),max_new_tokens=40,do_sample=False,pad_token_id=self.tokenizer.eos_token_id)
            generated=out[0,inp.shape[1]:]
        line=" ".join(self.tokenizer.decode(generated,skip_special_tokens=True).split())
        self.last_metrics={"eval_count":len(generated),"generation_seconds":perf_counter()-start}
        if not valid_question(line,topic): raise ValueError("unverified original question")
        return line
