import pandas as pd

def enrich_market_value(matches_df: pd.DataFrame, mv_path: str, mapping_path: str) -> pd.DataFrame:
    """
    Attaches static squad market value from the fifa_player_performance dataset.
    Note: The source dataset only contains 8 top nations, so most values will be NaN.
    """
    print("Loading Market Value data...")
    mv_df = pd.read_csv(mv_path)
    
    # Aggregate market value by nationality (team)
    team_mv = mv_df.groupby('nationality', as_index=False)['market_value_million_eur'].sum()
    
    # Load mapping
    mapping = pd.read_csv(mapping_path)
    
    # The teams in the MV dataset exactly match our canonical names for those 8 teams 
    # (Brazil, France, Spain, England, Germany, Netherlands, Argentina, Portugal).
    # So we don't even need a special lookup dictionary, we can just merge directly 
    # on canonical team_name, but we'll map just in case to be safe.
    canonical_to_mv = dict(zip(mapping['canonical_name'], mapping['canonical_name']))
    
    matches = matches_df.copy()
    
    # Attach home market value
    matches['home_team_mv_lookup'] = matches['home_team_name'].map(canonical_to_mv)
    home_mv = team_mv.rename(columns={'nationality': 'home_team_mv_lookup', 'market_value_million_eur': 'home_team_market_value'})
    
    matches = pd.merge(matches, home_mv, on='home_team_mv_lookup', how='left')
    
    # Attach away market value
    matches['away_team_mv_lookup'] = matches['away_team_name'].map(canonical_to_mv)
    away_mv = team_mv.rename(columns={'nationality': 'away_team_mv_lookup', 'market_value_million_eur': 'away_team_market_value'})
    
    matches = pd.merge(matches, away_mv, on='away_team_mv_lookup', how='left')
    
    # Drop lookup columns
    matches = matches.drop(columns=['home_team_mv_lookup', 'away_team_mv_lookup'])
    
    # Log coverage
    home_missing = matches['home_team_market_value'].isna().sum()
    away_missing = matches['away_team_market_value'].isna().sum()
    total_matches = len(matches)
    
    print(f"Matches missing Home Market Value: {home_missing} / {total_matches}")
    print(f"Matches missing Away Market Value: {away_missing} / {total_matches}")
    
    return matches
