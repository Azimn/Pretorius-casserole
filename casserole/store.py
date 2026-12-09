"""Persistent scoped interaction state and host-authoritative observations."""
import sqlite3
import json
from pathlib import Path
from dataclasses import dataclass,asdict,field

@dataclass
class Social:
    trust:int=0
    irritation:int=0
    encounters:int=0
    active:bool=False
    quiet:bool=False
    last_tick:int=0
    idle_spoken:bool=False
    topic:str=""
    fatigue:int=0
    pending_topic:str=""
    pending_turn:int=0
    open_question:bool=False
    used:list[str]=field(default_factory=list)

class Store:
    def __init__(self,path):
        if str(path)!=":memory:":
            Path(path).parent.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(str(path),timeout=5,isolation_level=None)
        self.db.row_factory=sqlite3.Row
        self.db.executescript("""
        PRAGMA journal_mode=WAL;
        PRAGMA synchronous=FULL;
        CREATE TABLE IF NOT EXISTS social(character TEXT,partner TEXT,state TEXT NOT NULL,PRIMARY KEY(character,partner));
        CREATE TABLE IF NOT EXISTS turns(id INTEGER PRIMARY KEY,character TEXT NOT NULL,partner TEXT NOT NULL,tick INTEGER NOT NULL,
            input TEXT,reply TEXT,act TEXT NOT NULL,mode TEXT NOT NULL,source TEXT NOT NULL,topic TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS scoped_turns ON turns(character,partner,id);
        CREATE TABLE IF NOT EXISTS facts(character TEXT,key TEXT,question TEXT NOT NULL,value TEXT NOT NULL,
            source TEXT NOT NULL,tick INTEGER NOT NULL,PRIMARY KEY(character,key));
        """)
    def social(self,c,p):
        row=self.db.execute("SELECT state FROM social WHERE character=? AND partner=?",(c,p)).fetchone()
        return Social(**json.loads(row[0])) if row else Social()
    def save(self,c,p,s):
        self.db.execute("INSERT INTO social VALUES(?,?,?) ON CONFLICT(character,partner) DO UPDATE SET state=excluded.state",(c,p,json.dumps(asdict(s))))
    def history(self,c,p,limit=12):
        return [dict(r) for r in reversed(self.db.execute("SELECT * FROM turns WHERE character=? AND partner=? ORDER BY id DESC LIMIT ?",(c,p,limit)).fetchall())]
    def record(self,c,p,tick,text,reply,act,mode,source,topic):
        return self.db.execute("INSERT INTO turns(character,partner,tick,input,reply,act,mode,source,topic) VALUES(?,?,?,?,?,?,?,?,?)",
                               (c,p,tick,text,reply,act,mode,source,topic)).lastrowid
    def fact(self,c,key,question,value,source,tick):
        if not source or not question or not value or len(value)>400:
            raise ValueError("host observation requires source, question and value")
        self.db.execute("INSERT INTO facts VALUES(?,?,?,?,?,?) ON CONFLICT(character,key) DO UPDATE SET question=excluded.question,value=excluded.value,source=excluded.source,tick=excluded.tick",(c,key,question,value,source,tick))
    def lookup(self,c,question):
        from .nlu import norm
        q=norm(question)
        matches=[dict(r) for r in self.db.execute("SELECT * FROM facts WHERE character=?",(c,)) if norm(r["question"])==q]
        return matches[0] if len(matches)==1 else None
    def close(self): self.db.close()
