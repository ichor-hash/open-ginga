# Ginga Methodology

## 1. Identity Resolution
The most critical challenge in merging football datasets is team identity canonicalization. A naive string merge results in massive data loss.

Ginga implements a strict "mapping layer" (`src/mapping/mappings/team_mapping.csv`) that manually resolves every team.

Five non-trivial mappings were resolved manually:
- Chinese Taipei -> Taiwan
- Czech Republic -> Czechia
- Dutch East Indies -> Indonesia
- Republic of Ireland -> Ireland
- Zaire -> Democratic Republic of Congo

The dataset uses the canonical historical name (e.g., Zaire) as the display name, but carries the `elo_name` for accurate temporal joins.

## 2. Temporal As-Of Join (Elo)
Pre-match Elo ratings are attached using a strict temporal as-of join.
For every match, the algorithm searches the Elo ratings for the `elo_name` of the team, and selects the most recent rating where `rating_date < match_date`.

This strict inequality ensures **zero target leakage**. The rating is always the strength of the team *before* the match kickoff.

Note: Elo coverage is ~96.5%. Missing values occur naturally for teams playing their first recorded match or debutants in early World Cups.

## 3. Validation Suite
Before any release is cut, the dataset must pass a 10-point validation check:
1. Row count exactly 1312
2. Unique `match_id`
3. No missing home teams
4. No missing away teams
5. Valid dates
6. Home != Away team
7. Non-negative scores
8. Elo coverage > 95%
9. Plausible Elo ranges (1000 - 2500)
10. Computable Elo difference

Any failure halts the build process.
