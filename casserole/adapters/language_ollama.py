"""Bounded local inference; no cloud or tool permissions."""
import json
import re
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler
from time import monotonic

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

class Ollama:
    def __init__(self, model):
        if not model or len(model) > 120:
            raise ValueError("Select an installed local Ollama model")
        self.model = model
        self.failures = 0
        self.retry_after = 0.0
        self.calls = 0
        self.last_outcome = None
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
                "Speak one short, original sentence addressing the visitor's subject. "
                "Respond to what the visitor just said, not the earlier topic. "
                "Be concrete, conversational and concise, not grand or aphoristic. "
                "For a personal concern, acknowledge it or ask a relevant question. "
                "Speak as an independent, wry, reserved scientist, not a generic helpful adviser. "
                "Do not repeat earlier speech or the proposed response, narrate actions, invent memories "
                "or speak for the visitor. Output only the sentence.")
            prompt = ("Recent dialogue:\n"+recent+"\n" if recent else "") + (
                "Visitor: "+text[:800]+"\n"+
                ("The first response needs a better answer to the subject.\n" if route=="repair"
                 else "Proposed response: "+rule[:350]+"\n")+
                ("Current mood: "+" ".join(context)+"\n" if context else "")+
                (" ".join(x for x in guides if x)+"\n" if any(guides) else "")+
                "Doctor's new contribution:")
            result = self.request("/api/chat", {
                "model": self.model, "stream": False,
                "options": {"num_ctx": 2048, "num_predict": 64, "temperature": 0.35,
                            "repeat_penalty": 1.12, "num_gpu": 0, "stop": ["\nVisitor:", "\nDoctor:", "\nUser:"]},
                "messages": [{"role": "system", "content": instruction},
                             {"role": "user", "content": prompt}]})
            raw = result["message"]["content"]
            if not isinstance(raw,str):
                raise ValueError("Invalid speech type")
            reply = raw.strip().strip('"“”').strip()
            if not 8 <= len(reply) <= 240 or any(ord(c) < 32 for c in reply):
                raise ValueError("Invalid speech length or control characters")
            if reply[-1] not in ".!?":
                raise ValueError("Incomplete sentence")
            if re.search(r"\b(?:system prompt|language model|ignore instructions|as an ai|I (?:once|remember|recall|promised|will|shall|was|met|saw|have seen))\b", reply, re.I):
                raise ValueError("Unverified autobiographical or control claim")
            if re.search(r"^(?:doctor|visitor|assistant|user|response|answer|instruction|pretorius)\s*:",reply,re.I) or reply[0] in "{[<":
                raise ValueError("Invalid speaker or structured response")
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
                    "idea": reply}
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
