"""Apprenticeship Deadline Tracker.

python tracker.py load                  build the database from apprenticeships.csv
python tracker.py closing [--days 30]   roles closing soon
python tracker.py salary                salary by category
python tracker.py location Bristol      roles in a place
python tracker.py charts                save two charts as PNG files
"""
import argparse
import csv
import sqlite3
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).parent
DB = HERE / "apprenticeships.db"

BASE = """SELECT e.name, a.role, a.location, a.closing, a.salary
          FROM apprenticeships a JOIN employers e ON e.id = a.employer_id"""


def connect():
    db = sqlite3.connect(DB)
    db.execute("PRAGMA foreign_keys = ON")
    return db


def load(db, csv_path=HERE / "apprenticeships.csv"):
    """Rebuild both tables. Blank cells become NULL; bad dates stop the load."""
    db.executescript((HERE / "schema.sql").read_text())
    with db, open(csv_path, newline="", encoding="utf-8-sig") as f:
        count = 0
        for row in csv.DictReader(f):
            row = {k: (v or "").strip() or None for k, v in row.items()}
            for key in ("posted", "closing"):
                if row[key]:
                    date.fromisoformat(row[key])  # raises ValueError if invalid
            db.execute("INSERT OR IGNORE INTO employers (name) VALUES (?)",
                       (row["employer"],))
            row["salary"] = float(row["salary"]) if row["salary"] else None
            db.execute("""INSERT INTO apprenticeships
                (employer_id, role, category, location, salary, posted, closing, url)
                VALUES ((SELECT id FROM employers WHERE name = :employer),
                        :role, :category, :location, :salary, :posted, :closing, :url)""",
                       row)
            count += 1
    return count


def closing_soon(db, days, today=None):
    today = today or date.today()
    return db.execute(BASE + " WHERE a.closing BETWEEN ? AND ? ORDER BY a.closing",
                      (today.isoformat(), (today + timedelta(days)).isoformat())).fetchall()


def by_location(db, place):
    return db.execute(BASE + " WHERE a.location LIKE ? ORDER BY a.closing",
                      (f"%{place}%",)).fetchall()


def salary_by_category(db):
    return db.execute("""SELECT category, COUNT(salary), ROUND(AVG(salary)),
                                MIN(salary), MAX(salary)
                         FROM apprenticeships GROUP BY category""").fetchall()


def show(rows):
    if not rows:
        print("No matching roles.")
    for name, role, location, close, salary in rows:
        pay = f"£{salary:,.0f}" if salary else "not stated"
        print(f"{close or 'date unknown':<12} {name} | {role} | {location} | {pay}")


def charts(db):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    pay = db.execute("""SELECT e.name, MAX(a.salary) FROM apprenticeships a
                        JOIN employers e ON e.id = a.employer_id
                        WHERE a.salary IS NOT NULL
                        GROUP BY e.name ORDER BY MAX(a.salary)""").fetchall()
    plt.figure(figsize=(8, 6))
    plt.barh([p[0] for p in pay], [p[1] for p in pay])
    plt.title("Highest advertised salary by employer")
    plt.xlabel("£ per year")
    plt.tight_layout()
    plt.savefig(HERE / "salaries.png", dpi=150)
    plt.close()

    months = db.execute("""SELECT substr(closing, 1, 7) AS month, COUNT(*)
                           FROM apprenticeships WHERE closing IS NOT NULL
                           GROUP BY month ORDER BY month""").fetchall()
    plt.figure(figsize=(8, 4))
    plt.bar([m[0] for m in months], [m[1] for m in months])
    plt.title("Closing dates by month")
    plt.ylabel("Roles")
    plt.tight_layout()
    plt.savefig(HERE / "deadlines.png", dpi=150)
    plt.close()
    print("Saved salaries.png and deadlines.png")


def main():
    parser = argparse.ArgumentParser(description="Track degree apprenticeship deadlines.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("load")
    sub.add_parser("closing").add_argument("--days", type=int, default=30)
    sub.add_parser("salary")
    sub.add_parser("location").add_argument("place")
    sub.add_parser("charts")
    args = parser.parse_args()

    if args.command != "load" and not DB.exists():
        parser.error("run 'python tracker.py load' first")

    with closing(connect()) as db:
        if args.command == "load":
            print(f"Loaded {load(db)} roles")
        elif args.command == "closing":
            show(closing_soon(db, args.days))
        elif args.command == "location":
            show(by_location(db, args.place))
        elif args.command == "salary":
            for cat, n, avg, low, high in salary_by_category(db):
                print(f"{cat}: {n} roles with pay, average £{avg:,.0f} "
                      f"(£{low:,.0f} to £{high:,.0f})")
        else:
            charts(db)


if __name__ == "__main__":
    main()