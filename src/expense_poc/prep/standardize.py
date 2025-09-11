# import pandas as pd

# CANON = {
#   "employee_id": "employee_id",
#   "employee_name": "employee_name",
#   "department": "department",
#   "expense_date": "expense_date",
#   "amount": "amount",
#   "merchant": "merchant",
#   "description": "description",
#   "doc_id": "doc_id",
#   "city": "city",
#   "category": "category",
#   "payment_type": "payment_type"
# }

# def standardize_chi(df: pd.DataFrame) -> pd.DataFrame:
#   # Map Chicago fields to canonical; adjust with real column names from dataset
#   out = pd.DataFrame()
#   out["employee_name"] = df.get("employee_name")
#   out["department"]    = df.get("department")
#   out["expense_date"]  = pd.to_datetime(df.get("voucher_date") or df.get("date"), errors="coerce")
#   out["amount"]        = pd.to_numeric(df.get("amount"), errors="coerce")
#   out["merchant"]      = df.get("vendor") or df.get("vendor_name")
#   out["description"]   = df.get("description")
#   out["doc_id"]        = df.get("voucher_number") or df.get("id")
#   out["city"]          = "Chicago"
#   out["payment_type"]  = "Reimbursement"
#   out["category"]      = df.get("expense_type") or df.get("object")
#   # derive helpers
#   out["employee_id"]   = (out["employee_name"].fillna("") + "|" + out["department"].fillna("")).str.lower()
#   out["merchant_clean"]= out["merchant"].str.strip().str.lower()
#   out["weekend"]       = out["expense_date"].dt.dayofweek.isin([5,6])
#   return out.dropna(subset=["expense_date","amount"])

# import pandas as pd

# def _coalesce(df: pd.DataFrame, cols: list[str]) -> pd.Series | None:
#     s = None
#     for c in cols:
#         if c in df.columns:
#             s = df[c] if s is None else s.combine_first(df[c])
#     return s

# def _coalesce(df: pd.DataFrame, cols: list[str]) -> pd.Series:
#     """
#     First non-null across provided columns; missing cols are skipped.
#     Always returns a Series aligned to df.index (may be all-NA).
#     """
#     s = None
#     for c in cols:
#         if c in df.columns:
#             s = df[c] if s is None else s.combine_first(df[c])
#     if isinstance(s, pd.Series):
#         return s.reindex(df.index)
#     return pd.Series([pd.NA] * len(df), index=df.index, dtype="object")

# def _ensure_series(df: pd.DataFrame, maybe_series) -> pd.Series:
#     if isinstance(maybe_series, pd.Series):
#         return maybe_series.reindex(df.index)
#     return pd.Series([pd.NA] * len(df), index=df.index, dtype="object")

# def _ensure_datetime(df: pd.DataFrame, maybe_series) -> pd.Series:
#     s = _ensure_series(df, maybe_series)
#     return pd.to_datetime(s, errors="coerce")

# def _ensure_numeric(df: pd.DataFrame, maybe_series) -> pd.Series:
#     s = _ensure_series(df, maybe_series)
#     return pd.to_numeric(s, errors="coerce")

# # add this helper at top of file
# def _id_or_blank(x):
#     return "" if pd.isna(x) else str(x).strip().lower()

# def standardize_chi(df: pd.DataFrame) -> pd.DataFrame:
#     out = pd.DataFrame(index=df.index)

#     # Your data has: voucher_number, amount, payment_date, vendor_name, description, department
#     out["employee_name"] = _ensure_series(df, _coalesce(df, ["employee_name", "employee", "name"]))
#     out["department"]    = _ensure_series(df, _coalesce(df, ["department", "dept", "org"]))

#     # <-- KEY FIX: include 'payment_date'
#     out["expense_date"]  = _ensure_datetime(
#         df, _coalesce(df, ["payment_date", "voucher_date", "date", "transaction_date", "post_date"])
#     )

#     out["amount"]        = _ensure_numeric(
#         df, _coalesce(df, ["amount", "transaction_amount", "amt"])
#     )

#     out["merchant"]      = _ensure_series(df, _coalesce(df, ["vendor_name", "vendor", "merchant", "payee"]))
#     out["description"]   = _ensure_series(df, _coalesce(df, ["description", "memo", "purpose"]))
#     out["doc_id"]        = _ensure_series(df, _coalesce(df, ["voucher_number", "doc_number", "id"]))
#     out["category"]      = _ensure_series(df, _coalesce(df, ["expense_type", "object", "category", "account"]))

#     out["city"]          = "Chicago"

#     # If we have no employee_name but we do have payment_date/vendor_name, treat as Payments
#     has_emp = out["employee_name"].notna().any()
#     out["payment_type"]  = "Reimbursement" if has_emp else "Payment"

#     # Derivatives
#     out["employee_id"] = (
#         out["employee_name"].fillna("").astype(str).str.strip()
#         + "|" +
#         out["department"].fillna("").astype(str).str.strip()
#     ).str.lower()

#     out["merchant_clean"] = out["merchant"].fillna("").astype(str).str.strip().str.lower()

#     dates = pd.to_datetime(out["expense_date"], errors="coerce")
#     out["weekend"] = dates.dt.dayofweek.isin([5, 6])

#     # Keep rows that have a valid date AND amount
#     out = out.dropna(subset=["expense_date", "amount"]).reset_index(drop=True)
#     return out

# # Revision 2
# def standardize_chi_payments(df: pd.DataFrame) -> pd.DataFrame:
#     out = pd.DataFrame()
#     # Map AP fields
#     out["expense_date"]  = pd.to_datetime(df.get("payment_date"), errors="coerce")
#     out["amount"]        = pd.to_numeric(df.get("amount"), errors="coerce")
#     out["merchant"]      = df.get("vendor_name")  # payee
#     out["description"]   = df.get("description")
#     out["doc_id"]        = df.get("voucher_number") or df.get("voucher")
#     out["department"]    = df.get("department")
#     out["category"]      = df.get("object") or df.get("fund")  # whatever’s most descriptive
#     out["city"]          = "Chicago"
#     out["payment_type"]  = "Payment"  # AP analog
#     # Employee fields aren’t always present in AP; try to make something useful:
#     out["employee_name"] = df.get("employee_name")  # will be NaN for AP; OK
#     # Canonical IDs for grouping:
#     out["merchant_clean"]= out["merchant"].astype(str).str.strip().str.lower()
#     out["employee_id"]   = (
#         _id_or_blank(out["employee_name"]) + "|" + _id_or_blank(out["department"])
#     )
#     out["weekend"]       = out["expense_date"].dt.dayofweek.isin([5,6])
#     return out.dropna(subset=["expense_date","amount"])

# def standardize_chi_reimbursements(df: pd.DataFrame) -> pd.DataFrame:
#     out = pd.DataFrame(index=df.index)

#     # Raw -> canonical (coalesced & typed)
#     out["employee_name"] = _coalesce(df, ["employee_name", "employee", "name"])
#     out["department"]    = _coalesce(df, ["department", "dept", "org"])

#     out["expense_date"]  = pd.to_datetime(
#         _coalesce(df, ["voucher_date", "date", "transaction_date", "post_date", "payment_date"]),
#         errors="coerce"
#     )
#     out["amount"]        = pd.to_numeric(
#         _coalesce(df, ["amount", "transaction_amount", "amt"]),
#         errors="coerce"
#     )
#     out["merchant"]      = _coalesce(df, ["vendor", "vendor_name", "merchant", "payee"])
#     out["description"]   = _coalesce(df, ["description", "memo", "purpose"])
#     out["doc_id"]        = _coalesce(df, ["voucher_number", "doc_number", "id"])
#     out["category"]      = _coalesce(df, ["expense_type", "object", "category", "account"])

#     out["city"]          = "Chicago"
#     out["payment_type"]  = "Reimbursement"

#     # Derivatives
#     out["employee_id"] = (
#         out["employee_name"].fillna("").astype(str).str.strip()
#         + "|" +
#         out["department"].fillna("").astype(str).str.strip()
#     ).str.lower()

#     out["merchant_clean"] = out["merchant"].fillna("").astype(str).str.strip().str.lower()
#     out["weekend"]        = out["expense_date"].dt.dayofweek.isin([5, 6])

#     # Final tidy
#     out = out.dropna(subset=["expense_date", "amount"]).reset_index(drop=True)
#     return out

# Revision 3 with separate functions for Reimb and AP

import pandas as pd
import numpy as np

def coalesce_series(df: pd.DataFrame, candidates: list[str]) -> pd.Series:
    """
    Return the first existing column among `candidates`.
    If multiple exist, fill NAs from left to right.
    If none exist, return an all-NA series of length len(df).
    """
    s = None
    for c in candidates:
        if c in df.columns:
            s = df[c] if s is None else s.fillna(df[c])
    if s is None:
        s = pd.Series([pd.NA] * len(df))
    return s

def pick_date(df: pd.DataFrame, candidates: list[str]) -> pd.Series:
    return pd.to_datetime(coalesce_series(df, candidates), errors="coerce")

def pick_numeric(df: pd.DataFrame, candidates: list[str]) -> pd.Series:
    return pd.to_numeric(coalesce_series(df, candidates), errors="coerce")

def clean_str(s: pd.Series) -> pd.Series:
    return s.astype(str).str.strip().str.lower()

def _clean(s): return s.astype(str).str.strip().str.lower()

# def standardize_chi_reimbursements(df: pd.DataFrame, year: int | None = None) -> pd.DataFrame:
#     # Expected columns for reimbursements (examples; exact names may vary on Socrata)
#     # voucher_number, employee_name, department, voucher_date, amount, description, (maybe) vendor
#     col_date = "voucher_date" if "voucher_date" in df.columns else "date"
#     out = pd.DataFrame()
#     out["employee_name"] = df.get("employee_name")
#     out["department"]    = df.get("department")
#     out["expense_date"]  = pd.to_datetime(df.get(col_date), errors="coerce")
#     out["amount"]        = pd.to_numeric(df.get("amount"), errors="coerce")
#     out["merchant"]      = df.get("vendor") or df.get("payee") or df.get("employee_name")
#     out["description"]   = df.get("description")
#     out["doc_id"]        = df.get("voucher_number") or df.get("id")
#     out["category"]      = df.get("expense_type") or df.get("object")
#     out["city"]          = "Chicago"
#     out["payment_type"]  = "Reimbursement"
#     out["employee_id"]   = (_clean(out["employee_name"].fillna("")) + "|" + _clean(out["department"].fillna("")))
#     out["merchant_clean"]= _clean(out["merchant"].fillna(""))
#     if year:
#         out = out[out["expense_date"].dt.year.eq(year)]
#     out["weekend"] = out["expense_date"].dt.dayofweek.isin([5,6])
#     return out.dropna(subset=["expense_date","amount"])

# def standardize_chi_payments(df: pd.DataFrame, year: int | None = None) -> pd.DataFrame:
#     # AP / Vendor Payments
#     # voucher_number, payment_date, vendor_name, description, department, amount
#     out = pd.DataFrame()
#     out["employee_name"] = df.get("employee_name")  # usually NaN for AP
#     out["department"]    = df.get("department")
#     out["expense_date"]  = pd.to_datetime(df.get("payment_date"), errors="coerce")
#     out["amount"]        = pd.to_numeric(df.get("amount"), errors="coerce")
#     out["merchant"]      = df.get("vendor_name")
#     out["description"]   = df.get("description")
#     out["doc_id"]        = df.get("voucher_number") or df.get("voucher")
#     out["category"]      = df.get("object") or df.get("fund")
#     out["city"]          = "Chicago"
#     out["payment_type"]  = "Payment"
#     out["employee_id"]   = (_clean(out["employee_name"].fillna("")) + "|" + _clean(out["department"].fillna("")))
#     out["merchant_clean"]= _clean(out["merchant"].fillna(""))
#     if year:
#         out = out[out["expense_date"].dt.year.eq(year)]
#     out["weekend"] = out["expense_date"].dt.dayofweek.isin([5,6])  # less meaningful for AP, but harmless
#     return out.dropna(subset=["expense_date","amount"])

# def standardize_dc_pcard(df: pd.DataFrame) -> pd.DataFrame:
#     # DC P-Card (schema may differ; adapt as needed)
#     # typical fields: TRANSACTION_DATE, AMOUNT, MERCHANT, DESCRIPTION, AGENCY/DEPARTMENT
#     out = pd.DataFrame()
#     # try common names; adjust once you inspect df.columns
#     out["expense_date"]  = pd.to_datetime(df.filter(regex="DATE", axis=1).iloc[:,0], errors="coerce")
#     out["amount"]        = pd.to_numeric(df.filter(regex="AMOUNT|AMT", axis=1).iloc[:,0], errors="coerce")
#     out["merchant"]      = df.filter(regex="MERCHANT|VENDOR", axis=1).iloc[:,0]
#     out["description"]   = df.filter(regex="DESC|DESCRIPTION", axis=1).iloc[:,0]
#     out["department"]    = df.filter(regex="AGENCY|DEPT|DEPARTMENT", axis=1).iloc[:,0]
#     out["doc_id"]        = df.filter(regex="TRANS|DOC|VOUCH", axis=1).iloc[:,0]
#     out["employee_name"] = pd.NA
#     out["category"]      = pd.NA
#     out["city"]          = "Washington DC"
#     out["payment_type"]  = "PCard"
#     out["merchant_clean"]= _clean(out["merchant"].fillna(""))
#     out["employee_id"]   = _clean(out["department"].fillna(""))
#     out["weekend"]       = out["expense_date"].dt.dayofweek.isin([5,6])
#     return out.dropna(subset=["expense_date","amount"])

import re

def pick_by_regex(df: pd.DataFrame, patterns: list[str]) -> pd.Series:
    """
    Return the first column whose name matches any regex in `patterns`.
    If multiple patterns match multiple columns, take the first match by pattern order.
    If none match, return an all-NA series.
    """
    cols = list(df.columns)
    for pat in patterns:
        rx = re.compile(pat, flags=re.IGNORECASE)
        matches = [c for c in cols if rx.search(c)]
        if matches:
            return df[matches[0]]
    return pd.Series([pd.NA] * len(df))

def standardize_chi_reimbursements(df: pd.DataFrame, year: int | None = None) -> pd.DataFrame:
    # Try common names seen on Chicago reimbursements feeds
    out = pd.DataFrame()

    out["employee_name"] = coalesce_series(df, ["employee_name", "payee", "employee"])
    out["department"]    = coalesce_series(df, ["department", "dept", "department_name"])
    out["expense_date"]  = pick_date(df, ["voucher_date", "date", "payment_date", "check_date"])
    out["amount"]        = pick_numeric(df, ["amount", "reimbursement_amount", "net_amount"])
    # For reimbursements, merchant/payee can be the employee; fall back sensibly
    out["merchant"]      = coalesce_series(df, ["vendor", "payee", "employee_name", "vendor_name"])
    out["description"]   = coalesce_series(df, ["description", "purpose", "memo"])
    out["doc_id"]        = coalesce_series(df, ["voucher_number", "voucher", "voucher_no", "id"])
    out["category"]      = coalesce_series(df, ["expense_type", "object", "account"])
    out["city"]          = "Chicago"
    out["payment_type"]  = "Reimbursement"

    out["employee_id"]   = clean_str(out["employee_name"].fillna("")) + "|" + clean_str(out["department"].fillna(""))
    out["merchant_clean"]= clean_str(out["merchant"].fillna(""))

    # Optional year filter once the date column is resolved
    if year:
        out = out[out["expense_date"].dt.year.eq(year)]

    out["weekend"]       = out["expense_date"].dt.dayofweek.isin([5, 6])

    # Fail fast if critical fields didn’t materialize
    required = ["expense_date", "amount", "doc_id"]
    missing = [c for c in required if c not in out.columns or out[c].isna().all()]
    if missing:
        raise ValueError(f"Missing or empty required fields after standardization: {missing}\n"
                         f"Source columns available: {list(df.columns)}")

    return out.dropna(subset=["expense_date", "amount"])

def standardize_chi_payments(df: pd.DataFrame, year: int | None = None) -> pd.DataFrame:
    """
    Chicago Vendor Payments (AP analog)
    Common source cols include:
      - voucher_number, payment_date, vendor_name, description, department, amount
    """
    out = pd.DataFrame()

    # core fields (coalesced to survive minor schema variations)
    out["employee_name"] = coalesce_series(df, ["employee_name"])  # usually NaN for AP; fine
    out["department"]    = coalesce_series(df, ["department", "dept", "department_name"])
    out["expense_date"]  = pick_date(df,       ["payment_date", "check_date", "voucher_date", "date"])
    out["amount"]        = pick_numeric(df,    ["amount", "net_amount", "invoice_amount"])
    out["merchant"]      = coalesce_series(df, ["vendor_name", "vendor", "payee"])
    out["description"]   = coalesce_series(df, ["description", "invoice_description", "memo"])
    out["doc_id"]        = coalesce_series(df, ["voucher_number", "voucher", "voucher_no", "document_number"])
    out["category"]      = coalesce_series(df, ["object", "account", "account_code", "object_code"])

    # fixed annotations
    out["city"]          = "Chicago"
    out["payment_type"]  = "Payment"

    # canonical ids
    out["employee_id"]   = clean_str(out["employee_name"].fillna("")) + "|" + clean_str(out["department"].fillna(""))
    out["merchant_clean"]= clean_str(out["merchant"].fillna(""))

    # optional year filter (after date resolved)
    if year:
        out = out[out["expense_date"].dt.year.eq(year)]

    # weekend flag (less meaningful for AP but harmless)
    out["weekend"]       = out["expense_date"].dt.dayofweek.isin([5, 6])

    # guardrails
    required = ["expense_date","amount","doc_id","merchant"]
    missing = [c for c in required if out[c].isna().all()]
    if missing:
        raise ValueError(
            f"[AP] Missing or empty required fields after standardization: {missing}. "
            f"Source columns: {list(df.columns)}"
        )

    return out.dropna(subset=["expense_date","amount"])

# def standardize_dc_pcard(df: pd.DataFrame, year: int | None = None) -> pd.DataFrame:
#     """
#     DC Purchase Card (P-Card) analog.
#     Typical headers vary; we search by regex and coalesce as needed.
#     """
#     out = pd.DataFrame()

#     # Dates, amounts, merchant, etc., with regex-tolerant picking
#     date_s    = pick_date(df,    [])  # start empty; fill from regex below
#     if date_s.isna().all():
#         date_s = pd.to_datetime(pick_by_regex(df, [r"trans.*date", r"posting.*date", r"date"]), errors="coerce")

#     amt_s     = pick_numeric(df, [])
#     if amt_s.isna().all():
#         amt_s = pd.to_numeric(pick_by_regex(df, [r"amount|amt|charge|debit|credit"]), errors="coerce")

#     merch_s   = coalesce_series(df, ["merchant","vendor","supplier"])
#     if merch_s.isna().all():
#         merch_s = pick_by_regex(df, [r"merchant|vendor|supplier|payee|merchant\s*name"])

#     desc_s    = coalesce_series(df, ["description","memo","purpose","trans_description"])
#     if desc_s.isna().all():
#         desc_s = pick_by_regex(df, [r"desc|memo|purpose|narrative|statement"])

#     dept_s    = coalesce_series(df, ["department","dept","agency","agency_name","cost_center"])
#     if dept_s.isna().all():
#         dept_s = pick_by_regex(df, [r"agency|dept|department|division|unit|cost\s*center"])

#     doc_s     = coalesce_series(df, ["transaction_id","doc_id","voucher_number","voucher","reference","auth_code"])
#     if doc_s.isna().all():
#         doc_s = pick_by_regex(df, [r"trans.*id|reference|auth|voucher|doc"])

#     cat_s     = coalesce_series(df, ["mcc_description","mcc","category","object"])
#     if cat_s.isna().all():
#         cat_s = pick_by_regex(df, [r"mcc|category|object|account"])

#     # build canonical frame
#     out["expense_date"]  = pd.to_datetime(date_s, errors="coerce")
#     out["amount"]        = pd.to_numeric(amt_s, errors="coerce")
#     out["merchant"]      = merch_s
#     out["description"]   = desc_s
#     out["department"]    = dept_s
#     out["doc_id"]        = doc_s
#     out["category"]      = cat_s

#     out["employee_name"] = pd.NA  # often unavailable in public P-Card feeds
#     out["city"]          = "Washington DC"
#     out["payment_type"]  = "PCard"

#     out["merchant_clean"]= clean_str(out["merchant"].fillna(""))
#     out["employee_id"]   = clean_str(out["department"].fillna(""))

#     # optional year filter (if date exists)
#     if year:
#         out = out[out["expense_date"].dt.year.eq(year)]

#     out["weekend"]       = out["expense_date"].dt.dayofweek.isin([5,6])

#     # guardrails
#     required = ["expense_date","amount","merchant","doc_id"]
#     missing = [c for c in required if out[c].isna().all()]
#     if missing:
#         raise ValueError(
#             f"[P-Card] Missing or empty required fields after standardization: {missing}. "
#             f"Source columns: {list(df.columns)}"
#         )

#     return out.dropna(subset=["expense_date","amount"])

def standardize_dc_pcard(df: pd.DataFrame, year: int | None = None) -> pd.DataFrame:
    """
    DC Purchase Card (P-Card) — normalized to canonical schema.
    Maps from columns seen in the live feed:
      AGENCY, TRANSACTION_DATE, TRANSACTION_AMOUNT, VENDOR_NAME,
      VENDOR_STATE_PROVINCE, MCC_DESCRIPTION, DCS_LAST_MOD_DTTM, OBJECTID
    """
    out = pd.DataFrame()

    # Exact mappings from the columns you have
    out["expense_date"]  = pd.to_datetime(df.get("TRANSACTION_DATE"), errors="coerce")
    out["amount"]        = pd.to_numeric(df.get("TRANSACTION_AMOUNT"), errors="coerce")
    out["merchant"]      = df.get("VENDOR_NAME")
    out["description"]   = df.get("MCC_DESCRIPTION")  # use MCC text as description surrogate
    out["category"]      = df.get("MCC_DESCRIPTION")
    out["department"]    = df.get("AGENCY")

    # Use OBJECTID as document/transaction id (stable, present in your feed)
    doc = df.get("OBJECTID")
    if doc is not None:
        out["doc_id"] = doc.astype(str)
    else:
        # Fallback (shouldn't be needed with your feed, but keeping it safe):
        combo = (
            out["department"].astype(str) + "|" +
            out["expense_date"].astype(str) + "|" +
            out["amount"].astype(str) + "|" +
            out["merchant"].astype(str)
        )
        out["doc_id"] = combo.str.lower().str.strip()

    # Standard annotations
    out["employee_name"] = pd.NA
    out["city"]          = "Washington DC"
    out["payment_type"]  = "PCard"

    # Canonical helper fields
    out["merchant_clean"] = clean_str(out["merchant"].fillna(""))
    out["employee_id"]    = clean_str(out["department"].fillna(""))

    # Optional year filter
    if year:
        out = out[out["expense_date"].dt.year.eq(year)]

    # Weekend flag
    out["weekend"] = out["expense_date"].dt.dayofweek.isin([5, 6])

    # Guardrails
    required = ["expense_date","amount","merchant","doc_id"]
    missing = [c for c in required if c not in out.columns or out[c].isna().all()]
    if missing:
        raise ValueError(
            f"[P-Card] Missing or empty required fields after standardization: {missing}. "
            f"Source columns: {list(df.columns)}"
        )

    return out.dropna(subset=["expense_date","amount"])
