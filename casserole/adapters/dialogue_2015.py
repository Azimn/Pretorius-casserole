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
        reply, trace = trial.turn(text)
        return trial, reply, trace
    def delivered(self, trial, original, actual, text):
        # Composition retains the entire procedural anchor, including any
        # question, so its associated donor transitions remain justified.
        if actual != original and not actual.endswith(" " + original):
            raise ValueError("Delivered composition lost its procedural anchor")
        if not trial.history or trial.history[-1] != (text, original):
            raise RuntimeError("Donor proposal history does not match input and anchor")
        trial.history[-1] = (text, actual)
        self.visit = trial
