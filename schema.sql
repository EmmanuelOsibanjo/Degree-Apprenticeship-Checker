DROP TABLE IF EXISTS apprenticeships;
DROP TABLE IF EXISTS employers;

CREATE TABLE employers (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE apprenticeships (
    id          INTEGER PRIMARY KEY,
    employer_id INTEGER NOT NULL REFERENCES employers(id),
    role        TEXT NOT NULL,
    category    TEXT NOT NULL,
    location    TEXT NOT NULL,
    salary      REAL CHECK (salary IS NULL OR salary > 0),
    posted      TEXT,   -- dates are stored as YYYY-MM-DD so they sort correctly
    closing     TEXT,
    url         TEXT
);