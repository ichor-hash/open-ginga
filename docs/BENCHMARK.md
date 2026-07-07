# Ginga Benchmark

This document tracks the performance of baseline machine learning models on the Ginga dataset. 

Providing a reproducible baseline establishes trust and gives future users a reference point to compare their own models against.

## Prediction Task
- **Target:** `result` (Home Win, Draw, Away Win)
- **Evaluation Metric:** Accuracy

## Baseline Model (Predicting Home Win / Draw / Away Win)

| Model | Features Used | v0.3 Accuracy | v0.6 Accuracy |
|---|---|---|---|
| **Majority Class** | None | 55.5% | 55.5% |
| **Logistic Regression** | Elo Diff (v0.3) + Rankings, MV, Host, Rest (v0.6) | 58.4% | **62.0%** |
| **XGBoost** | Elo Diff (v0.3) + Rankings, MV, Host, Rest (v0.6) | 48.6% | 57.6% |

### Takeaways
- The addition of FIFA Rankings, Squad Market Values, Host Advantage, and Rest Days provided a massive boost, taking Logistic Regression to a **62.0%** accuracy!
- XGBoost accuracy leaped by nearly 10 percentage points (from 48.6% to 57.6%).
- Football prediction generally peaks around 65-70% accuracy, meaning our dataset is well on its way to becoming state-of-the-art.

As new features are added to Ginga (FIFA rankings, squad values, rolling form), we will update this benchmark to track the dataset's increasing predictive power.
