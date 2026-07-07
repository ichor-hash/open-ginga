# Ginga -- Project Journal

Ginga is an open, reproducible, versioned international football dataset that unifies over 150 years of match history, team ratings, squad metadata, and analytics-ready features into a machine learning-ready resource.

---

## Sprint 1 -- Foundation

**Goal:** Establish project structure and document data provenance.

**Deliverables:**
- Created `ginga/` directory structure: `data/`, `docs/`, `src/`
- Wrote `docs/sources.md` -- license, purpose, and contents of each source dataset.
- Initialized Git repository.

**Decision:** Three source datasets identified:
1. **WorldCups.ai** (CC BY-SA 4.0) -- 27-table relational database of FIFA World Cup history.
2. **Elo Ratings** (CC0) -- Historical international team strength ratings.
3. **FIFA Player Performance & Market Value** (CC0) -- Player attributes and valuations.

**Decision:** Player-level data deferred to Version 2. Version 1 focuses on team-level intelligence for match prediction.

---

## Sprint 2 -- Data Inventory

**Goal:** Understand every table before writing any transformation code.

**Deliverables:**
- Moved all CSVs into `data/worldcups_ai/`, `data/elo/`, `data/market_value/`.
- Purged duplicate files from old workspace root.
- Created `src/inventory.py` -- zero-dependency script that prints row count, column count, column names, and missing values for every CSV.

**Findings:**
- 29 tables inventoried, 350+ columns total.
- `matches_curated.csv` confirmed as the backbone table (1,312 rows, 36 columns, one row per match).
- `team_appearances_curated.csv` is the melted form (2 rows per match, 2,624 rows).
- `eloratings.csv` has 6,678 rows across 270 teams, with 31 missing rating values.

---

## Sprint 3 -- Identity Resolution

**Goal:** Before any merge, solve the team name canonicalization problem.

**Problem:** The two primary sources use different names for the same teams. A naive `merge()` on raw strings silently drops rows.

**Deliverables:**
- Created `src/profile_teams.py` -- extracts unique team names from both sources, writes them to `data/identity/`, and prints the overlap gap.
- Generated `data/identity/unique_matches_teams.csv` (91 teams).
- Generated `data/identity/unique_elo_teams.csv` (270 teams).

**Findings:**
- 86 of 91 match teams found directly in Elo data.
- 5 teams require manual mapping:

| WorldCups.ai | Elo Equivalent |
|---|---|
| Chinese Taipei | Taiwan |
| Czech Republic | Czechia |
| Dutch East Indies | Indonesia |
| Republic of Ireland | Ireland |
| Zaire | Democratic Republic of Congo |

- The Elo dataset also contains non-breaking spaces (U+00A0) in team names. `profile_teams.py` normalizes these before comparison.

---

## Sprint 4 -- Ginga v0.1 Release

**Goal:** Produce the first analytics-ready table and ship it.

### Stage A: Team Mapping Layer
- Built `data/identity/team_mapping.csv` -- all 91 WorldCups.ai teams mapped to their Elo lookup name and a canonical display name.
- Canonical names preserve the historical name used during the match era (e.g., "Zaire" stays "Zaire"). The `elo_name` column carries the lookup key for Elo joins.

### Stage B: matches_base Pipeline
- Built `src/build_matches_base.py`:
  - Loads `matches_curated.csv` and `team_mapping.csv`.
  - Applies canonical team names + attaches `elo_name` for each team.
  - Parses dates, casts booleans and scores to proper types.
  - Drops redundant columns (match_name, replayed, replay, stadium_id, score string, margins).
  - Outputs `data/processed/matches_base.parquet` (110 KB) and `matches_base.csv` (458 KB).
  - Final shape: 1,312 rows x 30 columns.

### Stage C: Validation
- Built `src/validate.py` with 9 integrity checks:
  1. Row count = 1,312.
  2. `match_id` is unique.
  3. No missing `home_team_name`.
  4. No missing `away_team_name`.
  5. All `match_date` values are valid dates.
  6. `home_team_id != away_team_id` for every row.
  7. All team names exist in `team_mapping.csv`.
  8. All Elo lookup names are populated.
  9. All scores are non-negative.
- All 9 checks pass.

### Stage D: Release
- Created `releases/v0.1/` with:
  - `matches_base.parquet`
  - `matches_base.csv`
  - `README.md` (schema, sources, license, quick start)
  - `CHANGELOG.md`

---

## Roadmap

| Version | Scope | Status |
|---------|-------|--------|
| v0.1 | Clean backbone table with canonical team names | Done |
| v0.2 | Attach pre-match Elo ratings | Next |
| v0.3 | Tournament metadata enrichment | Planned |
| v1.0 | Full release: `ginga_v1.parquet` + `ginga_v1.csv` | Planned |
| v1.1+ | FIFA rankings, squad metadata, market values | Future |
| v2.0 | Engineered feature store | Future |

---

## Design Principles

1. **Never merge on raw strings.** Always merge through canonical names.
2. **Document provenance.** Every source is recorded with its license and contents.
3. **Inspect before transforming.** Inventory first, then map, then merge.
4. **Explicit mapping layers.** Team identity resolution is a first-class asset, not an afterthought.
5. **Reproducibility.** Every step is a script that can be re-run from source data.
6. **Ship finished artifacts.** Each version is a complete, usable product -- not "coming soon."
7. **Isolate pipeline stages.** Raw -> matches_base -> elo_enriched -> feature_store -> ginga_v1. Each stage produces a new dataset.


