"""Local staff intake for the fictional Bench & Bolt shop."""
import os
import sqlite3
from contextlib import closing
from datetime import date, datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from flask import Flask, abort, g, redirect, render_template, request, url_for

ROOT = Path(__file__).resolve().parent
BIKES = ("city", "road", "other")
SHOP = ZoneInfo("America/New_York")


def tag(number):
    return f"BB-{number:04d}"


def validate(form):
    fields = ("rider", "bike_type", "model", "problem", "preferred_day")
    data = {field: form.get(field, "").strip() for field in fields}
    errors = {}
    if not data["rider"] or len(data["rider"]) > 80:
        errors["rider"] = "Enter a fictional rider name up to 80 characters."
    if data["bike_type"] not in BIKES:
        errors["bike_type"] = "Choose City, Road or Other."
    if len(data["model"]) > 100:
        errors["model"] = "Use 100 characters or fewer."
    if not 1 <= len(data["problem"]) <= 240:
        errors["problem"] = "Describe the problem in 1 to 240 characters."
    day = data["preferred_day"]
    if day:
        try:
            if date.fromisoformat(day).isoformat() != day:
                raise ValueError
        except ValueError:
            errors["preferred_day"] = "Choose a valid calendar date."
    return data, errors


def create_app(database=None):
    app = Flask(__name__)
    app.config.update(MAX_CONTENT_LENGTH=32768,
                      TRUSTED_HOSTS=["127.0.0.1", "localhost"])
    path = Path(database or os.getenv("BENCH_DB") or ROOT / "instance" / "shop.sqlite")
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='inquiry'").fetchone():
            db.executescript((ROOT / "design/schema.sql").read_text(encoding="utf-8-sig"))

    def connection():
        if "db" not in g:
            g.db = sqlite3.connect(path)
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(_error):
        if "db" in g:
            g.db.close()

    @app.template_filter("local_time")
    def local_time(value):
        stamp = datetime.fromisoformat(value).replace(tzinfo=timezone.utc)
        return stamp.astimezone(SHOP).strftime("%b %d, %Y · %I:%M %p %Z")

    @app.template_filter("day")
    def show_day(value):
        return date.fromisoformat(value).strftime("%b %d, %Y") if value else "No preference"

    @app.context_processor
    def helpers():
        return dict(tag=tag, bikes=BIKES, today=datetime.now(SHOP).strftime("%A, %B %d"))

    @app.get("/")
    def desk():
        q = request.args.get("q", "").strip()
        return queue(q=q)

    def queue(q="", data=None, errors=None, saved=None):
        records = connection().execute("SELECT * FROM inquiry ORDER BY id DESC").fetchall()
        matches = [r for r in records if q.casefold() in r["rider"].casefold()
                   or q.upper() in (tag(r["id"]), str(r["id"]))]
        return render_template("desk.html", rows=matches, count=len(records),
                               q=q, data=data or {}, errors=errors or {}, saved=saved)

    @app.post("/inquiries")
    def intake():
        if request.headers.get("Sec-Fetch-Site", "same-origin") not in ("same-origin", "none"):
            abort(403)
        if request.origin and request.origin != request.host_url.rstrip("/"):
            abort(403)
        data, errors = validate(request.form)
        if errors:
            return queue(data=data, errors=errors), 422
        db = connection()
        with db:
            row = db.execute("""INSERT INTO inquiry(rider,bike_type,model,problem,preferred_day)
                                VALUES (:rider,:bike_type,nullif(:model,''),:problem,
                                        nullif(:preferred_day,''))""", data)
        return redirect(url_for("receipt", number=row.lastrowid), code=303)

    @app.get("/inquiries/<int:number>")
    def receipt(number):
        if number > 2**63 - 1:
            abort(404)
        saved = connection().execute("SELECT * FROM inquiry WHERE id=?", (number,)).fetchone()
        if saved is None:
            abort(404)
        return queue(saved=saved)

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5182)
