# Expense Testing Project – Feature Additions

## Executive Summary
This document outlines selected **feature additions** to the Expense Testing Project, linking technical implementations to **audit objectives** such as fraud detection, compliance validation, and process assurance. Each feature includes the metrics applied, purpose, implementation details, and references to **audit standards** (IIA, ACFE, PCAOB, ISACA).  
These features extend the current analytics framework, enabling auditors to identify high-risk patterns, uncover policy violations, and visualize process deviations.

---

## 1. Descriptive & Profiling Statistics

**Metrics applied:**  
Minimum, maximum, mean, median, standard deviation, frequency counts, missing values, distribution summaries.

**Purpose:**  
- Establish a **baseline data profile**, enabling auditors to understand the shape, completeness, and integrity of the dataset before advanced testing.  
- Identify overt errors (e.g., negative values, out-of-policy entries).  
- Validate data quality per IIA guidance【IIA, 2015†】.  
- Serves as the **first stage in audit data analytics**【ACFE, 2023†】.  

**Implementation in code:**  
- Executed using functions such as `basic_profiles`, which compute group-specific descriptive stats and z-scores.  

**Audit / Standards References:**  
- IIA GTAG: *Data Analysis Technologies*【IIA, 2015†】  
- ACFE: *Fraud Data Analytics*【ACFE, 2023†】

---

## 2. Vendor / Employee Relationship Testing

**Metrics applied:**  
Cross-check vendor and employee identifiers for overlap (e.g., same bank account, address, or contact info).

**Purpose:**  
- Detect **related-party transactions** or **self-dealing**.  
- Provide insight into conflicts of interest.  

**Implementation in code (proposed):**  
- New module `conflict_checks` to compare normalized employee and vendor master data.  

**Audit / Standards References:**  
- PCAOB AS 2410: *Related Parties*.  
- IIA Practice Guide: *Auditing Conflicts of Interest*.  

---

## 3. Temporal Pattern Analysis

**Metrics applied:**  
- Transactions clustered by date/time (e.g., weekends, late nights).  
- Spike detection in unusual periods (fiscal year-end, holidays).  

**Purpose:**  
- Detect **timing anomalies** associated with fraud concealment.  
- Identify pressure-driven behavior (e.g., “spending down” budgets).  

**Implementation in code (proposed):**  
- Extend `rule_split_transactions` logic into a broader `temporal_patterns` module.  

**Audit / Standards References:**  
- IIA GTAG: *Continuous Auditing and Monitoring*.  

---

## 4. Process Mining Integration

**Metrics applied:**  
Event log reconstruction, conformance checking, variant analysis.

**Purpose:**  
- Visualize the **actual flow of approvals and reimbursements**.  
- Detect deviations from prescribed workflows.  

**Implementation in code (proposed):**  
- Leverage `pm4py` with event logs exported from standardized datasets.  
- Outputs: process maps, conformance deviations, bottleneck analysis.  

**Audit / Standards References:**  
- IIA GTAG: *Data Analysis Technologies*.  
- ISACA: *Process Mining for Auditors*.  

## 5. Vendor Blacklist Testing

**Metrics applied:**

- Matching transactions against a **blacklist of prohibited merchants or Merchant Category Codes (MCCs)**.

**Purpose:**

- Enforce compliance with corporate policies and regulatory requirements by flagging spend with restricted vendors.  
- Prevent misuse of company funds on **non-compliant or high-risk categories** (e.g., alcohol, gambling, personal services).  
- Strengthen internal controls by integrating automated blacklist checks into continuous monitoring.  

**Implementation in code (proposed):**

- Develop a `rule_vendor_blacklist(df, blacklist)` function to compare transaction merchant/MCC against a configurable prohibited list.  
- Flag and report all exceptions for auditor review.  

**Audit / Standards References:**

- IIA Practice Guide: *Auditing Travel and Entertainment Expenses*.  
- COSO: *Control Activities — Preventive Controls*.  

## 6. Cross-Entity Comparisons (Aggregate Analytics)

**Metrics applied:**

- Comparison of expense activity across employees, departments, vendors (e.g., average spend per department, variance analysis).

**Purpose:**

- Identifies **systemic risks** (such as a department outspending peers).  
- Supports **risk-based audit targeting**【IIA, 2021†】.  
- Provides **contextual benchmarks**, making individual anomalies more actionable.  
- Standard in **continuous auditing dashboards**【Kranacher et al., 2019†】.  

---

```mermaid
flowchart TB
    A[1. Descriptive & Profiling Statistics] --> B[2. Vendor Blacklist Testing]
    A --> C[3. Vendor / Employee Relationship Testing]
    B --> D[4. Temporal Pattern Analysis]
    C --> D
    D --> E["5. Cross-Entity Comparisons (Aggregate Analytics)"]
    E --> F[6. Process Mining Integration]

    classDef foundation fill:#e3f2fd,stroke:#1565c0,stroke-width:1px;
    classDef compliance fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px;
    classDef behavioral fill:#fff3e0,stroke:#ef6c00,stroke-width:1px;
    classDef contextual fill:#f3e5f5,stroke:#6a1b9a,stroke-width:1px;
    classDef process fill:#ede7f6,stroke:#4527a0,stroke-width:1px;

    class A foundation;
    class B,C compliance;
    class D behavioral;
    class E contextual;
    class F process;
```
---

🔎 **How to interpret this diagram:**
- **Foundation (blue):** Data integrity and profiling (pre-condition for everything else).  
- **Compliance (green):** Policy-driven checks (blacklists, conflicts of interest).  
- **Behavioral (orange):** Time-based and pattern anomalies.  
- **Contextual (purple):** Peer/group benchmarks (aggregate analytics).  
- **Process (deep purple):** End-to-end workflow conformance.  

This shows a **progression of maturity** — from simple descriptive stats → policy enforcement → anomaly detection → systemic insights → process assurance.  

---

Want me to also generate a **pyramid-style version** (risk defense layers stacked top to bottom) so you have both perspectives for GitHub documentation?

