"""
Ginga — Sprint 3: Team Identity Profiling
==========================================
Extracts every unique team name from matches_curated and eloratings.
Outputs two files for manual review before building the mapping layer.

Usage:
    python src/profile_teams.py
"""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = DATA / "identity"


def read_column_values(filepath: Path, columns: list[str]) -> set[str]:
    """Return the union of unique non-empty values across the given columns."""
    values = set()
    with open(filepath, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            for col in columns:
                val = row.get(col, "").strip()
                if val:
                    values.add(val)
    return values


def normalize_whitespace(name: str) -> str:
    """Replace non-breaking spaces (U+00A0) with regular spaces."""
    return name.replace("\u00a0", " ")


def write_sorted_csv(filepath: Path, header: str, values: set[str]) -> None:
    """Write a single-column sorted CSV."""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    sorted_values = sorted(values)
    with open(filepath, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([header])
        for v in sorted_values:
            writer.writerow([v])
    print(f"  Wrote {len(sorted_values)} teams -> {filepath.name}")


def main():
    print("\nGinga — Team Identity Profiling\n")

    # --- WorldCups.ai matches ---
    matches_path = DATA / "worldcups_ai" / "matches_curated.csv"
    match_teams = read_column_values(matches_path, ["home_team_name", "away_team_name"])
    print(f"matches_curated.csv : {len(match_teams)} unique teams")

    # --- Elo ratings ---
    elo_path = DATA / "elo" / "eloratings.csv"
    raw_elo_teams = read_column_values(elo_path, ["team"])
    elo_teams = {normalize_whitespace(name) for name in raw_elo_teams}
    print(f"eloratings.csv      : {len(elo_teams)} unique teams")

    # --- Quick diff ---
    only_in_matches = match_teams - elo_teams
    only_in_elo = elo_teams - match_teams
    in_both = match_teams & elo_teams

    print(f"\nOverlap             : {len(in_both)} teams found in both")
    print(f"Only in matches     : {len(only_in_matches)}")
    if only_in_matches:
        for t in sorted(only_in_matches):
            print(f"  - {t}")
    print(f"Only in elo         : {len(only_in_elo)}")

    # --- Write output files ---
    print()
    write_sorted_csv(OUT / "unique_matches_teams.csv", "team_name", match_teams)
    write_sorted_csv(OUT / "unique_elo_teams.csv", "team_name", elo_teams)

    print("\nDone. Review these files, then build team_mapping.csv.\n")


if __name__ == "__main__":
    main()
