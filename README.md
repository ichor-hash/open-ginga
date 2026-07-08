# Ginga (v1.0)

I love playing football. 

A while ago, I wanted to build a machine learning model to predict international football matches. The problem was the data. Everything I found online was incomplete—missing columns, missing historical context, or too few data points to train a serious model.

So instead of building the model, I built the dataset. 

Ginga is a clean, mathematically safe, historically complete dataset of international football matches from 1930 to today. It is built for football enthusiasts, students, and ML researchers who want to spend their time building models, not cleaning data.

## Quickstart

Load the standard machine learning splits in one second:

`python
import pandas as pd

# Train: All matches 1930 - 2018
train_df = pd.read_parquet('data/releases/v1.0/ginga_train_v1.0.parquet')

# Test: The 2022 World Cup
test_df = pd.read_parquet('data/releases/v1.0/ginga_test_v1.0.parquet')

print(train_df.info())
`

## What's Inside?

Every match is enriched with data guaranteed to be known *before kickoff*, eliminating target leakage:

- **Historical Elo Ratings**: Pre-match Elo ratings for both teams (from 1930 onwards).
- **FIFA Rankings**: Official pre-match FIFA rankings and point differences (1992 onwards).
- **Market Values**: Aggregate squad valuations for top-tier nations.
- **Engineered Context**: est_days, knockout_stage, and is_host flags.

See docs/data_dictionary.md for a full breakdown.

## How it's Built

Ginga is not manually maintained. It is a reproducible pipeline.
1. Raw CSV files sit in data/raw/
2. python src/pipeline/build.py orchestrates the joins, mapping, and feature engineering.
3. The final dataset drops into data/releases/v1.0/

If you find a bug, fix the source data or the pipeline. Never edit the final Parquet file by hand.

## License

CC0 Public Domain. Use it to build whatever you want.

## Acknowledgments
Ginga is built on the shoulders of giants. This pipeline would not be possible without the incredible open-source data collection efforts of the following sources:
- **Base Match Data**: Sourced from the historical archives at WorldCups.ai.
- **Historical Elo Ratings**: Sourced from the global rating tracking at EloRatings.net.
- **FIFA Rankings**: Official historical rankings published by FIFA.
- **Market Values**: Derived from historical squad valuations on Transfermarkt.

*Ginga is a derivative, programmatic unification of these sources. All credit for the raw data collection belongs to the original authors.*
