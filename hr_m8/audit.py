"""Minimal SQLite audit event writer for training.

Connections are explicitly closed in finally blocks. This is important on
Windows, where an open SQLite connection can prevent temporary DB deletion.
"""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


def log_event(
    db_path,
    actor_id,
    actor_role,
    action,
    resource_type,
    resource_id,
    outcome,
    details=None,
):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS m8_audit_events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_time TEXT NOT NULL,
                actor_id TEXT NOT NULL,
                actor_role TEXT NOT NULL,
                action TEXT NOT NULL,
                resource_type TEXT NOT NULL,
                resource_id TEXT NOT NULL,
                outcome TEXT NOT NULL,
                details_json TEXT NOT NULL
            )"""
        )

        cur = conn.execute(
            """INSERT INTO m8_audit_events
               (event_time, actor_id, actor_role, action, resource_type,
                resource_id, outcome, details_json)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                datetime.now(timezone.utc).isoformat(),
                actor_id,
                actor_role,
                action,
                resource_type,
                resource_id,
                outcome,
                json.dumps(details or {}, ensure_ascii=False),
            ),
        )
        conn.commit()
        return cur.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def list_events(db_path, limit=20):
    conn = sqlite3.connect(db_path)
    try:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """SELECT * FROM m8_audit_events
               ORDER BY event_id DESC LIMIT ?""",
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()
