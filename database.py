"""Database utilities for the AI study planner."""
import sqlite3
from datetime import date
from pathlib import Path

Path("data").mkdir(exist_ok=True)
DB = "data/planner.db"

def run(sql, params=()):
    con = sqlite3.connect(DB)
    with con:
        rows = con.execute(sql, params).fetchall()
    con.close()
    return rows

run("""CREATE TABLE IF NOT EXISTS subjects (
    name TEXT PRIMARY KEY COLLATE NOCASE,
    difficulty TEXT,
    exam_date TEXT)""")

def add_subject(name, difficulty, exam_date):
    try:
        run("INSERT INTO subjects VALUES (?, ?, ?)",
            (name, difficulty, exam_date.isoformat()))
        return True
    except sqlite3.IntegrityError:    # একই নাম আগে থেকে আছে
        return False

def get_subjects():
    return [{"name": n, "difficulty": d, "exam_date": date.fromisoformat(e)}
            for n, d, e in run("SELECT * FROM subjects")]

def delete_subject(name):
    run("DELETE FROM subjects WHERE name = ?", (name,))

run("""CREATE TABLE IF NOT EXISTS progress (
    name TEXT, day TEXT, hours REAL, PRIMARY KEY (name, day))""")

def mark_done(name, hours):
    run("INSERT OR REPLACE INTO progress VALUES (?, ?, ?)",
        (name, date.today().isoformat(), hours))

def done_today():
    rows = run("SELECT name FROM progress WHERE day = ?",
               (date.today().isoformat(),))
    return {r[0] for r in rows}

def studied_before_today():
    return dict(run(
        "SELECT name, SUM(hours) FROM progress WHERE day < ? GROUP BY name",
        (date.today().isoformat(),)))