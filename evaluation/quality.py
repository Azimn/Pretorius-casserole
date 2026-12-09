"""Mechanical conversational defect checks. Passing does not certify human likeness."""
import re
from casserole.composition import repetitive, normalized, relevant

def inspect_visit(rows):
    history=[]
    defects=[]
    for index,row in enumerate(rows,1):
        reply=row["reply"]
        text=row["input"]
        if repetitive(reply,history):
            defects.append({"turn":index,"kind":"repeated_utterance"})
        if row["selection"]=="collaborative" and not relevant(text,reply,history):
            defects.append({"turn":index,"kind":"unanchored_contribution"})
        if re.search(r"\b(?:must go|have to leave|goodbye|farewell)\b",text,re.I):
            if re.search(r"\b(?:come in|sit down|welcome)\b",reply,re.I):
                defects.append({"turn":index,"kind":"departure_treated_as_arrival"})
        if re.search(r"\b(?:lost the thread|cross purposes|haven't quite followed|put the difficulty|which part do you want my opinion on|what is it you want to find out)\b",reply,re.I):
            defects.append({"turn":index,"kind":"generic_repair"})
        history.append((text,reply))
    critical=[d for d in defects if d["kind"]!="generic_repair"]
    return {"defects":defects,"critical_defects":len(critical),
            "generic_repairs":sum(d["kind"]=="generic_repair" for d in defects),
            "human_likeness":"not_assessed",
            "mechanical_gate":not critical and sum(d["kind"]=="generic_repair" for d in defects)<=1}
