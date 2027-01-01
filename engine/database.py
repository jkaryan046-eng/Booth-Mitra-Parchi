import sqlite3
import json
from .sqlite_utils import sqlite_connection
from .voter_parser import extract_voters

def import_pdf(pdf_path, db_path, ward, part):
    records = extract_voters(pdf_path)
    with sqlite_connection(db_path) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS voter_records (
            id INTEGER PRIMARY KEY, ward TEXT NOT NULL, part TEXT NOT NULL,
            serial TEXT, epic TEXT, name TEXT, payload TEXT NOT NULL,
            review_required INTEGER NOT NULL DEFAULT 1)""")
        db.execute("CREATE INDEX IF NOT EXISTS voter_lookup ON voter_records(ward, part, epic)")
        db.execute("BEGIN IMMEDIATE")
        added = duplicates = rejected = 0
        for record in records:
            serial = str(record.get('serial') or '').strip()
            epic = str(record.get('epic') or '').strip().upper()
            name = str(record.get('name') or '').strip()
            if not name or not (serial or epic):
                rejected += 1
                continue
            exists = db.execute("""SELECT 1 FROM voter_records WHERE ward=? AND part=?
                AND ((? != '' AND serial=?) OR (? != '' AND UPPER(epic)=?)) LIMIT 1""",
                (str(ward), str(part), serial, serial, epic, epic)).fetchone()
            if exists:
                duplicates += 1
                continue
            db.execute("INSERT INTO voter_records(ward,part,serial,epic,name,payload) VALUES(?,?,?,?,?,?)",
                (str(ward), str(part), serial, epic, name,
                 json.dumps(record, ensure_ascii=False)))
            added += 1
    return {'added': added, 'duplicates': duplicates, 'rejected': rejected}

def search(db_path, query, ward, limit=100):
    with sqlite_connection(db_path) as db:
        db.row_factory = sqlite3.Row
        return [dict(r) for r in db.execute(
            "SELECT * FROM voter_records WHERE ward=? AND (name LIKE ? OR epic=?) LIMIT ?",
            (str(ward),'%'+query+'%',query,max(1,min(int(limit),1000))))]
