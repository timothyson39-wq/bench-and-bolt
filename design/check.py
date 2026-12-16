"""Probe the proposed SQLite rules with synthetic records only."""
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

def rows():
    return db.execute("SELECT * FROM inquiry ORDER BY id").fetchall()

def reject(label, sql, args=()):
    before = rows()
    try:
        db.execute(sql, args)
    except sqlite3.IntegrityError:
        assert rows() == before
        print("Rejected without mutation -", label)
    else:
        raise AssertionError(label)

with TemporaryDirectory() as tmp:
    path = Path(tmp) / "demo.db"
    db = sqlite3.connect(path)
    db.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8-sig"))
    insert = "INSERT INTO inquiry(rider,bike_type,problem) VALUES ('Rider A',?,?)"
    reject("blank problem", insert, ("city", "   "))
    reject("unsupported type", insert, ("cargo", "Noise"))
    reject("241 characters", insert, ("city", "x"*241))
    for kind in ("city", "road", "other", "city"):
        db.execute(insert, (kind, "Wheel noise"))
    assert [r[0] for r in rows()] == [1, 2, 3, 4]
    print("Distinct IDs for the same rider with optional fields blank")
    finish = """UPDATE inquiry SET status='Completed', diagnosis=?, work_done=?,
                fee_cents=?, completed_at=CURRENT_TIMESTAMP WHERE id=1"""
    free = ("Loose fitting", "Adjusted fitting", 0)
    reject("skip review", finish.replace("SET status", "SET estimate_day='2026-12-19', status"), free)
    db.execute("UPDATE inquiry SET status='Declined' WHERE id=2")
    reject("reopen declined", "UPDATE inquiry SET status='Accepted' WHERE id=2")
    db.execute("UPDATE inquiry SET status='Accepted' WHERE id IN (1,3)")
    reject("missing estimate", finish, free)
    for day in ("2026-12-18","2026-12-19"):
        db.execute("UPDATE inquiry SET estimate_day=? WHERE id=1", (day,))
    for i, name in enumerate(("diagnosis", "work", "fee")):
        args = list(free)
        args[i] = None
        reject("missing "+name, finish, args)
    db.execute(finish, free)
    reject("edit completed", "UPDATE inquiry SET fee_cents=500 WHERE id=1")
    db.commit()
    saved = rows()
    db.close()
    db = sqlite3.connect(path)
    assert rows() == saved
    assert db.execute("SELECT estimate_day,fee_cents FROM inquiry WHERE id=1").fetchone() == ("2026-12-19",0)
    assert [r[7] for r in rows()] == ["Completed","Declined","Accepted","Pending review"]
    db.close()
    print("Reopened database - all four statuses, revised estimate and zero fee preserved")
    print("PASS - SQLite", sqlite3.sqlite_version)
