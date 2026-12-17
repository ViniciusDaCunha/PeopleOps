CREATE TABLE IF NOT EXISTS branches (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY,
    employee_code TEXT NOT NULL UNIQUE,
    branch_id INTEGER NOT NULL REFERENCES branches(id)
);
CREATE TABLE IF NOT EXISTS import_logs (
    id INTEGER PRIMARY KEY,
    file_hash TEXT NOT NULL UNIQUE,
    filename TEXT NOT NULL,
    imported_at TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('COMPLETED', 'COMPLETED_WITH_REJECTIONS'))
);
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY,
    employee_id INTEGER NOT NULL REFERENCES employees(id),
    work_date TEXT NOT NULL CHECK (
        work_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
        AND substr(work_date, 1, 4) <> '0000'
        AND date(work_date, '+0 days') IS work_date
    ),
    scheduled_minutes INTEGER NOT NULL CHECK (
        typeof(scheduled_minutes) = 'integer' AND scheduled_minutes BETWEEN 0 AND 1440
    ),
    worked_minutes INTEGER NOT NULL CHECK (
        typeof(worked_minutes) = 'integer' AND worked_minutes BETWEEN 0 AND 1440
    ),
    absence_minutes INTEGER NOT NULL CHECK (
        typeof(absence_minutes) = 'integer' AND absence_minutes BETWEEN 0 AND 1440
    ),
    overtime_minutes INTEGER NOT NULL CHECK (
        typeof(overtime_minutes) = 'integer' AND overtime_minutes BETWEEN 0 AND 1440
    ),
    import_id INTEGER NOT NULL REFERENCES import_logs(id),
    UNIQUE (employee_id, work_date),
    CHECK (absence_minutes <= scheduled_minutes),
    CHECK (overtime_minutes <= worked_minutes),
    CHECK (worked_minutes = scheduled_minutes - absence_minutes + overtime_minutes)
);
CREATE TABLE IF NOT EXISTS import_results (
    import_id INTEGER NOT NULL REFERENCES import_logs(id),
    row_number INTEGER NOT NULL CHECK (typeof(row_number) = 'integer' AND row_number >= 2),
    outcome TEXT NOT NULL CHECK (outcome IN ('ACCEPTED', 'DUPLICATE', 'REJECTED')),
    reason_code TEXT,
    employee_code TEXT,
    work_date TEXT,
    attendance_id INTEGER REFERENCES attendance(id),
    PRIMARY KEY (import_id, row_number),
    CHECK ((outcome = 'REJECTED') = (attendance_id IS NULL)),
    CHECK ((outcome = 'ACCEPTED') = (reason_code IS NULL))
);
PRAGMA user_version = 2;
