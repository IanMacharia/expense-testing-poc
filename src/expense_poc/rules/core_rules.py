# import pandas as pd
# from datetime import timedelta

# def rule_thresholds(df, cap=75.0):
#   df = df.copy()
#   df["r_threshold"] = df["amount"] > cap
#   return df

# def rule_duplicates(df):
#   df = df.copy()
#   keys = ["employee_id","expense_date","amount","merchant_clean"]
#   df["r_dupe_exact"] = df.duplicated(keys, keep=False)
#   return df

# def rule_split_transactions(df, window_minutes=10, near_cap=0.1, cap=75.0):
#   df = df.copy()
#   df = df.sort_values(["employee_id","merchant_clean","expense_date"])
#   df["r_split"] = False
#   # simple heuristic: consecutive same-merchant within window whose sums ~ cap
#   for emp, g in df.groupby(["employee_id","merchant_clean"], group_keys=False):
#     idx = g.index
#     times = g["expense_date"]
#     amt = g["amount"]
#     close_time = (times.diff() <= pd.to_timedelta(window_minutes, "m"))
#     approx_cap = ((amt + amt.shift(1)).between(cap*(1-near_cap), cap*(1+near_cap)))
#     df.loc[idx, "r_split"] = (close_time & approx_cap).fillna(False)
#   return df

# # def apply_rules(df):
# #   df = rule_thresholds(df)
# #   df = rule_duplicates(df)
# #   df = rule_split_transactions(df)
# #   return df

# PROHIBITED = ["gift card","alcohol","late fee","cash advance","entertainment","liquor"]

# def rule_prohibited_words(df):
#     df = df.copy()
#     text = (df.get("description","").astype(str) + " " + df.get("category","").astype(str)).str.lower()
#     df["r_prohibited"] = text.apply(lambda s: any(w in s for w in PROHIBITED))
#     return df

# def apply_rules(df):
#     df = rule_thresholds(df, cap=250.0)  # keep your current cap for AP
#     df = rule_duplicates(df)
#     df = rule_split_transactions(df, cap=250.0)
#     df = rule_prohibited_words(df)      # <-- new
#     return df

# Rules that adapt by dataset kind
import pandas as pd
from datetime import timedelta

PROHIBITED = ["gift card","alcohol","late fee","cash advance","entertainment","liquor"]

def rule_thresholds(df, cap):
    out = df.copy()
    out["r_threshold"] = out["amount"] > cap
    return out

def rule_duplicates(df, keys):
    out = df.copy()
    out["r_dupe_exact"] = out.duplicated(keys, keep=False)
    return out

def rule_split_transactions(df, cap, window_minutes=10, near_cap=0.05, by=["merchant_clean"]):
    out = df.sort_values(by + ["expense_date"]).copy()
    out["r_split"] = False
    for _, g in out.groupby(by, group_keys=False):
        idx = g.index
        t = g["expense_date"]; a = g["amount"]
        close = (t.diff() <= pd.to_timedelta(window_minutes,"m"))
        around = (a + a.shift(1)).between(cap*(1-near_cap), cap*(1+near_cap))
        out.loc[idx, "r_split"] = (close & around).fillna(False)
    return out

def rule_prohibited_words(df):
    out = df.copy()
    text = (out.get("description","").astype(str) + " " + out.get("category","").astype(str)).str.lower()
    out["r_prohibited"] = text.apply(lambda s: any(w in s for w in PROHIBITED))
    return out

def apply_rules(df, dataset_kind: str):
    # sensible defaults per dataset
    if dataset_kind == "reimb":
        cap = 75.0
        keys = ["employee_id", "expense_date", "amount", "merchant_clean"]
        out = rule_thresholds(df, cap)
        out = rule_duplicates(out, keys)
        out = rule_split_transactions(out, cap, by=["employee_id","merchant_clean"])
        out = rule_prohibited_words(out)
        return out
    if dataset_kind == "ap":
        cap = 250.0
        keys = ["merchant_clean", "expense_date", "amount"]
        out = rule_thresholds(df, cap)
        out = rule_duplicates(out, keys)
        out = rule_split_transactions(out, cap, by=["merchant_clean"])
        out = rule_prohibited_words(out)
        return out
    if dataset_kind == "pcard":
        cap = 75.0
        # keys = ["employee_id", "expense_date", "amount", "merchant_clean"]
        keys = ["department", "merchant_clean", "expense_date", "amount"] # no employee_id in DC PCard
        out = rule_thresholds(df, cap)
        out = rule_duplicates(out, keys)
        # out = rule_split_transactions(out, cap, by=["employee_id","merchant_clean"])
        out = rule_split_transactions(out, cap=75.0, by=["department","merchant_clean"]) # no employee_id in DC PCard
        out = rule_prohibited_words(out)
        return out
    raise ValueError("Unknown dataset_kind")
