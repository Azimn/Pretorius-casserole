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
        self.db.execute("""CREATE TABLE IF NOT EXISTS cognitive_feedback (
          event_id TEXT PRIMARY KEY REFERENCES turns(event_id),
          thought_id TEXT NOT NULL, policy_id TEXT NOT NULL, tendency TEXT NOT NULL
        )""")
        self.db.execute("""CREATE TABLE IF NOT EXISTS social_checkpoints (
          partner TEXT PRIMARY KEY, event_id TEXT NOT NULL REFERENCES turns(event_id),
          content TEXT NOT NULL, checksum TEXT NOT NULL
        )""")
        self.db.execute("""CREATE TABLE IF NOT EXISTS native_speech_links (
          event_id TEXT PRIMARY KEY REFERENCES turns(event_id),
          native_key TEXT UNIQUE NOT NULL, public_reusable INTEGER NOT NULL
        )""")
    def link_speech(self, event_id, native_key, reusable):
        self.db.execute("INSERT INTO native_speech_links VALUES (?,?,?)",
                        (event_id,native_key,int(bool(reusable))))
    def selected_public_exchange(self, partner, brain, selected_ids):
        # Join actual native memory identity to a committed, explicitly
        # reusable public exchange with this same partner. No topic store,
        # no access to private or other-partner memory, no inferred ownership.
        for record_id in selected_ids:
            memory=brain.store.get_memory(record_id)
            if not memory or not memory["active"] or memory["external"] or memory["kind"]!="confirmed_written_utterance":
                continue
            source=memory["source"]
            if not source.startswith("local-emission:"):
                continue
            native_key=source.removeprefix("local-emission:")
            row=self.db.execute("""SELECT t.input,t.reply,t.seq FROM turns t
                JOIN native_speech_links n ON n.event_id=t.event_id
                WHERE n.native_key=? AND n.public_reusable=1 AND t.partner=? AND t.status='committed'
                AND t.input!='' AND t.reply!='' AND t.seq <=
                (SELECT COALESCE(MAX(seq),0)-2 FROM turns WHERE partner=? AND status='committed')
                """,(native_key,partner,partner)).fetchone()
            if not row:
                continue
            if memory["text"] != "I see my words appear in the conversation: “"+row[1]+"”":
                continue
            return {"input":row[0],"reply":row[1],"record_id":record_id}
        return None
    def social_checkpoint(self, partner):
        import json
        row=self.db.execute("SELECT content,checksum FROM social_checkpoints WHERE partner=?",(partner,)).fetchone()
        if not row:
            return None
        if hash_text(row[0])!=row[1]:
            raise RuntimeError("Social checkpoint integrity mismatch")
        return json.loads(row[0])
    def record_feedback(self, event_id, result):
        # Store a receipt to the donor decision, not a second copy of a thought.
        from .composition import TENDENCY
        if result["selected_action"] not in TENDENCY:
            raise ValueError("Unsupported native action tendency")
        row = self.db.execute("SELECT status FROM turns WHERE event_id=?", (event_id,)).fetchone()
        if not row or row[0] != "committed":
            raise RuntimeError("Feedback requires a committed speech event")
        self.db.execute("INSERT INTO cognitive_feedback VALUES (?,?,?,?)",
                        (event_id,result["id"],result["policy_decision_id"],result["selected_action"]))
    def recent_feedback(self, partner):
        row = self.db.execute("""SELECT f.thought_id,f.policy_id,f.tendency
            FROM turns t LEFT JOIN cognitive_feedback f ON f.event_id=t.event_id
            WHERE t.partner=? AND t.status='committed' ORDER BY t.seq DESC LIMIT 1""",(partner,)).fetchone()
        if row and row[0]:
            return {"thought_id":row[0],"policy_decision_id":row[1],"tendency":row[2]}
        return None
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
    def committed(self, event_id, social=None):
        import json
        self.db.execute("BEGIN IMMEDIATE")
        try:
            self._advance(event_id,"acknowledged","committed")
            if social is not None:
                partner=self.db.execute("SELECT partner FROM turns WHERE event_id=?",(event_id,)).fetchone()[0]
                content=json.dumps(social,sort_keys=True,separators=(",",":"))
                self.db.execute("INSERT OR REPLACE INTO social_checkpoints VALUES (?,?,?,?)",
                                (partner,event_id,content,hash_text(content)))
            self.db.execute("COMMIT")
        except BaseException:
            self.db.execute("ROLLBACK")
            raise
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
