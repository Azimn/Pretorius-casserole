"""Real local-turn integration, using donor-owned speech receipts.

This is an unqualified construction candidate. No direct brain writes,
invented internal admission or successful unsupported operations.
"""
from pathlib import Path
import sqlite3
from threading import RLock
from .adapters.dialogue_2015 import Dialogue
from .adapters.language_ollama import Ollama

class Service:
    def __init__(self, state, donors, visitor="Visitor", model=None, create=False):
        self.state = Path(state)
        self.brain = self.state / "brain"
        self.visitor = visitor
        if not self.brain.exists() and not create:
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
        self.dialogue = Dialogue(Path(donors) / "dialogue", visitor)
        self.model = Ollama(model) if model else None
        self.quiet = False
        self.closed = False
    def turn(self, text, sink):
        from doctor_lives.ipseity_local import local_turn
        from doctor_lives.speech_emission import SpeechSinkAck, digest
        text = text.strip()
        if not 1 <= len(text) <= 800:
            raise ValueError("Visitor message must contain 1 to 800 characters")
        with self.lock:
            if self.quiet:
                raise RuntimeError("Conversation is quiet; resume explicitly")
            trial, rule, trace = self.dialogue.propose(text)
            def renderer(subject):
                # Only the existing Synthetic Ipseity callback invokes selection.
                if self.model and trace.get("route") == "repair":
                    candidate = self.model.propose(text, rule, subject)
                    if candidate:
                        return candidate
                if not rule or not rule.strip():
                    raise RuntimeError("No rule speech; silence receipt seam pending")
                return rule
            def emit(reply, key):
                # A sink must actually flush or durably record the exact output.
                sink(reply)
                return SpeechSinkAck(key, "casserole-local-sink", digest(reply))
            actual = local_turn(self.brain, user_text=text, renderer=renderer, emit=emit)
            self.dialogue.delivered(trial, rule, actual, text)
            return actual
    def _port(self):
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
                    "quiet": self.quiet, "qualification": "unqualified"}
    def close(self):
        with self.lock:
            if not self.closed:
                self.lease.rollback()
                self.lease.close()
                self.closed = True
