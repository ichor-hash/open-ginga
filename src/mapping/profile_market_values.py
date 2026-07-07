import pandas as pd
from pathlib import Path

def main():
    root = Path(__file__).resolve().parents[2]
    
    # Load market value
    mv_df = pd.read_csv(root / "data" / "raw" / "market_value" / "fifa_player_performance_market_value.csv")
    print(mv_df.columns.tolist())
    
    # We need to see which column has the team name
    if 'nationality' in mv_df.columns:
        mv_teams = set(mv_df['nationality'].dropna().unique())
    else:
        print("Could not find team column. Printing head:")
        print(mv_df.head())
        return

    # Load canonical mapping
    mapping_df = pd.read_csv(root / "src" / "mapping" / "mappings" / "team_mapping.csv")
    canonical_teams = set(mapping_df['canonical_name'].dropna().unique())
    
    # Find exact matches
    exact_matches = canonical_teams.intersection(mv_teams)
    missing_from_mv = canonical_teams - exact_matches
    
    print(f"Total canonical teams: {len(canonical_teams)}")
    print(f"Exact matches in market value: {len(exact_matches)}")
    print(f"Missing from market value: {len(missing_from_mv)}")
    
    print("\nMissing teams:")
    for team in sorted(missing_from_mv):
        print(f" - {team}")

if __name__ == "__main__":
    main()
