# import os, math, requests, pandas as pd
# from dotenv import load_dotenv
# load_dotenv()

# BASE = "https://data.cityofchicago.org/resource"
# APP_TOKEN = os.getenv("SOCRATA_APP_TOKEN")

# def _get(url, params=None):
#   headers = {"X-App-Token": APP_TOKEN} if APP_TOKEN else {}
#   r = requests.get(url, headers=headers, params=params or {}, timeout=60)
#   r.raise_for_status()
#   return r.json()

# def load_chi_employee_reimbursements(limit=200000):
#   """Pages through the Socrata API and returns a DataFrame."""
#   endpoint = f"{BASE}/g5h3-jkgt.json"
#   page = 0
#   chunk = 50000
#   frames = []
#   while page * chunk < limit:
#     params = {"$limit": chunk, "$offset": page * chunk}
#     data = _get(endpoint, params=params)
#     if not data: break
#     frames.append(pd.DataFrame(data))
#     page += 1
#   return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()

import os, requests, pandas as pd
from dotenv import load_dotenv
load_dotenv()

BASE = "https://data.cityofchicago.org/resource"
APP_TOKEN = os.getenv("SOCRATA_APP_TOKEN")

def _get(endpoint, params):
    headers = {"X-App-Token": APP_TOKEN} if APP_TOKEN else {}
    r = requests.get(endpoint, headers=headers, params=params, timeout=60)
    r.raise_for_status()
    return r.json()

def load_socrata(dataset_id: str, year: int | None = None, limit: int = 200000) -> pd.DataFrame:
    endpoint = f"{BASE}/{dataset_id}.json"
    frames, chunk, offset = [], 50000, 0
    while offset < limit:
        where = None
        # pick the date field dynamically at the standardization stage; here we page only
        params = {"$limit": chunk, "$offset": offset}
        data = _get(endpoint, params)
        if not data: break
        frames.append(pd.DataFrame(data))
        offset += chunk
    df = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    # Light year filter here after we know the date column in standardize step
    return df
