"""Turn the two apprenticeship spreadsheets into apprenticeships.csv for tracker.py.

Put this file, data_apprenticeships.csv and software_apprenticeships.csv
next to tracker.py, then run: python convert.py
"""
import csv
import re
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
SOURCES = ["data_apprenticeships.csv", "software_apprenticeships.csv"]
CATEGORIES = {"Data & AI": "Data Science", "Software": "Software Engineering",
              "Broad tech": "Broad Tech"}
SCOTLAND = {"Glasgow", "Edinburgh", "Rosyth"}
FIELDS = ["employer", "role", "category", "location", "salary", "posted", "closing", "url"]


def read_rows(path):
    """Return each listing as a dict, ignoring titles, blanks and the 'Opening later' section."""
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:  # Excel's plain "CSV" option on Windows
        text = path.read_text(encoding="cp1252")
    header = None
    for cells in csv.reader(text.splitlines()):
        if header is None:
            if "Employer" in cells:
                header = cells
        elif any(c.startswith("Opening later") for c in cells):
            break
        else:
            row = dict(zip(header, cells))
            if row.get("Employer") and row.get("Apprenticeship"):
                yield row


def to_date(text):
    """'6 Jan 2027' -> '2027-01-06'. 'Rolling' or 'Check advert' -> ''."""
    try:
        return datetime.strptime(text.strip(), "%d %b %Y").date().isoformat()
    except ValueError:
        return ""


def to_salary(text):
    """Keep one clear figure. Ranges and uncertain figures are left blank."""
    if "–" in text or "Glassdoor" in text or text.startswith("Competitive"):
        return ""
    match = re.search(r"£([\d,]+(?:\.\d+)?)", text)
    return match.group(1).replace(",", "") if match else ""


def main():
    kept, skipped = [], []
    for name in SOURCES:
        for row in read_rows(HERE / name):
            label = f"{row['Employer']}: {row['Apprenticeship']}"
            if row["Location"] in SCOTLAND or "Not a degree apprenticeship" in row["Notes"]:
                skipped.append(label)
                continue
            kept.append({
                "employer": row["Employer"],
                "role": row["Apprenticeship"],
                "category": CATEGORIES.get(row["Focus"], row["Focus"]),
                "location": row["Location"],
                "salary": to_salary(row["Salary"]),
                "posted": "",
                "closing": to_date(row["Closing date"]),
                "url": "",
            })

    with open(HERE / "apprenticeships.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(kept)

    print(f"Wrote {len(kept)} roles to apprenticeships.csv")
    print(f"Skipped {len(skipped)} (Scottish route or not a degree):")
    for label in skipped:
        print("  -", label)


if __name__ == "__main__":
    main()