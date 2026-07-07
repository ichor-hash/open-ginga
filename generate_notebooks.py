import nbformat as nbf
from pathlib import Path

def create_quickstart():
    nb = nbf.v4.new_notebook()
    
    nb['cells'] = [
        nbf.v4.new_markdown_cell("# Ginga — Quickstart\nThis notebook demonstrates how to load and inspect the Ginga dataset in under 30 seconds."),
        nbf.v4.new_code_cell("import pandas as pd\n\n# Load the latest release\ndf = pd.read_parquet('../data/releases/v0.2/ginga_v0.2.parquet')"),
        nbf.v4.new_markdown_cell("## Quick Inspection"),
        nbf.v4.new_code_cell("df.info()"),
        nbf.v4.new_code_cell("df.head()")
    ]
    return nb

def create_validation():
    nb = nbf.v4.new_notebook()
    
    nb['cells'] = [
        nbf.v4.new_markdown_cell("# Ginga — Dataset Validation\nThis notebook analyzes the data quality, coverage, and distributions of the dataset."),
        nbf.v4.new_code_cell("import pandas as pd\nimport matplotlib.pyplot as plt\nimport seaborn as sns\n\nsns.set_theme(style='whitegrid')\n\ndf = pd.read_parquet('../data/releases/v0.2/ginga_v0.2.parquet')"),
        nbf.v4.new_markdown_cell("## 1. Missing Values"),
        nbf.v4.new_code_cell("missing = df.isna().sum()\nmissing[missing > 0]"),
        nbf.v4.new_markdown_cell("## 2. Temporal Coverage"),
        nbf.v4.new_code_cell("df['match_year'] = pd.to_datetime(df['match_date']).dt.year\nplt.figure(figsize=(10, 4))\nsns.histplot(df['match_year'], bins=len(df['match_year'].unique()))\nplt.title('Matches per Year')\nplt.show()"),
        nbf.v4.new_markdown_cell("## 3. Elo Coverage\nPre-match Elo ratings are attached using a strict temporal as-of join to prevent target leakage."),
        nbf.v4.new_code_cell("home_elo_missing = df['home_team_elo'].isna().sum()\naway_elo_missing = df['away_team_elo'].isna().sum()\ntotal_matches = len(df)\n\nprint(f\"Matches missing Home Elo: {home_elo_missing} / {total_matches}\")\nprint(f\"Matches missing Away Elo: {away_elo_missing} / {total_matches}\")\n\n# Which teams are missing Elo?\nmissing_elo_teams = set(df[df['home_team_elo'].isna()]['home_team_name']).union(\n    set(df[df['away_team_elo'].isna()]['away_team_name']))\nprint(f\"\\nTeams missing at least one pre-match Elo rating:\\n{sorted(list(missing_elo_teams))}\")"),
        nbf.v4.new_markdown_cell("Most missing Elo ratings occur for teams playing in the earliest World Cups or debutants playing their first major international match.")
    ]
    return nb

def create_baseline():
    nb = nbf.v4.new_notebook()
    
    nb['cells'] = [
        nbf.v4.new_markdown_cell("# 03 - Baseline ML Prediction\n\nThis notebook demonstrates a baseline machine learning approach using the rich `v0.6` feature set:\n- Elo Difference\n- FIFA Ranking Difference\n- Market Value Difference\n- Host Advantage\n- Knockout Stage Stakes\n- Rest Days\n\nWe will compare a simple Logistic Regression against XGBoost and plot feature importance."),
        nbf.v4.new_code_cell("import pandas as pd\nimport numpy as np\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.linear_model import LogisticRegression\nfrom sklearn.metrics import accuracy_score, classification_report\nimport xgboost as xgb\nimport matplotlib.pyplot as plt\n\n# Load v0.6 dataset\ndf = pd.read_parquet('../data/processed/ginga_v0.6.parquet')"),
        nbf.v4.new_markdown_cell("## Feature Engineering & Imputation\n\nMany of our historical matches (pre-1992) lack FIFA rankings, and only the modern top 8 teams have market values. We will fill NaNs with 0 (for differences) or False (for booleans) to allow XGBoost to handle them natively."),
        nbf.v4.new_code_cell("# Fill NaNs\ndf['fifa_rank_difference'] = df['fifa_rank_difference'].fillna(0)\ndf['home_team_market_value'] = df['home_team_market_value'].fillna(0)\ndf['away_team_market_value'] = df['away_team_market_value'].fillna(0)\ndf['market_value_diff'] = df['home_team_market_value'] - df['away_team_market_value']\ndf['home_team_rest_days'] = df['home_team_rest_days'].fillna(30) # arbitrary high number for first match\ndf['away_team_rest_days'] = df['away_team_rest_days'].fillna(30)\ndf['rest_days_diff'] = df['home_team_rest_days'] - df['away_team_rest_days']\n\n# Define feature list\nfeatures = [\n    'elo_difference',\n    'fifa_rank_difference',\n    'market_value_diff',\n    'rest_days_diff',\n    'home_team_is_host',\n    'away_team_is_host',\n    'knockout_stage'\n]\n\n# Target is 0=Away Win, 1=Draw, 2=Home Win\ndef get_target(row):\n    if row['home_team_win']: return 2\n    if row['draw']: return 1\n    return 0\n\ndf['target'] = df.apply(get_target, axis=1)\n\n# Drop matches where Elo is completely missing just to be clean\nmodel_df = df.dropna(subset=['elo_difference']).copy()\n\nX = model_df[features]\ny = model_df['target']\n\nprint(f\"Dataset shape: {X.shape}\")"),
        nbf.v4.new_code_cell("# Split data chronologically (train on past, predict the future)\nX_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)\n\nprint(f\"Train size: {len(X_train)} | Test size: {len(X_test)}\")\n\n# Baseline: Majority Class (Predict Home Win always)\nmajority_class = y_train.mode()[0]\nmajority_preds = [majority_class] * len(y_test)\nprint(f\"Majority Class Accuracy: {accuracy_score(y_test, majority_preds):.3f}\")"),
        nbf.v4.new_markdown_cell("## Logistic Regression vs XGBoost"),
        nbf.v4.new_code_cell("lr = LogisticRegression(max_iter=1000)\nlr.fit(X_train, y_train)\nlr_preds = lr.predict(X_test)\nprint(f\"Logistic Regression Accuracy: {accuracy_score(y_test, lr_preds):.3f}\")\n\n# XGBoost\nxgb_model = xgb.XGBClassifier(use_label_encoder=False, eval_metric='mlogloss', max_depth=4)\nxgb_model.fit(X_train, y_train)\nxgb_preds = xgb_model.predict(X_test)\nprint(f\"XGBoost Accuracy: {accuracy_score(y_test, xgb_preds):.3f}\")"),
        nbf.v4.new_markdown_cell("## Feature Importance\nLet's see what features XGBoost found most useful."),
        nbf.v4.new_code_cell("fig, ax = plt.subplots(figsize=(10, 6))\nxgb.plot_importance(xgb_model, ax=ax, importance_type='gain', title='XGBoost Feature Importance (Gain)')\nplt.savefig('../docs/feature_importance.png')\nplt.show()")
    ]
    return nb

if __name__ == "__main__":
    out_dir = Path("notebooks")
    out_dir.mkdir(exist_ok=True)
    
    nbf.write(create_quickstart(), out_dir / "01_quickstart.ipynb")
    nbf.write(create_validation(), out_dir / "02_validation.ipynb")
    nbf.write(create_baseline(), out_dir / "03_baseline_prediction.ipynb")
    print("Notebooks created.")
