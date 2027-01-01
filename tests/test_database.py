import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from engine.database import import_pdf
from engine.statistics import dashboard_statistics
from engine.verification import pending_records, verify_record
from engine.sqlite_utils import sqlite_connection


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.db = str(Path(self.tempdir.name) / "voters.db")

    def tearDown(self):
        self.tempdir.cleanup()

    @patch("engine.database.extract_voters")
    def test_pdf_import_deduplicates_records(self, extract_voters):
        extract_voters.return_value = [
            {"serial": "1", "epic": "ABC1234567", "name": "राम"},
            {"serial": "1", "epic": "ABC1234567", "name": "राम"},
            {"serial": "", "epic": "", "name": "नामहीन"},
        ]

        result = import_pdf("unused.pdf", self.db, "1", "10")

        self.assertEqual(result, {"added": 1, "duplicates": 1, "rejected": 1})
        stats = dashboard_statistics(self.db)
        self.assertEqual(stats["total"], 1)
        self.assertEqual(stats["pending_review"], 1)

    def test_verify_record_updates_payload_and_columns(self):
        with sqlite_connection(self.db) as db:
            db.execute("""CREATE TABLE voter_records (
                id INTEGER PRIMARY KEY, ward TEXT, part TEXT, serial TEXT,
                epic TEXT, name TEXT, payload TEXT, review_required INTEGER)""")
            db.execute(
                "INSERT INTO voter_records VALUES (1, '1', '10', '1', 'ABC1234567', 'राम', '{}', 1)"
            )

        verify_record(self.db, 1, {"name": "राम कुमार", "age": "30"})
        pending = pending_records(self.db)
        self.assertEqual(pending, [])

        with sqlite_connection(self.db) as db:
            row = db.execute(
                "SELECT name, epic, serial, review_required FROM voter_records WHERE id=1"
            ).fetchone()
        self.assertEqual(row, ("राम कुमार", "ABC1234567", "1", 0))


if __name__ == "__main__":
    unittest.main()
