# Methodology Guide: Automated Expense Testing POC

_Last updated: 2025-09-20_  
_**Author:** Ian Macharia_

---

## Executive Summary

This guide details the analytic methodology and control framework implemented in the `expense-testing-poc` repository. Each analytic strategy is selected based on recognized audit, fraud detection, and data analytics standards. The rationale and script-level logic are documented to support transparency for audit stakeholders and operational clarity for maintainers. The layered approach described herein enables detection of both individual anomalies and systemic risks, maximizing assurance in expense testing.

---

## 1. Data Selection & Structure

- **Sources:** Synthetic/anonymized datasets modeled after Socrata Open Data endpoints and BPI 2020 event log (see README for descriptions).
- **Files:** Primary outputs located under `outputs/` (e.g., `fact_expense.sample.csv`, `summary_rule_counts.sample.csv`, `top_anomalies.sample.csv`).  
- **Structure:**  
    - Transactional: tabular CSV with fields like `transaction_id`, `vendor`, `amount`, `date`, `description`  
    - Process mining: XES event logs with activity, timestamp, and case ID

---

## 2. Analytic Framework & Rationale

### Deterministic Rule Patterns

| Rule                   | Description                              | Example Thresholds           |
|------------------------|------------------------------------------|-----------------------------|
| Amount threshold       | Flags spend above policy caps            | > $500 (Travel), > $100 (Meals) |
| Weekend/holiday spend  | Flags transactions outside workdays      | N/A                         |
| Duplicate detection    | Flags duplicate invoices/vouchers        | N/A                         |
| Split transactions     | Flags possible evasions of limits        | N/A                         |
| Blacklisted purchases  | Flags dissalowed purchases e.g. alcohol  | N/A                         |

**Purpose:**  
- Directly map to **control objectives** and policies【COSO, 2013†】.
- High precision for known risks (e.g., duplicate payments).
- Easily interpretable for managers and auditors.
- Integral to continuous control monitoring frameworks【PwC, 2017†】.

**Code Example – Duplicate Detection:**

```python
def rule_duplicates(df, keys):
    out = df.copy()
    out["r_dupe_exact"] = out.duplicated(keys, keep=False).astype(bool)
    return out
```
- Marks rows as duplicates based on specified key columns.
### Statistical Profiles

1. **Benford’s Law** First-Digit Distribution analysis on amounts (`r_benford_first_digit`)

    **Metric:**  Chi-squared goodness-of-fit between observed and Benford-expected digit frequencies.
    **Purpose:**  
    - Recognized forensic technique for detecting unnatural digit patterns, often signaling fabricated amounts【Nigrini, 2012†; Durtschi et al., 2004†】.
    - Supported as an internal audit red flag method, though not conclusive on its own【IIA, 2018†】.

2. **IQR/Z-score:** Outlier detection on transaction amounts (`r_zscore_amount`, Z > 3)


**Interpretation guidance:**  
- Rules catch deterministic exceptions; statistical flags are candidates for deeper review (not proof of wrongdoing).

### Data Quality Checks

- Type coercions, date parsing, null handling, robust `doc_id` construction.

---

## 3. Anomaly Detection (Unsupervised)

### 🔧 Feature Engineering

* Construct audit-relevant features such as:
  * **Transaction amount**
  * **Weekend flag** (binary indicator)
  * **Peer group z-scores** (e.g., `z_merchant_amt`, `z_emp_amt`)
  * **Transaction frequency** or velocity metrics (optional future inclusion)
* Ensure type consistency and null handling:
  * Convert categorical flags to integers
  * Fill missing values with domain-appropriate defaults (e.g., 0.0)

---

### 🌲 Models

* **Current**: Isolation Forest
  * Leverages random partitioning to isolate outliers quickly
  * Outputs continuous anomaly scores (higher = more anomalous)
* **Planned**:
  * **Local Outlier Factor (LOF)**: density-based anomaly detection
  * **Autoencoders**: reconstruction error-based detection for high-dimensional data

---

### 🧪 Calibration & Interpretation

#### 1. **Score Interpretation**

* Use `-score_samples()` to generate anomaly scores
* Higher scores → greater deviation from expected behavior
* Scores are relative, not absolute—ideal for ranking

#### 2. **Spot-Checking**

* Sort transactions by score and manually inspect top-N (e.g., top 10)
* Look for patterns:
  * High dollar amounts
  * Weekend activity
  * Extreme peer group z-scores
* Compare against known flags or historical audit findings

#### 3. **Thresholding Strategy**

* Use contamination parameter (e.g., 2%) to set expected anomaly rate
* Calculate threshold dynamically:

  ```python
  threshold = np.percentile(scores, 98)
  df["needs_review"] = df["anomaly_score"] > threshold
  ```

- Optionally calibrate threshold using:
  - <details>
    <summary>📊 Score distribution plots</summary>

    **Objective**: Prioritize high-risk expense records for manual review while maintaining audit efficiency and model interpretability.

    ### 🔹 Step-by-Step Thresholding Logic

    1. **Score Distribution Analysis**
        - Based on the chart, anomaly scores range from **0.32 to 0.98**, with a steep drop-off in record frequency beyond **0.85**.

    2. **Threshold Definition**
        - **Primary Review Threshold**: Flag records with scores **≥ 0.85** as *high-risk anomalies* requiring manual audit.
        - **Secondary Review Band**: Scores between **0.75 and 0.85** are *moderate-risk* and may be sampled for spot checks or pattern analysis.
        - **Normal Zone**: Scores **< 0.75** are considered low-risk and excluded from manual review unless triggered by other audit criteria.

    3. **Review Cadence**
        - High-risk anomalies: **100% manual review**
        - Moderate-risk: **10–20% stratified sampling**
        - Low-risk: **Automated pass-through unless flagged by business rules**

    4. **Audit Rationale**
        - This tiered approach balances precision and coverage, ensuring that outliers are investigated without overwhelming audit resources.

        <details>
        <summary>🖍️ Visual Annotation Concept for the Chart</summary>
        
        ![alt text](anomaly_distribution.png)

        To make this chart presentation-ready, here’s how you can annotate it:

        ### ✏️ Suggested Annotations

        - **Color Bands**:
        - Shade the chart background into three vertical bands:
            - 🟩 **Low-Risk Zone**: 0.32–0.75
            - 🟨 **Moderate-Risk Zone**: 0.75–0.85
            - 🟥 **High-Risk Zone**: 0.85–0.98

        - **Threshold Line**:
        - Add a bold vertical line at **0.85** labeled:  
            `"Audit Review Threshold – Scores ≥ 0.85 flagged for investigation"`

        - **Callout Box**:
        - Near the tail end (e.g., 0.95), add a note:  
            `"Only X records exceed this threshold – targeted audit focus"`

        - **Legend or Caption**:
        - Include a brief caption below the chart:  
            `"Anomaly score distribution with audit thresholds applied. Zones reflect risk tiers for expense testing."`

        </details>

    </details>
  - Elbow heuristics
  - Audit team capacity and risk tolerance

#### 4. **Documentation**

- Log threshold values and rationale
- Record effects of tuning (e.g., false positives, review volume)
- Track flagged transactions and outcomes for future model refinement

---

### 🎯 Purpose

- Detects unusual transactions that deterministic rules or Benford’s Law may miss (e.g., just-below-threshold claims, timing anomalies)
- Produces a **continuous risk score**, enabling ranked review rather than binary classification
- Supports **efficient triage** of audit resources by prioritizing high-risk items
- Aligns with best practices in data-driven auditing and forensic analytics【Alles et al., 2006†】

---

### 📁 Optional Enhancements

- Integrate anomaly scores into PowerBI dashboards for visual triage
- Build reusable thresholding and scoring modules for future audit cycles
- Track flagged anomalies over time to refine contamination rate and feature selection

---

## 4. **Process Mining (Advanced Optional Module)**

- **BPI 2020 Prepaid Travel Event Log:**  
    - XES parsing, DFG discovery, cycle-time metrics.
    - Conformance checks (are steps in process as expected?).
    - Explains anomalies in transactional data by process context.

---

## Layered Analytic Defense: Why Combine These Metrics?

Each method has strengths and weaknesses:

- **Profiling:** Ensures data quality but is not focused on fraud.
- **Benford:** Detects statistical irregularities but can yield false positives.
- **Rules:** High precision but limited to known risks.
- **Anomaly scoring:** Reveals novel patterns but may lack interpretability.
- **Comparisons:** Contextualizes risks but does not flag individual transactions.

Combining these methods creates a **multi-layered analytic defense**:

- **Profiling →** Baseline and completeness
- **Benford →** Statistical anomalies
- **Rules →** Policy/control enforcement
- **Anomaly scores →** Hidden and novel risks
- **Comparisons →** Systemic control weaknesses

This approach aligns with IIA Global Guidance and academic recommendations for fraud detection in audit analytics【IIA, 2018†; West & Bhattacharya, 2016†】.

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
    A4["BPI 2020 Prepaid Travel (XES)"]
  end
  A1 --> S[Standardize \nschema]
  A2 --> S
  A3 --> S
  S --> R[Rule Engine]
  R --> P[Profiling \nBenford/IQR/Z]
  P --> A[Anomaly Detection \nIsolationForest]
  A --> O[Outputs CSVs]
  A4 --> PM[Process Mining \npm4py]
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

- IIA (2015). *Continuous Auditing: Global Technology Audit Guide (GTAG)*.
- IIA (2018). *International Professional Practices Framework (IPPF) – Applying Data Analytics in Internal Audit*.
- IIA (2021). *Risk-Based Internal Auditing Guide*.
- ACFE (2023). *Fraud Examiners Manual*.
- COSO (2013). *Internal Control – Integrated Framework*.
- PwC (2017). *Continuous Monitoring and Analytics in Internal Audit*.
- Nigrini, M. (2012). *Benford’s Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley.
- Durtschi, C., Hillison, W., & Pacini, C. (2004). *The Effective Use of Benford’s Law to Assist in Detecting Fraud in Accounting Data*.
- Alles, M., Brennan, G., Kogan, A., & Vasarhelyi, M. (2006). *Continuous Monitoring of Business Process Controls: A Pilot Implementation*. International Journal of Accounting Information Systems.
- Kranacher, M., Riley, R., & Wells, J. (2019). *Forensic Accounting and Fraud Examination*.
- West, J., & Bhattacharya, M. (2016). *Intelligent Financial Fraud Detection: A Comprehensive Review*. Computers & Security.

---

*For questions, feedback, or requests for code demonstrations, please contact the repo maintainer.*

**Contact:**  
Ian Macharia | [LinkedIn](https://linkedin.com/in/ianmacharia)
