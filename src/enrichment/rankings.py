import pandas as pd
import numpy as np

def enrich_rankings(matches_df: pd.DataFrame, rankings_path: str, mapping_path: str) -> pd.DataFrame:
    """
    Attaches pre-match FIFA Rankings using a temporal as-of join.
    """
    print("Loading FIFA Rankings data...")
    # Rankings have special characters like Côte d'Ivoire
    rank_df = pd.read_csv(rankings_path, encoding='iso-8859-1')
    
    # Create a ranking_date. We map semester 1 -> Jan 1, semester 2 -> Jul 1
    rank_df['ranking_date'] = pd.to_datetime(
        rank_df['date'].astype(str) + '-' + rank_df['semester'].map({1: '01-01', 2: '07-01'})
    )
    
    # Sort by date for merge_asof
    rank_df = rank_df.sort_values('ranking_date')
    
    # We only need team name, date, and rank
    rank_df = rank_df[['ranking_date', 'team', 'rank']].dropna()
    
    # Load mapping
    mapping = pd.read_csv(mapping_path)
    # create a lookup dict for canonical_name -> ranking_name
    canonical_to_ranking = dict(zip(mapping['canonical_name'], mapping['ranking_name']))
    
    matches = matches_df.copy()
    
    # Convert match_date to datetime if not already
    matches['match_date'] = pd.to_datetime(matches['match_date'])
    matches = matches.sort_values('match_date')
    
    # Attach home ranking
    matches['home_team_ranking_name'] = matches['home_team_name'].map(canonical_to_ranking)
    
    home_rankings = rank_df.rename(columns={'team': 'home_team_ranking_name', 'rank': 'home_team_fifa_rank'})
    home_rankings = home_rankings.sort_values('ranking_date')
    
    matches = pd.merge_asof(
        matches,
        home_rankings,
        left_on='match_date',
        right_on='ranking_date',
        by='home_team_ranking_name',
        direction='backward'
    )
    matches = matches.drop(columns=['ranking_date'])
    
    # Attach away ranking
    matches['away_team_ranking_name'] = matches['away_team_name'].map(canonical_to_ranking)
    
    away_rankings = rank_df.rename(columns={'team': 'away_team_ranking_name', 'rank': 'away_team_fifa_rank'})
    away_rankings = away_rankings.sort_values('ranking_date')
    
    matches = pd.merge_asof(
        matches,
        away_rankings,
        left_on='match_date',
        right_on='ranking_date',
        by='away_team_ranking_name',
        direction='backward'
    )
    matches = matches.drop(columns=['ranking_date'])
    
    # Calculate ranking difference (home - away)
    matches['fifa_rank_difference'] = matches['home_team_fifa_rank'] - matches['away_team_fifa_rank']
    
    # Drop lookup names
    matches = matches.drop(columns=['home_team_ranking_name', 'away_team_ranking_name'])
    
    # Log coverage
    total_matches_post_1992 = len(matches[matches['match_date'].dt.year >= 1993])
    home_missing = matches[matches['match_date'].dt.year >= 1993]['home_team_fifa_rank'].isna().sum()
    away_missing = matches[matches['match_date'].dt.year >= 1993]['away_team_fifa_rank'].isna().sum()
    
    print(f"Post-1992 matches missing Home Rank: {home_missing} / {total_matches_post_1992}")
    print(f"Post-1992 matches missing Away Rank: {away_missing} / {total_matches_post_1992}")
    
    return matches
