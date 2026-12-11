# %%
import pandas as pd
from pathlib import Path
import ast
import sys
import warnings

# Suppress potential openpyxl warnings
warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")

# =============================================================================
# 1. PATHS & SETTINGS
# =============================================================================
BASE_DIR = Path("/Users/asahebi/Library/CloudStorage/GoogleDrive-asahebi@ncsu.edu/My Drive/North Carolina State University/Project - Drug Shortage")
REDICA_DETAILED = BASE_DIR / "Data/07 - Redica/raw/Valisure14_Sites_Red_Flag_Events.xlsx"
DATA_AVAILABILITY = BASE_DIR / "Data/07 - Redica/raw/Valisure14_Sites_Data_Availability.xlsx"
SITE_LIST = BASE_DIR / "Data/07 - Redica/raw/Valisure14_Site_List.xlsx"

# New Redica delivery, two forms:
#   python 20260505_redica_all_drugs_combined.py "../raw/<delivery folder>"
#       folder holding exactly one file matching each pattern below
#   python 20260505_redica_all_drugs_combined.py "../raw/Valisure43_Sites_AllTabs_RedicaDec26.xlsx"
#       one workbook with every sheet (Redica's format since Dec 2026); the
#       sheets are found by name, see WORKBOOK_SHEETS
DELIVERY_PATTERNS = {
    "REDICA_DETAILED": "*Red_Flag_Events*.xlsx",
    "DATA_AVAILABILITY": "*Data_Availability*.xlsx",
    "SITE_LIST": "*Site_List*.xlsx",
}
WORKBOOK_SHEETS = {
    "REDICA_DETAILED": "Red Flag Events",
    "DATA_AVAILABILITY": "Data Availability",
    "SITE_LIST": "Site List",
}
# Sheet to read for each input; None = first sheet of its own file
SHEETS = {k: None for k in WORKBOOK_SHEETS}

# Output Paths. The default output feeds the 14-drug analyses (Shortage
# Prediction config, Text Analysis vai_signal_validation, Valisure
# crosswalks), so a workbook delivery writes to its own file instead of
# overwriting it: redica_<first part of the workbook name>_combined.csv,
# e.g. redica_valisure43_combined.csv.
OUT_DIR = BASE_DIR / "Data/07 - Redica/processed/redica_all_drugs_combined.csv"
MISMATCH_DIR = BASE_DIR / "Data/07 - Redica/processed/redica_all_drugs_combined_mismatches_report.csv"

# argv[1] is only used when it is an existing folder or .xlsx file, so running
# this file cell by cell in VS Code (where argv holds kernel arguments) still works
arg = Path(sys.argv[1]) if len(sys.argv) > 1 else None
if arg is not None and arg.is_file() and arg.suffix.lower() == ".xlsx":
    workbook = arg.resolve()
    names = pd.ExcelFile(workbook).sheet_names
    for key, want in WORKBOOK_SHEETS.items():
        if want not in names:
            sys.exit(f"{key}: sheet '{want}' not found in {workbook.name}; sheets are {names}")
        SHEETS[key] = want
    REDICA_DETAILED = DATA_AVAILABILITY = SITE_LIST = workbook
    tag = workbook.stem.split("_")[0].lower()
    OUT_DIR = BASE_DIR / f"Data/07 - Redica/processed/redica_{tag}_combined.csv"
    MISMATCH_DIR = BASE_DIR / f"Data/07 - Redica/processed/redica_{tag}_combined_mismatches_report.csv"
elif arg is not None and arg.is_dir():
    delivery = arg.resolve()
    found = {}
    for name, pattern in DELIVERY_PATTERNS.items():
        matches = sorted(p for p in delivery.glob(pattern) if not p.name.startswith("~$"))
        if len(matches) != 1:
            sys.exit(f"{name}: expected one file matching {pattern} in {delivery}, found {len(matches)}: "
                     f"{[m.name for m in matches]}")
        found[name] = matches[0]
    REDICA_DETAILED = found["REDICA_DETAILED"]
    DATA_AVAILABILITY = found["DATA_AVAILABILITY"]
    SITE_LIST = found["SITE_LIST"]

print("Inputs:")
for key, path in (("REDICA_DETAILED", REDICA_DETAILED), ("DATA_AVAILABILITY", DATA_AVAILABILITY), ("SITE_LIST", SITE_LIST)):
    print(f"  {path.name}" + (f" [sheet: {SHEETS[key]}]" if SHEETS[key] else ""))
print(f"Output: {OUT_DIR.name}")

# =============================================================================
# 2. DATA LOADING & PRE-PROCESSING
# =============================================================================
xls_red = pd.ExcelFile(REDICA_DETAILED)
df = xls_red.parse(SHEETS["REDICA_DETAILED"] or xls_red.sheet_names[0])

def parse_cell(x):
    try:
        return ast.literal_eval(x) if pd.notna(x) else []
    except:
        return []

df['Agency List'] = df['Agency List'].apply(parse_cell)
df['Industry List'] = df['Industry List'].apply(parse_cell)
df['Risk Event Attribute'] = df['Risk Event Attribute'].apply(parse_cell)
df['Risk Event Attribute Value'] = df['Risk Event Attribute Value'].apply(parse_cell)

# 2.3. Filtering Logic
# Note: Including 'Human Drugs' OR empty list [] to capture untagged FDA inspections
n_orig = len(df)
df = df[df['Agency List'].apply(lambda x: 'US - FDA' in x)]
df = df[df['Industry List'].apply(lambda x: 'Human Drugs' in x or len(x) == 0)]
print(f"Filtering: {n_orig - len(df)} rows removed (Non-FDA or Non-Drug Industry).")

# =============================================================================
# 3. INSPECTION EVENT EXTRACTION (GROUPING BY SITE + DATE)
# =============================================================================
grouped = df.groupby(['Site Redica Id', 'Site Display Name', 'Event Date'])
extracted_rows = []

for (site_id, site_name, event_date), group in grouped:
    is_483, is_warning_letter = 0, 0
    classification = None
    crit_483, maj_483, oth_483 = 0, 0, 0
    
    for idx, row in group.iterrows():
        attrs = row['Risk Event Attribute']
        vals = row['Risk Event Attribute Value']
        
        if "Inspection Outcome" in attrs:
            if "483" in vals: is_483 = 1
            elif "No 483" in vals: is_483 = 0
            if "Warning Letter" in vals: is_warning_letter = 1
            # Collect (classification, program) pairs; "Drug Quality Assurance"
            # takes priority over pre-approval programs like "Generic Drug Evaluation"
            cls_candidates = []
            for v in vals:
                if not isinstance(v, str):
                    continue
                if v == "NA":
                    cls_candidates.append(("NA", ""))
                elif "NAI" in v:
                    program = v.split(":", 1)[1].strip() if ":" in v else ""
                    cls_candidates.append(("NAI", program))
                elif "VAI" in v:
                    program = v.split(":", 1)[1].strip() if ":" in v else ""
                    cls_candidates.append(("VAI", program))
                elif "OAI" in v:
                    program = v.split(":", 1)[1].strip() if ":" in v else ""
                    cls_candidates.append(("OAI", program))
            dqa = next((cls for cls, prog in cls_candidates if prog == "Drug Quality Assurance"), None)
            if dqa:
                classification = dqa
            elif cls_candidates:
                for priority in ("OAI", "VAI", "NAI", "NA"):
                    match = next((cls for cls, _ in cls_candidates if cls == priority), None)
                    if match:
                        classification = match
                        break
        
        if "Post Inspection Document: 483" in attrs:
            for v in vals:
                if isinstance(v, dict):
                    crit_483 = v.get('critical', 0)
                    maj_483 = v.get('major', 0)
                    oth_483 = v.get('other', 0)

    # Infer classification from enforcement signals when no formal OAI/VAI/NAI
    # was recorded. "Warning Letter" and "Non-Compliant" are issued as follow-up
    # to OAI findings; "Compliant" is Redica's term for a clean inspection (NAI).
    if classification is None:
        all_vals_flat = [
            v for _, row in group.iterrows()
            for v in row['Risk Event Attribute Value']
            if isinstance(v, str)
        ]
        if (any("Warning Letter" in v for v in all_vals_flat)
                or "Non-Compliant" in all_vals_flat):
            classification = "OAI"
        elif "Compliant" in all_vals_flat:
            classification = "NAI"

    extracted_rows.append({
        'Site Redica Id': site_id,
        'Site Display Name': site_name,
        'Event Date': event_date,
        'Classification': classification,
        '483': is_483,
        '483 critical': crit_483,
        '483 major': maj_483,
        '483 other': oth_483,
        'Warning Letter': is_warning_letter
    })

final_df = pd.DataFrame(extracted_rows)

# =============================================================================
# 4. MERGING METADATA & FEI
# =============================================================================
# Merge Site Totals
df_avail = pd.read_excel(DATA_AVAILABILITY, sheet_name=SHEETS["DATA_AVAILABILITY"] or 0)
cols_avail = ['Site Redica Id', 'Total Inspections', 'FDA Inspections', '483s Issued', 
              'Total Observations', 'Warning Letters Issued', 'Import Alerts Issued']
final_combined = pd.merge(final_df, df_avail[cols_avail], on='Site Redica Id', how='left')

# Merge FEI and Reorder
df_site = pd.read_excel(SITE_LIST, sheet_name=SHEETS["SITE_LIST"] or 0)
final_combined = pd.merge(final_combined, df_site[['Site Redica Id', 'FEI']], on='Site Redica Id', how='left')

cols = final_combined.columns.tolist()
if 'FEI' in cols:
    cols.insert(0, cols.pop(cols.index('FEI')))
    final_combined = final_combined[cols]

# =============================================================================
# 5. DISCREPANCY ANALYSIS (THE MISMATCH PART)
# =============================================================================
# Calculate the sum of our extracted 1s per Site
site_stats = final_combined.groupby(['Site Redica Id', 'FEI', 'Site Display Name']).agg({
    '483': 'sum',
    '483s Issued': 'first'
}).reset_index()

# Find differences between calculated sum and metadata total
mismatches = site_stats[site_stats['483'] != site_stats['483s Issued']].copy()
mismatches['Difference'] = mismatches['483'] - mismatches['483s Issued']
mismatches = mismatches.rename(columns={'483': 'Calculated_Sum', '483s Issued': 'Metadata_Total'})

# =============================================================================
# 6. SAVE OUTPUTS
# =============================================================================
final_combined.to_csv(OUT_DIR, index=False)
mismatches.to_csv(MISMATCH_DIR, index=False)

print(f"SUCCESS:")
print(f"1. Main Data: {OUT_DIR}")
print(f"2. Mismatches Report ({len(mismatches)} sites): {MISMATCH_DIR}")

# Summary for the team
print("\nQuick Summary of Discrepancies:")
print(mismatches[['FEI', 'Calculated_Sum', 'Metadata_Total', 'Difference']].head())

"""
NOTES REGARDING DISCREPANCIES (FOR THE TEAM):
--------------------------------------------
When comparing the sum of extracted '483' flags vs. the '483s Issued' column from 
the summary metadata, you may still notice differences. This is expected due to:

1. SOURCE DATA TAGGING: The metadata summary counts ALL FDA inspections. Our detailed 
   event extraction only captures inspections where 'Industry List' is ['Human Drugs'] 
   or []. Some FDA inspections are tagged as 'Biologics' or 'Devices' in the detailed 
   logs and are excluded by our filters, causing our sum to be lower than the summary.

2. MISSING AUDIT LOGS: The 'Data Availability' file is a summary profile of the site. 
   The 'Red Flag Events' file is a detailed audit trail. Occasionally, a site profile 
   records that a 483 occurred historically, but the specific detailed "Red Flag" row 
   (needed for unpacking) is missing from the audit log spreadsheet.

3. DATE CONSOLIDATION: We group by 'Event Date'. If the FDA issued multiple 483 documents 
   on different dates for the same single inspection event, our code may count them 
   differently than the pre-calculated site summary.

4. UPDATED LOGIC: We have added logic to include 'Empty Industry Lists' []. This reduced 
   discrepancies for sites where the FDA inspection was simply not tagged with an 
   industry type in the detailed log.

QUESTION FOR REVIEW:
Are the 'critical', 'major', and 'other' counts related to the total number of 
observations in a 483? (i.e., does critical + major + other = Total Observations?)

"""

print(f"Extraction complete. Results saved to: {OUT_DIR}")
print(final_combined.head())
# %%
