from datetime import date

from src.database import ROOT, connect

FILTERED = (ROOT / "sql/filtered.sql").read_text(encoding="utf-8")
METRICS = FILTERED + (ROOT / "sql/metrics.sql").read_text(encoding="utf-8")
MONTHLY = FILTERED + """
SELECT substr(work_date, 1, 7) AS month,
       100.0 * SUM(absence_minutes) / NULLIF(SUM(scheduled_minutes), 0) AS absence_rate
FROM facts GROUP BY month ORDER BY month
"""


def filters(start=None, end=None, branch=None):
    if start is not None and end is not None and start > end:
        raise ValueError("A data inicial deve ser anterior ou igual à data final.")
    return {
        "start": start.isoformat() if start else None,
        "end": end.isoformat() if end else None,
        "branch": branch,
    }


def metric_rows(db, params):
    return [dict(row) for row in db.execute(METRICS, params)]


def metrics(path, start=None, end=None, branch=None):
    with connect(path) as db:
        return metric_rows(db, filters(start, end, branch))


def monthly_series(db, params):
    observed = {row["month"]: row["absence_rate"] for row in db.execute(MONTHLY, params)}
    if not observed:
        return []
    start = params["start"][:7] if params["start"] else min(observed)
    end = params["end"][:7] if params["end"] else max(observed)
    first, last = date.fromisoformat(start + "-01"), date.fromisoformat(end + "-01")
    series = []
    for index in range(first.year * 12 + first.month - 1, last.year * 12 + last.month):
        year, month = divmod(index, 12)
        key = f"{year:04d}-{month + 1:02d}"
        series.append({"month": key, "absence_rate": observed.get(key)})
    return series


def work_date_bounds(path):
    with connect(path) as db:
        earliest, latest = db.execute(
            "SELECT MIN(work_date), MAX(work_date) FROM attendance"
        ).fetchone()
    if earliest is None:
        return None, None
    return date.fromisoformat(earliest), date.fromisoformat(latest)


def branches(path):
    with connect(path) as db:
        return [row["code"] for row in db.execute("SELECT code FROM branches ORDER BY code")]


def dashboard(path, start=None, end=None, branch=None):
    params = filters(start, end, branch)
    with connect(path) as db, db:
        db.execute("BEGIN")
        rows = metric_rows(db, params)
        registered = db.execute(
            FILTERED + "SELECT COUNT(*) FROM scoped_employees", params
        ).fetchone()[0]
        return rows, registered, monthly_series(db, params)
