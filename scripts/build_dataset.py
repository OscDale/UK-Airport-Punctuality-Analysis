"""
build_dataset.py  -  consolidate UK CAA monthly punctuality files into one table.

Source : UK Civil Aviation Authority, "Punctuality Statistics - Summary Analysis" CSVs
         (one file per month, one annual file per year).
Scope  : 8 busiest UK airports (by 2024 flights), January 2023 - December 2025.

What this script does (and nothing more - all analysis happens in Excel):
  1. Reads every monthly CSV. Each file has two title rows above the real header,
     a blank spacer column in the middle and a blank trailing row - all discarded.
  2. Keeps the 8 target airports and ALL THREE published row types per airport
     (AIRPORT TOTAL, SCHEDULED, CHARTERED) exactly as published.
  3. Adds the source file name to every row so any figure can be traced back.
  4. Writes raw_combined.csv (monthly rows) and annual_reference.csv
     (the CAA's own annual AIRPORT TOTAL rows, used only as a QA reference).

Usage:  python3 -I build_dataset.py <input_dir> <output_dir>
        <input_dir> must contain 2023/, 2024/ and 2025/ sub-folders of CAA CSVs.
"""
import csv
import glob
import os
import sys

TARGET_AIRPORTS = ["HEATHROW", "GATWICK", "MANCHESTER", "STANSTED",
                   "EDINBURGH", "LUTON", "BIRMINGHAM", "BRISTOL"]
YEARS = (2023, 2024, 2025)

# Column names exactly as the CAA publishes them (index 19 is a blank spacer column).
PUBLISHED_COLUMNS = [
    "Run Date", "Reporting Period", "Reporting Airport", "Origin Destination",
    "Number Flights Matched", "Actual Flights Unmatched", "Number Flights Cancelled",
    "Flights more than 15 minutes early percent",
    "Flights 15 minutes early to 1 minute early percent",
    "Flights 0 (zero) to 15 minutes late percent",
    "Flights between 16 and 30 minutes late percent",
    "Flights between 31 and 60 minutes late percent",
    "Flights between 61 and 120 minutes late percent",
    "Flights between 121 and 180 minutes late percent",
    "Flights between 181 and 360 minutes late percent",
    "Flights more than 360 minutes late percent",
    "Flights Unmatched Percent", "Flights Cancelled Percent",
    "Average Delay Minutes", None,
    "Previous Year Month Flights Matched",
    "Previous Year month early to 15 mins late percent",
    "Previous Year Month Average Delay",
]
KEEP = [i for i, c in enumerate(PUBLISHED_COLUMNS) if c is not None]


def read_caa_csv(path):
    """Return the data rows of one CAA file as lists of stripped strings."""
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh))
    header_at = next(i for i, r in enumerate(rows) if r and r[0].strip().lower() == "run date")
    header = [c.strip() for c in rows[header_at]]
    expected = [c if c else "" for c in PUBLISHED_COLUMNS]
    if [h.lower() for h in header] != [e.lower() for e in expected]:
        raise ValueError(f"Unexpected column layout in {path}")
    data = [[c.strip() for c in r] for r in rows[header_at + 1:] if any(c.strip() for c in r)]
    return data


def main(in_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    out_header = [PUBLISHED_COLUMNS[i] for i in KEEP] + ["Source File"]

    monthly_rows, annual_rows = [], []
    for year in YEARS:
        files = sorted(glob.glob(os.path.join(in_dir, str(year), "*.csv")))
        for path in files:
            name = os.path.basename(path)
            is_annual = "Annual" in name
            for r in read_caa_csv(path):
                if r[2].upper() not in TARGET_AIRPORTS:
                    continue
                row = [r[i] for i in KEEP] + [name]
                (annual_rows if is_annual else monthly_rows).append(row)

    # Sort: period, airport order as listed above, row type (total, scheduled, chartered)
    type_order = {"AIRPORT TOTAL": 0, "SCHEDULED FLIGHTS(ALL ROUTES)": 1, "CHARTERED FLIGHTS(ALL ROUTES)": 2}
    key = lambda r: (r[1], TARGET_AIRPORTS.index(r[2].upper()), type_order[r[3]])
    monthly_rows.sort(key=key)
    annual_rows = [r for r in annual_rows if r[3] == "AIRPORT TOTAL"]
    annual_rows.sort(key=key)

    for fname, rows in (("raw_combined.csv", monthly_rows), ("annual_reference.csv", annual_rows)):
        with open(os.path.join(out_dir, fname), "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(out_header)
            w.writerows(rows)

    months = sorted({r[1] for r in monthly_rows})
    print(f"monthly rows: {len(monthly_rows)}  | months: {len(months)} ({months[0]} to {months[-1]})")
    print(f"annual reference rows: {len(annual_rows)}")
    expected_rows = len(months) * len(TARGET_AIRPORTS) * 3
    assert len(monthly_rows) == expected_rows, f"expected {expected_rows} rows"
    print("row count check passed (months x 8 airports x 3 row types)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
