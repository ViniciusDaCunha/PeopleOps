import re
from datetime import date

MINUTES = "scheduled_minutes", "worked_minutes", "absence_minutes", "overtime_minutes"
FIELDS = ("employee_code", "work_date", *MINUTES)


class InvalidInput(ValueError):
    def __init__(self, code, line=None):
        super().__init__(code)
        self.code = code
        self.line = line


def normalize(values, line):
    if any(not values[field].strip() for field in FIELDS):
        raise InvalidInput("MISSING_FIELD", line)
    work_date = values["work_date"]
    try:
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", work_date):
            raise ValueError
        date.fromisoformat(work_date)
    except ValueError:
        raise InvalidInput("INVALID_DATE", line) from None

    minutes = []
    for field in MINUTES:
        value = values[field]
        if not re.fullmatch(r"[0-9]+", value):
            raise InvalidInput("INVALID_MINUTES", line)
        digits = value.lstrip("0") or "0"
        if len(digits) > 4 or int(digits) > 1440:
            raise InvalidInput("INVALID_MINUTES", line)
        minutes.append(int(digits))

    scheduled, worked, absence, overtime = minutes
    if absence > scheduled or overtime > worked or worked != scheduled - absence + overtime:
        raise InvalidInput("INCONSISTENT_ATTENDANCE", line)
    return values["employee_code"], work_date, *minutes
