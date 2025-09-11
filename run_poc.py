# import pandas as pd
# from src.expense_poc.io.socrata import load_chi_employee_reimbursements
# # from src.expense_poc.prep.standardize import standardize_chi
# from src.expense_poc.prep.standardize import standardize_chi_payments as standardize_chi
# from src.expense_poc.rules.core_rules import apply_rules
# from src.expense_poc.stats.benford import first_digit_probs
# from src.expense_poc.stats.profiling import basic_profiles
# from src.expense_poc.models.anomalies import fit_score
# from src.expense_poc.reporting.publish import publish_fact

# def main(use_api=True):
#   if use_api:
#     raw = load_chi_employee_reimbursements(limit=100000)
#   else:
#     raw = pd.read_csv("data/raw/chicago_reimbursements.csv")
#   df = standardize_chi(raw)

#   # rules + stats
#   df = apply_rules(df)
#   df = basic_profiles(df)

#   # anomalies
#   df["anomaly_score"] = fit_score(df)

#   # benford (optional quick print)
#   counts, expected, chi2 = first_digit_probs(df["amount"])
#   print("Benford chi2 (lower is closer):", round(float(chi2), 3))

#   # publish
#   publish_fact(df)
#   print("Wrote outputs/fact_expense.csv")

# if __name__ == "__main__":
#   main()

import argparse, pandas as pd
import argparse, json, time

from src.expense_poc.io.registry import DATASETS
from src.expense_poc.io.socrata import load_socrata
from src.expense_poc.prep.standardize import (
    standardize_chi_reimbursements,
    standardize_chi_payments,
    standardize_dc_pcard,
)
from src.expense_poc.rules.core_rules import apply_rules
from src.expense_poc.stats.profiling import basic_profiles
from src.expense_poc.stats.benford import first_digit_probs
from src.expense_poc.models.anomalies import fit_score
from src.expense_poc.reporting.publish import publish_fact

from pathlib import Path

STANDARDIZERS = {
    "reimb": standardize_chi_reimbursements,
    "ap":    standardize_chi_payments,
    "pcard": standardize_dc_pcard,
}

# def main():
#     ap = argparse.ArgumentParser()
#     ap.add_argument("--dataset", required=True, choices=DATASETS.keys())
#     ap.add_argument("--year", type=int, default=None)  # optional SoQL filter
#     ap.add_argument("--outroot", default="outputs")
#     args = ap.parse_args()

#     ds = DATASETS[args.dataset]
#     slug = ds["slug"]
#     kind = ds["kind"]
#     ts = time.strftime("%Y%m%d-%H%M%S")

#     # 1) Load
#     if ds["type"] == "socrata":
#         df = load_socrata(ds["id"], year=args.year)
#     elif ds["type"] == "csv_url":
#         df = pd.read_csv(ds["url"])
#     else:
#         raise ValueError("Unknown dataset type")
    
#     # --- build output dirs ---
#     outroot = Path(args.outroot)
#     run_dir = outroot / slug / ts
#     latest_dir = outroot / slug / "latest"
#     run_dir.mkdir(parents=True, exist_ok=True)
#     latest_dir.mkdir(parents=True, exist_ok=True)

#     # 2) Standardize (assert schema)
#     # std = STANDARDIZERS[kind](df)
#     std = STANDARDIZERS[kind](df, year=args.year)  # so the year filter actually applies


#     # 3) Rules + Stats + Anomalies
#     std = apply_rules(std, dataset_kind=kind)  # pass kind so rules can branch
#     std = basic_profiles(std, dataset_kind=kind)
#     std["anomaly_score"] = fit_score(std, dataset_kind=kind)

#     # 4) Benford quick print
#     counts, expected, chi2 = first_digit_probs(std["amount"])
#     print("Benford chi2:", round(float(chi2), 3))

#     # # 5) Publish
#     publish_fact(std)
#     # print("Wrote outputs/fact_expense.csv")

#     # --- publish to both timestamped and latest paths ---
#     from src.expense_poc.reporting.publish import publish_fact
#     path_run   = publish_fact(std, path=str(run_dir / "fact_expense.csv"))
#     path_latest= publish_fact(std, path=str(latest_dir / "fact_expense.csv"))

#     # --- provenance metadata ---
#     meta = {
#         "dataset_key": args.dataset,
#         "slug": slug,
#         "kind": kind,
#         "source": ds.get("id") or ds.get("url"),
#         "year_filter": args.year,
#         "rowcount": int(len(std)),
#         "benford_chi2": float(chi2),
#         "written_at": ts,
#         "outputs": {
#             "run_csv": str(path_run),
#             "latest_csv": str(path_latest),
#         },
#     }
#     (run_dir / "run_metadata.json").write_text(json.dumps(meta, indent=2))
#     (latest_dir / "run_metadata.json").write_text(json.dumps(meta, indent=2))
#     print(f"Wrote:\n- {path_run}\n- {path_latest}\n- {run_dir/'run_metadata.json'}")

def main():
    import argparse, json, time
    from pathlib import Path

    from src.expense_poc.io.registry import DATASETS
    from src.expense_poc.io.socrata import load_socrata
    from src.expense_poc.prep.standardize import (
        standardize_chi_reimbursements,
        standardize_chi_payments,
        standardize_dc_pcard,
    )
    from src.expense_poc.rules.core_rules import apply_rules
    from src.expense_poc.stats.profiling import basic_profiles
    from src.expense_poc.stats.benford import first_digit_probs
    from src.expense_poc.models.anomalies import fit_score
    from src.expense_poc.reporting.publish import publish_fact  # see patch below if needed

    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, choices=DATASETS.keys())
    ap.add_argument("--year", type=int, default=None)
    ap.add_argument("--outroot", default="outputs")
    args = ap.parse_args()

    # --- dataset lookup must come BEFORE printing banner ---
    ds   = DATASETS[args.dataset]
    kind = ds["kind"]
    slug = ds["slug"]

    print(f"DATASET: {args.dataset}  KIND: {kind}")

    # --- 1) Load ---
    if ds["type"] == "socrata":
        raw = load_socrata(ds["id"], year=None)  # year filter applied after standardize
    elif ds["type"] == "csv_url":
        import pandas as pd
        raw = pd.read_csv(ds["url"])
    else:
        raise ValueError(f"Unknown dataset type: {ds['type']}")

    # --- 2) Standardize ---
    STANDARDIZERS = {
        "reimb": standardize_chi_reimbursements,
        "ap":    standardize_chi_payments,
        "pcard": standardize_dc_pcard,
    }
    std = STANDARDIZERS[kind](raw, year=args.year)

    # --- 3) Rules / Stats / Anomalies ---
    std = apply_rules(std, dataset_kind=kind)
    std = basic_profiles(std, dataset_kind=kind)
    std["anomaly_score"] = fit_score(std, dataset_kind=kind)

    # --- 4) Benford quick print ---
    _, _, chi2 = first_digit_probs(std["amount"])
    print("Benford chi2:", round(float(chi2), 3))

    # --- 5) Output paths (dataset-scoped + timestamped + latest) ---
    ts = time.strftime("%Y%m%d-%H%M%S")
    outroot    = Path(args.outroot)
    run_dir    = outroot / slug / ts
    latest_dir = outroot / slug / "latest"
    run_dir.mkdir(parents=True, exist_ok=True)
    latest_dir.mkdir(parents=True, exist_ok=True)

    # --- 6) Publish (return actual paths) ---
    path_run    = publish_fact(std, path=str(run_dir   / "fact_expense.csv"))
    path_latest = publish_fact(std, path=str(latest_dir / "fact_expense.csv"))

    # --- 7) Provenance ---
    meta = {
        "dataset_key": args.dataset,
        "slug": slug,
        "kind": kind,
        "source": ds.get("id") or ds.get("url"),
        "year_filter": args.year,
        "rowcount": int(len(std)),
        "benford_chi2": float(chi2),
        "written_at": ts,
        "outputs": {
            "run_csv": str(path_run),
            "latest_csv": str(path_latest),
        },
    }
    (run_dir   / "run_metadata.json").write_text(json.dumps(meta, indent=2))
    (latest_dir / "run_metadata.json").write_text(json.dumps(meta, indent=2))

    print("Wrote:")
    print(f"- {path_run}")
    print(f"- {path_latest}")
    print(f"- {run_dir/'run_metadata.json'}")

if __name__ == "__main__":
    main()
