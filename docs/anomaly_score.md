# Anomaly Score Calculation - Expense Testing Scripts

Summary: Isolation Forest Explanation, and Anomaly Scoring line by line walkthrough

---
Imagine you're in a big playground with **lots of kids** playing. Most kids are doing normal stuff—swinging, sliding, playing tag. But then you spot one kid who's wearing a superhero costume and juggling pineapples. Weird, right? That kid stands out.

![alt text](isolationforest_comic.png)
🧠 **Isolation Forest** is like a smart game that tries to find the “pineapple-juggling superhero” in a crowd of normal kids. Here's how it works:

---

### 🌲 The Forest Part
- It builds a bunch of **trees**—not real ones, but decision trees that ask yes/no questions.
- Each tree randomly picks a question like:  
  “Is this kid taller than 4 feet?”  
  “Is this kid wearing red?”  
  “Is this kid playing tag?”

---

### ✂️ The Isolation Part
- Every time the tree asks a question, it **splits** the group into smaller parts.
- The goal is to **isolate** one kid from the rest.
- If a kid is **really different**, it takes **fewer questions** to isolate them.
- So the pineapple-juggling superhero gets separated quickly. That’s an **anomaly**!

---

### 🕵️‍♂️ What It Learns
- The algorithm checks how many questions it took to isolate each kid.
- If it took **just a few**, that kid is probably an **outlier**.
- If it took **lots of questions**, they’re probably just a normal kid.

---

### 🎯 Why It’s Cool
- It doesn’t need to know what “weird” looks like ahead of time.
- It just knows that **weird things are easier to spot** because they don’t blend in.

---

## What anomalies.py does (step by step):

### 1. Imports

```python
import pandas as pd
from sklearn.ensemble import IsolationForest
```
- Uses `pandas` for data manipulation.
- Imports `IsolationForest` from `sklearn`, a standard anomaly detection algorithm for tabular data.

---

### 2. Fit and Score Anomaly Detection Model

```python
def compute_anomaly_scores(df, feature_cols, random_state=42):
    model = IsolationForest(n_estimators=100, contamination='auto', random_state=random_state)
    X = df[feature_cols]
    # Fit the model and calculate anomaly scores
    model.fit(X)
    scores = model.decision_function(X)
    # Lower scores mean more anomalous; invert for intuitive ranking
    df['anomaly_score'] = -scores
    return df
```

- **df**: Input DataFrame of transactions.
- **feature_cols**: List of column names to use as features for anomaly detection (e.g., `['amount', 'employee_id', 'merchant_clean']` after encoding).
- **random_state**: Ensures reproducibility.

**Step-by-step:**
1. Instantiates an IsolationForest model.
2. Selects the specified features from the DataFrame.
3. Fits the model to the data.
4. Computes anomaly scores (higher means more anomalous after inversion).
5. Adds a new column `anomaly_score` to the DataFrame.

---

### 3. Typical Usage Pattern

**Encoding categorical features:**
- IsolationForest requires numeric features. If you use categorical columns (like `merchant_clean`), encode them first (e.g., with `pd.get_dummies()` or `LabelEncoder`).

**Example:**

```python
from sklearn.preprocessing import LabelEncoder

df = ... # your DataFrame
df['merchant_encoded'] = LabelEncoder().fit_transform(df['merchant_clean'])
df['employee_encoded'] = LabelEncoder().fit_transform(df['employee_id'])

result = compute_anomaly_scores(df, feature_cols=['amount', 'merchant_encoded', 'employee_encoded'])
```

---

## What’s not explicit / assumptions to clarify:

1. **Feature selection:**  
   - Choose features that best highlight outlier behavior (amount, employee, merchant, time, etc.).
   - Categorical features must be encoded numerically.

2. **Interpretation:**  
   - Higher `anomaly_score` means more likely to be anomalous.
   - IsolationForest is unsupervised; it does not know what fraud looks like, only what is unusual in the data.

3. **Data volume:**  
   - Works well for moderate to large datasets. For very small datasets, results may be noisy.

4. **Column presence:**  
   - The script expects all features in `feature_cols` to exist and be numeric.

---

## Summary

- This code applies an Isolation Forest to score each transaction for anomalousness, based on selected features.
- Returns a DataFrame with an `anomaly_score` column, ready for review, filtering, or threshold-based flagging.
- Scores can be used to prioritize audit review or further investigation.