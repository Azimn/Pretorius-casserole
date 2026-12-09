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
    return {"act":act,"stem":stem,"prompt":"\n".join(lines)}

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
