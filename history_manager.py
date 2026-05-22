import sqlite3
from datetime import datetime
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).parent / "history.db"


def _resolve_db_path(db_path=None):
    return Path(db_path) if db_path else DEFAULT_DB_PATH


def _get_connection(db_path=None):
    path = _resolve_db_path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(str(path), check_same_thread=False)


def init_db(db_path=None):
    conn = _get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY,
            timestamp TEXT,
            claim TEXT,
            verdict_summary TEXT,
            veracity_score INTEGER,
            full_report_text TEXT
        )
        """
    )
    conn.commit()
    conn.close()
    return str(_resolve_db_path(db_path))


def save_history(claim, verdict_summary, score, report_text, db_path=None):
    init_db(db_path)
    conn = _get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO history (timestamp, claim, verdict_summary, veracity_score, full_report_text) VALUES (?, ?, ?, ?, ?)",
        (datetime.utcnow().isoformat(), claim, verdict_summary, score, report_text),
    )
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def get_all_history(db_path=None):
    init_db(db_path)
    conn = _get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, timestamp, claim, verdict_summary, veracity_score, full_report_text FROM history ORDER BY timestamp DESC"
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def delete_history(record_id, db_path=None):
    init_db(db_path)
    conn = _get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM history WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()
