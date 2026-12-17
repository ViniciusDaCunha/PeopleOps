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
        db.execute("BEGIN IMMEDIATE")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version in (0, 1):
            schema = (ROOT / "sql/schema.sql").read_text(encoding="utf-8")
            if version == 1:
                db.execute("ALTER TABLE attendance RENAME TO attendance_v1")
                db.execute("ALTER TABLE import_logs RENAME TO import_logs_v1")
            # This local schema contains only individual DDL statements.
            # execute keeps DDL, copy and seed in the same transaction.
            for statement in schema.split(";"):
                if statement.strip():
                    db.execute(statement)
            if version == 1:
                db.execute("INSERT INTO import_logs SELECT * FROM import_logs_v1")
                db.execute("INSERT INTO attendance SELECT * FROM attendance_v1")
                db.execute("DROP TABLE attendance_v1")
                db.execute("DROP TABLE import_logs_v1")
        elif version != 2:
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
