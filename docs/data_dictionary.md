# Ginga Data Dictionary

## Match Identifiers
- `match_id` (string): Unique identifier. Source: WorldCups.ai. Example: "M-1930-01"
- `tournament_id` (string): Tournament identifier. Source: WorldCups.ai. Example: "WC-1930"
- `tournament_name` (string): Full name. Source: WorldCups.ai. Example: "1930 FIFA Men's World Cup"

## Temporal & Spatial
- `match_date` (date): Date of kickoff. Source: WorldCups.ai. Example: "1930-07-13"
- `match_time` (string): Local kickoff time. Source: WorldCups.ai. Example: "15:00"
- `stadium_name` (string): Venue name. Source: WorldCups.ai. Example: "Estadio Pocitos"
- `city_name` (string): Host city. Source: WorldCups.ai. Example: "Montevideo"
- `country_name` (string): Host country. Source: WorldCups.ai. Example: "Uruguay"

## Tournament Structure
- `stage_name` (string): Stage of tournament. Source: WorldCups.ai. Example: "group stage"
- `group_name` (string): Name of group, null if knockout. Source: WorldCups.ai. Example: "Group 1"
- `group_stage` (bool): True if group stage. Source: WorldCups.ai. Example: True
- `knockout_stage` (bool): True if knockout. Source: WorldCups.ai. Example: False

## Teams
- `home_team_id` (string): ID. Source: WorldCups.ai. Example: "T-26"
- `home_team_name` (string): Canonical name. Source: Ginga Mapping. Example: "France"
- `home_team_code` (string): 3-letter code. Source: WorldCups.ai. Example: "FRA"
- `home_team_elo_name` (string): Lookup key. Source: Ginga Mapping. Example: "France"
- `away_team_id` (string): ID. Source: WorldCups.ai. Example: "T-45"
- `away_team_name` (string): Canonical name. Source: Ginga Mapping. Example: "Mexico"
- `away_team_code` (string): 3-letter code. Source: WorldCups.ai. Example: "MEX"
- `away_team_elo_name` (string): Lookup key. Source: Ginga Mapping. Example: "Mexico"

## Match Results
- `home_team_score` (int): Home goals (including ET). Source: WorldCups.ai. Example: 4
- `away_team_score` (int): Away goals (including ET). Source: WorldCups.ai. Example: 1
- `extra_time` (bool): Match went to ET. Source: WorldCups.ai. Example: False
- `penalty_shootout` (bool): Match went to penalties. Source: WorldCups.ai. Example: False
- `home_team_score_penalties` (int): Penalty score. Source: WorldCups.ai. Example: null
- `away_team_score_penalties` (int): Penalty score. Source: WorldCups.ai. Example: null
- `result` (string): Match outcome. Source: WorldCups.ai. Example: "home team win"
- `home_team_win` (bool): True if home win. Source: WorldCups.ai. Example: True
- `away_team_win` (bool): True if away win. Source: WorldCups.ai. Example: False
- `draw` (bool): True if draw. Source: WorldCups.ai. Example: False

## Historical Ratings
- `home_team_elo` (int): Elo before kickoff. Source: Elo Ratings. Example: 1850
- `away_team_elo` (int): Elo before kickoff. Source: Elo Ratings. Example: 1620
- `elo_difference` (int): Home - Away. Source: Computed. Example: 230
