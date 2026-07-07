"""
Ginga — Sprint 2: Data Inventory
=================================
Reads every CSV in data/ and prints a summary of its contents.
No cleaning. No merging. Just inspection.

Usage:
    python src/inventory.py
"""

import os
import csv
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def inventory_csv(filepath: Path) -> None:
    """Print a structured inventory card for a single CSV file."""
    with open(filepath, encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        headers = next(reader)
        row_count = 0
        missing_per_col = [0] * len(headers)
        for row in reader:
            row_count += 1
            for i, val in enumerate(row):
                if i < len(headers) and val.strip() == "":
                    missing_per_col[i] += 1

    print("=" * 50)
    print(filepath.name)
    print("=" * 50)
    print()
    print(f"  Source folder : {filepath.parent.name}")
    print(f"  Rows          : {row_count:,}")
    print(f"  Columns       : {len(headers)}")
    print()
    print("  Columns:")
    for i, col in enumerate(headers):
        missing = missing_per_col[i]
        tag = f"  ({missing:,} missing)" if missing > 0 else ""
        print(f"    - {col}{tag}")
    print()


def main():
    csv_files = sorted(DATA_DIR.rglob("*.csv"))
    print(f"\nGinga Data Inventory — {len(csv_files)} files found\n")
    for f in csv_files:
        inventory_csv(f)
    print(f"Total: {len(csv_files)} tables inventoried.")


if __name__ == "__main__":
    main()
