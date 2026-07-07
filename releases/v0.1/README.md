# Ginga v0.1

> An open, reproducible, versioned international football dataset.

## What's included

| File | Format | Rows | Columns |
|------|--------|------|---------|
| `matches_base.parquet` | Apache Parquet | 1,312 | 30 |
| `matches_base.csv` | CSV | 1,312 | 30 |

## Quick start

```python
import pandas as pd

df = pd.read_parquet("matches_base.parquet")
```

## What this release contains

**matches_base** is a clean, canonical table of every FIFA World Cup match (men's and women's) with:

- Standardized team names via an explicit identity mapping layer
- Parsed dates and typed columns (boolean, integer, date)
- Elo lookup names pre-attached for future enrichment
- Tournament metadata (stage, group, venue)

## Schema

| Column | Type | Description |
|--------|------|-------------|
| `match_id` | string | Unique match identifier |
| `tournament_id` | string | Tournament identifier |
| `tournament_name` | string | e.g. "2022 FIFA Men's World Cup" |
| `match_date` | date | Match date (YYYY-MM-DD) |
| `match_time` | string | Local kickoff time |
| `stage_name` | string | e.g. "group stage", "final" |
| `group_name` | string | e.g. "Group A" (null for knockouts) |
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

## Sources

| Source | License | Used for |
|--------|---------|----------|
| [WorldCups.ai](https://github.com/jfjelstul/worldcupsai-database) | CC BY-SA 4.0 | Match history, teams, tournaments |
| [Elo Ratings](https://eloratings.net) | CC0 | Team identity cross-reference |

## License

This derivative dataset is released under **CC BY-SA 4.0**, compatible with the WorldCups.ai source license.

## Reproducibility

This dataset is built by a deterministic pipeline:

```
python src/build_matches_base.py   # Build
python src/validate.py             # Validate
```

All source data, mapping files, and pipeline code are included in the repository.
