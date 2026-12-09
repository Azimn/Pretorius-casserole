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
