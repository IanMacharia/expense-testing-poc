# Automated Expense Testing POC  
_Reimbursements, AP, P‑Card, Process Mining_

**Author:** Ian Macharia  
[LinkedIn](https://linkedin.com/in/ianmacharia)

> **Status**: Working prototype — all pipelines run successfully and produce sample outputs (`fact_expense.csv`, `summary_rule_counts.csv`, `top_anomalies.csv`).

---

## 🌟 What This Is

A modular audit analytics framework for testing employee reimbursements, AP/vendor payments, and purchase card spend. It standardizes disparate datasets, applies rules and statistical checks, surfaces anomalies, and exports analysis-ready tables for BI review.  
An advanced process mining workflow (using the BPI 2020 Prepaid Travel Costs event log) is included as an optional module to demonstrate how event context complements transactional testing.

**Why it matters (audit lens):**  
- Streamlined exception identification  
- Repeatable controls testing  
- A path to scale from one-off analyses to enterprise monitoring

---

## 📊 Datasets (Public Sources + Process Log)

**Connectors/standardizers** plus **synthetic/sample data only**. Real endpoints/credentials/rule thresholds belong in a private config (see `SECURITY.md`).

- **A1. Chicago Employee Reimbursements (Socrata / SoQL)**  
    Fields: `employee`, `department`, `expense_date`, `amount`, `description`, `merchant`, `category`
- **A2. Chicago Vendor Payments (AP analog)**  
    Fields: `vendor_name`, `invoice_number`, `invoice_date`, `amount`, `dept`, `description`
- **A3. DC Purchase Card (P‑Card) Transactions**  
    Fields: `cardholder`, `merchant`, `trans_date`, `amount`, `mcc/merchant_category`
- **A4. BPI 2020 – Prepaid Travel Costs (Event Log / XES)**  
    Used for process mining (cycle times, rework, conformance)

**Selection rationale:**  
Open, high‑variety finance datasets + an event log to cover both *transactional* and *process* analytics. This mirrors common internal‑audit scenarios while remaining fully public.

**Sample Data Preview:**  
| employee | department | expense_date | amount | merchant | category   |
|----------|------------|--------------|--------|----------|------------|
| J Smith  | HR         | 2024-04-10   | 324.50 | Delta    | Travel     |
| A Patel  | Finance    | 2024-05-02   | 120.00 | Coursera | Training   |
| ...      | ...        | ...          | ...    | ...      | ...        |

---

## 🗂️ Repo Structure

<details>
<summary><strong>Version 1 (Proposed Modular Structure)</strong></summary>

```
expense-testing-poc/
├─ expense_poc/                      # Python package
│  ├─ prep/                          # Standardizers / schema alignment
│  │  └─ standardize.py
│  ├─ rules/                         # Rule engine & rulepacks
│  │  └─ core_rules.py
│  ├─ stats/                         # Profiling (Benford, IQR, z-score)
│  │  └─ profiling.py
│  ├─ anomalies/                     # Unsupervised models (e.g., IsolationForest)
│  │  └─ isoforest.py
│  ├─ process_mining/                # pm4py helpers for BPI event log
│  │  └─ bpi_prepaid.py
│  └─ __init__.py
├─ scripts/
│  ├─ run_poc.py                     # End-to-end run: ingest → standardize → rules → outputs
│  └─ quick_check.py                 # Lightweight sanity checks
├─ configs/
│  ├─ datasets.yml                   # Public-safe dataset descriptors (no secrets)
│  ├─ rules.yml                      # Public-safe rules catalog (see below)
│  └─ .env.template                  # Example env; copy to .env locally
├─ data/                             # Local data cache (gitignored)
├─ outputs/                          # Sample CSV outputs
│  ├─ fact_expense.sample.csv
│  ├─ summary_rule_counts.sample.csv
│  └─ top_anomalies.sample.csv
├─ tests/                            # Unit tests
├─ docs/                             # Extended guides, journal, troubleshooting
├─ .github/
│  ├─ workflows/ci.yml               # Lint/test CI
│  ├─ ISSUE_TEMPLATE/                # Issue/bug/feature templates
│  └─ PULL_REQUEST_TEMPLATE.md
├─ README.md
├─ SECURITY.md
├─ LICENSE
├─ .gitignore
```
</details>

---

<details>
<summary><strong>Version 2 (Actual Repo Structure as of 2025-09-12)</strong></summary>

```
expense-testing-poc/
├─ .env                    # API tokens (gitignored)
├─ .gitattributes          # LFS config for large CSVs
├─ .gitignore              # Excludes venv, outputs, data, notebooks, .env, etc.
├─ outputs/
│   └─ chi_ap/
│       ├─ 20250911-165310/
│       │   ├─ fact_expense.csv
│       │   └─ run_metadata.json
│       ├─ 20250911-165625/
│       │   ├─ fact_expense.csv
│       │   └─ run_metadata.json
│       └─ ...             # Other timestamped runs
├─ README.md
```
</details>

---

## 🚦 How It Works

1. **Ingest & Standardize**  
   Map each source to a common schema: `doc_id`, `expense_date`, `amount`, `merchant`, `employee/vendor`, `dept`, `description`, etc.
2. **Rules (Deterministic Flags)**  
   Thresholds, weekends/holidays, duplicates, split transactions, prohibited keywords, MCC-based screens, etc.
3. **Statistical Profiling**  
   Benford, IQR/z‑score outliers, peer/cluster comparisons (future).
4. **Anomaly Detection (Optional)**  
   Isolation Forest for multivariate patterns.
5. **Outputs**  
   - `fact_expense.csv` (row-level facts + `r_*` flags + `anomaly_score`)
   - `summary_rule_counts.csv` (rule hit counts/pct)
   - `top_anomalies.csv` (highest‑risk rows for human review)
6. **BI Front End**  
   Prototype visuals in Power BI focusing on exception triage and drill‑through (visuals coming soon).

### Pipeline Diagram

```mermaid
flowchart LR
  subgraph Sources
    A1[Chicago Reimbursements]
    A2[Chicago Vendor Payments]
    A3[DC P-Card]
    A4["BPI 2020 Prepaid Travel (XES)"]
  end
  A1 --> S[Standardize <br>schema]
  A2 --> S
  A3 --> S
  S --> R[Rule Engine]
  R --> P[Profiling <br>Benford/IQR/Z]
  P --> A[Anomaly Detection <br>IsolationForest]
  A --> O[Outputs CSVs]
  A4 --> PM[Process Mining <br>pm4py]
  PM --> Insights[Cycle time & rework]
  O --> BI[Power BI Prototype]
  Insights --> BI
```
---

<details>
<summary><strong>Existing Feature Set — Layered Assurance Model (Copilot Refactored - v1)</strong></summary>

```mermaid
flowchart TB
    %% --- Sources & Ingestion ---
    subgraph S[Sources]
        S1[Chicago Reimbursements]
        S2[Chicago Vendor Payments]
        S3[DC P-Card]
        S4[BPI 2020 Prepaid Travel - XES]
    end

    S --> I[Ingestion & Standardization – schema align, type coercions, doc_id build]
    I --> DQ[Data Quality Checks – nulls, dates, dtypes, schema sanity]
    DQ --> PR[Descriptive & Profiling Statistics – distributions, z-scores, missingness]

    %% --- Deterministic Rules ---
    PR --> R[Deterministic Rule Patterns]
    R -->|Thresholds| R1[Amount Thresholds]
    R2[Weekend-Holiday Spend]
    R -->|Calendar| R2
    R3[Duplicate Detection]
    R -->|Keys| R3
    R4[Split Transactions]
    R -->|Cap evasion| R4
    R5[Blacklisted Purchases]
    R -->|Policy| R5

    %% --- Statistical Profiles ---
    PR --> SP[Statistical Profiles]
    SP1[Benford First-Digit – chi-squared GOF]
    SP2[IQR / Z-score Outliers]
    SP --> SP1
    SP --> SP2

    %% --- Unsupervised Anomalies ---
    A[Anomaly Detection – IsolationForest; planned: LOF, Autoencoders]
    PR --> A
    R --> A
    SP --> A

    %% --- Process Mining ---
    PM[Process Mining – pm4py: DFG, conformance, cycle-time]
    PI[Process Insights – variants, rework, control bypasses]
    S4 --> PM
    PM --> PI

    %% --- Outputs & BI ---
    O[Outputs / CSV Exports – top anomalies, rule counts, facts]
    A --> O
    R --> O
    SP --> O
    PI --> O
    BI[BI / Report Layer – Power BI prototype]
    O --> BI

    %% --- Feedback Loops ---
    O -.review/tuning.-> R
    O -.thresholds.-> A
    PI -.control design.-> R

    %% --- Visual Styling ---
    classDef source     fill:#e3f2fd,stroke:#1565c0,stroke-width:1px;
    classDef prep       fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px;
    classDef rules      fill:#fffde7,stroke:#f9a825,stroke-width:1px;
    classDef stats      fill:#fff3e0,stroke:#ef6c00,stroke-width:1px;
    classDef model      fill:#f3e5f5,stroke:#6a1b9a,stroke-width:1px;
    classDef process    fill:#ede7f6,stroke:#4527a0,stroke-width:1px;
    classDef outputs    fill:#f1f8e9,stroke:#33691e,stroke-width:1px;

    class S source;
    class I,DQ prep;
    class PR stats;
    class R,R1,R2,R3,R4,R5 rules;
    class SP,SP1,SP2 stats;
    class A model;
    class PM,PI process;
    class O,BI outputs;
```

</details>

---

<details>
<summary><strong>Existing Feature Set — Layered Assurance Model (Copilot Refactored - v2)</strong></summary>


```mermaid
flowchart LR
%% --- Sources ---
subgraph Sources
    direction TB
    S1[Chicago Reimbursements]
    S2[Chicago Vendor Payments]
    S3[DC P-Card]
    S4[BPI 2020 Prepaid Travel - XES]
end

%% --- Ingestion & Quality ---
I[Ingestion & Standardization – schema align, type coercions, doc_id build]
DQ[Data Quality Checks – nulls, dates, dtypes, schema sanity]
PR[Descriptive & Profiling Statistics – distributions, z-scores, missingness]

Sources --> I --> DQ --> PR

%% --- Deterministic Rules ---
subgraph Rules[Deterministic Rule Patterns]
    direction TB
    R1[Amount Thresholds – Thresholds]
    R2[Weekend-Holiday Spend – Calendar]
    R3[Duplicate Detection – Keys]
    R4[Split Transactions – Cap evasion]
    R5[Blacklisted Purchases – Policy]
end

PR --> Rules

%% --- Statistical Profiles ---
subgraph Profiles[Statistical Profiles]
    direction TB
    SP1[Benford First-Digit – chi-squared GOF]
    SP2[IQR / Z-score Outliers]
end

PR --> Profiles

%% --- Anomaly Detection ---
A[Anomaly Detection – IsolationForest; planned: LOF, Autoencoders]
Profiles --> A
Rules --> A
PR --> A

%% --- Process Mining ---
subgraph Mining[Process Mining]
    direction TB
    PM[Process Mining – pm4py: DFG, conformance, cycle-time]
    PI[Process Insights – variants, rework, control bypasses]
end

S4 --> PM --> PI

%% --- Outputs & BI ---
O[Outputs / CSV Exports – top anomalies, rule counts, facts]
BI[BI / Report Layer – Power BI prototype]

A --> O
Rules --> O
Profiles --> O
PI --> O
O --> BI

%% --- Feedback Loops ---
O -.review/tuning.-> Rules
O -.thresholds.-> A
PI -.control design.-> Rules

%% --- Styling ---
classDef source     fill:#e3f2fd,stroke:#1565c0,stroke-width:1px;
classDef prep       fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px;
classDef rules      fill:#fffde7,stroke:#f9a825,stroke-width:1px;
classDef stats      fill:#fff3e0,stroke:#ef6c00,stroke-width:1px;
classDef model      fill:#f3e5f5,stroke:#6a1b9a,stroke-width:1px;
classDef process    fill:#ede7f6,stroke:#4527a0,stroke-width:1px;
classDef outputs    fill:#f1f8e9,stroke:#33691e,stroke-width:1px;

class I,DQ prep;
class PR stats;
class R1,R2,R3,R4,R5 rules;
class SP1,SP2 stats;
class A model;
class PM,PI process;
class O,BI outputs;
```
</details>

---

## 📝 Rules & Checks (Summary)

| Flag                    | What it asks                      | Typical fields                                  | Example Thresholds           | Notes                                       |
| ----------------------- | --------------------------------- | ----------------------------------------------- |-----------------------------|---------------------------------------------|
| `r_amt_threshold`       | Is the amount above policy limit? | `amount`, `category`                            | > $500 (Travel), > $100 (Meals) | Thresholds are org‑specific → kept private. |
| `r_weekend_or_holiday`  | Weekend/holiday spend?            | `expense_date`                                  | N/A                         | Holiday calendars vary.                     |
| `r_duplicate_doc`       | Duplicate invoice/voucher?        | `doc_id`, `amount`, `date`                      | N/A                         | Windowed duplicate logic.                   |
| `r_split_txn_same_day`  | Split transactions?               | `employee/vendor`, `merchant`, `date`, `amount` | N/A                         | Detect evasions of limits.                  |
| `r_vendor_blacklist`    | Prohibited merchants?             | `merchant`, `mcc`                               | N/A                         | Private list.                               |
| `r_benford_first_digit` | Benford deviation                 | `amount`                                        | N/A                         | Profile-focused, not a “smoking gun”.       |
| `r_zscore_amount`       | Statistical outlier               | `amount` (+ optional features)                  | Z > 3                       | Tuned per dataset.                          |

> Full rule logic lives in `rules/core_rules.py` & `configs/rules.yml`. Organization‑specific parameters are excluded from the public repo.

---

## 🚀 Quickstart

```bash
# 0) Setup
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 1) Configure (local only)
cp configs/.env.template .env        # Add API tokens/hosts privately
# Edit configs/datasets.yml and configs/rules.yml (public-safe variants)

# 2) Run a pipeline
python scripts/run_poc.py --dataset chi_reimb --year 2024
# Other examples: chi_ap, dc_pcard, bpi_prepaid

# 3) Outputs
ls outputs/
```

---

## 🛣️ Roadmap & Future Iterations

* **Unsupervised**: Peer grouping, Isolation Forest calibrations, SHAP explanations.
* **NLP**: Merchant/description normalization, keyword/phrase models, MCC ontologies.
* **Predictive**: Supervised risk scoring from labeled exceptions.
* **Process mining**: Conformance checks & root-cause drill‑downs (advanced optional module).
* **Power BI**: Exception triage view + audit-ready export pack (front end in next phase).
* **Ops**: CI, data contracts, logging/monitoring, containerization.

---

## 📈 Scalability Considerations

* **Config‑driven** ingestion (dataset adapters + YAML rulepacks).
* **Schema contract** for `fact_expense.csv` to keep BI stable.
* **Test coverage** for standardizers and rules.
* **Sampling & chunked IO** for large datasets.
* **Secrets discipline** (`.env`, GitHub Secrets, private submodules).

---

## ⚠️ Responsible Use & Limitations

These tests surface *candidates* for review. False positives occur; always corroborate with policy and context.

---

## 🛡️ License

> **All rights reserved.**  
> This repository is intended for portfolio demonstration and skill showcase purposes only.  
> Organization-specific logic and proprietary thresholds are strictly excluded from public release.

---

## 📞 Contact

**Project Lead:** Ian Macharia  
[LinkedIn](https://linkedin.com/in/ianmacharia)

---

## 📚 Documentation

- Extended guides, troubleshooting, and workflow journal are in `/docs/` (see below).
- Once public, guides will be migrated to GitHub Wiki for easier collaboration.
