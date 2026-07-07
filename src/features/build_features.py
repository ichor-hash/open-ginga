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
    
    # For the first match of a tournament, rest_days will be NaN. We can fill with a high number like 30, or leave as NaN.
    # We will leave as NaN for now, but models can fill it.
    
    return matches
