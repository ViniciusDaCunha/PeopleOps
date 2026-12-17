from io import BytesIO

from openpyxl import Workbook
from openpyxl.cell import WriteOnlyCell

from src.analytics import FILTERED, filters, metric_rows
from src.database import connect
from src.importer import SUMMARY, result_lines

METRIC_FIELDS = (
    "branch", "records", "employees_with_records", "scheduled_hours", "worked_hours",
    "absence_hours", "overtime_hours", "absence_rate",
)
RECORD_FIELDS = (
    "branch", "employee_code", "work_date", "scheduled_minutes", "worked_minutes",
    "absence_minutes", "overtime_minutes",
)
QUALITY_FIELDS = (
    "row_number", "outcome", "reason_code", "employee_code", "work_date", "attendance_id",
)


def write_row(sheet, values):
    cells = []
    for value in values:
        cell = WriteOnlyCell(sheet, value=value)
        if isinstance(value, str):
            cell.data_type = "s"
        cells.append(cell)
    sheet.append(cells)


def export_xlsx(path, start=None, end=None, branch=None, batch=None):
    params = filters(start, end, branch)
    with connect(path) as db, db:
        db.execute("BEGIN")
        metrics = metric_rows(db, params)
        records = db.execute(
            FILTERED + """
            SELECT branch, employee_code, work_date, scheduled_minutes, worked_minutes,
                   absence_minutes, overtime_minutes
            FROM facts ORDER BY work_date, employee_code
            """, params,
        ).fetchall()
        quality_summary = None
        if batch is not None:
            quality_summary = db.execute(SUMMARY + " WHERE l.id = ?", (batch,)).fetchone()
            if quality_summary is None:
                raise ValueError("Lote de qualidade não encontrado.")
            quality_rows = result_lines(db, batch)

    book = Workbook(write_only=True)
    summary_sheet = book.create_sheet("Resumo")
    write_row(summary_sheet, METRIC_FIELDS)
    for row in metrics:
        write_row(summary_sheet, [
            (row[field] or "Total") if field == "branch"
            else ("N/D" if row[field] is None else row[field])
            for field in METRIC_FIELDS
        ])
    if not metrics:
        write_row(summary_sheet, ["Total", 0, 0, "N/D", "N/D", "N/D", "N/D", "N/D"])

    record_sheet = book.create_sheet("Registros")
    write_row(record_sheet, RECORD_FIELDS)
    for record in records:
        write_row(record_sheet, list(record))

    if quality_summary is not None:
        quality = book.create_sheet("Qualidade")
        fields = ("id", "filename", "imported_at", "status", "total", "accepted", "duplicates", "rejected")
        write_row(quality, fields)
        write_row(quality, [quality_summary[field] for field in fields])
        if not quality_summary["has_details"]:
            write_row(quality, ["Lote anterior ao histórico por linha."])
        write_row(quality, QUALITY_FIELDS)
        for row in quality_rows:
            write_row(quality, [row[field] for field in QUALITY_FIELDS])

    stream = BytesIO()
    book.save(stream)
    return stream.getvalue()
