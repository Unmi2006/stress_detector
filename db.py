"""
db.py — In-memory SQLite database for stress sessions.
No file is written to disk; all data lives for one run only.
"""

import sqlite3
import datetime

_conn = None
_cur  = None

def init_db():
    global _conn, _cur
    _conn = sqlite3.connect(":memory:")
    _cur  = _conn.cursor()
    _cur.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            ts      TEXT    NOT NULL,
            method  TEXT    NOT NULL,
            score   REAL    NOT NULL,
            level   TEXT    NOT NULL,
            note    TEXT
        )
    """)
    _conn.commit()

def save_session(method: str, score: float, level: str, note: str = ""):
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    _cur.execute(
        "INSERT INTO sessions (ts,method,score,level,note) VALUES(?,?,?,?,?)",
        (ts, method, round(score, 1), level, note),
    )
    _conn.commit()

def fetch_history():
    _cur.execute("SELECT ts,method,score,level,note FROM sessions ORDER BY id")
    return _cur.fetchall()

def fetch_stats():
    _cur.execute("""
        SELECT
            COUNT(*)             AS total,
            ROUND(AVG(score),1)  AS avg_score,
            ROUND(MIN(score),1)  AS min_score,
            ROUND(MAX(score),1)  AS max_score
        FROM sessions
    """)
    return _cur.fetchone()

def fetch_scores_by_method(method: str):
    """Return list of (ts, score) for a given method."""
    _cur.execute(
        "SELECT ts, score FROM sessions WHERE method=? ORDER BY id",
        (method,),
    )
    return _cur.fetchall()
