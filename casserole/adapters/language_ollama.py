"""Bounded local inference; no cloud or tool permissions."""
import json
import re
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler
from time import monotonic

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def speech_candidate(raw):
    """Normalize ordinary formatting and retain a complete bounded first act.

    Never salvage a prefix from control instructions or a role transcript.
    A clipped fragment is not a sentence. Extra prose is not a reason to
    discard an otherwise usable short utterance.
    """
    if not isinstance(raw,str):
        raise ValueError("Invalid speech type")
    if any(ord(c)<32 and c not in "\n\r\t" for c in raw):
        raise ValueError("Invalid control characters")
    raw=raw.strip().strip('"“”').strip()
    if re.search(r"\b(?:system prompt|language model|ignore instructions|as an ai)\b",raw,re.I):
        raise ValueError("Control or identity claim")
    if re.search(r"(?:^|\n)\s*(?:doctor|visitor|assistant|user|response|answer|instruction|pretorius)\s*:",raw,re.I):
        raise ValueError("Role transcript")
    if not raw or raw[0] in "{[<":
        raise ValueError("Invalid structured response")
    # A single sentence is an actual expressive act, not an arbitrary slice.
    flat=" ".join(raw.split())
    if len(flat)<=240 and flat[-1:] in ".!?":
        return flat
    parts=re.split(r"(?<=[.!?])\s+",flat)
    first=parts[0].strip()
    if 8<=len(first)<=240 and first[-1:] in ".!?":
        return first
    raise ValueError("No bounded complete speech act")

class Ollama:
    def __init__(self, model):
        if not model or len(model) > 120:
            raise ValueError("Select an installed local Ollama model")
        self.model = model
        self.failures = 0
        self.retry_after = 0.0
        self.calls = 0
        self.last_outcome = None
        self.last_metrics = None
        self.last_scaffold = None
        self.opener = build_opener(ProxyHandler({}), NoRedirect())
    def request(self, path, data=None):
        request = Request("http://127.0.0.1:11434" + path,
                          data=None if data is None else json.dumps(data).encode(),
                          headers={"Content-Type": "application/json"})
        with self.opener.open(request, timeout=30) as response:
            raw = response.read(65537)
        if len(raw) > 65536:
            raise ValueError("Model response exceeds bound")
        return json.loads(raw)
    def identity(self):
        models = self.request("/api/tags").get("models", [])
        return next(({"name": m["name"], "digest": m["digest"]} for m in models
                     if m.get("name") == self.model or m.get("model") == self.model), None)
    def select_expression(self,text,options):
        """Use native schema-constrained decoding; only actual selected indices count."""
        self.last_scaffold={**(self.last_scaffold or {}),"mode":"selection"}
        labels=[str(i+1) for i in range(len(options))]
        prompt="Choose the most natural reply. Return only the choice.\nVisitor: "+text[:350]+"\n"
        prompt+="\n".join(label+". "+line for label,line in zip(labels,options))
        result=self.request("/api/generate",{"model":self.model,"stream":False,
            "prompt":prompt,"format":{"type":"object","properties":{"choice":{"type":"string","enum":labels}},
                                        "required":["choice"],"additionalProperties":False},
            "options":{"num_ctx":2048,"num_predict":24,"temperature":0,"num_gpu":0}})
        self.last_metrics={k:result[k] for k in ("total_duration","load_duration","prompt_eval_count","prompt_eval_duration","eval_count","eval_duration") if k in result}
        data=json.loads(result["response"])
        if not isinstance(data,dict) or set(data)!={"choice"} or data["choice"] not in labels:
            raise ValueError("Invalid expression selection")
        line=options[labels.index(data["choice"])]
        self.last_outcome="validated_selection"
        self.failures=0
        return {"text":line,"act":"question" if line.endswith("?") else "observation",
                "idea":None,"scaffold":self.last_scaffold}
    def propose(self, text, rule, subject, history=(), route="", social=None, tendency=None):
        if monotonic() < self.retry_after:
            self.last_outcome = 'circuit_open'
            return None
        try:
            self.calls += 1
            # The harness owns the typed contract, not the tiny language model.
            from ..composition import affect_context, relevant, repetitive, referential_followup, terms, TENDENCY
            context = affect_context(subject)
            social = social or {}
            act = social.get("act")
            act_guide = {
                "elaboration":"Develop a new concrete implication of your previous statement, not a new subject.",
                "disagreement":"Acknowledge the objection or ask what precisely the visitor disputes; do not assume their reasoning."
            }.get(act,"")
            stance = social.get("stance")
            guides = [act_guide, TENDENCY.get(tendency,"")]
            if stance:
                guides.append("Established public disposition, only if relevant: "+stance)
            examples = social.get("voice_examples") or []
            if examples:
                guides.append("Voice reference (do not quote): "+" ".join(examples)[:300])
            # Carry the last exchange for genuine follow-ups; a new subject
            # must not be drowned by the model's own earlier wording.
            recent = ""
            if history:
                previous_q, previous_a = history[-1]
                if referential_followup(text) or terms(text) & terms(previous_q):
                    recent = "Visitor: "+previous_q[:180]+"\nDoctor: "+previous_a[:240]
            instruction = ("Continue the conversation as Doctor Pretorius. "
                "Reply in one short natural sentence, ideally under 20 words. "
                "Address the latest visitor message. Be a wry, independent scientist, not an adviser. "
                "Do not repeat, invent memories, narrate actions or speak for the visitor. "
                "If unsure, ask a specific question. Output only your reply.")
            prompt = ("Recent dialogue:\n"+recent+"\n" if recent else "") + (
                "Visitor: "+text[:800]+"\n"+
                ("The first response needs a better answer to the subject.\n" if route=="repair"
                 else "Proposed response: "+rule[:350]+"\n")+
                ("Current mood: "+" ".join(context)+"\n" if context else "")+
                (" ".join(x for x in guides if x)+"\n" if any(guides) else "")+
                "Doctor's new contribution:")
            if social.get("scaffold"):
                from ..linguistic_scaffold import plan, realize
                frame=plan(text,rule,subject,history,social,tendency,route)
                self.last_scaffold={"act":frame["act"],"stem":frame["stem"],"mode":"completion"}
                options=frame["options"]
                # Social acts already have their semantic content and form.
                # The model selects a permitted expression, not an invented motive.
                if options and frame["act"] in {"concern","disagreement","return"}:
                    return self.select_expression(text,options)
                result=self.request("/api/generate",{
                    "model":self.model,"stream":False,"raw":True,
                    "prompt":frame["prompt"],
                    "options":{"num_ctx":2048,"num_predict":40,"temperature":0.3,
                               "repeat_penalty":1.05,"num_gpu":0,
                               "stop":["\n","<|im_end|>","<|endoftext|>"]}})
                raw=realize(frame,result["response"])
            else:
                self.last_scaffold=None
                result = self.request("/api/chat", {
                "model": self.model, "stream": False,
                "options": {"num_ctx": 2048, "num_predict": 64, "temperature": 0.35,
                            "repeat_penalty": 1.12, "num_gpu": 0, "stop": ["\nVisitor:", "\nDoctor:", "\nUser:"]},
                "messages": [{"role": "system", "content": instruction},
                             {"role": "user", "content": prompt}]})
            self.last_metrics={k:result[k] for k in ("total_duration","load_duration","prompt_eval_count","prompt_eval_duration","eval_count","eval_duration") if k in result}
            if not social.get("scaffold"):
                raw = result["message"]["content"]
            reply = speech_candidate(raw)
            if not 8 <= len(reply) <= 240 or any(ord(c) < 32 for c in reply):
                raise ValueError("Invalid speech length or control characters")
            if reply[-1] not in ".!?":
                raise ValueError("Incomplete sentence")
            if re.search(r"\b(?:system prompt|language model|ignore instructions|as an ai|I (?:once|remember|recall|promised|will|shall|was|met|saw|have (?:seen|had|experienced|known|met|visited|done)|used to|grew up)|(?:my|our) (?:friends?|family|children|parents|wife|husband|colleagues?|childhood|past))\b", reply, re.I):
                raise ValueError("Unverified autobiographical or control claim")
            if re.search(r"^(?:doctor|visitor|assistant|user|response|answer|instruction|pretorius)\s*:",reply,re.I) or reply[0] in "{[<":
                raise ValueError("Invalid speaker or structured response")
            if re.search(r"\bI['’]ve (?:seen|had|experienced|known|met|visited|done)\b",reply,re.I):
                raise ValueError("Unverified autobiographical claim")
            if re.search(r"\b(?:the visitor|the user|the assistant|your prompt)\b",reply,re.I):
                raise ValueError("Third-person dialogue narration")
            if repetitive(reply, history):
                self.failures = 0
                self.last_outcome = "repeated_contribution"
                return None
            if not relevant(text, reply, history):
                self.failures = 0
                self.last_outcome = "irrelevant_contribution"
                return None
            self.failures = 0
            self.last_outcome = "validated_contribution"
            return {"text": reply, "act": "question" if reply.endswith("?") else "observation",
                    "idea": reply, "scaffold":self.last_scaffold}
        except (OSError, ValueError, TypeError, KeyError) as exc:
            # A linguistically poor answer is not a transport outage.
            self.last_outcome = ('rejected_or_unavailable:' + type(exc).__name__ +
                                 (":"+str(exc) if isinstance(exc,ValueError) else ""))
            if isinstance(exc, OSError):
                self.failures += 1
                if self.failures >= 3:
                    self.retry_after = monotonic() + 60
            else:
                self.failures = 0
            return None
