import sqlite3
from .sqlite_utils import sqlite_connection

def dashboard_statistics(db_path):
    with sqlite_connection(db_path) as db:
        db.row_factory = sqlite3.Row
        exists = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='voter_records'").fetchone()
        if not exists:
            return {'total': 0, 'wards': 0, 'pending_review': 0, 'parts': []}
        summary = dict(db.execute("""SELECT COUNT(*) AS total,
            COUNT(DISTINCT ward) AS wards,
            COALESCE(SUM(CASE WHEN review_required=1 THEN 1 ELSE 0 END),0) AS pending_review
            FROM voter_records""").fetchone())
        summary['parts'] = [dict(row) for row in db.execute("""SELECT ward, part,
            COUNT(*) AS records,
            SUM(CASE WHEN review_required=1 THEN 1 ELSE 0 END) AS pending_review
            FROM voter_records GROUP BY ward, part ORDER BY ward, part""")]
        return summary
