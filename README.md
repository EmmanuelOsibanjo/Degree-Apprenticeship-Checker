# Degree Apprenticeship Tracker

A small Python and SQLite command-line tool for tracking degree apprenticeship listings. It can import listings from CSV, show upcoming closing dates, search by location, summarize salaries, and generate charts.

## Requirements

- Python 3.10 or later
- `matplotlib` for the optional `charts` command

## Load the listings

Place `apprenticeships.csv` next to `tracker.py`. It must have these columns:

`employer, role, category, location, salary, posted, closing, url`

Then run:

```powershell
python tracker.py load
```

## Commands

```powershell
python tracker.py closing --days 30
python tracker.py salary
python tracker.py location Bristol
python tracker.py charts
```

The chart command requires matplotlib:

```powershell
python -m pip install matplotlib
```

## Convert source listings

If you have the two source CSVs, `data_apprenticeships.csv` and `software_apprenticeships.csv`, run:

```powershell
python convert.py
```

This writes `apprenticeships.csv` for the tracker.

## Tests

```powershell
python -m unittest -v
```

The SQLite database and chart images are generated locally and are excluded from Git.
