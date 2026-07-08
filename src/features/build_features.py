import pandas as pd
import numpy as np

def compute_features(matches_df: pd.DataFrame, hosts_path: str, mapping_path: str) -> pd.DataFrame:
    """
    Computes and attaches v0.6 engineered features:
    - Host Advantage
    - Rest Days
    - (Knockout Stage is already boolean in matches_df: `knockout_stage`)
    """
    print("Computing engineered features...")
    matches = matches_df.copy()
    matches['match_date'] = pd.to_datetime(matches['match_date'])
    
    # -------------------------------------------------------------------
    # 1. Host Advantage
    # -------------------------------------------------------------------
    hosts = pd.read_csv(hosts_path)
    mapping = pd.read_csv(mapping_path)
    source_to_canonical = dict(zip(mapping['source_name'], mapping['canonical_name']))
    
    hosts['canonical_host'] = hosts['team_name'].map(source_to_canonical).fillna(hosts['team_name'])
    
    # Group hosts by tournament_id
    tournament_hosts = hosts.groupby('tournament_id')['canonical_host'].apply(set).to_dict()
    
    def is_host(row, team_col):
        tid = row['tournament_id']
        team = row[team_col]
        if tid in tournament_hosts and team in tournament_hosts[tid]:
            return True
        return False

    matches['home_team_is_host'] = matches.apply(lambda r: is_host(r, 'home_team_name'), axis=1)
    matches['away_team_is_host'] = matches.apply(lambda r: is_host(r, 'away_team_name'), axis=1)
    
    # -------------------------------------------------------------------
    # 2. Rest Days
    # -------------------------------------------------------------------
    # To compute rest days reliably within a tournament, we melt to a team-level view, 
    # sort by date, find date diff, then pivot back to match level.
    
    matches = matches.sort_values(['tournament_id', 'match_date', 'match_time'])
    
    # Home teams view
    home_view = matches[['match_id', 'tournament_id', 'match_date', 'home_team_name']].copy()
    home_view = home_view.rename(columns={'home_team_name': 'team'})
    home_view['is_home'] = True
    
    # Away teams view
    away_view = matches[['match_id', 'tournament_id', 'match_date', 'away_team_name']].copy()
    away_view = away_view.rename(columns={'away_team_name': 'team'})
    away_view['is_home'] = False
    
    team_matches = pd.concat([home_view, away_view]).sort_values(['tournament_id', 'team', 'match_date'])
    
    # Compute diff in days
    team_matches['prev_match_date'] = team_matches.groupby(['tournament_id', 'team'])['match_date'].shift(1)
    team_matches['rest_days'] = (team_matches['match_date'] - team_matches['prev_match_date']).dt.days
    
    # Separate back to home and away
    home_rest = team_matches[team_matches['is_home']][['match_id', 'rest_days']].rename(columns={'rest_days': 'home_team_rest_days'})
    away_rest = team_matches[~team_matches['is_home']][['match_id', 'rest_days']].rename(columns={'rest_days': 'away_team_rest_days'})
    
    matches = pd.merge(matches, home_rest, on='match_id', how='left')
    matches = pd.merge(matches, away_rest, on='match_id', how='left')
    
    # -------------------------------------------------------------------
    # 3. 5-Match Win Streaks
    # -------------------------------------------------------------------
    # Melt to team level, calculate rolling sum of wins, pivot back
    home_wins = matches[['match_id', 'tournament_id', 'match_date', 'home_team_name', 'home_team_win']].rename(columns={'home_team_name': 'team', 'home_team_win': 'win'})
    home_wins['is_home'] = True

    away_wins = matches[['match_id', 'tournament_id', 'match_date', 'away_team_name', 'away_team_win']].rename(columns={'away_team_name': 'team', 'away_team_win': 'win'})
    away_wins['is_home'] = False

    team_wins = pd.concat([home_wins, away_wins]).sort_values(['team', 'match_date'])
    
    # Calculate rolling win streak (excluding current match to prevent target leakage)
    # Using min_periods=1 so we get a number even if they haven't played 5 matches
    team_wins['win'] = team_wins['win'].astype(int)
    team_wins['win_streak_5'] = team_wins.groupby('team')['win'].transform(lambda x: x.shift(1).rolling(window=5, min_periods=1).sum())

    home_streak = team_wins[team_wins['is_home']][['match_id', 'win_streak_5']].rename(columns={'win_streak_5': 'home_team_win_streak_5'})
    away_streak = team_wins[~team_wins['is_home']][['match_id', 'win_streak_5']].rename(columns={'win_streak_5': 'away_team_win_streak_5'})

    matches = pd.merge(matches, home_streak, on='match_id', how='left')
    matches = pd.merge(matches, away_streak, on='match_id', how='left')
    
    # Fill NaN for teams with no prior matches
    matches['home_team_win_streak_5'] = matches['home_team_win_streak_5'].fillna(0)
    matches['away_team_win_streak_5'] = matches['away_team_win_streak_5'].fillna(0)

    return matches
