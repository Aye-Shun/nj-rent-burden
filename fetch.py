"""Downloads two rent tables from the Census Bureau and keeps New Jersey's rows.

    python fetch.py [folder with files already downloaded]

It writes data/rent.csv, which is in the repo, so this only needs to run again for a new year.
The 2020 survey is missing on purpose. The Bureau didn't publish standard 1-year estimates for it.
"""

import sys
import urllib.request
from pathlib import Path

import pandas as pd

YEARS = (2019, 2021, 2022, 2023, 2024, 2025)
SITE = "https://www2.census.gov/programs-surveys/acs/summary_file"

UNITED_STATES, NEW_JERSEY, COUNTIES = "0100000US", "0400000US34", "0500000US34"
# County codes are the odd numbers, in alphabetical order.
NAMES = """Atlantic Bergen Burlington Camden Cape_May Cumberland Essex Gloucester Hudson Hunterdon Mercer
Middlesex Monmouth Morris Ocean Passaic Salem Somerset Sussex Union Warren""".split()
PLACES = {UNITED_STATES: "United States", NEW_JERSEY: "New Jersey"} | {
    f"{COUNTIES}{2 * i + 1:03}": name.replace("_", " ") for i, name in enumerate(NAMES)
}


def table(year, name, folder):
    file = folder / f"acsdt1y{year}-{name}.dat"
    if not file.exists():
        middle = "prototype" if year < 2021 else "table-based-SF/data"
        print("downloading", file.name)
        urllib.request.urlretrieve(f"{SITE}/{year}/{middle}/1YRData/{file.name}", file)
    rows = pd.read_csv(file, sep="|", index_col="GEO_ID")
    # KeyError if a place is missing, rather than a gap nobody notices.
    return rows.loc[list(PLACES)].apply(pd.to_numeric)


def main():
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else "downloads")
    folder.mkdir(exist_ok=True)
    years = []
    for year in YEARS:
        both = table(year, "b25070", folder).join(table(year, "b25064", folder))
        both.insert(0, "place", pd.Series(PLACES))
        both.insert(0, "year", year)
        years.append(both)
    data = pd.concat(years)
    # Codes for "no estimate" are large negative numbers.
    if (data.drop(columns="place") < 0).any(axis=None) or data.isna().any(axis=None):
        raise SystemExit("Some estimates are missing. Look at the files before going on.")
    data.to_csv("data/rent.csv")
    print(f"wrote {len(data)} rows to data/rent.csv")


if __name__ == "__main__":
    main()
