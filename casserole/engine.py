"""Conversation authority: perception, competitive candidates, social state, delivery decision."""
from dataclasses import dataclass,asdict
from threading import RLock
import re
from .store import Store
from .nlu import annotate,terms,norm
from .library import retrieve,BY_ID
from .render import valid_question

@dataclass(frozen=True)
class Candidate:
    id:str
    act:str
    mode:str
    variants:tuple[str,...]
    priority:float
    source:str
    refinable:bool=False

@dataclass(frozen=True)
class Output:
    text:str|None
    act:str
    mode:str
    source:str
    topic:str
    confidence:float
    turn_id:int|None
    model_attempted:bool=False
    model_error:str|None=None
    metrics:dict|None=None
    def as_dict(self): return asdict(self)

class Engine:
    def __init__(self,path=":memory:",renderer=None):
        self.store=Store(path)
        self.renderer=renderer
        self.lock=RLock()
    @staticmethod
    def _ids(c,p):
        if not all(isinstance(x,str) and 0<len(x)<=80 and re.fullmatch(r"[A-Za-z0-9_. -]+",x) for x in (c,p)):
            raise ValueError("invalid character or partner id")
    def set_fact(self,character,key,question,value,source,tick,*,host_authorized=False):
        if host_authorized is not True: raise PermissionError("only host observations may set facts")
        self._ids(character,key)
        with self.lock: self.store.fact(character,key,question,value,source,tick)
    def _candidates(self,c,p,text,a,s,history):
        result=[]
        def add(id,act,mode,variants,priority,source,refinable=False):
            result.append(Candidate(id,act,mode,tuple(variants),priority,source,refinable))
        # Hard social obligations outrank unrelated lexical matches.
        if a.act=="quiet":
            add("quiet","quiet","silence",(),100,"social:release")
        if a.act=="interrupt":
            add("interrupt","interrupt","silence",(),100,"social:floor-yield")
        if a.act=="ack" and not s.open_question:
            add("ack","ack","silence",(),95,"social:acknowledgment")
        if a.act in {"greet","courtesy","farewell","thanks"}:
            key={"courtesy":"seat","greet":"return_visit" if s.encounters>1 and s.trust>=0 else "greet"}.get(a.act,a.act)
            card=BY_ID[key]
            add(key,a.act,"direct",card.variants,100,"library:"+key)
        fact=self.store.lookup(c,text) if a.question else None
        if fact: add("world_fact","answer","direct",(fact["value"],),95,"host:"+fact["source"])
        for card,score in retrieve(text,a.act,a.topic,s.trust):
            if card.act in {"greet","courtesy","farewell","thanks"}: continue
            add(card.id,card.act,"retrieved",card.variants,50+10*score+(8 if card.topic else 0),"library:"+card.id,card.act in {"concern","disagree","disclosure","opinion","compliment","joke"})
        # Compositional public conversational moves. No new world facts.
        topic=a.topic
        if a.act=="hypothesis" and topic and re.match(r"^(?:suppose|imagine if|what if)\b",text,re.I) and not re.search(r"\b(?:i|my|me|you|your|we|our)\b",topic,re.I):
            add("hypothesis","hypothesis","retrieved",(f"Suppose {topic}. What would have to change first?",f"If {topic}, we ought to consider the consequences rather carefully."),62,"social:hypothetical",True)
        if a.act=="return" and topic:
            add("return_topic","return","retrieved",(f"Quite. Let us return to {topic}.",f"What question about {topic} remains unsettled?"),63,"social:topic-return",True)
        if a.act=="elaborate" and topic:
            add("elaboration_topic","elaborate","retrieved",(f"What would count as evidence concerning {topic}?",f"Would you draw the same conclusion about {topic} under different circumstances?"),59,"social:elaboration",True)
        if a.act=="disclosure" and topic and not re.search(r"\b(?:my|your|our|me|you)\b",topic,re.I):
            # Reuse an actual subject only in a neutral invitation, not as a claimed fact.
            add("disclosure_topic","disclosure","retrieved",(f"What interests you most about {topic}?",f"Tell me a little more about {topic}."),63,"social:interest",True)
        if a.act=="opinion" and topic and not any(x.id in {"science","imagination","music","chance","books"} for x in result):
            add("opinion_gap","opinion","retrieved",(f"What aspect of {topic} interests you?",f"What is your own view of {topic}?"),42,"social:uncertainty",True)
        if not result:
            if topic and a.act in {"question","unknown"}:
                fallback=f"Could you explain what you mean by {topic}?"
                add("open_question","clarify","original",(fallback,),30,"social:information-gap")
            else:
                add("repair","clarify","retrieved",BY_ID["repair"].variants,20,"library:repair")
        # Conversation fatigue discourages extended questioning, but does not
        # overrule a farewell, concern, or actual fact.
        if s.fatigue>=3 and a.act in {"unknown","elaborate","opinion"}:
            add("fatigue","transition","retrieved",("Perhaps we should leave that question for another time.","We seem to be going round in circles."),65,"social:topic-fatigue")
        return result
    def _rank(self,candidates,s,history):
        recent={norm(r["reply"]) for r in history[-8:] if r["reply"]}
        def score(c):
            all_repeated=bool(c.variants) and all(norm(v) in recent for v in c.variants)
            return c.priority-(18 if all_repeated else 0)-(5 if c.id in s.used[-3:] and c.priority<90 else 0)
        return max(candidates,key=score)
    def _realize(self,choice,text,a,s,history):
        if not choice.variants: return None,"silence",False,None,None
        recent={norm(r["reply"]) for r in history[-8:] if r["reply"]}
        variants=[v for v in choice.variants if norm(v) not in recent] or list(choice.variants)
        # Vary deterministically and keep fallback fully authored.
        fallback=variants[0]
        attempted=False
        error=None
        mode=choice.mode if choice.mode!="original" else "retrieved"
        if self.renderer and (choice.refinable and len(variants)>1 or choice.mode=="original"):
            attempted=True
            try:
                if choice.mode=="original":
                    line=self.renderer.original(text,a.topic,history[-2:])
                    if not valid_question(line,a.topic) or norm(line) in recent: raise ValueError("unvalidated or repeated original question")
                    return line,"original",True,None,dict(self.renderer.last_metrics)
                index=self.renderer.choose(choice.act,text,variants)
                if type(index) is not int or not 0<=index<len(variants): raise ValueError("invalid variant index")
                return variants[index],"refined",True,None,dict(self.renderer.last_metrics)
            except (OSError,ValueError,TypeError,KeyError,AttributeError) as exc:
                error=type(exc).__name__
        return fallback,mode,attempted,error,dict(getattr(self.renderer,"last_metrics",{})) if attempted else None
    def step(self,character,partner,text,tick):
        self._ids(character,partner)
        if type(tick) is not int or tick<0 or not isinstance(text,str) or not 1<=len(text.strip())<=600: raise ValueError("invalid turn")
        text=text.strip()
        with self.lock:
            self.store.db.execute("BEGIN IMMEDIATE")
            try:
                s=self.store.social(character,partner)
                if tick<s.last_tick: raise ValueError("nonmonotonic tick")
                history=self.store.history(character,partner)
                a=annotate(text,s.topic)
                if not s.active and a.act!="farewell":
                    s.active=True
                    s.encounters+=1
                    s.quiet=False
                    s.fatigue=0
                if s.quiet and a.act not in {"quiet","interrupt","ack","farewell"}: s.quiet=False
                candidates=self._candidates(character,partner,text,a,s,history)
                choice=self._rank(candidates,s,history)
                reply,mode,attempt,error,metrics=self._realize(choice,text,a,s,history)
                # Only the selected act changes interaction state. Reports are
                # stored as visitor inputs; never promoted into host facts.
                if a.act in {"thanks","compliment"}: s.trust=min(3,s.trust+1)
                if a.act=="insult":
                    s.irritation=min(3,s.irritation+1)
                    s.trust=max(-3,s.trust-1)
                elif a.act!="ack": s.irritation=max(0,s.irritation-1)
                if a.act=="farewell": s.active=False; s.quiet=True
                elif a.act in {"quiet","interrupt"}: s.quiet=True
                if a.act=="correction":
                    # Replace a misidentified topic, never a world fact.
                    s.pending_topic=a.topic
                    s.pending_turn=tick
                if a.act not in {"greet","farewell","courtesy","thanks","quiet","interrupt","ack","disagree"} and a.topic:
                    s.fatigue=s.fatigue+1 if a.topic==s.topic else 0
                    s.topic=a.topic
                if a.act in {"disclosure","hypothesis","opinion"} and a.topic and not a.concern:
                    s.pending_topic=a.topic
                    s.pending_turn=tick
                if choice.act=="transition": s.pending_topic=""; s.fatigue=0
                s.open_question=bool(reply and reply.endswith("?"))
                s.last_tick=tick
                s.idle_spoken=False
                s.used=(s.used+[choice.id])[-12:]
                rid=self.store.record(character,partner,tick,text,reply,choice.act,mode,choice.source,a.topic)
                self.store.save(character,partner,s)
                self.store.db.execute("COMMIT")
                return Output(reply,choice.act,mode,choice.source,a.topic,a.confidence,rid,attempt,error,metrics)
            except BaseException:
                self.store.db.execute("ROLLBACK")
                raise
    def poll(self,character,partner,tick,*,present=True,typing=False):
        self._ids(character,partner)
        if type(tick) is not int or tick<0: raise ValueError("invalid tick")
        with self.lock:
            self.store.db.execute("BEGIN IMMEDIATE")
            try:
                s=self.store.social(character,partner)
                if tick<s.last_tick: raise ValueError("nonmonotonic tick")
                if not present or typing or not s.active or s.quiet or s.idle_spoken or tick-s.last_tick<(90 if s.open_question else 45):
                    self.store.db.execute("COMMIT")
                    return None
                topic=s.pending_topic
                history=self.store.history(character,partner)
                # Host-clock idle opportunity, not fabricated dialogue or memory.
                if s.irritation>=2:
                    line="I think we have said enough for now."
                    act="farewell";s.active=False;s.quiet=True
                elif topic and not re.search(r"\b(?:my|our|your|friend|family|sick|ill|daughter|son|brother|sister)\b",topic,re.I):
                    line=f"We spoke about {topic} earlier. Is there anything you would add?"
                    act="initiative"
                else:
                    line="There is a question I rather enjoy: what makes a convincing piece of evidence?"
                    act="initiative"
                if any(norm(line)==norm(r["reply"]) for r in history if r["reply"]):
                    self.store.db.execute("COMMIT")
                    return None
                s.idle_spoken=True
                s.last_tick=tick
                s.open_question=line.endswith("?")
                rid=self.store.record(character,partner,tick,None,line,act,"retrieved","social:idle",topic)
                self.store.save(character,partner,s)
                self.store.db.execute("COMMIT")
                return Output(line,act,"retrieved","social:idle",topic,1,rid)
            except BaseException:
                self.store.db.execute("ROLLBACK")
                raise
    def close(self):
        with self.lock: self.store.close()
