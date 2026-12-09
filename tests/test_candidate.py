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
        with patch.object(model, "request", return_value={"message":{"content":"I remember your visit."}}):
            self.assertIsNone(model.propose("hello", "Hello.", ""))

    def test_plain_language_contribution(self):
        model = Ollama("test")
        with patch.object(model, "request", return_value={"message":{"content":"Chance often rewards a careful observer."}}) as request:
            result = model.propose("What do you think about chance?", "What do you mean?", "", route="repair")
        self.assertEqual(result["text"], "Chance often rewards a careful observer.")
        self.assertEqual(result["idea"], result["text"])
        self.assertNotIn("format", request.call_args.args[1])

    def test_unrelated_candidate_rejected(self):
        model = Ollama("test")
        with patch.object(model, "request", return_value={"message":{"content":"Flowers bloom in spring."}}):
            self.assertIsNone(model.propose("What about glass moons?", "What do you mean?", "", route="repair"))
        self.assertEqual(model.last_outcome,"irrelevant_contribution")

    def test_prior_topic_cannot_license_new_topic_reply(self):
        model = Ollama("test")
        past=[("What about chance?","Chance can be a curious thing.")]
        with patch.object(model,"request",return_value={"message":{"content":"The nature of chance is mysterious."}}):
            self.assertIsNone(model.propose("My friend has been distant lately.","What is it?", "", history=past,route="repair"))
        self.assertEqual(model.last_outcome,"irrelevant_contribution")

    def test_repeated_model_speech_rejected(self):
        model=Ollama("test")
        line="Chance is a curious thing."
        with patch.object(model,"request",return_value={"message":{"content":line}}):
            self.assertIsNone(model.propose("Tell me about chance.","What is it?","",history=[("Chance?",line)],route="repair"))
        self.assertEqual(model.last_outcome,"repeated_contribution")
