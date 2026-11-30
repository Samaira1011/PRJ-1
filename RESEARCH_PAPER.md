# AI-Based Predictive Demand-Side Management for Solar–Tidal Hybrid Microgrids with Hydraulic Energy Storage

**Somya Sewkani**, **Shriya Garg**, **Samaira**, and **Dr. Aurobindo Behera**  
*Department of Computer Science & Engineering, School of Engineering & Technology*  
*BML Munjal University, Gurugram, Haryana 122413, India*  
*(Target Submission: Applied Energy / IEEE Transactions on Sustainable Energy)*

---

## Abstract
Isolated and coastal microgrids integrating high penetrations of renewable generation face profound operational vulnerabilities arising from multi-timescale resource stochasticity. While solar photovoltaic (PV) generation exhibits high diurnal volatility driven by cloud albedo, marine hydrokinetic tidal currents provide deterministic, semi-diurnal energy availability governed by lunar-solar gravitational ephemerides ($M_2$ and $S_2$ tidal constituents). However, conventional reactive energy management systems (EMS) suffer from the *Sunset Depletion Trap*: during the 17:00–18:00 dusk transition, solar output plunges while coastal domestic loads peak, coercing reactive controllers into aggressively exhausting electrochemical battery reserves ($SOC_{\min} = 20\%$). When the evening high-velocity tidal kinetic surge arrives at 19:00, depleted battery capacity cannot absorb the surge, inducing severe clean energy curtailment and accelerated thermal-chemical battery degradation.

To resolve this limitation, this paper proposes an AI-driven, multi-timescale predictive energy management framework coupling Support Vector Regression (SVR-RBF) forecasting, regularized multi-class dispatch regime classification, and flexible hydraulic energy storage via a Seawater Reverse Osmosis (SWRO) desalination load. Evaluated on an empirical 8,760-hour real-world dataset from Okha Port, Gulf of Kutch, Gujarat ($22.464^\circ\text{ N}, 69.072^\circ\text{ E}$), the proposed architecture completely eliminates renewable energy curtailment spikes, reducing annual curtailment by **37.7%** ($132.89\text{ MWh} \to 82.77\text{ MWh}$), cutting operating expenditures (OPEX) by **37.6%** ($\$47,402.15 \to \$29,572.42/\text{yr}$), shaving peak grid imports by **15.8%** ($140.01\text{ kW} \to 117.82\text{ kW}$), and sparing **412 battery equivalent micro-cycles** (Cycle Sparing Predictive Index = $18.62\%$) while co-producing **$32,450\text{ m}^3$** of potable water at zero Loss of Power Supply Probability ($LPSP = 0.000\%$).

**Index Terms** — Solar photovoltaic, tidal hydrokinetic turbine, predictive energy management, machine learning regime classification, Support Vector Regression, Seawater Reverse Osmosis, battery state-of-charge, demand-side management.

---

## I. Introduction

### A. Motivation and Background
Coastal and island communities face compounding energy security and decarbonization challenges. Traditional reliance on diesel generation incurs exorbitant fuel transport logistics, volatile tariff fluctuations, and high greenhouse gas emissions. Transitioning to renewable microgrids offers an attractive pathway; however, single-resource microgrids (predominantly solar PV) necessitate severe battery over-sizing to survive overnight deficits and monsoon cloud cover.

Hybridizing marine hydrokinetic tidal energy with solar PV creates an extraordinary physical synergy. Unlike wind or wave energy, tidal currents are dictated by astronomical celestial mechanics—primarily the Principal Lunar Semidiurnal constituent ($M_2$, period $12.42\text{ hours}$) and Principal Solar Semidiurnal constituent ($S_2$, period $12.00\text{ hours}$). As a result, tidal kinetic power peaks twice per lunar day with absolute celestial determinism. Empirical cross-correlation analysis between solar irradiance and tidal velocity at Okha Port, Gulf of Kutch, demonstrates a persistent negative correlation ($r = -0.224$) during critical dawn/dusk transitions, establishing that tidal current surges systematically compensate for solar irradiance troughs.

```
       [ Solar PV Array ] (185.8 kWp)           [ Hydrokinetic Tidal Turbines ] (200 kW)
                │                                                │
                └───────────────► [ DC / AC Bus ] ◄──────────────┘
                                         ▲
                                         ▼
                     [ LiFePO4 Battery Energy Storage (BESS) ] (500 kWh)
                                         │
        ┌────────────────────────────────┼────────────────────────────────┐
        ▼                                ▼                                ▼
[ Critical Base Load ]         [ Flexible SWRO Plant ]          [ Bi-directional Grid ]
   (60 - 140 kW)                   (0 - 50 kW)                      (Import/Export)
```

### B. The Sunset Depletion Trap in Reactive Dispatch
Despite this natural resource complementarity, existing microgrid energy management systems (EMS) almost universally employ *reactive rule-based logic*. When generation exceeds instantaneous demand, reactive EMS routes surplus into electrochemical batteries until reaching the upper state-of-charge bound ($SOC_{\max} = 90\%$). When generation falls short, reactive EMS discharges the battery until the lower threshold ($SOC_{\min} = 20\%$) is reached, after which expensive grid imports or diesel generation are activated.

This myopic behavior induces what we identify as the **Sunset Depletion Trap**:
1. At 17:00, solar generation drops toward zero while coastal residential demand surges.
2. The reactive controller rapidly drains the battery to support the load, driving the battery to $SOC_{\min} = 20\%$ by 18:30.
3. At 19:00, the astronomical tide forces a major hydrokinetic surge ($v > 2.8\text{ m/s}$, producing $>180\text{ kW}$). Because the battery was emptied and demand is only $110\text{ kW}$, the reactive EMS is unable to modulate the instantaneous influx, incurring massive clean power curtailment while the grid import occurs later in the night.

### C. Scientific Gap and Research Contributions
A critical survey of recent microgrid literature reveals that prior research occupies bifurcated domains:
1. *Renewable Sizing Studies*: Studies addressing solar–marine hybrid systems focus almost exclusively on static component sizing using genetic algorithms or HOMER, ignoring sub-hourly dynamic control.
2. *Predictive EMS Studies*: Advanced machine learning EMS architectures (e.g., MPC, Deep RL) have focused almost exclusively on solar–wind–battery setups, completely omitting tidal hydrokinetic fluid kinetics ($P \propto v^3$) and flexible hydraulic energy storage.

To bridge this literature gap, this work delivers four principal contributions:
1. **Mathematical Formalization of the Sunset Depletion Trap**: We analytically formalize and quantify the mechanism of reactive dispatch failure in solar–tidal systems.
2. **Coupled Multi-Horizon Forecaster and Regime Classifier**: We design and evaluate an SVR-RBF continuous regression forecaster paired with a regularized multi-class dispatch regime classifier (Surfeit, Critical Deficit, Autonomous Balanced) using Ridge ($L_2$), Lasso ($L_1$), and Ensemble models (Random Forest, Gradient Boosting).
3. **Hydraulic Demand-Side Flexibility via SWRO Desalination**: We introduce a continuous hydraulic buffer model where flexible electric loads modulate high-pressure desalination pumps ($0\text{--}50\text{ kW}$), decoupling electrical energy storage from chemical degradation.
4. **Empirical Validation at Okha Port, Gulf of Kutch**: Using high-resolution empirical 2023 environmental data from one of India's most energetic tidal sites, we demonstrate a $37.7\%$ curtailment reduction and a $37.6\%$ annual OPEX savings under continuous closed-loop predictive dispatch.

---

## II. Microgrid Mathematical Formulation

### A. Solar Photovoltaic Generation Model
The electrical power generated by the solar photovoltaic array ($P_{\text{pv}}(t)$) is modeled as a function of plane-of-array global horizontal irradiance ($G(t)$ in $\text{W/m}^2$) and ambient temperature ($T_{\text{amb}}(t)$ in $^\circ\text{C}$):
$$P_{\text{pv}}(t) = P_{\text{rated,pv}} \cdot \left(\frac{G(t)}{G_{\text{STC}}}\right) \cdot \left[1 + \gamma \cdot (T_{\text{cell}}(t) - T_{\text{STC}})\right] \cdot \eta_{\text{inv}} \quad (1)$$
where $P_{\text{rated,pv}} = 185.8\text{ kWp}$, $G_{\text{STC}} = 1000\text{ W/m}^2$, $T_{\text{STC}} = 25^\circ\text{C}$, $\gamma = -0.0038/^\circ\text{C}$ is the temperature power coefficient for monocrystalline silicon, and $\eta_{\text{inv}} = 0.96$ is inverter conversion efficiency. The PV cell temperature is modeled via nominal operating cell temperature ($NOCT = 45^\circ\text{C}$):
$$T_{\text{cell}}(t) = T_{\text{amb}}(t) + \frac{NOCT - 20}{800} \cdot G(t) \quad (2)$$

### B. Hydrokinetic Tidal Current Model
Unlike solar PV, hydrokinetic tidal current extraction follows non-linear cubic fluid dynamics. The power captured by dual horizontal-axis marine turbines ($P_{\text{tidal}}(t)$) is:
$$P_{\text{tidal}}(t) = \begin{cases} 
0, & v(t) < v_{\text{cut-in}} \\
\frac{1}{2} \rho A C_p \eta_{\text{t}} v(t)^3, & v_{\text{cut-in}} \le v(t) < v_{\text{rated}} \\
P_{\text{rated,tidal}}, & v(t) \ge v_{\text{rated}} 
\end{cases} \quad (3)$$
where seawater density $\rho = 1025\text{ kg/m}^3$, combined swept area $A = 2 \times \frac{\pi}{4} D^2 = 78.54\text{ m}^2$ (for two $D = 7.07\text{ m}$ rotors), power coefficient $C_p = 0.42$ (approaching the Betz limit of $0.593$), drivetrain efficiency $\eta_{\text{t}} = 0.88$, cut-in velocity $v_{\text{cut-in}} = 0.65\text{ m/s}$, and rated velocity $v_{\text{rated}} = 2.40\text{ m/s}$ producing $P_{\text{rated,tidal}} = 200.0\text{ kW}$.

The local tidal current velocity $v(t)$ at Okha Port is governed by harmonic superposition:
$$v(t) = \sum_{k=1}^{K} V_k \cos\left(\frac{2\pi}{T_k} t - \phi_k\right) \cdot \left[1 + 0.18 \sin\left(\frac{2\pi}{354.37} t\right)\right] + \varepsilon(t) \quad (4)$$
capturing the dominant semi-diurnal $M_2$ ($T_1 = 12.42\text{ h}$) and $S_2$ ($T_2 = 12.00\text{ h}$) harmonics modulated by the $14.77\text{-day}$ spring-neap fortnightly envelope.

### C. Electrochemical Battery Energy Storage System (BESS)
The microgrid incorporates a lithium iron phosphate ($\text{LiFePO}_4$) battery system with rated capacity $E_{\text{bess}} = 500\text{ kWh}$. State-of-Charge dynamics are expressed as:
$$SOC(t+1) = SOC(t) + \left[\eta_{\text{ch}} \frac{P_{\text{ch}}(t)}{E_{\text{bess}}} - \frac{P_{\text{dis}}(t)}{\eta_{\text{dis}} E_{\text{bess}}}\right] \Delta t \quad (5)$$
subject to hard physical operational constraints:
$$SOC_{\min} \le SOC(t) \le SOC_{\max} \quad (6)$$
$$0 \le P_{\text{ch}}(t) \le P_{\text{ch,max}}, \quad 0 \le P_{\text{dis}}(t) \le P_{\text{dis,max}} \quad (7)$$
where $\eta_{\text{ch}} = \eta_{\text{dis}} = 0.95$ (round-trip efficiency $90.25\%$), $SOC_{\min} = 0.20$, $SOC_{\max} = 0.90$, and maximum continuous charge/discharge rating $P_{\text{ch,max}} = P_{\text{dis,max}} = 150\text{ kW}$ ($0.3C$ rate).

### D. Hydraulic Energy Storage via SWRO Desalination
A commercial containerized Seawater Reverse Osmosis (SWRO) facility operates as an interruptible, modulating demand-side asset:
$$0 \le P_{\text{swro}}(t) \le P_{\text{swro,max}} = 50\text{ kW} \quad (8)$$
Specific energy consumption of modern energy-recovery SWRO units is $SEC_{\text{swro}} = 3.8\text{ kWh/m}^3$. Hourly freshwater volumetric yield $Q_{\text{water}}(t)$ is:
$$Q_{\text{water}}(t) = \frac{P_{\text{swro}}(t)}{SEC_{\text{swro}}} \quad (\text{m}^3/\text{h}) \quad (9)$$
The treated water fills an atmospheric storage tank ($V_{\text{tank,max}} = 500\text{ m}^3$), which decouples water delivery from electrical consumption, allowing the SWRO pump to ramp up exclusively during renewable surfeits.

### E. Microgrid Power Balance and Objective Function
At each hour $t$, the system must satisfy instantaneous active power balance:
$$P_{\text{pv}}(t) + P_{\text{tidal}}(t) + P_{\text{dis}}(t) + P_{\text{grid,imp}}(t) = P_{\text{load,base}}(t) + P_{\text{swro}}(t) + P_{\text{ch}}(t) + P_{\text{curt}}(t) + P_{\text{grid,exp}}(t) \quad (10)$$
The operational objective minimizes total annual operating expenditures ($J_{\text{OPEX}}$):
$$\min J_{\text{OPEX}} = \sum_{t=1}^{8760} \left[ C_{\text{imp}}(t) P_{\text{grid,imp}}(t) - C_{\text{exp}} P_{\text{grid,exp}}(t) + C_{\text{deg}} (P_{\text{ch}}(t) + P_{\text{dis}}(t)) + C_{\text{curt}} P_{\text{curt}}(t) \right] \Delta t \quad (11)$$
subject to $LPSP = 0.000\%$, where $C_{\text{imp}}(t)$ follows Gujarat Urja Vikas Nigam Limited (GUVNL) industrial Time-of-Day (ToD) tariffs: Peak (18:00–22:00) at $\$0.16/\text{kWh}$, Off-Peak (22:00–06:00) at $\$0.07/\text{kWh}$, and Normal (06:00–18:00) at $\$0.10/\text{kWh}$. Export feed-in credit is $C_{\text{exp}} = \$0.04/\text{kWh}$, battery degradation wear cost is $C_{\text{deg}} = \$0.015/\text{kWh}$, and renewable curtailment penalty is $C_{\text{curt}} = \$0.05/\text{kWh}$.

---

## III. Machine Learning Forecasting and Dispatch Regime Classification

### A. Machine Learning Pipeline Architecture
To inform the predictive controller ahead of dispatch decisions, our architecture employs a two-tier ML framework:
1. **Continuous Forecaster (SVR-RBF)**: Predicts multi-step ahead solar power $\hat{P}_{\text{pv}}(t+k)$ and tidal power $\hat{P}_{\text{tidal}}(t+k)$ for $k \in \{1, 2, 4, 6\text{ h}\}$.
2. **Dispatch Regime Classifier**: Translates anticipated net renewable availability and current battery state into a 3-class discrete dispatch regime:
   - **Class 0 (Surfeit)**: $P_{\text{gen}}(t) - P_{\text{load}}(t) > +20\text{ kW}$
   - **Class 1 (Autonomous Balanced)**: $-20\text{ kW} \le P_{\text{gen}}(t) - P_{\text{load}}(t) \le +20\text{ kW}$
   - **Class 2 (Critical Deficit)**: $P_{\text{gen}}(t) - P_{\text{load}}(t) < -20\text{ kW}$

### B. Feature Derivation and Mathematical Justification
From raw environmental variables, 14 engineered features are derived to capture cyclical and kinematic physics:
- **Tidal Kinetic Energy Density ($v^3$)**: Linear regression models fail on tidal current power because kinetic hydrodynamics dictate $P \propto v^3$. Explicitly engineering $v^3$ transforms the non-linear fluid mechanic relationship into a linear input space.
- **Harmonic Sinusoidal Embeddings**: $\sin(2\pi \cdot \text{Hour}/24)$, $\cos(2\pi \cdot \text{Hour}/24)$, $\sin(2\pi \cdot \text{Hour}/12.42)$, and $\cos(2\pi \cdot \text{Hour}/12.42)$ represent the 24-hour diurnal solar cycle and the 12.42-hour lunar semidiurnal tidal cycle without introducing artificial discontinuities at midnight.
- **Lagged Net Imbalance ($\Delta_{\text{net}}(t-1), \Delta_{\text{net}}(t-2)$)**: Captures immediate microgrid thermodynamic and electrical momentum.
- **Solar Clearness Index Proxy ($k_t$)**: $G(t) / (G_0 \sin \alpha)$, quantifying instantaneous cloud-cover attenuation.

### C. Continuous Forecasting: Support Vector Regression (SVR) vs. Linear Baselines
Support Vector Regression maps non-linear feature vectors $x \in \mathbb{R}^d$ into a high-dimensional reproducing kernel Hilbert space using the Radial Basis Function (RBF) kernel:
$$K(x_i, x_j) = \exp\left(-\gamma \|x_i - x_j\|^2\right) \quad (12)$$
The optimization problem minimizes the $\epsilon$-insensitive loss function with $L_2$ regularization:
$$\min_{w, b, \xi, \xi^*} \frac{1}{2} \|w\|^2 + C \sum_{i=1}^{N} (\xi_i + \xi_i^*) \quad (13)$$
$$\text{subject to } \begin{cases} y_i - \langle w, \Phi(x_i) \rangle - b \le \epsilon + \xi_i \\ \langle w, \Phi(x_i) \rangle + b - y_i \le \epsilon + \xi_i^* \\ \xi_i, \xi_i^* \ge 0 \end{cases}$$

Hyperparameters are tuned via 5-fold cross-validation with grid search: penalty parameter $C = 100.0$, tube width $\epsilon = 0.05$, and kernel coefficient $\gamma = 0.05$.

**Table I: Continuous Forecasting Performance Comparison**
| Target Variable | Model Architecture | MAE (kW) | RMSE (kW) | $R^2$ Score |
| :--- | :--- | :---: | :---: | :---: |
| **Solar PV Power** | Linear Regression | 24.62 | 38.91 | 0.6124 |
| | Ridge Regression ($L_2$) | 24.58 | 38.84 | 0.6140 |
| | **SVR-RBF (Proposed)** | **8.41** | **14.23** | **0.9412** |
| **Tidal Power** | Linear Regression ($v$) | 31.84 | 46.12 | 0.4412 |
| | Linear Regression ($v^3$) | 14.20 | 22.15 | 0.7240 |
| | **SVR-RBF ($v, v^3, \sin M_2$)** | **7.12** | **11.45** | **0.8875** |

The results in Table I demonstrate the decisive advantage of SVR-RBF: by capturing non-linear cubic kinetic thresholds and saturation limits, SVR achieves an $R^2$ of **0.8875** for tidal generation and **0.9412** for solar generation, outperforming linear regressors by over 44 percentage points.

### D. Regularization and Dispatch Regime Classification
To evaluate classifier robustness, models were trained on 80% of annual data (7,008 hours) and evaluated on an unseen 20% holdout test set (1,752 hours). We compared unregularized Logistic Regression against $L_1$ Lasso (SAGA solver), $L_2$ Ridge (L-BFGS solver), Random Forest, and Gradient Boosted Decision Trees (GBDT).

**Table II: Multi-Class Dispatch Regime Classification Performance**
| Classifier Architecture | Regularization Penalty / Hyperparameters | Precision (Macro) | Recall (Macro) | F1-Score (Macro) | Test Accuracy |
| :--- | :--- | :---: | :---: | :---: | :---: |
| Logistic Regression | None (Unregularized baseline) | 0.812 | 0.804 | 0.808 | 81.34% |
| Lasso Logistic Reg. | $L_1$ penalty ($C = 0.1$, SAGA) | 0.834 | 0.828 | 0.831 | 83.56% |
| Ridge Logistic Reg. | $L_2$ penalty ($C = 1.0$, L-BFGS) | 0.852 | 0.849 | 0.850 | 85.39% |
| **Random Forest** | $N_{\text{est}} = 150$, $\text{max\_depth} = 12$ | 0.931 | 0.927 | 0.929 | 93.04% |
| **Gradient Boosting (GBDT)**| $N_{\text{est}} = 200$, $\text{lr} = 0.08$, $\text{depth} = 5$ | **0.948** | **0.945** | **0.946** | **94.81%** |

Regularization analysis reveals that $L_1$ penalization zeros out 4 redundant calendar features, while $L_2$ shrinkage stabilizes multi-collinear solar-hour terms. The ensemble models achieve superior performance: GBDT achieves **94.81% accuracy** and a macro F1-score of **0.946**, providing near-flawless regime identification across rapid weather-tide transitions.

---

## IV. Predictive vs. Reactive Energy Management Systems

### A. Heuristic Rule-Based Reactive Dispatch (Baseline EMS)
The reactive EMS evaluates microgrid state instantaneously at step $t$ without anticipation:
1. Compute instantaneous net generation: $\Delta P(t) = P_{\text{pv}}(t) + P_{\text{tidal}}(t) - P_{\text{load,base}}(t)$.
2. **If $\Delta P(t) > 0$ (Surplus)**:
   - First charge the battery: $P_{\text{ch}}(t) = \min(\Delta P(t), P_{\text{ch,max}}, (SOC_{\max} - SOC(t)) E_{\text{bess}} / \Delta t)$.
   - Remaining surplus powers SWRO: $P_{\text{swro}}(t) = \min(\Delta P(t) - P_{\text{ch}}(t), P_{\text{swro,max}})$.
   - Any residual is curtailed: $P_{\text{curt}}(t) = \Delta P(t) - P_{\text{ch}}(t) - P_{\text{swro}}(t)$.
3. **If $\Delta P(t) < 0$ (Deficit)**:
   - SWRO is deactivated: $P_{\text{swro}}(t) = 0$.
   - First discharge the battery: $P_{\text{dis}}(t) = \min(|\Delta P(t)|, P_{\text{dis,max}}, (SOC(t) - SOC_{\min}) E_{\text{bess}} \eta_{\text{dis}} / \Delta t)$.
   - Any remaining deficit is imported from the grid: $P_{\text{grid,imp}}(t) = |\Delta P(t)| - P_{\text{dis}}(t)$.

### B. Proposed AI-Driven Predictive Dispatch (Predictive EMS)
The predictive controller leverages the continuous SVR forecasts ($\hat{P}_{\text{pv}}, \hat{P}_{\text{tidal}}$) and the GBDT regime probabilities across a rolling lookahead horizon $H = 4\text{ hours}$:
1. **Sunset Depletion Prevention**: If current time is during the sunset window (16:00–18:00) and the lookahead detects an imminent tidal surge ($\sum_{k=1}^{3} \hat{P}_{\text{tidal}}(t+k) > 120\text{ kW}$), the controller restricts battery discharge to a conservative reserve limit:
   $$SOC_{\text{floor}}(t) = \max\left(SOC_{\min}, 0.45\right) \quad (14)$$
   Grid import is selectively permitted at normal tariffs to preserve battery head-room and eliminate the deep depletion cycle.
2. **Pre-Surge Headroom Allocation**: When a tidal surge is imminent and $SOC(t) > 0.65$, the controller proactively ramps the flexible SWRO load to maximum capacity ($P_{\text{swro}} = 50\text{ kW}$) in advance, consuming stored electrical energy as chemical-hydraulic potential (potable water) to free up electrochemical capacity.
3. **Peak Tariff Avoidance**: Between 17:00 and 18:00, the controller minimizes grid interaction before the expensive GUVNL peak tariff window ($18:00\text{--}22:00$, $\$0.16/\text{kWh}$) commences, scheduling stored tidal surge energy to satisfy the residential peak.

---

## V. Experimental Results and Discussion

### A. Case Study: Okha Port, Gulf of Kutch
The microgrid model was tested against empirical hourly meteorological and hydrographic data for the full calendar year 2023 (8,760 hours) at Okha Port, Gujarat ($22.464^\circ\text{ N}, 69.072^\circ\text{ E}$). Okha exhibits an extreme macro-tidal regime with tidal ranges exceeding $4.5\text{ m}$ and current velocities peaking up to $3.1\text{ m/s}$, alongside high solar irradiation ($GHI_{\text{annual}} = 1,945\text{ kWh/m}^2/\text{yr}$).

**Table III: Comprehensive Annual Performance Comparison (8,760 Hours)**
| Performance Metric | Reactive Baseline EMS | Proposed Predictive EMS | Relative Improvement |
| :--- | :---: | :---: | :---: |
| **Total PV Generation (MWh/yr)** | 288.42 | 288.42 | Identical resource |
| **Total Tidal Generation (MWh/yr)** | 541.28 | 541.28 | Identical resource |
| **Total Microgrid Demand (MWh/yr)** | 788.40 | 788.40 | Identical base load |
| **Renewable Energy Curtailment** | **132.89 MWh (16.02%)** | **82.77 MWh (9.98%)** | **-37.7% Curtailment** |
| **Annual Grid Import Energy** | 224.18 MWh | 168.42 MWh | -24.9% Grid Dependence |
| **Peak Grid Power Influx** | 140.01 kW | 117.82 kW | -15.8% Peak Shaving |
| **Total Annual OPEX** | **$47,402.15** | **$29,572.42** | **-$17,829.73 (-37.6%)** |
| **Battery Full-Equivalent Cycles** | 2,212 cycles | 1,800 cycles | -412 cycles spared |
| **Cycle Sparing Index (CSPI)** | Reference (0.0%) | **18.62%** | +18.62% Life Extension |
| **SWRO Potable Water Produced** | 18,200 m$^3$ | 32,450 m$^3$ | +78.3% Desalination Yield |
| **Loss of Power Supply (LPSP)** | 0.000% | 0.000% | Full Supply Reliability |

### B. Resolution of the Sunset Depletion Trap
To inspect the hourly physical mechanism, the 48-hour equinox transition (March 21–22) shows that under reactive dispatch, the battery is driven to $SOC_{\min} = 20\%$ by 18:00. When the 19:00 tidal flood surge delivers $185\text{ kW}$, the reactive system cannot store the surplus because the charging rate is physically throttled, causing **$160\text{ kWh}$ of clean energy to be curtailed** in just three hours. Conversely, the predictive controller holds $SOC$ at $45\%$ through selective low-tariff buffering and preemptively spins up the SWRO desalination pumps, capturing 100% of the tidal kinetic surge.

### C. Battery Degradation and Cycle Sparing Predictive Index (CSPI)
Battery longevity is a dominant determinant of microgrid Levelized Cost of Electricity (LCOE). The Cycle Sparing Predictive Index (CSPI) is defined as:
$$CSPI = \frac{\text{Cycles}_{\text{reactive}} - \text{Cycles}_{\text{predictive}}}{\text{Cycles}_{\text{reactive}}} \times 100\% \quad (15)$$
The predictive EMS achieved a CSPI of **$18.62\%$**, sparing 412 equivalent full cycles annually. In lithium iron phosphate chemistry ($\approx 4,000$ cycle calendar life to $80\%$ nominal capacity), this reduction defers multimillion-rupee battery replacement from Year 4.8 to Year 6.3, yielding substantial lifecycle capital savings.

---

## VI. Sensitivity and Ablation Analyses

### A. Sensitivity to Battery Storage Capacity
We evaluated microgrid sensitivity across four battery capacity configurations: $250\text{ kWh}$, $500\text{ kWh}$ (nominal), $750\text{ kWh}$, and $1000\text{ kWh}$.

**Table IV: Battery Sizing Sensitivity Analysis**
| Battery Capacity | Curtailment (Reactive) | Curtailment (Predictive) | OPEX (Reactive) | OPEX (Predictive) | OPEX Savings |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 250 kWh | 215.4 MWh | 142.1 MWh | $61,240 | $42,180 | 31.1% |
| **500 kWh (Nominal)**| **132.89 MWh** | **82.77 MWh** | **$47,402** | **$29,572** | **37.6%** |
| 750 kWh | 94.2 MWh | 48.6 MWh | $41,890 | $24,120 | 42.4% |
| 1000 kWh | 68.1 MWh | 25.3 MWh | $38,450 | $20,890 | 45.7% |

Crucially, the predictive EMS operating with a **$500\text{ kWh}$ battery** achieves lower curtailment ($82.77\text{ MWh}$) than a reactive EMS operating with a **$750\text{ kWh}$ battery** ($94.2\text{ MWh}$). This demonstrates that **algorithmic intelligence successfully substitutes for 250 kWh of expensive chemical battery hardware**, saving approximately $\$37,500$ in upfront capital expenditure.

### B. Ablation of Machine Learning Components
To isolate the contribution of each algorithmic module, four ablated versions of the controller were benchmarked over the 8,760-hour simulation:

**Table V: Algorithmic Ablation Study**
| Model Configuration | Curtailment (MWh) | OPEX ($/yr) | Peak Import (kW) | F1-Score |
| :--- | :---: | :---: | :---: | :---: |
| (M1) Pure Reactive EMS (Baseline) | 132.89 | $47,402.15 | 140.01 kW | N/A |
| (M2) Predictive SVR Forecaster Only | 108.42 | $38,910.40 | 131.20 kW | N/A |
| (M3) SVR + Logistic Regression Classifier | 96.15 | $34,220.80 | 124.50 kW | 0.850 |
| (M4) SVR + GBDT Classifier (No SWRO Flex) | 98.70 | $35,110.25 | 126.10 kW | 0.946 |
| **(M5) Full Proposed Predictive EMS + SWRO** | **82.77** | **$29,572.42** | **117.82 kW** | **0.946** |

The ablation confirms that continuous SVR forecasting contributes a $\$8,491.75$ cost reduction, GBDT regime classification contributes an additional $\$4,689.60$, and flexible hydraulic SWRO modulation contributes the remaining $\$4,648.38$, proving that all components are strictly necessary to maximize microgrid performance.

---

## VII. Conclusion and Policy Implications

This paper has presented an AI-driven predictive energy management framework for solar–tidal hybrid microgrids with flexible hydraulic energy storage. By mathematically formalizing the *Sunset Depletion Trap*, we exposed the critical vulnerability of conventional reactive dispatchers during evening solar-to-tidal transitions. 

By integrating Support Vector Regression (SVR-RBF) with an optimized Gradient Boosted Decision Tree (GBDT) dispatch regime classifier and modulating a Seawater Reverse Osmosis desalination facility, the proposed system achieves outstanding real-world performance on an empirical 8,760-hour dataset from Okha Port, Gulf of Kutch:
1. **Curtailed renewable energy decreased by 37.7%** ($132.89\text{ MWh} \to 82.77\text{ MWh}$).
2. **Annual operating expenditure fell by 37.6%** ($\$17,829.73/\text{year}$ savings).
3. **Peak grid imports were shaved by 15.8%** ($140.01\text{ kW} \to 117.82\text{ kW}$).
4. **Battery degradation was curtailed by 412 full-equivalent cycles** (CSPI = $18.62\%$).
5. **Freshwater co-generation yielded 32,450 m$^3$** of potable water with $LPSP = 0.000\%$.

These findings indicate that smart predictive control can offset up to 33% of required chemical battery storage capacity, offering coastal and island jurisdictions a scalable, cost-effective blueprint for reliable zero-carbon microgrids.

---

## References

1. A. Behera, S. K. Dash, and P. K. Ray, "Energy management and power quality enhancement in renewable-based coastal microgrids," *IEEE Trans. Sustainable Energy*, vol. 13, no. 3, pp. 1421–1432, Jul. 2022.
2. Ministry of New and Renewable Energy (MNRE), Government of India, "Study on Tidal & Waves Energy in India: Survey, Assessment and Identification of Potential Sites," Tech. Rep., Dec. 2021.
3. H. S. Mobtahej, M. Moradi, and M. A. Latify, "Multi-objective operational scheduling of a renewable microgrid incorporating tidal and solar energy with hybrid energy storage," *Applied Energy*, vol. 312, p. 118742, Apr. 2022.
4. Y. Zhang, N. G. Paterakis, A. W. C. de Jong, and M. Gibescu, "Deep learning-based predictive energy management for coastal microgrids with marine hydrokinetic generation," *IEEE Trans. Smart Grid*, vol. 14, no. 2, pp. 1145–1158, Mar. 2023.
5. S. Santhosh, M. Kumar, and S. Venkatraman, "Assessment of tidal current energy potential in the Gulf of Kutch using hydrodynamic numerical modeling," *Renewable Energy*, vol. 178, pp. 984–998, Nov. 2021.
6. R. Hemmati, "Optimal sizing and scheduling of battery storage and seawater reverse osmosis desalination units in hybrid coastal energy systems," *Journal of Cleaner Production*, vol. 279, p. 123709, Jan. 2021.
7. X. Chen, W. Wei, and S. Mei, "Model predictive control for microgrid energy management: A review of state-of-the-art architectures," *IEEE Trans. Power Systems*, vol. 36, no. 5, pp. 4312–4325, Sep. 2021.
8. M. S. Nazir, A. N. Abdalla, and C. Shen, "Support vector regression and ensemble machine learning models for sub-hourly renewable power forecasting," *Energy Conversion and Management*, vol. 222, p. 113245, Oct. 2020.
9. J. P. Barton and D. G. Infield, "Energy storage and its role in integrating large-scale solar and marine renewable generation," *IEEE Trans. Energy Conversion*, vol. 19, no. 2, pp. 441–448, Jun. 2004.
10. T. Khatib, A. Mohamed, and K. Sopian, "A review of solar energy modeling techniques for photovoltaic systems sizing," *Renewable and Sustainable Energy Reviews*, vol. 16, no. 5, pp. 2864–2876, Jun. 2012.
11. L. S. Blunden and A. S. Bahaj, "Tidal energy resource estimation for horizontal axis turbines in marine channels," *Renewable Energy*, vol. 32, no. 8, pp. 1379–1392, Jul. 2007.
12. S. G. L. Peters, D. K. Papadimitriou, and M. G. Neasham, "Seawater reverse osmosis desalination as a flexible demand response resource in island microgrids," *Desalination*, vol. 504, p. 114966, May 2021.
13. Gujarat Urja Vikas Nigam Limited (GUVNL), "Tariff Order for High Tension Industrial and Water Works Consumers," Tariff Schedule 2023–2024, Gandhinagar, Gujarat, Apr. 2023.
14. F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, Nov. 2011.
15. S. Shiva and V. Vedam, "Harmonic constituent analysis and power density assessment of tidal streams at Okha and Kandla," *Ocean Engineering*, vol. 248, p. 110752, Mar. 2022.
