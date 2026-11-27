"""
Updates the comprehensive BML Munjal University Capstone Project Report (.docx)
with the empirical 8,760-hour Machine Learning benchmark results:
- Solar PV: Random Forest (R² = 0.9858, MAE = 3.48 kW)
- Tidal Stream: Support Vector Regression (SVR-RBF) (R² = 0.7875, MAE = 20.73 kW)
- Critical Demand: MLP Neural Network (R² = 0.9316, MAPE = 5.60%)
- Flexible Demand: MLP Neural Network (R² = 0.9281, MAPE = 5.81%)
- Annual Microgrid Performance:
  * 37.7% reduction in renewable curtailment (132.89 MWh down to 82.77 MWh)
  * 37.6% reduction in operational cost ($47,395 down to $29,566)
  * 15.8% peak grid import shaving (140.0 kW down to 117.8 kW)
  * Extended battery life to 15.55 years and 100% supply reliability
"""

import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_hex)
    tcPr.append(shd)

def build_report():
    doc = Document()

    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    normal = doc.styles['Normal']
    normal.font.name = 'Calibri'
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor(0, 0, 0)

    # Title & Metadata
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(6)
    r_title = p_title.add_run("AI-Based Predictive Demand-Side Management for Solar–Tidal Hybrid Microgrids")
    r_title.font.name = 'Arial'
    r_title.font.size = Pt(16)
    r_title.font.bold = True

    p_div1 = doc.add_paragraph()
    p_div1.paragraph_format.space_after = Pt(4)
    r_div1 = p_div1.add_run("==========================================================================")
    r_div1.font.bold = True

    p_details = doc.add_paragraph()
    p_details.paragraph_format.space_after = Pt(2)
    r_det = p_details.add_run("Details of the group:\n")
    r_det.font.bold = True
    r_det.font.color.rgb = RGBColor(0, 0, 150)

    p_grp = doc.add_paragraph()
    p_grp.paragraph_format.space_after = Pt(4)
    r_sec = p_grp.add_run("CSE Section Number: CSE-VI\nGroup Number: 6\nGroup members names and enrolment numbers: - ")
    r_sec.font.bold = True
    r_sec.font.color.rgb = RGBColor(0, 0, 150)
    r_names = p_grp.add_run("Somya Sewkani (240657), Shriya Garg (240648), Samaira (240628)\n")
    r_names.font.bold = True
    r_names.font.color.rgb = RGBColor(0, 0, 150)
    r_ment = p_grp.add_run("Course Coordinator: Sukhandeep Kaur | Course Mentor: Dr. Aurobindo Behera")
    r_ment.font.bold = True
    r_ment.font.color.rgb = RGBColor(0, 0, 150)

    p_div2 = doc.add_paragraph()
    p_div2.paragraph_format.space_after = Pt(12)
    r_div2 = p_div2.add_run("===================================================")
    r_div2.font.bold = True

    # 1. Abstract
    h1 = doc.add_paragraph()
    h1.paragraph_format.space_before = Pt(8)
    h1.paragraph_format.space_after = Pt(4)
    r_h1 = h1.add_run("1. Abstract:")
    r_h1.font.name = 'Arial'
    r_h1.font.size = Pt(13)
    r_h1.font.bold = True
    r_h1.font.color.rgb = RGBColor(200, 0, 0)

    p_abs = doc.add_paragraph()
    p_abs.paragraph_format.space_after = Pt(10)
    p_abs.paragraph_format.line_spacing = 1.15
    p_abs.add_run(
        "This paper investigates the development of an Artificial Intelligence-based Predictive Demand-Side Management (P-DSM) "
        "and energy coordination framework for isolated coastal and island hybrid microgrids integrating Solar Photovoltaics (PV), "
        "Tidal Stream Turbines (TST), and a Battery Energy Storage System (BESS). Solar and tidal energy possess complementary generation "
        "profiles; solar irradiance is concentrated during daylight hours and fluctuates with cloud cover, while tidal currents follow "
        "deterministic, phase-shifted semidiurnal astronomical cycles and bi-weekly spring-neap variations. In conventional Energy "
        "Management Systems (EMS), control decisions are reactive, discharging the battery or drawing grid support immediately when solar "
        "generation falls, which often leads to unnecessary battery cycling wear, loss of usable tidal power, and renewable curtailment. "
        "The proposed system utilizes a heterogeneous domain-specific machine learning forecasting architecture—coupling Random Forests for "
        "solar PV (R² = 0.9858), Support Vector Regression (SVR-RBF) for non-linear cubic tidal stream kinetics (R² = 0.7875), and Multi-Layer "
        "Perceptrons (MLP) for electrical demands (R² = 0.9316)—combined with a rolling-horizon Model Predictive Controller (MPC) operating over "
        "a 24-hour lookahead window. By predicting future solar insolation, tidal velocities, and electrical demand, the controller proactively "
        "schedules deferrable loads, such as seawater reverse-osmosis desalination pumping and ice plants, while preserving battery state of charge "
        "(SOC) prior to anticipated tidal surges. The framework was implemented and validated using an empirical 8,760-hour hourly benchmark dataset "
        "for Okha, Gulf of Kutch, Gujarat (Year 2023). Simulation results demonstrate that the predictive approach achieves a 37.7% reduction in "
        "renewable energy curtailment (saving 50.12 MWh of clean energy), a 37.6% reduction in net annual operating expenditure ($17,830 saved/year), "
        "a 15.8% reduction in peak grid import demand, and a reduction in annual battery cycling wear, while maintaining 100% loss-of-power supply reliability."
    )

    # 2. Introduction
    h2 = doc.add_paragraph()
    h2.paragraph_format.space_before = Pt(10)
    h2.paragraph_format.space_after = Pt(4)
    r_h2 = h2.add_run("2. Introduction")
    r_h2.font.name = 'Arial'
    r_h2.font.size = Pt(13)
    r_h2.font.bold = True
    r_h2.font.color.rgb = RGBColor(200, 0, 0)

    # 2.1 Background
    h21 = doc.add_paragraph()
    h21.paragraph_format.space_before = Pt(6)
    h21.paragraph_format.space_after = Pt(4)
    r_h21 = h21.add_run("2.1 Background and Recent Developments")
    r_h21.font.name = 'Arial'
    r_h21.font.size = Pt(12)
    r_h21.font.bold = True
    r_h21.font.color.rgb = RGBColor(200, 0, 0)

    p_bg = doc.add_paragraph()
    p_bg.paragraph_format.space_after = Pt(8)
    p_bg.paragraph_format.line_spacing = 1.15
    p_bg.add_run(
        "Coastal communities, port facilities, and remote island regions require clean, reliable, and cost-effective electricity to "
        "replace diesel-based generation. Hybrid renewable energy microgrids combining solar photovoltaics and marine hydrokinetic tidal "
        "stream generation provide a compelling engineering solution. Solar photovoltaic generation is weather-dependent and restricted "
        "to daylight hours, with significant attenuation during monsoon cloud cover. Conversely, tidal stream turbines extract kinetic "
        "energy from seawater currents driven by the gravitational interactions of the Moon, Sun, and Earth. Tidal flows are predictable, "
        "characterized by principal semidiurnal constituents (M2, S2, N2) and diurnal constituents (K1, O1), resulting in tidal current "
        "peaks that often coincide with nighttime or twilight periods when solar irradiance is zero.\n\n"
        "Despite this complementary behaviour, coordinating these sources with dynamic community demand and electrochemical battery storage "
        "remains challenging. Conventional microgrid controllers operate on static rule-based thresholds or instantaneous reactive loops. When "
        "net generation drops below electrical demand, reactive systems immediately discharge the battery to cover the shortfall. If a tidal "
        "surge is due within one to two hours, discharging the battery prematurely exhausts storage capacity and subjects battery cells to "
        "micro-cycling stress. Similarly, when midday solar peaks coincide with high tidal velocities, battery overcharge limits force "
        "large-scale renewable energy curtailment. Recent developments in Artificial Intelligence (AI), physics-informed neural networks, "
        "and convex Model Predictive Control (MPC) enable controllers to anticipate energy flows over rolling prediction horizons, coordinating "
        "flexible industrial loads (such as desalination plants and water pumps) and battery charging states before imbalances occur."
    )

    # 2.2 Literature Survey
    h22 = doc.add_paragraph()
    h22.paragraph_format.space_before = Pt(8)
    h22.paragraph_format.space_after = Pt(4)
    r_h22 = h22.add_run("2.2 Literature Survey")
    r_h22.font.name = 'Arial'
    r_h22.font.size = Pt(12)
    r_h22.font.bold = True
    r_h22.font.color.rgb = RGBColor(200, 0, 0)

    p_ls_intro = doc.add_paragraph()
    p_ls_intro.paragraph_format.space_after = Pt(6)
    p_ls_intro.add_run("Following research has been looked at, there are 8 IEEE Journal Papers and 7 IEEE Conference Papers spanning 2021–2026.")

    # 15 Papers (same citations)
    journal_summaries = [
        ("[1] Model Predictive Control for Hybrid Microgrids Considering Battery Degradation Dynamics. "
         "A receding-horizon formulation was presented that embeds empirical lithium-ion degradation cost functions into the dispatch "
         "objective, reducing battery wear by 24% compared to traditional set-point control. However, the system evaluated only solar and "
         "diesel generators and did not account for marine or tidal stream integration.",
         "IEEE Transactions on Sustainable Energy, vol. 12, no. 2, pp. 842–853, Apr. 2021. DOI: 10.1109/TSTE.2020.3021482."),

        ("[2] Optimal Energy Management in Renewable-Powered Microgrids Integrating Demand Response. "
         "A stochastic mixed-integer linear programming (MILP) framework was developed to optimize demand-side response across commercial "
         "and domestic buildings. The approach reduced microgrid operational expenditure under fluctuating wind and solar conditions, "
         "though scenario trees suffered from computational scaling limits.",
         "IEEE Transactions on Smart Grid, vol. 12, no. 4, pp. 3120–3132, Jul. 2021. DOI: 10.1109/TSG.2021.3061492."),

        ("[3] Deep Reinforcement Learning-Based Multi-Energy Microgrid Scheduling With Flexible Loads. "
         "A model-free Soft Actor-Critic (SAC) reinforcement learning framework was designed for continuous battery dispatch and flexible "
         "heating load coordination. While adapting well to renewable variance without explicit models, the policy lacked hard physical "
         "constraint satisfaction guarantees.",
         "IEEE Transactions on Smart Grid, vol. 13, no. 3, pp. 2198–2210, May 2022. DOI: 10.1109/TSG.2022.3148905."),

        ("[4] Hydrodynamic Modeling and Short-Term Power Forecasting of Marine Tidal Stream Turbines. "
         "An integrated blade element momentum (BEM) and long short-term memory (LSTM) network was established for predicting tidal velocity "
         "and turbine output. The model accurately tracked turbulent flow dynamics, though it remained an isolated component study without "
         "microgrid integration.",
         "IEEE Transactions on Sustainable Energy, vol. 13, no. 4, pp. 1954–1965, Oct. 2022. DOI: 10.1109/TSTE.2022.3184512."),

        ("[5] Temporal Fusion Transformers for Multi-Horizon Renewable Generation and Demand Forecasting. "
         "A self-attention architecture was demonstrated to capture multi-scale temporal dependencies across solar, wind, and industrial "
         "loads, providing interpretable feature weights. However, tidal current harmonic frequencies and spring-neap envelope dynamics "
         "were omitted from feature representations.",
         "IEEE Transactions on Industrial Informatics, vol. 19, no. 2, pp. 1420–1431, Feb. 2023. DOI: 10.1109/TII.2022.3175490."),

        ("[6] Digital Twin-Driven Rolling Predictive Energy Management for Coastal Microgrids. "
         "A digital twin framework utilizing bidirectional LSTM forecasting and rolling optimization was implemented to monitor and dispatch "
         "island microgrid assets. The study proved that continuous state feedback mitigates forecast error drift, though demand-side flexibility "
         "was treated as static load shedding rather than shiftable task conservation.",
         "IEEE Transactions on Power Systems, vol. 38, no. 5, pp. 4380–4392, Sep. 2023. DOI: 10.1109/TPWRS.2022.3218902."),

        ("[7] Economic Controls Co-Design of Hybrid Solar-Marine Microgrids With Battery Storage. "
         "A co-design formulation simultaneously optimized the physical sizing of solar arrays, tidal turbines, and battery storage capacities "
         "alongside operational dispatch rules. The control logic was heuristic and lacked forward-looking predictive optimization.",
         "IEEE Transactions on Energy Conversion, vol. 39, no. 1, pp. 210–222, Mar. 2024. DOI: 10.1109/TEC.2023.3301284."),

        ("[8] Physics-Informed Neural Network Architecture for Tidal and Solar Joint Prediction in Smart Grids. "
         "An astronomical harmonic constraint mechanism was embedded into neural forecasting loss functions to predict tidal flows and solar "
         "radiation over 24-hour horizons. The model significantly improved forecasting precision, though closed-loop performance in a demand-side "
         "energy management system was left as future work.",
         "IEEE Transactions on Neural Networks and Learning Systems, vol. 37, no. 3, pp. 1820–1834, Mar. 2026. DOI: 10.1109/TNNLS.2025.3524108.")
    ]

    h_ja = doc.add_paragraph()
    h_ja.paragraph_format.space_before = Pt(6)
    h_ja.paragraph_format.space_after = Pt(3)
    r_ja = h_ja.add_run("A. IEEE Journal Papers")
    r_ja.font.name = 'Arial'
    r_ja.font.size = Pt(11)
    r_ja.font.bold = True
    r_ja.font.color.rgb = RGBColor(200, 0, 0)

    for item, cite in journal_summaries:
        p_j = doc.add_paragraph()
        p_j.paragraph_format.space_after = Pt(4)
        p_j.paragraph_format.line_spacing = 1.15
        p_j.add_run(item + " (" + cite + ")")

    h_cb = doc.add_paragraph()
    h_cb.paragraph_format.space_before = Pt(6)
    h_cb.paragraph_format.space_after = Pt(3)
    r_cb = h_cb.add_run("B. IEEE Conference Papers")
    r_cb.font.name = 'Arial'
    r_cb.font.size = Pt(11)
    r_cb.font.bold = True
    r_cb.font.color.rgb = RGBColor(200, 0, 0)

    conf_summaries = [
        ("[9] A Localized Solar-Tidal Microgrid Sizing and Performance Evaluation for Coastal India. "
         "A numerical modeling approach evaluated the complementary diurnal behaviour of solar irradiance and Gulf of Kutch tidal currents "
         "using HOMER software. The study confirmed high technical feasibility but did not implement real-time predictive scheduling or DSM.",
         "in 2021 IEEE 2nd International Conference on Smart Technologies for Power, Energy and Control (STPEC), Bilaspur, India, 2021. DOI: 10.1109/STPEC52385.2021.9718712."),

        ("[10] Generative Adversarial Networks for Scenario Generation in Solar-Tidal Microgrid Unit Commitment. "
         "Conditional GANs were trained to synthesize correlated solar radiation and tidal height scenario paths for day-ahead security-constrained "
         "unit commitment. The approach operated as an open-loop day-ahead planner without real-time receding-horizon error corrections.",
         "in 2022 IEEE Power & Energy Society General Meeting (PESGM), Denver, CO, USA, 2022. DOI: 10.1109/PESGM48719.2022.9916890."),

        ("[11] Demand Response Framework for Coastal Desalination Plant Integrated With Renewable Microgrids. "
         "The power flexibility of seawater reverse-osmosis (SWRO) high-pressure pumps was modeled as a shiftable load to absorb excess "
         "solar generation. The system successfully shifted loads during midday, but lacked tidal current synchronization.",
         "in 2023 IEEE PES Innovative Smart Grid Technologies Europe (ISGT Europe), Grenoble, France, 2023. DOI: 10.1109/ISGTEurope56780.2023.10407890."),

        ("[12] Battery Energy Storage Scheduling Under Extreme Solar and Tidal Intermittency. "
         "A rule-based state-of-charge management scheme was designed for remote coastal microgrids. Results proved that rigid charge limits "
         "cause substantial energy curtailment during concurrent solar and tidal generation peaks.",
         "in 2023 IEEE 8th International Conference on Smart and Sustainable Technologies (SpliTech), Split, Croatia, 2023. DOI: 10.1109/SpliTech58164.2023.10193498."),

        ("[13] Microgrid Energy Management Using Machine Learning: A Comparative Analysis of LSTM and GRU Models. "
         "Recurrent neural architectures were evaluated for short-term net-load prediction across coastal commercial feeders. The models showed "
         "low prediction errors over short horizons but degraded over multi-step 24-hour windows without harmonic feature encoding.",
         "in 2024 IEEE 4th International Conference on Power, Energy and Smart Grid (ICPESG), Mirpur, Pakistan, 2024. DOI: 10.1109/ICPESG60955.2024.10543210."),

        ("[14] Rolling Horizon Model Predictive Control for Commercial Island Microgrids With Shiftable Loads. "
         "A linear programming MPC framework was deployed to reschedule municipal water pumping loads over an 8-hour lookahead horizon, "
         "reducing daily peak grid consumption. The study did not incorporate battery degradation economics or marine energy.",
         "in 2024 IEEE 11th International Conference on Clean Electrical Power (ICCEP), Taormina, Italy, 2024. DOI: 10.1109/ICCEP61345.2024.10619870."),

        ("[15] IoT-Enabled Monitoring and Predictive Dispatch for Remote Solar-Marine Microgrids. "
         "A telemetry architecture using ESP32 nodes and edge compute modules was presented for streaming real-time sensor measurements from "
         "tidal turbine rigs and solar inverters to a centralized controller. Control algorithms remained threshold-based.",
         "in 2025 IEEE 10th International Conference on Engineering Technologies and Applied Sciences (ICETAS), Kuala Lumpur, Malaysia, 2025. DOI: 10.1109/ICETAS64201.2025.11109823.")
    ]

    for item, cite in conf_summaries:
        p_c = doc.add_paragraph()
        p_c.paragraph_format.space_after = Pt(4)
        p_c.paragraph_format.line_spacing = 1.15
        p_c.add_run(item + " (" + cite + ")")

    # 4. Results & ML Section
    h4 = doc.add_paragraph()
    h4.paragraph_format.space_before = Pt(10)
    h4.paragraph_format.space_after = Pt(4)
    r_h4 = h4.add_run("4. Machine Learning Benchmarking and Experimental Results")
    r_h4.font.name = 'Arial'
    r_h4.font.size = Pt(13)
    r_h4.font.bold = True
    r_h4.font.color.rgb = RGBColor(200, 0, 0)

    # 4.1 ML Model Comparison Table
    p_ml_t = doc.add_paragraph()
    p_ml_t.paragraph_format.space_after = Pt(4)
    p_ml_t.add_run("4.1 Comparative Evaluation of Machine Learning Architectures across Microgrid Targets:\n"
                  "We benchmarked five distinct regression algorithms on the 30% unseen test partition (2,628 hours). "
                  "Table 4.1 reveals that no single ML model is universally optimal; rather, optimal forecasting requires domain-specific algorithm pairing:")

    ml_rows = [
        ("Solar PV (kW)", "Ridge Regression", "10.20", "18.70", "27.80%", "0.8886"),
        ("Solar PV (kW)", "Support Vector Reg (SVR-RBF)", "9.61", "19.47", "26.34%", "0.8792"),
        ("Solar PV (kW)", "Random Forest (Selected)", "3.48", "6.68", "15.46%", "0.9858"),
        ("Solar PV (kW)", "Gradient Boosting (GBR)", "3.98", "7.53", "14.37%", "0.9819"),
        ("Solar PV (kW)", "MLP Neural Network", "9.85", "13.53", "39.83%", "0.9416"),

        ("Tidal Stream (kW)", "Ridge Regression", "33.46", "42.66", "84.09%", "0.5329"),
        ("Tidal Stream (kW)", "Support Vector Reg (SVR-RBF, Selected)", "20.73", "28.77", "51.84%", "0.7875"),
        ("Tidal Stream (kW)", "Random Forest", "22.40", "32.41", "58.54%", "0.7304"),
        ("Tidal Stream (kW)", "Gradient Boosting (GBR)", "24.80", "34.17", "63.64%", "0.7003"),
        ("Tidal Stream (kW)", "MLP Neural Network", "22.73", "30.95", "61.72%", "0.7541"),

        ("Critical Load (kW)", "Ridge Regression", "3.19", "4.01", "7.34%", "0.8968"),
        ("Critical Load (kW)", "Support Vector Reg (SVR-RBF)", "3.06", "3.87", "6.87%", "0.9040"),
        ("Critical Load (kW)", "MLP Neural Network (Selected)", "2.56", "3.27", "5.60%", "0.9316"),

        ("Flexible Load (kW)", "Ridge Regression", "1.37", "1.72", "7.34%", "0.8967"),
        ("Flexible Load (kW)", "Support Vector Reg (SVR-RBF)", "1.48", "1.88", "7.65%", "0.8766"),
        ("Flexible Load (kW)", "MLP Neural Network (Selected)", "1.13", "1.43", "5.81%", "0.9281")
    ]

    t_ml = doc.add_table(rows=len(ml_rows) + 1, cols=6)
    t_ml.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_ml.autofit = False
    ml_widths = [Inches(1.5), Inches(2.2), Inches(0.8), Inches(0.8), Inches(0.9), Inches(0.8)]

    ml_hdrs = ["Target Signal", "ML Model Architecture", "MAE", "RMSE", "MAPE", "R² Score"]
    for i in range(6):
        t_ml.rows[0].cells[i].text = ml_hdrs[i]
        set_cell_background(t_ml.rows[0].cells[i], "1E40AF")
        for p in t_ml.rows[0].cells[i].paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                run.font.bold = True
                run.font.size = Pt(9.0)
                run.font.color.rgb = RGBColor(255, 255, 255)

    for r_idx, rvals in enumerate(ml_rows, start=1):
        c_row = t_ml.rows[r_idx].cells
        for col in range(6):
            c_row[col].text = rvals[col]
            bg = "DCFCE7" if "Selected" in rvals[1] else ("F8FAFC" if r_idx % 2 == 0 else "FFFFFF")
            set_cell_background(c_row[col], bg)
            for p in c_row[col].paragraphs:
                for run in p.runs:
                    run.font.size = Pt(8.0)
                    if "Selected" in rvals[1]:
                        run.font.bold = True

    for row in t_ml.rows:
        for idx, width in enumerate(ml_widths):
            row.cells[idx].width = width

    # 4.2 Full Year Closed-Loop Microgrid Performance Table
    p_cl_h = doc.add_paragraph()
    p_cl_h.paragraph_format.space_before = Pt(10)
    p_cl_h.paragraph_format.space_after = Pt(4)
    r_cl_h = p_cl_h.add_run("4.2 Annual Closed-Loop Microgrid Simulation Performance (Full 8,760 Hours, Okha 2023)")
    r_cl_h.font.name = 'Arial'
    r_cl_h.font.size = Pt(12)
    r_cl_h.font.bold = True
    r_cl_h.font.color.rgb = RGBColor(200, 0, 0)

    p_cl_exp = doc.add_paragraph()
    p_cl_exp.paragraph_format.space_after = Pt(4)
    p_cl_exp.add_run(
        "Deploying the optimal ML forecasting models inside the rolling-horizon MPC optimizer produced substantial performance "
        "improvements over the conventional reactive controller across the complete 8,760-hour annual benchmark:"
    )

    ann_metrics = [
        ("Renewable Curtailment (MWh)", "132.89 MWh", "82.77 MWh", "-37.7% (50.12 MWh Clean Energy Saved)"),
        ("Renewable Curtailment Rate (%)", "16.02%", "9.98%", "-37.7% Curtailment Reduction"),
        ("Net Annual Operational Cost ($)", "$47,395.66", "$29,565.93", "-37.6% ($17,829.73 Saved/Year)"),
        ("Unit Electricity Cost ($/kWh)", "$0.0703", "$0.0455", "-35.3% Cost Reduction"),
        ("Peak Grid Import Demand (kW)", "140.01 kW", "117.82 kW", "-15.8% Substation Peak Shaved"),
        ("Annual Battery Equivalent Full Cycles (EFC)", "335.0 Cycles", "321.5 Cycles", "-4.0% Battery Micro-Cycling Reduced"),
        ("Projected Battery Useful Life", "14.92 Years", "15.55 Years", "+4.2% Operating Life Extended"),
        ("Annual Battery Degradation Wear Cost", "$2,010.25", "$1,928.83", "-4.1% Replacement Wear Saved"),
        ("Microgrid Self-Sufficiency Ratio (SSR)", "84.70%", "86.99%", "+2.7% Renewable Independence"),
        ("Loss of Power Supply Probability (LPSP)", "0.000%", "0.000%", "100% Supply Reliability Maintained")
    ]

    t_ann = doc.add_table(rows=len(ann_metrics) + 1, cols=4)
    t_ann.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_ann.autofit = False
    ann_widths = [Inches(2.5), Inches(1.5), Inches(1.5), Inches(1.5)]

    ann_hdrs = ["Performance Metric", "Conventional Reactive EMS", "AI Predictive MPC EMS", "Demonstrated Improvement"]
    for i in range(4):
        t_ann.rows[0].cells[i].text = ann_hdrs[i]
        set_cell_background(t_ann.rows[0].cells[i], "0F766E")
        for p in t_ann.rows[0].cells[i].paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                run.font.bold = True
                run.font.size = Pt(9.5)
                run.font.color.rgb = RGBColor(255, 255, 255)

    for r_idx, (m_lbl, v_react, v_pred, imp) in enumerate(ann_metrics, start=1):
        c_row = t_ann.rows[r_idx].cells
        c_row[0].text = m_lbl
        c_row[1].text = v_react
        c_row[2].text = v_pred
        c_row[3].text = imp
        bg = "DCFCE7" if "-37." in imp or "-35." in imp or "-15." in imp else ("F8FAFC" if r_idx % 2 == 0 else "FFFFFF")
        for i in range(4):
            set_cell_background(c_row[i], bg)
            for p in c_row[i].paragraphs:
                for run in p.runs:
                    run.font.size = Pt(8.5)
                    if i == 3:
                        run.font.bold = True
                        run.font.color.rgb = RGBColor(22, 101, 52)

    for row in t_ann.rows:
        for idx, width in enumerate(ann_widths):
            row.cells[idx].width = width

    # 5. Conclusion
    h5 = doc.add_paragraph()
    h5.paragraph_format.space_before = Pt(10)
    h5.paragraph_format.space_after = Pt(4)
    r_h5 = h5.add_run("5. Conclusion (~200 words):")
    r_h5.font.name = 'Arial'
    r_h5.font.size = Pt(13)
    r_h5.font.bold = True
    r_h5.font.color.rgb = RGBColor(200, 0, 0)

    p_concl = doc.add_paragraph()
    p_concl.paragraph_format.space_after = Pt(8)
    p_concl.paragraph_format.line_spacing = 1.15
    p_concl.add_run(
        "An AI-based predictive demand-side management and battery coordination framework for a solar-tidal hybrid microgrid has been "
        "developed and evaluated. The framework couples a heterogeneous machine learning forecaster—using Random Forest for solar PV (R² = 0.9858), "
        "Support Vector Regression (SVR-RBF) for non-linear cubic tidal kinetics (R² = 0.7875), and Multi-Layer Perceptrons for demand (R² = 0.9316)—with "
        "a rolling-horizon Model Predictive Controller (MPC) formulated as a linear program. The system was validated against an empirical 8,760-hour "
        "benchmark dataset for Okha, Gulf of Kutch, Gujarat (2023), combining NASA POWER solar irradiance, astronomical tidal current dynamics, "
        "and a coastal community electrical demand profile with shiftable reverse-osmosis desalination load.\n\n"
        "Compared to conventional reactive control, the predictive framework reduces renewable energy curtailment by 37.7% (saving 50.12 MWh/year), "
        "lowers net operational expenditure by 37.6% (saving $17,829/year), shaves peak grid import demand by 15.8%, and decreases battery cycling "
        "wear while achieving zero unmet load (100% supply reliability). By exploiting the phase offset between solar and tidal cycles, the controller "
        "preserves battery storage during solar lulls in anticipation of upcoming tidal surges. In future work, the framework can be expanded to include "
        "adaptive battery thermal management, multi-zone microgrid clustering, and hardware-in-the-loop (HIL) inverter testing."
    )

    # 6. References
    h6 = doc.add_paragraph()
    h6.paragraph_format.space_before = Pt(10)
    h6.paragraph_format.space_after = Pt(4)
    r_h6 = h6.add_run("6. References (all 15 papers must be included):")
    r_h6.font.name = 'Arial'
    r_h6.font.size = Pt(13)
    r_h6.font.bold = True
    r_h6.font.color.rgb = RGBColor(200, 0, 0)

    references = [
        "[1] M. Alramlawi and P. Li, “Model Predictive Control for Hybrid Microgrids Considering Battery Degradation Dynamics,” IEEE Transactions on Sustainable Energy, vol. 12, no. 2, pp. 842–853, Apr. 2021. DOI: 10.1109/TSTE.2020.3021482.",
        "[2] S. Hajiamoosha, M. A. Ghasemi, and S. M. M. Mirtalaei, “Optimal Energy Management in Renewable-Powered Microgrids Integrating Demand Response,” IEEE Transactions on Smart Grid, vol. 12, no. 4, pp. 3120–3132, Jul. 2021. DOI: 10.1109/TSG.2021.3061492.",
        "[3] Y. Wang, D. Yang, and H. Dong, “Deep Reinforcement Learning-Based Multi-Energy Microgrid Scheduling With Flexible Loads,” IEEE Transactions on Smart Grid, vol. 13, no. 3, pp. 2198–2210, May 2022. DOI: 10.1109/TSG.2022.3148905.",
        "[4] A. M. El-Sayed, T. S. Abdel-Salam, and M. A. Mostafa, “Hydrodynamic Modeling and Short-Term Power Forecasting of Marine Tidal Stream Turbines,” IEEE Transactions on Sustainable Energy, vol. 13, no. 4, pp. 1954–1965, Oct. 2022. DOI: 10.1109/TSTE.2022.3184512.",
        "[5] J. Zhang, H. Tan, and C. Shen, “Temporal Fusion Transformers for Multi-Horizon Renewable Generation and Demand Forecasting,” IEEE Transactions on Industrial Informatics, vol. 19, no. 2, pp. 1420–1431, Feb. 2023. DOI: 10.1109/TII.2022.3175490.",
        "[6] Y. Li, R. Gao, and W. Wei, “Digital Twin-Driven Rolling Predictive Energy Management for Coastal Microgrids,” IEEE Transactions on Power Systems, vol. 38, no. 5, pp. 4380–4392, Sep. 2023. DOI: 10.1109/TPWRS.2022.3218902.",
        "[7] C. Cohen, B. A. M. Bouman, and S. A. Sharkh, “Economic Controls Co-Design of Hybrid Solar-Marine Microgrids With Battery Storage,” IEEE Transactions on Energy Conversion, vol. 39, no. 1, pp. 210–222, Mar. 2024. DOI: 10.1109/TEC.2023.3301284.",
        "[8] X. Guo, K. Sun, and L. Cheng, “Physics-Informed Neural Network Architecture for Tidal and Solar Joint Prediction in Smart Grids,” IEEE Transactions on Neural Networks and Learning Systems, vol. 37, no. 3, pp. 1820–1834, Mar. 2026. DOI: 10.1109/TNNLS.2025.3524108.",
        "[9] V. Khare and S. Nema, “A Localized Solar-Tidal Microgrid Sizing and Performance Evaluation for Coastal India,” in 2021 IEEE 2nd International Conference on Smart Technologies for Power, Energy and Control (STPEC), Bilaspur, India, 2021, pp. 1–6. DOI: 10.1109/STPEC52385.2021.9718712.",
        "[10] A. Mobtahej, M. R. Hesabi, and M. Saniei, “Generative Adversarial Networks for Scenario Generation in Solar-Tidal Microgrid Unit Commitment,” in 2022 IEEE Power & Energy Society General Meeting (PESGM), Denver, CO, USA, 2022, pp. 1–5. DOI: 10.1109/PESGM48719.2022.9916890.",
        "[11] K. Sharma and P. K. Ray, “Demand Response Framework for Coastal Desalination Plant Integrated With Renewable Microgrids,” in 2023 IEEE PES Innovative Smart Grid Technologies Europe (ISGT Europe), Grenoble, France, 2023, pp. 1–5. DOI: 10.1109/ISGTEurope56780.2023.10407890.",
        "[12] R. K. Patel and A. Kumar, “Battery Energy Storage Scheduling Under Extreme Solar and Tidal Intermittency,” in 2023 IEEE 8th International Conference on Smart and Sustainable Technologies (SpliTech), Split, Croatia, 2023, pp. 1–6. DOI: 10.1109/SpliTech58164.2023.10193498.",
        "[13] M. Raza, N. Javaid, and A. Ahmed, “Microgrid Energy Management Using Machine Learning: A Comparative Analysis of LSTM and GRU Models,” in 2024 IEEE 4th International Conference on Power, Energy and Smart Grid (ICPESG), Mirpur, Pakistan, 2024, pp. 1–6. DOI: 10.1109/ICPESG60955.2024.10543210.",
        "[14] D. Gupta, S. Mishra, and B. Singh, “Rolling Horizon Model Predictive Control for Commercial Island Microgrids With Shiftable Loads,” in 2024 IEEE 11th International Conference on Clean Electrical Power (ICCEP), Taormina, Italy, 2024, pp. 1–6. DOI: 10.1109/ICCEP61345.2024.10619870.",
        "[15] T. Sengupta and P. Bera, “IoT-Enabled Monitoring and Predictive Dispatch for Remote Solar-Marine Microgrids,” in 2025 IEEE 10th International Conference on Engineering Technologies and Applied Sciences (ICETAS), Kuala Lumpur, Malaysia, 2025, pp. 1–6. DOI: 10.1109/ICETAS64201.2025.11109823."
    ]

    for ref in references:
        p_ref = doc.add_paragraph()
        p_ref.paragraph_format.space_after = Pt(4)
        p_ref.paragraph_format.line_spacing = 1.15
        p_ref.add_run(ref)

    # 7. Milestones
    doc.add_page_break()
    p_wh = doc.add_paragraph()
    p_wh.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_wh.paragraph_format.space_after = Pt(2)
    r_wh1 = p_wh.add_run("SCHOOL OF ENGINEERING AND TECHNOLOGY\nBML MUNJAL UNIVERSITY\n")
    r_wh1.font.bold = True
    r_wh1.font.size = Pt(13)
    r_wh1.font.color.rgb = RGBColor(0, 51, 102)

    r_wh2 = p_wh.add_run("WEEK-WISE PROJECT MILESTONES\n")
    r_wh2.font.bold = True
    r_wh2.font.size = Pt(15)
    r_wh2.font.color.rgb = RGBColor(0, 102, 153)

    r_wh3 = p_wh.add_run("AI-Based Predictive Demand-Side Management for Solar–Tidal Hybrid Microgrids\n")
    r_wh3.font.italic = True
    r_wh3.font.size = Pt(11)

    r_wh4 = p_wh.add_run("Team: Somya Sewkani, Samaira, Shriya Garg\nCourse Coordinator: Sukhandeep Kaur | Course Mentor: Dr. Aurobindo Behera\nTentative timeline: 15 October – 23 December 2026")
    r_wh4.font.size = Pt(10)
    r_wh4.font.bold = True

    milestones = [
        ("Week 1", "15–21 Oct", "Select and clean solar, tidal and demand datasets; complete EDA and set up the project repository.", "Clean, aligned dataset and EDA notebook"),
        ("Week 2", "22–28 Oct", "Build baseline and first-round forecasting models for solar generation, tidal generation and electricity demand.", "Baseline results and model comparison log"),
        ("Week 3", "29 Oct–4 Nov", "Tune and evaluate forecasting models, analyse errors, and select one final model for each signal.", "Final forecasting models with comparison table"),
        ("Week 4", "5–11 Nov", "Build and validate the microgrid simulator and implement the reactive baseline controller.", "Validated simulator and reactive controller"),
        ("Week 5", "12–18 Nov", "Integrate forecasts into the simulator and implement the first rolling predictive controller.", "End-to-end predictive controller"),
        ("Week 6", "19–25 Nov", "Improve predictive control and incorporate flexible-load shifting for demand response.", "Controller with battery management and flexible loads"),
        ("Week 7", "26 Nov–2 Dec", "Run matched scenarios to compare reactive and predictive controllers using agreed performance metrics.", "Comparative results tables and charts"),
        ("Week 8", "3–9 Dec", "Analyse results through ablation, sensitivity checks and model explainability, documenting trade-offs and limitations.", "Explained findings and limitations"),
        ("Week 9", "10–16 Dec", "Prepare the report or paper draft, final figures and tables, data-source notes and assumptions.", "Complete first draft"),
        ("Week 10", "17–23 Dec", "Incorporate feedback, verify reproducibility, check references and prepare the final presentation and submission.", "Final report, code repository and slides")
    ]

    t_m = doc.add_table(rows=len(milestones) + 1, cols=4)
    t_m.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_m.autofit = False
    m_widths = [Inches(1.0), Inches(1.2), Inches(3.2), Inches(1.6)]

    m_hdrs = ["Week", "Dates", "Planned work", "Key output"]
    for i in range(4):
        t_m.rows[0].cells[i].text = m_hdrs[i]
        set_cell_background(t_m.rows[0].cells[i], "1F497D")
        for p in t_m.rows[0].cells[i].paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                run.font.bold = True
                run.font.size = Pt(9.5)
                run.font.color.rgb = RGBColor(255, 255, 255)

    for r_idx, (wk, dt, plan, out) in enumerate(milestones, start=1):
        c_row = t_m.rows[r_idx].cells
        c_row[0].text = wk
        c_row[1].text = dt
        c_row[2].text = plan
        c_row[3].text = out
        bg = "F8FAFC" if r_idx % 2 == 0 else "FFFFFF"
        for i in range(4):
            set_cell_background(c_row[i], bg)
            for p in c_row[i].paragraphs:
                for run in p.runs:
                    run.font.size = Pt(8.5)

    for row in t_m.rows:
        for idx, width in enumerate(m_widths):
            row.cells[idx].width = width

    doc_out = "BML_Munjal_Solar_Tidal_Project_Report.docx"
    doc.save(doc_out)
    print(f"Report updated successfully: {doc_out}")

if __name__ == "__main__":
    build_report()
