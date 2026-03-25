"""
02_architectural_classification.py
------------------------------------
Semantic normalization, subcategory mapping, pivot-table analytics,
and visualization for the architectural BIM schedule.

Reads : data/Architectural_Combined.csv
Writes: data/Architectural_with_subcategory.csv

Workflow steps: Multi-Level Semantic Classification (Section 3.2)
                Batch Statistics and Visualization (Section 3.3)

Dependencies: pandas, matplotlib
"""

import pandas as pd
import matplotlib.pyplot as plt

# ------------------------------------------------------------------
# 1. Load the architectural combined schedule
# ------------------------------------------------------------------
df = pd.read_csv("data/Architectural_Combined.csv", encoding="latin1")

# ------------------------------------------------------------------
# 2. Subcategory mapping dictionary
#    Covers Wall, Door, and Window families in the Snowdon Towers
#    architectural schedule.
# ------------------------------------------------------------------
subcategory_map = {
    # Walls
    "Basic Wall":                                   "Basic Wall",
    "Curtain Wall":                                 "Curtain Wall",
    "Parapet Cap Bandstand":                        "Parapet/Other",
    # Doors
    "Door-Curtain-Wall-Double-Storefront":          "Curtain Wall Door",
    "Door-Curtain-Wall-Single-Storefront":          "Curtain Wall Door",
    "Door-Exterior-Revolving-Full Glass-Metal":     "Revolving/Metal Door",
    "Door-Opening":                                 "Opening",
    "Door-Overhead-Rolling":                        "Overhead/Rolling Door",
    "Door-Passage-Double-Flush":                    "Double Flush",
    "Door-Passage-Single-Flush":                    "Single Flush",
    "Door-Passage-Single-Flush-Dbl_Acting":         "Single Flush Double Acting",
    "Door-Passage-Single-Full_Lite":                "Single Full Lite",
    "Door-Passage-Single-Two_Lite":                 "Single Two Lite",
    # Windows
    "Schematic Opening Cut":                        "Opening Cut",
    "Window-Double-Hung":                           "Double Hung",
    "Window-Double-Hung-Double":                    "Double Hung",
    "Window-Fixed":                                 "Fixed",
    "Window-Fixed-Transom":                         "Fixed",
    "Window-Louvers":                               "Louvers",
    "Window-Sliding-Double":                        "Sliding Double",
}

# ------------------------------------------------------------------
# 3. Apply subcategory mapping
# ------------------------------------------------------------------
df["Subcategory"] = df["Family"].map(subcategory_map)

unmapped = df[df["Subcategory"].isna()]["Family"].unique()
if unmapped.size > 0:
    print("WARNING — unmapped families:", unmapped)
else:
    print("All families successfully mapped to a subcategory.")

df.to_csv("data/Architectural_with_subcategory.csv", index=False)
print("Saved: data/Architectural_with_subcategory.csv")
print(f"Total records: {len(df)}\n")

# ------------------------------------------------------------------
# 4. Pivot table 1 — Category–Subcategory count
# ------------------------------------------------------------------
pivot_cat_subcat = df.pivot_table(
    index=["Category", "Subcategory"],
    values="Count",
    aggfunc="sum"
)
print("=== Category–Subcategory Summary ===")
print(pivot_cat_subcat.to_string())

# ------------------------------------------------------------------
# 5. Pivot table 2 — Subcategory × Material count
# ------------------------------------------------------------------
material_col = "Structural Material/Material"
if material_col in df.columns:
    pivot_subcat_material = df.pivot_table(
        index="Subcategory",
        columns=material_col,
        values="Count",
        aggfunc="sum",
        fill_value=0,
    )
    print("\n=== Material Distribution by Subcategory ===")
    print(pivot_subcat_material.to_string())

# ------------------------------------------------------------------
# 6. Visualization — subcategory distribution (bar chart)
# ------------------------------------------------------------------
subcat_count = df.groupby("Subcategory")["Count"].sum().sort_values()

fig, ax = plt.subplots(figsize=(8, 5))
subcat_count.plot(kind="barh", ax=ax, color="steelblue")
ax.set_xlabel("Count")
ax.set_title("Architectural Model: Subcategory Distribution")
plt.tight_layout()
plt.savefig("data/Architectural_Subcategory_Distribution.png", dpi=150)
plt.show()
print("Figure saved: data/Architectural_Subcategory_Distribution.png")

# ------------------------------------------------------------------
# 7. Visualization — material distribution by subcategory (stacked bar)
# ------------------------------------------------------------------
if material_col in df.columns:
    pivot_plot = df.pivot_table(
        index="Subcategory",
        columns=material_col,
        values="Count",
        aggfunc="sum",
        fill_value=0,
    )
    fig, ax = plt.subplots(figsize=(12, 6))
    pivot_plot.plot(kind="bar", stacked=True, ax=ax)
    ax.set_ylabel("Count")
    ax.set_title("Architectural Model: Material Distribution by Subcategory")
    plt.tight_layout()
    plt.savefig("data/Architectural_Material_by_Subcategory.png", dpi=150)
    plt.show()
    print("Figure saved: data/Architectural_Material_by_Subcategory.png")
