# rule_split_transactions

Let's walk through how the function `rule_split_transactions` works in your code snippet:

```python
def rule_split_transactions(df, cap, window_minutes=10, near_cap=0.05, by=["merchant_clean"]):
    out = df.sort_values(by + ["expense_date"]).copy()
    out["r_split"] = False
    for _, g in out.groupby(by, group_keys=False):
        idx = g.index
        t = g["expense_date"]; a = g["amount"]
        close = (t.diff() <= pd.to_timedelta(window_minutes, "m"))
        around = (a + a.shift(1)).between(cap * (1 - near_cap), cap * (1 + near_cap))
        out.loc[idx, "r_split"] = (close & around).fillna(False)
    return out
```

## Explanation

### Arguments:

- **df**: Input DataFrame of transactions.
- **cap**: The "cap" amount, a value of interest (e.g., a single-transaction maximum).
- **window_minutes**: Time window (default 10 min) to consider transactions as "close" to each other.
- **near_cap**: Fractional buffer (default 0.05 means 5%) around the "cap" for detection.
- **by**: List of columns to group transactions by (default: grouping by "merchant_clean").

### Step-by-step breakdown:

1. **Sort Data:**
    - `out = df.sort_values(by + ["expense_date"]).copy()`
    - Makes a copy of your data, sorted by grouping columns and date.
2. **Initialize the result column:**
    - `out["r_split"] = False`
    - Adds a column marking transactions not split by default.
3. **Group and Loop:**
    - `for _, g in out.groupby(by, group_keys=False):`
    - Iterates over each group (e.g., each merchant).
4. **For each group:**
    - `idx = g.index`
        - Keeps indices for this group.
    - `t = g["expense_date"]`
    - `a = g["amount"]`
        - Extracts times and amounts.
5. **Find "close" transactions:**
    - `close = (t.diff() <= pd.to_timedelta(window_minutes, "m"))`
        - True where the time difference between consecutive transactions is <= 10 minutes.
        - `.diff()` gives the time delta (first element is NaT).
6. **Find transactions where the SUM is near the cap:**
    - `around = (a + a.shift(1)).between(cap*(1-near_cap), cap*(1+near_cap))`
        - Adds each amount to its previous one,
        - Checks: Is the sum within ±5% of "cap"?
7. **Mark split transactions:**
    - `out.loc[idx, "r_split"] = (close & around).fillna(False)`
        - Sets "r_split" to True if BOTH:
            - The time is close, AND
            - The sum is near the cap.
8. **Return:**
    - The DataFrame with new "r_split" column

---

## **What does this accomplish?**

It finds (and marks with "r_split" == True) **transaction pairs** that:

- Happen close together in time (default: within 10 minutes)
- Their amounts ADD UP to just around a suspicious value (the "cap", say a company’s per-transaction policy limit)
- Are from the same group (merchant, employee, etc.)

**Use case:**

This can help flag situations where an employee splits a big expense into 2 smaller ones just under a cap, to circumvent controls.

If you have more questions or want to see an example with data, let me know!