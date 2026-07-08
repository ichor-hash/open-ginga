# open-ginga (v1.0)

When you download a standard CSV dump of international football matches, it is usually unmaintained. If someone attached FIFA rankings or Elo ratings, they likely merged it improperly, causing your model to "know" the ranking from *after* the match. You waste weeks cleaning data, fixing target leakage, and managing temporal joins instead of training models.

**open-ginga** solves this. It is a clean, mathematically safe, historically complete dataset of international football matches from 1930 to 2023. It is engineered for a single purpose: **training machine learning models to predict match outcomes before the referee blows the whistle.**

## Why open-ginga?

Every match is enriched with data guaranteed to be known *before kickoff*, eliminating target leakage:

- **1,312 Matches, 3,801 Goals**: Covering the entire modern history of the Men's World Cup and Qualifiers.
- **Historical Elo Ratings**: 93 years of Elo ratings dynamically attached to every match since 1930.
- **FIFA Rankings**: Official pre-match FIFA rankings and point differences (1992 onwards).
- **Engineered Context**: Automatically computes `rest_days` between matches and detects `is_host` flags to measure home advantage.

We explicitly stripped out all in-game events (specific starting XIs, managers, yellow cards, penalty shootouts). If you feed that data into a prediction model, the model is cheating by looking into the future. open-ginga is strictly a **pre-match** dataset.

## Quickstart

Load the standard machine learning splits in seconds:

```python
import pandas as pd

# Train: All historical matches (1930 - 2018)
train_df = pd.read_parquet('data/releases/v1.0/ginga_train_v1.0.parquet')

# Test: The 2022 World Cup
test_df = pd.read_parquet('data/releases/v1.0/ginga_test_v1.0.parquet')

print(train_df.info())
```

*See `docs/data_dictionary.md` for a full breakdown of all 42 features.*

## Reproducible Build Pipeline

open-ginga is not just a static file. It is a reproducible data engineering pipeline.
1. Raw CSV files sit in `data/raw/`
2. `python src/pipeline/build.py` orchestrates strict temporal as-of joins, mapping, and feature engineering.
3. The final mathematically safe dataset drops into `data/releases/v1.0/`

If you find a bug, fix the source data or the pipeline. Never edit the final Parquet file by hand.

## License

**CC0 Public Domain.** 
Use it to build whatever you want. No attribution required, though tagging the dataset on Kaggle is appreciated.

## Acknowledgments

open-ginga is built on the shoulders of giants. This pipeline would not be possible without the incredible open-source data collection efforts of the following sources:
- **Base Match Data**: Sourced from the historical archives at WorldCups.ai.
- **Historical Elo Ratings**: Sourced from the global rating tracking at EloRatings.net.
- **FIFA Rankings**: Official historical rankings published by FIFA.
- **Market Values**: Derived from historical squad valuations on Transfermarkt.

*open-ginga is a derivative, programmatic unification of these sources. All credit for the raw data collection belongs to the original authors.*
