import os
import tempfile
import unittest
from pathlib import Path
from casserole.service import Service

@unittest.skipUnless(os.getenv("CASSEROLE_REAL_DONORS") == "1", "requires exact installed donor sources")
class RealDonorTests(unittest.TestCase):
    def test_offline_receipt_and_restart(self):
        with tempfile.TemporaryDirectory() as root:
            state = Path(root)
            output = []
            service = Service(state, Path(".donors"), create=True)
            try:
                reply = service.turn("Good evening.", output.append)
                self.assertEqual(output, [reply])
                self.assertTrue(reply.strip())
            finally:
                service.close()
            service = Service(state, Path(".donors"))
            try:
                self.assertEqual(service.status()["model_calls"], 0)
                self.assertTrue(service.turn("May I sit down?", output.append))
            finally:
                service.close()

    def test_live_silence_initiative_and_restart(self):
        from doctor_lives.chassis import PretoriusBrainPort
        with tempfile.TemporaryDirectory() as root:
            state=Path(root)
            output=[]
            service=Service(state,Path(".donors"),create=True)
            try:
                service.turn("Good evening.",output.append,now=0)
                service.turn("May I sit down?",output.append,now=1)
                before=len(output)
                self.assertEqual(service.turn("Quite.",output.append,now=2),"")
                self.assertEqual(len(output),before)
                self.assertEqual(service.last_selection,"silence")
                self.assertIsNone(service.poll(output.append,now=10))
                line=service.poll(output.append,now=100)
                self.assertTrue(line)
                self.assertEqual(output[-1],line)
                self.assertEqual(service.journal.history(service.visitor)[-1],("",line))
                memories=PretoriusBrainPort(state/"brain").brain.store.memories()
                self.assertTrue(any(m["source"].startswith("casserole-silence:") for m in memories))
                self.assertTrue(any(m["source"].startswith("local-emission:casserole-initiative:") for m in memories))
                self.assertFalse(any(m["source"].startswith("casserole-silence:") and m["kind"]=="confirmed_written_utterance" for m in memories))
            finally:
                service.close()
            service=Service(state,Path(".donors"))
            try:
                self.assertEqual(service.dialogue.live.idle_stage,1)
                self.assertTrue(service.dialogue.live.active)
                self.assertTrue(service.dialogue.live.visit._gambits_used)
                self.assertEqual(service.dialogue.live.partner.encounters,1)
            finally:
                service.close()
