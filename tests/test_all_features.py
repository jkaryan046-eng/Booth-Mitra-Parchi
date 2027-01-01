import sqlite3
import tempfile
import unittest
from unittest import mock
from pathlib import Path

from engine.ocr import find_tesseract
from engine.privacy import delete_all_data
from engine.sqlite_utils import sqlite_connection


class AdditionalFeatureTests(unittest.TestCase):
    def test_delete_all_data(self):
        with tempfile.TemporaryDirectory() as tempdir:
            db = Path(tempdir) / "voters.db"
            with sqlite_connection(db) as conn:
                conn.execute("CREATE TABLE voter_records (name TEXT)")
                conn.execute("INSERT INTO voter_records VALUES ('राम')")
                conn.execute("INSERT INTO voter_records VALUES ('श्याम')")
            self.assertEqual(delete_all_data(db), 2)
            with sqlite_connection(db) as conn:
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM voter_records").fetchone()[0], 0)

    def test_find_tesseract_accepts_environment_override(self):
        with tempfile.NamedTemporaryFile(suffix="tesseract.exe") as executable:
            with mock.patch.dict("os.environ", {"TESSERACT_PATH": executable.name}):
                self.assertEqual(find_tesseract(), executable.name)


if __name__ == "__main__":
    unittest.main()
