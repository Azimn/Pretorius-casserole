"""Real local-turn integration, using donor-owned speech receipts.

This is an unqualified construction candidate. No direct brain writes,
invented internal admission or successful unsupported operations.
"""
from pathlib import Path
import sqlite3
from threading import RLock
from .adapters.dialogue_2015 import Dialogue
from .journal import Journal
from .adapters.language_ollama import Ollama

class Service:
    def __init__(self, state, donors, visitor="Visitor", model=None, create=False):
        self.state = Path(state)
        self.brain = self.state / "brain"
        self.visitor = visitor
        if not (self.brain / "brain.sqlite3").is_file() and not create:
            raise ValueError("No existing character; explicitly use --create")
        self.state.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.lease = sqlite3.connect(self.state / "lease.sqlite3", isolation_level=None,
                                     timeout=0.1, check_same_thread=False)
        try:
            self.lease.execute("BEGIN IMMEDIATE")
        except BaseException:
            self.lease.close()
            raise
        self.lock = RLock()
        try:
            self.dialogue = Dialogue(Path(donors) / "dialogue", visitor)
            self.journal = Journal(self.state / "integration.sqlite3")
            self.dialogue.visit.history = self.journal.history(visitor)
        except BaseException:
            self.lease.close()
            raise
        self.model = Ollama(model) if model else None
        self.quiet = False
        self.closed = False
        self.last_selection = None
        self.last_feedback = None
        self.last_cognitive_input = None
    def turn(self, text, sink, event_id=None):
        from doctor_lives.ipseity_local import local_turn
        from doctor_lives.speech_emission import SpeechSinkAck, digest
        text = text.strip()
        if not 1 <= len(text) <= 800:
            raise ValueError("Visitor message must contain 1 to 800 characters")
        with self.lock:
            if self.quiet:
                raise RuntimeError("Conversation is quiet; resume explicitly")
            from .composition import compose, guarded
            self.last_selection = None
            self.last_feedback = None
            contribution = None
            self.last_cognitive_input = self.journal.recent_feedback(self.visitor)
            social = self.dialogue.expression_context(text)
            trial, rule, trace = self.dialogue.propose(text)
            route = trace.get("route", "")
            if self.model:
                self.model.last_outcome = "not_invoked"
            event_id = self.journal.prepare(self.visitor, text, event_id)
            def renderer(subject):
                nonlocal contribution
                # The real subject callback supplies the cognitive context.
                # Ordinary turns invite a model contribution regardless of rule
                # coverage. Protected routes retain their authoritative boundary.
                if not rule or not rule.strip():
                    raise RuntimeError("No rule speech; silence receipt seam pending")
                self.last_selection = 'rules'
                if self.model and not guarded(trace, text):
                    candidate = self.model.propose(text, rule, subject,
                        history=self.dialogue.visit.history, route=route, social=social,
                        tendency=(self.last_cognitive_input or {}).get("tendency"))
                    actual = compose(rule, candidate, route)
                    if actual != rule:
                        contribution = candidate
                        self.last_selection = 'collaborative'
                        return actual
                    if candidate:
                        self.model.last_outcome = 'composition_rejected'
                return rule
            def emit(reply, key):
                # A sink must actually flush or durably record the exact output.
                self.journal.presenting(event_id, reply)
                sink(reply)
                self.journal.acknowledged(event_id)
                return SpeechSinkAck(key, "casserole-local-sink", digest(reply))
            try:
                actual = local_turn(self.brain, user_text=text, renderer=renderer, emit=emit)
                self.dialogue.delivered(trial, rule, actual, text, route)
                self.journal.committed(event_id)
            except BaseException:
                self.journal.unknown(event_id)
                raise
            # Only after the donor speech receipt is complete may a separate
            # native thought run. Do not mutate the brain inside the donor's
            # in-flight turn or misclassify imagination as lived experience.
            # This is cognitive context, not yet durable owned-idea admission.
            if contribution and contribution["idea"]:
                try:
                    from .composition import reflection
                    port = self._port()
                    result = port.brain.think("voluntary",
                        decision_text=reflection(contribution["idea"]))
                    port.save()
                    self.journal.record_feedback(event_id,result)
                    self.last_feedback = {"status": "processed",
                        "thought_id": result["id"], "policy_decision_id": result["policy_decision_id"],
                        "tendency":result["selected_action"]}
                except Exception as exc:
                    self.last_feedback = {"status": "failed", "error": type(exc).__name__}
            return actual
    def _port(self):
        if self.journal.pending():
            raise RuntimeError("Unresolved integration event; brain pulse suspended")
        from doctor_lives.chassis import PretoriusBrainPort
        from doctor_lives.local_turn_journal import LocalTurnJournal
        with LocalTurnJournal(self.brain) as journal:
            if journal.open_turn() is not None:
                raise RuntimeError("Unresolved donor turn; do not advance brain")
        return PretoriusBrainPort(self.brain)
    def pulse(self):
        with self.lock:
            port = self._port()
            result = port.heartbeat(1)
            port.save()
            return result
    def save(self):
        with self.lock:
            return self._port().save()
    def backup(self, destination):
        from .recovery import backup
        with self.lock:
            self.save()
            return backup(self.state, destination)
    def sleep(self, ticks=12):
        with self.lock:
            port = self._port()
            result = port.sleep(ticks)
            port.save()
            return result
    def status(self):
        with self.lock:
            return {"profile": "hybrid" if self.model else "offline",
                    "model_calls": self.model.calls if self.model else 0,
                    "quiet": self.quiet, "qualification": "unqualified",
                    "last_selection": self.last_selection,
                    "last_feedback": self.last_feedback,
                    "last_cognitive_input": self.last_cognitive_input,
                    "last_model_outcome": self.model.last_outcome if self.model else None,
                    "pending_events": self.journal.pending()}
    def close(self):
        with self.lock:
            if not self.closed:
                self.journal.close()
                self.lease.rollback()
                self.lease.close()
                self.closed = True
