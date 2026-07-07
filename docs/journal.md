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

---

## Sprint 5 -- Repo Restructure & v0.2 Release

**Goal:** Professionalize the repository structure and enrich the dataset with historical pre-match Elo ratings.

### Stage A: Repository Restructure
- Reorganized project into a professional data engineering layout (e.g., `data/raw`, `src/pipeline`, `docs/`).
- Added top-level project files: `README.md`, `CITATION.cff`, `CHANGELOG.md`, `LICENSE`, `requirements.txt`.
- Created detailed documentation: `docs/architecture.md`, `docs/schema.md`, `docs/data_dictionary.md`, `docs/methodology.md`, `docs/ROADMAP.md`.
- Frozen `v0.1` via git tag prior to restructure to preserve its exact state.

### Stage B: Historical Rating Enrichment (v0.2)
- Built `src/enrichment/elo.py` to handle rating attachment.
- **Key Design Decision:** Implemented a temporal as-of join. For any given match, the pipeline looks up the team's most recent Elo rating recorded *strictly before* the match kickoff date (`rating_date < match_date`).
- This design completely eliminates target leakage, making the dataset safe for predictive modeling.

### Stage C: Pipeline Orchestration
- Rewrote `src/pipeline/build.py` to orchestrate the entire flow end-to-end:
  1. Canonical Matches (`matches_base`)
  2. Historical Rating Enrichment (`matches_elo`)
  3. Validation
  4. Release Builder
- Updated validation logic to accommodate expected missing Elo ratings (e.g., debutant teams playing their first international match). Validation now checks for >95% Elo coverage.

### Stage D: Release
- Generated `ginga_v0.2.parquet` and `ginga_v0.2.csv`.
- Final shape: 1,312 rows x 33 columns.
- Elo coverage achieved: ~96.5% (93 missing ratings across 2,624 team-match instances).

---

## Roadmap
---

## Sprint 6 -- Proving Ginga (v0.3)

**Goal:** Shift focus from feature development to building trust. Prove that the dataset is immediately usable before adding new data sources.

### Stage A: Architectural Strategy
- Drafted `docs/FUTURE_UPDATES.md` detailing the "open-source data engine" philosophy.
- Established a strict versioning policy ensuring immutable historical datasets while providing a path to incorporate ongoing tournaments (e.g., 2026 World Cup) via config-driven pipeline builds.

### Stage B: Usability Notebooks
- Built three foundational Jupyter notebooks in `notebooks/`:
  - `01_quickstart.ipynb`: Demonstrates loading the dataset in under 30 seconds.
  - `02_validation.ipynb`: Provides transparent EDA on missing values, date ranges, and Elo coverage.
  - `03_baseline_prediction.ipynb`: Implements Logistic Regression and XGBoost to predict match outcomes based solely on Elo difference.

### Stage C: Benchmarking
- Established `docs/BENCHMARK.md`.
- Baseline Logistic Regression achieved 58.4% accuracy (beating the 55.5% majority class baseline), proving that the `elo_difference` feature contains strong predictive signal without target leakage.

### Stage D: Release
- Tagged `v0.3` to mark the completion of the validation and trust phase.
- Published project to GitHub repository `open-ginga`.
The roadmap has been extracted to `docs/ROADMAP.md`.

---

## Design Principles

1. **Never merge on raw strings.** Always merge through canonical names.
2. **Document provenance.** Every source is recorded with its license and contents.
3. **Inspect before transforming.** Inventory first, then map, then merge.
4. **Explicit mapping layers.** Team identity resolution is a first-class asset, not an afterthought.
5. **Reproducibility.** Every step is a script that can be re-run from source data.
6. **Ship finished artifacts.** Each version is a complete, usable product -- not "coming soon."
7. **Isolate pipeline stages.** Raw -> matches_base -> elo_enriched -> feature_store -> ginga_v1. Each stage produces a new dataset.



### Sprint 7: Feature Engineering & V0.6 Release
**Goal**: Integrate FIFA Rankings, Squad Market Values, and engineered features (Rest Days, Host Advantage) to improve predictive accuracy.
**Execution**:
- Restructured the pipeline into stages in src/pipeline/build.py.
- Built mapping and profiling for the newly added FIFA rankings dataset (v0.4).
- Aggregated generic squad market value metrics for the top 8 nations (v0.5).
- Engineered host_advantage and rest_days dynamically by scanning tournament matches chronologically (v0.6).
- Ran the ML baseline again. Logistic Regression jumped to **62.0%** (a 3.6% gain from v0.3), and XGBoost leaped by nearly 10% (from 48.6% to 57.6%).
**Outcome**: The dataset is successfully demonstrating that its curated metadata holds genuine signal. Tagged as v0.6.

### Sprint 8: Ginga v1.0 Public Release
**Goal**: Finalize documentation, prepare the repository for public consumption, and release v1.0.
**Execution**:
- Overhauled README.md to establish Ginga as a premier data engine with quickstarts and mission statements.
- Wrote docs/data_dictionary.md detailing all 42 engineered features and columns.
- Cleaned up remaining unused code, updated versioning, and ran the final build pipeline to generate ginga_v1.0.parquet.
**Outcome**: Ginga v1.0 is officially complete, tagged, and pushed to GitHub. Ready for Kaggle upload.
