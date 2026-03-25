"""
01_structural_classification.py
--------------------------------
Semantic normalization and auto-classification for the structural BIM schedule.

Reads : data/Structural_Combined.csv
Writes: data/Structural_with_auto_classification.csv

Workflow step: Multi-Level Semantic Classification and Normalization
               (Section 3.2 of the paper)

Dependencies: pandas
"""

import pandas as pd

# ------------------------------------------------------------------
# 1. Load the structural combined schedule
# ------------------------------------------------------------------
df = pd.read_csv("data/Structural_Combined.csv", encoding="latin1")

# ------------------------------------------------------------------
# 2. Family-to-(Category, Subcategory) mapping
#    Keys use substring matching so minor Revit type-name variations
#    are tolerated.  Ordering matters: more specific keys first.
# ------------------------------------------------------------------
category_map = {
    "Concrete-Rectangular-Column": ("Structural Column",       "Concrete Column"),
    "W Shapes-Column":             ("Structural Column",       "Steel Column"),
    "HSS-Hollow Structural Section-Column": ("Structural Column", "Steel Column"),
    "SC_Reference Column":         ("Structural Column",       "Reference Column"),
    "Concrete-Rectangular Beam":   ("Structural Beam/Framing", "Concrete Beam"),
    "W Shapes":                    ("Structural Beam/Framing", "Steel Beam"),
    "K-Series Bar Joist-Angle Web":("Structural Beam/Framing", "Bar Joist"),
    "LH-Series Bar Joist":         ("Structural Beam/Framing", "Bar Joist"),
    "HL-Series Bar Joist":         ("Structural Beam/Framing", "Bar Joist"),
    "SF_Steel L Angle":            ("Structural Beam/Framing", "Steel Angle/Channel"),
    "C Shapes":                    ("Structural Beam/Framing", "Steel Angle/Channel"),
    "SFD_Concrete Floor":          ("Structural Floor/Slab",   "Concrete Slab"),
    "NW Concrete on Metal Deck":   ("Structural Floor/Slab",   "Concrete Slab"),
    "Floor":                       ("Structural Floor/Slab",   "Concrete Slab"),
    'Concrete 10"':                ("Structural Floor/Slab",   "Concrete Slab"),
    'Concrete 12"':                ("Structural Floor/Slab",   "Concrete Slab"),
    'Concrete 6"':                 ("Structural Floor/Slab",   "Concrete Slab"),
    "Foundation Slab":             ("Structural Foundation",   "Foundation Slab"),
    "FNDN-36":                     ("Structural Foundation",   "Foundation Slab"),
    "Wall Foundation":             ("Structural Foundation",   "Wall Foundation"),
    "SFD_Pile_Cap_Rectangle":      ("Structural Foundation",   "Pile Cap"),
    "SFD_Round":                   ("Structural Foundation",   "Round Foundation"),
    "Basic Wall":                  ("Structural Wall",         "Concrete Wall"),
}

# ------------------------------------------------------------------
# 3. Mapping function (substring match)
# ------------------------------------------------------------------
def map_family(row):
    family = str(row["Family"]).strip()
    for key, value in category_map.items():
        if key in family:
            return value
    return ("Other", "Other")


df[["Auto_Category", "Auto_Subcategory"]] = df.apply(
    map_family, axis=1, result_type="expand"
)

# ------------------------------------------------------------------
# 4. Consistency check: flag any Family mapped to >1 Subcategory
# ------------------------------------------------------------------
conflict = (
    df.groupby("Family")["Auto_Subcategory"]
    .nunique()
    .loc[lambda s: s > 1]
)
if not conflict.empty:
    print("WARNING — families mapped to multiple subcategories:")
    print(conflict)
else:
    print("Consistency check passed: all families map to exactly one subcategory.")

# ------------------------------------------------------------------
# 5. Sample type listings (illustrative, as shown in paper)
# ------------------------------------------------------------------
beam_families = ["Concrete-Rectangular Beam"]
wall_families = ["Basic Wall"]

beam_types = df[df["Family"].isin(beam_families)]["Type"].unique()
wall_types  = df[df["Family"].isin(wall_families)]["Type"].unique()

print("\nBeam Types:", beam_types)
print("Wall Types:", wall_types)

# ------------------------------------------------------------------
# 6. Export
# ------------------------------------------------------------------
df.to_csv("data/Structural_with_auto_classification.csv", index=False)
print("\nSaved: data/Structural_with_auto_classification.csv")
print(f"Total records: {len(df)}")
