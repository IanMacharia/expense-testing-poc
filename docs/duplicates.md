# rule_duplicates

Let's break down how the script works:

```python
def rule_duplicates(df, keys):
    out = df.copy()
    out["r_dupe_exact"] = out.duplicated(keys, keep=False).astype(bool)
    return out
```

**Explanation:**

- **df:** This is a pandas DataFrame (a table of data).
- **keys:** This is a list of column names. These columns will be used to check for duplicate rows.

### Step by step

1. **Copy DataFrame:**

    ```python
    out = df.copy()
    ```
    - Makes a copy of the DataFrame to avoid modifying the original.

2. **Find Duplicates:**

    ```python
    out["r_dupe_exact"] = out.duplicated(keys, keep=False).astype(bool)
    ```
    - `out.duplicated(keys, keep=False)` checks for duplicate rows in the DataFrame using only the columns specified in keys.
        - `keep=False` means it will mark all occurrences of a duplicate row as True, not just the later ones.
        - Returns a Series of booleans: `True` if the row is duplicated, `False` otherwise.
    - `.astype(bool)` ensures the column is explicitly boolean (though it should already be).
    - Assigns this Series as a new column `"r_dupe_exact"` in the DataFrame.

3. **Return Modified DataFrame:**

    ```python
    return out
    ```
    - Returns the DataFrame with the new column indicating which rows are exact duplicates (with respect to the given keys).

### **Summary**

- The function marks each row in the DataFrame as a duplicate or not, based on the columns listed in keys.
- It adds a new column `"r_dupe_exact"`:
    - `True` -> The row is part of a group of duplicates (based on the selected keys).
    - `False` -> The row is unique (based on keys).

**Example:**
Suppose:

```python
df = pd.DataFrame({
    'A': [1, 1, 2, 2, 3],
    'B': [10, 10, 20, 21, 30]
})
rule_duplicates(df, ['A', 'B'])
```

Result will add an `"r_dupe_exact"` column:

```
   A   B  r_dupe_exact
0  1  10          True   # duplicated with row 1
1  1  10          True   # duplicated with row 0
2  2  20         False   # unique
3  2  21         False   # unique
4  3  30         False   # unique
```

Rows 0 and 1 are duplicates by columns `A` and `B`, so marked `True`. All others are unique.

Let me know if you want a code demonstration or to see how this works on your data!

In the snippet you provided, keys is a parameter of the function rule_duplicates:

```python
def rule_duplicates(df, keys):
```

This means keys isn't defined inside the function—it must be supplied by whatever code calls this function. For example, when someone uses this function, they choose which columns to check for duplicates by passing a list of column names as keys:

```python
result = rule_duplicates(df, keys=["col1", "col2"])
```

In summary:

- keys must be defined/assigned when calling rule_duplicates, like a list or other sequence of column names.
- It is not hardcoded in rule_duplicates itself.

If you’d like, I can show you example usage or trace where in your codebase rule_duplicates is actually called with keys. Let me know!