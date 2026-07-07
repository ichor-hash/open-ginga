# Ginga — Project Journal

A reproducible international football dataset that unifies match history, ratings, and metadata for analytics and machine learning.

---

## Sprint 1 — Foundation

**Goal:** Establish project structure and document data provenance.

**Deliverables:**
- Created `ginga/` directory structure: `data/`, `docs/`, `src/`
- Wrote `docs/sources.md` — license, purpose, and contents of each source dataset.
- Initialized Git repository.

**Decision:** Three source datasets identified:
1. **WorldCups.ai** (CC BY-SA 4.0) — 27-table relational database of FIFA World Cup history.
2. **Elo Ratings** (CC0) — Historical international team strength ratings.
3. **FIFA Player Performance & Market Value** (CC0) — Player attributes and valuations.

**Decision:** Player-level data deferred to Version 2. Version 1 focuses on team-level intelligence for match prediction.

---

## Sprint 2 — Data Inventory

**Goal:** Understand every table before writing any transformation code.

**Deliverables:**
- Moved all CSVs into `data/worldcups_ai/`, `data/elo/`, `data/market_value/`.
- Purged duplicate files from old workspace root.
- Created `src/inventory.py` — zero-dependency script that prints row count, column count, column names, and missing values for every CSV.

**Findings:**
- 29 tables inventoried, 350+ columns total.
- `matches_curated.csv` confirmed as the backbone table (1,313 rows, 36 columns, one row per match).
- `team_appearances_curated.csv` is the melted form (2 rows per match, 2,624 rows).
- `eloratings.csv` has 6,678 rows across 270 teams, with 31 missing rating values.

---

## Sprint 3 — Identity Resolution

**Goal:** Before any merge, solve the team name canonicalization problem.

**Problem:** The two primary sources use different names for the same teams. A naive `merge()` on raw strings silently drops rows.

**Deliverables:**
- Created `src/profile_teams.py` — extracts unique team names from both sources, writes them to `data/identity/`, and prints the overlap gap.
- Generated `data/identity/unique_matches_teams.csv` (91 teams).
- Generated `data/identity/unique_elo_teams.csv` (270 teams).

**Findings:**
- 86 of 91 match teams found directly in Elo data.
- 5 teams require manual mapping:

| WorldCups.ai       | Elo Equivalent                 |
|--------------------|--------------------------------|
| Chinese Taipei     | Taiwan                         |
| Czech Republic     | Czechia                        |
| Dutch East Indies  | Indonesia                      |
| Republic of Ireland| Ireland                        |
| Zaire              | Democratic Republic of Congo   |

- The Elo dataset also contains non-breaking spaces (U+00A0) in team names. `profile_teams.py` normalizes these before comparison.

**Next step:** Build `data/identity/team_mapping.csv` — the canonical mapping layer that every future merge passes through.

---

## Design Principles

1. **Never merge on raw strings.** Always merge through canonical names.
2. **Document provenance.** Every source is recorded with its license and contents.
3. **Inspect before transforming.** Inventory first, then map, then merge.
4. **Explicit mapping layers.** Team identity resolution is a first-class asset, not an afterthought.
5. **Reproducibility.** Every step is a script that can be re-run from source data.
