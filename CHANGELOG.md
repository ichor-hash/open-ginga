# Changelog

All notable changes to the Ginga dataset are documented here.

## [0.2] - 2026-07-07

### Added
- Historical pre-match Elo ratings for home and away teams.
- `home_team_elo` column: Elo rating before kickoff.
- `away_team_elo` column: Elo rating before kickoff.
- `elo_difference` column: home minus away Elo.
- Temporal as-of join prevents data leakage (only uses ratings from before match date).
- Elo-specific validation checks.

### Changed
- Repository restructured to professional layout (src/ subdirectories, data/raw/, data/releases/).

## [0.1] - 2026-07-07

### Added
- `matches_base` table: 1,312 FIFA World Cup matches (men's and women's).
- Canonical team identity mapping: 91 teams resolved across sources.
- 5 non-trivial team mappings: Chinese Taipei/Taiwan, Czech Republic/Czechia, Dutch East Indies/Indonesia, Republic of Ireland/Ireland, Zaire/DR Congo.
- Elo lookup names pre-attached to every row.
- Parquet and CSV output formats.
- 9-point validation suite.
- Full pipeline reproducibility.
