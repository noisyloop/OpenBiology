import json
import sqlite3
import time
import uuid
from pathlib import Path


class Workspace:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute("CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, created REAL, question TEXT, evidence TEXT)")
            db.execute("CREATE TABLE IF NOT EXISTS reviews (id INTEGER PRIMARY KEY, session_id TEXT REFERENCES sessions(id), gene TEXT, decision TEXT, notes TEXT, created REAL)")

    def connect(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        return db

    def create(self, question, evidence):
        sid = uuid.uuid4().hex
        with self.connect() as db:
            db.execute("INSERT INTO sessions VALUES (?,?,?,?)", (sid, time.time(), question, json.dumps(evidence)))
        return self.get(sid)

    def list(self):
        with self.connect() as db:
            return [dict(r) for r in db.execute("SELECT id, created, question FROM sessions ORDER BY created DESC LIMIT 100")]

    def get(self, sid):
        with self.connect() as db:
            row = db.execute("SELECT * FROM sessions WHERE id=?", (sid,)).fetchone()
            if row is None:
                raise KeyError(sid)
            result = dict(row)
            result["evidence"] = json.loads(result["evidence"])
            result["reviews"] = [dict(r) for r in db.execute("SELECT * FROM reviews WHERE session_id=? ORDER BY id", (sid,))]
            return result

    def review(self, sid, gene, decision, notes):
        session = self.get(sid)
        if gene not in [r["target"]["approvedSymbol"] for r in session["evidence"]["data"]["data"]["disease"]["associatedTargets"]["rows"]]:
            raise ValueError("Gene is not a retrieved candidate")
        if decision not in ("investigate", "defer", "reject"):
            raise ValueError("Invalid decision")
        with self.connect() as db:
            db.execute("INSERT INTO reviews(session_id,gene,decision,notes,created) VALUES (?,?,?,?,?)", (sid,gene,decision,notes,time.time()))
        return self.get(sid)
