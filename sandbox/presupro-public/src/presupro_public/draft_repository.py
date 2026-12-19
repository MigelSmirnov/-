"""Private per-owner fixed-price drafts stored in SQLite."""
from contextlib import closing
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import sqlite3
import time
from uuid import uuid4

from presupro_public.models import DraftQuotaExceeded, FixedDraft, FixedLine, RequestConflict


class DraftRepository:
    def __init__(self, database: Path):
        self.database = database
        with closing(sqlite3.connect(database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            objects = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE name NOT GLOB 'sqlite_*'")}
            schema = {"fixed_drafts": ["owner", "id", "expires_at", "revision", "zones"],
                      "fixed_create_requests": ["owner", "request_id", "digest", "draft_id"]}
            if objects and (objects != set(schema) or any(
                    [r[1] for r in db.execute(f"PRAGMA table_info({table})")] != columns
                    for table, columns in schema.items())):
                raise ValueError("Unexpected draft database schema")
            db.execute("""CREATE TABLE IF NOT EXISTS fixed_drafts (
                owner TEXT NOT NULL, id TEXT NOT NULL, expires_at INTEGER NOT NULL,
                revision INTEGER NOT NULL, zones TEXT NOT NULL, PRIMARY KEY(owner, id))""")

            db.execute("""CREATE TABLE IF NOT EXISTS fixed_create_requests (
                owner TEXT NOT NULL, request_id TEXT NOT NULL, digest TEXT NOT NULL,
                draft_id TEXT NOT NULL, PRIMARY KEY(owner, request_id))""")

    def purge_expired(self):
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            now = int(time.time())
            db.execute("""DELETE FROM fixed_create_requests WHERE EXISTS (
                SELECT 1 FROM fixed_drafts d WHERE d.owner=fixed_create_requests.owner
                AND d.id=fixed_create_requests.draft_id AND d.expires_at<=?)""", (now,))
            return db.execute("DELETE FROM fixed_drafts WHERE expires_at<=?", (now,)).rowcount

    def create_once(self, owner: str, request_id: str, zones: list[list[FixedLine]]) -> dict:
        payload = json.dumps([[[str(line.quantity), None if line.net_unit_price is None
                                else str(line.net_unit_price), line.kind, line.name, line.unit,
                                line.price_source] for line in zone] for zone in zones])
        digest = hashlib.sha256(payload.encode()).hexdigest()
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            now = int(time.time())
            prior = db.execute("""SELECT r.digest, d.id, d.expires_at FROM fixed_create_requests r
                JOIN fixed_drafts d ON (r.owner = d.owner AND r.draft_id = d.id)
                WHERE r.owner = ? AND r.request_id = ?""", (owner, request_id)).fetchone()
            if prior:
                if prior[0] != digest or prior[2] <= now:
                    raise RequestConflict
                draft_id, expiry = prior[1:]
            else:
                count, = db.execute("SELECT COUNT(*) FROM fixed_drafts WHERE owner=? AND expires_at>?",
                                    (owner, now)).fetchone()
                if count >= 5:
                    raise DraftQuotaExceeded
                draft_id, expiry = uuid4().hex, now + 7 * 86400
                db.execute("INSERT INTO fixed_drafts VALUES (?, ?, ?, 1, ?)",
                           (owner, draft_id, expiry, payload))
                db.execute("INSERT INTO fixed_create_requests VALUES (?, ?, ?, ?)",
                           (owner, request_id, digest, draft_id))
        return {"estimate_id": draft_id, "revision": 1, "expires_at": expiry}

    def create(self, owner: str, zones: list[list[FixedLine]], *, expires_at: int) -> str:
        """Trusted service input: resolved line snapshots and server-assigned expiry."""
        draft_id = uuid4().hex
        payload = [[[str(line.quantity), None if line.net_unit_price is None else str(line.net_unit_price)]
                    for line in zone] for zone in zones]
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("INSERT INTO fixed_drafts VALUES (?, ?, ?, 1, ?)",
                       (owner, draft_id, expires_at, json.dumps(payload)))
        return draft_id

    def load_active(self, owner: str, draft_id: str) -> FixedDraft | None:
        with closing(sqlite3.connect(self.database)) as db:
            row = db.execute("""SELECT revision, zones FROM fixed_drafts
                WHERE owner = ? AND id = ? AND expires_at > unixepoch()""",
                             (owner, draft_id)).fetchone()
        if row is None:
            return None
        return FixedDraft(row[0], [[FixedLine(Decimal(q), None if p is None else Decimal(p), *details)
                                    for q, p, *details in zone] for zone in json.loads(row[1])])
