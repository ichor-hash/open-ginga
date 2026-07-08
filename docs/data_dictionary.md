# Ginga Data Dictionary (v1.0)

This document describes all 44 columns available in the `ginga_v1.0.parquet` and `ginga_v1.0.csv` dataset.

## Identifiers
| Column | Type | Description |
|---|---|---|
| `match_id` | String | Unique identifier for the match. |
| `tournament_id` | String | Unique identifier for the tournament. |
| `tournament_name` | String | Name of the tournament (e.g., "1930 FIFA World Cup"). |

## Match Context
| Column | Type | Description |
|---|---|---|
| `match_date` | Date | The date the match was played (YYYY-MM-DD). |
| `match_time` | String | The local time the match kicked off. |
| `stage_name` | String | The official stage of the match (e.g., "final", "group stage"). |
| `group_name` | String | The group name if in the group stage. |
| `group_stage` | Boolean | `True` if the match occurred during the group stage. |
| `knockout_stage` | Boolean | `True` if the match occurred during the knockout stage. |
| `stadium_name` | String | Name of the stadium. |
| `city_name` | String | City where the stadium is located. |
| `country_name` | String | Country where the match was played. |

## Team Identifiers
| Column | Type | Description |
|---|---|---|
| `home_team_id` | String | Unique identifier for the home team. |
| `home_team_name` | String | Canonical name of the home team. |
| `home_team_code` | String | 3-letter code for the home team. |
| `home_team_elo_name` | String | The name used to look up the team in the Elo database. |
| `away_team_id` | String | Unique identifier for the away team. |
| `away_team_name` | String | Canonical name of the away team. |
| `away_team_code` | String | 3-letter code for the away team. |
| `away_team_elo_name` | String | The name used to look up the team in the Elo database. |

## Outcomes
| Column | Type | Description |
|---|---|---|
| `home_team_score` | Integer | Goals scored by the home team (regular time + extra time). |
| `away_team_score` | Integer | Goals scored by the away team (regular time + extra time). |
| `extra_time` | Boolean | `True` if the match went to extra time. |
| `penalty_shootout` | Boolean | `True` if the match went to a penalty shootout. |
| `home_team_score_penalties` | Integer | Penalties scored by the home team (if applicable). |
| `away_team_score_penalties` | Integer | Penalties scored by the away team (if applicable). |
| `result` | String | The outcome of the match (`home team win`, `away team win`, `draw`). |
| `home_team_win` | Boolean | `True` if the home team won the match. |
| `away_team_win` | Boolean | `True` if the away team won the match. |
| `draw` | Boolean | `True` if the match was a draw. |

## Engineered Features (v0.6+)
| Column | Type | Description |
|---|---|---|
| `home_team_elo` | Integer | The official Elo rating of the home team *before* the match. |
| `away_team_elo` | Integer | The official Elo rating of the away team *before* the match. |
| `elo_difference` | Integer | `home_team_elo` - `away_team_elo`. |
| `home_team_fifa_rank` | Integer | The FIFA Men's Ranking of the home team *before* the match (post-1992). |
| `away_team_fifa_rank` | Integer | The FIFA Men's Ranking of the away team *before* the match (post-1992). |
| `fifa_rank_difference` | Integer | `home_team_fifa_rank` - `away_team_fifa_rank`. |
| `home_team_market_value` | Float | The aggregated squad market value of the home team in Millions EUR (if available). |
| `away_team_market_value` | Float | The aggregated squad market value of the away team in Millions EUR (if available). |
| `home_team_is_host` | Boolean | `True` if the home team is the official host nation of the tournament. |
| `away_team_is_host` | Boolean | `True` if the away team is the official host nation of the tournament. |
| `home_team_rest_days` | Float | The number of days since the home team's last match in the tournament. |
| `away_team_rest_days` | Float | The number of days since the away team's last match in the tournament. |
| `home_team_win_streak_5` | Integer | The number of wins the home team had in their previous 5 matches (pre-match). |
| `away_team_win_streak_5` | Integer | The number of wins the away team had in their previous 5 matches (pre-match). |
