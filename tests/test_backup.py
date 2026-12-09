import sqlite3
from contextlib import closing
import tempfile
import unittest
from pathlib import Path
from casserole.recovery import backup,restore

class BackupTests(unittest.TestCase):
    def test_restore_integrity_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as root:
            root=Path(root)
            state=root/"state"
            (state/"brain").mkdir(parents=True)
            with closing(sqlite3.connect(state/"brain/brain.sqlite3")) as db:
                db.execute("CREATE TABLE test (value TEXT)")
                db.execute("INSERT INTO test VALUES ('original')")
                db.commit()
            archive=backup(state,root/"archive")
            restored=restore(archive,root/"restored")
            with closing(sqlite3.connect(restored/"brain/brain.sqlite3")) as db:
                self.assertEqual(db.execute("SELECT value FROM test").fetchone(),("original",))
            with self.assertRaises(ValueError): restore(archive,restored)
            (archive/"state/brain/brain.sqlite3").write_bytes(b"tampered")
            with self.assertRaises(ValueError): restore(archive,root/"bad")
