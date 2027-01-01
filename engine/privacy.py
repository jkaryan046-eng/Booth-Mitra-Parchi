import sqlite3
from pathlib import Path
from .sqlite_utils import sqlite_connection


def delete_all_data(db_path):
    db_path = Path(db_path)
    if not db_path.is_file():
        return 0
    with sqlite_connection(db_path) as db:
        table = db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='voter_records'"
        ).fetchone()
        if not table:
            return 0
        count = db.execute("SELECT COUNT(*) FROM voter_records").fetchone()[0]
        db.execute("DELETE FROM voter_records")
    with sqlite_connection(db_path) as db:
        db.execute("VACUUM")
    return count
