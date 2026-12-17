import csv
import hashlib
import io
import logging
import re
import sqlite3
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from time import monotonic
from zipfile import BadZipFile, ZipFile
from zlib import error as DecompressionError

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException

from src.database import connect
from src.validators import FIELDS, MINUTES, InvalidInput, normalize, normalize_date

MAX_BYTES = 10 * 1024 * 1024
MAX_ROWS = 10_000
logger = logging.getLogger(__name__)
UNSAFE_CELL_TEXT = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")


class DatabaseError(RuntimeError):
    pass


@dataclass(frozen=True)
class InputRow:
    number: int
    code: str | None
    date: str | None
    minutes: tuple | None
    reason: str | None


def parse_rows(records):
    _, header = next(records, (1, []))
    if not any(header):
        raise InvalidInput("EMPTY_FILE")
    if len(header) != len(FIELDS) or set(header) != set(FIELDS):
        raise InvalidInput("INVALID_HEADER")
    rows = []
    for number, cells in records:
        if all(cell is None or cell == "" for cell in cells):
            continue
        if len(rows) == MAX_ROWS:
            raise InvalidInput("LIMIT_EXCEEDED", number)
        if len(cells) != len(FIELDS):
            raise InvalidInput("INVALID_FILE", number)
        values = dict(zip(header, cells))
        code = values["employee_code"]
        try:
            normalized_code, date, *minutes = normalize(values, number)
            reason = None
            normalized_minutes = tuple(minutes)
        except InvalidInput as error:
            normalized_code = code
            date = normalize_date(values["work_date"])
            reason = error.code
            normalized_minutes = None
        if (not isinstance(normalized_code, str) or not normalized_code.strip()
                or len(normalized_code) > 32767 or UNSAFE_CELL_TEXT.search(normalized_code)):
            normalized_code = None
        rows.append(InputRow(number, normalized_code, date, normalized_minutes, reason))
    if not rows:
        raise InvalidInput("EMPTY_FILE")
    return rows


def csv_records(payload):
    reader = csv.reader(io.StringIO(payload.decode("utf-8-sig"), newline=""), strict=True)
    number = 1
    for cells in reader:
        yield number, cells
        number = reader.line_num + 1


def parse_csv(payload):
    if len(payload) > MAX_BYTES:
        raise InvalidInput("LIMIT_EXCEEDED")
    try:
        return parse_rows(csv_records(payload))
    except (UnicodeError, csv.Error):
        raise InvalidInput("INVALID_FILE") from None


def sheet_records(sheet):
    sheet.reset_dimensions()
    minute_columns = set()
    for number, cells in enumerate(sheet.iter_rows(), start=1):
        if any(cell.data_type == "f" and index not in minute_columns
               for index, cell in enumerate(cells)):
            raise InvalidInput("INVALID_FILE", number)
        values = [cell.value for cell in cells]
        while values and (values[-1] is None or values[-1] == ""):
            values.pop()
        if number == 1:
            minute_columns = {index for index, value in enumerate(values) if value in MINUTES}
        else:
            values.extend([None] * (len(FIELDS) - len(values)))
        yield number, values


def parse_xlsx(payload):
    if len(payload) > MAX_BYTES:
        raise InvalidInput("LIMIT_EXCEEDED")
    try:
        with ZipFile(io.BytesIO(payload)) as archive:
            names = {name.lower() for name in archive.namelist()}
            types = archive.read("[Content_Types].xml").lower()
            if (any(name.endswith("vbaproject.bin") for name in names)
                    or b"macroenabled" in types or b"vbaproject" in types):
                raise InvalidInput("INVALID_FILE")
        workbook = load_workbook(io.BytesIO(payload), read_only=True, data_only=False, keep_links=False)
        try:
            if workbook.sheetnames != ["attendance"]:
                raise InvalidInput("INVALID_FILE")
            return parse_rows(sheet_records(workbook["attendance"]))
        finally:
            workbook.close()
    except InvalidInput:
        raise
    except (
        OSError, ValueError, KeyError, TypeError, SyntaxError,
        BadZipFile, DecompressionError, InvalidFileException,
    ):
        raise InvalidInput("INVALID_FILE") from None


SUMMARY = """
SELECT l.id, l.filename, l.imported_at, l.status,
       COALESCE(r.total, a.total, 0) AS total,
       COALESCE(r.accepted, a.total, 0) AS accepted,
       COALESCE(r.duplicates, 0) AS duplicates,
       COALESCE(r.rejected, 0) AS rejected,
       r.total IS NOT NULL AS has_details
FROM import_logs AS l
LEFT JOIN (
    SELECT import_id, COUNT(*) AS total,
           SUM(outcome = 'ACCEPTED') AS accepted,
           SUM(outcome = 'DUPLICATE') AS duplicates,
           SUM(outcome = 'REJECTED') AS rejected
    FROM import_results GROUP BY import_id
) AS r ON r.import_id = l.id
LEFT JOIN (
    SELECT import_id, COUNT(*) AS total FROM attendance GROUP BY import_id
) AS a ON a.import_id = l.id
"""


def history(path):
    with connect(path) as db:
        return [dict(row) for row in db.execute(SUMMARY + " ORDER BY l.id DESC")]


def result_lines(db, batch):
    return [dict(row) for row in db.execute(
        """SELECT row_number, outcome, reason_code, employee_code, work_date, attendance_id
           FROM import_results WHERE import_id = ? ORDER BY row_number""",
        (batch,),
    )]


def details(path, batch):
    with connect(path) as db:
        return result_lines(db, batch)


def classify(db, rows):
    employees = {row["employee_code"]: row["id"] for row in db.execute("SELECT * FROM employees")}
    results = {}
    groups = defaultdict(list)
    for row in rows:
        reason = row.reason
        if reason is None and row.code not in employees:
            reason = "UNKNOWN_EMPLOYEE"
        if reason:
            results[row.number] = ("REJECTED", reason, None)
        else:
            groups[employees[row.code], row.date].append(row)
    return results, groups


def save_results(db, batch, rows, results, groups):
    for key, group in groups.items():
        existing = db.execute(
            """SELECT id, scheduled_minutes, worked_minutes, absence_minutes, overtime_minutes
               FROM attendance WHERE employee_id = ? AND work_date = ?""", key
        ).fetchone()
        if existing:
            fact, *minutes = existing
            for row in group:
                if row.minutes == tuple(minutes):
                    results[row.number] = ("DUPLICATE", "DUPLICATE", fact)
                else:
                    results[row.number] = ("REJECTED", "CONFLICT_EXISTING", None)
        elif len({row.minutes for row in group}) > 1:
            for row in group:
                results[row.number] = ("REJECTED", "CONFLICT_IN_FILE", None)
        else:
            first, *duplicates = group
            fact = db.execute(
                """INSERT INTO attendance (
                    employee_id, work_date, scheduled_minutes, worked_minutes,
                    absence_minutes, overtime_minutes, import_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?)""", (*key, *first.minutes, batch)
            ).lastrowid
            results[first.number] = ("ACCEPTED", None, fact)
            for row in duplicates:
                results[row.number] = ("DUPLICATE", "DUPLICATE", fact)

    db.executemany(
        """INSERT INTO import_results (
            import_id, row_number, employee_code, work_date, outcome, reason_code, attendance_id
        ) VALUES (?, ?, ?, ?, ?, ?, ?)""",
        ((batch, row.number, row.code, row.date, *results[row.number]) for row in rows),
    )
    if any(outcome == "REJECTED" for outcome, _, _ in results.values()):
        db.execute("UPDATE import_logs SET status = 'COMPLETED_WITH_REJECTIONS' WHERE id = ?", (batch,))


def import_file(path, payload, filename, parser):
    started = monotonic()
    basename = filename.replace("\\", "/").rsplit("/", 1)[-1]
    safe_name = re.sub(r"[^\w .-]", "_", basename)[:200].strip(" .") or "jornada"
    try:
        rows = parser(payload)
        file_hash = hashlib.sha256(payload).hexdigest()
        with connect(path) as db, db:
            db.execute("BEGIN IMMEDIATE")
            existing = db.execute("SELECT id FROM import_logs WHERE file_hash = ?", (file_hash,)).fetchone()
            if existing:
                batch = existing["id"]
            else:
                results, groups = classify(db, rows)
                batch = db.execute(
                    """INSERT INTO import_logs (file_hash, filename, imported_at, status)
                       VALUES (?, ?, ?, 'COMPLETED')""",
                    (file_hash, safe_name, datetime.now(UTC).isoformat()),
                ).lastrowid
                save_results(db, batch, rows, results, groups)
            summary = dict(db.execute(SUMMARY + " WHERE l.id = ?", (batch,)).fetchone())
    except InvalidInput as error:
        logger.info("import rejected code=%s line=%s duration=%.3fs",
                    error.code, error.line, monotonic() - started)
        raise
    except sqlite3.Error as error:
        logger.error("import failed code=DATABASE_ERROR type=%s duration=%.3fs",
                     type(error).__name__, monotonic() - started)
        raise DatabaseError("DATABASE_ERROR") from error
    logger.info("import %s batch=%s accepted=%s duplicates=%s rejected=%s duration=%.3fs",
                summary["status"], batch, summary["accepted"], summary["duplicates"],
                summary["rejected"], monotonic() - started)
    return {**summary, "replay": existing is not None}


def import_csv(path, payload, filename):
    return import_file(path, payload, filename, parse_csv)


def import_xlsx(path, payload, filename):
    return import_file(path, payload, filename, parse_xlsx)
