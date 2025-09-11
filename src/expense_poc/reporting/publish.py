import pandas as pd
from pathlib import Path

def publish_fact(df: pd.DataFrame, path="outputs/fact_expense.csv"):
  Path(path).parent.mkdir(parents=True, exist_ok=True)
  df.to_csv(path, index=False)
  return path
