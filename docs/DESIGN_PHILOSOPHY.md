# Design Philosophy

Ginga is built around a single philosophy: **data shouldn't rot.**

Historically, datasets on Kaggle are uploaded once, age poorly, and are impossible to update because no one remembers how they were cleaned. 

Ginga fixes this by being a pipeline, not a static file.

### 1. No Manual Edits
The final ginga_v1.0.parquet file is never touched by human hands. If there is a data error, we fix it in the raw source files or in the Python build pipeline. The dataset is always built from scratch.

### 2. Zero Target Leakage
Predictive models are useless if they peek into the future. Ginga enforces strict temporal bounds:
- Elo ratings are attached based on the *most recent rating before kickoff*.
- FIFA Rankings are attached using strict *backward as-of joins*.
- A model trained on Ginga only knows what was knowable on the day of the match.

### 3. Maintainability
When the 2026 World Cup finishes, updating Ginga is as simple as:
1. Dropping the new match results into data/raw/worldcups_ai/
2. Dropping the latest Elo ratings into data/raw/elo/
3. Running python src/pipeline/build.py

This guarantees the dataset remains a living, useful resource for years.
