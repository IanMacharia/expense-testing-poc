# import pandas as pd

# def zscore_by_emp(df):
#   g = df.groupby("employee_id")["amount"]
#   return (df["amount"] - g.transform("mean")) / g.transform("std").replace(0, pd.NA)

# def basic_profiles(df):
#   out = df.copy()
#   out["z_emp_amt"] = zscore_by_emp(out)
#   return out

# Revision to add merchant-based zscore for AP and PCard
import pandas as pd

def zscore_by(df, group_col):
    g = df.groupby(group_col)["amount"]
    return (df["amount"] - g.transform("mean")) / g.transform("std").replace(0, pd.NA)

def basic_profiles(df, dataset_kind: str):
    out = df.copy()
    if dataset_kind in ("ap", "pcard"):
        out["z_merchant_amt"] = zscore_by(out, "merchant_clean")
    else:
        out["z_emp_amt"] = zscore_by(out, "employee_id")
    return out
