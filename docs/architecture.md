# Pipeline Architecture

The Ginga dataset is built via a deterministic pipeline. Each stage produces a distinct artifact, ensuring reproducibility and allowing consumers to choose their preferred level of processing.

```
Raw Sources
      |
      v
Ingestion
      |
      v
Canonical Matches (matches_base)
      |
      v
Historical Rating Enrichment (matches_elo)
      |
      v
Validation
      |
      v
Release Builder (ginga_v0.2)
```

## 1. Raw Sources
Untouched upstream data from WorldCups.ai, Elo Ratings, etc., stored in `data/raw/`.

## 2. Canonical Matches (matches_base)
Reads the raw match history and applies the `team_mapping.csv` layer to resolve identity conflicts (e.g., "Zaire" vs "Democratic Republic of Congo"). Also standardizes data types.

## 3. Historical Rating Enrichment (matches_elo)
Uses a temporal as-of join to attach pre-match Elo ratings. For each match, the pipeline finds the most recent rating recorded *before* the kickoff date to completely prevent target leakage.

## 4. Validation
A comprehensive test suite checks row counts, unique IDs, non-null constraints, and data ranges (e.g., Elo coverage). Any failure halts the pipeline.

## 5. Release Builder
Exports the validated dataframe as both Apache Parquet and CSV to `data/releases/` and `data/processed/`.
