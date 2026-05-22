import sqlite3
import tempfile
from pathlib import Path

from history_manager import delete_history, get_all_history, init_db, save_history


def test_init_db_creates_database_and_table():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_history.db"
        init_db(str(db_path))

        assert db_path.exists()

        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='history'"
        )
        assert cursor.fetchone() is not None
        conn.close()


def test_save_history_and_get_all_history():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_history.db"
        init_db(str(db_path))

        save_history(
            "Test claim",
            "Test verdict summary",
            82,
            "Test full report text",
            str(db_path),
        )

        rows = get_all_history(str(db_path))
        assert len(rows) == 1

        record = rows[0]
        assert record[2] == "Test claim"
        assert record[3] == "Test verdict summary"
        assert record[4] == 82
        assert record[5] == "Test full report text"


def test_delete_history_removes_record():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_history.db"
        init_db(str(db_path))

        save_history(
            "Delete claim",
            "Delete summary",
            50,
            "Delete report text",
            str(db_path),
        )

        rows = get_all_history(str(db_path))
        assert len(rows) == 1

        delete_history(rows[0][0], str(db_path))
        assert get_all_history(str(db_path)) == []
