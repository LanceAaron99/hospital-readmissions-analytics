print("SCRIPT STARTED")
import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.preprocessing import LabelEncoder
import xgboost as xgb
import shap
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings("ignore")

# Database connection
engine = create_engine("postgresql+psycopg2://postgres:lance1234@localhost:5432/hospital_readmissions")

print("=" * 55)
print("LOADING DATA FROM POSTGRESQL")
print("=" * 55)

# Pull readmissions + hospital state 
query = """
    SELECT
        r.facility_id,
        h.state,
        r.condition,
        r.excess_readmission_ratio,
        r.predicted_readmission_rate,
        r.expected_readmission_rate,
        r.number_of_discharges
    FROM readmissions r
    JOIN hospitals h ON r.facility_id = h.facility_id
    WHERE r.excess_readmission_ratio IS NOT NULL
"""
df = pd.read_sql(query, engine)
print(f"Loaded {len(df)} rows")

#  Pull average satisfaction per hospital 
sat_query = """
    SELECT
        facility_id,
        AVG(answer_percent) AS avg_satisfaction,
        AVG(response_rate_percent) AS avg_response_rate
    FROM satisfaction
    WHERE answer_percent IS NOT NULL
    GROUP BY facility_id
"""
sat = pd.read_sql(sat_query, engine)

# Merge
df = df.merge(sat, on="facility_id", how="left")
print(f"After merge: {len(df)} rows")

# FEATURE ENGINEERING

print("\n" + "=" * 55)
print("FEATURE ENGINEERING")
print("=" * 55)

# Target: 1 = high risk (excess ratio > 1.0), 0 = low risk
df["high_risk"] = (df["excess_readmission_ratio"] > 1.0).astype(int)
print(f"High risk hospitals : {df['high_risk'].sum()} ({df['high_risk'].mean()*100:.1f}%)")
print(f"Low risk hospitals  : {(df['high_risk']==0).sum()} ({(df['high_risk']==0).mean()*100:.1f}%)")

# Encode categorical columns
le_state     = LabelEncoder()
le_condition = LabelEncoder()
df["state_encoded"]     = le_state.fit_transform(df["state"])
df["condition_encoded"] = le_condition.fit_transform(df["condition"])

# Fill nulls in satisfaction columns
df["avg_satisfaction"]  = df["avg_satisfaction"].fillna(df["avg_satisfaction"].median())
df["avg_response_rate"] = df["avg_response_rate"].fillna(df["avg_response_rate"].median())
df["number_of_discharges"] = df["number_of_discharges"].fillna(df["number_of_discharges"].median())

# Features
FEATURES = [
    "state_encoded",
    "condition_encoded",
    "number_of_discharges",
    "avg_satisfaction",
    "avg_response_rate",
]

X = df[FEATURES]
y = df["high_risk"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"\nTrain size: {len(X_train)} | Test size: {len(X_test)}")

# MODEL 1 — LOGISTIC REGRESSION (baseline)

print("\n" + "=" * 55)
print("MODEL 1: Logistic Regression (baseline)")
print("=" * 55)

lr = LogisticRegression(max_iter=1000, random_state=42)
lr.fit(X_train, y_train)
lr_preds = lr.predict(X_test)
lr_proba = lr.predict_proba(X_test)[:, 1]
lr_auc   = roc_auc_score(y_test, lr_proba)

print(f"AUC Score : {lr_auc:.4f}")
print("\nClassification Report:")
print(classification_report(y_test, lr_preds))

# MODEL 2 - XGBOOST

print("\n" + "=" * 55)
print("MODEL 2: XGBoost")
print("=" * 55)

xgb_model = xgb.XGBClassifier(
    n_estimators=200,
    max_depth=4,
    learning_rate=0.05,
    use_label_encoder=False,
    eval_metric="logloss",
    random_state=42
)
xgb_model.fit(X_train, y_train)
xgb_preds = xgb_model.predict(X_test)
xgb_proba = xgb_model.predict_proba(X_test)[:, 1]
xgb_auc   = roc_auc_score(y_test, xgb_proba)

print(f"AUC Score : {xgb_auc:.4f}")
print("\nClassification Report:")
print(classification_report(y_test, xgb_preds))


# SHAP EXPLAINABILITY

print("\n" + "=" * 55)
print("SHAP EXPLAINABILITY")
print("=" * 55)

explainer   = shap.Explainer(xgb_model)
shap_values = explainer(X_test)

feature_names = [
    "State",
    "Condition",
    "Number of Discharges",
    "Avg Satisfaction Score",
    "Avg Response Rate",
]

plt.figure()
shap.summary_plot(
    shap_values,
    X_test,
    feature_names=feature_names,
    show=False
)
plt.tight_layout()
plt.savefig("models/shap_summary.png", dpi=150, bbox_inches="tight")
print("SHAP plot saved → models/shap_summary.png")


# SUMMARY

print("\n" + "=" * 55)
print("MODEL COMPARISON SUMMARY")
print("=" * 55)
print(f"Logistic Regression AUC : {lr_auc:.4f}")
print(f"XGBoost AUC             : {xgb_auc:.4f}")
winner = "XGBoost" if xgb_auc > lr_auc else "Logistic Regression"
print(f"Winner                  : {winner}")
print("=" * 55)