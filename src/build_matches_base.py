"""
Ginga — Build matches_base
===========================
Reads matches_curated.csv, applies the canonical team mapping,
cleans types, and outputs matches_base as parquet + csv.

This is the golden table. Nothing downstream reads the raw CSVs.

Usage:
    python src/build_matches_base.py
"""

import csv
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RAW = DATA / "worldcups_ai" / "matches_curated.csv"
MAPPING = DATA / "identity" / "team_mapping.csv"
OUT_DIR = DATA / "processed"

# Columns to keep, in order
KEEP_COLUMNS = [
    "match_id",
    "tournament_id",
    "tournament_name",
    "match_date",
    "match_time",
    "stage_name",
    "group_name",
    "group_stage",
    "knockout_stage",
    "stadium_name",
    "city_name",
    "country_name",
    "home_team_id",
    "home_team_name",
    "home_team_code",
    "home_team_elo_name",
    "away_team_id",
    "away_team_name",
    "away_team_code",
    "away_team_elo_name",
    "home_team_score",
    "away_team_score",
    "extra_time",
    "penalty_shootout",
    "home_team_score_penalties",
    "away_team_score_penalties",
    "result",
    "home_team_win",
    "away_team_win",
    "draw",
]

BOOL_COLUMNS = [
    "group_stage",
    "knockout_stage",
    "extra_time",
    "penalty_shootout",
    "home_team_win",
    "away_team_win",
    "draw",
]


def load_team_mapping(path: Path) -> dict:
    """Load team_mapping.csv into two dicts: source_name → canonical, source_name → elo_name."""
    canonical = {}
    elo_lookup = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            src = row["source_name"].strip()
            canonical[src] = row["canonical_name"].strip()
            elo_lookup[src] = row["elo_name"].strip()
    return canonical, elo_lookup


def build():
    print("\nGinga — Building matches_base\n")

    # --- Load mapping ---
    canonical_map, elo_map = load_team_mapping(MAPPING)
    print(f"  Loaded team mapping: {len(canonical_map)} teams")

    # --- Load raw matches ---
    df = pd.read_csv(RAW, encoding="utf-8-sig")
    print(f"  Loaded matches_curated: {len(df)} rows, {len(df.columns)} columns")

    # --- Apply canonical team names ---
    unmapped_home = set(df["home_team_name"].unique()) - set(canonical_map.keys())
    unmapped_away = set(df["away_team_name"].unique()) - set(canonical_map.keys())
    unmapped = unmapped_home | unmapped_away
    if unmapped:
        raise ValueError(f"Unmapped teams found: {unmapped}")

    df["home_team_elo_name"] = df["home_team_name"].map(elo_map)
    df["away_team_elo_name"] = df["away_team_name"].map(elo_map)
    df["home_team_name"] = df["home_team_name"].map(canonical_map)
    df["away_team_name"] = df["away_team_name"].map(canonical_map)
    print("  Applied canonical team names")

    # --- Parse dates ---
    df["match_date"] = pd.to_datetime(df["match_date"], format="%Y-%m-%d")
    print("  Parsed match_date")

    # --- Cast booleans ---
    for col in BOOL_COLUMNS:
        df[col] = df[col].astype(str).str.upper().map({"TRUE": True, "FALSE": False})
    print("  Cast boolean columns")

    # --- Cast scores ---
    for col in ["home_team_score", "away_team_score"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")

    for col in ["home_team_score_penalties", "away_team_score_penalties"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
    print("  Cast score columns")

    # --- Select and order columns ---
    df = df[KEEP_COLUMNS]
    print(f"  Selected {len(KEEP_COLUMNS)} columns")

    # --- Output ---
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    parquet_path = OUT_DIR / "matches_base.parquet"
    csv_path = OUT_DIR / "matches_base.csv"

    df.to_parquet(parquet_path, index=False, engine="pyarrow")
    df.to_csv(csv_path, index=False)

    print(f"\n  [OK] {parquet_path.name}  ({parquet_path.stat().st_size:,} bytes)")
    print(f"  [OK] {csv_path.name}      ({csv_path.stat().st_size:,} bytes)")
    print(f"\n  Final shape: {df.shape[0]} rows x {df.shape[1]} columns")
    print("\nDone.\n")


if __name__ == "__main__":
    build()
