"""
database.py

SQLite database layer for RunaTranslate.
Uses Python's built-in sqlite3 module, no extra dependencies needed.

Tables:
  - users        : registered/synced user profiles
  - translations : every translation request with metadata
"""

import sqlite3
import os
from pathlib import Path

# Store the database file inside the api/ folder
DB_PATH = Path(__file__).resolve().parent.parent / "runatranslate.db"


def get_connection() -> sqlite3.Connection:
    """Return a SQLite connection with row_factory set to dict-like rows."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row  # rows behave like dicts
    conn.execute("PRAGMA journal_mode=WAL")  # better concurrent reads
    return conn


def init_db() -> None:
    """Create tables if they don't exist. Called once at server startup."""
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                uid       TEXT    UNIQUE NOT NULL,
                email     TEXT    NOT NULL,
                name      TEXT,
                role      TEXT    DEFAULT 'user',
                createdAt TEXT    DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS translations (
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                userId           TEXT,
                sourceText       TEXT    NOT NULL,
                translatedText   TEXT    NOT NULL,
                sourceLanguage   TEXT    NOT NULL,
                targetLanguage   TEXT    NOT NULL,
                mode             TEXT    DEFAULT 'text',
                context_corrected INTEGER DEFAULT 0,
                timestamp        TEXT    DEFAULT (datetime('now'))
            );
        """)
    print(f"[+] Base de datos SQLite lista en: {DB_PATH}")


# ── Thin wrapper so the rest of the codebase keeps calling get_db() ──

class _SQLiteDB:
    """
    Thin wrapper around SQLite with a dict-style collection interface.
    Supports: db["collection"].insert_one(), find(), count_documents(), aggregate()
    """

    def __getitem__(self, collection: str) -> "_Collection":
        return _Collection(collection)


class _Collection:
    def __init__(self, name: str):
        self.name = name

    # ── INSERT ──────────────────────────────────────────────────────
    def insert_one(self, doc: dict) -> None:
        if self.name == "translations":
            with get_connection() as conn:
                conn.execute(
                    """
                    INSERT INTO translations
                        (userId, sourceText, translatedText, sourceLanguage,
                         targetLanguage, mode, context_corrected, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        doc.get("userId"),
                        doc.get("sourceText", ""),
                        doc.get("translatedText", ""),
                        doc.get("sourceLanguage", ""),
                        doc.get("targetLanguage", ""),
                        doc.get("mode", "text"),
                        1 if doc.get("context_corrected") else 0,
                        doc.get("timestamp", "").isoformat()
                        if hasattr(doc.get("timestamp", ""), "isoformat")
                        else str(doc.get("timestamp", "")),
                    ),
                )
        elif self.name == "users":
            with get_connection() as conn:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO users (uid, email, name, role)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        doc.get("uid", ""),
                        doc.get("email", ""),
                        doc.get("name", ""),
                        doc.get("role", "user"),
                    ),
                )

    # ── FIND ─────────────────────────────────────────────────────────
    def find(self, query: dict = None, projection: dict = None):
        return _Cursor(self.name, query or {})

    # ── FIND ONE ─────────────────────────────────────────────────────
    def find_one(self, query: dict = None):
        cursor = _Cursor(self.name, query or {})
        results = list(cursor)
        return results[0] if results else None

    # ── COUNT ─────────────────────────────────────────────────────────
    def count_documents(self, query: dict = None) -> int:
        with get_connection() as conn:
            if self.name == "translations":
                row = conn.execute("SELECT COUNT(*) FROM translations").fetchone()
                return row[0] if row else 0
            elif self.name == "users":
                row = conn.execute("SELECT COUNT(*) FROM users").fetchone()
                return row[0] if row else 0
        return 0

    # ── UPDATE ────────────────────────────────────────────────────────
    def update_one(self, query: dict, update: dict) -> None:
        if self.name == "users":
            set_data = update.get("$set", {})
            if "role" in set_data or "name" in set_data:
                with get_connection() as conn:
                    conn.execute(
                        "UPDATE users SET role=?, name=? WHERE uid=?",
                        (
                            set_data.get("role", "user"),
                            set_data.get("name", ""),
                            query.get("uid", ""),
                        ),
                    )

    # ── AGGREGATE (for stats) ─────────────────────────────────────────
    def aggregate(self, pipeline: list) -> list:
        if self.name != "translations":
            return []

        # Detect which aggregation is requested from the pipeline
        for stage in pipeline:
            group = stage.get("$group", {})
            group_id = group.get("_id", {})

            if isinstance(group_id, dict) and "source" in group_id:
                # Group by language pair
                with get_connection() as conn:
                    rows = conn.execute(
                        """
                        SELECT sourceLanguage AS source,
                               targetLanguage AS target,
                               COUNT(*)       AS count
                        FROM translations
                        GROUP BY sourceLanguage, targetLanguage
                        """
                    ).fetchall()
                return [
                    {"_id": {"source": r["source"], "target": r["target"]}, "count": r["count"]}
                    for r in rows
                ]

            elif group_id == "$mode":
                # Group by mode
                with get_connection() as conn:
                    rows = conn.execute(
                        """
                        SELECT mode, COUNT(*) AS count
                        FROM translations
                        GROUP BY mode
                        """
                    ).fetchall()
                return [{"_id": r["mode"], "count": r["count"]} for r in rows]

        return []


class _Cursor:
    def __init__(self, collection: str, query: dict):
        self.collection = collection
        self.query = query
        self._sort_field = None
        self._sort_dir = -1
        self._limit_val = None

    def sort(self, field: str, direction: int):
        self._sort_field = field
        self._sort_dir = direction
        return self

    def limit(self, n: int):
        self._limit_val = n
        return self

    def __iter__(self):
        with get_connection() as conn:
            if self.collection == "translations":
                sql = "SELECT * FROM translations"
                params = []

                # Filter by userId if provided
                uid = self.query.get("userId")
                if uid is not None:
                    sql += " WHERE userId = ?"
                    params.append(uid)

                # Sort
                if self._sort_field == "timestamp":
                    order = "DESC" if self._sort_dir == -1 else "ASC"
                    sql += f" ORDER BY timestamp {order}"

                # Limit
                if self._limit_val:
                    sql += f" LIMIT {self._limit_val}"

                rows = conn.execute(sql, params).fetchall()
                for row in rows:
                    yield {
                        "userId": row["userId"],
                        "sourceText": row["sourceText"],
                        "translatedText": row["translatedText"],
                        "sourceLanguage": row["sourceLanguage"],
                        "targetLanguage": row["targetLanguage"],
                        "mode": row["mode"],
                        "context_corrected": bool(row["context_corrected"]),
                        "timestamp": row["timestamp"],
                    }

            elif self.collection == "users":
                uid = self.query.get("uid")
                if uid:
                    rows = conn.execute(
                        "SELECT * FROM users WHERE uid = ?", (uid,)
                    ).fetchall()
                else:
                    rows = conn.execute("SELECT * FROM users").fetchall()
                for row in rows:
                    yield dict(row)


# Global singleton — same interface as before
_db_instance = _SQLiteDB()


def get_db() -> _SQLiteDB:
    """Returns the SQLite DB instance."""
    return _db_instance
