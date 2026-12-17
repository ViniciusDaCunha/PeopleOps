import sqlite3
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "peopleops.sqlite3"


@contextmanager
def connect(path):
    db = sqlite3.connect(path, isolation_level=None)
    try:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        yield db
    finally:
        db.close()


def initialize(path):
    with connect(path) as db, db:
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version == 0:
            schema = (ROOT / "sql/schema.sql").read_text(encoding="utf-8")
            db.executescript("BEGIN IMMEDIATE;\n" + schema)
        elif version == 1:
            db.execute("BEGIN IMMEDIATE")
        else:
            raise sqlite3.DatabaseError("Versão de schema incompatível.")
        db.executemany(
            "INSERT INTO branches (code, name) VALUES (?, ?) ON CONFLICT(code) DO NOTHING",
            [("A", "Filial A"), ("B", "Filial B")],
        )
        db.executemany(
            """INSERT INTO employees (employee_code, branch_id)
               VALUES (?, (SELECT id FROM branches WHERE code = ?))
               ON CONFLICT(employee_code) DO NOTHING""",
            [("E001", "A"), ("E002", "B"), ("E003", "A")],
        )
