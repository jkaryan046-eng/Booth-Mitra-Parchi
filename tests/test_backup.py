import sqlite3
import tempfile
import unittest
from pathlib import Path

from engine.backup import backup_database, restore_database
from engine.sqlite_utils import sqlite_connection


class BackupTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        self.source = self.root / "source.db"
        self.backup = self.root / "backup.db"
        self.live = self.root / "live.db"
        with sqlite_connection(self.source) as db:
            db.execute("CREATE TABLE voter_records (name TEXT)")
            db.execute("INSERT INTO voter_records VALUES ('राम')")

    def tearDown(self):
        self.tempdir.cleanup()

    def test_backup_and_restore_database(self):
        backup_database(self.source, self.backup)
        self.live.write_bytes(b"invalid existing database")

        restore_database(self.backup, self.live)

        with sqlite_connection(self.live) as db:
            row = db.execute("SELECT name FROM voter_records").fetchone()
        self.assertEqual(row, ("राम",))

    def test_restore_rejects_invalid_backup(self):
        invalid = self.root / "invalid.db"
        invalid.write_text("not a sqlite database", encoding="utf-8")
        with self.assertRaises(sqlite3.DatabaseError):
            restore_database(invalid, self.live)


if __name__ == "__main__":
    unittest.main()
