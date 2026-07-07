# Ginga Benchmark

This document tracks the performance of baseline machine learning models on the Ginga dataset. 

Providing a reproducible baseline establishes trust and gives future users a reference point to compare their own models against.

## Prediction Task
- **Target:** `result` (Home Win, Draw, Away Win)
- **Evaluation Metric:** Accuracy

## v0.3 Baseline Performance

These baselines were generated using the `03_baseline_prediction.ipynb` notebook on the `ginga_v0.2` release. The only feature used is the pre-match `elo_difference`.

| Model | Accuracy | Features Used |
|-------|----------|---------------|
| **Majority Class** (Always predict Home Win) | 55.5% | None |
| **Logistic Regression** | 58.4% | `elo_difference` |
| **XGBoost Classifier** | 48.6% | `elo_difference` |

### Observations
1. **Home Advantage is Strong:** Predicting the home team to win yields a 55.5% accuracy natively. 
2. **Elo is Predictive:** A simple Logistic Regression on just the Elo difference pushes accuracy up to 58.4%, proving the `elo_difference` feature is informative and correctly constructed without target leakage.
3. **XGBoost Needs More Features:** XGBoost struggles to beat the simple linear baseline when provided with only a single continuous feature. This demonstrates the need for the future feature engineering sprint (v0.6).

As new features are added to Ginga (FIFA rankings, squad values, rolling form), we will update this benchmark to track the dataset's increasing predictive power.
