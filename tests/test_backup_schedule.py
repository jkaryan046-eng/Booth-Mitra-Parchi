import sqlite3
import tempfile
import unittest
from pathlib import Path

from engine.backup_schedule import run_scheduled_backup
from engine.sqlite_utils import sqlite_connection


class BackupScheduleTests(unittest.TestCase):
    def test_creates_daily_backup_only_when_due(self):
        with tempfile.TemporaryDirectory() as tempdir:
            root = Path(tempdir)
            source = root / "voters.db"
            backups = root / "Backups"
            with sqlite_connection(source) as db:
                db.execute("CREATE TABLE voter_records (name TEXT)")

            first = run_scheduled_backup(source, backups)
            second = run_scheduled_backup(source, backups)

            self.assertTrue(first.is_file())
            self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
