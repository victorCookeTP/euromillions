#!/usr/bin/env python3

import csv
import time
import requests
from bs4 import BeautifulSoup

# =====================
# CONFIG
# =====================

START_YEAR = 2004
END_YEAR = 2026
OUTPUT_FILE = "euromillions_results.csv"

BASE_URL = "https://www.euromillones.com/en/results/euromillions--results-year-{}"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; euromillions-scraper/1.0)"
}

# =====================
# FETCH HTML
# =====================

def fetch_year(year):
    url = BASE_URL.format(year)
    print(f"Fetching {url}")

    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
        return response.text
    except requests.RequestException as exc:
        print(f"❌ Failed to fetch {year}: {exc}")
        return None

# =====================
# PARSE RESULTS
# Works for ALL years 2004–2026
# =====================

def parse_results(html, year):
    soup = BeautifulSoup(html, "html.parser")
    rows = soup.select("div.pseudo-table-row")

    results = []

    for row in rows:
        combi = row.select_one(".history-results-combi")
        date_el = row.select_one(".history-results-date")

        if not combi or not date_el:
            continue

        spans = [s.get_text(strip=True) for s in combi.find_all("span")]

        numbers = [int(x) for x in spans if x.isdigit()]
        stars = [int(x.replace("E", "")) for x in spans if x.startswith("E")]

        if len(numbers) != 5 or len(stars) != 2:
            continue

        results.append({
            "year": year,
            "date": date_el.get_text(strip=True),
            "n1": numbers[0],
            "n2": numbers[1],
            "n3": numbers[2],
            "n4": numbers[3],
            "n5": numbers[4],
            "star1": stars[0],
            "star2": stars[1],
        })

    return results

# =====================
# WRITE CSV
# =====================

def write_csv(rows):
    fieldnames = [
        "year",
        "date",
        "n1", "n2", "n3", "n4", "n5",
        "star1", "star2",
    ]

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

# =====================
# MAIN
# =====================

def main():
    all_results = []

    for year in range(START_YEAR, END_YEAR + 1):
        html = fetch_year(year)
        if not html:
            continue

        year_results = parse_results(html, year)
        print(f"✔ {year}: {len(year_results)} draws")

        all_results.extend(year_results)
        time.sleep(0.5)  # be polite to the server

    write_csv(all_results)
    print(f"\n✅ Saved {len(all_results)} draws to {OUTPUT_FILE}")

# =====================
# ENTRY POINT
# =====================

if __name__ == "__main__":
    main()
