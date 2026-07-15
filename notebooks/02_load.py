import pandas as pd
from sqlalchemy import create_engine

#  Database connection 
engine = create_engine("postgresql+psycopg2://postgres:lance1234@localhost:5432/hospital_readmissions")

# 1. LOAD READMISSIONS

print("=" * 55)
print("LOADING: readmissions_clean.csv")
print("=" * 55)

rd = pd.read_csv("data/cleaned/readmissions_clean.csv")

#  Build hospitals table from readmissions data
hospitals = rd[["Facility ID", "Facility Name", "State"]].drop_duplicates(subset="Facility ID")
hospitals.columns = ["facility_id", "facility_name", "state"]
hospitals["facility_id"] = hospitals["facility_id"].astype(str)

hospitals.to_sql("hospitals", engine, if_exists="append", index=False)
print(f"✓ Hospitals loaded  : {len(hospitals)} rows")

# Load readmissions 
rd_clean = rd[[
    "Facility ID", "Measure Name", "Condition",
    "Number of Discharges", "Excess Readmission Ratio",
    "Predicted Readmission Rate", "Expected Readmission Rate",
    "Number of Readmissions", "Start Date", "End Date"
]].copy()

rd_clean.columns = [
    "facility_id", "measure_name", "condition",
    "number_of_discharges", "excess_readmission_ratio",
    "predicted_readmission_rate", "expected_readmission_rate",
    "number_of_readmissions", "start_date", "end_date"
]
rd_clean["facility_id"] = rd_clean["facility_id"].astype(str)

rd_clean.to_sql("readmissions", engine, if_exists="append", index=False)
print(f"✓ Readmissions loaded: {len(rd_clean)} rows")

# 2. LOAD HCAHPS SATISFACTION

print("\n" + "=" * 55)
print("LOADING: hcahps_clean.csv")
print("=" * 55)

hc = pd.read_csv("data/cleaned/hcahps_clean.csv")

# Only keep facility IDs that exist in hospitals table
valid_ids = set(hospitals["facility_id"].astype(str))
hc["Facility ID"] = hc["Facility ID"].astype(str)
hc = hc[hc["Facility ID"].isin(valid_ids)]

sat = hc[[
    "Facility ID", "HCAHPS Measure ID", "HCAHPS Question",
    "HCAHPS Answer Description", "HCAHPS Answer Percent",
    "HCAHPS Linear Mean Value", "Number of Completed Surveys",
    "Survey Response Rate Percent", "Start Date", "End Date"
]].copy()

sat.columns = [
    "facility_id", "hcahps_measure_id", "hcahps_question",
    "hcahps_answer_description", "answer_percent",
    "linear_mean_value", "completed_surveys",
    "response_rate_percent", "start_date", "end_date"
]

sat.to_sql("satisfaction", engine, if_exists="append", index=False)
print(f" Satisfaction loaded: {len(sat)} rows")

print("\n" + "=" * 55)
print("ALL TABLES LOADED SUCCESSFULLY")
print("=" * 55)