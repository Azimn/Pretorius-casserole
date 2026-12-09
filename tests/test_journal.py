import tempfile
import unittest
from pathlib import Path
from casserole.journal import Journal

class JournalTests(unittest.TestCase):
    def test_receipts_restart_and_duplicate(self):
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/"journal.sqlite3"
            j=Journal(path)
            key=j.prepare("a","hello")
            j.presenting(key,"good evening")
            j.acknowledged(key)
            j.committed(key)
            j.close()
            j=Journal(path)
            try:
                self.assertEqual(j.history("a"),[("hello","good evening")])
                self.assertEqual(j.history("b"),[])
                with self.assertRaises(RuntimeError): j.prepare("a","hello",key)
                key=j.prepare("b","question")
                j.presenting(key,"answer")
                j.unknown(key)
                self.assertEqual(j.history("b"),[])
                with self.assertRaises(RuntimeError): j.prepare("a","new")
            finally: j.close()
