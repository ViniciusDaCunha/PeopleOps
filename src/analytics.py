from src.database import ROOT, connect

METRICS = (ROOT / "sql/metrics.sql").read_text(encoding="utf-8")


def metrics(path):
    with connect(path) as db:
        return [dict(row) for row in db.execute(METRICS)]
