from datetime import date

import pytest
from streamlit.testing.v1 import AppTest

from src.analytics import dashboard
from src.database import ROOT, initialize
from src.importer import history, import_csv

HEADER = (ROOT / "data/jornada.csv").read_bytes().splitlines(keepends=True)[0]


@pytest.fixture
def database(tmp_path):
    path = tmp_path / "analytics.sqlite3"
    initialize(path)
    import_csv(path, HEADER + (
        b"E001,2026-01-31,100,50,50,0\n"
        b"E002,2026-01-31,400,400,0,0\n"
        b"E003,2026-03-01,0,30,0,30\n"
    ), "analytics.csv")
    return path


def test_weighted_totals_coverage_and_month_gap(database):
    before = history(database)
    rows, registered, months = dashboard(database)
    assert registered == 3
    assert rows[0]["records"] == rows[0]["employees_with_records"] == 3
    assert rows[0]["absence_rate"] == 10
    assert [(r["branch"], r["absence_rate"]) for r in rows[1:]] == [("A", 50), ("B", 0)]
    assert months == [
        {"month": "2026-01", "absence_rate": 10},
        {"month": "2026-02", "absence_rate": None},
        {"month": "2026-03", "absence_rate": None},
    ]
    assert history(database) == before


@pytest.mark.parametrize(("start", "end", "branch", "count", "registered"), [
    ("2026-01-31", "2026-01-31", None, 2, 3),
    (None, "2026-01-31", None, 2, 3),
    ("2026-03-01", None, None, 1, 3),
    (None, None, "A", 2, 2),
    ("2026-01-31", "2026-01-31", "B", 1, 1),
    ("2026-02-01", "2026-02-28", "A", 0, 2),
])
def test_inclusive_filters(database, start, end, branch, count, registered):
    rows, actual_registered, _ = dashboard(
        database, date.fromisoformat(start) if start else None,
        date.fromisoformat(end) if end else None, branch,
    )
    assert (rows[0]["records"] if rows else 0) == count
    assert actual_registered == registered


def test_zero_and_inverted_dates(database):
    rows, _, _ = dashboard(database, date(2026, 3, 1))
    assert rows[0]["absence_rate"] is None and rows[0]["overtime_hours"] == 0.5
    with pytest.raises(ValueError, match="data inicial"):
        dashboard(database, date(2026, 3, 1), date(2026, 1, 31))


def test_date_widgets_cover_persisted_dates(database, monkeypatch):
    monkeypatch.setattr("src.database.DEFAULT_DB", database)
    import_csv(database, HEADER + (
        b"E001,2000-01-01,480,480,0,0\n"
        b"E002,2070-01-01,480,420,60,0\n"
    ), "bounds.csv")
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
    assert not app.exception
    for widget in app.date_input:
        assert widget.value is None
        assert widget.proto.min <= "2000/01/01"
        assert widget.proto.max >= "2070/01/01"
