import sqlite3
import json
from .voter_parser import extract_voters

def import_pdf(pdf_path, db_path, ward, part):
    records = extract_voters(pdf_path)
    with sqlite3.connect(db_path) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS voter_records (
            id INTEGER PRIMARY KEY, ward TEXT NOT NULL, part TEXT NOT NULL,
            serial TEXT, epic TEXT, name TEXT, payload TEXT NOT NULL,
            review_required INTEGER NOT NULL DEFAULT 1)""")
        db.execute("CREATE INDEX IF NOT EXISTS voter_lookup ON voter_records(ward, part, epic)")
        db.executemany("INSERT INTO voter_records(ward,part,serial,epic,name,payload) VALUES(?,?,?,?,?,?)",
            [(str(ward),str(part),r.get('serial'),r.get('epic'),r.get('name'),json.dumps(r,ensure_ascii=False)) for r in records])
    return len(records)

def search(db_path, query, ward, limit=100):
    with sqlite3.connect(db_path) as db:
        db.row_factory = sqlite3.Row
        return [dict(r) for r in db.execute(
            "SELECT * FROM voter_records WHERE ward=? AND (name LIKE ? OR epic=?) LIMIT ?",
            (str(ward),'%'+query+'%',query,max(1,min(int(limit),1000))))]
