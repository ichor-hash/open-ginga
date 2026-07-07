# Ginga ⚽

**Ginga** is an open, reproducible data engine that unifies over 150 years of international football match history, team ratings, squad metadata, and analytics-ready features into a single machine-learning-ready resource.

## Mission Statement

When data scientists want to train computer vision models, they reach for ImageNet. When they want to train NLP models, they reach for Common Crawl. 

When someone wants to build a football analytics model, they should reach for **Ginga**.

Rather than being a static CSV dump that rots over time, Ginga is designed as a **versioned data pipeline**. It automatically ingests raw historical records from various providers (WorldCups.ai, EloRatings, FIFA), standardizes team identities, computes temporal joins without target leakage, and engineers advanced ML features natively.

*To learn more about how Ginga prevents target leakage and why it's built this way, read our [Design Philosophy](docs/DESIGN_PHILOSOPHY.md).*

## Quickstart (v1.0)

Ginga provides pre-compiled `Parquet` and `CSV` releases. For standard ML workflows, we automatically split the dataset into `train` (1930 - 2018) and `test` (2022 World Cup) to provide a standard benchmark for the community.

```python
import pandas as pd

# Load the v1.0 standard splits
train_df = pd.read_parquet('data/releases/v1.0/ginga_train_v1.0.parquet')
test_df = pd.read_parquet('data/releases/v1.0/ginga_test_v1.0.parquet')

# View the columns
print(train_df.info())
```

## What's Inside v1.0?

Ginga v1.0 contains **1,312 matches** spanning from the very first 1930 World Cup, spanning **42 columns** of rich, predictive features.

It is heavily engineered to prevent target leakage (e.g., attaching the Elo rating of a team from the day *before* the match kickoff).

**Engineered Features Include:**
- `elo_difference`: The strict pre-match historical Elo difference.
- `fifa_rank_difference`: The official pre-match FIFA ranking difference (post-1992).
- `home_team_is_host`: Boolean indicating host nation advantage.
- `rest_days_diff`: The dynamic difference in rest days between the two teams prior to kickoff.

For a full breakdown of every column, see the [Data Dictionary](docs/data_dictionary.md).

## Project Architecture

Ginga is not a dataset; it is a pipeline. The repository is structured to separate raw data, processing logic, and final releases.

```text
ginga/
├── data/
│   ├── raw/             # Unmodified sources (WorldCups.ai, Elo, Rankings, Market Value)
│   ├── interim/         # Intermediate parquet files generated during the build
│   ├── processed/       # Final artifact outputs (v1.0)
│   └── releases/        # Version-controlled permanent releases (v0.1 -> v1.0)
│
├── docs/                # Roadmaps, benchmarks, and data dictionaries
├── notebooks/           # Validation and baseline ML prediction notebooks
└── src/                 # The Python Data Engine
    ├── pipeline/        # The build.py orchestrator
    ├── mapping/         # The identity resolution layer (Team Mapping)
    └── enrichment/      # As-of temporal joins for Elo and Rankings
```

## Benchmarks

Ginga is rigorously tested. Our simple out-of-the-box baseline models prove that the dataset contains massive predictive power without target leakage:

- **Majority Class (always guess home win)**: 55.5%
- **Logistic Regression (Ginga v1.0 Features)**: 62.0%

See [BENCHMARK.md](docs/BENCHMARK.md) for full metrics and reproducible code.

## Future Updates

Ginga is built to be easily updated after every major tournament. To learn how to update the dataset for the 2026 World Cup, see [FUTURE_UPDATES.md](docs/FUTURE_UPDATES.md).

## License

The core Ginga pipeline is released under the MIT License. The derivative dataset output is released under a ShareAlike license (e.g., CC BY-SA 4.0), attributing WorldCups.ai and EloRatings.net as the original raw sources. See [sources.md](docs/sources.md) for attribution.
