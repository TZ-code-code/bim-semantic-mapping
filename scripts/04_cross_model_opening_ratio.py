"""
04_cross_model_opening_ratio.py
---------------------------------
Cross-model aggregation: merges the Generic Model opening schedule
with the structural wall schedule to compute level-wise opening-to-wall
area ratios.

Reads : data/Generic_Model_Schedule.csv
        data/Structural_Combined.csv
        data/HVAC_Combined.csv        (loaded; reserved for future use)
Writes: data/Levelwise_Opening_Wall_Summary.xlsx

Workflow step: Cross-Model Query and Automatic Aggregation (Section 4.5)

Dependencies: pandas, re, openpyxl
"""

import re
import pandas as pd

# ------------------------------------------------------------------
# 1. Load schedules
# ------------------------------------------------------------------
gm    = pd.read_csv("data/Generic_Model_Schedule.csv",  encoding="latin1")
struc = pd.read_csv("data/Structural_Combined.csv",     encoding="latin1")
hvac  = pd.read_csv("data/HVAC_Combined.csv",           encoding="latin1")  # reserved

# Normalise BOM column name that Revit sometimes produces
gm.rename(columns={"ï»¿_Height": "_Height"}, inplace=True)

# ------------------------------------------------------------------
# 2. Parse Revit feet–inch strings to numeric inches
# ------------------------------------------------------------------
def get_inches(value):
    """
    Convert a Revit feet–inch string (e.g. "7'-4"", "2'-3 1/2"") to
    a float number of inches.  Returns 0.0 for empty / unparseable input.
    """
    if pd.isna(value):
        return 0.0

    s = str(value).strip().replace("\u2019", "'").replace("\u201d", "")
    s = s.replace('"', "").replace("\u2032", "'")
    if not s:
        return 0.0

    is_neg = s.startswith("-")
    if is_neg:
        s = s[1:].strip()

    feet = inches = frac = 0.0

    if "'" in s:
        parts = s.split("'", 1)
        try:
            feet = float(parts[0].strip()) if parts[0].strip() else 0.0
        except ValueError:
            feet = 0.0
        inch_str = parts[1].strip()
    else:
        inch_str = s

    inch_str = inch_str.replace('"', "").strip()
    if inch_str:
        tokens = inch_str.split()
        try:
            inches = float(tokens[0])
        except (ValueError, IndexError):
            inches = 0.0
        if len(tokens) > 1 and "/" in tokens[1]:
            try:
                num, den = tokens[1].split("/")
                frac = float(num) / float(den)
            except (ValueError, ZeroDivisionError):
                frac = 0.0

    total = feet * 12 + inches + frac
    return -total if is_neg else total


gm["Height_in"]        = gm["_Height"].map(get_inches)
gm["Width_in"]         = gm["_Width"].map(get_inches)
gm["Opening_Area_in2"] = gm["Height_in"] * gm["Width_in"]

# ------------------------------------------------------------------
# 3. Aggregate opening schedule by level
#    Duplicate element IDs are not present in the exported CSV
#    (Revit exports one row per schedule entry); rows without a valid
#    Level are excluded.
# ------------------------------------------------------------------
gm_valid = gm.dropna(subset=["Level"])
open_summary = (
    gm_valid
    .groupby("Level")
    .agg(
        Opening_Count   =("Count",           "sum"),
        Opening_Area_in2=("Opening_Area_in2", "sum"),
    )
    .reset_index()
)

# ------------------------------------------------------------------
# 4. Extract numeric wall areas from the structural schedule
#    Area strings from Revit look like "282.38 SF" or "282.38 CF".
# ------------------------------------------------------------------
def extract_total_area(area_str):
    """Sum all numeric tokens in an area string (e.g. '282.38 SF')."""
    if pd.isna(area_str):
        return 0.0
    numbers = re.findall(r"[\d\.]+", str(area_str))
    return sum(float(n) for n in numbers) if numbers else 0.0


struc["Area_num"] = struc["Area"].map(extract_total_area)

if "Level" in struc.columns:
    wall_summary = (
        struc.groupby("Level")
        .agg(
            Wall_Count=("Count",    "sum"),
            Wall_Area =("Area_num", "sum"),
        )
        .reset_index()
    )
else:
    total_count = struc["Count"].sum()
    total_area  = struc["Area_num"].sum()
    wall_summary = pd.DataFrame(
        [{"Level": "Overall", "Wall_Count": total_count, "Wall_Area": total_area}]
    )

# ------------------------------------------------------------------
# 5. Merge and compute opening-to-wall area ratio
#    Wall areas are in square feet (SF); opening areas in square
#    inches — divide by 144 to convert to square feet before ratio.
# ------------------------------------------------------------------
result = pd.merge(open_summary, wall_summary, on="Level", how="outer")

result["Opening_Ratio"]   = (
    result["Opening_Area_in2"] / (result["Wall_Area"].replace(0, pd.NA) * 144)
)
result["Opening_Ratio_%"] = (result["Opening_Ratio"] * 100).round(2)

cols = [
    "Level",
    "Opening_Count",
    "Opening_Area_in2",
    "Wall_Count",
    "Wall_Area",
    "Opening_Ratio",
    "Opening_Ratio_%",
]
cleaned = result[cols].dropna(subset=["Opening_Area_in2", "Wall_Area"], how="all")

# ------------------------------------------------------------------
# 6. Output
# ------------------------------------------------------------------
print(cleaned.to_string(index=False, float_format="%.2f"))

cleaned.to_excel("data/Levelwise_Opening_Wall_Summary.xlsx", index=False)
print("\nSaved: data/Levelwise_Opening_Wall_Summary.xlsx")
