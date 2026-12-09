import unittest
from unittest.mock import patch
from casserole.adapters.language_ollama import Ollama

class CandidateTests(unittest.TestCase):
    def test_model_failure_falls_back_and_breaks_circuit(self):
        model = Ollama("test")
        with patch.object(model, "request", side_effect=OSError("offline")):
            for _ in range(4):
                self.assertIsNone(model.propose("hello", "Hello.", ""))
        self.assertEqual(model.calls, 3)

    def test_invalid_claim_rejected(self):
        model = Ollama("test")
        with patch.object(model, "request", return_value={"message":{"content":'{"text":"I remember your visit.","act":"answer"}'}}):
            self.assertIsNone(model.propose("hello", "Hello.", ""))
