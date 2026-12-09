
import tempfile
import unittest
from pathlib import Path
from casserole.journal import Journal

class FeedbackContinuityTests(unittest.TestCase):
    def test_native_decision_receipt_survives_restart_and_expires(self):
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/"journal.sqlite3"
            journal=Journal(path)
            event=journal.prepare("A","What about chance?")
            journal.presenting(event,"Chance is interesting.")
            journal.acknowledged(event)
            journal.committed(event)
            # This fixture checks journal mechanics only, not native cognition.
            decision={"id":"thought-test","policy_decision_id":"policy-test","selected_action":"explore"}
            journal.record_feedback(event,decision)
            journal.close()
            journal=Journal(path)
            self.assertEqual(journal.recent_feedback("A")["tendency"],"explore")
            self.assertIsNone(journal.recent_feedback("B"))
            next_event=journal.prepare("A","Good night.")
            journal.presenting(next_event,"Good night.")
            journal.acknowledged(next_event)
            journal.committed(next_event)
            self.assertIsNone(journal.recent_feedback("A"))
            journal.close()
