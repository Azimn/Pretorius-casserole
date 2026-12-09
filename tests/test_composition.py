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
