"""Use actual donor rules and commit the exact collaborative utterance."""
from copy import deepcopy
from pathlib import Path
import sys

def create_visit(root: Path, visitor: str):
    if not (root / "pach_unified.py").is_file():
        raise RuntimeError("Pinned dialogue checkout missing; run scripts/setup.py")
    sys.path.insert(0, str(root))
    from pach import Individual
    from pach_unified import RecollectionVisit
    return RecollectionVisit(Individual(), visitor)

class Dialogue:
    def __init__(self, root, visitor):
        self.root, self.visitor = root, visitor
        self.visit = create_visit(root, visitor)
    def propose(self, text):
        trial = deepcopy(self.visit)
        from pach_commons import turn_signal
        from pach_habits import clauses, _COURTESY
        from pach_identity_boundary import inspect
        import re
        # Reuse the existing parting intent and courtesy repertoire. Normalize
        # the explicit compound farewell before greeting recognition sees it.
        # Do not convert quoted, conditional or interrogative phrases to departures.
        if self.visit.history and not inspect(text) and "?" not in text:
            parts = clauses(text)
            departure = any(turn_signal(re.sub(r"\s+for now(?=[.!]?$)","",part,flags=re.I))=="depart"
                            for part in parts)
            if departure and not re.search(r'["“”]|\b(?:if|suppose|said|quoted)\b',text,re.I):
                spoken, trace = trial.turn("Good night.")
                if trial.history and trial.history[-1][0]=="Good night.":
                    trial.history[-1]=(text,spoken)
                    if re.search(r"\b(?:come in|sit down|welcome)\b",spoken,re.I):
                        spoken = _COURTESY["parting"][0]
                        trial.history[-1]=(text,spoken)
                    return trial,spoken,{**trace,"route":"social_departure"}
        reply, trace = trial.turn(text)
        return trial, reply, trace
    def expression_context(self, text):
        from pach_character import select_cue
        from ..composition import followup_act
        act = followup_act(text)
        cue = select_cue(text)
        if cue is None and act and self.visit.history:
            cue = select_cue(" ".join(self.visit.history[-1]))
        return {"act": act, "stance": cue.stance if cue else None,
                "voice_examples": list(cue.lines[:2]) if cue else []}
    def delivered(self, trial, original, actual, text, route=""):
        # Composition retains the entire procedural anchor, including any
        # question, so its associated donor transitions remain justified.
        if route != "repair" and actual != original and not actual.endswith(" " + original):
            raise ValueError("Delivered composition lost its procedural anchor")
        if not trial.history or trial.history[-1] != (text, original):
            raise RuntimeError("Donor proposal history does not match input and anchor")
        if route == "repair" and actual != original:
            # Mirror donor replacement of a zero-call repair.
            trial.access_repairs = 0
            trial.access_focus = None
            trial.grounding_focus = trial.grounding_card = None
            trial.initiative.clear()
            trial._initiative_focus = None
            trial._quiet_available = False
            trial._used_followups.clear()
            trial.reference_focus = trial.observations = trial.dispute = trial._last_gambit = None
        trial.history[-1] = (text, actual)
        self.visit = trial
