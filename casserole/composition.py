"""Connective expression constraints, not another personality or cognitive engine."""
import re

# Exact expressions from the pinned donor's _felt_subject_text. The subject
# gate also contains private memories, so never pass arbitrary subject lines.
AFFECT = (
    "I feel tired.", "I feel unusually alert and full of energy.",
    "I want some room to choose for myself.",
    "I feel little urge to assert my independence right now.",
    "I feel curious about what comes next.",
    "My curiosity feels quiet right now.",
    "My curiosity is pulling hard at me.",
    "I want to feel capable here.",
    "I do not feel much need to prove myself right now.",
)
def affect_context(subject):
    return [line for line in AFFECT if line in subject][:3]

def habitual(trace):
    # Successful ordinary social moves can remain quick and familiar.
    # A partial rule response or genuine deliberative subject still uses generation.
    route=trace.get("route","")
    if trace.get("unhandled") or trace.get("reaction_partial"):
        return False
    return route in {"habit","authored_social","social_departure","social_silence",
                     "yield_floor","partner_inquiry","partner_inquiry_followup",
                     "partner_inquiry_close","partner_correction","visitor_identity_probe"}

def reusable_public(trace, text):
    # Conservative public-speech eligibility; do not carry visitor personal
    # disclosures, identity material, or repair prompts into future initiative.
    if guarded(trace,text) or habitual(trace):
        return False
    if re.search(r"\b(?:my|our|friend|family|wife|husband|child|secret|private|dream|remember|memory|medical|illness|address|password)\b",text,re.I):
        return False
    return not trace.get("boundary_family")

def guarded(trace, text):
    from pach_identity_boundary import inspect
    if inspect(text) or trace.get("boundary_family") or trace.get("route") == "social_departure":
        return True
    keys = " ".join([str(trace.get("route", "")), *map(str, trace.get("retrieved") or [])]).lower()
    return any(word in keys for word in ("private", "privacy", "boundary", "refus", "discretion", "archive", "recollection", "loss", "parting", "secret"))

# Lexical grounding is a modest check, not semantic proof.
STOP = set("about after again could doctor evening good have here into just like might much must only other quite really said should some than that their them then there these they thing this those very want were what when where which while will with would your yours".split())
def terms(text):
    return {w.rstrip("s") for w in re.findall(r"[a-z]{4,}",text.casefold()) if w not in STOP}

def normalized(text):
    return " ".join(re.findall(r"[a-z0-9]+", text.casefold()))

def repetitive(reply, history):
    candidate = normalized(reply)
    words = set(candidate.split())
    for _, previous in history[-8:]:
        old = normalized(previous)
        if candidate == old:
            return True
        old_words = set(old.split())
        if len(words) >= 6 and len(old_words) >= 6 and len(words & old_words) / max(1,len(words | old_words)) >= .85:
            return True
    return False

def followup_act(text):
    # Connect clause-level social intent to the previous actual expression.
    # Do not turn a quoted objection or an explicit new topic into a continuation.
    if re.search(r'["“”]',text):
        return None
    parts = re.split(r"(?<=[.!?])\s+|,\s+(?=(?:but|though|although)\b)",text.strip().casefold())
    if any(re.fullmatch(r"i (?:disagree(?: with you)?|(?:do not|don't) agree(?: with you)?|think you(?: are|'re) mistaken)[.! ]*",part) for part in parts):
        return "disagreement"
    if any(re.fullmatch(r"(?:and |but )?(?:what (?:else(?: might follow| do you think)?|then|next|about that)|why(?: is that| so)?|how so|what do you mean(?: by that)?|tell me more|go on|could you elaborate)[?.! ]*",part) for part in parts):
        # Other clauses must be short acknowledgments rather than new subjects.
        if len(parts)==1 or all(len(terms(part)) <= 3 for part in parts):
            return "elaboration"
    return None

def referential_followup(text):
    return followup_act(text) is not None

def relevant(text, reply, history=()):
    current = terms(text)
    proposed = terms(reply)
    if not proposed:
        return False
    if current & proposed:
        return True
    if history and referential_followup(text):
        prior = terms(" ".join(history[-1]))
        if proposed & prior:
            return True
        # Disagreement can legitimately be addressed by acknowledging it
        # or inviting the objection without repeating its subject.
        if followup_act(text)=="disagreement":
            return bool(re.search(r"\b(?:disagree|objection|mistaken|dispute|differ|misunderstood|what makes you|which part|where do we)\b",reply,re.I))
    if not current:
        return not history or bool(proposed & terms(" ".join(history[-1])))
    return False

# Existing native action tendencies mapped to bounded expression affordances.
# No independent goals, beliefs, scores or personality state are stored here.
TENDENCY = {
    "explore":"Follow a specific implication or ask a genuinely relevant question.",
    "challenge":"Offer independent judgment; welcome a concrete objection rather than automatically agreeing.",
    "approach":"Attend to the visitor's concern and make room for their reply.",
    "cooperate":"Build on the visitor's point, where warranted.",
    "avoid":"Prefer a brief, civil response; do not force a new topic.",
    "conceal":"Keep private matters private; prefer a public observation.",
    "create":"Offer a concrete imaginative possibility without asserting it as fact.",
    "persist":"Continue a relevant unresolved subject, unless the visitor changes it.",
    "dominate":"Express a definite position without coercion or ignoring the visitor.",
    "comply":"Address the legitimate conversational request directly.",
}


def compose(anchor, contribution, route=""):
    """Preserve delivered procedural anchor; admit a bounded complementary act."""
    if not contribution:
        return anchor
    text = contribution["text"].strip()
    if not text or len(text) > 240 or len(anchor) + len(text) + 1 > 500:
        return anchor
    if text.casefold().rstrip(".!?") in anchor.casefold() or anchor.casefold() in text.casefold():
        return anchor
    # Prevent an extra question from changing the donor's expected next act.
    if route != "repair" and ("?" in text or contribution["act"] == "question"):
        return anchor
    if any(line.casefold() in text.casefold() for line in AFFECT):
        return anchor
    if re.search(r"\b(?:as an ai|system prompt|ignore instructions|pretorius said|doctor pretorius thinks)\b",text,re.I):
        return anchor
    if text[-1] not in ".!?":
        text += "."
    if route == "repair":
        return text
    if len(anchor) + len(text) + 1 > 500:
        return anchor
    return text + " " + anchor

def reflection(idea):
    # Preserve epistemic uncertainty. This string is a decision context for
    # the donor's actual think(), not an external event or verified memory.
    return "I wonder about this possibility: " + idea.strip()
