"""
Ginga — Validate matches_base
===============================
Runs integrity checks on the golden table.
Any failure halts the pipeline with a clear error.

Usage:
    python src/validate.py
"""

import csv
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
PROCESSED = DATA / "processed" / "matches_base.parquet"
MAPPING = DATA / "identity" / "team_mapping.csv"

EXPECTED_ROWS = 1312


def load_canonical_names(path: Path) -> set:
    names = set()
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            names.add(row["canonical_name"].strip())
    return names


def check(name: str, condition: bool, detail: str = ""):
    status = "PASS" if condition else "FAIL"
    msg = f"  [{status}] {name}"
    if detail:
        msg += f"  -- {detail}"
    print(msg)
    if not condition:
        raise AssertionError(f"VALIDATION FAILED: {name}. {detail}")


def validate():
    print("\nGinga — Validating matches_base\n")

    df = pd.read_parquet(PROCESSED)
    canonical_names = load_canonical_names(MAPPING)

    # 1. Row count
    check(
        "Row count",
        len(df) == EXPECTED_ROWS,
        f"Expected {EXPECTED_ROWS}, got {len(df)}",
    )

    # 2. match_id is unique
    dupes = df["match_id"].duplicated().sum()
    check("match_id unique", dupes == 0, f"{dupes} duplicates found")

    # 3. No missing home_team_name
    missing_home = df["home_team_name"].isna().sum()
    check("No missing home_team_name", missing_home == 0, f"{missing_home} missing")

    # 4. No missing away_team_name
    missing_away = df["away_team_name"].isna().sum()
    check("No missing away_team_name", missing_away == 0, f"{missing_away} missing")

    # 5. match_date is valid
    invalid_dates = df["match_date"].isna().sum()
    check("match_date valid", invalid_dates == 0, f"{invalid_dates} invalid")

    # 6. home_team_id != away_team_id
    same_team = (df["home_team_id"] == df["away_team_id"]).sum()
    check(
        "home != away team",
        same_team == 0,
        f"{same_team} matches with same team on both sides",
    )

    # 7. All team names in mapping
    home_names = set(df["home_team_name"].unique())
    away_names = set(df["away_team_name"].unique())
    all_names = home_names | away_names
    unmapped = all_names - canonical_names
    check(
        "All teams in mapping",
        len(unmapped) == 0,
        f"Unmapped: {unmapped}" if unmapped else "",
    )

    # 8. All elo_name columns populated
    missing_elo_home = df["home_team_elo_name"].isna().sum()
    missing_elo_away = df["away_team_elo_name"].isna().sum()
    check(
        "Elo lookup names populated",
        missing_elo_home + missing_elo_away == 0,
        f"{missing_elo_home} home + {missing_elo_away} away missing",
    )

    # 9. Scores non-negative
    neg_scores = (
        (df["home_team_score"].dropna() < 0).sum()
        + (df["away_team_score"].dropna() < 0).sum()
    )
    check("Scores non-negative", neg_scores == 0, f"{neg_scores} negative scores")

    print(f"\n  All checks passed. {len(df)} rows validated.\n")


if __name__ == "__main__":
    validate()
