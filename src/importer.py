import csv
import hashlib
import io
import logging
import re
import sqlite3
from datetime import UTC, datetime
from time import monotonic

from src.database import connect
from src.validators import FIELDS, InvalidInput, normalize

MAX_BYTES = 10 * 1024 * 1024
MAX_ROWS = 10_000
logger = logging.getLogger(__name__)


class DatabaseError(RuntimeError):
    pass


def parse_csv(payload):
    if len(payload) > MAX_BYTES:
        raise InvalidInput("LIMIT_EXCEEDED")
    try:
        reader = csv.reader(io.StringIO(payload.decode("utf-8-sig"), newline=""), strict=True)
        header = next(reader, [])
        if not any(header):
            raise InvalidInput("EMPTY_FILE")
        if len(header) != len(FIELDS) or set(header) != set(FIELDS):
            raise InvalidInput("INVALID_HEADER")
        rows = []
        line = reader.line_num + 1
        for row in reader:
            if any(row):
                if len(row) != len(FIELDS):
                    raise InvalidInput("INVALID_FILE", line)
                if len(rows) == MAX_ROWS:
                    raise InvalidInput("LIMIT_EXCEEDED", line)
                rows.append((line, normalize(dict(zip(header, row)), line)))
            line = reader.line_num + 1
    except (UnicodeError, csv.Error):
        raise InvalidInput("INVALID_FILE") from None
    if not rows:
        raise InvalidInput("EMPTY_FILE")
    return rows


def import_csv(path, payload, filename):
    started = monotonic()
    try:
        rows = parse_csv(payload)
        file_hash = hashlib.sha256(payload).hexdigest()
        basename = filename.replace("\\", "/").rsplit("/", 1)[-1]
        safe_name = re.sub(r"[^\w .-]", "_", basename)[:200].strip(" .") or "jornada.csv"
        with connect(path) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM import_logs WHERE file_hash = ?", (file_hash,)).fetchone():
                raise InvalidInput("DUPLICATE")
            employees = {
                row["employee_code"]: row["id"]
                for row in db.execute("SELECT employee_code, id FROM employees")
            }
            facts = []
            seen = set()
            for line, (code, work_date, *minutes) in rows:
                if code not in employees:
                    raise InvalidInput("UNKNOWN_EMPLOYEE", line)
                key = employees[code], work_date
                existing = db.execute(
                    """SELECT scheduled_minutes, worked_minutes, absence_minutes, overtime_minutes
                       FROM attendance WHERE employee_id = ? AND work_date = ?""",
                    key,
                ).fetchone()
                if existing is not None:
                    reason = "DUPLICATE" if tuple(existing) == tuple(minutes) else "CONFLICT_EXISTING"
                    raise InvalidInput(reason, line)
                if key in seen:
                    raise InvalidInput("DUPLICATE", line)
                seen.add(key)
                facts.append((*key, *minutes))
            batch = db.execute(
                """INSERT INTO import_logs (file_hash, filename, imported_at, status)
                   VALUES (?, ?, ?, 'COMPLETED')""",
                (file_hash, safe_name, datetime.now(UTC).isoformat()),
            ).lastrowid
            db.executemany(
                """INSERT INTO attendance (
                       employee_id, work_date, scheduled_minutes, worked_minutes,
                       absence_minutes, overtime_minutes, import_id
                   ) VALUES (?, ?, ?, ?, ?, ?, ?)""",
                ((*fact, batch) for fact in facts),
            )
    except InvalidInput as error:
        logger.info("import rejected code=%s line=%s duration=%.3fs",
                    error.code, error.line, monotonic() - started)
        raise
    except sqlite3.Error as error:
        logger.error("import failed code=DATABASE_ERROR type=%s duration=%.3fs",
                     type(error).__name__, monotonic() - started)
        raise DatabaseError("DATABASE_ERROR") from error
    logger.info("import completed batch=%s accepted=%s duration=%.3fs",
                batch, len(facts), monotonic() - started)
    return batch, len(facts)
