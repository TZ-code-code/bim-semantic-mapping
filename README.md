# BIM Semantic Mapping and Cross-Model Integration

Supplementary code and data for:

> Zhao, T.; Na, R. Semantic Mapping and Cross-Model Data Integration in BIM:
> A Lightweight and Scalable Schedule-Level Workflow. *Buildings* **2026**.

This repository contains the executable Python scripts, versioned semantic
mapping files, example schedule CSVs, and documentation described in the
Data Availability Statement of the above paper.

---

## Repository Structure

```
bim-semantic-mapping/
├── README.md
├── requirements.txt
├── data/
│   ├── Structural_Combined.csv        # Structural model schedule (Snowdon Towers)
│   ├── Architectural_Combined.csv     # Architectural model schedule
│   ├── HVAC_Combined.csv              # HVAC model schedule
│   └── Generic_Model_Schedule.csv     # Generic model opening schedule
├── mapping/
│   ├── structural_mapping.csv         # Versioned semantic mapping — structural
│   ├── architectural_mapping.csv      # Versioned semantic mapping — architectural
│   └── hvac_mapping.csv               # Versioned semantic mapping — HVAC
└── scripts/
    ├── 01_structural_classification.py
    ├── 02_architectural_classification.py
    ├── 03_hvac_consistency_check.py
    └── 04_cross_model_opening_ratio.py
```

---

## Data

All schedule data were exported from the **Snowdon Towers** Revit sample
project (Autodesk, publicly available at
https://help.autodesk.com/view/RVT/2024/ENU/?guid=GUID-61EF2F22-3A1F-4317-B925-1E85F138BE88).
No proprietary or confidential project data are included.

---

## Scripts

Each script corresponds to a workflow stage described in the paper:

| Script | Section | Description |
|--------|---------|-------------|
| `01_structural_classification.py` | §3.2 / §4.1 | Semantic normalization and auto-classification for the structural schedule |
| `02_architectural_classification.py` | §3.2–3.3 / §4.2 | Subcategory mapping, pivot-table analytics, and visualization for the architectural schedule |
| `03_hvac_consistency_check.py` | §3.2 / §4.3 | Family–Subcategory one-to-one consistency verification for the HVAC schedule |
| `04_cross_model_opening_ratio.py` | §4.5 | Cross-model aggregation of opening and wall schedules; level-wise opening-to-wall ratio computation |

---

## Environment Setup

Python 3.11 was used during the study. Any Python ≥ 3.8 should work.

```bash
# 1. (Optional but recommended) create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt
```

---

## Running the Scripts

Run each script from the **repository root** so that relative paths
(`data/`, `mapping/`) resolve correctly:

```bash
# Structural model
python scripts/01_structural_classification.py

# Architectural model
python scripts/02_architectural_classification.py

# HVAC consistency check
python scripts/03_hvac_consistency_check.py

# Cross-model opening ratio
python scripts/04_cross_model_opening_ratio.py
```

Output files (CSV, XLSX, PNG figures) are written to the `data/` folder.

---

## Mapping Files

The `mapping/` folder contains versioned semantic mapping tables
(Category–Subcategory–Family–Example Types) for each discipline,
corresponding to Tables A1, A3, and A9 in the paper.  These files can be
edited independently of the scripts to adapt the workflow to other
projects or updated classification standards.

---

## License

Code: MIT License  
Data: derived from Autodesk's publicly available Snowdon Towers sample
project and shared for research reproducibility under fair use.

---

## Citation

If you use this code or data in your research, please cite the paper above.

## Contact

Tianjiao Zhao — zhaot22@ecu.edu  
Department of Construction Management, East Carolina University
