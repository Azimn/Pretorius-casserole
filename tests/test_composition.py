import unittest
from casserole.composition import compose, affect_context, reflection
from casserole.adapters.dialogue_2015 import Dialogue
from types import SimpleNamespace
from unittest.mock import Mock

class CompositionTests(unittest.TestCase):
    def test_joint_utterance_keeps_anchor_and_state(self):
        anchor = "What brings you here?"
        candidate = {"text":"An unexpected visitor can make the evening interesting.","act":"observation","idea":"unexpected encounters"}
        actual = compose(anchor,candidate)
        self.assertEqual(actual, candidate["text"]+" "+anchor)
        dialogue = Dialogue.__new__(Dialogue)
        trial = SimpleNamespace(history=[("Hello",anchor)], pending_topic="arrival")
        dialogue.delivered(trial,anchor,actual,"Hello")
        self.assertIs(dialogue.visit,trial)
        self.assertEqual(trial.history,[("Hello",actual)])
        self.assertEqual(trial.pending_topic,"arrival")

    def test_private_projection_and_question_constraints(self):
        self.assertEqual(affect_context("I feel tired. My private memory is X."),["I feel tired."])
        self.assertEqual(compose("What brings you here?",{"text":"What time is it?","act":"question","idea":""}),"What brings you here?")
        self.assertTrue(reflection("a glass moon").startswith("I wonder about this possibility:"))

    def test_unspoken_anchor_does_not_commit(self):
        dialogue = Dialogue.__new__(Dialogue)
        trial = SimpleNamespace(history=[("Hello","Good evening.")])
        with self.assertRaises(ValueError):
            dialogue.delivered(trial,"Good evening.","Another reply.","Hello")

    def test_repair_replacement_commits_no_phantom_question(self):
        anchor = "What brought you here?"
        candidate = {"text":"A glass moon would scatter light.","act":"observation","idea":"glass moon"}
        actual = compose(anchor,candidate,"repair")
        self.assertEqual(actual,candidate["text"])
        trial = SimpleNamespace(history=[("Glass moon?",anchor)], access_repairs=2,
                                initiative=["unused"], _used_followups={"unused"})
        dialogue = Dialogue.__new__(Dialogue)
        dialogue.delivered(trial,anchor,actual,"Glass moon?","repair")
        self.assertEqual(trial.history,[("Glass moon?",actual)])
        self.assertEqual(trial.access_repairs,0)
        self.assertFalse(trial.initiative)

    def test_quality_screen_detects_repetition_and_wrong_departure(self):
        from evaluation.quality import inspect_visit
        line="The universe is a vast tapestry of chance and necessity."
        rows=[{"input":"Chance?","reply":line,"selection":"collaborative"},
              {"input":"My friend has been distant lately.","reply":line,"selection":"collaborative"},
              {"input":"I must go for now. Good evening.","reply":"Good evening. Do come in.","selection":"rules"}]
        result=inspect_visit(rows)
        self.assertFalse(result["mechanical_gate"])
        self.assertEqual(result["critical_defects"],3)
        self.assertEqual(result["human_likeness"],"not_assessed")
