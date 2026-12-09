"""Native no-speech ingress and unsolicited expression using existing donor gates.

The service journal records intent before calling these functions. A failed
or interrupted side effect remains unknown; no automatic replay.
"""
import time

def receive_silently(state, text, event_id, visitor):
    from doctor_lives.chassis import PretoriusBrainPort
    from doctor_lives.local_turn_journal import LocalTurnJournal
    from doctor_lives.ipseity_integration import DoctorSyntheticIpseitySession
    with LocalTurnJournal(state) as lock:
        if lock.open_turn() is not None:
            raise RuntimeError("Prior native turn unresolved")
        port=PretoriusBrainPort(state)
        with DoctorSyntheticIpseitySession(state,renderer=lambda _: "",brain_port=port) as session:
            if session.pending_count():
                raise RuntimeError("Prior subject delivery unresolved")
            result=session.ingest({"channel":"user","actor":"User",
                                   "source":"casserole-silence:"+event_id,"text":text})
            port.save()
            return result

def unsolicited(state, event_id, line, sink, choose=None):
    from doctor_lives.chassis import PretoriusBrainPort
    from doctor_lives.local_turn_journal import LocalTurnJournal
    from doctor_lives.ipseity_integration import DoctorSyntheticIpseitySession
    from doctor_lives.speech_emission import SpeechEmissionJournal
    from doctor_lives.models import Experience
    key="casserole-initiative:"+event_id
    with LocalTurnJournal(state) as lock, SpeechEmissionJournal(state) as speech:
        if lock.open_turn() is not None:
            raise RuntimeError("Prior native turn unresolved")
        port=PretoriusBrainPort(state)
        brain=port.brain
        # Native deliberation before publication, with no invented visitor turn.
        decision=brain.think("voluntary")
        port.save()
        selected_line=line
        if choose is not None:
            selected_line=choose(brain,decision,line)
        def renderer(subject):
            # The proposed speech is the 2015 social act. Native affect
            # can suppress an idle offer in the service, never forge a receipt.
            return speech.prepare(key,selected_line,before_tick=brain.store.tick,
                                  before_neural_tick=brain.neural.tick)
        with DoctorSyntheticIpseitySession(state,renderer=renderer,brain_port=port) as session:
            if session.pending_count():
                raise RuntimeError("Prior subject delivery unresolved")
            session.publish_current()
            delivery=session.deliver_next(now_ms=int(time.time()*1000))
            if delivery is None or delivery.response!=selected_line:
                raise RuntimeError("Unsolicited subject delivery uncertain")
            receipt=speech.emit_once(key,sink)
            if brain.store.tick!=receipt.before_tick or brain.neural.tick!=receipt.before_neural_tick:
                raise RuntimeError("Native brain moved before confirmed output")
            event=Experience(text="I see my words appear in the conversation: “"+selected_line+"”",
                             source="local-emission:"+key,kind="confirmed_written_utterance",
                             tags=("host_attested_emission",))
            result=brain.ingest(event)
            if brain.store.meta("small-tower:world-binding-v1") is not None:
                from doctor_lives.tower_ipseity import TowerIpseity
                TowerIpseity(brain).acquisition(result["memory_id"])
            port.save()
            return decision,selected_line
