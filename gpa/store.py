from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Optional

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
  id TEXT PRIMARY KEY,
  started_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  profile TEXT, arch TEXT, kernel TEXT, policy TEXT, mode TEXT
);

CREATE TABLE IF NOT EXISTS facts (
  session_id TEXT, key TEXT, value TEXT,
  PRIMARY KEY (session_id, key)
);

CREATE TABLE IF NOT EXISTS issues (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id TEXT,
  kind TEXT,
  atom TEXT,
  detail TEXT
);

CREATE TABLE IF NOT EXISTS plans (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id TEXT, rank INTEGER, rationale TEXT, metrics TEXT, selected INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS actions (
  plan_id INTEGER,
  file TEXT,
  op TEXT,
  content TEXT,
  target TEXT
);

CREATE TABLE IF NOT EXISTS runs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id TEXT,
  cmd TEXT, stdout TEXT, stderr TEXT, exit_code INTEGER,
  pretend INTEGER, created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""


@dataclass
class DB:
    path: Path

    def __post_init__(self):
        self.conn = sqlite3.connect(self.path)
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def execute(self, sql: str, params: Iterable = ()):  # noqa: ANN001
        cur = self.conn.execute(sql, params)
        self.conn.commit()
        return cur

    def query(self, sql: str, params: Iterable = ()):  # noqa: ANN001
        cur = self.conn.execute(sql, params)
        return cur.fetchall()

    def close(self):
        self.conn.close()


def open_db(base_dir: Optional[Path] = None) -> DB:
    base = base_dir or Path.home() / ".local/share/gpa"
    base.mkdir(parents=True, exist_ok=True)
    return DB(base / "state.sqlite3")
