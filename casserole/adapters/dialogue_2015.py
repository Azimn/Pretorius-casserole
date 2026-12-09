"""Use actual donor rules. Discard tentative procedural changes on non-rule speech."""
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
        if original == actual:
            self.visit = trial
        else:
            # Avoid carrying state inferred from a reply never uttered.
            # More precise input-only donor seam still needs qualification.
            history = list(self.visit.history)
            self.visit = create_visit(self.root, self.visitor)
            self.visit.history = history + [(text, actual)]
