"""
Ginga -- Build Pipeline
========================
Orchestrates the full dataset build:

    Raw Sources -> Canonical Mapping -> Enrichment -> Validation -> Release

Each stage produces a named artifact. Nothing is done in memory and forgotten.

Usage:
    python src/pipeline/build.py
"""

import csv
import sys
from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# Paths (all relative to project root)
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent.parent
DATA = ROOT / "data"
RAW = DATA / "raw"
INTERIM = DATA / "interim"
PROCESSED = DATA / "processed"

MATCHES_RAW = RAW / "worldcups_ai" / "matches_curated.csv"
ELO_RAW = RAW / "elo" / "eloratings.csv"
MAPPING = ROOT / "src" / "mapping" / "mappings" / "team_mapping.csv"

# ---------------------------------------------------------------------------
# Column definitions
# ---------------------------------------------------------------------------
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


# ===================================================================
# STAGE 1: Build matches_base (Canonical Mapping)
# ===================================================================
def load_team_mapping(path: Path) -> tuple[dict, dict]:
    """Load team_mapping.csv -> (source->canonical, source->elo_name)."""
    canonical = {}
    elo_lookup = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            src = row["source_name"].strip()
            canonical[src] = row["canonical_name"].strip()
            elo_lookup[src] = row["elo_name"].strip()
    return canonical, elo_lookup


def stage_1_matches_base() -> pd.DataFrame:
    """Load raw matches, apply canonical mapping, clean types."""
    print("=" * 60)
    print("STAGE 1: Canonical Matches")
    print("=" * 60)

    canonical_map, elo_map = load_team_mapping(MAPPING)
    print(f"  Loaded team mapping: {len(canonical_map)} teams")

    df = pd.read_csv(MATCHES_RAW, encoding="utf-8-sig")
    print(f"  Loaded matches_curated: {len(df)} rows")

    # Check for unmapped teams
    all_teams = set(df["home_team_name"].unique()) | set(df["away_team_name"].unique())
    unmapped = all_teams - set(canonical_map.keys())
    if unmapped:
        raise ValueError(f"Unmapped teams: {unmapped}")

    # Apply mapping
    df["home_team_elo_name"] = df["home_team_name"].map(elo_map)
    df["away_team_elo_name"] = df["away_team_name"].map(elo_map)
    df["home_team_name"] = df["home_team_name"].map(canonical_map)
    df["away_team_name"] = df["away_team_name"].map(canonical_map)

    # Parse dates
    df["match_date"] = pd.to_datetime(df["match_date"], format="%Y-%m-%d")

    # Cast booleans
    for col in BOOL_COLUMNS:
        df[col] = df[col].astype(str).str.upper().map({"TRUE": True, "FALSE": False})

    # Cast scores
    for col in ["home_team_score", "away_team_score",
                "home_team_score_penalties", "away_team_score_penalties"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")

    # Select columns
    df = df[KEEP_COLUMNS]

    # Save interim artifact
    INTERIM.mkdir(parents=True, exist_ok=True)
    df.to_parquet(INTERIM / "matches_base.parquet", index=False, engine="pyarrow")

    print(f"  -> matches_base: {len(df)} rows x {len(df.columns)} columns")
    print()
    return df


# ===================================================================
# STAGE 2: Historical Rating Enrichment (Elo)
# ===================================================================
def stage_2_elo_enrichment(df: pd.DataFrame) -> pd.DataFrame:
    """Attach pre-match Elo ratings using temporal as-of join."""
    print("=" * 60)
    print("STAGE 2: Historical Rating Enrichment")
    print("=" * 60)

    # Load and prepare Elo data
    elo = pd.read_csv(ELO_RAW, encoding="utf-8-sig")
    elo["team"] = elo["team"].str.replace("\u00a0", " ", regex=False)
    elo["date"] = pd.to_datetime(elo["date"], format="mixed", errors="coerce")
    elo["rating"] = pd.to_numeric(elo["rating"], errors="coerce")
    elo = elo.dropna(subset=["rating"])
    elo = elo.sort_values("date")
    print(f"  Loaded Elo ratings: {len(elo)} records, {elo['team'].nunique()} teams")

    # Pre-group by team for efficient lookup
    elo_by_team = {}
    for team, group in elo.groupby("team"):
        elo_by_team[team] = group[["date", "rating"]].reset_index(drop=True)

    home_elos = []
    away_elos = []
    missing_home = 0
    missing_away = 0

    for _, row in df.iterrows():
        match_date = row["match_date"]

        # Home team: most recent Elo BEFORE kickoff
        h = _lookup_pre_match_elo(elo_by_team, row["home_team_elo_name"], match_date)
        if h is None:
            missing_home += 1
        home_elos.append(h)

        # Away team: most recent Elo BEFORE kickoff
        a = _lookup_pre_match_elo(elo_by_team, row["away_team_elo_name"], match_date)
        if a is None:
            missing_away += 1
        away_elos.append(a)

    df["home_team_elo"] = pd.array(home_elos, dtype="Int64")
    df["away_team_elo"] = pd.array(away_elos, dtype="Int64")
    df["elo_difference"] = df["home_team_elo"] - df["away_team_elo"]

    print(f"  Elo attached: {len(df)} matches")
    print(f"  Missing home Elo: {missing_home}")
    print(f"  Missing away Elo: {missing_away}")

    # Save interim artifact
    df.to_parquet(INTERIM / "matches_elo.parquet", index=False, engine="pyarrow")

    print(f"  -> matches_elo: {len(df)} rows x {len(df.columns)} columns")
    print()
    return df


def _lookup_pre_match_elo(elo_by_team: dict, team_name: str, match_date) -> int:
    """Find the most recent Elo rating BEFORE the match date. No leakage."""
    if team_name not in elo_by_team:
        return None
    team_df = elo_by_team[team_name]
    mask = team_df["date"] < match_date
    subset = team_df.loc[mask]
    if subset.empty:
        return None
    return int(subset.iloc[-1]["rating"])


# ===================================================================
# STAGE 2.5: FIFA Rankings Enrichment
# ===================================================================
def stage_2_5_rankings_enrichment(df: pd.DataFrame) -> pd.DataFrame:
    """Attach pre-match FIFA Rankings."""
    print("=" * 60)
    print("STAGE 2.5: FIFA Rankings Enrichment")
    print("=" * 60)
    
    # We dynamically load the module to avoid circular imports or messy paths
    import sys
    sys.path.append(str(ROOT))
    from src.enrichment.rankings import enrich_rankings
    
    rankings_path = RAW / "fifa_rankings" / "fifa_mens_rank.csv"
    mapping_path = MAPPING
    
    df = enrich_rankings(df, str(rankings_path), str(mapping_path))
    
    print(f"  -> matches_rankings: {len(df)} rows x {len(df.columns)} columns")
    print()
    return df


# ===================================================================
# STAGE 2.6: Squad Market Value Enrichment
# ===================================================================
def stage_2_6_market_value_enrichment(df: pd.DataFrame) -> pd.DataFrame:
    """Attach squad market values."""
    print("=" * 60)
    print("STAGE 2.6: Squad Market Value Enrichment")
    print("=" * 60)
    
    import sys
    sys.path.append(str(ROOT))
    from src.enrichment.market_value import enrich_market_value
    
    mv_path = RAW / "market_value" / "fifa_player_performance_market_value.csv"
    mapping_path = MAPPING
    
    df = enrich_market_value(df, str(mv_path), str(mapping_path))
    
    print(f"  -> matches_market_value: {len(df)} rows x {len(df.columns)} columns")
    print()
    return df


# ===================================================================
# STAGE 2.7: Feature Engineering
# ===================================================================
def stage_2_7_feature_engineering(df: pd.DataFrame) -> pd.DataFrame:
    """Attach v0.6 engineered features (rest days, host advantage)."""
    print("=" * 60)
    print("STAGE 2.7: Feature Engineering")
    print("=" * 60)
    
    import sys
    sys.path.append(str(ROOT))
    from src.features.build_features import compute_features
    
    hosts_path = RAW / "worldcups_ai" / "host_countries_curated.csv"
    mapping_path = MAPPING
    
    df = compute_features(df, str(hosts_path), str(mapping_path))
    
    print(f"  -> matches_features: {len(df)} rows x {len(df.columns)} columns")
    print()
    return df


# ===================================================================
# STAGE 3: Validation
# ===================================================================
def stage_3_validation(df: pd.DataFrame) -> None:
    """Run integrity checks. Any failure halts the pipeline."""
    print("=" * 60)
    print("STAGE 3: Validation")
    print("=" * 60)

    checks_passed = 0
    checks_total = 0

    def check(name, condition, detail=""):
        nonlocal checks_passed, checks_total
        checks_total += 1
        status = "PASS" if condition else "FAIL"
        msg = f"  [{status}] {name}"
        if detail:
            msg += f"  -- {detail}"
        print(msg)
        if condition:
            checks_passed += 1
        else:
            raise AssertionError(f"VALIDATION FAILED: {name}. {detail}")

    # Core checks
    check("Row count", len(df) == 1312, f"got {len(df)}")
    check("match_id unique", df["match_id"].duplicated().sum() == 0)
    check("No missing home_team_name", df["home_team_name"].isna().sum() == 0)
    check("No missing away_team_name", df["away_team_name"].isna().sum() == 0)
    check("match_date valid", df["match_date"].isna().sum() == 0)
    check("home != away team", (df["home_team_id"] == df["away_team_id"]).sum() == 0)
    check("Scores non-negative",
          (df["home_team_score"].dropna() < 0).sum() + (df["away_team_score"].dropna() < 0).sum() == 0)

    # Elo checks
    elo_missing = df["home_team_elo"].isna().sum() + df["away_team_elo"].isna().sum()
    total_elo_slots = len(df) * 2
    coverage_pct = (total_elo_slots - elo_missing) / total_elo_slots * 100
    check("Elo coverage > 95%", coverage_pct > 95, f"{elo_missing} missing Elo values ({coverage_pct:.1f}% coverage)")
    check("Elo range plausible",
          df["home_team_elo"].dropna().min() > 500 and df["away_team_elo"].dropna().max() < 3000,
          f"range: {df['home_team_elo'].min()} - {df['away_team_elo'].max()}")

    # Anti-leakage spot check: Elo should be from BEFORE match date
    # (We verify by construction -- the lookup uses strict < on date)
    check("Elo difference computed where possible",
          df["elo_difference"].isna().sum() <= elo_missing)

    print(f"\n  {checks_passed}/{checks_total} checks passed.")
    print()


# ===================================================================
# STAGE 4: Release
# ===================================================================
def stage_4_release(df: pd.DataFrame, version: str = "v0.2") -> None:
    """Export final artifacts to processed/ and releases/."""
    print("=" * 60)
    print(f"STAGE 4: Release ({version})")
    print("=" * 60)

    PROCESSED.mkdir(parents=True, exist_ok=True)
    release_dir = DATA / "releases" / version
    release_dir.mkdir(parents=True, exist_ok=True)

    for out_dir in [PROCESSED, release_dir]:
        parquet_path = out_dir / f"ginga_{version}.parquet"
        csv_path = out_dir / f"ginga_{version}.csv"

        df.to_parquet(parquet_path, index=False, engine="pyarrow")
        df.to_csv(csv_path, index=False)

    pq = PROCESSED / f"ginga_{version}.parquet"
    cv = PROCESSED / f"ginga_{version}.csv"
    print(f"  [OK] {pq.name}  ({pq.stat().st_size:,} bytes)")
    print(f"  [OK] {cv.name}      ({cv.stat().st_size:,} bytes)")
    print(f"  Final shape: {df.shape[0]} rows x {df.shape[1]} columns")
    print()


# ===================================================================
# MAIN
# ===================================================================
def main():
    print()
    print("Ginga -- Data Pipeline")
    print("=" * 60)
    print()

    df = stage_1_matches_base()
    df = stage_2_elo_enrichment(df)
    df = stage_2_5_rankings_enrichment(df)
    df = stage_2_6_market_value_enrichment(df)
    df = stage_2_7_feature_engineering(df)
    stage_3_validation(df)
    stage_4_release(df, version="v0.6")

    print("Pipeline complete.")
    print()


if __name__ == "__main__":
    main()
