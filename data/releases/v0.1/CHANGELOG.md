# Changelog

All notable changes to the Ginga dataset are documented here.

## [0.1] - 2026-07-07

### Added
- `matches_base` table: 1,312 FIFA World Cup matches (men's and women's) from WorldCups.ai.
- Canonical team identity mapping: 91 teams resolved across sources.
- 5 non-trivial team mappings: Chinese Taipei/Taiwan, Czech Republic/Czechia, Dutch East Indies/Indonesia, Republic of Ireland/Ireland, Zaire/DR Congo.
- Elo lookup names pre-attached to every row for future enrichment.
- Parquet and CSV output formats.
- 9-point validation suite.
- Full pipeline reproducibility (`build_matches_base.py` + `validate.py`).

### Sources
- WorldCups.ai (CC BY-SA 4.0) — match history backbone.
- Elo Ratings (CC0) — team identity cross-reference.

### Not included (planned for future releases)
- Pre-match Elo ratings (v0.2).
- Tournament metadata enrichment (v0.3).
- Ginga v1.0 full release.
