# Hospital Readmissions Risk Analytics

Analyzed 3,055 US hospitals across 6 conditions using CMS public data to identify which states and conditions drive excess readmission rates — and built a predictive model to flag high-risk hospitals.

---

## Business Question
*"Which hospitals are at highest risk of exceeding national readmission benchmarks, and what factors predict CMS penalties?"*

---

## Key Findings
- **Massachusetts, New Jersey, and Florida** consistently exceed the national average excess readmission ratio
- **Heart Failure and Pneumonia** account for 300,000+ combined readmissions — the largest absolute burden
- **Hospital discharge volume** is the strongest predictor of readmission risk (SHAP analysis) — small hospitals are disproportionately penalized
- **Patient satisfaction scores** are weak predictors of readmission outcomes at the hospital level
- Identified and removed **data leakage** in initial model (AUC dropped from 1.0 to honest 0.68)

---

## Stack
| Tool | Purpose |
|---|---|
| Python 3.11 | Data cleaning, ML modeling |
| PostgreSQL 18 | Database, SQL analysis |
| Power BI | Interactive dashboard |
| XGBoost + SHAP | Predictive modeling + explainability |
| pandas, scikit-learn | Data processing |

---

## Project Structure

hospital-readmissions-analytics/

├── data/

│   ├── raw/          ← CMS source CSVs (not tracked)

│   └── cleaned/      ← Cleaned outputs (not tracked)

├── sql/

│   ├── 01_state_ranking.sql

│   ├── 02_satisfaction_vs_readmissions.sql

│   └── 03_condition_breakdown.sql

├── notebooks/

│   ├── 01_clean.py

│   └── 02_load.py

├── models/

│   ├── 03_model.py

│   └── shap_summary.png

└── dashboard/

└── hospital_readmissions_dashboard.pbix

---

## SQL Highlights
- State-level ranking using **CTEs + RANK() window function**
- Hospital segmentation using **CASE statements** across joined tables
- Condition breakdown using **aggregations + CROSS JOIN** for national benchmark comparison

---

## Model Results
| Model | AUC |
|---|---|
| Logistic Regression | 0.5825 |
| XGBoost | 0.6836 |

XGBoost outperforms baseline. SHAP analysis identifies discharge volume and condition type as top drivers.

---

## Data Source
[CMS Hospital Compare](https://data.cms.gov/provider-data/) — Hospital Readmissions Reduction Program (HRRP) + HCAHPS Patient Satisfaction