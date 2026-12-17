import io
from datetime import date

from openpyxl import load_workbook

from src.analytics import dashboard
from src.database import ROOT, initialize
from src.exporter import METRIC_FIELDS, export_xlsx
from src.importer import details, import_csv


def test_export_matches_sql_and_quality(tmp_path):
    path = tmp_path / "export.sqlite3"
    initialize(path)
    data = (ROOT / "data/jornada-mista.csv").read_bytes().replace(b"E999", b"=1+1")
    summary = import_csv(path, data, "=1+1.csv")
    before = details(path, summary["id"])
    day = date(2026, 11, 3)
    payload = export_xlsx(path, day, day, "B", batch=summary["id"])
    book = load_workbook(io.BytesIO(payload))
    assert book.sheetnames == ["Resumo", "Registros", "Qualidade"]
    rows, _, _ = dashboard(path, day, day, "B")
    assert list(book["Resumo"].values) == [
        METRIC_FIELDS,
        *(tuple(row[field] if field != "branch" else row[field] or "Total"
                for field in METRIC_FIELDS) for row in rows),
    ]
    assert list(book["Registros"].values)[1:] == [
        ("B", "E002", "2026-11-03", 480, 420, 60, 0),
    ]
    quality = book["Qualidade"]
    assert quality["B2"].value == summary["filename"] and quality["B2"].data_type == "s"
    assert tuple(cell.value for cell in quality[2][4:]) == (7, 2, 1, 4)
    assert [row[:6] for row in list(quality.values)[3:]] == [tuple(row.values()) for row in before]
    assert quality["D7"].value == "=1+1" and quality["D7"].data_type == "s"
    assert not any(cell.data_type == "f" for sheet in book for row in sheet for cell in row)
    assert details(path, summary["id"]) == before


def test_empty_export(tmp_path):
    path = tmp_path / "empty.sqlite3"
    initialize(path)
    book = load_workbook(io.BytesIO(export_xlsx(path)))
    assert book.sheetnames == ["Resumo", "Registros"]
    assert book["Resumo"]["H2"].value == "N/D"
    assert book["Registros"].max_row == 1


def test_invalid_xml_text_can_be_reported_in_workbook(tmp_path):
    path = tmp_path / "control.sqlite3"
    initialize(path)
    data = (ROOT / "data/jornada-mista.csv").read_bytes().replace(b"E999", b"E\x00999")
    summary = import_csv(path, data, "control.csv")
    book = load_workbook(io.BytesIO(export_xlsx(path, batch=summary["id"])))
    assert book["Qualidade"]["C7"].value == "UNKNOWN_EMPLOYEE"
    assert book["Qualidade"]["D7"].value is None
