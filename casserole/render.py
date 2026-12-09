"""Replaceable local model adapter. No state mutation or external authority."""
import json
import re
from urllib.request import Request,build_opener,ProxyHandler,HTTPRedirectHandler
from .nlu import terms

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

class OllamaRenderer:
    def __init__(self,model):
        if not model or len(model)>120:
            raise ValueError("local model name required")
        self.model=model
        self.opener=build_opener(ProxyHandler({}),NoRedirect())
        self.calls=0
        self.last_metrics={}
    def _request(self,prompt,schema=None):
        if len(prompt.encode("utf-8"))>1800:
            raise ValueError("renderer prompt exceeds byte budget")
        payload={"model":self.model,"prompt":prompt,"stream":False,
                 "options":{"num_ctx":1024,"num_predict":40,"temperature":0,"num_gpu":0}}
        if schema: payload["format"]=schema
        req=Request("http://127.0.0.1:11434/api/generate",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
        self.calls+=1
        self.last_metrics={}
        with self.opener.open(req,timeout=20) as response:
            raw=response.read(65537)
        if len(raw)>65536: raise ValueError("oversized renderer output")
        data=json.loads(raw)
        self.last_metrics={k:data[k] for k in ("prompt_eval_count","eval_count","total_duration","load_duration","eval_duration") if k in data}
        return data["response"]
    def choose(self,act,text,variants):
        """Bounded selection of host-authored equivalent expressions."""
        ids=[str(i) for i in range(len(variants))]
        prompt="Choose the most natural response. Return choice only.\nAct: "+act+"\nVisitor: "+text[:280]+"\n"+ "\n".join(i+": "+v for i,v in zip(ids,variants))
        schema={"type":"object","properties":{"choice":{"type":"string","enum":ids}},"required":["choice"],"additionalProperties":False}
        data=json.loads(self._request(prompt,schema))
        if not isinstance(data,dict) or set(data)!={"choice"} or data["choice"] not in ids: raise ValueError("invalid selection")
        return int(data["choice"])
    def original(self,text,topic,history):
        # No unverified factual answers. Only constrained conversational questions.
        prompt="Write one short question asking for clarification or evidence. Do not answer or assert facts.\nTopic: "+topic[:100]+"\nVisitor: "+text[:280]+"\nQuestion:"
        raw=self._request(prompt)
        line=" ".join(raw.strip().split())
        if not valid_question(line,topic): raise ValueError("unverified original utterance")
        return line

def valid_question(line,topic):
    # Restrict syntax to non-presuppositional clarification forms, not just
    # punctuation. World assertions, role transcripts and autobiography fail.
    if not 12<=len(line)<=140 or line.count("?")!=1 or not line.endswith("?"): return False
    if re.search(r'["“”{}\[\]<>:;!.]|\b(?:remember|recall|promise|saw|met|my|our|system|assistant|language model|password|secret)\b',line,re.I): return False
    if not re.match(r"^(?:What do you mean by|What makes you think about|What interests you about|What would count as evidence for|Could you explain)\b",line,re.I): return False
    return bool(set(terms(line))&set(terms(topic)))
