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
        from pach_live_conversation import LiveConversation
        self.live = LiveConversation(self.visit)
        self._pending_live = None
    def propose(self, text, now=None):
        from time import monotonic
        from pach_commons import turn_signal
        from pach_habits import clauses, _COURTESY
        from pach_identity_boundary import inspect
        import re
        live = deepcopy(self.live)
        trial = live.visit
        now = monotonic() if now is None else now
        # Explicit compound farewell must win over an ambiguous greeting.
        departure = False
        if self.visit.history and not inspect(text) and "?" not in text:
            parts = clauses(text)
            departure = any(turn_signal(re.sub(r"\s+for now(?=[.!]?$)","",part,flags=re.I))=="depart"
                            for part in parts)
            departure = departure and not re.search(r'["“”]|\b(?:if|suppose|said|quoted)\b',text,re.I)
        event = live.receive("Good night." if departure else text,now)
        reply = event.speech or ""
        trace = dict(event.trace)
        if departure:
            if re.search(r"\b(?:come in|sit down|welcome)\b",reply,re.I):
                reply = _COURTESY["parting"][0]
            trial.history[-1]=(text,reply)
            trace["route"]="social_departure"
        self._pending_live = live
        return trial, reply, trace
    def propose_idle(self, now):
        live = deepcopy(self.live)
        event = live.poll(now)
        if event is None:
            # Advancing an idle pacing stage without speech is not an utterance.
            self.live = live
            self.visit = live.visit
            return None
        self._pending_live = live
        return live.visit, event.speech, dict(event.trace)
    def revise_idle(self, trial, original, actual):
        # A native-selected prior public exchange replaces an UNSPOKEN
        # gambit. Undo the proposed unrelated topic/gambit bookkeeping.
        from pach_commons import spoken_question
        if actual==original:
            return trial
        live=deepcopy(self.live)
        live.idle_stage=1
        live.idle_spoken=True
        live._now=self._pending_live._now
        live.visit.history.append(("",actual))
        live.last_speech=actual
        live.spoken_question=spoken_question(actual)
        live.open_question=live.spoken_question is not None
        self._pending_live=live
        return live.visit
    def snapshot(self):
        # Operational dialogue projection, not a second autobiographical store.
        live=self.live
        partner=live.partner
        discretion=partner.discretion
        return {"version":1,"active":live.active,"quiet":live.quiet,
                "idle_stage":live.idle_stage,"probes":live.probes,
                "interrupt_allowed":live.interrupt_allowed,
                "partner":{"encounters":partner.encounters,"claim":partner.claim,
                           "clues":sorted(partner.clues),"questions_asked":partner.questions_asked,
                           "seen_claim_this_visit":partner.seen_claim_this_visit,
                           "last_text":partner.last_text,"repeats":partner.repeats},
                "discretion":{"value":discretion.value,"earned":sorted(discretion.earned),
                              "closed":sorted(discretion.closed),"active":discretion.active,
                              "openings":dict(discretion.openings),"reasons":sorted(discretion.reasons)},
                "gambits_used":sorted(live.visit._gambits_used),
                "declined":sorted(live.visit._declined),
                "friction":live.visit.friction}
    def restore(self, history, snapshot):
        from time import monotonic
        from pach_commons import spoken_question
        self.visit.history=history
        live=self.live
        if snapshot:
            if snapshot.get("version")!=1:
                raise ValueError("Unknown social checkpoint")
            for key in ("active","quiet","idle_stage","probes","interrupt_allowed"):
                setattr(live,key,snapshot[key])
            for key in ("encounters","claim","questions_asked","seen_claim_this_visit","last_text","repeats"):
                setattr(live.partner,key,snapshot["partner"][key])
            live.partner.clues=set(snapshot["partner"]["clues"])
            for key in ("value","active","openings"):
                setattr(live.partner.discretion,key,snapshot["discretion"][key])
            for key in ("earned","closed","reasons"):
                setattr(live.partner.discretion,key,set(snapshot["discretion"][key]))
            self.visit._gambits_used.update(snapshot["gambits_used"])
            self.visit._declined.update(snapshot["declined"])
            self.visit.friction=snapshot["friction"]
        elif history:
            live.active=True
        # Monotonic wall-clock values never cross process restarts.
        live.last_activity=monotonic() if live.active else None
        live.last_speech=next((a for _,a in reversed(history) if a),None)
        live.spoken_question=spoken_question(live.last_speech) if live.active and not live.quiet else None
        live.open_question=live.spoken_question is not None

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
        pending=getattr(self,"_pending_live",None)
        if pending is not None:
            from pach_commons import spoken_question
            if pending.visit is not trial:
                raise RuntimeError("Social trial does not match delivered visit")
            if actual:
                pending.last_speech=actual
                pending.spoken_question=spoken_question(actual) if pending.active and not pending.quiet else None
                pending.open_question=pending.spoken_question is not None
            self.live=pending
            self._pending_live=None
