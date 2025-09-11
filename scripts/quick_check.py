# scripts/quick_check.py
import pandas as pd
import argparse

from pathlib import Path
from pandas.api.types import is_datetime64_any_dtype, is_datetime64tz_dtype, is_numeric_dtype

OUT_DIR = Path("outputs")
FACT_CSV = OUT_DIR / "fact_expense.csv"
EXCEL_OUT = OUT_DIR / "fact_expense_outputs.xlsx"
SUMMARY_CSV = OUT_DIR / "summary_rule_counts.csv"
TOP_CSV = OUT_DIR / "top_anomalies.csv"

def make_outdir():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

def load_fact() -> pd.DataFrame:
    if not FACT_CSV.exists():
        raise FileNotFoundError(f"Missing {FACT_CSV}")
    # parse expense_date if present; others left as-is
    parse_cols = ["expense_date"] if "expense_date" in pd.read_csv(FACT_CSV, nrows=0).columns else None
    return pd.read_csv(FACT_CSV, parse_dates=parse_cols, low_memory=False)

def coerce_rule_bools(df: pd.DataFrame, rule_cols: list[str]) -> pd.DataFrame:
    out = df.copy()
    for c in rule_cols:
        s = out[c]
        # normalize common representations
        s = s.replace({
            "TRUE": True, "True": True, "true": True, 1: True, "1": True,
            "FALSE": False, "False": False, "false": False, 0: False, "0": False
        })
        # numeric → bool (nonzero True)
        if is_numeric_dtype(s):
            s = s.fillna(0).astype(int).astype(bool)
        else:
            # try numeric coercion
            sn = pd.to_numeric(s, errors="coerce")
            if sn.notna().any():
                s = sn.fillna(0).astype(int).astype(bool)
            else:
                # final fallback: exact "true"
                s = s.astype(str).str.strip().str.lower().eq("true")
        out[c] = s.astype(bool)
    return out

def summarize_rules(df: pd.DataFrame) -> pd.DataFrame:
    # only keep real rules, drop preview columns
    rule_cols = [c for c in df.columns if c.startswith("r_") and not c.endswith("_preview")]
    if not rule_cols:
        return pd.DataFrame({"rule": [], "flag_count": [], "flag_pct": []})
    dfb = coerce_rule_bools(df, rule_cols)
    out = pd.DataFrame({
        "rule": rule_cols,
        "flag_count": [int(dfb[c].sum()) for c in rule_cols],
    })
    out["flag_pct"] = (out["flag_count"] / len(dfb) * 100).round(2)
    return out.sort_values(["flag_count", "rule"], ascending=[False, True], ignore_index=True)

def top_anomalies(df: pd.DataFrame, k: int = 50) -> pd.DataFrame:
    cols = ["doc_id","expense_date","amount","merchant","department","description"]
    base = [c for c in cols if c in df.columns]
    rule_cols = [c for c in df.columns if c.startswith("r_") and not c.endswith("_preview")]
    pick = base + rule_cols + (["anomaly_score"] if "anomaly_score" in df.columns else [])
    if not pick:
        return pd.DataFrame()
    df2 = df.copy()
    if "anomaly_score" in df2.columns and df2["anomaly_score"].notna().any():
        df2 = df2.sort_values("anomaly_score", ascending=False, na_position="last")
    else:
        df2 = df2.sort_values("amount", ascending=False, na_position="last")
    return df2.head(k)[pick]

# def strip_tz_df(df: pd.DataFrame) -> pd.DataFrame:
#     """Ensure all datetimes are tz-naive for Excel."""
#     out = df.copy()
#     for c in out.columns:
#         s = out[c]
#         try:
#             # try to parse to datetime where possible, without forcing UTC
#             s2 = pd.to_datetime(s, errors="ignore", utc=False)
#         except Exception:
#             s2 = s

#         # tz-aware datetime64
#         if hasattr(s2, "dtype") and is_datetime64tz_dtype(s2.dtype):
#             out[c] = s2.dt.tz_convert("UTC").dt.tz_localize(None)
#             continue

#         # tz-naive datetime or non-datetime
#         if hasattr(s2, "dtype") and is_datetime64_any_dtype(s2.dtype):
#             out[c] = s2  # already naive
#         else:
#             out[c] = s2
#     return out

from pandas.api.types import is_datetime64_any_dtype
from pandas.core.dtypes.dtypes import DatetimeTZDtype

def _to_tz_naive(s: pd.Series) -> pd.Series:
    # datetime64[ns, tz] -> make naive
    if isinstance(s.dtype, DatetimeTZDtype):
        return s.dt.tz_convert("UTC").dt.tz_localize(None)
    # object: try to parse; only replace values that successfully parse
    if s.dtype == "object":
        parsed = pd.to_datetime(s, errors="coerce", utc=True)
        if parsed.notna().any():
            return parsed.dt.tz_localize(None).where(parsed.notna(), s)
        return s
    # already a datetime64[ns] (naive) or non-datetime
    return s

def strip_tz_df(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for c in out.columns:
        out[c] = _to_tz_naive(out[c])
    return out

def data_health(df: pd.DataFrame) -> pd.DataFrame:
    """Tiny QA sheet: dtypes, nonnull counts, and example values."""
    info = []
    for c in df.columns:
        sample = df[c].dropna().head(3).tolist()
        info.append({
            "column": c,
            "dtype": str(df[c].dtype),
            "nonnull": int(df[c].notna().sum()),
            "sample": sample
        })
    return pd.DataFrame(info).sort_values("column")

# def main():
#     make_outdir()
#     df = load_fact()

#     # build derived tables
#     summary = summarize_rules(df)
#     top = top_anomalies(df, k=50)
#     health = data_health(df)

#     # write CSVs for quick diffs / Power BI
#     summary.to_csv(SUMMARY_CSV, index=False)
#     top.to_csv(TOP_CSV, index=False)

#     # strip tz for Excel, then write a fresh workbook
#     summary_x = strip_tz_df(summary)
#     top_x = strip_tz_df(top)
#     health_x = strip_tz_df(health)

#     with pd.ExcelWriter(EXCEL_OUT, engine="openpyxl", mode="w") as writer:
#         summary_x.to_excel(writer, sheet_name="RuleSummary", index=False)
#         top_x.to_excel(writer, sheet_name="TopAnomalies", index=False)
#         health_x.to_excel(writer, sheet_name="DataHealth", index=False)

#     print(f"Wrote combined Excel output: {EXCEL_OUT}")

# if __name__ == "__main__":
#     main()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, help="chi_reimb | chi_ap | dc_pcard")
    ap.add_argument("--infile", default=None, help="Optional explicit CSV path to a timestamped run")
    ap.add_argument("--outroot", default="outputs")
    args = ap.parse_args()

    outroot = Path(args.outroot)
    if args.infile:
        fact_csv = Path(args.infile)
        out_dir = fact_csv.parent   # write outputs alongside the chosen run
    else:
        # default to the dataset's latest
        out_dir = outroot / args.dataset / "latest"
        fact_csv = out_dir / "fact_expense.csv"

    if not fact_csv.exists():
        raise FileNotFoundError(f"Could not find: {fact_csv}")

    # set output targets under the same folder
    # excel_out = out_dir / "fact_expense_checks.xlsx"
    # summary_csv = out_dir / "summary_rule_counts.csv"
    # top_csv = out_dir / "top_anomalies.csv"
    
    # revised to include dataset in filenames
    excel_out   = out_dir / f"checks_{args.dataset}.xlsx"   # include dataset
    summary_csv = out_dir / f"summary_rule_counts_{args.dataset}.csv"
    top_csv     = out_dir / f"top_anomalies_{args.dataset}.csv"

    # --- load and run as before ---
    cols0 = pd.read_csv(fact_csv, nrows=0).columns
    parse_cols = ["expense_date"] if "expense_date" in pd.read_csv(fact_csv, nrows=0).columns else None
    df = pd.read_csv(fact_csv, parse_dates=parse_cols, low_memory=False)

    # Build
    summary = summarize_rules(df)            # uses your robust bool coercion
    top = top_anomalies(df, k=50)
    health = data_health(df)

    # CSVs
    summary.to_csv(summary_csv, index=False)
    top.to_csv(top_csv, index=False)

    # strip tz and write a fresh workbook
    with pd.ExcelWriter(excel_out, engine="openpyxl", mode="w") as writer:
        strip_tz_df(summary).to_excel(writer, sheet_name="RuleSummary", index=False)
        strip_tz_df(top).to_excel(writer, sheet_name="TopAnomalies", index=False)
        strip_tz_df(health).to_excel(writer, sheet_name="DataHealth", index=False)

    print(f"Wrote:\n- {summary_csv}\n- {top_csv}\n- {excel_out}")

if __name__ == "__main__":
    main()