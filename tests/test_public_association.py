
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from casserole.journal import Journal

class PublicAssociationTests(unittest.TestCase):
    def test_native_memory_join_requires_receipt_partner_and_age(self):
        with tempfile.TemporaryDirectory() as root:
            journal=Journal(Path(root)/"journal.sqlite3")
            def commit(q,a,key,partner="A",reusable=False):
                event=journal.prepare(partner,q)
                journal.presenting(event,a)
                journal.acknowledged(event)
                journal.link_speech(event,key,reusable)
                journal.committed(event)
            commit("What about chance?","An accident may be instructive.","native-a",reusable=True)
            commit("Hello.","Hello.","native-b")
            commit("Good night.","Good night.","native-c")
            memory={"active":True,"external":False,"kind":"confirmed_written_utterance",
                    "source":"local-emission:native-a",
                    "text":"I see my words appear in the conversation: “An accident may be instructive.”"}
            brain=SimpleNamespace(store=SimpleNamespace(get_memory=lambda _:memory))
            self.assertEqual(journal.selected_public_exchange("A",brain,["actual-id"])["reply"],"An accident may be instructive.")
            self.assertIsNone(journal.selected_public_exchange("B",brain,["actual-id"]))
            memory["external"]=True
            self.assertIsNone(journal.selected_public_exchange("A",brain,["actual-id"]))
            memory["external"]=False
            memory["text"]="not a matching receipt"
            self.assertIsNone(journal.selected_public_exchange("A",brain,["actual-id"]))
            journal.close()
