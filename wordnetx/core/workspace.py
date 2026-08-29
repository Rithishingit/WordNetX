from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from wordnetx.config import WORKSPACE_DB


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def connect() -> sqlite3.Connection:
    WORKSPACE_DB.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(WORKSPACE_DB)
    db.row_factory = sqlite3.Row
    return db


def init() -> None:
    with connect() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS imports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                media_type TEXT NOT NULL,
                size_bytes INTEGER NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )


def list_notes() -> list[dict]:
    init()
    with connect() as db:
        rows = db.execute(
            "SELECT id, title, body, created_at, updated_at "
            "FROM notes ORDER BY updated_at DESC"
        ).fetchall()
    return [dict(row) for row in rows]


def create_note(title: str, body: str) -> dict:
    init()
    now = _now()
    with connect() as db:
        cursor = db.execute(
            "INSERT INTO notes(title, body, created_at, updated_at) "
            "VALUES (?, ?, ?, ?)",
            (title.strip(), body, now, now),
        )
        note_id = cursor.lastrowid
    return {"id": note_id, "title": title.strip(), "body": body,
            "created_at": now, "updated_at": now}


def save_import(filename: str, media_type: str, size_bytes: int,
                 content: str) -> dict:
    init()
    now = _now()
    with connect() as db:
        cursor = db.execute(
            "INSERT INTO imports(filename, media_type, size_bytes, content, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (filename, media_type, size_bytes, content, now),
        )
        import_id = cursor.lastrowid
    return {"id": import_id, "filename": filename, "media_type": media_type,
            "size_bytes": size_bytes, "created_at": now}
