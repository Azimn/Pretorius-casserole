"""Durable operational events; never a source of autobiographical truth."""
import hashlib
import sqlite3
import uuid
from datetime import datetime, timezone

def hash_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

class Journal:
    def __init__(self, path):
        self.db = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.execute("""CREATE TABLE IF NOT EXISTS turns (
          seq INTEGER PRIMARY KEY AUTOINCREMENT, event_id TEXT UNIQUE NOT NULL,
          partner TEXT NOT NULL, input TEXT NOT NULL, input_hash TEXT NOT NULL,
          created_at TEXT NOT NULL, reply TEXT, reply_hash TEXT,
          status TEXT NOT NULL CHECK(status IN ('prepared','presenting','acknowledged','committed','unknown'))
        )""")
    def prepare(self, partner, text, event_id=None):
        event_id = str(uuid.UUID(event_id)) if event_id else str(uuid.uuid4())
        row = self.db.execute("SELECT partner,input_hash,status,reply FROM turns WHERE event_id=?", (event_id,)).fetchone()
        if row:
            if row[0] != partner or row[1] != hash_text(text):
                raise ValueError("Conflicting event ID")
            raise RuntimeError("Duplicate input: " + row[2])
        if self.db.execute("SELECT 1 FROM turns WHERE status!='committed'").fetchone():
            raise RuntimeError("Unresolved prior event; operator reconciliation required")
        self.db.execute("INSERT INTO turns(event_id,partner,input,input_hash,created_at,status) VALUES (?,?,?,?,?,'prepared')",
                        (event_id,partner,text,hash_text(text),datetime.now(timezone.utc).isoformat()))
        return event_id
    def presenting(self, event_id, reply):
        self._advance(event_id,"prepared","presenting",reply)
    def acknowledged(self, event_id):
        self._advance(event_id,"presenting","acknowledged")
    def committed(self, event_id):
        self._advance(event_id,"acknowledged","committed")
    def unknown(self, event_id):
        self.db.execute("UPDATE turns SET status='unknown' WHERE event_id=? AND status!='committed'", (event_id,))
    def _advance(self, key, old, new, reply=None):
        if reply is None:
            cur = self.db.execute("UPDATE turns SET status=? WHERE event_id=? AND status=?", (new,key,old))
        else:
            cur = self.db.execute("UPDATE turns SET status=?,reply=?,reply_hash=? WHERE event_id=? AND status=?", (new,reply,hash_text(reply),key,old))
        if cur.rowcount != 1:
            raise RuntimeError("Journal state conflict")
    def pending(self):
        return self.db.execute("SELECT event_id,status FROM turns WHERE status!='committed'").fetchall()
    def history(self, partner):
        rows = self.db.execute("SELECT input,input_hash,reply,reply_hash FROM turns WHERE partner=? AND status='committed' ORDER BY seq", (partner,)).fetchall()
        if any(hash_text(q)!=qh or hash_text(a)!=ah for q,qh,a,ah in rows):
            raise RuntimeError("Journal integrity mismatch")
        return [(q,a) for q,_,a,_ in rows]
    def close(self):
        self.db.close()
