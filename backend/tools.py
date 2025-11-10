"""Utility tools like reminders and simple persistent stores.

This module contains a tiny SQLite-backed reminders helper to illustrate how
the assistant can perform user actions (set reminders, list reminders).
"""
import sqlite3
import os
from datetime import datetime
from typing import List, Dict

DB_PATH = os.path.join(os.getcwd(), "data", "assistant.db")


def _ensure_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        """CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            at_ts INTEGER NOT NULL
        )"""
    )
    conn.commit()
    conn.close()


def create_reminder(text: str, at: datetime) -> int:
    _ensure_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO reminders (text, at_ts) VALUES (?, ?)", (text, int(at.timestamp())))
    conn.commit()
    rid = c.lastrowid
    conn.close()
    return rid


def list_reminders() -> List[Dict]:
    _ensure_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, text, at_ts FROM reminders ORDER BY at_ts DESC")
    rows = c.fetchall()
    conn.close()
    return [{"id": r[0], "text": r[1], "at": datetime.fromtimestamp(r[2]).isoformat()} for r in rows]
