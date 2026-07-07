# Ginga Schema (v0.2)

The current release contains 33 columns.

| Column | Type | Description |
|--------|------|-------------|
| `match_id` | string | Unique match identifier |
| `tournament_id` | string | Tournament identifier |
| `tournament_name` | string | e.g., "2022 FIFA Men's World Cup" |
| `match_date` | date | Match date (YYYY-MM-DD) |
| `match_time` | string | Local kickoff time |
| `stage_name` | string | e.g., "group stage", "final" |
| `group_name` | string | e.g., "Group A" (null for knockouts) |
| `group_stage` | bool | True if group stage match |
| `knockout_stage` | bool | True if knockout match |
| `stadium_name` | string | Venue name |
| `city_name` | string | Host city |
| `country_name` | string | Host country |
| `home_team_id` | string | Home team identifier |
| `home_team_name` | string | Canonical home team name |
| `home_team_code` | string | 3-letter team code |
| `home_team_elo_name` | string | Name used for Elo lookup |
| `away_team_id` | string | Away team identifier |
| `away_team_name` | string | Canonical away team name |
| `away_team_code` | string | 3-letter team code |
| `away_team_elo_name` | string | Name used for Elo lookup |
| `home_team_score` | int | Goals scored by home team |
| `away_team_score` | int | Goals scored by away team |
| `extra_time` | bool | Whether match went to extra time |
| `penalty_shootout` | bool | Whether match went to penalties |
| `home_team_score_penalties` | int | Penalty score (null if no shootout) |
| `away_team_score_penalties` | int | Penalty score (null if no shootout) |
| `result` | string | "home team win", "away team win", "draw" |
| `home_team_win` | bool | True if home team won |
| `away_team_win` | bool | True if away team won |
| `draw` | bool | True if match was a draw |
| `home_team_elo` | int | Pre-match Elo rating for home team |
| `away_team_elo` | int | Pre-match Elo rating for away team |
| `elo_difference` | int | Home Elo minus Away Elo |
