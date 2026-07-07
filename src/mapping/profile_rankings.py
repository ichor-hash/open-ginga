import pandas as pd
from pathlib import Path

def main():
    root = Path(__file__).resolve().parents[2]
    
    # Load rankings
    rank_df = pd.read_csv(root / "data" / "raw" / "fifa_rankings" / "fifa_mens_rank.csv")
    rank_teams = set(rank_df['team'].dropna().unique())
    
    # Load canonical mapping
    mapping_df = pd.read_csv(root / "src" / "mapping" / "mappings" / "team_mapping.csv")
    canonical_teams = set(mapping_df['canonical_name'].dropna().unique())
    
    # Find exact matches
    exact_matches = canonical_teams.intersection(rank_teams)
    
    # Find missing
    missing_from_rankings = canonical_teams - exact_matches
    
    print(f"Total canonical teams: {len(canonical_teams)}")
    print(f"Exact matches in rankings: {len(exact_matches)}")
    print(f"Missing from rankings: {len(missing_from_rankings)}")
    
    print("\nMissing teams:")
    for team in sorted(missing_from_rankings):
        print(f" - {team}")
        
    print("\nSample rankings teams that might match:")
    rank_teams_lower = {t.lower(): t for t in rank_teams}
    for team in sorted(missing_from_rankings):
        # basic substring or lowercase matching attempt
        candidates = [t for t in rank_teams if team.lower() in t.lower() or t.lower() in team.lower()]
        print(f" {team} -> {candidates}")

if __name__ == "__main__":
    main()
