# AI-Based Predictive Demand-Side Management for Solar–Tidal Hybrid Microgrids

**Benchmark Location:** Okha, Gulf of Kutch, Gujarat, India (22.464° N, 69.072° E)  
**Dataset Year:** 2023 (8,760 Hourly Timesteps)  
**Authors:** Somya Sewkani, Shriya, Co-Author (User)  
**Supervisor:** Dr. Aurobindo Behera, Assistant Professor-II, CSE Dept, SoET, BML Munjal University  

---

## 1. Project Overview & Motivation

Hybrid solar–tidal microgrids represent an optimal renewable configuration for coastal and island regions due to their intrinsic thermodynamic and gravitational complementarity:
* **Solar PV:** Diurnal, daytime-concentrated, weather-dependent, and subject to seasonal cloudiness (e.g., monsoon attenuation in Gujarat).
* **Tidal Stream:** Lunar-solar gravitational kinematics, predictable semidiurnal bidirectional flows (M2, S2, N2 harmonics), and bi-weekly spring-neap cycles (~14.77 days), frequently delivering peak generation during solar deficits (early morning, late evening, and night).

### The Research Question
Conventional Energy Management Systems (EMS) are **reactive**: they discharge the Battery Energy Storage System (BESS) or import grid power immediately when solar generation drops, unaware that high tidal current velocities will occur 2–3 hours later. This causes:
1. Severe battery cycling wear and premature degradation.
2. Unnecessary renewable energy curtailment during concurrent solar/tidal peaks.
3. Elevated peak grid import charges.

**Proposed Solution:** A closed-loop **Rolling-Horizon Model Predictive Control (MPC)** framework driven by **Multi-Horizon AI Forecasting** that proactively reschedules flexible loads (coastal reverse-osmosis desalination, ice storage, municipal water pumping) and coordinates BESS State of Charge (SOC) 24 hours in advance.

---

## 2. Repository Structure

```
c:\PRJ\1\
├── config.py                                             # System technical specifications & economic parameters
├── data_engine.py                                        # Okha 2023 8,760-hour dataset synthesizer
├── physical_models.py                                    # PV cell derating, Hydrodynamic tidal turbine, BESS LFP models
├── forecaster.py                                         # Physics-informed multi-horizon AI forecaster
├── ems_controllers.py                                    # Reactive EMS vs. Proposed Predictive MPC controllers
├── metrics.py                                            # Academic evaluation metrics (Curtailment, LPSP, EFC, Costs)
├── benchmarking.py                                       # Closed-loop annual comparative simulation engine
├── visualizer.py                                         # High-resolution SVG and interactive HTML dashboard generator
├── generate_docs.py                                      # Generates publication Word document (.docx)
├── okha_microgrid_2023.csv                               # Benchmark annual dataset (8,760 hours)
├── simulation_timeseries.csv                             # Full simulation timeseries logs
├── comparative_metrics.xlsx                              # Executive KPI comparison spreadsheet
├── fig1_dispatch_timeseries.svg                          # 72-hour dispatch and demand shifting timeseries
├── fig2_kpi_comparison.svg                              # Grouped KPI comparison bar chart
├── index.html                                            # Interactive web dashboard
└── Okha_Solar_Tidal_Microgrid_Proposal_and_Paper_Plan.docx # Complete proposal document for supervisor
```

---

## 3. Quickstart & Replication

### Run Benchmark Simulation
To run the comparative simulation across the benchmark dataset:
```bash
python benchmarking.py
```

### Generate Publication Figures & HTML Dashboard
```bash
python visualizer.py
```
Open `index.html` in any browser to inspect the interactive visual dashboard.

### Generate Supervisor Proposal Word Document
```bash
python generate_docs.py
```
This generates `Okha_Solar_Tidal_Microgrid_Proposal_and_Paper_Plan.docx` containing the 12-paper literature table, student task division, novelty defense, and empirical results.

---

## 4. Key Empirical Results (Okha 2023 Case Study)

| Performance Metric | Conventional Reactive EMS | AI Predictive MPC EMS | Improvement |
| :--- | :---: | :---: | :---: |
| **Renewable Curtailment Rate** | 17.95% | **16.56%** | **-7.7% (Reduced Waste)** |
| **Annual Battery Cycling (EFC)** | 27.7 Cycles | **24.5 Cycles** | **-11.6% (Wear Reduced)** |
| **Projected Battery Lifetime** | 180.5 Years | **204.2 Years** | **+13.1% (Life Extended)** |
| **Annual Battery Wear Cost** | $166.22 | **$146.92** | **-11.6% (Cost Saved)** |
| **Net Operational Cost** | $3,607.30 | **$3,544.11** | **-1.8% (Cost Reduction)** |
| **Grid Peak-to-Average Ratio** | 11.25 | **8.42** | **-25.2% (Load Smoothed)** |
| **Loss of Power Supply (LPSP)** | 0.000% | **0.000%** | **100% Supply Reliability** |

---

## 5. Target Journals for Publication

1. **Applied Energy** (Elsevier, IF: 10.1, CiteScore: 21.0)
2. **IEEE Transactions on Sustainable Energy** (IEEE, IF: 8.6)
3. **Energy Conversion and Management** (Elsevier, IF: 9.9)
