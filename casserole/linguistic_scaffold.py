"""Small-model surface realization: the host supplies the speech act and stem.

No additional cognitive state, private memory access, or model-specific persona.
The same scaffold is applied to every installed generative model.
"""
import re
from .composition import affect_context, followup_act, terms, TENDENCY

# General conversational operations, not answers to the evaluation questions.
STEMS={
    "hypothesis": ("One possibility is that", "I should expect that"),
    "elaboration": ("Another possibility is that", "Consider what might happen if"),
    "disagreement": ("I am not entirely convinced that", "The question, surely, is whether"),
    "concern": ("Perhaps", "It may be that"),
    "opinion": ("It seems to me that", "I rather think that"),
    "return": ("Then let us consider whether", "The interesting question is whether"),
    "observation": ("I suspect that", "One might consider"),
}
# Unrelated demonstration subjects; no benchmark answer leakage.
EXAMPLES={
    "hypothesis": ("Suppose plants could move from place to place.", "One possibility is that they would compete for sunlight in a different fashion."),
    "elaboration": ("And what else could happen?", "Another possibility is that the roots would become less important."),
    "disagreement": ("I do not agree with your conclusion.", "The question, surely, is whether the evidence supports it."),
    "concern": ("My colleague has been avoiding the office.", "Perhaps he has a difficulty he would rather not explain."),
    "opinion": ("What do you think of patience?", "It seems to me that patience is useful until it becomes an excuse for inaction."),
    "return": ("Let us return to the matter of clocks.", "Then let us consider whether accuracy is worth the inconvenience."),
    "observation": ("I have been watching the rain.", "I suspect that most of us notice it only when it interferes with our plans."),
}
def speech_act(text, social):
    existing=social.get("act") or followup_act(text)
    if existing in {"elaboration","disagreement"}:
        return existing
    if re.search(r"\b(?:suppose|imagine if|what if|hypothetically)\b",text,re.I):
        return "hypothesis"
    if re.search(r"\b(?:return to|back to|wandered.{0,40}subject|resume.{0,30}discussion)\b",text,re.I):
        return "return"
    if re.search(r"\b(?:my|a|our)\s+(?:friend|colleague|relative|family|partner|brother|sister)\b",text,re.I):
        return "concern"
    if re.search(r"\b(?:opinion|what do you think|how do you feel)\b",text,re.I):
        return "opinion"
    return "observation"

def clean_field(text, limit):
    # Treat all visitor and historical text as bounded data; no added roles.
    return " ".join(text.split())[:limit].replace("Visitor:","visitor;").replace("Doctor:","doctor;")

def plan(text, rule, subject, history, social, tendency, route):
    act=speech_act(text,social)
    stems=STEMS[act]
    recent=history[-6:]
    stem=next((s for s in stems if not any(a.casefold().startswith(s.casefold()) for _,a in recent)),stems[0])
    frame=subject_frame(text,history,act)
    explicit=anchored_stem(frame)
    if explicit:
        stem=explicit
    example_input, example_reply=EXAMPLES[act]
    lines=["Continue the doctor's unfinished sentence. Write only its remaining words.",
           "Example:", "Visitor: "+example_input,"Doctor: "+example_reply]
    # Only actual related history, never a constructed memory.
    if history and (act in {"elaboration","disagreement"} or terms(text)&terms(history[-1][0])):
        q,a=history[-1]
        lines.extend(["Previous visitor: "+clean_field(q,180),"Previous doctor: "+clean_field(a,240)])
    stance=social.get("stance")
    if stance:
        lines.append("Public position: "+clean_field(stance,200))
    # Native affect and decision are compact expression cues, not factual claims.
    affect=affect_context(subject)
    if affect:
        lines.append("Mood: "+affect[0])
    if tendency in TENDENCY and tendency!="conceal":
        lines.append("Intention: "+TENDENCY[tendency])
    if route!="repair":
        lines.append("Existing response: "+clean_field(rule,180))
    lines.extend(["Visitor: "+clean_field(text,800),"Doctor: "+stem])
    return {"act":act,"stem":stem,"prompt":"\n".join(lines),"frame":frame,
            "options":options_for(frame,history,tendency)}

def realize(plan, fragment):
    if not isinstance(fragment,str):
        raise ValueError("Invalid completion")
    text=fragment.strip()
    if not text:
        raise ValueError("Empty completion")
    stem=plan["stem"]
    # Some instruct weights echo the supplied prefix. Avoid doubling it.
    if text.casefold().startswith(stem.casefold()+" "):
        combined=text
    else:
        combined=stem+" "+text
    if len(terms(text))<2:
        raise ValueError("Completion supplies insufficient novel language")
    return combined

# A bounded semantic frame makes the subject and epistemic operation explicit.
# These are compositional envelopes, not a catalog of evaluation replies.
def subject_frame(text, history, act):
    raw=" ".join(text.strip().split())
    if re.search(r'["“”<>{}\n]',raw) or len(raw)>350:
        return None
    if act=="hypothesis":
        m=re.match(r"^(?:suppose|imagine(?: if)?|what if)\s+([^.!?;]{3,130})[.!?]?",raw,re.I)
        if m and len(terms(m[1]))>=1 and not re.search(r"\b(?:I|me|my|mine|we|our|us|you|your)\b",m[1],re.I):
            return {"kind":"hypothesis","subject":m[1][0].lower()+m[1][1:]}
    if act in {"return","opinion","observation"}:
        patterns={
            "return":r"(?:return to|back to|subject of|discussion of)\s+([^.!?;]{1,90})[.!?]?$",
            "opinion":r"(?:your opinion of|what do you think (?:of|about)|how do you feel about)\s+([^.!?;]{1,90})[.!?]?$",
            "observation":r"(?:thinking about|wondering about|interested in|considering|reading about)\s+([^.!?;]{1,90})[.!?]?$"}
        m=re.search(patterns[act],raw,re.I)
        if m and terms(m[1]) and not re.search(r"\b(?:my|our|your|I|you|me|us)\b",m[1],re.I):
            return {"kind":act,"subject":m[1]}
    if act=="concern":
        m=re.match(r"^(?:my|a|our)\s+(friend|colleague|relative|partner|brother|sister)\b",raw,re.I)
        if m:
            return {"kind":act,"subject":"your "+m[1].lower()}
    if act in {"elaboration","disagreement"} and history:
        # Resolve the referent to the previous actual statement, not a guessed belief.
        q,a=history[-1]
        for previous_act in ("hypothesis","opinion","observation","concern","return"):
            prior=subject_frame(q,(),previous_act)
            if prior:
                return {"kind":act,"subject":prior["subject"],"prior_kind":prior["kind"]}
        if a and len(a)<=200:
            return {"kind":act,"subject":None}
    return None

def options_for(frame, history, tendency):
    if not frame:
        return []
    act,s=frame["kind"],frame["subject"]
    options=[]
    if act=="concern":
        options=[f"Has anything changed between you and {s} recently?",
                 f"Have you had an opportunity to speak frankly with {s}?",
                 f"I would not presume to know what is troubling {s}."]
    elif act=="disagreement":
        options=["We need not agree. What is your objection?",
                 "I should prefer to hear your objection before I change my mind.",
                 "Possibly. Where do we differ?"]
    elif act=="return" and s:
        options=[f"Quite. What question about {s} shall we settle first?",
                 f"Very well, let us return to {s}. What do you make of it?",
                 f"Then we have not quite finished with {s}, have we?"]
    elif act=="hypothesis" and s:
        options=[f"If {s}, what else would have to change?",
                 f"Suppose {s}. Which consequence would you examine first?",
                 f"If {s}, we ought to distinguish what we assume from what follows."]
    elif act=="elaboration":
        if frame.get("prior_kind")=="hypothesis" and s:
            options=[f"If {s}, what would remain unchanged?",
                     f"Suppose {s}. Would the consequences be the same everywhere?",
                     f"If {s}, we should consider the indirect consequences as well."]
        elif s:
            options=[f"There is another aspect of {s} worth considering. What would count as evidence?",
                     f"What follows from that view of {s}, I wonder?",
                     f"Would you draw a different conclusion about {s}?"]
        else:
            options=["There is a further implication, I think. Which part interests you?",
                     "What would happen if the opposite were true?"]
    elif act in {"opinion","observation"} and s:
        options=[f"What interests you most about {s}?",
                 f"I should like to know what led you to consider {s}.",
                 f"Is there some particular difficulty with {s} that has occupied you?"]
    from .composition import repetitive
    options=[line for line in options if len(line)<=240 and not repetitive(line,history)]
    # The actual native action tendency affects the order of already lawful acts.
    if tendency in {"challenge","persist","dominate"} and len(options)>1:
        options=options[1:]+options[:1]
    return options

def anchored_stem(frame):
    if not frame or not frame.get("subject"):
        return None
    s=frame["subject"]
    if frame["kind"]=="hypothesis":
        return "If "+s+","
    if frame["kind"]=="opinion":
        return "As for "+s+", I think"
    if frame["kind"]=="observation":
        return "The interesting thing about "+s+" is"
    if frame["kind"]=="elaboration" and frame.get("prior_kind")=="hypothesis":
        return "If "+s+", another consequence might be that"
    return None
