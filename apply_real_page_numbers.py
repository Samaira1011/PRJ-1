import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

doc_path = 'BML_Munjal_Solar_Tidal_Project_Report.docx'
doc = docx.Document(doc_path)

# Correct Table of Contents with REAL Word page numbers (Total: 26 pages)
real_toc_data = [
    ("Candidates' Declaration and Supervisor's Declaration", "ii"),
    ("Acknowledgement", "iii"),
    ("Table of Contents", "iv"),
    ("List of Figures", "vi"),
    ("List of Tables", "vi"),
    ("Abstract", "vii"),
    ("Chapter 1: Introduction", "8"),
    ("    1.1 Background & Context of Coastal Electrification in India", "8"),
    ("    1.2 Resource Characteristics: Solar PV vs. Marine Tidal Streams", "8"),
    ("    1.3 The Operational Dilemma: The Sunset Depletion Trap", "8"),
    ("    1.4 Motivation & Research Objectives", "9"),
    ("    1.5 Report Organization", "9"),
    ("Chapter 2: Literature Review", "10"),
    ("    2.1 Overview of Hybrid Renewable Microgrids", "10"),
    ("    2.2 Prior Work in Solar–Tidal Co-generation", "10"),
    ("    2.3 Energy Management Strategies: Reactive vs. Predictive Dispatch", "10"),
    ("    2.4 Literature Review Matrix (15 Reviewed Studies)", "10"),
    ("    2.5 Research Gaps & Differentiating Contributions", "12"),
    ("Chapter 3: Problem Statement & Mathematical Asset Modeling", "13"),
    ("    3.1 Formal Problem Definition", "13"),
    ("    3.2 Solar Photovoltaic Generation Model", "13"),
    ("    3.3 Hydrodynamic Tidal Stream Turbine Model", "13"),
    ("    3.4 Battery Energy Storage System (BESS) Dynamics", "14"),
    ("    3.5 Seawater Reverse Osmosis (SWRO) Hydraulic Storage Model", "14"),
    ("    3.6 Microgrid Power Balance & Operational Constraints", "14"),
    ("Chapter 4: Proposed Methodology & System Architecture", "15"),
    ("    4.1 End-to-End System Architecture", "15"),
    ("    4.2 Exploratory Data Analysis (EDA) of Okha Coastal Dataset (2023)", "15"),
    ("    4.3 Physics-Informed Feature Engineering", "16"),
    ("    4.4 Supervisory Operational Regime Classification (3-Class Formulation)", "17"),
    ("    4.5 Regularization & Overfitting Control (L1 vs. L2)", "17"),
    ("    4.6 Hyperparameter Optimization via Stratified Cross-Validation", "17"),
    ("    4.7 Ensemble Learning Models (Random Forest & Gradient Boosting)", "18"),
    ("    4.8 Continuous Generation Forecasters (Why SVR-RBF for Tidal?)", "18"),
    ("    4.9 Rolling-Horizon Chance-Constrained MPC (CC-MPC)", "18"),
    ("    4.10 The Cross-Source Pre-emption Index (CSPI)", "18"),
    ("Chapter 5: Experimental Simulation, Results & Discussion", "19"),
    ("    5.1 Experimental Setup & Physical Microgrid Sizing", "19"),
    ("    5.2 Supervisory Regime Classification Performance & Confusion Matrix", "19"),
    ("    5.3 Continuous Power Forecaster Accuracies", "20"),
    ("    5.4 72-Hour Case Study: The Sunset Transition Dynamics", "20"),
    ("    5.5 Full-Year 8,760-Hour Closed-Loop Comparative Dispatch", "20"),
    ("    5.6 Economic & Tariff KPI Analysis", "22"),
    ("    5.7 Virtual Hydraulic Storage & Water Co-production", "22"),
    ("    5.8 Battery Degradation Mitigation & Micro-cycle Preservation", "22"),
    ("Chapter 6: Conclusions & Future Scope", "23"),
    ("    6.1 Concluding Remarks", "23"),
    ("    6.2 Key Scientific Contributions (Novelty)", "23"),
    ("    6.3 Practical Engineering Limitations & Future Work", "23"),
    ("References (IEEE Format)", "25"),
    ("Plagiarism Check Report & Compliance Certification", "26")
]

tbl = doc.tables[1]
while len(tbl.rows) > len(real_toc_data):
    tbl._tbl.remove(tbl.rows[-1]._tr)
while len(tbl.rows) < len(real_toc_data):
    tbl.add_row()

for row_idx, (section_title, pg) in enumerate(real_toc_data):
    c0 = tbl.cell(row_idx, 0)
    c1 = tbl.cell(row_idx, 1)
    c0.width = Inches(5.5)
    c1.width = Inches(1.0)
    
    c0.text = ""
    c1.text = ""
    
    p0 = c0.paragraphs[0]
    p0.paragraph_format.space_before = Pt(1)
    p0.paragraph_format.space_after = Pt(1)
    p0.paragraph_format.line_spacing = 1.05
    
    p1 = c1.paragraphs[0]
    p1.paragraph_format.space_before = Pt(1)
    p1.paragraph_format.space_after = Pt(1)
    p1.paragraph_format.line_spacing = 1.05
    p1.alignment = WD_PARAGRAPH_ALIGNMENT.RIGHT
    
    r0 = p0.add_run(section_title)
    r0.font.name = "Times New Roman"
    r0.font.size = Pt(10)
    
    r1 = p1.add_run(str(pg))
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(10)
    
    is_major = (
        section_title.strip().startswith("Chapter") or
        section_title.strip().startswith("References") or
        section_title.strip().startswith("Abstract") or
        section_title.strip().startswith("Candidates") or
        section_title.strip().startswith("Plagiarism") or
        section_title.strip().startswith("Table of Contents") or
        section_title.strip().startswith("List of") or
        section_title.strip().startswith("Acknowledgement")
    )
    if is_major:
        r0.bold = True
        r1.bold = True
        p0.paragraph_format.space_before = Pt(2.5)
        p1.paragraph_format.space_before = Pt(2.5)
        if section_title.strip().startswith("Chapter"):
            r0.font.color.rgb = RGBColor(0, 32, 96)
            r1.font.color.rgb = RGBColor(0, 32, 96)

# Also update List of Figures and List of Tables page numbers in paragraphs
# Fig 1.1 -> page 8
# Fig 4.1 -> page 15
# Fig 4.2 -> page 16
# Fig 4.3 -> page 17
# Fig 4.4 -> page 18
# Fig 5.1 -> page 19
# Fig 5.2 -> page 20
# Fig 5.3 -> page 21
# Fig 5.4 -> page 22

fig_map = {
    "Figure 1.1": "8",
    "Figure 4.1": "15",
    "Figure 4.2": "16",
    "Figure 4.3": "17",
    "Figure 4.4": "18",
    "Figure 5.1": "19",
    "Figure 5.2": "20",
    "Figure 5.3": "21",
    "Figure 5.4": "22",
}

table_map = {
    "Table 2.1": "10",
    "Table 2.2": "12",
    "Table 4.1": "15",
    "Table 4.2": "16",
    "Table 4.3": "17",
    "Table 5.1": "19",
    "Table 5.2": "19",
    "Table 5.3": "20",
    "Table 5.4": "20",
    "Table 5.5": "22",
}

for p in doc.paragraphs:
    txt = p.text.strip()
    for fig_id, pg in fig_map.items():
        if txt.startswith(fig_id):
            # replace trailing number
            parts = txt.rsplit(None, 1)
            if len(parts) == 2 and parts[1].isdigit():
                p.text = parts[0] + "     " + pg
                p.runs[0].font.name = "Times New Roman"
                p.runs[0].font.size = Pt(10.5)
    for tbl_id, pg in table_map.items():
        if txt.startswith(tbl_id):
            parts = txt.rsplit(None, 1)
            if len(parts) == 2 and parts[1].isdigit():
                p.text = parts[0] + "     " + pg
                p.runs[0].font.name = "Times New Roman"
                p.runs[0].font.size = Pt(10.5)

doc.save(doc_path)
print("Updated Table of Contents, List of Figures, and List of Tables to exact 26-page numbers!")
