import io
import sqlite3
from datetime import datetime
from struct import unpack_from
from zipfile import ZipFile
from zlib import error as DecompressionError

import pytest
from openpyxl import Workbook
from openpyxl.styles import Font

from src.analytics import metrics
from src.database import ROOT, connect, initialize
from src.importer import DatabaseError, details, history, import_csv, import_xlsx
from src.validators import FIELDS, InvalidInput

MIXED = (ROOT / "data/jornada-mista.csv").read_bytes()
HEADER, FIRST, SECOND, *_ = MIXED.splitlines(keepends=True)


@pytest.fixture
def database(tmp_path):
    path = tmp_path / "test.sqlite3"
    initialize(path)
    return path


def workbook(rows, title="attendance", *, styled_extra=False):
    book = Workbook()
    book.active.title = title
    for row in [FIELDS, *rows]:
        book.active.append(row)
    if styled_extra:
        for address in ("G1", "G2"):
            book.active[address].font = Font(bold=True)
    stream = io.BytesIO()
    book.save(stream)
    return stream.getvalue()


def test_mixed_oracle_and_replay(database):
    summary = import_csv(database, MIXED, "mista.csv")
    assert [summary[key] for key in ("total", "accepted", "duplicates", "rejected")] == [7, 2, 1, 4]
    assert summary["status"] == "COMPLETED_WITH_REJECTIONS"
    rows = details(database, summary["id"])
    assert [(r["row_number"], r["reason_code"], r["attendance_id"]) for r in rows] == [
        (2, None, 1), (3, None, 2), (4, "DUPLICATE", 1), (5, "UNKNOWN_EMPLOYEE", None),
        (6, "INVALID_MINUTES", None), (7, "CONFLICT_IN_FILE", None),
        (8, "CONFLICT_IN_FILE", None),
    ]
    before = metrics(database)
    assert tuple(before[0].values()) == (None, 2, 2, 16, 15.5, 1, 0.5, 6.25)
    assert import_csv(database, MIXED, "renamed.csv") == {**summary, "replay": True}
    assert history(database) == [{key: value for key, value in summary.items() if key != "replay"}]
    assert metrics(database) == before


def test_existing_and_logical_duplicate(database):
    import_csv(database, HEADER + FIRST, "original.csv")
    replacement = FIRST.replace(b"510,0,30", b"500,0,20")
    result = import_csv(database, HEADER + replacement + FIRST, "different.csv")
    assert (result["accepted"], result["duplicates"], result["rejected"]) == (0, 1, 1)
    assert [(r["reason_code"], r["attendance_id"]) for r in details(database, result["id"])] == [
        ("CONFLICT_EXISTING", None), ("DUPLICATE", 1),
    ]


@pytest.mark.parametrize("reverse", [False, True])
def test_new_key_conflict_is_order_independent(database, reverse):
    rows = [FIRST, FIRST.replace(b"510,0,30", b"500,0,20")]
    if reverse:
        rows.reverse()
    result = import_csv(database, HEADER + b"".join(rows), "conflict.csv")
    assert result["accepted"] == 0 and result["rejected"] == 2
    assert {row["reason_code"] for row in details(database, result["id"])} == {"CONFLICT_IN_FILE"}


@pytest.mark.parametrize(("old", "new", "reason"), [
    (b"11-03", b"02-30", "INVALID_DATE"),
    (b"480", b"", "MISSING_FIELD"),
    (b"480", b"480.0", "INVALID_MINUTES"),
    (b"480", b"=480", "INVALID_MINUTES"),
    (b"480", b"1441", "INVALID_MINUTES"),
    (b"510", b"511", "INCONSISTENT_ATTENDANCE"),
])
def test_invalid_before_valid(database, old, new, reason):
    summary = import_csv(database, HEADER + FIRST.replace(old, new) + FIRST, "partial.csv")
    assert (summary["accepted"], summary["duplicates"], summary["rejected"]) == (1, 0, 1)
    assert [row["reason_code"] for row in details(database, summary["id"])] == [reason, None]


def test_xlsx_matches_csv(database, tmp_path):
    other = tmp_path / "csv.sqlite3"
    initialize(other)
    rows = [
        ("E001", datetime(2026, 11, 3), 480, "510", 0, 30),
        ("E002", "2026-11-03", 480, 420, 60, 0),
    ]
    assert import_xlsx(database, workbook(rows), "demo.xlsx")["accepted"] == 2
    import_csv(other, HEADER + FIRST + SECOND, "demo.csv")
    assert metrics(database) == metrics(other)


@pytest.mark.parametrize("bad", [
    b"not a workbook",
    workbook([("=1+1", "2026-11-03", 480, 480, 0, 0)]),
    workbook([], title="wrong"),
])
def test_invalid_xlsx_creates_no_batch(database, bad):
    with pytest.raises(InvalidInput, match="INVALID_FILE"):
        import_xlsx(database, bad, "invalid.xlsx")
    assert history(database) == []


def test_xlsx_formula_minutes_reject_only_affected_row(database):
    payload = workbook([
        ("E001", "2026-11-03", 480, 510, 0, 30),
        (),
        ("E002", "2026-11-03", 480, "=480", 0, 0),
    ])
    result = import_xlsx(database, payload, "formula.xlsx")
    assert result["status"] == "COMPLETED_WITH_REJECTIONS"
    assert (result["total"], result["accepted"], result["rejected"]) == (2, 1, 1)
    rows = details(database, result["id"])
    assert [(r["row_number"], r["outcome"], r["reason_code"]) for r in rows] == [
        (2, "ACCEPTED", None), (4, "REJECTED", "INVALID_MINUTES"),
    ]
    assert rows[1]["attendance_id"] is None
    assert import_xlsx(database, payload, "replay.xlsx") == {**result, "replay": True}
    assert metrics(database)[0]["records"] == 1


def test_xlsx_ignores_styled_extra_cells_and_keeps_missing_fields(database):
    payload = workbook([
        ("E001", "2026-11-03", 480, 510, 0, 30),
        (),
        ("E002", "2026-11-03", 480, 480, 0, None),
    ], styled_extra=True)
    result = import_xlsx(database, payload, "styled.xlsx")
    assert (result["accepted"], result["rejected"]) == (1, 1)
    rows = details(database, result["id"])
    assert [(r["row_number"], r["reason_code"]) for r in rows] == [
        (2, None), (4, "MISSING_FIELD"),
    ]


def test_xlsx_extra_value_is_structural_error(database):
    payload = workbook([("E001", "2026-11-03", 480, 480, 0, 0, 0)], styled_extra=True)
    with pytest.raises(InvalidInput, match="INVALID_FILE"):
        import_xlsx(database, payload, "extra.xlsx")
    assert history(database) == []
    assert metrics(database) == []
    assert details(database, 1) == []


def damaged_workbook(payload):
    data = bytearray(payload)
    with ZipFile(io.BytesIO(data)) as archive:
        member = archive.getinfo("xl/worksheets/sheet1.xml")
    name_size, extra_size = unpack_from("<HH", data, member.header_offset + 26)
    compressed_start = member.header_offset + 30 + name_size + extra_size
    # BTYPE 3 is reserved in DEFLATE and triggers a decompression error.
    data[compressed_start] = 0b111
    return bytes(data)


def test_xlsx_decompression_error_preserves_database(database):
    batch = import_csv(database, MIXED, "existing.csv")["id"]
    before = history(database), metrics(database), details(database, batch)
    payload = damaged_workbook(workbook([("E001", "2026-11-04", 480, 480, 0, 0)]))
    with ZipFile(io.BytesIO(payload)) as archive, pytest.raises(DecompressionError):
        archive.read("xl/worksheets/sheet1.xml")
    with pytest.raises(InvalidInput, match="INVALID_FILE"):
        import_xlsx(database, payload, "damaged.xlsx")
    assert (history(database), metrics(database), details(database, batch)) == before
    assert details(database, batch + 1) == []


def test_rollback_after_first_result(database):
    with connect(database) as db:
        db.execute("""CREATE TRIGGER fail_result BEFORE INSERT ON import_results
                      WHEN NEW.row_number = 3
                      BEGIN SELECT RAISE(ABORT, 'test'); END""")
    with pytest.raises(DatabaseError):
        import_csv(database, MIXED, "mixed.csv")
    assert history(database) == []
    assert metrics(database) == []
    assert details(database, 1) == []
    with connect(database) as db:
        db.execute("DROP TRIGGER fail_result")
    assert import_csv(database, MIXED, "mixed.csv")["accepted"] == 2


def test_result_link_constraint(database):
    result = import_csv(database, MIXED, "mixed.csv")
    with connect(database) as db, pytest.raises(sqlite3.IntegrityError):
        db.execute(
            "INSERT INTO import_results (import_id, row_number, outcome) VALUES (?, 99, 'ACCEPTED')",
            (result["id"],),
        )
