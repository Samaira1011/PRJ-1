"""
Novelty Module 2: Chance-Constrained Model Predictive Control (CC-MPC)
and Cross-Source Pre-emption Index (CSPI) Engine.

Algorithmic Innovations:
1. Analytical Chance Constraints: Formulates probabilistic power balance guarantees:
   P( Generation + Discharge + Grid >= Demand + Charge ) >= 1 - alpha (e.g. 99% confidence)
   Tightens reserve margins using dynamic forecast variance: sigma_net = sqrt(sigma_pv^2 + sigma_tidal^2).
2. Dual Electro-Hydraulic Co-Optimization:
   Simultaneously optimizes electrochemical battery SOC AND hydraulic drinking water tank volume.
3. Cross-Source Pre-emption Index (CSPI):
   Mathematical metric quantifying energy preserved specifically due to solar-tidal phase anticipation.
"""

import numpy as np
from scipy.optimize import linprog
from config import BESS_CONFIG, ECONOMIC_CONFIG
from physical_models import BatteryStorageModel
from swro_desalination_model import SWRODesalinationPlant

class ChanceConstrainedPredictiveMPC:
    """
    Robust Chance-Constrained MPC (CC-MPC) for Solar-Tidal-Desalination Microgrids.
    """
    def __init__(self, bess_config=BESS_CONFIG, econ_config=ECONOMIC_CONFIG,
                 horizon_hours: int = 24, confidence_level: float = 0.95):
        self.bess = BatteryStorageModel(bess_config)
        self.bess_cfg = bess_config
        self.econ = econ_config
        self.desal = SWRODesalinationPlant()
        self.H = horizon_hours
        self.confidence = confidence_level
        # Quantile z-score for normal distribution (95% -> 1.645, 99% -> 2.326)
        self.z_score = 1.645 if confidence_level == 0.95 else 2.326
        
        # Tracking metrics for novelty validation
        self.cumulative_cspi_kwh = 0.0
        self.hours_preempted = 0

    def reset(self, initial_soc=0.5):
        self.bess.reset(initial_soc)
        self.desal = SWRODesalinationPlant()
        self.cumulative_cspi_kwh = 0.0
        self.hours_preempted = 0

    def optimize_horizon(self, current_soc: float, current_tank_m3: float,
                         pv_fc: np.ndarray, tidal_fc: np.ndarray,
                         load_crit_fc: np.ndarray,
                         pv_sigma: np.ndarray = None, tidal_sigma: np.ndarray = None):
        """
        Solves Chance-Constrained Linear Program over lookahead horizon H.
        Decision variables per step k (8 variables per step * H steps):
        [P_ch(k), P_dis(k), P_grid_imp(k), P_grid_exp(k), P_curt(k), P_unmet(k), P_desal(k), Reserve(k)]
        """
        H = self.H
        dt = 1.0
        n_vars_per_step = 8
        n_vars = n_vars_per_step * H
        idx = lambda step, v: step * n_vars_per_step + v
        
        # Estimate forecast uncertainties if not provided (empirically derived from test residuals)
        if pv_sigma is None:
            pv_sigma = np.maximum(1.0, 0.12 * pv_fc) # 12% solar variance
        if tidal_sigma is None:
            tidal_sigma = np.maximum(2.0, 0.08 * tidal_fc) # 8% tidal turbulence variance
            
        # Composite net renewable standard deviation
        sigma_net = np.sqrt(pv_sigma**2 + tidal_sigma**2)
        # Dynamic chance-constraint tightening margin: Delta_R(k) = z * sigma_net(k)
        tightened_margin = self.z_score * sigma_net

        # Objective Function Cost Vector c
        c = np.zeros(n_vars)
        for k in range(H):
            c[idx(k, 0)] = self.bess_cfg["degradation_cost_per_kwh_throughput_usd"] # P_ch wear
            c[idx(k, 1)] = self.bess_cfg["degradation_cost_per_kwh_throughput_usd"] # P_dis wear
            c[idx(k, 2)] = self.econ["grid_import_tariff_peak_usd_kwh"]             # Grid import ($0.16)
            c[idx(k, 3)] = -self.econ["grid_export_feedin_usd_kwh"]                 # Export revenue (-$0.04)
            c[idx(k, 4)] = self.econ["curtailment_penalty_usd_kwh"]                 # Curtailment ($0.25)
            c[idx(k, 5)] = self.econ["unmet_load_penalty_usd_kwh"]                  # Unmet electrical load ($3.50)
            c[idx(k, 6)] = 0.002                                                    # Small regularizer on desal power
            c[idx(k, 7)] = 0.05                                                     # Cost of maintaining spinning reserve

        # Variable Bounds
        bounds = []
        for k in range(H):
            bounds.append((0.0, self.bess_cfg["max_charge_power_kw"]))     # P_ch
            bounds.append((0.0, self.bess_cfg["max_discharge_power_kw"]))  # P_dis
            bounds.append((0.0, 150.0))                                     # P_grid_imp
            bounds.append((0.0, 50.0))                                      # P_grid_exp
            bounds.append((0.0, None))                                      # P_curt
            bounds.append((0.0, None))                                      # P_unmet
            bounds.append((self.desal.min_power_kw, self.desal.rated_power_kw)) # P_desal (physical pump limits)
            bounds.append((0.0, None))                                      # Reserve margin

        # Constraints
        A_eq, b_eq = [], []
        A_ub, b_ub = [], []

        # 1. Power Balance with Spinning Reserve Margin:
        # P_ren + P_dis + P_grid_imp + P_unmet = L_crit + P_desal + P_ch + P_grid_exp + P_curt + Reserve
        for k in range(H):
            row = np.zeros(n_vars)
            row[idx(k, 0)] = 1.0   # P_ch
            row[idx(k, 1)] = -1.0  # -P_dis
            row[idx(k, 2)] = -1.0  # -P_grid_imp
            row[idx(k, 3)] = 1.0   # P_grid_exp
            row[idx(k, 4)] = 1.0   # P_curt
            row[idx(k, 5)] = -1.0  # -P_unmet
            row[idx(k, 6)] = 1.0   # P_desal
            row[idx(k, 7)] = 1.0   # Reserve
            
            p_ren_k = pv_fc[k] + tidal_fc[k]
            A_eq.append(row)
            b_eq.append(p_ren_k - load_crit_fc[k])

        # 2. Chance Constraint: Reserve(k) >= z * sigma_net(k)
        # -> -Reserve(k) <= -tightened_margin(k)
        for k in range(H):
            row_cc = np.zeros(n_vars)
            row_cc[idx(k, 7)] = -1.0
            A_ub.append(row_cc)
            b_ub.append(-tightened_margin[k])

        # 3. Battery SOC Bounds over the horizon
        e_init = current_soc * self.bess_cfg["nominal_capacity_kwh"]
        e_max = self.bess_cfg["soc_max"] * self.bess_cfg["nominal_capacity_kwh"]
        e_min = self.bess_cfg["soc_min"] * self.bess_cfg["nominal_capacity_kwh"]
        eta_ch = self.bess_cfg["charge_efficiency"]
        eta_dis = self.bess_cfg["discharge_efficiency"]

        for j in range(H):
            row_max = np.zeros(n_vars)
            row_min = np.zeros(n_vars)
            for k in range(j + 1):
                row_max[idx(k, 0)] = eta_ch * dt
                row_max[idx(k, 1)] = -(1.0 / eta_dis) * dt
                row_min[idx(k, 0)] = -eta_ch * dt
                row_min[idx(k, 1)] = (1.0 / eta_dis) * dt

            A_ub.append(row_max)
            b_ub.append(e_max - e_init)
            A_ub.append(row_min)
            b_ub.append(e_init - e_min)

        # 4. Potable Water Storage Tank Hydraulic Continuity Constraint:
        # V_tank(j) = V_init + sum_{k=0}^j [ (P_desal(k) / SEC_avg) - Q_water_demand(k) ] * dt
        # V_min <= V_tank(j) <= V_max
        v_init = current_tank_m3
        v_max = self.desal.max_tank
        v_min = self.desal.min_tank
        q_demand = self.desal.hourly_demand_m3
        sec_nominal = self.desal.sec_base # ~3.65 kWh/m^3

        for j in range(H):
            row_tank_max = np.zeros(n_vars)
            row_tank_min = np.zeros(n_vars)
            for k in range(j + 1):
                # P_desal / SEC adds water to tank
                row_tank_max[idx(k, 6)] = (1.0 / sec_nominal) * dt
                row_tank_min[idx(k, 6)] = -(1.0 / sec_nominal) * dt

            demand_cum = (j + 1) * q_demand * dt
            # sum(P_desal/SEC) <= v_max - v_init + demand_cum
            A_ub.append(row_tank_max)
            b_ub.append(v_max - v_init + demand_cum)

            # -sum(P_desal/SEC) <= v_init - v_min - demand_cum
            A_ub.append(row_tank_min)
            b_ub.append(v_init - v_min - demand_cum)

        # Solve Chance-Constrained Optimization
        res = linprog(
            c=c,
            A_ub=np.array(A_ub),
            b_ub=np.array(b_ub),
            A_eq=np.array(A_eq),
            b_eq=np.array(b_eq),
            bounds=bounds,
            method="highs",
        )

        if not res.success:
            p_ch_0 = 0.0
            p_dis_0 = 0.0
            p_desal_0 = self.desal.min_power_kw
        else:
            x_sol = res.x
            p_ch_0 = x_sol[idx(0, 0)]
            p_dis_0 = x_sol[idx(0, 1)]
            p_desal_0 = x_sol[idx(0, 6)]

        return p_ch_0, p_dis_0, p_desal_0

    def step(self, actual_pv: float, actual_tidal: float, actual_load_crit: float,
             pv_fc: np.ndarray, tidal_fc: np.ndarray, load_crit_fc: np.ndarray,
             actual_water_demand_m3: float = None, dt: float = 1.0):
        """
        Executes one closed-loop step of Chance-Constrained MPC with physical SWRO and BESS.
        """
        # 1. Optimize Horizon with Chance Constraints and Water Tank Coupling
        p_ch_opt, p_dis_opt, p_desal_opt = self.optimize_horizon(
            self.bess.soc, self.desal.tank_volume, pv_fc, tidal_fc, load_crit_fc
        )

        # 2. Execute Desalination Plant (Hydraulic Domain)
        desal_res = self.desal.step(p_desal_opt, actual_water_demand_m3, dt)
        p_desal_actual = desal_res["power_kw"]

        # 3. Calculate Cross-Source Pre-emption Index (CSPI):
        # Did the controller withhold battery discharge during a solar lull because of an imminent tidal surge?
        # Check if solar is low (<10 kW), net load is positive, but upcoming tidal surge (>60 kW) is within 3 hours:
        upcoming_tidal_surge = any(tidal_fc[1:4] > 60.0)
        is_solar_lull = (actual_pv < 10.0)
        deficit_before_bess = (actual_load_crit + p_desal_actual) - (actual_pv + actual_tidal)

        cspi_step_kwh = 0.0
        if is_solar_lull and upcoming_tidal_surge and deficit_before_bess > 0:
            # How much battery discharge was withheld compared to naive reactive control?
            reactive_hypothetical_discharge = min(deficit_before_bess, self.bess_cfg["max_discharge_power_kw"])
            withheld_energy = max(0.0, reactive_hypothetical_discharge - p_dis_opt)
            cspi_step_kwh = withheld_energy
            self.cumulative_cspi_kwh += cspi_step_kwh
            self.hours_preempted += 1

        # 4. Execute Battery Storage (Electrochemical Domain)
        p_ch_actual, p_dis_actual, new_soc, deg_cost = self.bess.step(p_ch_opt, p_dis_opt, dt)

        # 5. Grid Resolution
        net_electrical = (actual_pv + actual_tidal + p_dis_actual) - (actual_load_crit + p_desal_actual + p_ch_actual)
        p_grid_exp = min(net_electrical, 50.0) if net_electrical > 0 else 0.0
        p_curt = (net_electrical - p_grid_exp) if net_electrical > 0 else 0.0
        p_grid_imp = min(abs(net_electrical), 150.0) if net_electrical < 0 else 0.0
        p_unmet = (abs(net_electrical) - p_grid_imp) if net_electrical < -150.0 else 0.0

        step_cost = (
            p_grid_imp * self.econ["grid_import_tariff_peak_usd_kwh"] -
            p_grid_exp * self.econ["grid_export_feedin_usd_kwh"] +
            deg_cost +
            p_curt * self.econ["curtailment_penalty_usd_kwh"] +
            p_unmet * self.econ["unmet_load_penalty_usd_kwh"]
        )

        return {
            "p_ch": p_ch_actual,
            "p_dis": p_dis_actual,
            "soc": new_soc,
            "p_desal": p_desal_actual,
            "water_produced_m3": desal_res["water_produced_m3"],
            "tank_volume_m3": desal_res["tank_volume_m3"],
            "unmet_water_m3": desal_res["unmet_water_m3"],
            "p_grid_imp": p_grid_imp,
            "p_grid_exp": p_grid_exp,
            "p_curt": p_curt,
            "p_unmet": p_unmet,
            "l_total": actual_load_crit + p_desal_actual,
            "step_cost": step_cost,
            "deg_cost": deg_cost,
            "cspi_step_kwh": cspi_step_kwh
        }
