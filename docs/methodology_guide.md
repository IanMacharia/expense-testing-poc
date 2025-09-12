# Methodology Guide: Automated Expense Testing POC

_Last updated: 2025-09-12_  
**Author:** Ian Macharia

---

## 1. Data Selection & Structure

- **Sources:** Synthetic/anonymized datasets modeled after Socrata Open Data endpoints and BPI 2020 event log (see README for descriptions).
- **Files:** Primary outputs located under `outputs/` (e.g., `fact_expense.sample.csv`, `summary_rule_counts.sample.csv`, `top_anomalies.sample.csv`).  
- **Structure:**  
    - Transactional: tabular CSV with fields like `transaction_id`, `vendor`, `amount`, `date`, `description`  
    - Process mining: XES event logs with activity, timestamp, and case ID

---

## 2. Rules & Statistical Profiles

### Deterministic Rule Patterns

| Rule                   | Description                          | Example Thresholds           |
|------------------------|--------------------------------------|-----------------------------|
| Amount threshold       | Flags spend above set limits         | > $500 (Travel), > $100 (Meals) |
| Weekend/holiday spend  | Flags transactions outside workdays  | N/A                         |
| Duplicate detection    | Flags duplicate invoices/vouchers    | N/A                         |
| Split transactions     | Flags possible evasions of limits    | N/A                         |
| Vendor blacklist       | Prohibited merchants/MCCs            | N/A                         |

### Statistical Profiles

- **Benford’s Law:** First digit analysis on amounts (`r_benford_first_digit`)
- **IQR/Z-score:** Outlier detection on transaction amounts (`r_zscore_amount`, Z > 3)

**Interpretation guidance:**  
- Rules catch deterministic exceptions; statistical flags are candidates for deeper review (not proof of wrongdoing).

### Data Quality Checks

- Type coercions, date parsing, null handling, robust `doc_id` construction.

---

## 3. Anomaly Detection (Unsupervised)

- **Feature engineering:** Create features (amount, transaction frequency, peer groups) for anomaly detection.
- **Models:** Isolation Forest (current), plans for LOF, autoencoders.
- **Calibration:** Review flagged results, tune thresholds, document effects.

---

## 4. Process Mining (Advanced Optional Module)

- **BPI 2020 Prepaid Travel Event Log:**  
    - XES parsing, DFG discovery, cycle-time metrics.
    - Conformance checks (are steps in process as expected?).
    - Explains anomalies in transactional data by process context.

---

## 5. Troubleshooting & Edge Cases (Living Document)

- **KeyError on ID fields:**  
    Ensure robust `doc_id` construction; avoid implicit fallback logic.
- **SoQL row limits/pagination:**  
    Use paging; normalize schema after concatenation.
- **CSV encoding / dtype drift:**  
    Force types; guard against thousands separators/locale.
- **PCard schema variance:**  
    Normalize merchant names/MCCs; store mappings in private config.
- **Model instability on sparse features:**  
    Add caps/robust scalers; flag low‑support segments.

*Add new findings and solutions here as encountered.*

---

## 6. Visuals

### Pipeline Diagram
```mermaid
flowchart LR
  subgraph Sources
    A1[Chicago Reimbursements]
    A2[Chicago Vendor Payments]
    A3[DC P-Card]
    A4[BPI 2020 Prepaid Travel (XES)]
  end
  A1 --> S[Standardize\nschema]
  A2 --> S
  A3 --> S
  S --> R[Rule Engine]
  R --> P[Profiling\nBenford/IQR/Z]
  P --> A[Anomaly Detection\nIsolationForest]
  A --> O[Outputs CSVs]
  A4 --> PM[Process Mining\npm4py]
  PM --> Insights[Cycle time & rework]
  O --> BI[Power BI Prototype]
  Insights --> BI
```

### Power BI Visuals (Placeholder)
- Exception triage dashboard
- Anomaly drill-down view
- Audit-ready export pack

---

## 7. Workflow Journal & Key Learnings

**2025-09-12 — Milestone:** Working prototype; all pipelines run, sample outputs generated.  
- Developed schema alignment and robust standardizers
- Best performing rules: amount threshold, duplicate detection
- Power BI mockups in progress

*Template for ongoing logs:*

| Date       | Change/Experiment      | Reason & Effect                   |
|------------|-----------------------|-----------------------------------|
| YYYY-MM-DD | Example: Added new rule| Improved detection of split txns  |

---

## 8. References

- [Benford’s Law in Audit Analytics](https://en.wikipedia.org/wiki/Benford%27s_law)
- [Chi-Squared Test](https://en.wikipedia.org/wiki/Chi-squared_test)
- [Socrata Open Data API](https://dev.socrata.com/)
- [pm4py process mining](https://pm4py.fit.fraunhofer.de/)

---

**Contact:**  
Ian Macharia | [LinkedIn](https://linkedin.com/in/ianmacharia)
