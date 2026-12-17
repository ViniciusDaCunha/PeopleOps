import sqlite3

import pytest

from src.analytics import metrics
from src.database import ROOT, connect, initialize
from src.importer import MAX_BYTES, MAX_ROWS, DatabaseError, import_csv, parse_csv
from src.validators import InvalidInput

CSV = (ROOT / "data/jornada.csv").read_bytes()
HEADER, FIRST, SECOND = CSV.splitlines(keepends=True)


@pytest.fixture
def database(tmp_path):
    path = tmp_path / "test.sqlite3"
    initialize(path)
    return path


def counts(path):
    with connect(path) as db:
        return (
            db.execute("SELECT COUNT(*) FROM attendance").fetchone()[0],
            db.execute("SELECT COUNT(*) FROM import_logs").fetchone()[0],
        )


def test_fixture_and_replay(database):
    assert import_csv(database, CSV, "../jornada.csv") == (1, 2)
    initialize(database)
    before = metrics(database)
    assert [tuple(row.values()) for row in before] == [
        (None, 2, 16, 15.5, 1, 0.5, 6.25),
        ("A", 1, 8, 8.5, 0, 0.5, 0),
        ("B", 1, 8, 7, 1, 0, 12.5),
    ]
    with connect(database) as db:
        assert db.execute("SELECT filename FROM import_logs").fetchone()[0] == "jornada.csv"
        assert db.execute("SELECT COUNT(*) FROM employees").fetchone()[0] == 3
        assert db.execute("SELECT COUNT(*) FROM branches").fetchone()[0] == 2
        assert db.execute("PRAGMA user_version").fetchone()[0] == 1
    with pytest.raises(InvalidInput, match="DUPLICATE"):
        import_csv(database, CSV, "novo-nome.csv")
    assert counts(database) == (2, 1)
    assert metrics(database) == before


@pytest.mark.parametrize(
    ("row", "reason"),
    [
        (SECOND.replace(b"420", b"-1"), "INVALID_MINUTES"),
        (SECOND.replace(b"E002", b"E999"), "UNKNOWN_EMPLOYEE"),
        (FIRST, "DUPLICATE"),
    ],
)
def test_rejection_atomic(database, row, reason):
    with pytest.raises(InvalidInput, match=reason) as error:
        import_csv(database, HEADER + FIRST + b"\n" + row, "jornada.csv")
    assert error.value.line == 4
    assert counts(database) == (0, 0)


@pytest.mark.parametrize(
    ("row", "reason"),
    [(FIRST, "DUPLICATE"), (FIRST.replace(b"510,0,30", b"500,0,20"), "CONFLICT_EXISTING")],
)
def test_existing_fact_cannot_be_overwritten(database, row, reason):
    import_csv(database, HEADER + FIRST, "original.csv")
    before = metrics(database)
    with pytest.raises(InvalidInput, match=reason):
        import_csv(database, HEADER + SECOND + row, "novo.csv")
    assert counts(database) == (1, 1)
    assert metrics(database) == before


@pytest.mark.parametrize(
    "fact",
    [
        (999, "2026-11-04", 480, 480, 0, 0, 1),
        (1, "2026-11-04", 480, 480, 0, 0, 999),
        (1, "2026-11-04", -1, 0, 0, 0, 1),
        (1, "2026-11-04", 0.5, 0.5, 0, 0, 1),
        (1, "2026-11-04", 1441, 1441, 0, 0, 1),
        (1, "2026-11-04", 480, 460, 0, 0, 1),
        (1, "2026-11-04", 0, 0, 1, 1, 1),
        (1, "2026-02-30", 480, 480, 0, 0, 1),
        (1, "2026-11-03", 480, 510, 0, 30, 1),
    ],
)
def test_sqlite_constraints(database, fact):
    import_csv(database, CSV, "jornada.csv")
    with connect(database) as db, pytest.raises(sqlite3.IntegrityError):
        db.execute(
            """INSERT INTO attendance (
                employee_id, work_date, scheduled_minutes, worked_minutes,
                absence_minutes, overtime_minutes, import_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?)""",
            fact,
        )
    assert counts(database) == (2, 1)


def test_rollback_and_retry(database):
    with connect(database) as db:
        db.execute("""CREATE TRIGGER fail_second BEFORE INSERT ON attendance
                      WHEN (SELECT COUNT(*) FROM attendance) = 1
                      BEGIN SELECT RAISE(ABORT, 'test'); END""")
    with pytest.raises(DatabaseError, match="DATABASE_ERROR"):
        import_csv(database, CSV, "jornada.csv")
    assert counts(database) == (0, 0)
    with connect(database) as db:
        db.execute("DROP TRIGGER fail_second")
    assert import_csv(database, CSV, "jornada.csv") == (1, 2)


@pytest.mark.parametrize(
    ("payload", "reason"),
    [
        (b"", "EMPTY_FILE"),
        (HEADER + b"\n,,,,,\n", "EMPTY_FILE"),
        (HEADER.replace(b"worked_minutes", b"scheduled_minutes"), "INVALID_HEADER"),
        (HEADER.rstrip() + b",extra\n", "INVALID_HEADER"),
        (HEADER + b"E001,2026-11-03\n", "INVALID_FILE"),
        (HEADER + b'"unclosed\n', "INVALID_FILE"),
        (HEADER + b"\xff", "INVALID_FILE"),
        (HEADER + FIRST.replace(b"11-03", b"02-30"), "INVALID_DATE"),
        (HEADER + FIRST.replace(b"480", b""), "MISSING_FIELD"),
        (HEADER + FIRST.replace(b"480", b"480.0"), "INVALID_MINUTES"),
        (HEADER + FIRST.replace(b"480", b"=480"), "INVALID_MINUTES"),
        (HEADER + FIRST.replace(b"480", b"1441"), "INVALID_MINUTES"),
        (HEADER + FIRST.replace(b"510", b"511"), "INCONSISTENT_ATTENDANCE"),
        (HEADER + FIRST * (MAX_ROWS + 1), "LIMIT_EXCEEDED"),
        (b" " * (MAX_BYTES + 1), "LIMIT_EXCEEDED"),
    ],
)
def test_csv_rejections(payload, reason):
    with pytest.raises(InvalidInput, match=reason):
        parse_csv(payload)


def test_csv_bom_reorder_and_preserve_code():
    payload = (
        b"\xef\xbb\xbfovertime_minutes,work_date,employee_code,worked_minutes,"
        b"scheduled_minutes,absence_minutes\r\n\r\n30,2026-11-03,0001,30,0,0\r\n"
    )
    assert parse_csv(payload) == [(3, ("0001", "2026-11-03", 0, 30, 0, 30))]


def test_empty_and_zero_denominator(database):
    assert metrics(database) == []
    import_csv(database, HEADER + b"E001,2026-11-03,0,30,0,30\n", "zero.csv")
    assert [row["absence_rate"] for row in metrics(database)] == [None, None]
