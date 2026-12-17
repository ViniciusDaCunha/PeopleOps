import re
from datetime import date, datetime, time

MINUTES = "scheduled_minutes", "worked_minutes", "absence_minutes", "overtime_minutes"
FIELDS = ("employee_code", "work_date", *MINUTES)


class InvalidInput(ValueError):
    def __init__(self, code, line=None):
        super().__init__(code)
        self.code = code
        self.line = line


def normalize_date(value):
    if isinstance(value, datetime):
        return value.date().isoformat() if value.time() == time.min else None
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        try:
            return date.fromisoformat(value).isoformat()
        except ValueError:
            return None
    return None


def normalize_minutes(value, line):
    if type(value) in (int, float):
        if 0 <= value <= 1440 and value == int(value):
            return int(value)
    elif isinstance(value, str) and re.fullmatch(r"[0-9]+", value):
        digits = value.lstrip("0") or "0"
        if len(digits) <= 4 and int(digits) <= 1440:
            return int(digits)
    raise InvalidInput("INVALID_MINUTES", line)


def normalize(values, line):
    if any(value is None or isinstance(value, str) and not value.strip()
           for value in values.values()):
        raise InvalidInput("MISSING_FIELD", line)
    if not isinstance(values["employee_code"], str):
        raise InvalidInput("UNKNOWN_EMPLOYEE", line)
    work_date = normalize_date(values["work_date"])
    if work_date is None:
        raise InvalidInput("INVALID_DATE", line)
    minutes = tuple(normalize_minutes(values[field], line) for field in MINUTES)
    scheduled, worked, absence, overtime = minutes
    if absence > scheduled or overtime > worked or worked != scheduled - absence + overtime:
        raise InvalidInput("INCONSISTENT_ATTENDANCE", line)
    return values["employee_code"], work_date, *minutes
