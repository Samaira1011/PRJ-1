import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

doc_path = 'BML_Munjal_Solar_Tidal_Project_Report.docx'
doc = docx.Document(doc_path)

# 1. Clean up minor typo in text if present
for p in doc.paragraphs:
    if 'su\trge' in p.text:
        for r in p.runs:
            if 'su\trge' in r.text:
                r.text = r.text.replace('su\trge', 'surge')

# 2. Fix P187 heading split if merged
for i, p in enumerate(doc.paragraphs):
    if '5.5 Full-Year' in p.text and '\n' in p.text:
        full_text = p.text
        heading_text = "5.5 Full-Year 8,760-Hour Closed-Loop Comparative Dispatch"
        body_text = full_text.replace(heading_text, "").strip()
        p.text = ""
        r = p.add_run(heading_text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(13)
        r.font.color.rgb = RGBColor(0, 32, 96)
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        
        # Attach body text to next paragraph if needed
        if i + 1 < len(doc.paragraphs) and '2023, comparing' in doc.paragraphs[i+1].text:
            doc.paragraphs[i+1].text = body_text + " " + doc.paragraphs[i+1].text.strip()
        break

# 3. Corrected Table of Contents data matching exact document headings
toc_data = [
    ("Candidates' Declaration and Supervisor's Declaration", "ii"),
    ("Acknowledgement", "iii"),
    ("Table of Contents", "iv"),
    ("List of Figures", "vi"),
    ("List of Tables", "vii"),
    ("Abstract", "viii"),
    ("Chapter 1: Introduction", "1"),
    ("    1.1 Background & Context of Coastal Electrification in India", "1"),
    ("    1.2 Resource Characteristics: Solar PV vs. Marine Tidal Streams", "2"),
    ("    1.3 The Operational Dilemma: The Sunset Depletion Trap", "3"),
    ("    1.4 Motivation & Research Objectives", "4"),
    ("    1.5 Report Organization", "5"),
    ("Chapter 2: Literature Review", "6"),
    ("    2.1 Overview of Hybrid Renewable Microgrids", "6"),
    ("    2.2 Prior Work in Solar–Tidal Co-generation", "7"),
    ("    2.3 Energy Management Strategies: Reactive vs. Predictive Dispatch", "8"),
    ("    2.4 Literature Review Matrix (15 Reviewed Studies)", "9"),
    ("    2.5 Research Gaps & Differentiating Contributions", "13"),
    ("Chapter 3: Problem Statement & Mathematical Asset Modeling", "15"),
    ("    3.1 Formal Problem Definition", "15"),
    ("    3.2 Solar Photovoltaic Generation Model", "16"),
    ("    3.3 Hydrodynamic Tidal Stream Turbine Model", "17"),
    ("    3.4 Battery Energy Storage System (BESS) Dynamics", "18"),
    ("    3.5 Seawater Reverse Osmosis (SWRO) Hydraulic Storage Model", "19"),
    ("    3.6 Microgrid Power Balance & Operational Constraints", "20"),
    ("Chapter 4: Proposed Methodology & System Architecture", "21"),
    ("    4.1 End-to-End System Architecture", "21"),
    ("    4.2 Exploratory Data Analysis (EDA) of Okha Coastal Dataset (2023)", "22"),
    ("    4.3 Physics-Informed Feature Engineering", "24"),
    ("    4.4 Supervisory Operational Regime Classification (3-Class Formulation)", "25"),
    ("    4.5 Regularization & Overfitting Control (L1 vs. L2)", "26"),
    ("    4.6 Hyperparameter Optimization via Stratified Cross-Validation", "27"),
    ("    4.7 Ensemble Learning Models (Random Forest & Gradient Boosting)", "28"),
    ("    4.8 Continuous Generation Forecasters (Why SVR-RBF for Tidal?)", "29"),
    ("    4.9 Rolling-Horizon Chance-Constrained MPC (CC-MPC)", "31"),
    ("    4.10 The Cross-Source Pre-emption Index (CSPI)", "32"),
    ("Chapter 5: Experimental Simulation, Results & Discussion", "34"),
    ("    5.1 Experimental Setup & Physical Microgrid Sizing", "34"),
    ("    5.2 Supervisory Regime Classification Performance & Confusion Matrix", "35"),
    ("    5.3 Continuous Power Forecaster Accuracies", "37"),
    ("    5.4 72-Hour Case Study: The Sunset Transition Dynamics", "38"),
    ("    5.5 Full-Year 8,760-Hour Closed-Loop Comparative Dispatch", "40"),
    ("    5.6 Economic & Tariff KPI Analysis", "42"),
    ("    5.7 Virtual Hydraulic Storage & Water Co-production", "44"),
    ("    5.8 Battery Degradation Mitigation & Micro-cycle Preservation", "45"),
    ("Chapter 6: Conclusions & Future Scope", "47"),
    ("    6.1 Concluding Remarks", "47"),
    ("    6.2 Key Scientific Contributions (Novelty)", "48"),
    ("    6.3 Practical Engineering Limitations & Future Work", "49"),
    ("References (IEEE Format)", "51"),
    ("Plagiarism Check Report & Compliance Certification", "54")
]

tbl = doc.tables[1]
while len(tbl.rows) > len(toc_data):
    tbl._tbl.remove(tbl.rows[-1]._tr)
while len(tbl.rows) < len(toc_data):
    tbl.add_row()

for row_idx, (section_title, pg) in enumerate(toc_data):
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

doc.save(doc_path)
print("Updated BML_Munjal_Solar_Tidal_Project_Report.docx successfully!")
