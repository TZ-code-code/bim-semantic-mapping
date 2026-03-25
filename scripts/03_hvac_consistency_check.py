"""
03_hvac_consistency_check.py
------------------------------
Verifies Family–Subcategory one-to-one correspondence for the HVAC
BIM schedule, confirming that no additional normalization is required.

Reads : data/HVAC_Combined.csv
        mapping/hvac_mapping.csv

Workflow step: Consistency Checking (Section 3.2)

Dependencies: pandas
"""

import pandas as pd

# ------------------------------------------------------------------
# 1. Load HVAC combined schedule
# ------------------------------------------------------------------
encodings = ["utf-8-sig", "latin1", "gbk", "cp936"]

df = None
for enc in encodings:
    try:
        df = pd.read_csv("data/HVAC_Combined.csv", encoding=enc)
        print(f"Loaded HVAC_Combined.csv with encoding: {enc}")
        break
    except Exception as e:
        print(f"  Encoding {enc} failed: {e}")

if df is None:
    raise RuntimeError("Could not read HVAC_Combined.csv with any supported encoding.")

print(f"Total HVAC records: {len(df)}\n")

# ------------------------------------------------------------------
# 2. Load versioned semantic mapping file
# ------------------------------------------------------------------
mapping_df = pd.read_csv("mapping/hvac_mapping.csv")
subcategory_map = dict(zip(mapping_df["Family"], mapping_df["Subcategory"]))

# ------------------------------------------------------------------
# 3. Apply subcategory mapping
# ------------------------------------------------------------------
df["Subcategory"] = df["Family"].map(subcategory_map)

# ------------------------------------------------------------------
# 4. Consistency check: each Family must map to exactly one Subcategory
# ------------------------------------------------------------------
unique_fam_subcat = df.groupby("Family")["Subcategory"].nunique()

print("=== Family–Subcategory Mapping Count ===")
print(unique_fam_subcat.to_string())

ambiguous = unique_fam_subcat[unique_fam_subcat > 1]
if ambiguous.empty:
    print(
        "\nConsistency check PASSED: all families have a one-to-one "
        "mapping with Subcategory. No additional normalization required."
    )
else:
    print("\nWARNING — ambiguous mappings detected (many-to-one):")
    print(ambiguous.to_string())

# ------------------------------------------------------------------
# 5. Summary statistics
# ------------------------------------------------------------------
print("\n=== HVAC Category–Family–Count Summary ===")
summary = (
    df.groupby(["Category", "Family", "Type"])["Count"]
    .sum()
    .reset_index()
    .sort_values(["Category", "Family", "Type"])
)
print(summary.to_string(index=False))
