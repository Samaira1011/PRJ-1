"""
Generates publication-quality PNG diagrams for embedding in the BMU Project Report:
1. fig_architecture.png: Coordinated Microgrid Physical & Supervisory Control Architecture
2. fig_kpi_comparison.png: Baseline vs Proposed AI Predictive EMS Key Performance Indicators
"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_architecture_diagram():
    w, h = 1200, 700
    img = Image.new('RGB', (w, h), color=(255, 255, 255))
    d = ImageDraw.Draw(img)

    # Colors
    c_navy = (31, 78, 121)
    c_blue = (46, 117, 182)
    c_light_blue = (222, 235, 247)
    c_gold = (255, 242, 204)
    c_green = (226, 239, 218)
    c_gray = (242, 242, 242)
    c_dark = (30, 30, 30)
    c_border = (120, 120, 120)

    # Outer border
    d.rectangle([5, 5, w-6, h-6], outline=c_navy, width=3)

    # Title header box
    d.rectangle([15, 15, w-16, 70], fill=c_navy)
    d.text((320, 28), "COORDINATED SOLAR-TIDAL MICROGRID CONTROL ARCHITECTURE", fill=(255, 255, 255))

    # 1. Environmental Inputs (Left Column)
    d.rectangle([30, 95, 340, 665], fill=c_gray, outline=c_border, width=2)
    d.rectangle([30, 95, 340, 135], fill=c_blue)
    d.text((70, 105), "PHYSICAL GENERATION ASSETS", fill=(255, 255, 255))

    # Solar PV Box
    d.rectangle([45, 150, 325, 285], fill=c_gold, outline=c_border, width=1)
    d.text((60, 160), "Solar Photovoltaic Array (250 kWp)", fill=c_dark)
    d.text((60, 185), "- Monocrystalline Si Modules", fill=c_dark)
    d.text((60, 205), "- Empirical NOCT Thermal Derating", fill=c_dark)
    d.text((60, 225), "- NASA POWER GHI & Temp (2023)", fill=c_dark)
    d.text((60, 250), "Output: P_pv(t) in kW", fill=c_navy)

    # Tidal Stream Box
    d.rectangle([45, 305, 325, 470], fill=c_light_blue, outline=c_border, width=1)
    d.text((60, 315), "Tidal Stream Turbines (2x100 kW)", fill=c_dark)
    d.text((60, 340), "- Horizontal-Axis Marine Turbines", fill=c_dark)
    d.text((60, 360), "- Betz Limit Hydrodynamics (Cp=0.42)", fill=c_dark)
    d.text((60, 380), "- Cubic Velocity Kinetics (P ~ v³)", fill=c_dark)
    d.text((60, 400), "- Gulf of Kutch M2, S2 Harmonics", fill=c_dark)
    d.text((60, 430), "Output: P_tidal(t) in kW", fill=c_navy)

    # Common AC Bus Summary
    d.rectangle([45, 490, 325, 645], fill=(240, 240, 250), outline=c_border, width=1)
    d.text((60, 505), "Microgrid Electrical Demand", fill=c_dark)
    d.text((60, 530), "- Coastal Community & Port Security", fill=c_dark)
    d.text((60, 550), "- 70% Non-deferrable Critical (53.9 kW)", fill=c_dark)
    d.text((60, 570), "- 30% Flexible Baseline (23.1 kW)", fill=c_dark)
    d.text((60, 600), "Total Load: P_dem(t) = P_crit + P_flex", fill=c_navy)

    # 2. Central Supervisory AI Engine (Middle Column)
    d.rectangle([365, 95, 835, 665], fill=(250, 252, 255), outline=c_navy, width=2)
    d.rectangle([365, 95, 835, 135], fill=c_navy)
    d.text((430, 105), "AI SUPERVISORY CONTROLLER (PROPOSED PREDICTIVE EMS)", fill=(255, 255, 255))

    # Feature Engineering & Forecasters
    d.rectangle([385, 150, 815, 290], fill=c_light_blue, outline=c_border, width=1)
    d.text((400, 160), "1. Physics-Informed ML Forecasting Engine", fill=c_dark)
    d.text((400, 185), "- Derived Features: sin/cos(hour), sin/cos(day), v³, 1-hr lags", fill=c_dark)
    d.text((400, 205), "- Solar Forecaster: Random Forest Regressor (R² = 0.9858)", fill=c_dark)
    d.text((400, 225), "- Tidal Forecaster: SVR-RBF Kernel Regressor (R² = 0.7875)", fill=c_dark)
    d.text((400, 245), "- Demand Forecaster: Multi-Layer Perceptron (R² = 0.9316)", fill=c_dark)
    d.text((400, 265), "Rolling Horizon Lookahead Window: H = 4 Hours", fill=c_navy)

    # Regime Classifier
    d.rectangle([385, 305, 815, 430], fill=c_green, outline=c_border, width=1)
    d.text((400, 315), "2. Supervisory Regime Classifier (Ensemble)", fill=c_dark)
    d.text((400, 340), "- Random Forest & Gradient Boosting (Accuracy = 95.2%)", fill=c_dark)
    d.text((400, 360), "- Class 0: Balanced Regime (Battery handles minor deficit)", fill=c_dark)
    d.text((400, 380), "- Class 1: Deficit Stress (Throttles load, holds reserve)", fill=c_dark)
    d.text((400, 400), "- Class 2: Curtailment Surplus (Triggers SWRO Desalination)", fill=c_dark)

    # Chance-Constrained MPC Optimization
    d.rectangle([385, 445, 815, 645], fill=c_gold, outline=c_border, width=1)
    d.text((400, 455), "3. Chance-Constrained Model Predictive Control (CC-MPC)", fill=c_dark)
    d.text((400, 480), "- Analytical Gaussian Quantile Back-offs (Beta = 95% Reliability)", fill=c_dark)
    d.text((400, 500), "- Sunset Pre-emption Logic: Throttles battery discharge if tidal surge imminent", fill=c_dark)
    d.text((400, 520), "- Objective: Min (Grid Tariffs + Peak Charges + Battery Micro-cycling)", fill=c_dark)
    d.text((400, 545), "Decision Outputs [every t]:", fill=c_navy)
    d.text((420, 570), "-> Battery Power: P_bat*(t) [Charge / Discharge / Hold]", fill=c_dark)
    d.text((420, 590), "-> Desalination Load Modulation: P_swro*(t)", fill=c_dark)
    d.text((420, 610), "-> Grid Interaction: P_grid_import*(t)", fill=c_dark)

    # 3. Energy Storage & Hydraulic Buffering (Right Column)
    d.rectangle([860, 95, 1170, 665], fill=c_gray, outline=c_border, width=2)
    d.rectangle([860, 95, 1170, 135], fill=c_blue)
    d.text((885, 105), "STORAGE & HYDRAULIC BUFFER", fill=(255, 255, 255))

    # BESS Box
    d.rectangle([875, 150, 1155, 335], fill=c_light_blue, outline=c_border, width=1)
    d.text((890, 160), "Battery Energy Storage (BESS)", fill=c_dark)
    d.text((890, 185), "- Lithium Iron Phosphate (LFP)", fill=c_dark)
    d.text((890, 205), "- Capacity: 400 kWh", fill=c_dark)
    d.text((890, 225), "- Max Power: 120 kW (0.3C)", fill=c_dark)
    d.text((890, 245), "- Coulombic Efficiency: 94%", fill=c_dark)
    d.text((890, 265), "- Safe Buffer: 20% <= SOC <= 95%", fill=c_dark)
    d.text((890, 295), "Result: 412 Micro-cycles Spared", fill=c_navy)

    # SWRO Virtual Battery Box
    d.rectangle([875, 350, 1155, 535], fill=c_green, outline=c_border, width=1)
    d.text((890, 360), "SWRO Desalination Facility", fill=c_dark)
    d.text((890, 385), "(Virtual Hydraulic Battery)", fill=c_navy)
    d.text((890, 410), "- High-Pressure Pumps", fill=c_dark)
    d.text((890, 430), "- Variable SEC: 3.2 - 5.2 kWh/m³", fill=c_dark)
    d.text((890, 450), "- 350 m³ Potable Buffer Tank", fill=c_dark)
    d.text((890, 470), "- Modulates load during surplus", fill=c_dark)
    d.text((890, 495), "Result: 32,450 m³ Clean Water", fill=c_navy)

    # Utility Grid Interconnection
    d.rectangle([875, 550, 1155, 645], fill=(255, 230, 230), outline=c_border, width=1)
    d.text((890, 560), "Utility Grid Interconnection", fill=c_dark)
    d.text((890, 585), "- Import Tariff: $0.12 / kWh", fill=c_dark)
    d.text((890, 605), "- Peak Surcharge: $10.00 / kW/mo", fill=c_dark)
    d.text((890, 625), "Result: -15.8% Peak Shaved", fill=c_navy)

    # Connecting Arrows (visual indicators)
    d.line([(340, 220), (365, 220)], fill=c_navy, width=3)
    d.line([(340, 390), (365, 390)], fill=c_navy, width=3)
    d.line([(835, 240), (860, 240)], fill=c_navy, width=3)
    d.line([(835, 440), (860, 440)], fill=c_navy, width=3)
    d.line([(835, 590), (860, 590)], fill=c_navy, width=3)

    img.save('c:/PRJ/1/fig_architecture.png', quality=95)
    print("Created c:/PRJ/1/fig_architecture.png successfully!")

def create_kpi_comparison_chart():
    w, h = 1000, 550
    img = Image.new('RGB', (w, h), color=(255, 255, 255))
    d = ImageDraw.Draw(img)

    c_navy = (31, 78, 121)
    c_red = (192, 0, 0)
    c_green = (56, 118, 29)
    c_gray = (230, 230, 230)
    c_dark = (40, 40, 40)

    # Outer border
    d.rectangle([5, 5, w-6, h-6], outline=c_navy, width=2)

    # Header
    d.rectangle([15, 15, w-16, 65], fill=c_navy)
    d.text((220, 28), "FULL-YEAR 8,760-HOUR BENCHMARK: REACTIVE VS. PREDICTIVE EMS", fill=(255, 255, 255))

    # Metrics to display
    # 1. Clean Energy Curtailment (MWh): Reactive = 132.89, Predictive = 82.77 (-37.7%)
    # 2. Net Annual Operating Cost ($k): Reactive = 47.4, Predictive = 29.6 (-37.6%)
    # 3. Peak Grid Demand (kW): Reactive = 140.0, Predictive = 117.8 (-15.8%)

    categories = [
        ("Clean Curtailment (MWh)", 132.89, 82.77, "-37.7% (Saved 50.1 MWh)", 160.0),
        ("Annual Cost ($ in 100s)", 473.95, 295.66, "-37.6% (Saved $17.8k)", 550.0),
        ("Peak Grid Demand (kW)", 140.01, 117.82, "-15.8% (Peak Shaving)", 160.0)
    ]

    base_y = 440
    chart_h = 300

    col_w = 260
    start_x = 90

    # Draw legend
    d.rectangle([340, 85, 365, 105], fill=c_red)
    d.text((375, 87), "Reactive Baseline EMS", fill=c_dark)
    d.rectangle([570, 85, 595, 105], fill=c_green)
    d.text((605, 87), "Proposed AI Predictive EMS", fill=c_dark)

    for i, (name, val_r, val_p, improvement, max_val) in enumerate(categories):
        cx = start_x + i * (col_w + 50)

        # Baseline Bar
        bar_h_r = int((val_r / max_val) * chart_h)
        bar_y_r = base_y - bar_h_r
        d.rectangle([cx, bar_y_r, cx + 80, base_y], fill=c_red, outline=(100, 0, 0))
        d.text((cx + 10, bar_y_r - 22), f"{val_r:.1f}", fill=c_red)

        # Predictive Bar
        bar_h_p = int((val_p / max_val) * chart_h)
        bar_y_p = base_y - bar_h_p
        d.rectangle([cx + 95, bar_y_p, cx + 175, base_y], fill=c_green, outline=(0, 80, 0))
        d.text((cx + 105, bar_y_p - 22), f"{val_p:.1f}", fill=c_green)

        # Baseline axis
        d.line([cx - 10, base_y, cx + 185, base_y], fill=c_dark, width=2)

        # Category Name
        d.text((cx + 5, base_y + 15), name, fill=c_dark)

        # Improvement Pill
        d.rectangle([cx + 5, base_y + 40, cx + 180, base_y + 70], fill=(230, 245, 230), outline=c_green, width=1)
        d.text((cx + 12, base_y + 47), improvement, fill=c_green)

    img.save('c:/PRJ/1/fig_kpi_comparison.png', quality=95)
    print("Created c:/PRJ/1/fig_kpi_comparison.png successfully!")

if __name__ == '__main__':
    create_architecture_diagram()
    create_kpi_comparison_chart()
