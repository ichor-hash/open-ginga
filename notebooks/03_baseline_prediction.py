#!/usr/bin/env python
# coding: utf-8

# # Ginga — Baseline Prediction
# Can we predict match outcomes using just the pre-match Elo difference?

# In[1]:


import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, classification_report

df = pd.read_parquet('../data/releases/v0.2/ginga_v0.2.parquet')


# ## Prepare Data
# We predict `result` (home team win, away team win, draw). We drop matches where Elo is missing.

# In[2]:


data = df.dropna(subset=['elo_difference', 'result']).copy()

# Map target to integers
target_map = {'home team win': 0, 'draw': 1, 'away team win': 2}
data['target'] = data['result'].map(target_map)

X = data[['elo_difference']]
y = data['target']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print(f"Train size: {len(X_train)}")
print(f"Test size: {len(X_test)}")


# ## Majority Class Baseline

# In[3]:


majority_class = y_train.mode()[0]
y_pred_baseline = [majority_class] * len(y_test)
baseline_acc = accuracy_score(y_test, y_pred_baseline)
print(f"Majority Class Accuracy: {baseline_acc:.3f}")


# ## Logistic Regression

# In[4]:


lr = LogisticRegression()
lr.fit(X_train, y_train)
y_pred_lr = lr.predict(X_test)
lr_acc = accuracy_score(y_test, y_pred_lr)
print(f"Logistic Regression Accuracy: {lr_acc:.3f}\n")
print(classification_report(y_test, y_pred_lr, target_names=['Home Win', 'Draw', 'Away Win'], zero_division=0))


# ## XGBoost

# In[5]:


xgb = XGBClassifier(eval_metric='mlogloss')
xgb.fit(X_train, y_train)
y_pred_xgb = xgb.predict(X_test)
xgb_acc = accuracy_score(y_test, y_pred_xgb)
print(f"XGBoost Accuracy: {xgb_acc:.3f}\n")
print(classification_report(y_test, y_pred_xgb, target_names=['Home Win', 'Draw', 'Away Win'], zero_division=0))

