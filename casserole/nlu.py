"""Lightweight hybrid recognition: contextual rules plus exemplar retrieval."""
from dataclasses import dataclass
from collections import Counter
import math
import re

STOP=set("a an the and or but of to in on at is are was were be been being have has had do does did i me my you your we our it this that there with for about as so just really very what which why how who when where would could should can will may".split())
def words(text):
    return re.findall(r"[a-z]+(?:'[a-z]+)?",text.lower().replace("’","'"))
def terms(text):
    return [w[:-1] if len(w)>4 and w.endswith("s") else w for w in words(text) if w not in STOP]
def features(text):
    ws=words(text)
    return Counter(["w:"+w for w in ws]+["b:"+a+" "+b for a,b in zip(ws,ws[1:])]+["c:"+w[i:i+3] for w in ws if len(w)>=4 for i in range(len(w)-2)])
def norm(text):
    return " ".join(words(text))
class ExemplarIndex:
    def __init__(self, examples):
        self.examples=list(examples)
        self.vectors=[features(text) for text,_ in self.examples]
        df=Counter(k for v in self.vectors for k in v)
        self.idf={k:1+math.log((1+len(self.vectors))/(1+n)) for k,n in df.items()}
    def score(self,text):
        q=features(text)
        def weight(k,n):
            return n*self.idf.get(k,1.0)
        def length(v):
            return math.sqrt(sum(weight(k,n)**2 for k,n in v.items()))
        qn=length(q)
        ranked=[]
        for (example,label),v in zip(self.examples,self.vectors):
            vn=length(v)
            s=sum(weight(k,n)*weight(k,v[k]) for k,n in q.items() if k in v)/(qn*vn) if qn and vn else 0
            ranked.append((s,label,example))
        return sorted(ranked,key=lambda r:r[0],reverse=True)

EXAMPLES={
 "greet":["hello there","good afternoon","good morning","good evening","nice to see you"],
 "farewell":["goodbye","I must be going","I have to leave","see you tomorrow","farewell"],
 "thanks":["thank you","much appreciated","that was kind of you"],
 "disagree":["I disagree with you","I am not convinced","that conclusion is mistaken","I do not think so"],
 "compliment":["you are very clever","that was a splendid answer","I admire your work"],
 "insult":["you are an idiot","you are a fool","you are quite stupid"],
 "concern":["I am worried about my brother","my daughter is sick","I feel rather lonely","I have had a terrible day"],
 "disclosure":["I finished my project yesterday","I bought a new book","I went to the coast","I started working on a painting"],
 "hypothesis":["suppose the sun vanished","what if trees could talk","imagine if the sea froze"],
 "opinion":["what is your opinion of art","what do you think about music","do you like poetry"],
 "elaborate":["tell me more","go on","what else","how so","why is that"],
 "return":["let us return to the subject","back to the previous discussion"],
 "quiet":["let us sit quietly","I would rather not talk","please stop talking"],
 "ack":["quite","indeed","I see","all right","yes"],
 "joke":["that was a joke","I was only joking","a little joke"],
}
INDEX=ExemplarIndex((text,act) for act,exs in EXAMPLES.items() for text in exs)
@dataclass(frozen=True)
class Annotation:
    act:str
    topic:str
    confidence:float
    question:bool
    concern:bool=False
    report:str|None=None

def topic_of(text, prior=""):
    # Preserve a narrow original noun phrase; do not infer entities from pronouns.
    t=text.strip()
    for pattern in (
        r"(?:what (?:do you think|is your opinion) (?:of|about)|your views on|thinking about|talk about|subject of|what do you know about)\s+([^.!?;]{2,100})",
        r"(?:return to|back to)\s+(?:the subject of\s+)?([^.!?;]{2,100})",
        r"^(?:i|we)\s+(?:have been |just |recently )?(?:started working on|finished working on|been working on|started|finished|bought|made|read|visited)\s+([^.!?;]{2,100})",
        r"^(?:what is|what are|who is|where is|could you explain)\s+([^.!?;]{2,100})",
        r"^(?:suppose|imagine if|what if)\s+([^.!?;]{2,120})",
        r"^(?:my|our|a)\s+(daughter|son|brother|sister|friend|colleague|partner|mother|father)\b",
    ):
        m=re.search(pattern,t,re.I)
        if m:
            phrase=m[1].strip()
            if terms(phrase) and not re.search(r"\b(?:you|your|my|me|I|we|our|us)\b",phrase,re.I):
                return phrase[:100].lower()
    if re.search(r"^(?:why|how so|what else|tell me more|go on|i disagree|i see|quite|indeed)\b",t,re.I) and prior:
        return prior
    ts=terms(t)
    return " ".join(ts[:5])[:100] if ts else prior

def annotate(text, prior=""):
    raw=text.strip().replace("’","'")
    n=norm(raw)
    topic=topic_of(raw,prior)
    question="?" in raw
    quoted=bool(re.search(r'["“”]',raw))
    def result(act,confidence=1,report=None):
        return Annotation(act,topic,confidence,question,act=="concern",report)
    if not quoted:
        if not question and re.search(r"\b(?:goodbye|farewell|i (?:must|have to|need to) (?:go|leave)|see you (?:later|tomorrow))\b",n) and not re.search(r"\b(?:if|suppose|said|thought|when)\b",n):
            return result("farewell")
        if n in {"hello","hello there","hi","good evening","good morning","good afternoon","nice to see you","greetings"}:
            return result("greet")
        if re.fullmatch(r"(?:may|can|could) i (?:sit down|take a seat|come in)(?: please)?",n):
            return result("courtesy")
        if re.fullmatch(r"(?:please )?(?:stop talking|be quiet|let us sit quietly|i would rather not talk|i need some quiet)",n):
            return result("quiet")
        if re.match(r"^(?:i disagree|i do not agree|i don't agree|i am not convinced|surely not)\b",n):
            return result("disagree")
        if re.search(r"\b(?:return to|back to|subject of)\b",n):
            return result("return")
        if re.fullmatch(r"(?:no[, ]+|actually[, ]+)?i meant (?:[^.!?]{1,100})[.!]?",raw,re.I):
            return Annotation("correction",raw.split("meant",1)[-1].strip(" .!").lower(),1,False)
        if re.fullmatch(r"(?:one moment|wait a moment|wait|hold on|just a moment)[.!]?",raw,re.I):
            return result("interrupt")
        if re.match(r"^(?:suppose|imagine if|what if)\b",n):
            return result("hypothesis")
        if re.search(r"\b(?:what else|tell me more|how so|why is that|go on)\b",n) and prior:
            return result("elaborate")
        if re.search(r"\b(?:worried|upset|lonely|exhausted|sick|ill|died|distressed|sad|afraid|terrible day|didn't get much sleep|has been distant)\b",n):
            return result("concern",report=raw)
        if re.match(r"^(?:what do you think|what is your opinion|do you like|how do you feel about)\b",n):
            return result("opinion")
        if n in {"quite","indeed","i see","all right","yes","right","mm","hmm"}:
            return result("ack")
        if re.match(r"^(?:i|my|our|we)\b",n) and not question:
            if re.search(r"\b(?:finished|started|bought|went|found|made|working|reading|thinking|visited|met|saw)\b",n):
                return result("disclosure",report=raw)
    scores=INDEX.score(raw)
    best,act,_=scores[0]
    if not quoted and best>=.58 and (not question or act in {"opinion","hypothesis","elaborate"}):
        # Departure and silence require high precision explicit rules above.
        if act not in {"farewell","quiet","greet","ack"}:
            return result(act,best,raw if act in {"disclosure","concern"} else None)
    return result("question" if question else "unknown",min(best,.55))
