"""
run.py — Solar Grant Scraper

The main entry point. Run this file to collect solar PV grant opportunities
and save them to CSV and Excel files in the output/ folder.

Usage:
    python run.py

Output:
    output/solar_grants_YYYY-MM-DD.csv
    output/solar_grants_YYYY-MM-DD.xlsx
"""

import os
import sys
from datetime import date

import pandas as pd

import config
from scrapers.static_programs import get_static_programs
from scrapers.grants_gov import get_grants_gov_data
from scrapers.dsire import get_dsire_data
from utils.http_client import make_session
from utils.deduplication import deduplicate


def main():
    print("=" * 60)
    print("  Solar PV Grant Scraper")
    print(f"  Date: {date.today().isoformat()}")
    print("=" * 60)

    session = make_session()
    all_records = []

    # --- Source 1: Static / curated programs (always runs) ---
    print("\n[1/3] Loading hardcoded known programs...")
    try:
        static = get_static_programs()
        all_records.extend(static)
        print(f"  Done. {len(static)} programs loaded.")
    except Exception as e:
        print(f"  [ERROR] Static programs failed unexpectedly: {e}")

    # --- Source 2: grants.gov API ---
    print("\n[2/3] Fetching from grants.gov API...")
    try:
        gov_records = get_grants_gov_data(session)
        all_records.extend(gov_records)
        print(f"  Done. {len(gov_records)} grants fetched from grants.gov.")
    except Exception as e:
        print(f"  [ERROR] grants.gov scraper failed: {e}")
        print("  Continuing without grants.gov data.")

    # --- Source 3: DSIRE state incentives (best-effort) ---
    print("\n[3/3] Fetching from DSIRE (state incentives database)...")
    try:
        dsire_records = get_dsire_data(session)
        all_records.extend(dsire_records)
        print(f"  Done. {len(dsire_records)} programs fetched from DSIRE.")
    except Exception as e:
        print(f"  [ERROR] DSIRE scraper failed: {e}")
        print("  Continuing without DSIRE data.")

    # --- Combine and deduplicate ---
    print(f"\nTotal records before deduplication: {len(all_records)}")

    if not all_records:
        print("\n[WARNING] No records collected. Check your internet connection and try again.")
        sys.exit(1)

    df = pd.DataFrame(all_records)
    df = deduplicate(df)

    print(f"Total records after deduplication:  {len(df)}")

    # --- Save output ---
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    today = date.today().isoformat()
    csv_path = os.path.join(config.OUTPUT_DIR, f"solar_grants_{today}.csv")
    xlsx_path = os.path.join(config.OUTPUT_DIR, f"solar_grants_{today}.xlsx")

    df.to_csv(csv_path, index=False)
    df.to_excel(xlsx_path, index=False, engine="openpyxl")

    print(f"\n{'=' * 60}")
    print(f"  Saved {len(df)} grant opportunities:")
    print(f"  CSV:   {csv_path}")
    print(f"  Excel: {xlsx_path}")
    print("=" * 60)

    # --- Quick summary by source ---
    print("\nBreakdown by source:")
    for source, count in df["source"].value_counts().items():
        print(f"  {source}: {count}")

    print("\nBreakdown by state (top 10):")
    for state, count in df["state"].value_counts().head(10).items():
        print(f"  {state}: {count}")


if __name__ == "__main__":
    main()
