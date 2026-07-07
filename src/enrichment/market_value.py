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
    
    matches = matches_df.copy()
    
    # Attach home market value
    home_mv = team_mv.rename(columns={'market_value_million_eur': 'home_team_market_value'})
    matches = pd.merge(matches, home_mv, left_on='home_team_name', right_on='nationality', how='left').drop(columns=['nationality'])
    
    # Attach away market value
    away_mv = team_mv.rename(columns={'market_value_million_eur': 'away_team_market_value'})
    matches = pd.merge(matches, away_mv, left_on='away_team_name', right_on='nationality', how='left').drop(columns=['nationality'])
    
    # Log coverage
    home_missing = matches['home_team_market_value'].isna().sum()
    away_missing = matches['away_team_market_value'].isna().sum()
    total_matches = len(matches)
    
    print(f"Matches missing Home Market Value: {home_missing} / {total_matches}")
    print(f"Matches missing Away Market Value: {away_missing} / {total_matches}")
    
    return matches
