import pandas as pd
import os

# Paths
RAW_DIR     = "data/raw"
CLEANED_DIR = "data/cleaned"
os.makedirs(CLEANED_DIR, exist_ok=True)


# 1.  READMISSIONS

print("=" * 55)
print("CLEANING: readmissions_raw.csv")
print("=" * 55)

rd = pd.read_csv(f"{RAW_DIR}/readmissions_raw.csv")

print(f"\nRaw shape          : {rd.shape}")
print(f"Columns            : {list(rd.columns)}")

# Replace junk strings with real NaN 
junk = ["N/A", "Not Available", "Too Few to Report", "Not Applicable", ""]
rd.replace(junk, pd.NA, inplace=True)

# Drop the Footnote column (useless for analysis)
rd.drop(columns=["Footnote"], inplace=True, errors="ignore")

# Fix numeric columns 
numeric_cols = [
    "Number of Discharges",
    "Excess Readmission Ratio",
    "Predicted Readmission Rate",
    "Expected Readmission Rate",
    "Number of Readmissions",
]
for col in numeric_cols:
    rd[col] = pd.to_numeric(rd[col], errors="coerce")

# Standardise State to uppercase 2-letter code 
rd["State"] = rd["State"].str.strip().str.upper()

# Parse dates 
rd["Start Date"] = pd.to_datetime(rd["Start Date"], errors="coerce")
rd["End Date"]   = pd.to_datetime(rd["End Date"],   errors="coerce")

#  Drop rows with no Facility ID or Measure Name (unusable)
rd.dropna(subset=["Facility ID", "Measure Name"], inplace=True)

# Shorten Measure Name to a readable label
measure_map = {
    "READM-30-HIP-KNEE-HRRP" : "Hip/Knee",
    "READM-30-CABG-HRRP"     : "CABG",
    "READM-30-COPD-HRRP"     : "COPD",
    "READM-30-HF-HRRP"       : "Heart Failure",
    "READM-30-AMI-HRRP"      : "Heart Attack",
    "READM-30-PN-HRRP"       : "Pneumonia",
}
rd["Condition"] = rd["Measure Name"].map(measure_map).fillna(rd["Measure Name"])

print(f"\nCleaned shape      : {rd.shape}")
print(f"Nulls per column   :\n{rd.isnull().sum()}")
print(f"\nConditions found   : {rd['Condition'].unique()}")

rd.to_csv(f"{CLEANED_DIR}/readmissions_clean.csv", index=False)
print(f"\n Saved → data/cleaned/readmissions_clean.csv")


# 2.  HCAHPS  (patient satisfaction)

print("\n" + "=" * 55)
print("CLEANING: hcahps_raw.csv")
print("=" * 55)

hc = pd.read_csv(f"{RAW_DIR}/hcahps_raw.csv")

print(f"\nRaw shape          : {hc.shape}")

# Replace junk strings 
hc.replace(junk, pd.NA, inplace=True)

# Drop footnote columns (all noise) 
footnote_cols = [c for c in hc.columns if "Footnote" in c]
hc.drop(columns=footnote_cols, inplace=True)

# Fix numeric column
for col in ["HCAHPS Answer Percent", "Number of Completed Surveys",
            "Survey Response Rate Percent", "HCAHPS Linear Mean Value"]:
    hc[col] = pd.to_numeric(hc[col], errors="coerce")

# Standardise State
hc["State"] = hc["State"].str.strip().str.upper()

# Parse dates
hc["Start Date"] = pd.to_datetime(hc["Start Date"], errors="coerce")
hc["End Date"]   = pd.to_datetime(hc["End Date"],   errors="coerce")

# Drop rows with no Facility ID 
hc.dropna(subset=["Facility ID"], inplace=True)

print(f"\nCleaned shape      : {hc.shape}")
print(f"Nulls per column   :\n{hc.isnull().sum()}")

hc.to_csv(f"{CLEANED_DIR}/hcahps_clean.csv", index=False)
print(f"\n Saved → data/cleaned/hcahps_clean.csv")

print("\n" + "=" * 55)
print("ALL DONE — both files cleaned and saved.")
print("=" * 55)