import numpy as np, pandas as pd
EXPECTED = np.array([np.log10(1+1/d) for d in range(1,10)])  # Benford first-digit

def first_digit_probs(s: pd.Series):
  s = pd.to_numeric(s, errors="coerce").dropna().astype(float).abs()
  first = s.astype(str).str.replace(r"[^0-9.]", "", regex=True).str.replace(r"^0+","", regex=True).str.replace(r"\.","", regex=True).str[0]
  counts = first.value_counts(normalize=True).reindex(list("123456789"), fill_value=0.0).astype(float).values
  chi2 = np.sum((counts-EXPECTED)**2/EXPECTED)
  return counts, EXPECTED, chi2
