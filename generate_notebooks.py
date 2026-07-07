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
        nbf.v4.new_markdown_cell("# Ginga — Baseline Prediction\nCan we predict match outcomes using just the pre-match Elo difference?"),
        nbf.v4.new_code_cell("import pandas as pd\nimport numpy as np\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.linear_model import LogisticRegression\nfrom xgboost import XGBClassifier\nfrom sklearn.metrics import accuracy_score, classification_report\n\ndf = pd.read_parquet('../data/releases/v0.2/ginga_v0.2.parquet')"),
        nbf.v4.new_markdown_cell("## Prepare Data\nWe predict `result` (home team win, away team win, draw). We drop matches where Elo is missing."),
        nbf.v4.new_code_cell("data = df.dropna(subset=['elo_difference', 'result']).copy()\n\n# Map target to integers\ntarget_map = {'home team win': 0, 'draw': 1, 'away team win': 2}\ndata['target'] = data['result'].map(target_map)\n\nX = data[['elo_difference']]\ny = data['target']\n\nX_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)\n\nprint(f\"Train size: {len(X_train)}\")\nprint(f\"Test size: {len(X_test)}\")"),
        nbf.v4.new_markdown_cell("## Majority Class Baseline"),
        nbf.v4.new_code_cell("majority_class = y_train.mode()[0]\ny_pred_baseline = [majority_class] * len(y_test)\nbaseline_acc = accuracy_score(y_test, y_pred_baseline)\nprint(f\"Majority Class Accuracy: {baseline_acc:.3f}\")"),
        nbf.v4.new_markdown_cell("## Logistic Regression"),
        nbf.v4.new_code_cell("lr = LogisticRegression()\nlr.fit(X_train, y_train)\ny_pred_lr = lr.predict(X_test)\nlr_acc = accuracy_score(y_test, y_pred_lr)\nprint(f\"Logistic Regression Accuracy: {lr_acc:.3f}\\n\")\nprint(classification_report(y_test, y_pred_lr, target_names=['Home Win', 'Draw', 'Away Win'], zero_division=0))"),
        nbf.v4.new_markdown_cell("## XGBoost"),
        nbf.v4.new_code_cell("xgb = XGBClassifier(eval_metric='mlogloss')\nxgb.fit(X_train, y_train)\ny_pred_xgb = xgb.predict(X_test)\nxgb_acc = accuracy_score(y_test, y_pred_xgb)\nprint(f\"XGBoost Accuracy: {xgb_acc:.3f}\\n\")\nprint(classification_report(y_test, y_pred_xgb, target_names=['Home Win', 'Draw', 'Away Win'], zero_division=0))")
    ]
    return nb

if __name__ == "__main__":
    out_dir = Path("notebooks")
    out_dir.mkdir(exist_ok=True)
    
    nbf.write(create_quickstart(), out_dir / "01_quickstart.ipynb")
    nbf.write(create_validation(), out_dir / "02_validation.ipynb")
    nbf.write(create_baseline(), out_dir / "03_baseline_prediction.ipynb")
    print("Notebooks created.")
