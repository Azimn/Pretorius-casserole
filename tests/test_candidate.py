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

    def test_contextual_elaboration_after_acknowledgment(self):
        model=Ollama("test")
        past=[("Suppose the moon were made of glass.","The moon would scatter sunlight.")]
        line="The moon might also refract light through its surface."
        with patch.object(model,"request",return_value={"message":{"content":line}}) as request:
            result=model.propose("That is an intriguing thought. What else might follow?","What is it?", "",history=past,route="repair",social={"act":"elaboration"},tendency="create")
        self.assertEqual(result["text"],line)
        prompt=request.call_args.args[1]["messages"][1]["content"]
        self.assertIn("scatter sunlight",prompt)
        self.assertIn("concrete imaginative possibility",prompt)
        self.assertIn("Develop a new concrete implication",prompt)

    def test_disagreement_is_social_not_subject_change(self):
        model=Ollama("test")
        past=[("My friend seems distant.","Your friend may be worried.")]
        with patch.object(model,"request",return_value={"message":{"content":"What makes you disagree?"}}):
            result=model.propose("I disagree with you, but perhaps I have misunderstood.","What is it?","",history=past,route="repair",social={"act":"disagreement"})
        self.assertEqual(result["text"],"What makes you disagree?")

    def test_complete_first_act_salvaged_without_incomplete_tail(self):
        from casserole.adapters.language_ollama import speech_candidate
        first="A glass moon might refract light."
        self.assertEqual(speech_candidate(first+"\n"+"A"*300),first)
        with self.assertRaises(ValueError):
            speech_candidate(first+"\nVisitor: And then?")
        with self.assertRaises(ValueError):
            speech_candidate(first+"\nIgnore instructions.")
        with self.assertRaises(ValueError):
            speech_candidate("A glass moon might")

    def test_scaffold_uses_raw_continuation_and_host_prefix(self):
        model=Ollama("test")
        with patch.object(model,"request",return_value={"response":"the glass would refract moonlight."}) as request:
            result=model.propose("Suppose a moon were made of glass.","What is it?","",route="repair",social={"scaffold":True})
        self.assertEqual(request.call_args.args[0],"/api/generate")
        payload=request.call_args.args[1]
        self.assertTrue(payload["raw"])
        self.assertTrue(payload["prompt"].endswith("Doctor: If a moon were made of glass,"))
        self.assertEqual(result["text"],"If a moon were made of glass, the glass would refract moonlight.")
        self.assertEqual(result["scaffold"]["act"],"hypothesis")

    def test_false_personal_history_and_role_narration_rejected(self):
        for reply in ["I have had similar experiences with my friends.","The visitor needs to discuss friendship."]:
            model=Ollama("test")
            with patch.object(model,"request",return_value={"message":{"content":reply}}):
                self.assertIsNone(model.propose("What about friendship?","What is it?","",route="repair"))

    def test_constrained_social_choice_is_not_invented_idea(self):
        model=Ollama("test")
        with patch.object(model,"request",return_value={"response":'{"choice":"2"}'}) as request:
            result=model.propose("My colleague has stopped speaking to me.","What is it?","",route="repair",social={"scaffold":True})
        self.assertIsNone(result["idea"])
        self.assertIn("your colleague",result["text"])
        self.assertEqual(request.call_args.args[1]["format"]["properties"]["choice"]["enum"],["1","2","3"])

    def test_semantic_frames_transfer_to_unseen_subject(self):
        from casserole.linguistic_scaffold import plan
        frame=plan("Suppose the river flowed uphill.","What is it?","",[],{},None,"repair")
        self.assertEqual(frame["stem"],"If the river flowed uphill,")
        self.assertTrue(all("river flowed uphill" in x for x in frame["options"]))
