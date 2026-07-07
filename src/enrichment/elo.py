"""
Ginga -- Elo Enrichment
========================
Attaches pre-match Elo ratings to the matches_base table using
a temporal as-of join: for each match, find the most recent Elo
rating for each team BEFORE the match date.

This module is called by the pipeline, not run directly.
"""

import pandas as pd
from pathlib import Path


def normalize_elo_teams(df: pd.DataFrame) -> pd.DataFrame:
    """Replace non-breaking spaces (U+00A0) with regular spaces in team names."""
    df["team"] = df["team"].str.replace("\u00a0", " ", regex=False)
    return df


def load_elo(elo_path: Path) -> pd.DataFrame:
    """Load and prepare the Elo ratings table."""
    elo = pd.read_csv(elo_path, encoding="utf-8-sig")
    elo = normalize_elo_teams(elo)
    elo["date"] = pd.to_datetime(elo["date"], format="%Y-%m-%d")
    elo["rating"] = pd.to_numeric(elo["rating"], errors="coerce")
    elo = elo.dropna(subset=["rating"])
    elo = elo.sort_values("date")
    return elo


def get_pre_match_elo(elo: pd.DataFrame, team_name: str, match_date) -> float:
    """Find the most recent Elo rating for a team before a given date."""
    mask = (elo["team"] == team_name) & (elo["date"] < match_date)
    subset = elo.loc[mask]
    if subset.empty:
        return None
    return subset.iloc[-1]["rating"]


def enrich_with_elo(matches: pd.DataFrame, elo_path: Path) -> pd.DataFrame:
    """
    Add home_team_elo, away_team_elo, and elo_difference to the matches table.

    Uses a temporal as-of join: for each match, the Elo rating is the most
    recent one recorded BEFORE the match date. This prevents data leakage.
    """
    elo = load_elo(elo_path)

    # Build a lookup: {team_name: sorted DataFrame of (date, rating)}
    elo_by_team = {}
    for team, group in elo.groupby("team"):
        elo_by_team[team] = group[["date", "rating"]].reset_index(drop=True)

    home_elos = []
    away_elos = []

    for _, row in matches.iterrows():
        match_date = row["match_date"]

        # Home team
        home_name = row["home_team_elo_name"]
        home_elo = _lookup_elo(elo_by_team, home_name, match_date)
        home_elos.append(home_elo)

        # Away team
        away_name = row["away_team_elo_name"]
        away_elo = _lookup_elo(elo_by_team, away_name, match_date)
        away_elos.append(away_elo)

    matches["home_team_elo"] = pd.array(home_elos, dtype="Int64")
    matches["away_team_elo"] = pd.array(away_elos, dtype="Int64")
    matches["elo_difference"] = matches["home_team_elo"] - matches["away_team_elo"]

    return matches


def _lookup_elo(elo_by_team: dict, team_name: str, match_date) -> int:
    """Binary-search style lookup for the most recent Elo before match_date."""
    if team_name not in elo_by_team:
        return None

    team_df = elo_by_team[team_name]
    mask = team_df["date"] < match_date
    subset = team_df.loc[mask]

    if subset.empty:
        return None

    return int(subset.iloc[-1]["rating"])
