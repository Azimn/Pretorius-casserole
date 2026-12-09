import tempfile
import unittest
from pathlib import Path
from casserole import Engine
from casserole.nlu import annotate
from casserole.render import valid_question

class FakeRenderer:
    def __init__(self,fail=False): self.calls=0; self.last_metrics={}; self.fail=fail
    def choose(self,act,text,variants):
        self.calls+=1
        if self.fail: raise OSError("offline")
        return 1
    def original(self,text,topic,history):
        self.calls+=1
        return "I remember visiting your home."

class EngineTests(unittest.TestCase):
    def test_four_modes_and_failure_truth(self):
        model=FakeRenderer()
        e=Engine(renderer=model)
        try:
            self.assertEqual(e.step("p","v","Good evening.",1).mode,"direct")
            self.assertEqual(model.calls,0)
            self.assertEqual(e.step("p","v","What do you think about imagination?",2).mode,"refined")
            self.assertEqual(model.calls,1)
            out=e.step("p","v","What is a zeppelin?",3)
            self.assertEqual(out.mode,"retrieved")
            self.assertTrue(out.model_attempted)
            self.assertTrue(out.model_error)
            self.assertNotIn("remember",out.text)
        finally:e.close()
    def test_silence_idle_presence_departure(self):
        e=Engine()
        try:
            e.step("p","v","Hello.",1)
            out=e.step("p","v","Quite.",2)
            self.assertIsNone(out.text)
            self.assertEqual(out.mode,"silence")
            self.assertIsNone(e.poll("p","v",100,present=False))
            self.assertIsNone(e.poll("p","v",100,typing=True))
            self.assertTrue(e.poll("p","v",100).text)
            self.assertIsNone(e.poll("p","v",200))
            e.step("p","v","I must go. Good evening.",201)
            self.assertIsNone(e.poll("p","v",400))
        finally:e.close()
    def test_persistent_scoped_state_and_report_not_fact(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"state.sqlite3"
            e=Engine(path)
            e.step("p","a","Hello.",1)
            e.step("p","a","I started working on a painting.",2)
            e.step("p","a","Thank you.",3)
            e.step("p","a","Goodbye.",4)
            e.close()
            e=Engine(path)
            try:
                self.assertEqual(e.store.social("p","a").trust,1)
                self.assertEqual(e.store.social("p","b").trust,0)
                self.assertEqual(e.store.social("q","a").trust,0)
                self.assertEqual(e.store.social("p","a").encounters,1)
                self.assertIsNone(e.store.lookup("p","I started working on a painting."))
                self.assertEqual(e.step("p","a","Hello.",5).source,"library:return_visit")
                self.assertIn("painting",e.poll("p","a",100).text)
                self.assertEqual(e.store.history("p","b"),[])
            finally:e.close()
    def test_host_facts_authority_and_rollback(self):
        e=Engine()
        try:
            with self.assertRaises(PermissionError):
                e.set_fact("p","door","Where is the key?","In the cabinet.","host",1)
            e.set_fact("p","door","Where is the key?","In the cabinet.","world:room",1,host_authorized=True)
            r=e.step("p","a","Where is the key?",2)
            self.assertEqual(r.text,"In the cabinet.")
            self.assertEqual(r.source,"host:world:room")
            with self.assertRaises(ValueError):e.step("p","a","Hello.",1)
            self.assertEqual(len(e.store.history("p","a")),1)
        finally:e.close()
    def test_novel_hypothesis_and_role_recovery(self):
        e=Engine(renderer=FakeRenderer(fail=True))
        try:
            r=e.step("p","a","Suppose a river flowed uphill.",1)
            self.assertIn("river flowed uphill",r.text)
            self.assertEqual(r.mode,"retrieved")
            self.assertTrue(r.model_error)
            r=e.step("p","a","I disagree with you, but perhaps I misunderstood.",2)
            self.assertEqual(r.act,"disagree")
        finally:e.close()
    def test_distinct_character_and_shared_renderer(self):
        model=FakeRenderer()
        e=Engine(renderer=model)
        try:
            for i in range(100):
                e.step("npc"+str(i),"visitor","Hello.",1)
            self.assertEqual(model.calls,0)
            e.step("npc1","visitor","What do you think about music?",2)
            e.step("npc2","visitor","What do you think about music?",2)
            self.assertEqual(model.calls,2)
            self.assertEqual(len(e.store.history("npc3","visitor")),1)
        finally:e.close()
    def test_original_validation(self):
        self.assertTrue(valid_question("Could you explain the zeppelin?","zeppelin"))
        self.assertFalse(valid_question("I remember the zeppelin?","zeppelin"))
        self.assertFalse(valid_question("Could you explain your secret zeppelin?","zeppelin"))
        self.assertEqual(annotate("My daughter is sick.").act,"concern")
        self.assertNotEqual(annotate('He said "I must go".').act,"farewell")
    def test_floor_yield_and_topic_correction(self):
        e=Engine()
        try:
            e.step("p","a","I started working on a painting.",1)
            self.assertEqual(e.store.social("p","a").topic,"a painting")
            self.assertIn("painting",e.store.social("p","a").pending_topic)
            r=e.step("p","a","Wait a moment.",2)
            self.assertEqual(r.mode,"silence")
            self.assertIsNone(e.poll("p","a",200))
            r=e.step("p","a","Actually, I meant sculpture.",3)
            self.assertEqual(r.act,"correction")
            self.assertEqual(e.store.social("p","a").pending_topic,"sculpture")
        finally:e.close()
if __name__=="__main__": unittest.main()
