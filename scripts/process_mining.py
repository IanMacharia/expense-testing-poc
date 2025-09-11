# scripts/process_mining.py  — minimal PM4Py runner
from pathlib import Path
import numpy as np
import pandas as pd

from pm4py.objects.log.importer.xes import importer as xes_importer
from pm4py.algo.discovery.dfg import algorithm as dfg_discovery
from pm4py.statistics.traces.generic.log import case_statistics

RAW_XES = Path("data/raw/PrepaidTravelCost.xes")   # or .xes.gz
OUT_DIR = Path("outputs/process_mining")
OUT_DIR.mkdir(parents=True, exist_ok=True)

def main():
    if not RAW_XES.exists():
        raise FileNotFoundError(f"Put the BPI 2020 XES at: {RAW_XES}")

    print("Loading XES event log...")
    log = xes_importer.apply(str(RAW_XES))

    # ---- Case durations (seconds) -> days
    dur_secs = case_statistics.get_all_case_durations(log)  # seconds per case
    dur_days = np.array(dur_secs, dtype=float) / 86400.0
    print(f"Cases: {len(dur_days)} | Median cycle time (days): {np.nanmedian(dur_days):.2f}")

    # Optional: write case durations (with case IDs if present)
    try:
        from pm4py.objects.log.util.xes import DEFAULT_TRACEID_KEY
    except Exception:
        DEFAULT_TRACEID_KEY = "concept:name"
    rows = []
    for trace, secs in zip(log, dur_secs):
        cid = trace.attributes.get(DEFAULT_TRACEID_KEY, None)
        rows.append({"case_id": cid, "duration_days": secs / 86400.0})
    pd.DataFrame(rows).to_csv(OUT_DIR / "case_durations.csv", index=False)

    # ---- Directly-Follows Graph (counts only)
    dfg = dfg_discovery.apply(log)  # dict {(from, to): count}
    dfg_rows = [{"from": a, "to": b, "count": int(c)} for (a, b), c in dfg.items()]
    pd.DataFrame(dfg_rows).sort_values("count", ascending=False).to_csv(
        OUT_DIR / "dfg_counts.csv", index=False
    )

    print(f"Wrote:\n- {OUT_DIR/'case_durations.csv'}\n- {OUT_DIR/'dfg_counts.csv'}")

if __name__ == "__main__":
    main()
