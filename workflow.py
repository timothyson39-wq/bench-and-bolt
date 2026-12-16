"""Centralized rules for the local staff desk."""
import re
from datetime import date
from decimal import Decimal

ACTIVE = ("Pending review", "Accepted")
FINAL = ("Completed", "Declined")
ACTIONS = {
    "Pending review": ("accept", "decline"),
    "Accepted": ("estimate", "complete"),
    "Completed": (),
    "Declined": (),
}


def allowed(row, action):
    return action in ACTIONS[row["status"]] and (
        action != "complete" or bool(row["estimate_day"])
    )


def change(db, row, action, form):
    """Caller holds the SQLite write lock from read through commit."""
    if not allowed(row, action):
        raise ValueError("That action is unavailable. Check the current status and estimate.")
    number = row["id"]
    if action in ("accept", "decline"):
        target = "Accepted" if action == "accept" else "Declined"
        db.execute("UPDATE inquiry SET status=? WHERE id=?", (target, number))
    elif action == "estimate":
        day = form.get("estimate_day", "")
        try:
            if date.fromisoformat(day).isoformat() != day:
                raise ValueError
        except ValueError:
            raise ValueError("Choose a valid estimated completion date.") from None
        db.execute("UPDATE inquiry SET estimate_day=? WHERE id=?", (day, number))
    else:
        diagnosis = form.get("diagnosis", "").strip()
        work = form.get("work_done", "").strip()
        fee = form.get("fee", "").strip()
        if not diagnosis or not work:
            raise ValueError("Enter both the diagnosis and work performed.")
        if not re.fullmatch(r"[0-9]{1,16}(?:[.][0-9]{1,2})?", fee):
            raise ValueError("Enter a nonnegative dollar amount with up to two decimals. Use 0 for free work.")
        cents = int(Decimal(fee) * 100)
        db.execute("""UPDATE inquiry SET status='Completed', diagnosis=?, work_done=?,
                      fee_cents=?, completed_at=CURRENT_TIMESTAMP WHERE id=?""",
                   (diagnosis, work, cents, number))
